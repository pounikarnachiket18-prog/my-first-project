"""Rendered frames -> one graded 1080x1920 30 fps clip per shot. Missing frames are computed from the two rendered ones beside them; the rain is drawn on every single frame.
usage: RIFE=<model.onnx> finish.py <framedir> <clipdir> [shots]"""
import sys, os, glob, subprocess, numpy as np, cv2, onnxruntime as ort
from cut import EDL
raw, out = sys.argv[1:3]; only = sys.argv[3].split(",") if len(sys.argv) > 3 else None; f4 = np.float32; os.makedirs(out, exist_ok=True); W, H = 1080, 1920
op = ort.SessionOptions(); op.intra_op_num_threads = int(os.environ.get("THREADS", 4)); net = ort.InferenceSession(os.environ["RIFE"], op)
def ten(im): h, w = im.shape[:2]; return (cv2.copyMakeBorder(im, 0, -h % 64, 0, -w % 64, cv2.BORDER_REPLICATE)[..., ::-1].astype(f4) / 255).transpose(2, 0, 1)[None]
def enc(o): return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", o], stdin=subprocess.PIPE)
yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; VG = (1 - .15 * np.clip(xx * xx * .5 + yy * yy * .7 - .35, 0, 1))[..., None].astype(f4)
RAIN = set("a_smash c_rain d_swept l_under".split()); LOOK = dict(rain=(1.000, 1.00, .47), sun=(1.022, 1.18, .40))     # warmth, colour, middle brightness
G = np.random.default_rng(4); NR = 620; rx, ry, rz = G.random(NR) * 1.3 - .15, G.random(NR), G.random(NR) ** 1.6                 # rz 0 far .. 1 near
def rain(im, f):
    lay = np.zeros((H, W), np.uint8); sp = 70 + 150 * rz; ln = 26 + 120 * rz; y = (ry * (H + 300) + f * sp) % (H + 300) - 150; x = rx * W - (y / H) * 90 * (.5 + rz)
    for i in range(NR): cv2.line(lay, (int(x[i] * 16), int(y[i] * 16)), (int((x[i] - ln[i] * .075) * 16), int((y[i] + ln[i]) * 16)), int(60 + 95 * rz[i] * .8), 1 + (rz[i] > .72), cv2.LINE_AA, 4)
    a = cv2.GaussianBlur(lay, (0, 0), .8).astype(f4)[..., None] / 255 * .62; return im * (1 - a) + np.array([236, 232, 226], f4) * a
def grade(im, k, lo, hi, gm, wa, sa, wet):
    im = cv2.addWeighted(im, 1.40, cv2.GaussianBlur(im, (0, 0), 1.7), -.40, 0).astype(f4) / 255; im = np.clip((im - lo) / (hi - lo), 0, 1.2) ** gm; im = np.where(im > .80, .80 + .20 * np.tanh((im - .80) / .20), im); im = im - .030 * np.sin(2 * np.pi * im); l = im.mean(2, keepdims=True); im = (l + (im - l) * sa) * np.array([2 - wa, 1, wa], f4); im = im * VG * 255; im = rain(im, k) if wet else im; return (im.clip(0, 255) + .5).astype(np.uint8)
for n, a, b in EDL:
    if only and n not in only: continue
    N = round(b * 30) - round(a * 30); F = {int(q[-8:-4]): q for q in glob.glob(f"{raw}/{n}_????.jpg")}; have = sorted(F)
    if not have: print(n, "NO FRAMES"); continue
    p = enc(f"{out}/{n}.mp4"); wet = n in RAIN; wa, sa, mid = LOOK["rain" if wet else "sun"]; ref = np.stack([cv2.resize(cv2.imread(F[f]), (180, 320), interpolation=cv2.INTER_AREA) for f in have[::max(1, len(have) // 7)]]).astype(f4) / 255; lo, hi = np.percentile(ref, .4) * .85, max(np.percentile(ref, 99.7), .72); med = np.median(np.clip((ref - lo) / (hi - lo), 0, 1)); gm = float(np.clip(np.log(mid) / np.log(med), .74, 1.15)); gap = 0; C = {}
    for f in range(N):
        i = max([q for q in have if q <= f], default=have[0]); j = min([q for q in have if q >= f], default=have[-1]); C = {q: C[q] if q in C else cv2.imread(F[q]) for q in {i, j}}; im = C[i]
        if i < f < j: gap = max(gap, j - i); h, w = im.shape[:2]; im = (net.run(None, dict(img0=ten(C[i]), img1=ten(C[j]), timestep=np.array([(f - i) / (j - i)], f4)))[0][0][:, :h, :w].clip(0, 1) * 255 + .5).astype(np.uint8).transpose(1, 2, 0)[..., ::-1]
        im = cv2.resize(np.ascontiguousarray(im), (W, H), interpolation=cv2.INTER_LANCZOS4); p.stdin.write(grade(im, f, lo, hi, gm, wa, sa, wet).tobytes())
    p.stdin.close(); p.wait(); print(n, N, "frames; widest gap", gap, "gamma %.2f" % gm, flush=True)
