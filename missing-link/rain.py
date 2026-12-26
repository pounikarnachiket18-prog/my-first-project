"""Falling rain for the monsoon shots, drawn on the finished picture so that it always falls at natural speed.
rain(img, t, a): img float BGR, t seconds, a 0..1 strength.   amount(f): strength at film frame f (follows the 8-frame dissolves)"""
import os, sys, numpy as np, cv2
_d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d + '/blender', _d + '/../village-dam/blender']; import mlshots as S
_n = [(k, round(v[0] * S.OF)) for k, v in S.SH.items()]; _e = np.cumsum([0] + [n for _, n in _n])
def amount(f):
    f = f % _e[-1]; i = int(np.searchsorted(_e, f, 'right') - 1); on = lambda j: float(_n[j % len(_n)][0] in S.RAIN); d0, d1 = f - _e[i], _e[i + 1] - f
    if d0 < 4: w = (d0 + 4.5) / 8; return on(i) * w + on(i - 1) * (1 - w)
    if d1 <= 4: w = (4.5 - d1) / 8; return on(i) * (1 - w) + on(i + 1) * w
    return on(i)
#  layers: drops, fall speed (frame heights/s), streak length (frame heights), width at 1080, brightness
LAY = [(700, 1.5, .024, 1, 58), (330, 2.3, .042, 2, 56), (70, 3.4, .080, 3, 44)]
def rain(img, t, a):
    if a <= 0: return img
    H, W = img.shape[:2]; k = W / 1080; M = np.zeros((H, W), np.float32)
    for i, (n, v, L, wd, b) in enumerate(LAY):
        q = np.random.RandomState(50 + i); x0, y0, vj, br = q.rand(n), q.rand(n), q.uniform(.88, 1.12, n), q.uniform(.45, 1., n); s = y0 + t * v * vj; c = np.floor(s); y = (s - c) * (1 + 2 * L) - L
        x = (x0 + .618034 * c) % 1.; x = (x * 1.12 - .02) - .09 * y; layer = np.zeros((H, W), np.uint8); sh = 4          # wind slant
        for X, Y, B in zip(x, y, br): cv2.line(layer, (int(X * W * 16), int((Y - L) * H * 16)), (int((X - .09 * L * H / W * 1.) * W * 16), int(Y * H * 16)), int(255 * B), max(1, round(wd * k)), cv2.LINE_AA, sh)
        M += cv2.GaussianBlur(layer, (0, 0), .7 * k + .35 * i * k + .2).astype(np.float32) * (b / 255.)
    g = cv2.blur(img @ np.float32([.0722, .7152, .2126]), (9, 9)); h = np.clip((g - 165) / 45, 0, 1)          # drops glint against the hills and read slightly darker against bright cloud
    return np.clip(img + (M * a * (1 - 1.5 * h))[..., None] * np.float32([1.05, 1., .96]), 0, 255)
