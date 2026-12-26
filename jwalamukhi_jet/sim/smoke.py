"""Volume renderer for ash and cloud, laid over a Cycles picture using its depth.
Ash comes from plume.py; the sea of clouds is grown from noise. Lit by the moon, the crater, hot gas and lightning."""
import sys, os, json, numpy as np, time
from numba import njit, prange
f4 = np.float32
def _worley(n, c, seed):
    g = np.random.default_rng(seed); P = g.random((c, c, c, 3)); a = (np.arange(n) + .5) / n * c; r = np.full((n, n, n), 9., f4); I = np.floor(a).astype(int); X, Y, Z = np.meshgrid(a, a, a, indexing='ij'); i, j, k = np.meshgrid(I, I, I, indexing='ij')
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1): q = P[(i + dx) % c, (j + dy) % c, (k + dz) % c]; r = np.minimum(r, (i + dx + q[..., 0] - X) ** 2 + (j + dy + q[..., 1] - Y) ** 2 + (k + dz + q[..., 2] - Z) ** 2)
    return np.clip(1 - np.sqrt(r), 0, 1).astype(f4)
def noise3(path, n=96):
    """Tileable billow noise: round lobes on round lobes, mean about .5"""
    if os.path.exists(path): return np.load(path)
    w = sum(a * _worley(n, c, c) for c, a in ((5, .54), (11, .28), (23, .18))); lo, hi = np.percentile(w, (1, 99)); w = np.clip((w - lo) / (hi - lo), 0, 1).astype(f4); np.save(path, w); return w
@njit(fastmath=True, inline='always')
def wrap(f, x, y, z):
    n = f.shape[0]; i = np.floor(x); j = np.floor(y); k = np.floor(z); u = x - i; v = y - j; w = z - k; i = int(i) % n; j = int(j) % n; k = int(k) % n; I = (i + 1) % n; J = (j + 1) % n; K = (k + 1) % n
    return ((f[i, j, k] * (1 - w) + f[i, j, K] * w) * (1 - v) + (f[i, J, k] * (1 - w) + f[i, J, K] * w) * v) * (1 - u) + ((f[I, j, k] * (1 - w) + f[I, j, K] * w) * (1 - v) + (f[I, J, k] * (1 - w) + f[I, J, K] * w) * v) * u
@njit(fastmath=True, inline='always')
def tri(f, x, y, z):
    a, b, c = f.shape
    if x < 0 or y < 0 or z < 0 or x > a - 1.001 or y > b - 1.001 or z > c - 1.001: return 0.
    i = int(x); j = int(y); k = int(z); u = x - i; v = y - j; w = z - k
    return ((f[i, j, k] * (1 - w) + f[i, j, k + 1] * w) * (1 - v) + (f[i, j + 1, k] * (1 - w) + f[i, j + 1, k + 1] * w) * v) * (1 - u) + ((f[i + 1, j, k] * (1 - w) + f[i + 1, j, k + 1] * w) * (1 - v) + (f[i + 1, j + 1, k] * (1 - w) + f[i + 1, j + 1, k + 1] * w) * v) * u
@njit(fastmath=True, inline='always')
def ss(a, b, x): t = min(max((x - a) / (b - a), 0.), 1.); return t * t * (3 - 2 * t)
@njit(fastmath=True, inline='always')
def ash(B, N, x, y, z, O, cell, lift, fine):
    """Extinction per metre. B is the simulated ash, already evened out with height; noise adds the small lobes the grid cannot hold."""
    b = tri(B, (x - O[0]) / cell - .5, (y - O[1]) / cell - .5, (z - O[2]) / cell - .5)
    if b < .02: return 0.
    q = z - lift; n = .62 * wrap(N, x * .125, y * .125, q * .125); n += (.38 * wrap(N, x * .41 + 9, y * .41, q * .41) if fine else .19); return .060 * ss(.0, .26, b - .95 * (1 - n) * (1 - .50 * b))
@njit(fastmath=True, inline='always')
def cloud(C, N, x, y, z, z0, th, ext, fine):
    """Cloud sea: C holds how high the tops reach over a repeating square of side ext."""
    if z > z0 + th or z < z0 - 260: return 0.
    m = C.shape[0]; u = x / ext * m; v = y / ext * m; i = int(np.floor(u)); j = int(np.floor(v)); p = u - i; q = v - j; i %= m; j %= m; I = (i + 1) % m; J = (j + 1) % m; t = (C[i, j] * (1 - q) + C[i, J] * q) * (1 - p) + (C[I, j] * (1 - q) + C[I, J] * q) * p; b = t - (z - z0) / th
    if b < -.02: return 0.
    n = .64 * wrap(N, x * .075, y * .075, z * .075); n += (.36 * wrap(N, x * .26, y * .26, z * .26) if fine else .18); return .020 * ss(0., .22, b - .34 * (1 - n))
@njit(fastmath=True, parallel=True)
def shade(B, cell, L):
    """How much light from direction L (or, if L[3] > 0, from the point L[:3]) reaches each cell. Grid units."""
    a, b, c = B.shape; r = np.zeros((a // 2, b // 2, c // 2), np.float32)
    for i in prange(a // 2):
        for j in range(b // 2):
            for k in range(c // 2):
                x = 2. * i + .5; y = 2. * j + .5; z = 2. * k + .5; dx, dy, dz = L[0], L[1], L[2]; far = 1e9
                if L[3] > 0: dx -= x; dy -= y; dz -= z; far = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-3; dx /= far; dy /= far; dz /= far
                s = 0.; st = 1.6; t = 1.2
                while t < far and s < 9.:
                    X = x + dx * t; Y = y + dy * t; Z = z + dz * t
                    if X < 0 or Y < 0 or Z < 0 or X > a - 1 or Y > b - 1 or Z > c - 1: break
                    s += .048 * ss(.22, .60, tri(B, X, Y, Z)) * st * cell; t += st; st = min(st * 1.12, 5.)
                r[i, j, k] = s
    return r
@njit(fastmath=True, parallel=True)
def march(V, VI, dep, cam, R, tx, ty, B, H, O, cell, TM, TF, TB, flash, N, C, z0, th, ext, moon, mcol, sky, lift, fire, haze, hcol, hole, seed, cdens, ctint):
    h, w = dep.shape; A = np.ones((h, w), np.float32); out = np.zeros((h, w, 3), np.float32); _, bx, by, bz = B.shape; nv = len(VI)
    for r in prange(h):
        for c in range(w):
            u = ((c + .5) / w * 2 - 1) * tx; v = (1 - (r + .5) / h * 2) * ty; d0 = R[0, 0] * u + R[0, 1] * v - R[0, 2]; d1 = R[1, 0] * u + R[1, 1] * v - R[1, 2]; d2 = R[2, 0] * u + R[2, 1] * v - R[2, 2]; ln = np.sqrt(d0 * d0 + d1 * d1 + d2 * d2); d0 /= ln; d1 /= ln; d2 /= ln
            far = min(dep[r, c] * ln, 46000.); T = 1.; e0 = e1 = e2 = 0.; j = ((c * 73 + r * 151 + (c * r) % 97 + seed * 37) * 0.61803398875) % 1.; ca = d0 * moon[0] + d1 * moon[1] + d2 * moon[2]; ph = .55 + .75 * max(ca, 0.) ** 6 + .25 * ca * ca; t = 6. + j * 20; zt = z0 + th
            while t < far:
                x = cam[0] + d0 * t; y = cam[1] + d1 * t; z = cam[2] + d2 * t; st = max(12., .0042 * t); s = 0.; k = 0.
                inc = z < zt and z > z0 - 260; hit = -1; lx = ly = lz = gx = gy = gz = 0.; near = far
                for i in range(nv):                          # which column are we in, or how far to the next
                    q = V[i, 3]; X = (x - V[i, 0]) / q; Y = (y - V[i, 1]) / q; Z = (z - V[i, 2]) / q; e = (X - O[0]) / cell - .5; f = (Y - O[1]) / cell - .5; g = (Z - O[2]) / cell - .5
                    if e > 0 and f > 0 and g > 0 and e < bx - 1 and f < by - 1 and g < bz - 1:
                        near = t; p = tri(B[VI[i]], e, f, g)
                        if p > .015 or hit < 0: hit = i; lx = X; ly = Y; lz = Z; gx = e; gy = f; gz = g
                        if p > .015: break
                    else:
                        a = -1e9; b = 1e9
                        for (o, dd, lo, hi) in ((X, d0, O[0], O[0] + bx * cell), (Y, d1, O[1], O[1] + by * cell), (Z, d2, O[2], O[2] + bz * cell)):
                            dd = dd if abs(dd) > 1e-7 else 1e-7; p = (lo - o) / dd * q; o2 = (hi - o) / dd * q; a = max(a, min(p, o2)); b = min(b, max(p, o2))
                        if a < b and b > cell: near = min(near, t + max(a, 0.) + cell * .6 * q)
                if hit < 0 and not inc:                      # jump to whichever region comes next
                    n = min(far, near)
                    if d2 < 0 and z > zt: n = min(n, t + (zt - z) / d2)
                    if d2 > 0 and z < z0 - 260: n = min(n, t + (z0 - 260 - z) / d2)
                    t = max(n, t) + st * (.05 + j); continue
                if hit >= 0: vi = VI[hit]; sc = V[hit, 3]; s = ash(B[vi], N, lx, ly, lz, O, cell, lift, True) / sc; st = st if tri(B[vi], gx, gy, gz) > .015 else max(st, cell * .8 * sc)
                if inc:
                    k = cdens * cloud(C, N, x, y, z, z0, th, ext, True)
                    if k > 0:
                        p = 900 * (wrap(N, x * .012, y * .012, 3.) - .5)
                        for i in range(nv): q = hole * V[i, 3] * (1. if i == 0 else .72); k *= ss(q, q * 1.5, np.sqrt((x - V[i, 0]) ** 2 + (y - V[i, 1]) ** 2) + p)
                if s + k > 1e-5:
                    l0 = l1 = l2 = 0.
                    if s > 0:
                        hx = gx * .5; hy = gy * .5; hz = gz * .5; q = tri(TM[vi], hx, hy, hz); m = 0.                         # fine self-shadow keeps every small lobe crisp
                        for g in (16., 42.): m += ash(B[vi], N, lx + moon[0] * g, ly + moon[1] * g, lz + moon[2] * g, O, cell, lift, g < 20) * (24. if g < 20 else 30.)
                        q += m * .8; lm = (.62 * np.exp(-q) + .30 * np.exp(-q * .22) + .08 * np.exp(-q * .05)) * ph; zz = lz - O[2]; up = ss(-400., 5000., zz); am = .12 + .7 * np.exp(-tri(TB[vi], hx, hy, hz) * .35); ab = .25
                        l0 = ab * (mcol[0] * lm + sky[0] * am); l1 = ab * (mcol[1] * lm + sky[1] * am); l2 = ab * (mcol[2] * lm + sky[2] * am); rr = lx * lx + ly * ly + (zz + 60) ** 2; q = tri(TF[vi], hx, hy, hz) + m * .35; f = fire * (.55 * np.exp(-q * .55) + .45 * np.exp(-q * .10)) * 8.5e5 / (rr + 2.2e5); l0 += f; l1 += f * .27; l2 += f * .035
                        hot = tri(H[vi], gx, gy, gz); g = ss(.16, .85, hot - .30 * wrap(N, lx * .16, ly * .16, (lz - lift) * .16) + .08); f = fire * 3.6 * g * g; l0 += f; l1 += f * (.13 + .17 * g); l2 += f * (.008 + .03 * g); q = tri(flash, hx, hy, hz) if hit == 0 else 0.; l0 += q * .62; l1 += q * .74; l2 += q
                    if k > 0:
                        q = 0.; g = 14.; a = 16.
                        for i in range(6): q += cloud(C, N, x + moon[0] * g, y + moon[1] * g, z + moon[2] * g, z0, th, ext, i < 2) * a * cdens; a *= 1.7; g += a
                        lm = (.72 * np.exp(-q) + .20 * np.exp(-q * .25) + .05 * np.exp(-q * .06)) * ph * (1 - .45 * np.exp(-k * 160)); am = .10 + .75 * ss(-.1, .9, (z - z0) / th) ** 1.5; f = 0.
                        for i in range(nv): f += V[i, 3] / ((x - V[i, 0]) ** 2 + (y - V[i, 1]) ** 2 + 2e6 + (z - 2700.) ** 2)
                        f *= fire * 1.1e6 * (.4 + .6 * np.exp(-q * .3)); w1 = k / (s + k); w0 = 1 - w1; l0 = l0 * w0 + w1 * .54 * ctint[0] * (mcol[0] * lm + sky[0] * am + f); l1 = l1 * w0 + w1 * .62 * ctint[1] * (mcol[1] * lm + sky[1] * am + f * .30); l2 = l2 * w0 + w1 * .62 * ctint[2] * (mcol[2] * lm + sky[2] * am + f * .06)
                    fg = np.exp(-t / haze); l0 = l0 * fg + hcol[0] * (1 - fg); l1 = l1 * fg + hcol[1] * (1 - fg); l2 = l2 * fg + hcol[2] * (1 - fg); a = 1 - np.exp(-(s + k) * st); e0 += T * a * l0; e1 += T * a * l1; e2 += T * a * l2; T *= 1 - a
                    if T < .012: T = 0.; break
                t += st
            A[r, c] = T; out[r, c, 0] = e0; out[r, c, 1] = e1; out[r, c, 2] = e2
    return out, A
def look(pos, target):
    f = np.subtract(target, pos).astype(float); f /= np.linalg.norm(f); s = np.cross(f, (0, 0, 1.)); s /= np.linalg.norm(s); u = np.cross(s, f); return np.stack([s, u, -f], 1)
def agx(x):
    """AgX display curve (fitted), with a little extra punch."""
    A = np.array([[.842479062253094, .0784335999999992, .0792237451477643], [.0423282422610123, .878468636469772, .0791661274605434], [.0423756549057051, .0784336, .879142973793104]]); B = np.linalg.inv(A); v = np.clip(x @ A.T, 1e-10, None); v = np.clip((np.log2(v) + 12.47393) / 16.5, 0, 1); v = 15.5 * v ** 6 - 40.14 * v ** 5 + 31.96 * v ** 4 - 6.868 * v ** 3 + .4298 * v ** 2 + .1191 * v - .00232; v = np.clip(v, 0, 1); L = (v @ [.2126, .7152, .0722])[..., None]; v = np.clip(v, 1e-6, 1) ** 1.22; L = L ** 1.22; v = L + 1.28 * (v - L); return np.clip(np.clip(v @ B.T, 0, None), 0, 1)
def bolts(seed, a, b, n=7):
    """Main stroke and branches as polylines with a strength."""
    g = np.random.default_rng(seed); O = []
    def run(p, q, s, dep):
        P = [np.array(p, float), np.array(q, float)]
        for i in range(7): Q = [P[0]]; [Q.extend([(u + v) / 2 + g.normal(0, 1, 3) * np.linalg.norm(v - u) * .105, v]) for u, v in zip(P, P[1:])]; P = Q
        O.append((np.array(P), s))
        if dep:
            for _ in range(n if dep == 2 else 3): i = int(g.integers(8, 120)); d = np.subtract(q, p); l = np.linalg.norm(d); d = d / l + g.normal(0, .55, 3); run(P[i], P[i] + d / np.linalg.norm(d) * l * g.uniform(.12, .4), s * .38, dep - 1)
    run(a, b, 1., 2); return O
def bloom(x, amt=1.):
    import cv2; h = x.shape[0]; hi = np.minimum(np.maximum(x - .8, 0), 14.).astype(f4); r = 0
    for s, a in ((.004, .30), (.014, .16), (.045, .085), (.12, .05)): r = r + a * cv2.GaussianBlur(hi, (0, 0), s * h)
    return x + amt * r
def even(d):
    """Ash thins as it climbs; bring the upper column back to a solid body and fade the box edges."""
    n = d.shape[2]; zz = np.arange(n) / n; B = np.minimum(np.clip(d / (.60 * np.exp(-3.2 * zz) + .035), 0, 1.6) ** .8, 1.).astype(f4); e = np.minimum(np.minimum.outer(np.minimum(np.arange(d.shape[0]), np.arange(d.shape[0])[::-1]), np.minimum(np.arange(d.shape[1]), np.arange(d.shape[1])[::-1])) / 9., 1.); B *= e[:, :, None].astype(f4); B[:, :, -14:] *= np.linspace(1, 0, 14, dtype=f4); return B
def render(base, depth, cam, target, fov, plume, noise, lights, exposure=.75, clouds=None, fire=1., flash=0., strike=None, lift=0., seed=0, spp=1, scale=1., chain=((0, 0, 0, 1, 0, 0),)):
    """base: linear picture (h, w, 3); depth: metres along the view axis; fov: vertical degrees."""
    import cv2; h, w = depth.shape; H_, W_ = int(h * scale), int(w * scale); dp = cv2.resize(depth, (W_, H_), interpolation=cv2.INTER_NEAREST).astype(f4); plume = [plume] if isinstance(plume, str) else plume; Z = np.load(plume[0]); cell = float(Z['cell']); O = np.array([*Z['org'], 2700. - 210.]); D = [even(np.load(p)['d'].astype(f4)) for p in plume]; T = np.stack([np.load(p)['T'].astype(f4) for p in plume]); BB = np.stack(D); B = D[0]; VV = np.array([c[:4] for c in chain], float); VI = np.array([c[5] % len(D) for c in chain])
    N = noise3(noise); moon = np.array(lights['moon'], float); moon /= np.linalg.norm(moon); mc = np.array(lights['mcol'], float); sk = np.array(lights['sky'], float); g = lambda p: (np.array(p) - O) / cell
    TM, TF, TB = (np.stack([shade(b, cell, np.array(l, float)) for b in D]) for l in ([*moon, 0.], [*g((0, 0, 2760.)), 1.], [0., 0, 1., 0])); FL = np.zeros_like(TM[0]); S = bolts(*strike) if strike else []
    if S and flash > 0:
        P = S[0][0]; c = np.stack(np.meshgrid(*[2. * np.arange(s) + .5 for s in FL.shape], indexing='ij'), -1) * cell + O
        for q in (12, 40, 68, 96, 120): r2 = ((c - P[q]) ** 2).sum(-1); FL += (flash * 4.5e5 / (r2 + 3.5e4) * np.exp(-.42 * shade(B, cell, np.array([*g(P[q]), 1.])))).astype(f4)
    if clouds: C, z0, th, ext, hole = np.asarray(clouds['map'], f4), clouds['z0'], clouds['th'], clouds['ext'], clouds['hole']
    else: C, z0, th, ext, hole = np.zeros((4, 4), f4), -9e5, 1., 1e4, 1.
    ty = np.tan(np.radians(fov) / 2); tx = ty * w / h; R = look(cam, target); o = 0; A = 0
    for i in range(spp): a, b = march(VV, VI, dp, np.array(cam, float), R, tx, ty, BB, T, O, cell, TM, TF, TB, FL, N, C, z0, th, ext, moon, mc, sk, lift, fire, lights.get('haze', 30000.), np.array(lights['hcol'], float), hole, seed + i, 1., np.ones(3)); o = o + a / spp; A = A + b / spp
    k = np.array([[1, 2, 1], [2, 5, 2], [1, 2, 1]], f4) / 17; o = cv2.filter2D(o, -1, k); A = cv2.filter2D(A.astype(f4), -1, k); o = cv2.resize(o, (w, h), interpolation=cv2.INTER_CUBIC); A = np.clip(cv2.resize(A, (w, h), interpolation=cv2.INTER_CUBIC), 0, 1); x = base * A[..., None] + np.maximum(o, 0)
    if S and flash > 0:                                   # the stroke itself, hidden by whatever ash is in front
        ly = np.zeros((h, w), f4); f = h / 2 / ty
        for P, s in S:
            q = (P - np.array(cam)) @ R; X = w / 2 + q[:, 0] / -q[:, 2] * f; Y = h / 2 - q[:, 1] / -q[:, 2] * f
            for i in range(len(X) - 1):
                v = (P[i] - np.array(cam)); L = np.linalg.norm(v); v /= L; t = L - 900; od = 0.
                while t < L: od += ash(B, N, *(np.array(cam) + v * t), O, cell, lift, False) * 60; t += 60
                l = np.zeros_like(ly) if False else None; a = s * (1 - .5 * i / len(X)) * np.exp(-od * .8); cv2.line(ly, (int(X[i] * 8), int(Y[i] * 8)), (int(X[i + 1] * 8), int(Y[i + 1] * 8)), float(a), max(1, int(round(h / 900 * (1.6 if s == 1 else 1)))), cv2.LINE_AA, 3)
        x = x + ly[..., None] * flash * np.array([15., 18, 26])
    y = agx(bloom(x * 2 ** exposure)); g = np.random.default_rng(seed + 99); y = np.clip(y + g.normal(0, .006, (h, w, 1)), 0, 1); return (y * 255 + .5).astype(np.uint8)
