"""Rendered frames -> 60 fps, 1080x1920 film. In-betweens are computed straight from two rendered frames; sparks and rushing ash are drawn afterwards on every frame.
usage: RIFE=<model.onnx> finish.py <rawdir> <donedir> <middir> between|<out.mp4> [audio.wav] [first last seconds]"""
import sys, os, json, time, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "sim"))
from cut import EDL, END
from over import layer, lay
f4 = np.float32
def frames(done, n): return sorted(int(q[len(n) + 1:-4]) for q in os.listdir(done) if q.startswith(n + "_") and q.endswith(".png") and len(q) == len(n) + 9)
def plan(done, only=None):
    """for every 60 fps picture: shot, time in shot, the rendered frames either side and how far between"""
    L = []
    for n, a, b in EDL:
        F = frames(done, n)
        for k in range(round(a * 60), round(b * 60)):
            if not F: L.append((k, n, 0., None, None, 0)); continue
            x = (k - round(a * 60)) / 2; i = max([q for q in F if q <= x + 1e-6], default=F[0]); j = min([q for q in F if q > x + 1e-6], default=i); L.append((k, n, x / 30, i, j, 0. if j == i else (x - i) / (j - i)))
    return L
def between(done, mid, L):
    import onnxruntime as ort; op = ort.SessionOptions(); op.intra_op_num_threads = int(os.environ.get("THREADS", 2)); net = ort.InferenceSession(os.environ["RIFE"], op); os.makedirs(mid, exist_ok=True); t0 = time.time(); c = {}; m = 0
    def f(p):
        if p not in c:
            if len(c) > 3: c.pop(next(iter(c)))
            im = cv2.imread(p); h, w = im.shape[:2]; c[p] = (cv2.copyMakeBorder(im, 0, -h % 64, 0, -w % 64, cv2.BORDER_REPLICATE)[..., ::-1].astype(f4) / 255).transpose(2, 0, 1)[None], h, w
        return c[p]
    for k, n, t, i, j, u in L:
        o = f"{mid}/{n}_{k:05d}.jpg"
        if i is None or u < .01 or j - i > 2 or os.path.exists(o): continue
        A, h, w = f(f"{done}/{n}_{i:04d}.png"); B = f(f"{done}/{n}_{j:04d}.png")[0]; r = net.run(None, dict(img0=A, img1=B, timestep=np.array([u], f4)))[0][0][:, :h, :w]; cv2.imwrite(o + ".tmp.jpg", (r.clip(0, 1) * 255 + .5).astype(np.uint8).transpose(1, 2, 0)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 97]); os.replace(o + ".tmp.jpg", o); m += 1
        if m % 100 == 1: print(m, n, round(time.time() - t0), flush=True)
VG = None
def picture(raw, done, mid, e, W=1080, H=1920):
    global VG
    k, n, t, i, j, u = e
    if i is None: return np.zeros((H, W, 3), np.uint8)
    o = f"{mid}/{n}_{k:05d}.jpg"; q = i if u < .5 else j; im = cv2.imread(o if u >= .01 and os.path.exists(o) else f"{done}/{n}_{q:04d}.png"); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC); im = cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 1.6), -.35, 0).astype(f4) / 255
    J = json.load(open(f"{raw}/{n}_{q:04d}.json"))
    if J.get("streak") or J.get("sparks"):
        if J.get("streak") and j != i: a, b = (np.array(json.load(open(f"{raw}/{n}_{z:04d}.json"))["R"]) for z in (i, j)); R = a * (1 - u) + b * u; Z = dict(J, sparks=None, R=R.tolist())
        else: Z = dict(J, sparks=None)
        D = np.load(f"{done}/{n}_{q:04d}.npz")["z"]; x = layer(Z, D, t, W, H)
        if J.get("sparks"): x = x + layer(dict(J, streak=None), D, t, W, H)
        im = lay(im, x[..., ::-1])
    if VG is None: y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; VG = (1 - .20 * np.clip((x * x * .55 + y * y * .75) - .35, 0, 1))[..., None].astype(f4)
    g = np.random.default_rng(k).normal(0, .0065, (H // 2, W // 2)).astype(f4); return ((im * VG + cv2.resize(g, (W, H))[..., None]).clip(0, 1) * 255 + .5).astype(np.uint8)
def _p(a): cv2.setNumThreads(1); return picture(*a).tobytes()
if __name__ == "__main__":
    raw, done, mid, out = sys.argv[1:5]; L = plan(done)
    if out == "between": between(done, mid, L); sys.exit()
    wav = sys.argv[5] if len(sys.argv) > 5 else None; a, b = (float(v) for v in sys.argv[6:8]) if len(sys.argv) > 7 else (0, END); L = [e for e in L if a * 60 <= e[0] < b * 60]; miss = sorted({e[1] for e in L if e[3] is None}); print(len(L), "pictures; missing:", " ".join(miss) or "none", flush=True)
    snd = ["-ss", str(a), "-t", str(b - a), "-i", wav, "-c:a", "aac", "-b:a", "256k"] if wav else []
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "60", "-i", "-", *snd[:6], "-c:v", "libx264", "-preset", os.environ.get("PRESET", "veryfast"), "-crf", os.environ.get("CRF", "18"), "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", *snd[6:], "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    from multiprocessing import Pool
    with Pool(int(os.environ.get("JOBS", 3))) as P:
        for d in P.imap(_p, ((raw, done, mid, e) for e in L), 4): p.stdin.write(d)
    p.stdin.close(); sys.exit(p.wait())
