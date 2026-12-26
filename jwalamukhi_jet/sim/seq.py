"""Finish rendered frames in order: ash, cloud, lightning, smoke, scratched glass, display curve.
usage: seq.py <rawdir> <donedir> <plume dir> <shot,shot|all> [scale] [wait]     'wait' keeps watching until <rawdir>/END exists"""
import sys, os, json, glob, math, time, cv2, numpy as np
from comp import *
from smoke import *
from scipy.ndimage import gaussian_filter
cv2.setNumThreads(2); f4 = np.float32
@njit(fastmath=True, parallel=True)
def drift(d0, d1, w, u, h):
    """Between two saved moments: carry both along the rising gas, then blend."""
    a, b, c = d0.shape; o = np.zeros((a, b, c), np.float32)
    for i in prange(a):
        for j in range(b):
            for k in range(c):
                s = w[min(i // 2, a // 2 - 1), min(j // 2, b // 2 - 1), min(k // 2, c // 2 - 1)] * h; p = min(max(k - s * u, 0.), c - 1.001); q = min(max(k + s * (1 - u), 0.), c - 1.001); m = int(p); n = int(q); p -= m; q -= n
                o[i, j, k] = (d0[i, j, m] * (1 - p) + d0[i, j, m + 1] * p) * (1 - u) + (d1[i, j, n] * (1 - q) + d1[i, j, n + 1] * q) * u
    return o
class Ash:
    def __init__(s, d): s.d = d; s.n = len(glob.glob(d + "/p*.npz")); s.c = {}
    def get(s, i):
        if i not in s.c:
            if len(s.c) > 8: s.c.pop(next(iter(s.c)))
            z = np.load(f"{s.d}/p{i:04d}.npz"); s.c[i] = (even(z['d'].astype(f4)), z['T'].astype(f4), z['w'].astype(f4), float(z['cell']), z['org'])
        return s.c[i]
    def at(s, x):
        x = min(max(x, 0.), s.n - 1.001); i = int(x); a, b = s.get(i), s.get(i + 1); u = x - i; h = .36 / a[3]; return drift(a[0], b[0], a[2], u, h), drift(a[1], b[1], a[2], u, h), a[3], a[4]
CM = {}
def cmap(q): k = (q.get('seed', 7),); CM.setdefault(k, clouds(seed=k[0])['map'].astype(f4)); return CM[k]
def project(P, J, w, h): R = np.array(J['R']); q = (np.asarray(P, float).reshape(-1, 3) - np.array(J['cam'])) @ R; f = h / 2 / np.tan(np.radians(J['fov']) / 2); z = -q[:, 2]; return w / 2 + q[:, 0] / np.maximum(z, .01) * f, h / 2 - q[:, 1] / np.maximum(z, .01) * f, z, f
def volume(x, z, J, ash, N, scale, spp=2):
    if J.get('clouds') and J['clouds']['th'] > 3000: scale = min(scale, .3)                # soft ash haze holds no fine detail
    h, w = z.shape; H_, W_ = int(h * scale), int(w * scale); L = J['lights']; moon = np.array(L['moon'], float); moon /= np.linalg.norm(moon); mc, sk = np.array(L['mcol'], float), np.array(L['sky'], float); q = J.get('clouds'); fl = J.get('flash', 0.); S = []
    VV = np.array([c[:4] for c in CHAIN], float); FL = None
    if J.get('chain'):
        p = J.get('plume', 0.); K = [ash.at(p + o) for o in (0, 22, 44)]; cell = K[0][2]; O = np.array([*K[0][3], 2490.]); BB = np.stack([k[0] for k in K]); T = np.stack([k[1] for k in K]); VI = np.array([c[5] % 3 for c in CHAIN]); fire = 1.; lift = 18. * p
        g = lambda v: (np.array(v) - O) / cell; TM, TF, TB = (np.stack([shade(b, cell, np.array(l, float)) for b in BB]) for l in ([*moon, 0.], [*g((0, 0, 2760.)), 1.], [0., 0, 1., 0])); FL = np.zeros_like(TM[0])
        if fl > .01:
            sd = J['bolt']; r = np.random.default_rng(sd); S = bolts(sd, (r.uniform(-500, 500), -520., 6100.), (r.uniform(-450, 450), -700., 3350.)); c = np.stack(np.meshgrid(*[2. * np.arange(s) + .5 for s in FL.shape], indexing='ij'), -1) * cell + O
            for k in (12, 40, 68, 96, 120): r2 = ((c - S[0][0][k]) ** 2).sum(-1); FL += (fl * 4.5e5 / (r2 + 3.5e4) * np.exp(-.42 * shade(BB[0], cell, np.array([*g(S[0][0][k]), 1.])))).astype(f4)
    else:                                                  # no ash: one empty box far away; the mountains may still part the cloud
        cell = 34.; O = np.zeros(3); BB = np.zeros((1, 4, 4, 4), f4); T = BB; TM = TF = TB = np.zeros((1, 2, 2, 2), f4); FL = TM[0]; fire = 0.; lift = 0.; VV = VV if q and q.get('chain') else np.array([[1e7, 1e7, 0, 1.]]); VI = np.zeros(len(VV), int)
    if q: C, z0, th, ext, hole, cd, ct = cmap(q), q['z0'], q['th'], 22000., q.get('hole', 2700.), q.get('dens', 1.), np.array(q['tint'], float)
    else: C, z0, th, ext, hole, cd, ct = np.zeros((4, 4), f4), -9e5, 1., 1e4, 1., 1., np.ones(3)
    ty = np.tan(np.radians(J['fov']) / 2); tx = ty * w / h; cam = np.array(J['cam']); R = np.array(J['R']); o = 0; A = 0
    def run(zz, spp):
        dp = cv2.resize(zz, (W_, H_), interpolation=cv2.INTER_NEAREST).astype(f4); o = 0; A = 0
        for i in range(spp): a, b = march(VV, VI, dp, cam, R, tx, ty, BB, T, O, cell, TM, TF, TB, FL, N, C, z0, th, ext, moon, mc, sk, lift, fire, L.get('haze', 30000.), np.array(L['hcol'], float), hole, 5 + 11 * i, cd, ct); o = o + a / spp; A = A + b / spp
        # the ray offsets leave a fine weave: average it away where depth is continuous
        o, A = o.astype(f4), A.astype(f4); g = np.log(np.minimum(dp, 5e4) + 1); W = 0; so = 0; sa = 0; r = 2
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1): M_ = np.float32([[1, 0, dx], [0, 1, dy]]); sh = lambda v: cv2.warpAffine(v, M_, (W_, H_), borderMode=cv2.BORDER_REPLICATE, flags=cv2.INTER_NEAREST); k = np.exp(-(dx * dx + dy * dy) / 3.4) * np.exp(-np.minimum(np.abs(sh(g) - g) * 6, 30)) * np.exp(-np.abs(sh(A) - A) * 5); W = W + k; so = so + sh(o) * k[..., None]; sa = sa + sh(A) * k
        o, A = so / W[..., None], sa / W; return np.maximum(cv2.resize(o, (w, h), interpolation=cv2.INTER_CUBIC), 0), np.clip(cv2.resize(A, (w, h), interpolation=cv2.INTER_CUBIC), 0, 1)
    # the jet (or the flight deck) and what lies behind it are fogged separately and joined with a soft edge
    m = z < 320; ker = np.ones((15, 15), np.uint8)
    if m.any() and not m.all(): zf = np.where(m, 0, z).astype(f4); zf = np.where(m, np.maximum(cv2.dilate(zf, ker), 0), zf); zf = np.where(zf < 1, 5e4, zf)
    else: zf = z
    if q and q['th'] > 3000: zf = np.minimum(zf, 9000.).astype(f4)          # inside the ash nothing farther shows
    if m.any() and not m.all(): deep = cv2.erode(m.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0; zf = np.where(deep, 1., zf).astype(f4)   # never seen, do not trace
    o, A = run(zf, spp)
    if m.any():
        s = cv2.GaussianBlur(m.astype(f4), (0, 0), .8); s = np.clip((s - .12) / .76, 0, 1); s = s * s * (3 - 2 * s)
        if q and z[m].max() > 40 and cd > 0 and not J.get('chain'): zn = np.where(m, z, 320).astype(f4); zn = cv2.erode(zn, ker) * ~m + z * m; on, An = run(zn.astype(f4), 1)
        else: on, An = np.zeros_like(o), np.ones_like(A)
        o = o * (1 - s[..., None]) + on * s[..., None]; A = A * (1 - s) + An * s
    x = x * A[..., None] + o
    if S:
        ly = np.zeros((h, w), f4)
        for P, s in S:
            X, Y, Z, f = project(P, J, w, h); zi = z[np.clip(Y.astype(int), 0, h - 1), np.clip(X.astype(int), 0, w - 1)]
            for i in range(len(X) - 1):
                if zi[i] < Z[i] - 400: continue
                v = P[i] - cam; l = np.linalg.norm(v); v /= l; t = l - 900; od = 0.
                while t < l: od += ash_(BB[0], N, cam + v * t, O, cell, lift) * 60; t += 60
                cv2.line(ly, (int(X[i] * 8), int(Y[i] * 8)), (int(X[i + 1] * 8), int(Y[i + 1] * 8)), float(s * (1 - .5 * i / len(X)) * np.exp(-od * .8)), max(1, int(round(h / 900 * (1.6 if s == 1 else 1)))), cv2.LINE_AA, 3)
        x = x + ly[..., None] * fl * np.array([15., 18, 26])
    return x
from smoke import ash as _ash
def ash_(B, N, p, O, cell, lift): return _ash(B, N, p[0], p[1], p[2], O, cell, lift, False)
def dirs(J, w, h): ty = np.tan(np.radians(J['fov']) / 2); X, Y = np.meshgrid(((np.arange(w) + .5) / w * 2 - 1) * ty * w / h, (1 - (np.arange(h) + .5) / h * 2) * ty); return np.stack([X, Y, -np.ones_like(X)], -1) @ np.array(J['R']).T
def samp(N, x, y, z): return N[(x * 96).astype(int) % 96, (y * 96).astype(int) % 96, (z * 96).astype(int) % 96]
def tn(N, x, y, q):                                        # smooth 2-D slice of the noise, repeating every unit
    s = N[int(q * 96) % 96]; s = np.pad(s, 1, mode='wrap').astype(f4); return cv2.remap(s, ((x % 1) * 96 + 1).astype(f4), ((y % 1) * 96 + 1).astype(f4), cv2.INTER_LINEAR)
def smoke(x, z, J, N):
    q = J['smoke']; h, w = z.shape; d = np.minimum(z, 14.); D = dirs(J, w, h); t = q['t']; a = 0
    for i, r in enumerate((1.6, 2.8, 4.4, 6.6)): P = np.array(J['cam']) + D * r; a = a + np.clip((d - r) / 1.1 + .1, 0, 1) * np.clip(tn(N, (P[..., 0] + P[..., 1]) * .16 + t * .03 + i * .3, P[..., 2] * .20 - t * .05, .13 * i) * 1.5 - .25, 0, 1.2) * (1., 1.3, 1.7, 2.2)[i] / 6.2
    zz = (np.array(J['cam'])[2] + D[..., 2] * np.minimum(d, 4.)); A = np.exp(-q['d'] * d * (.35 + 1.5 * a)); lum = np.array(q['c'], f4) * (.55 + .5 * a[..., None]); return (x * A[..., None] + lum * (1 - A[..., None]) * .85).astype(f4)
SC = None
def scratch():
    global SC
    if SC is None:
        g = np.random.default_rng(8); n = 2048; s = np.zeros((n, n), f4)
        for _ in range(5200): p = g.random(2) * n; l = g.gamma(2., 14); a = g.normal(1.2, .75); q = p + l * np.array([math.cos(a), math.sin(a)]); cv2.line(s, tuple(int(v * 8) for v in p), tuple(int(v * 8) for v in q), float(g.uniform(.08, .6) ** 1.4), 1, cv2.LINE_AA, 3)
        p = g.integers(0, n, (26000, 2)); s[p[:, 0], p[:, 1]] = np.maximum(s[p[:, 0], p[:, 1]], .5 * g.random(26000)); SC = np.clip(s + .5 * cv2.GaussianBlur(s, (0, 0), 1.), 0, 1).astype(f4)
    return SC
def frost(x, z, J, N):
    """Glass blasted by ash: the view goes milky, every light smears, scratches catch the glare."""
    h, w = z.shape; o = np.clip((z - 6.) * 4, 0, 1).astype(f4); o = cv2.GaussianBlur(o, (0, 0), .7); M_ = np.linalg.inv(np.array(J['root'])); c = M_[:3, :3] @ np.array(J['cam']) + M_[:3, 3]; D = dirs(J, w, h) @ M_[:3, :3].T; k = (28.0 - c[0]) / np.maximum(D[..., 0], .05); y = c[1] + D[..., 1] * k; q = c[2] + D[..., 2] * k
    s = cv2.remap(scratch(), ((y * 900) % 2047).astype(f4), ((q * 900) % 2047).astype(f4), cv2.INTER_LINEAR); m = np.clip(.62 + .7 * (tn(N, y * .9, q * .9, .3) - .5) + .35 * (tn(N, y * 3.1, q * 3.1, .7) - .5), .15, 1); L = np.minimum(x, 30) * o[..., None]; g1, g2, g3 = (cv2.GaussianBlur(L, (0, 0), a * h) for a in (.0035, .016, .07)); v = .26 * L + .55 * g1 + .75 * g2 + .60 * g3; v = L * (1 - m[..., None]) + v * m[..., None]; v = v + (s * m)[..., None] * (.55 * g2 + 1.1 * g3 + np.array([.010, .013, .020])) + m[..., None] * np.array([.016, .021, .031]); return (x * (1 - o[..., None]) + v * o[..., None]).astype(f4)
def puffs(x, z, J, N):
    h, w = z.shape; Q = J['puffs'];
    if not Q: return x
    X, Y, Z, f = project([q[:3] for q in Q], J, w, h); yy, xx = np.mgrid[:h, :w].astype(f4)
    for i in np.argsort(-Z):
        r = Q[i][3] / Z[i] * f; u, v = (xx - X[i]) / r, (yy - Y[i]) / r; e = np.clip(1 - u * u - v * v, 0, 1); n = tn(N, u * .22 + i * .37, v * .22 + i * .61, .1 * i); a = 1.5 * Q[i][4] * np.clip(e * 1.5 - .9 * (1 - n), 0, 1) * np.clip((z - Z[i] + 2.) / 4., 0, 1); a = np.minimum(a, .9); x = x * (1 - a[..., None]) + a[..., None] * np.array([.30, .33, .42], f4) * (.6 + .5 * n[..., None] - .25 * v[..., None])
    return x.astype(f4)
def finish(x, ex): y = agx(bloom(x * 2 ** ex)); return np.clip(y, 0, 1)
def frame(b, z, J, ash, N, scale=.5):
    x = b.astype(f4)
    if J.get('clouds') or J.get('chain'): x = volume(x, z, J, ash, N, scale).astype(f4)
    for k, fn in (('puffs', puffs), ('smoke', smoke), ('frost', frost)):
        if J.get(k): x = fn(x, z, J, N)
    return finish(x, J['exposure'])
if __name__ == "__main__":
    import math; a = sys.argv; raw, out = a[1], a[2]; os.makedirs(out, exist_ok=True); ash = Ash(a[3]); N = noise3(os.path.join(a[3], "..", "n3.npy")); only = None if a[4] == "all" else a[4].split(","); sc = float(a[5]) if len(a) > 5 else .5; wait = len(a) > 6
    while True:
        end = os.path.exists(raw + "/END"); todo = [p for p in sorted(glob.glob(raw + "/*.json")) if (only is None or os.path.basename(p).rsplit("_", 1)[0] in only) and not os.path.exists(f"{out}/{os.path.basename(p)[:-5]}.png")]
        for p in todo:
            t = time.time(); J = json.load(open(p)); n = os.path.basename(p)[:-5]; b, z = read(p[:-5] + ".exr"); y = frame(b, z, J, ash, N, sc); np.savez_compressed(f"{out}/{n}.npz", z=cv2.resize(np.minimum(z, 6e4).astype(f4), None, fx=.5, fy=.5, interpolation=cv2.INTER_NEAREST)); cv2.imwrite(f"{out}/{n}.tmp.png", (y[..., ::-1] * 255 + .5).astype(np.uint8)); os.replace(f"{out}/{n}.tmp.png", f"{out}/{n}.png"); print(n, round(time.time() - t, 1), flush=True)
        if not wait or (end and not todo): break
        if not todo: time.sleep(5)
