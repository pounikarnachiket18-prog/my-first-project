"""usage: assemble.py framesdir out.mp4 [--step 1 --size 1080x1920 --crf 16 --part 1/1]
Joins the shots with 8-frame dissolves, adds the monsoon rain and writes a silent master."""
import sys, os, json, argparse, subprocess, numpy as np, cv2
H_ = os.path.dirname(os.path.abspath(__file__)); ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--step', type=int, default=1); ap.add_argument('--size', default='1080x1920'); ap.add_argument('--crf', default='16'); ap.add_argument('--part', default='1/1', help='i/n: only this slice, so slices can run in parallel and be joined with ffmpeg concat'); a = ap.parse_args()
T = json.load(open(H_ + '/timeline.json')); OF = T['fps']; names = [s[0] for s in T['shots']]; N = {k: round(l * OF) for k, l in T['shots']}; W, H = map(int, a.size.split('x')); X = 4
LIFT = dict(B=.80)      # gamma per shot: the gorge sits in shade
LAY = [(560, 1.5, .022, 1, 30), (240, 2.3, .040, 1, 36), (50, 3.4, .075, 2, 30)]      # drops, fall speed (frame heights/s), streak length, width, brightness
def rain(img, t, amt):
    if amt <= 0: return img
    k = W / 1080; M = np.zeros((H, W), np.float32)
    for i, (n, v, L, wd, b) in enumerate(LAY):
        q = np.random.RandomState(50 + i); x0, y0, vj, br = q.rand(n), q.rand(n), q.uniform(.88, 1.12, n), q.uniform(.45, 1., n); s = y0 + t * v * vj; c = np.floor(s); y = (s - c) * (1 + 2 * L) - L; x = (x0 + .618034 * c) % 1.; x = (x * 1.12 - .02) - .09 * y; layer = np.zeros((H, W), np.uint8)
        for X_, Y, B in zip(x, y, br): cv2.line(layer, (int(X_ * W * 16), int((Y - L) * H * 16)), (int((X_ - .09 * L * H / W) * W * 16), int(Y * H * 16)), int(255 * B), max(1, round(wd * k)), cv2.LINE_AA, 4)
        M += cv2.GaussianBlur(layer, (0, 0), .7 * k + .35 * i * k + .2).astype(np.float32) * (b / 255.)
    return np.clip(img + (M * amt)[..., None] * np.float32([1.05, 1., .96]), 0, 255)
def load(k, f, t):
    if a.step > 1: f = int(min(max(round(f / a.step) * a.step, 0), N[k] // a.step * a.step))
    p = f'{a.src}/{k}_{f + 100:04d}.png'; I = cv2.imread(p); assert I is not None, p; I = cv2.resize(I, (W, H), interpolation=cv2.INTER_LANCZOS4)
    if a.step == 1: I = cv2.addWeighted(I, 1.45, cv2.GaussianBlur(I, (0, 0), 1.5), -.45, 0)
    I = I.astype(np.float32)
    if k in LIFT: I = 255 * (I / 255) ** LIFT[k]
    g = I @ np.float32([.0722, .7152, .2126]); I = g[..., None] + (I - g[..., None]) * 1.06
    return rain(I, t, 1.) if k in T['rain'] else I
TOT = sum(N.values()); pi, pn = map(int, a.part.split('/')); LO, HI = TOT * (pi - 1) // pn, TOT * pi // pn
ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', a.size, '-r', str(OF), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', a.crf, '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', a.out], stdin=subprocess.PIPE); n = 0
for i, k in enumerate(names):
    for f in range(N[k]):
        if not LO <= n < HI: n += 1; continue
        t = n / OF; I = load(k, f, t)
        if f < X and i: w = (f + X + .5) / (2 * X); I = I * w + load(names[i - 1], N[names[i - 1]] + f, t) * (1 - w)
        elif f >= N[k] - X and i < len(names) - 1: w = (f - N[k] + X + .5) / (2 * X); I = I * (1 - w) + load(names[i + 1], f - N[k], t) * w
        ff.stdin.write(np.clip(I + .5, 0, 255).astype(np.uint8).tobytes()); n += 1
ff.stdin.close(); assert ff.wait() == 0; print('seconds', round((HI - LO) / OF, 2))
