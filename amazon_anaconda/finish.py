"""Rendered frames -> one clean 1080x1920 30 fps clip per shot, for the Remotion timeline. In-betweens are computed from the two rendered frames beside them.
usage: RIFE=<model.onnx> finish.py <framedir> <middir> <clipdir> [shots]"""
import sys, os, subprocess, numpy as np, cv2, onnxruntime as ort
from cut import EDL
raw, mid, out = sys.argv[1:4]; only = sys.argv[4].split(",") if len(sys.argv) > 4 else None; f4 = np.float32; os.makedirs(mid, exist_ok=True); os.makedirs(out, exist_ok=True)
op = ort.SessionOptions(); op.intra_op_num_threads = int(os.environ.get("THREADS", 4)); net = ort.InferenceSession(os.environ["RIFE"], op)
def ten(p): im = cv2.imread(p); h, w = im.shape[:2]; return (cv2.copyMakeBorder(im, 0, -h % 64, 0, -w % 64, cv2.BORDER_REPLICATE)[..., ::-1].astype(f4) / 255).transpose(2, 0, 1)[None], h, w
H, W = 1920, 1080; y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; VG = (1 - .17 * np.clip((x * x * .5 + y * y * .7) - .35, 0, 1))[..., None].astype(f4)
def lift(fs):
    """one brightening curve for the whole shot: dark shots are raised, bright ones left alone."""
    m = np.mean([cv2.imread(f"{raw}/{f:05d}.jpg", 0).mean() for f in fs[::max(1, len(fs) // 6)]]) / 255; return float(np.clip((.47 / m) ** .85, 1.06, 1.38))
def grade(im, k, gm=1.):
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); im = cv2.addWeighted(im, 1.42, cv2.GaussianBlur(im, (0, 0), 1.7), -.42, 0).astype(f4) / 255; im = im.clip(0, 1) * gm; im = np.where(im > .72, .72 + .28 * np.tanh((im - .72) / .28), im); im = im - .040 * np.sin(2 * np.pi * im); l = im.mean(2, keepdims=True); im = l + (im - l) * 1.16; g = cv2.resize(np.random.default_rng(k).normal(0, .006, (H // 2, W // 2)).astype(f4), (W, H))[..., None]; return ((im * VG + g).clip(0, 1) * 255 + .5).astype(np.uint8)
for n, a, b in EDL:
    if only and n not in only: continue
    f0, f1 = round(a * 30), round(b * 30); o = f"{out}/{n}.mp4"; have = [f for f in range(f0, f1) if os.path.exists(f"{raw}/{f:05d}.jpg")]
    if not have: print(n, "no frames"); continue
    gm = lift(have)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "13", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", o], stdin=subprocess.PIPE); gaps = 0
    for f in range(f0, f1):
        q = f"{raw}/{f:05d}.jpg"
        if not os.path.exists(q):
            i = max([h for h in have if h < f], default=have[0]); j = min([h for h in have if h > f], default=have[-1]); gaps += j - i > 2; q = f"{mid}/{f:05d}.jpg"
            if not os.path.exists(q): A, h, w = ten(f"{raw}/{i:05d}.jpg"); B = ten(f"{raw}/{j:05d}.jpg")[0]; r = net.run(None, dict(img0=A, img1=B, timestep=np.array([(f - i) / max(j - i, 1)], f4)))[0][0][:, :h, :w]; cv2.imwrite(q, (r.clip(0, 1) * 255 + .5).astype(np.uint8).transpose(1, 2, 0)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 97])
        p.stdin.write(grade(cv2.imread(q), f, gm).tobytes())
    p.stdin.close(); p.wait(); print(n, f1 - f0, "frames", "GAPS" if gaps else "ok", "gain %.2f" % gm, flush=True)
