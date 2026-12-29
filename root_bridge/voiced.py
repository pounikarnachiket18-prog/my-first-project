"""Frames -> graded clips cut to the voiceover. Every output frame is made at its own moment, so changed speeds stay smooth.
usage: RIFE=<model.onnx> THREADS=1 voiced.py <framedir> <clipdir> <shot>"""
_s = open(__file__.replace("voiced.py", "finish.py")).read().split("for n, a, b in EDL:")[0]; exec(_s)
from voiced_cut import CUT, TO
n, a, b, t0, t1 = next((*c, e) for c, e in zip(CUT, TO) if c[0] == only[0]); k0, k1 = round(t0 * 30), round(t1 * 30); F = {int(q[-8:-4]): q for q in glob.glob(f"{raw}/{n}_????.jpg")}; have = sorted(F); C = {}
p = enc(f"{out}/{n}.mp4"); wet = n in RAIN; wa, sa, mid = LOOK["rain" if wet else "sun"]; ref = np.stack([cv2.resize(cv2.imread(F[f]), (180, 320), interpolation=cv2.INTER_AREA) for f in have[::max(1, len(have) // 7)]]).astype(f4) / 255; lo, hi = np.percentile(ref, .4) * .85, max(np.percentile(ref, 99.7), .72); med = np.median(np.clip((ref - lo) / (hi - lo), 0, 1)); gm = float(np.clip(np.log(mid) / np.log(med), .74, 1.15)); gap = 0
for k in range(k0, k1):
    s = min((a + (k - k0) / (k1 - k0) * (b - a)) * 30, have[-1]); i = max([q for q in have if q <= s + .08], default=have[0]); j = min([q for q in have if q >= s - .08], default=have[-1]); C = {q: C[q] if q in C else cv2.imread(F[q]) for q in {i, j}}; im = C[i]
    if i < j: gap = max(gap, j - i); h, w = im.shape[:2]; im = (net.run(None, dict(img0=ten(C[i]), img1=ten(C[j]), timestep=np.array([(s - i) / (j - i)], f4)))[0][0][:, :h, :w].clip(0, 1) * 255 + .5).astype(np.uint8).transpose(1, 2, 0)[..., ::-1]
    p.stdin.write(grade(cv2.resize(np.ascontiguousarray(im), (W, H), interpolation=cv2.INTER_LANCZOS4), k, lo, hi, gm, wa, sa, wet).tobytes())
p.stdin.close(); p.wait(); print(n, k1 - k0, "frames; widest gap", gap, "gamma %.2f" % gm, flush=True)
