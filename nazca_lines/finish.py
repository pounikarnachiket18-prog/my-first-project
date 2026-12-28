"""Rendered frames + the photograph -> one graded 1080x1920 30 fps clip per shot. Missing frames are computed from the two rendered ones beside them.
PROP=<dir of prop.py> lays the turning propeller into every frame.
usage: RIFE=<model.onnx> finish.py <framedir> <clipdir> <photo> [shots]"""
import sys, os, glob, json, subprocess, numpy as np, cv2, onnxruntime as ort
from cut import EDL
raw, out, photo = sys.argv[1:4]; only = sys.argv[4].split(",") if len(sys.argv) > 4 else None; f4 = np.float32; os.makedirs(out, exist_ok=True); W, H = 1080, 1920
op = ort.SessionOptions(); op.intra_op_num_threads = int(os.environ.get("THREADS", 4)); net = ort.InferenceSession(os.environ["RIFE"], op)
def ten(im): h, w = im.shape[:2]; return (cv2.copyMakeBorder(im, 0, -h % 64, 0, -w % 64, cv2.BORDER_REPLICATE)[..., ::-1].astype(f4) / 255).transpose(2, 0, 1)[None]
def enc(o): return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", o], stdin=subprocess.PIPE)
yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; VG = (1 - .13 * np.clip(xx * xx * .5 + yy * yy * .7 - .35, 0, 1))[..., None].astype(f4)
WARM = dict(a=(1., 1.10), b=(1., 1.10), c=(1., 1.10), d=(1., 1.12), e=(1.015, 1.10), h=(1.015, 1.10), o=(1.015, 1.10), m=(1.03, 1.18), n=(1.03, 1.15))          # warmth, colour; the plain gets a sandy tint
PR = os.environ.get("PROP")
def propeller(im, n, f, at):
    q = cv2.imread(f"{PR}/{n}_{f:04d}.png", cv2.IMREAD_UNCHANGED).astype(f4); x, y = at[str(f)]; q = q[:H - y, :W - x]; h, w = q.shape[:2]; a = q[..., 3:] / 255; q[..., :3] *= a; q = cv2.GaussianBlur(np.dstack([q[..., :3], a]), (0, 0), .9); a = q[..., 3:]; c = im[y:y + h, x:x + w]; c[:] = (c * (1 - a) + q[..., :3] + .5).clip(0, 255).astype(np.uint8); return im
def grade(im, k, lo, hi, gm, wa, sa):
    im = cv2.addWeighted(im, 1.40, cv2.GaussianBlur(im, (0, 0), 1.7), -.40, 0).astype(f4) / 255; im = np.clip((im - lo) / (hi - lo), 0, 1.2) ** gm; im = np.where(im > .80, .80 + .20 * np.tanh((im - .80) / .20), im); im = im - .028 * np.sin(2 * np.pi * im); l = im.mean(2, keepdims=True); im = (l + (im - l) * sa) * np.array([2 - wa, 1, wa], f4); return ((im * VG).clip(0, 1) * 255 + .5).astype(np.uint8)
for n, a, b in EDL:
    if only and n not in only: continue
    N = round(b * 30) - round(a * 30); p = enc(f"{out}/{n}.mp4")
    if n == "photo":
        im = cv2.rotate(cv2.imread(photo), cv2.ROTATE_90_CLOCKWISE).astype(f4); h, w = im.shape[:2]          # an aerial view has no "up": upright, the whole bird fits the tall frame
        for k in range(N): u = k / (N - 1); s = H / h * (1 + .05 * (1 - (1 - u) ** 2)); f = cv2.warpAffine(im, np.float32([[s, 0, W / 2 - s * 542], [0, s, H / 2 - s * h * .5]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); fl = np.exp(-k / 3.2); f = f * (1.06 + 1.0 * fl) + 140 * fl; p.stdin.write(f.clip(0, 255).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait(); print(n, N, flush=True); continue
    F = {int(q[-8:-4]): q for q in glob.glob(f"{raw}/{n}_????.jpg")}; have = sorted(F)
    if not have: print(n, "NO FRAMES"); p.stdin.close(); continue
    ref = np.stack([cv2.resize(cv2.imread(F[f]), (180, 320), interpolation=cv2.INTER_AREA) for f in have[::max(1, len(have) // 7)]]).astype(f4) / 255; lo, hi = np.percentile(ref, .4) * .85, np.percentile(ref, 99.7); hi = max(hi, .72); med = np.median(np.clip((ref - lo) / (hi - lo), 0, 1)); gm = float(np.clip(np.log(.52) / np.log(med), .62, 1.05)); wa, sa = WARM.get(n[0], (1.02, 1.12)); gap = 0; C = {}
    at = json.load(open(f"{PR}/{n}.json"))["at"] if PR and os.path.exists(f"{PR}/{n}.json") else {}
    for f in range(N):
        i = max([q for q in have if q <= f], default=have[0]); j = min([q for q in have if q >= f], default=have[-1]); C = {q: C[q] if q in C else cv2.imread(F[q]) for q in {i, j}}; im = C[i]
        if i < f < j: gap = max(gap, j - i); h, w = im.shape[:2]; im = (net.run(None, dict(img0=ten(C[i]), img1=ten(C[j]), timestep=np.array([(f - i) / (j - i)], f4)))[0][0][:, :h, :w].clip(0, 1) * 255 + .5).astype(np.uint8).transpose(1, 2, 0)[..., ::-1]
        im = cv2.resize(np.ascontiguousarray(im), (W, H), interpolation=cv2.INTER_LANCZOS4); im = propeller(im, n, f, at) if str(f) in at else im; p.stdin.write(grade(im, f, lo, hi, gm, wa, sa).tobytes())
    p.stdin.close(); p.wait(); print(n, N, "frames; widest gap", gap, "gamma %.2f" % gm, flush=True)
