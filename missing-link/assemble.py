"""usage: assemble.py framesdir out.mp4 [--step 3 --size 1080x1920 --crf 16]   joins the shots with 8-frame dissolves; the last shot dissolves into the first, so the film loops"""
import sys, os, argparse, subprocess, numpy as np, cv2
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('blender', '../village-dam/blender')]
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--step', type=int, default=1); ap.add_argument('--size', default='1080x1920'); ap.add_argument('--crf', default='16'); ap.add_argument('--rain', action='store_true', help='draw the rain here (leave out when speedup.py runs next: it draws it)'); a = ap.parse_args()
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blender')); import mlshots as S
import rain as R; n0 = 0
W, H = map(int, a.size.split('x')); names = list(S.SH); N = {k: round(S.SH[k][0] * S.OF) for k in names}; tot = sum(N.values()); X = 4
def load(k, f):
    if a.step > 1: f = min(max(round(f / a.step) * a.step, 0), (N[k] + 4) // a.step * a.step)
    p = f'{a.src}/{k}_{f + 100:04d}.png'; I = cv2.imread(p); assert I is not None, p; I = cv2.resize(I, (W, H), interpolation=cv2.INTER_LANCZOS4)
    if a.step == 1: I = cv2.addWeighted(I, 1.35, cv2.GaussianBlur(I, (0, 0), 1.6), -.35, 0)
    I = I.astype(np.float32); g = I @ np.float32([.0722, .7152, .2126]); return g[..., None] + (I - g[..., None]) * 1.10
ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', a.size, '-r', str(S.OF), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', a.crf, '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', a.out], stdin=subprocess.PIPE)
for i, k in enumerate(names):
    pv, nx = names[i - 1], names[(i + 1) % len(names)]
    for f in range(N[k]):
        I = load(k, f)
        if f < X: w = (f + X + .5) / (2 * X); I = I * w + load(pv, N[pv] + f) * (1 - w)
        elif f >= N[k] - X: w = (f - N[k] + X + .5) / (2 * X); I = I * (1 - w) + load(nx, f - N[k]) * w
        if a.rain: I = R.rain(I, n0 / S.OF, R.amount(n0))
        n0 += 1; ff.stdin.write(np.clip(I + .5, 0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); assert ff.wait() == 0; print('frames', tot, 'seconds', round(tot / S.OF, 2))
