"""The Amazon: a meandering brown river, streams, an escarpment with waterfalls and a closed canopy of many kinds of tree.
The river runs along +y. The snake's bank is at the origin, on the +x side of the water. Metres."""
from base import *
def _c(y): return 190 * np.sin(np.asarray(y, float) / 410. + .55) + 60 * np.sin(np.asarray(y, float) / 163. + 1.9)
def hw(y): return 31 + 8 * np.sin(np.asarray(y, float) / 230. + 2.) + 4 * np.sin(np.asarray(y, float) / 71.)
X0 = float(_c(0) + hw(0) * math.sqrt(1 + ((_c(1) - _c(-1)) / 2) ** 2)) + 6
def rx(y): return _c(y) - X0
def slope(y): return (_c(np.asarray(y, float) + 1) - _c(np.asarray(y, float) - 1)) / 2
def rdist(x, y): return np.abs(x - rx(y)) / np.sqrt(1 + slope(y) ** 2) - hw(y)                 # metres outside the waterline
def side(x, y): return np.sign(x - rx(y))
STREAMS = [(720., .55, 85, 130., 6., -1), (-980., -.35, 60, 150., 7.5, -1), (1650., -.42, 70, 170., 6., 1), (2700., .3, 90, 180., 8., -1)]      # y where it joins, slope, wiggle, wavelength, half width, side
def sdist(x, y):
    r = np.full(np.shape(np.asarray(x) + np.asarray(y)), 1e9)
    for y0, k, a, w, h, s in STREAMS: x0 = float(rx(y0)); u = (x - x0) * s; yc = y0 + k * u + a * np.sin(u / w) * ss(0, 120, u); d = np.abs(y - yc) * .85 - h * (1 - .4 * ss(300, 1500, u)); r = np.minimum(r, np.where(u > -20, d, 1e9))
    return r
def edge(y): y = np.asarray(y, float); return 930 + 150 * np.sin(y / 620.) + 170 * (fbm(y, y * 0 + 3., .0021, 4, 31) - .5) * 2          # x of the cliff top
FALLS = [(470., 15.), (1240., 22.), (2050., 12.), (-560., 12.)]             # y, half width
def beach(y): return np.exp(-(np.asarray(y, float) / 52.) ** 4)                # the open mud bank where the snake lies
def height(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float); d = np.minimum(rdist(x, y), 1e9); s = sdist(x, y); m = np.minimum(d, s + 2); sd = side(x, y); b = beach(y) * (sd > 0)
    lo = -3.4 * ss(0, -9, m) + (1.5 + 1.1 * (1 - b)) * ss(0, 9 + 9 * b, m) + .9 * ss(8 + 14 * b, 34, m); roll = (fbm(x, y, .0042, 5, 3) - .38) * 46 * ss(25, 330, m); n = (fbm(x, y, .09, 3, 9) - .5) * .9 * ss(1, 9, m) + (fbm(x, y, .5, 2, 10) - .5) * .16
    e = edge(y); cl = ss(e - 46, e + 6, x + 26 * (fbm(x, y, .016, 4, 12) - .5) * 2 + 34 * (fbm(x * .3, y, .045, 5, 13) - .5)); ta = 24 * ss(e - 330, e - 40, x); up = (205 + 60 * (fbm(x, y, .0016, 3, 14) - .5) * 2) * cl; far = 260 * ss(-1500, -4300, x) * fbm(x, y, .0008, 4, 21) * 1.5 + 330 * ss(2600, 6000, np.abs(y - 800)) * fbm(x, y, .0007, 4, 22)
    g = 0
    for yf, w in FALLS: g = g + 9 * np.exp(-((y - yf) / (w * 1.1)) ** 4) * ss(e - 60, e + 20, x) * ss(e + 500, e + 40, x)
    return lo + np.maximum(roll, -1.5 * ss(25, 200, m)) + n + ta + up + far - g
def ground_z(x, y): return float(height(np.array([x]), np.array([y]))[0])
# ------------------------------------------------------------------ materials
def leafmat(name, a, b, c, tr=.32, gloss=.42, near=False, flower=None):
    """a dark, b mid, c light; varies by tree (instancer tint), by clump and by leaf."""
    k = M("lf_" + name, rough=gloss, Specular_IOR_Level=.38); t = tint_of(k); w = k.node("Attribute", attribute_name="lv").outputs[2]; dp = k.node("Attribute", attribute_name="dp").outputs[2]; m = k.math
    u = m('ADD', m('MULTIPLY', t, .62), m('MULTIPLY', w, .42)); q = k.ramp(u, [(.10, a), (.52, b), (.98, c)]); q = getattr(q, 'outputs', [q])[0]
    if flower: q = k.mix(k.node("Attribute", attribute_name="fl").outputs[2], q, (*flower, 1))
    q = k.mix(1., q, k.node("CombineColor", {0: m('ADD', .34, m('MULTIPLY', dp, 1.25)), 1: m('ADD', .38, m('MULTIPLY', dp, 1.22)), 2: m('ADD', .36, m('MULTIPLY', dp, .85))}).outputs[0], 'MULTIPLY'); k.base(q)
    tl = k.node("BsdfTranslucent", {"Color": k.mix(1., q, (1.35, 1.5, .55, 1), 'MULTIPLY')}); mx = k.node("MixShader", {0: tr}); k.link(k.b.outputs[0], mx.inputs[1]); k.link(tl.outputs[0], mx.inputs[2]); k.link(mx.outputs[0], k.out.inputs[0]); return fog(k).m
def barkm(name, col, moss=.4):
    k = M("bk_" + name, rough=.9); P = k.coord(); n = k.noise(1.4, 5, P, .65); q = k.mix(mapr(k, n, .35, .7), (*[v * .55 for v in col], 1), (*col, 1)); q = k.mix(k.math('MULTIPLY', mapr(k, k.noise(.5, 4, P), .45, .62), moss), q, (.045, .07, .015, 1)); k.base(q); k.bump(k.noise(6, 4, P), .6, .06); return fog(k).m
_m = {}
def mats():
    if _m: return _m
    _m.update(deep=leafmat('deep', (.010, .034, .008), (.026, .072, .014), (.060, .125, .020)), mid=leafmat('mid', (.020, .055, .010), (.048, .112, .017), (.105, .180, .026)), lime=leafmat('lime', (.045, .092, .012), (.088, .160, .020), (.170, .245, .032)), olive=leafmat('olive', (.035, .052, .014), (.072, .095, .024), (.130, .150, .040)), rust=leafmat('rust', (.05, .06, .015), (.13, .10, .025), (.22, .15, .035)), silver=leafmat('silver', (.05, .08, .04), (.10, .14, .07), (.19, .24, .13)), yell=leafmat('yell', (.03, .06, .010), (.05, .09, .015), (.09, .13, .02), flower=(.78, .50, .020)), pink=leafmat('pink', (.03, .05, .012), (.05, .08, .015), (.08, .12, .02), flower=(.55, .16, .30)), palm=leafmat('palm', (.020, .055, .010), (.050, .110, .018), (.11, .175, .03), gloss=.33), bark=barkm('pale', (.26, .235, .20)), bark2=barkm('dark', (.13, .10, .075), .6), vine=leafmat('vine', (.025, .065, .010), (.055, .12, .016), (.10, .18, .022)))
    return _m
# ------------------------------------------------------------------ trees
def leaves(P, N, size, r, lv, dp, fl=None, long=1.9, fold=.18):
    """pointed, slightly folded leaf (4 vertices) at each P facing N."""
    n = len(P); a = r.normal(size=(n, 3)); T = np.cross(N, a); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; B = np.cross(N, T); s = (size * r.uniform(.65, 1.35, n))[:, None]; T[:, 2] -= .25
    V = np.stack([P - T * s * long * .5, P + B * s * .5 + N * s * fold, P + T * s * long * .5 - N * s * fold, P - B * s * .5 + N * s * fold], 1).reshape(-1, 3); at = dict(lv=np.repeat(lv, 4), dp=np.repeat(dp, 4)); at['fl'] = np.repeat(fl if fl is not None else np.zeros(n), 4); return V, np.arange(4 * n).reshape(-1, 4), at
def limb(pts, rad, k=7):
    P = np.array(pts, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; S = np.cross(T, [.13, .97, .2]); S /= np.linalg.norm(S, axis=1)[:, None] + 1e-9; U = np.cross(S, T); a = np.linspace(0, 2 * np.pi, k, endpoint=False); R = np.asarray(rad, float)
    V = P[:, None] + R[:, None, None] * (S[:, None] * np.cos(a)[None, :, None] + U[:, None] * np.sin(a)[None, :, None]); i, j = np.meshgrid(np.arange(n - 1), np.arange(k), indexing='ij'); i, j = i.ravel(), j.ravel(); return V.reshape(-1, 3), np.stack([i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j], 1)
def merge(parts):
    V = []; F = []; mi = []; A_ = {q: [] for q in ('lv', 'dp', 'fl')}; o = 0
    for v, f, m, at in parts: V.append(v); F.append(f + o); mi.append(np.full(len(f), m)); o += len(v); [A_[q].append(at[q] if at else np.full(len(v), .5)) for q in A_]
    return np.concatenate(V), np.concatenate(F), np.concatenate(mi), {q: np.concatenate(a) for q, a in A_.items()}
def tree(name, seed, H, R, flat, mat, bark, nleaf, size, C, clumps=26, bare=.55, droop=0., flower=0., vines=0, but=1.):
    """H total height, R crown radius, flat crown depth/R. Crown = many leafy clumps on the ends of limbs, open enough to show sky and wood."""
    r = np.random.default_rng(seed); D = R * flat; zc = H - D; parts = []; lean = r.normal(0, .02, 2); tz = np.linspace(0, H - D * .7, 9); tr = np.stack([lean[0] * tz + .25 * np.sin(tz * .2 + seed), lean[1] * tz + .25 * np.cos(tz * .17 + seed), tz], 1); r0 = .020 * H * but + .1; parts.append((*limb(tr, r0 * (1 + 1.1 * np.exp(-tz / 1.5)) * (1 - .5 * tz / H), 9), 1, None)); top = tr[-1]
    cs = []; g = np.pi * (3 - 5 ** .5)
    for i in range(clumps): u = (i + .5) / clumps; q = math.sqrt(u) * r.uniform(.86, 1.08); a = i * g + r.normal(0, .25); z = math.sqrt(max(0, 1 - min(q, .985) ** 2)) * r.uniform(.72, 1.06) - .22 * q; cs.append((R * q * math.cos(a) * .86, R * q * math.sin(a) * .86, zc + D * z, R * r.uniform(.26, .42) * (1 - .22 * q)))
    for c in cs:
        b = tr[r.integers(5, 9)]; e = np.array([c[0] + top[0], c[1] + top[1], c[2] - c[3] * .25]); mid = (b + e) / 2 + np.array([0, 0, -.10 * np.linalg.norm(e - b)]) + r.normal(0, .3, 3)
        parts.append((*limb([b, mid, e], [r0 * .34, r0 * .22, r0 * .08], 5), 1, None))
    sz = np.array([c[3] for c in cs]) ** 2; num = np.maximum(8, (nleaf * sz / sz.sum())).astype(int); LP = []; LN = []; LV = []; DP = []; FL = []
    for c, n in zip(cs, num):
        d = r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d[:, 2] = np.where(d[:, 2] < -.25, -d[:, 2], d[:, 2]); rad = c[3] * (r.uniform(.35, 1, n) ** .45) * (1 + .22 * np.sin(d[:, 0] * 5 + c[0]) * np.sin(d[:, 1] * 5 + c[1])); p = np.array([c[0] + top[0], c[1] + top[1], c[2]]) + d * rad[:, None] * np.array([1, 1, .62]); p[:, 2] -= droop * rad * r.random(n)
        nn = d * .75 + np.array([0, 0, .75]) + r.normal(0, .42, (n, 3)); nn /= np.linalg.norm(nn, axis=1)[:, None]; LP.append(p); LN.append(nn); LV.append(np.clip(r.uniform(.15, .75) + r.normal(0, .16, n), 0, 1)); DP.append(np.clip((rad / c[3] - .35) / .65, 0, 1) * np.clip(.35 + .65 * (d[:, 2] + .3) / 1.1 + .25 * (c[2] - zc) / D, 0, 1)); FL.append((r.random(n) < flower) * (d[:, 2] > -.1) * 1.)
    if vines:
        for i in range(vines): a = r.uniform(0, 6.28); q = R * r.uniform(.5, .95); z0 = zc + D * .1; l = r.uniform(.25, .7) * z0; n = int(l * 26); u = r.random(n); LP.append(np.stack([top[0] + q * math.cos(a) + r.normal(0, .22, n), top[1] + q * math.sin(a) + r.normal(0, .22, n), z0 - l * u], 1)); d = np.stack([np.cos(a) + r.normal(0, .5, n), np.sin(a) + r.normal(0, .5, n), r.normal(.2, .4, n)], 1); LN.append(d / np.linalg.norm(d, axis=1)[:, None]); LV.append(r.uniform(.2, .8, n)); DP.append(np.full(n, .6)); FL.append(np.zeros(n))
    parts.append((*(lambda V, F, at: (V, F, 0, at))(*leaves(np.concatenate(LP), np.concatenate(LN), size, r, np.concatenate(LV), np.concatenate(DP), np.concatenate(FL))),)); V, F, mi, at = merge(parts); o = fmesh(name, V, F, [mat, bark], C, at); o.data.polygons.foreach_set("material_index", mi.astype(np.int32)); return o
def palm(name, seed, H, L, n, mat, bark, C, seg=9, leaf=26, wide=.055, arch=1.):
    r = np.random.default_rng(seed); tz = np.linspace(0, H, 8); tr = np.stack([.02 * H * np.sin(tz / H * 2 + seed), .015 * H * np.cos(tz / H * 1.7 + seed), tz], 1); parts = [(*limb(tr, .13 * (1 + .6 * np.exp(-tz / .6)), 7), 1, None)] if H > .5 else []; V = []; F = []; at = dict(lv=[], dp=[], fl=[]); o = 0
    for i in range(n):
        a = i * 2.399 + r.normal(0, .12); e = np.interp(i / n, [0, 1], [1.35, .05]) + r.normal(0, .08); l = L * r.uniform(.85, 1.1); s = np.linspace(0, 1, seg); an = e - arch * 1.35 * s ** 1.4; dx = np.cumsum(np.cos(an)) * l / seg; dz = np.cumsum(np.sin(an)) * l / seg; ax = np.array([math.cos(a), math.sin(a), 0]); sd = np.array([-math.sin(a), math.cos(a), 0]); R_ = tr[-1] + ax * dx[:, None] + np.array([0, 0, 1.]) * dz[:, None]; parts.append((*limb(R_, .032 * (1 - .8 * s) * L / 3.5, 4), 0, dict(lv=np.full(seg * 4, .7), dp=np.full(seg * 4, .7), fl=np.zeros(seg * 4))))
        for q in np.linspace(.10, .99, leaf):
            p = np.array([np.interp(q, s, R_[:, j]) for j in range(3)]); T = np.array([np.interp(q, s, np.gradient(R_[:, j])) for j in range(3)]); T /= np.linalg.norm(T); ll = l * .30 * math.sin(math.pi * min(1, q * .85 + .16)) ** .6
            for g in (1, -1): d = sd * g * .86 + T * .5 + np.array([0, 0, -.18 - .25 * r.random()]); d /= np.linalg.norm(d); w = T * wide * L * .30; tip = p + d * ll + np.array([0, 0, -.16 * ll]); V += [p - w * .3, p + d * ll * .4 - w, tip, p + d * ll * .4 + w]; F.append([o, o + 1, o + 2, o + 3]); o += 4; lv = .35 + .4 * r.random(); at['lv'] += [lv] * 4; at['dp'] += [.35 + .65 * min(1, e / 1.1 + .25)] * 4; at['fl'] += [0] * 4
    parts.append((np.array(V), np.array(F), 0, {q: np.array(a, float) for q, a in at.items()})); V, F, mi, at = merge(parts); ob = fmesh(name, V, F, [mat, bark], C, at); ob.data.polygons.foreach_set("material_index", mi.astype(np.int32)); return ob
SPEC = [# H, R, flat, mat, bark, clumps, droop, flower, vines, weight
    (31, 8.5, .62, 'deep', 'bark2', 30, .1, 0, 3, 1.5), (28, 7.4, .80, 'mid', 'bark', 26, .1, 0, 2, 1.5), (33, 9.6, .48, 'deep', 'bark', 34, 0, 0, 4, 1.1), (26, 6.6, .95, 'olive', 'bark2', 22, .3, 0, 2, 1.), (29, 7.8, .70, 'lime', 'bark', 26, .1, 0, 0, .75), (42, 12.5, .38, 'mid', 'bark', 44, 0, 0, 5, .30), (45, 13.5, .33, 'silver', 'bark', 46, 0, 0, 3, .16), (24, 5.6, 1.1, 'mid', 'bark2', 20, .4, 0, 0, 1.), (30, 8.2, .66, 'yell', 'bark', 28, 0, .55, 0, .045), (28, 7.2, .72, 'pink', 'bark', 26, 0, .50, 0, .03), (27, 7.0, .74, 'rust', 'bark2', 24, .2, 0, 0, .12)]
def protos(C, lod='far', use=None):
    """far: leaf sprays about 0.55 m; near: single big leaves, several times as many."""
    m = mats(); k, s = dict(far=(3300, .62), mid=(12000, .34), near=(42000, .185))[lod]; T = [tree(f"t{lod}{i}", 40 + i, H, R, fl, m[ma], m[bk], int(k * (R / 8) ** 2), s, C, cl, droop=dr, flower=f, vines=vi if lod != 'far' else 0) for i, (H, R, fl, ma, bk, cl, dr, f, vi, w) in enumerate(SPEC)]; W = [q[-1] for q in SPEC]
    n = dict(far=(9, 9), mid=(14, 18), near=(18, 34))[lod]; T += [palm(f"p{lod}0", 3, 25, 4.6, n[0], m['palm'], m['bark'], C, leaf=n[1]), palm(f"p{lod}1", 5, 19, 3.9, n[0], m['palm'], m['bark'], C, leaf=n[1], arch=1.25)]; W += [.55, .5]; [setattr(o, 'hide_render', True) for o in T]; return T, np.array(W) / sum(W)
def points(reg, sp, seed, dens=None):
    """jittered grid over reg = (x0, x1, y0, y1)."""
    r = np.random.default_rng(seed); x, y = np.meshgrid(np.arange(reg[0], reg[1], sp), np.arange(reg[2], reg[3], sp), indexing='ij'); x = x.ravel() + r.uniform(-.48, .48, x.size) * sp; y = y.ravel() + r.uniform(-.48, .48, y.size) * sp; return x, y, r
class Seen:
    """Keeps what any of the shot's cameras can see: [(pos, target, fov_v, fov_h)], plus a margin."""
    def __init__(s, cams, aspect=9 / 16, pad=30.): s.c = cams; s.a = aspect; s.p = pad
    def __call__(s, P, near=0, far=1e9):
        ok = np.zeros(len(P), bool)
        for pos, tgt, fov in s.c:
            pos = np.array(pos, float); f = np.array(tgt, float) - pos; f /= np.linalg.norm(f); rt = np.cross(f, [0, 0, 1.]); rt /= np.linalg.norm(rt) + 1e-9; up = np.cross(rt, f); d = P - pos; z = d @ f; tv = math.tan(math.radians(fov) / 2) * 1.05; th = tv * s.a; h = np.hypot(np.linalg.norm(d[:, :2], axis=1), 0); ok |= (np.abs(d @ rt) < th * np.maximum(z, 0) * 1.12 + s.p) & (np.abs(d @ up) < tv * np.maximum(z, 0) * 1.12 + s.p) & (z > -s.p) & (h >= near) & (h < far)
        return ok
    def dist(s, P): return np.min([np.linalg.norm(P - np.array(c[0], float), axis=1) for c in s.c], 0)
KEEP = []                 # (x, y, z, radius): air that must stay free of branches (camera and aircraft paths)
def free(x, y, hf, top):
    ok = np.ones(len(x), bool)
    for a, b, c, r in KEEP:
        q = np.hypot(x - a, y - b) < r
        if q.any(): i = np.nonzero(q)[0]; ok[i[hf(x[i], y[i]) + top > c - 2]] = False
    return ok
def forest(C, seen, reg, clear=None, near_d=0., mid_d=260., sp=8.2, seed=5, far_max=5200., hf=height, edge_ok=True):
    """Three levels of detail by distance to the nearest camera position."""
    x, y, r = points(reg, sp, seed); m = np.minimum(rdist(x, y), sdist(x, y) + 1) if edge_ok else np.full(len(x), 99.); lim = 5.5 + 7.5 * beach(y) * (side(x, y) > 0) if edge_ok else 0; ok = m > lim + r.uniform(-1.5, 3, len(x))
    if clear is not None: ok &= ~clear(x, y)
    ok &= free(x, y, hf, 40.)
    x, y, m = x[ok], y[ok], m[ok]; P = np.stack([x, y, x * 0], 1); vis = seen(P + [0, 0, 18], 0, far_max); P = P[vis]; m = m[vis]; P[:, 2] = hf(P[:, 0], P[:, 1]) - .3; e = np.hypot(*np.gradient(P[:, 2])) if False else 0; gx = hf(P[:, 0] + 4, P[:, 1]) - hf(P[:, 0] - 4, P[:, 1]); gy = hf(P[:, 0], P[:, 1] + 4) - hf(P[:, 0], P[:, 1] - 4); ok = np.hypot(gx, gy) / 8 < 1.9; P = P[ok]; m = m[ok]
    d = seen.dist(P); n = len(P); r = np.random.default_rng(seed + 1); S = r.uniform(.72, 1.18, n) * np.interp(m, [4, 30], [.62, 1.]); t = np.clip(.5 + 1.15 * (fbm(P[:, 0], P[:, 1], .011, 3, 41) - .5) + r.normal(0, .22, n), 0, 1); rot = r.uniform(0, 6.28, n); tot = {}
    for lod, a, b in (('near', 0, near_d), ('mid', near_d, mid_d), ('far', mid_d, 1e9)):
        q = (d >= a) & (d < b); tot[lod] = int(q.sum())
        if not q.any(): continue
        T, W = protos(C, lod); pk = np.random.default_rng(seed + 2).random(n)[q]; idx = np.searchsorted(np.cumsum(W), pk).clip(0, len(T) - 1); zs = S[q] * np.random.default_rng(9).uniform(.88, 1.15, q.sum()); scatter("F" + lod, P[q], idx, rot[q], np.stack([S[q], S[q], zs], 1), T, C, t[q])
    print("forest", tot, flush=True); return P
def horizon(C, seen, reg, d0, d1, sp=25., seed=45):
    """The forest beyond the real trees: whole clumps of canopy, a few pixels each, out to the skyline."""
    x, y, r = points(reg, sp, seed); ok = np.minimum(rdist(x, y), sdist(x, y) + 1) > 14; P = np.stack([x, y, x * 0], 1)[ok]; P = P[seen(P, 0, d1)]; d = seen.dist(P); P = P[d > d0]; P[:, 2] = height(P[:, 0], P[:, 1]) - 3.; n = len(P); T, W = protos(C, 'far'); S = r.uniform(2.3, 3.5, n); t = np.clip(.5 + 1.15 * (fbm(P[:, 0], P[:, 1], .011, 3, 41) - .5) + r.normal(0, .22, n), 0, 1); W = np.asarray(W, float); print("horizon", n, flush=True); scatter("Fhor", P, r.choice(len(T), n, p=W / W.sum()), r.uniform(0, 6.28, n), np.stack([S, S, r.uniform(1.0, 1.35, n)], 1), T, C, t)
def under(C, seen, reg, clear=None, sp=3.2, seed=15, hf=height, dmax=420., edge_ok=True):
    """Bushes, saplings and creepers that close the gaps under the crowns and hang over the banks."""
    x, y, r = points(reg, sp, seed); m = np.minimum(rdist(x, y), sdist(x, y) + 1) if edge_ok else np.full(len(x), 99.); lim = 2.2 + 9. * beach(y) * (side(x, y) > 0) if edge_ok else 0; ok = m > lim + r.uniform(-.8, 2, len(x)); ok &= (m < 45) | (r.random(len(x)) < .30)
    ok &= free(x, y, hf, 9.)
    if clear is not None: ok &= ~clear(x, y)
    P = np.stack([x, y, x * 0], 1)[ok]; m = m[ok]; P = P[seen(P, 0, dmax) | ((m < 13) & seen(P, 0, 2200))]; P[:, 2] = hf(P[:, 0], P[:, 1]) - .15; mt = mats(); lib = [tree(f"b{i}", 90 + i, H, R, .85, mt[ma], mt['bark2'], nl, .21, C, cl, droop=.35, but=.4) for i, (H, R, ma, nl, cl) in enumerate(((3.2, 1.9, 'mid', 1500, 12), (4.6, 2.2, 'deep', 2000, 14), (2.4, 1.7, 'lime', 1200, 10), (6.5, 2.4, 'vine', 2400, 15)))] + [palm("bp0", 11, .2, 2.6, 9, mt['palm'], mt['bark2'], C, leaf=16), palm("bp1", 12, 2.6, 2.3, 10, mt['palm'], mt['bark2'], C, leaf=16)]
    [setattr(o, 'hide_render', True) for o in lib]; r = np.random.default_rng(seed); n = len(P); scatter("U", P, r.choice(6, n, p=[.27, .22, .17, .14, .12, .08]), r.uniform(0, 6.28, n), r.uniform(.7, 1.5, n), lib, C, r.random(n)); print("under", n, flush=True)
# ------------------------------------------------------------------ ground, water
def pbr(k, name, sc, vec=None, sat=1., val=1.):
    v = vec or k.coord(); v = k.node("Mapping", {"Vector": v, "Scale": (sc, sc, sc)}).outputs[0]; d = k.tex(TX + name + "_diff.jpg", vec=v).outputs[0]; h = k.node("HueSaturation", {"Saturation": sat, "Value": val, "Color": d}).outputs[0]; n = k.node("NormalMap", {"Color": k.tex(TX + name + "_nor.jpg", True, v).outputs[0]}).outputs[0]; return h, k.tex(TX + name + "_rough.jpg", True, v).outputs[0], n
def groundmat():
    k = M("jground", rough=.9); P = k.pos(); m = k.math; mud, mr, mn = pbr(k, "brown_mud_leaves_01", .31, P, .80, .50); fl, fr, fn = pbr(k, "leaves_forest_ground", .25, P, .9, .55); wet = k.node("Attribute", attribute_name="wet").outputs[2]; md = k.node("Attribute", attribute_name="mud").outputs[2]; cf = k.node("Attribute", attribute_name="cliff").outputs[2]; nz = k.noise(.35, 5, P, .6)
    f = mapr(k, m('ADD', md, m('MULTIPLY', m('SUBTRACT', nz, .5), .9)), .35, .65); c = k.mix(f, fl, mud); g = k.mix(mapr(k, k.noise(.06, 4, P), .4, .6), (.030, .060, .012, 1), (.060, .100, .018, 1)); c = k.mix(m('MULTIPLY', m('SUBTRACT', 1., f), .72), c, g); st = k.noise(1., 6, k.node("Mapping", {"Vector": P, "Scale": (.05, .05, .012)}).outputs[0], .65); rk = k.ramp(st, [(.3, (.022, .019, .016)), (.5, (.075, .058, .044)), (.68, (.165, .125, .092))]); rk = getattr(rk, 'outputs', [rk])[0]; rk = k.mix(mapr(k, k.noise(.09, 7, P, .72), .36, .62, 0, .9), rk, (.022, .042, .010, 1)); c = k.mix(m('MULTIPLY', mapr(k, k.noise(.16, 5, P, .6), .40, .62), m('MULTIPLY', f, .75)), c, (.070, .050, .030, 1)); c = k.mix(cf, c, rk)
    c = k.mix(m('MULTIPLY', wet, .62), c, k.mix(1., c, (.34, .30, .27, 1), 'MULTIPLY')); k.base(c); k.link(m('SUBTRACT', .92, m('MULTIPLY', wet, .66)), k.b.inputs["Roughness"]); mx = k.node("Mix", data_type='VECTOR'); k.link(f, mx.inputs[0]); k.link(fn, mx.inputs[4]); k.link(mn, mx.inputs[5]); k.bump(k.noise(1.6, 5, P), .5, .12, mx.outputs[1]); return fog(k).m
def terrain(C, xs, ys, name="land", hf=height, extra=None):
    X, Y = np.meshgrid(xs, ys, indexing='ij'); Z = hf(X, Y); m = np.minimum(rdist(X, Y), sdist(X, Y)); b = beach(Y) * (side(X, Y) > 0); gx = np.gradient(Z, xs, axis=0); gy = np.gradient(Z, ys, axis=1); at = dict(wet=ss(9 + 5 * b, .5, m + 5 * (fbm(X, Y, .12, 3, 7) - .5)), mud=ss(8 + 22 * b, 3 + 12 * b, m), cliff=ss(.75, 1.25, np.hypot(gx, gy))); return fmesh(name, np.stack([X, Y, Z], -1).reshape(-1, 3), grid(xs, ys), groundmat(), C, {q: a.ravel() for q, a in at.items()})
def axis(c, near, far, d0, d1):
    """spacing d0 within near of c, growing to d1 at far."""
    v = [0.]; 
    while v[-1] < far: v.append(v[-1] + (d0 if v[-1] < near else min(d1, d0 + (v[-1] - near) * .035)))
    v = np.array(v); return c + np.concatenate([-v[:0:-1], v])
WATER = []
def water(C, reg, z=0., near=None):
    """The river. near: (xs, ys, f) gives a fine mesh whose f(x, y) is the distance to the snake, for rings that spread from its body."""
    k = M("river", rough=.04, IOR=1.33, Specular_IOR_Level=.5); m = k.math; P = k.pos(); T = k.node("Value"); WATER.append(T.outputs[0]); s = k.node("SeparateXYZ", {0: P}).outputs; mv = k.node("CombineXYZ", {0: s[0], 1: m('SUBTRACT', s[1], m('MULTIPLY', T.outputs[0], .55)), 2: m('MULTIPLY', T.outputs[0], .16)}).outputs[0]
    st = k.node("Mapping", {"Vector": mv, "Scale": (.30, .045, 1.)}).outputs[0]; sh = k.noise(.018, 4, P, .55); c = k.mix(mapr(k, sh, .35, .66), (.026, .026, .012, 1), (.058, .046, .021, 1)); c = k.mix(mapr(k, k.noise(1., 6, st, .66), .46, .72, 0, .75), c, (.092, .072, .034, 1)); fo = m('MULTIPLY', mapr(k, k.noise(2.2, 7, st, .74), .62, .70), mapr(k, k.noise(.045, 3, mv), .50, .62)); c = k.mix(m('MULTIPLY', fo, .55), c, (.34, .30, .22, 1)); k.base(c)
    d = k.node("CameraData").outputs["View Distance"]; fade = m('POWER', math.e, m('DIVIDE', d, -260.)); w1 = k.noise(.9, 4, mv, .6); w2 = k.noise(.11, 3, mv, .5); w3 = k.noise(4.5, 3, mv, .55); h = m('ADD', m('MULTIPLY', w2, 1.1), m('ADD', m('MULTIPLY', w1, m('ADD', .16, m('MULTIPLY', fade, .20))), m('MULTIPLY', w3, m('MULTIPLY', fade, .03))))
    if near: bd = k.node("Attribute", attribute_name="bd").outputs[2]; wv = m('MULTIPLY', m('SINE', m('SUBTRACT', m('MULTIPLY', m('ADD', bd, m('MULTIPLY', w1, 1.1)), 4.2), m('MULTIPLY', T.outputs[0], 3.4))), m('MULTIPLY', m('POWER', math.e, m('DIVIDE', bd, -4.2)), .13)); h = m('ADD', h, wv)
    k.bump(h, .62, .38); k.link(m('ADD', .05, m('MULTIPLY', m('SUBTRACT', 1., fade), .09)), k.b.inputs["Roughness"]); mt = fog(k).m
    if near: xs, ys, f = near; X, Y = np.meshgrid(xs, ys, indexing='ij'); return fmesh("river", np.stack([X, Y, X * 0 + z], -1).reshape(-1, 3), grid(xs, ys), mt, C, dict(bd=f(X.ravel(), Y.ravel())), smooth=False)
    x0, x1, y0, y1 = reg; return fmesh("river", [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [[0, 1, 2, 3]], mt, C, smooth=False)
FT = []
def fallmat():
    k = M("fall", (.86, .90, .92), .6); m = k.math; uv = k.coord("UV"); s = k.node("SeparateXYZ", {0: uv}).outputs; T = k.node("Value"); FT.append(T.outputs[0]); v = k.node("CombineXYZ", {0: m('MULTIPLY', s[0], 16.), 1: m('ADD', m('MULTIPLY', s[1], 2.6), m('MULTIPLY', T.outputs[0], .30)), 2: 0.}).outputs[0]; n = k.noise(1., 6, v, .62); ed = m('MULTIPLY', mapr(k, s[0], 0., .22), mapr(k, s[0], 1., .78)); a = m('MULTIPLY', mapr(k, n, .30, .56), ed); a = m('MULTIPLY', a, mapr(k, s[1], 0., .10, .55, 1.)); k.link(a, k.b.inputs["Alpha"]); k.base(k.mix(mapr(k, n, .3, .7), (.52, .60, .64, 1), (.95, .97, .98, 1))); return fog(k).m
def puffmat(name, col, dens, soft=True):
    """billowing spray or cloud: a camera-facing card with a noisy soft edge."""
    k = M(name, rough=1.); m = k.math; uv = k.coord("UV"); r = k.node("VectorMath", {0: uv, 1: (.5, .5, 0)}, operation='DISTANCE').outputs[1]; oi = k.node("ObjectInfo").outputs; T = k.node("Value"); FT.append(T.outputs[0]); n = k.noise(2.6, 6, k.node("VectorMath", {0: k.node("VectorMath", {0: uv, 1: k.node("CombineXYZ", {0: m('MULTIPLY', oi["Random"], 40.), 1: m('MULTIPLY', T.outputs[0], -.03), 2: m('MULTIPLY', T.outputs[0], .035)}).outputs[0]}, operation='ADD').outputs[0], 1: (0, 0, 0)}, operation='ADD').outputs[0], .6); a = m('MULTIPLY', mapr(k, m('ADD', r, m('MULTIPLY', m('SUBTRACT', n, .5), .55)), .48, .05), m('MULTIPLY', oi["Alpha"], dens)); e = k.node("Emission", {"Color": (*col, 1), "Strength": 1.}); tp = k.node("BsdfTransparent"); mx = k.node("MixShader"); k.link(a, mx.inputs[0]); k.link(tp.outputs[0], mx.inputs[1]); k.link(e.outputs[0], mx.inputs[2]); k.link(mx.outputs[0], k.out.inputs[0]); k.m.cycles.emission_sampling = 'NONE'; return k.m
def card(C, p, w, h, mat, face): o = fmesh("puff", [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [[0, 1, 2, 3]], mat, C, smooth=False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.location = p; o.rotation_euler = (0, 0, math.atan2(face[1] - p[1], face[0] - p[0]) + math.pi / 2); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o
def crags(C, seen, y0, y1, n=26000):
    """Bushes, small trees and hanging green that cling to the ledges of the escarpment."""
    r = np.random.default_rng(31); n = n * 2; y = r.uniform(y0, y1, n); x = edge(y) + r.uniform(-75, 25, n); h = height(x, y); sl = (height(x + 2, y) - height(x - 2, y)) / 4; ok = (sl > .8) & (fbm(x * .4, y * .7, .05, 4, 33) + .12 * r.random(n) > .47)
    for yf, w in FALLS: ok &= np.abs(y - yf) > w * 1.5
    P = np.stack([x, y, h - .6], 1)[ok]; P = P[seen(P, 0, 2500)]; m = len(P); T, W = protos(C, 'far'); print("crags", m, flush=True)
    if m: scatter("crags", P, r.choice(len(T), m, p=np.where(np.asarray(W) > np.median(W) * .8, W, 0) / np.where(np.asarray(W) > np.median(W) * .8, W, 0).sum()), r.uniform(0, 6.28, m), r.uniform(.12, .34, m), T, C, r.random(m), r.normal(0, .25, (m, 2)))
def falls(C, cam):
    ma = fallmat(); pf = puffmat("spray", (.86, .90, .92), .62)
    for yf, w in FALLS:
        e = float(edge(yf)); xs = np.linspace(e + 40, e - 90, 90); z = height(xs, np.full(90, yf)); i = int(np.argmax(z < z[0] - 6)); top = max(z[:max(i, 1)].min(), z[max(i - 1, 0)]) + 1.; ix = xs[max(i - 1, 0)]; bot = z[-1]; n = 40; V = []; U = []
        for j in range(n + 1):
            u = j / n; zz = top - (top - bot) * u ** 1.25; surf = xs[np.argmin(np.abs(z - zz))]; x = min(ix - 5 * u ** .5 - 3, surf - 7.) if u > .03 else ix + 3
            for q in np.linspace(-1, 1, 9): V.append((x - 1.5 * (1 - q * q), yf + w * q * (1 + .30 * u), zz)); U.append(((q + 1) / 2, 1 - u))
        fmesh("fall", V, grid(np.arange(n + 1), np.arange(9)), ma, C, uv=U)
        for q in range(7): card(C, (ix - 26 - 5 * q, yf + (q - 3) * w * .55, bot + 14 + 7 * (q % 3)), 64 + 14 * (q % 3), 52, pf, cam)
def tick(t):
    for v in WATER + FT: v.default_value = t
