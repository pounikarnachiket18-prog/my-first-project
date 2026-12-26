"""Fast things that must not be blended between frames: rushing ash and electric sparks, drawn straight onto the 60 fps picture."""
import numpy as np, cv2, math
from functools import lru_cache
f4 = np.float32
def proj(P, J, w, h): R = np.array(J['R']); q = (np.asarray(P, float).reshape(-1, 3) - np.array(J['cam'])) @ R; f = h / 2 / math.tan(math.radians(J['fov']) / 2); z = -q[:, 2]; zz = np.maximum(z, .02); return w / 2 + q[:, 0] / zz * f, h / 2 - q[:, 1] / zz * f, z, f
@lru_cache(4)
def dust(n): g = np.random.default_rng(12); return g.random((n, 3)), g.uniform(.25, 1., n), g.uniform(.85, 1.15, n)
def layer(J, Z, t, w, h):
    """J: notes of the nearest rendered frame; Z: its depth; t: seconds into the shot. Returns light to add, h x w x 3."""
    L = np.zeros((h, w, 3), f4); dz = lambda x, y: Z[np.clip((y / h * Z.shape[0]).astype(int), 0, Z.shape[0] - 1), np.clip((x / w * Z.shape[1]).astype(int), 0, Z.shape[1] - 1)]
    q = J.get('streak')
    if q:
        v = np.array(q['v'], float); sp = np.linalg.norm(v); d = v / sp; a = np.cross(d, (0, 0, 1.)); a /= np.linalg.norm(a); b = np.cross(d, a); S, br, vs = dust(q['n']); X = 130.; Y = 34.; s = ((S[:, 0] * X + sp * vs * t) % X) - X / 2; c = np.array(J['cam']); P = c + d * s[:, None] + a * ((S[:, 1] - .5) * Y)[:, None] + b * ((S[:, 2] - .5) * Y)[:, None]; e = v * (.75 / 60) ; x0, y0, z0, f = proj(P - e / 2, J, w, h); x1, y1, z1, _ = proj(P + e / 2, J, w, h); ok = (z0 > .8) & (z1 > .8); ok &= (np.maximum(x0, x1) > -50) & (np.minimum(x0, x1) < w + 50) & (np.maximum(y0, y1) > -50) & (np.minimum(y0, y1) < h + 50); zd = dz((x0 + x1) / 2, (y0 + y1) / 2); ok &= (z0 + z1) / 2 < zd - .2; one = np.zeros((h, w), f4)
        for i in np.nonzero(ok)[0]:
            l = math.hypot(x1[i] - x0[i], y1[i] - y0[i]); wd = f * .012 / z0[i]; A = br[i] * min(1., 9. / (l * .22 + 4)) * min(1., wd + .28) * min(1., z0[i] / 6); m = np.zeros((1, 1)); cv2.line(one, (int(x0[i] * 8), int(y0[i] * 8)), (int(x1[i] * 8), int(y1[i] * 8)), float(A), max(1, min(4, int(round(wd)))), cv2.LINE_AA, 3)
        one = cv2.GaussianBlur(one, (0, 0), h / 1900); L += one[..., None] * np.array(q['c'], f4) * .42
    for sp in ([J['sparks']] if J.get('sparks') else []):
        core = np.zeros((h, w), f4); k = h / 1920; fl = .75 + .25 * math.sin(t * 97) * math.sin(t * 61 + 1)
        for s in sp:
            x, y, z, _ = proj(s['p'], J, w, h); zd = dz(x, y)
            for i in range(len(x) - 1):
                if z[i] < .2 or z[i] > zd[i] + .25: continue
                cv2.line(core, (int(x[i] * 8), int(y[i] * 8)), (int(x[i + 1] * 8), int(y[i + 1] * 8)), float(s['a'] * (1 - .45 * i / len(x))), max(1, int(round(3.4 * k * (.6 + .6 * s['a'])))), cv2.LINE_AA, 3)
        c = cv2.GaussianBlur(core, (0, 0), 1.2 * k + .3); g1 = cv2.GaussianBlur(core, (0, 0), 7 * k); g2 = cv2.GaussianBlur(core, (0, 0), 30 * k); L += fl * (c[..., None] * np.array([1.0, 1.15, 1.35], f4) + g1[..., None] * np.array([.55, .85, 2.1], f4) * 1.5 + g2[..., None] * np.array([.30, .50, 1.6], f4) * 1.7)
    return L
def lay(img, L): return 1 - (1 - np.clip(img, 0, 1)) * np.exp(-1.25 * np.maximum(L, 0))
