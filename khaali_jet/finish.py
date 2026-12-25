"""Final picture: 60 fps (computed in-betweens), camera tremble removed, scaled once to 1080x1920, graded, with sound.
usage: RIFE=<model.onnx> finish.py <smooth_dir> <steady.json> <half_dir> <audio.wav> <out.mp4> [--partial] [--make-only]"""
import sys, os, json, subprocess, time, numpy as np, cv2
import cut, steady
LOOSE = {"clens"}                                        # the plane fills the picture: nothing steady to hold on to
def make(sm, half, need):
    """picture halfway between frames i and i + 1; where i or i + 1 is itself computed, go back to the two rendered ones"""
    import onnxruntime as ort; op = ort.SessionOptions(); op.intra_op_num_threads = int(os.environ.get("THREADS", 2)); net = ort.InferenceSession(os.environ["RIFE"], op); t0 = time.time(); os.makedirs(half, exist_ok=True)
    real = lambda s, i: os.path.islink(f"{sm}/{s}_{i:04d}.png")
    for n, (s, i) in enumerate(need):
        o = f"{half}/{s}_{i:04d}.png"
        a, b, t = (i, i + 1, .5) if real(s, i) and real(s, i + 1) else (i, i + 2, .25) if real(s, i) else (i - 1, i + 1, .75); a, b = f"{sm}/{s}_{a:04d}.png", f"{sm}/{s}_{b:04d}.png"
        if not os.path.exists(b) or (os.path.exists(o) and os.path.getmtime(o) > max(os.path.getmtime(a), os.path.getmtime(b))): continue
        A, B = cv2.imread(a), cv2.imread(b); h, w = A.shape[:2]; f = lambda im: (cv2.copyMakeBorder(im, 0, -h % 64, 0, -w % 64, cv2.BORDER_REPLICATE)[..., ::-1].astype(np.float32) / 255).transpose(2, 0, 1)[None]
        r = net.run(None, dict(img0=f(A), img1=f(B), timestep=np.array([t], np.float32)))[0][0][:, :h, :w]
        cv2.imwrite(o + ".tmp.png", (r.clip(0, 1) * 255 + .5).astype(np.uint8).transpose(1, 2, 0)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(o + ".tmp.png", o)
        if n % 100 == 0: print(n, "of", len(need), round(time.time() - t0), flush=True)
if __name__ == "__main__":
    sm, sj, half, wav, out = sys.argv[1:6]; R = json.load(open(sj)); L = []; miss = {}
    for s, a, b in cut.EDL:
        fr = [round(a * 30) + i for i in range(round((b - a) * 30))]
        if s not in R or not os.path.exists(f"{sm}/{s}_{fr[-1] - 1:04d}.png"): miss[s] = 1; continue
        L += [(s, i) for i in fr]
    print(len(L) * 2, "frames, missing:", " ".join(miss) or "none", flush=True)
    if miss and "--partial" not in sys.argv: sys.exit(1)
    make(sm, half, sorted(set(L)))
    if "--make-only" in sys.argv: sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "60", "-i", "-", "-i", wav, "-vf", cut.grade(miss, len(L) / 30), "-c:v", "libx264", "-preset", os.environ.get("PRESET", "veryfast"), "-crf", os.environ.get("CRF", "21"), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for s, i in L:
        C = np.array(R[s]["c"]) * (s not in LOOSE); z = steady.zoom(C); j = min(i - R[s]["first"], len(C) - 1); k = min(j + 1, len(C) - 1)
        for h, c in ((0, C[j]), (1, (C[j] + C[k]) / 2)):
            f = f"{half if h else sm}/{s}_{i:04d}.png"; f = f if os.path.exists(f) else f"{sm}/{s}_{i:04d}.png" if os.path.exists(f"{sm}/{s}_{i:04d}.png") else f"{sm}/{s}_{i - 1:04d}.png"
            im = cv2.imread(f); q = 1080 / im.shape[1]; M = steady.matrix(c, z, im.shape[1], im.shape[0]); p.stdin.write(cv2.warpAffine(im, M * q, (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).tobytes())
    p.stdin.close(); sys.exit(p.wait())
