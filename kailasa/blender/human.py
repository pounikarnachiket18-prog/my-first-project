"""Realistic people from the MakeHuman CC0 body, skins and hair: morphs, two-bone limbs, gripping hands, draped cloth. Pure numpy.
Local axes as in sculpt.py: x forward, y left, z up, metres, feet on z = 0. Data folder: $MHD (see fetch_humans.sh)."""
import os, json, gzip, math, re, hashlib, pickle, numpy as np
from functools import lru_cache
from scipy.spatial.transform import Rotation as Ro, Slerp
import sculpt as K
from sculpt import bone, rot, v3, Clay
from common import fbm
MHD = os.environ.get('MHD', ''); D = MHD + '/mpfb/mpfb/data'; nrm = lambda a: np.asarray(a, float) / (np.linalg.norm(a) + 1e-12); ax_ = lambda V: V[:, [2, 0, 1]] * .1
def obj(p):
    V, T, F, G = [], [], [], []; g = ''
    for l in open(p, errors='ignore'):
        q = l.split()
        if not q: continue
        if q[0] == 'v': V.append([float(x) for x in q[1:4]])
        elif q[0] == 'vt': T.append([float(x) for x in q[1:3]])
        elif q[0] == 'g': g = q[1] if len(q) > 1 else ''
        elif q[0] == 'f': F.append([[int(i) - 1 if i else 0 for i in (c.split('/') + ['1'])[:2]] for c in q[1:]]); G.append(g)
    return np.array(V), np.array(T), F, G
@lru_cache(None)
def base():
    V, T, F, G = obj(D + '/3dobjs/base.obj'); J = {}
    for f, g in zip(F, G):
        if g.startswith('joint'): J.setdefault(g, set()).update(i[0] for i in f)
    B = [f for f, g in zip(F, G) if g == 'body']; q = np.array([[c[0] for c in f] for f in B]); uv = np.array([[T[c[1]] for c in f] for f in B]); rig = json.load(open(D + '/rigs/standard/rig.default.json')); W = json.load(open(D + '/rigs/standard/weights.default.json'))['weights']; od = []
    def add(b):
        if b in od: return
        if rig[b]['parent']: add(rig[b]['parent'])
        od.append(b)
    [add(b) for b in rig]; M = np.zeros((len(V), len(od)), np.float32)
    for b, l in W.items():
        if b in od and l: a = np.array(l); M[a[:, 0].astype(int), od.index(b)] = a[:, 1]
    M[M.sum(1) < 1e-6, 0] = 1; M /= M.sum(1, keepdims=True); return V, q, uv, {k: sorted(v) for k, v in J.items()}, rig, od, M
@lru_cache(None)
def target(n):
    a = np.array([[float(x) for x in l.split()] for l in gzip.open(f'{D}/targets/{n}.target.gz', 'rt') if l.strip() and l[0] != '#']).reshape(-1, 4); return a[:, 0].astype(int), a[:, 1:4]
def smooth_n(V, F):
    N = np.zeros_like(V); a = V[F[:, 1]] - V[F[:, 0]]; b = V[F[:, 2]] - V[F[:, 0]]; n = np.cross(a, b); [np.add.at(N, F[:, i], n) for i in range(F.shape[1])]; return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)
class Body:
    def __init__(s, sex='male', race=dict(caucasian=.55, asian=.15, african=.3), muscle=.7, weight=.4, age=0., extra=()):
        V, s.q, s.uv, J, rig, s.od, s.W = base(); V = V.copy()
        def ap(n, w): i, d = target(n); V[i] += d * w
        for r, w in race.items(): [ap(f'macrodetails/{r}-{sex}-{a}', w * k) for a, k in (('young', 1 - age), ('old', age)) if k]
        mu = {'maxmuscle': max(0, muscle * 2 - 1), 'averagemuscle': 1 - abs(muscle * 2 - 1), 'minmuscle': max(0, 1 - muscle * 2)}; we = {'maxweight': max(0, weight * 2 - 1), 'averageweight': 1 - abs(weight * 2 - 1), 'minweight': max(0, 1 - weight * 2)}
        [ap(f'macrodetails/universal-{sex}-{a}-{m}-{w}', x * y * k) for m, x in mu.items() for w, y in we.items() for a, k in (('young', 1 - age), ('old', age)) if x * y * k > 1e-4]; [ap(*e) for e in extra]
        s.raw = V; s.V = ax_(V); g = s.V[s.q.ravel()][:, 2].min(); s.V[:, 2] -= g; s.g = g; hd = {}
        for b in s.od: h = rig[b]['head']; hd[b] = s.V[J[h['cube_name']]].mean(0) if h['strategy'] == 'CUBE' else s.V[h['vertex_index']] if h['strategy'] == 'VERTEX' else s.V[h['vertex_indices']].mean(0)
        s.h = hd; s.par = {b: rig[b]['parent'] for b in s.od}; s.jt = lambda n: s.V[J[n]].mean(0)
    def cloth(s, folder, name=None):
        """fit a MakeHuman clothes/hair/eye mesh to this body: V, quads, uvs, weights"""
        f = [x for x in os.listdir(folder) if x.endswith('.mhclo')][0]; L = open(f'{folder}/{f}', errors='ignore').read().split('\n'); sc = np.ones(3); R = []; on = False
        for l in L:
            q = l.split()
            if not q: continue
            if q[0] in ('x_scale', 'y_scale', 'z_scale'): i = 'xyz'.index(q[0][0]); sc[i] = abs(s.raw[int(q[1]), i] - s.raw[int(q[2]), i]) / float(q[3])
            elif q[0] == 'obj_file': ob = q[1]
            elif q[0] == 'verts': on = True
            elif on:
                try: a = [float(x) for x in q]
                except ValueError: break
                R.append(a if len(a) >= 9 else [a[0], a[0], a[0], 1, 0, 0, 0, 0, 0])
        R = np.array([r[:9] for r in R]); I = R[:, :3].astype(int); w = R[:, 3:6]; V = (s.raw[I] * w[..., None]).sum(1) + R[:, 6:9] * sc; V = ax_(V); V[:, 2] -= s.g; W = (s.W[I] * w[..., None]).sum(1); _, T, F, _ = obj(f'{folder}/{ob}'); k = max(len(f) for f in F); q = np.array([[c[0] for c in (f + [f[-1]] * (4 - len(f)))[:4]] for f in F]); return V, q, np.array([[T[c[1]] for c in (f + [f[-1]] * (4 - len(f)))[:4]] for f in F]), W
    def pose(s, hip=(0, 0, .93), lean=0., side=0., twist=0., yaw=0., hr=None, hl=None, fr=None, fl=None, zr=0., zl=0., nod=0., look=0., tr=None, tl=None, er=None, el=None, curl=(1., 1.), knee=.15, toe=(0., 0.)):
        """hands hr/hl: where the grip closes; tr/tl: direction in which the tool leaves the thumb side"""
        s.pa = dict(hip=hip, lean=lean, side=side, twist=twist, yaw=yaw, fr=fr, fl=fl, zr=zr, zl=zl, look=look, nod=nod); h = s.h; R = {}; P = {}; hip = np.array(hip, float); C = rot('z', yaw + twist) @ rot('y', lean) @ rot('x', -side); Pe = rot('z', yaw) @ rot('y', lean * .45) @ rot('x', side * .35); sl = Slerp([0, 1], Ro.from_matrix([Pe, C])); H = C @ rot('z', look) @ rot('y', nod)
        for i, b in enumerate(('spine05', 'spine04', 'spine03', 'spine02', 'spine01')): R[b] = sl(i / 4).as_matrix()
        for b in ('root', 'pelvis.L', 'pelvis.R'): R[b] = Pe
        sn = Slerp([0, 1], Ro.from_matrix([C, H])); [R.__setitem__(b, sn(k).as_matrix()) for b, k in (('neck01', .25), ('neck02', .5), ('neck03', .75), ('head', 1.))]; mid = (h['upperleg01.L'] + h['upperleg01.R']) / 2; P['root'] = hip + Pe @ (h['root'] - mid)
        def pos(b):
            if b not in P: p = s.par[b]; P[b] = pos(p) + get(p) @ (h[b] - h[p])
            return P[b]
        def get(b):
            if b not in R: R[b] = get(s.par[b])
            return R[b]
        Fm = lambda d, n: np.stack([nrm(d), nrm(n - nrm(d) * np.dot(n, nrm(d))), np.cross(nrm(d), nrm(n - nrm(d) * np.dot(n, nrm(d))))], 1)
        s.grip = {}
        for S, sg, tg, td, hn, cu in (('.R', -1, hr, tr, er, curl[0]), ('.L', 1, hl, tl, el, curl[1])):
            sh0, e0, w0 = h['upperarm01' + S], h['lowerarm01' + S], h['wrist' + S]; u0, f0 = e0 - sh0, w0 - e0; n0 = nrm(np.cross(u0, f0)); fk = [h[f'finger{i}-{j}{S}'] for i in (2, 3, 4, 5) for j in (1, 2, 3)]; lat0 = nrm(h['finger5-1' + S] - h['finger2-1' + S]); g0 = (np.mean(fk[1::3], 0) + np.mean(fk[0::3], 0)) / 2 - w0; fd = nrm(h['finger3-1' + S] - w0); pn = np.cross(fd, lat0) * sg; pn = nrm(pn); s.pn = pn
            an_ = (1.0, 1.35, 1.0); Lp = []
            for i in (2, 3, 4, 5):
                j_ = [h[f'finger{i}-{j}{S}'] for j in (1, 2, 3)]; j_.append(j_[2] + (j_[2] - j_[1]) * .85); p_ = j_[0]; Lp.append(p_); cum = 0.
                for j in range(3): cum += an_[j] * cu; p_ = p_ + Ro.from_rotvec(np.cross(fd, pn) * cum).as_matrix() @ (j_[j + 1] - j_[j]); Lp.append(p_)
            g0 = np.mean(Lp, 0) - w0 + pn * .002
            if tg is None: tg = pos('spine01') * 0 + hip + C @ v3(.06, sg * .30, -.05)
            tg = np.array(tg, float); ra = float(np.clip((tg[2] - (hip[2] + .46)) / .5, 0, 1)); R['clavicle' + S] = C @ rot('x', sg * .42 * ra); R['shoulder01' + S] = C @ rot('x', sg * .55 * ra); wt = tg - .08 * nrm(tg - pos('upperarm01' + S))
            for _ in range(12):
                a = pos('upperarm01' + S); hint = np.array(hn, float) if hn is not None else -v3(0, 0, .8) + C @ v3(-.5, sg * .5, 0); el_, wr = bone(a, wt, np.linalg.norm(u0), np.linalg.norm(f0), hint); u, f = el_ - a, wr - el_; n = np.cross(u, f); n = np.cross(-nrm(hint), f) * -1 if np.linalg.norm(n) < 1e-4 else n; Ru = Fm(u, n) @ Fm(u0, n0).T; Rf = Fm(f, n) @ Fm(f0, n0).T; ro = 0.
                if td is not None:
                    d = nrm(f); q = lambda x: nrm(x - d * np.dot(x, d)); x, y = q(Rf @ lat0), q(-np.array(td, float)); ro = float(np.clip(math.atan2(np.dot(np.cross(x, y), d), np.dot(x, y)), -2.3, 2.3))
                rr = lambda k: Ro.from_rotvec(nrm(f) * ro * k).as_matrix() @ Rf; Rw = rr(1.)
                if td is not None: c = np.cross(Rw @ lat0, -nrm(td)); Rw = Ro.from_rotvec(c * .75).as_matrix() @ Rw
                wt = tg - Rw @ g0
            for b, Q in (('upperarm01', Ru), ('upperarm02', Ru), ('lowerarm01', rr(.25)), ('lowerarm02', rr(.65)), ('wrist', Rw)): R[b + S] = Q
            for i in (2, 3, 4, 5):
                cum = 0.
                for j, an in ((1, an_[0]), (2, an_[1]), (3, an_[2])): cum += an * cu; R[f'finger{i}-{j}{S}'] = Rw @ Ro.from_rotvec(np.cross(fd, pn) * cum).as_matrix()
            t0 = nrm(h['finger1-3' + S] - h['finger1-1' + S]); axt = nrm(np.cross(t0, nrm(pn + .6 * lat0))); [R.__setitem__(f'finger1-{j}{S}', Rw @ Ro.from_rotvec(axt * k * cu).as_matrix()) for j, k in ((1, .35), (2, .75), (3, 1.15))]; s.grip[S] = (np.linalg.norm(el_ - a), wr + Rw @ g0, nrm(-(Rw @ lat0)), tg)
        s.kn = {}
        for S, sg, ft, z, tp in (('.R', -1, fr, zr, toe[0]), ('.L', 1, fl, zl, toe[1])):
            a0, k0, n1 = h['upperleg01' + S], h['lowerleg01' + S], h['foot' + S]; ft = (0, sg * .11) if ft is None else ft; an = v3(ft[0], ft[1], n1[2] + z); fw = rot('z', yaw + sg * .18) @ v3(1, 0, 0); a = pos('upperleg01' + S); kn, an = bone(a, an, np.linalg.norm(k0 - a0), np.linalg.norm(n1 - k0), fw + v3(0, sg * knee, .1)); Rt = Fm(kn - a, np.cross(kn - a, fw)) @ Fm(k0 - a0, np.cross(k0 - a0, v3(1, 0, 0))).T; Rs = Fm(an - kn, np.cross(an - kn, fw)) @ Fm(n1 - k0, np.cross(n1 - k0, v3(1, 0, 0))).T; R['upperleg01' + S] = R['upperleg02' + S] = Rt; R['lowerleg01' + S] = R['lowerleg02' + S] = Rs; R['foot' + S] = rot('z', yaw + sg * .18) @ rot('y', tp); s.kn[S] = (a, kn, an)
        [pos(b) for b in s.od]; [get(b) for b in s.od]; s.P, s.R = P, R; s.A = np.stack([np.c_[R[b], P[b] - R[b] @ h[b]] for b in s.od]); s.hipv = hip; s.C, s.Pe, s.H = C, Pe, H; return s
    def skin(s, V, W): return np.einsum('vb,bij,vj->vi', W, s.A[..., :3], V, optimize=True) + W @ s.A[..., 3]
    def head(s): c = s.V[s.q.ravel()]; top = c[c[:, 2].argmax()]; h = s.h['head']; return s.P['head'] + s.H @ (v3(top[0] * 0 + h[0] + .015, 0, top[2] - .115) - h), s.H
# ------------------------------------------------------------------ cloth and dressing
def folds(V, F, fx=15., fz=1.7, amp=.010, seed=0, lo=None):
    """run soft vertical folds down a cloth surface"""
    N = smooth_n(V, F); a = V[:, 0] * fx + 1.3 * V[:, 2] * fz; b = V[:, 1] * fx; n = fbm(a + V[:, 2] * fz, b - V[:, 2] * fz * .6, 3, seed); r = 1 - 2 * np.abs(n) * 1.6; k = 1. if lo is None else np.clip((V[:, 2] - lo) / .05, 0, 1); return V - N * (amp * (1 - r) * k)[:, None]
def tube(P, a, b, up, n=28, groove=0., k=7, close=False, taper=False):
    """sweep a flat oval with lengthwise pleats along points P; up: outward direction per point"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0) if not close else np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; U = up - T * (up * T).sum(1)[:, None]; U /= np.linalg.norm(U, axis=1)[:, None]; S = np.cross(T, U); t = np.arange(n) * 2 * np.pi / n; r = 1 - groove * np.abs(np.sin(k * t))**1.0; w = np.sin(np.linspace(0, np.pi, len(P)))**.35 if taper else np.ones(len(P))
    V = P[:, None] + (U[:, None] * (np.sin(t) * r * a)[None, :, None] + S[:, None] * (np.cos(t) * r * b)[None, :, None]) * w[:, None, None]; m = len(P); i = np.arange(m * n).reshape(m, n); j = np.roll(i, -1, 1); q = np.stack([i, j, np.roll(j, -1, 0), np.roll(i, -1, 0)], -1); q = q if close else q[:-1]; return V.reshape(-1, 3), q.reshape(-1, 4)
def join(L): n = 0; V, F = [], []; [(V.append(v), F.append(f + sum(len(x) for x in V[:-1]))) for v, f in L]; return np.vstack(V), np.vstack(F)
def patch(V, F, off, N, it=14):
    """cut-out of the body offset along the normal, border smoothed"""
    u, G = np.unique(F, return_inverse=True); G = G.reshape(F.shape); X = V[u] + N[u] * off; e = np.sort(np.concatenate([G[:, [i, (i + 1) % 4]] for i in range(4)]), 1); a, c = np.unique(e, axis=0, return_counts=True); b = a[c == 1]; b = b[b[:, 0] != b[:, 1]]; cnt = np.bincount(b.ravel(), minlength=len(X)); k = cnt == 2
    for _ in range(it): S_ = np.zeros_like(X); np.add.at(S_, b[:, 0], X[b[:, 1]]); np.add.at(S_, b[:, 1], X[b[:, 0]]); X[k] = X[k] * .4 + .6 * S_[k] / 2
    return X, G
def relax(X, F, it, w=.5):
    e = np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]); c = np.bincount(e.ravel(), minlength=len(X))[:, None]
    for _ in range(it): S_ = np.zeros_like(X); np.add.at(S_, e[:, 0], X[e[:, 1]]); np.add.at(S_, e[:, 1], X[e[:, 0]]); X = X * (1 - w) + w * S_ / c
    return X
def lerp(p, q, k):
    f = lambda a, b: b if a is None or b is None or isinstance(b, bool) else tuple(float(x) + (float(y) - float(x)) * k for x, y in zip(a, b)) if hasattr(b, '__len__') else a + (b - a) * k; return {n: f(p.get(n, v), v) for n, v in q.items()}
REST = dict(hip=(-.02, 0, .925), lean=0., side=0., twist=0., fr=(0, -.12), fl=(0, .12), zr=0., zl=0., toe=(0., 0.), knee=.15)
LEG = ('hip', 'lean', 'side', 'twist', 'fr', 'fl', 'zr', 'zl', 'toe', 'knee')
def leg_faces(s, lo=.02): c = s.V[s.q].mean(1); hz = s.h['upperleg01.L'][2]; return s.q[(c[:, 2] < hz + .20) & (np.abs(c[:, 1]) < .29) & (c[:, 2] > lo)]
def run_drape(s, pm, frames, shape, rest=REST, **k):
    import drape; F0 = leg_faces(s); u, F = np.unique(F0, return_inverse=True); F = F.reshape(F0.shape)
    def st(a, x): p = {n: v for n, v in pm(0 if a == 'r' else x).items() if n in LEG}; p = lerp(rest, p, .5 - .5 * math.cos(math.pi * x)) if a == 'r' else p; s.pose(**p)
    def B(a, x): st(a, x); return s.skin(s.V, s.W)[u]
    def top(a, x): st(a, x); M = np.eye(4); M[:3, :3] = s.Pe; M[:3, 3] = s.hipv; return M
    return drape.drape(B, F, top, shape, frames, **k)
def dhoti_shape(L=.56, seed=0):
    r = np.random.RandomState(seed); ph = r.uniform(0, 6, 4)
    def f(a, t):
        fr = max(0, math.cos(a)); pl = (.004 + .020 * t) * (math.sin(17 * a + ph[0] + .8 * math.sin(3 * a + ph[1])) * .6 + math.sin(9 * a + ph[2]) * .4 + 1.1 * math.sin(38 * a) * fr**8); x, y = .158 + .085 * t + pl, .188 + .075 * t + pl; return (x * math.cos(a), y * math.sin(a), .125 - L * t * (1 + .06 * math.sin(2 * a + ph[3])) + .02 * math.sin(a + ph[1]) * t)
    return f
def waistband(s, lod=1, a=.150, b=.180, z=.125, w=.020):
    L = []
    for i in range(3): t = np.arange(60 // lod) * 2 * np.pi / (60 // lod); R = s.Pe @ rot('x', .07 * (i - 1)) @ rot('y', .05 * (1 - i)); u = np.c_[np.cos(t), np.sin(t), 0 * t] @ R.T; L.append(tube(s.hipv + (np.c_[(a + .004 * i) * np.cos(t), (b + .004 * i) * np.sin(t), z + .018 * (i - 1) + 0 * t]) @ R.T, .010, w, u, 26 // lod, .22, 5, True))
    p = np.linspace(0, 1, 26); q = np.c_[.165 + .025 * p, -.05 - .03 * p, .11 - .26 * p]; L.append(tube(s.hipv + q @ s.Pe.T, .011, .032, np.tile(s.Pe @ v3(1, 0, 0), (26, 1)), 30, .30, 6)); return join(L)
def turban(s, h=.009, seed=0):
    lod = 1 if h < .012 else 2
    hd, H = s.head(); r = np.random.RandomState(seed); L = []; Q = lambda p: hd + p @ H.T; t = np.linspace(0, 2 * np.pi, 72 // lod, endpoint=False)
    for i in range(9):
        z = .046 + .0105 * i; rr = .100 * math.cos(max(0, i - 2.5) * .185); tl = (.36 - .022 * i) * (-1)**i; wob = .003 * np.sin(3 * t + r.uniform(0, 6)); p = np.c_[(rr * 1.10 + wob) * np.cos(t) - .010, (rr * .93 + wob) * np.sin(t), z + rr * (tl * np.sin(t) + .22 * np.cos(t))]; u = np.c_[np.cos(t), np.sin(t), .25 + .11 * i + 0 * t] @ H.T; L.append(tube(Q(p), .0125, .023, u, 34 // lod, .20, 6, True))
    k = np.linspace(0, 1, 14); z = np.arange(24) * np.pi / 12; g = np.array([[(.092 * a * math.cos(x) - .012, .078 * a * math.sin(x), .146 - .05 * a * a) for x in z] for a in k]); i = np.arange(14 * 24).reshape(14, 24); L.append((Q(g.reshape(-1, 3)), np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4)))
    k = np.linspace(0, 1, 24); L.append(tube(Q(np.c_[-.105 - .03 * np.sin(k * 3), .03 + .02 * k, .03 - .24 * k]), .009, .024 + 0 * 1., np.tile(H @ v3(-1, 0, 0), (24, 1)), 30, .3, 5)); return join(L)
def moustache(s, big=1.):
    """rows of fine tapering strands under the nose"""
    c = Clay(); c.k = .0015; m = s.R['head']; c0 = s.P['oris05'] if 'oris05' in s.P else None; f = m @ v3(1, 0, 0); l = m @ v3(0, 1, 0); u = m @ v3(0, 0, 1); V = s.pV; up = s.lip; r = np.random.RandomState(4)
    for i in range(30): a = r.uniform(.05, 1) * (-1)**i; o = up + l * a * .013 + u * r.uniform(-.003, .003) - f * .0015; c.chain([o, o + l * a * .015 * big + f * .002 - u * .003, o + l * np.sign(a) * (.012 + .016 * abs(a)) * big - f * .013 * abs(a) - u * (.006 + .004 * abs(a))], [.0017, .0016, .0005])
    V, F, _ = c.mesh(.0014 if big else .0014); return V, F
def body_faces(s, keep): m = keep(s.V[s.q].mean(1)); return m
# ------------------------------------------------------------------ cast
MEN = [dict(b=dict(muscle=1., weight=.46, age=.30, race=dict(caucasian=.62, asian=.08, african=.3)), sk=0, tcol=(.50, .035, .010), cloth=(.62, .55, .42)), dict(b=dict(muscle=.80, weight=.40, age=.35, race=dict(caucasian=.6, asian=.1, african=.3)), sk=1, tcol=(.66, .27, .015), cloth=(.46, .38, .27)), dict(b=dict(muscle=.90, weight=.32, race=dict(caucasian=.4, asian=.2, african=.4)), sk=2, tcol=(.60, .55, .45), cloth=(.46, .22, .08)), dict(b=dict(muscle=.88, weight=.42, age=.15), sk=1, tcol=(.05, .10, .20), cloth=(.60, .56, .48))]
@lru_cache(None)
def man(i): return Body('male', **MEN[i]['b'])
@lru_cache(None)
def woman(): return Body('female', race=dict(caucasian=.7, asian=.15, african=.15), muscle=.45, weight=.42)
SRC = open(__file__).read() + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'drape.py')).read()
def cached(f):
    def g(*a, **k):
        import inspect; key = hashlib.md5(pickle.dumps((f.__name__, a, k, SRC))).hexdigest(); p = f'{K.CACHE}/h_{key}.pkl'
        if os.path.exists(p): return pickle.load(open(p, 'rb'))
        r = f(*a, **k); pickle.dump(r, open(p + str(os.getpid()), 'wb')); os.replace(p + str(os.getpid()), p); return r
    return g
def dress(s, i, h, cl=None):
    """parts: (material, V, F(quads or tris), uv or None, face index or None)"""
    L = MEN[i]; V = s.skin(s.V, s.W); s.pV = V; z = s.V[s.q].mean(1)[:, 2]; kn = s.h['lowerleg01.L'][2]; hz = s.h['upperleg01.L'][2]; arm = np.abs(s.V[s.q].mean(1)[:, 1]) > .26; k = ~((z > kn + .16) & (z < hz + .04)) | arm; fc = s.h['head']; q0 = s.V[s.q.ravel()]; m = np.abs(q0[:, 1]) < .006; lipz = s.h['oris05'][2] if 'oris05' in s.h else fc[2]; bq = np.unique(s.q); bv = s.V[bq]; mid = np.abs(bv[:, 1]) < .004; zz = np.arange(lipz - .012, lipz + .034, .003); fx = np.array([bv[mid & (np.abs(bv[:, 2] - z_) < .0025), 0].max(initial=-9) for z_ in zz]); fx[fx < 0] = 9; top_ = int(np.argmax(np.where(fx < 5, fx, -9))); lo_ = max(1, top_ - 7); j_ = lo_ + int(np.argmin(fx[lo_:top_ + 1])); s.lipr = (float(zz[j_]), float(fx[j_])); k_ = bq[np.argmin(np.abs(bv[:, 2] - zz[j_]) + np.abs(bv[:, 0] - fx[j_]) + np.abs(bv[:, 1]))]; s.lip = V[k_]
    P = [(f'skin{L["sk"]}', V, s.q[k], s.uv[k], None)]; P.append((f'cloth{i}', *cl, None, None)); P.append((f'cloth{i}', *waistband(s, 1 if h < .012 else 2), None, None)); t, f = turban(s, h, i); P.append((f'turban{i}', t, f, None, None)); P.append(('hairm', *moustache(s, 1.15 if i % 2 else 1.), None, None))
    for n, m in (('eyes/high-poly', 'eye'), ('eyebrows/eyebrow001', 'brow')): v, q, u, W = s.cloth(f'{MHD}/sys/{n}'); P.append((m, s.skin(v, W), q, u, None))
    return P
def prop(P, c, m, h=.006): V, F, _ = c.mesh(h); P.append((m, V, F, None, None))
NC_, NW = 10, 12
def mason_p(i, low):
    u = i / NC_; q = .5 - .5 * math.cos(2 * math.pi * u**.62); zc = .22 if low else 1.12; tip = v3(.72, 0, zc - .10); ch = v3(.50, .05, zc + .08); cd = nrm(ch - tip); d = nrm(v3(.34, .16 - .50 * q, -.02 + .9 * q)); head = ch + cd * .13; hd0 = head + v3(-.02, 0, .03) - nrm(v3(.34, .16, -.02)) * .27; hd = hd0 + v3(-.24, -.20, .46) * q
    return dict(hip=(-.10, 0, .50) if low else (-.06, 0, .90), lean=(.62 if low else .20) - .16 * q, twist=-.30 * q, hr=hd, hl=ch, tr=d, tl=cd, fr=(-.38, -.17) if low else (-.32, -.18), fl=(.30, .17), nod=.30 if low else .22, look=.10, knee=.35, toe=(.75 if low else .15, 0), zr=.07 if low else .02), (tip, ch, cd, d, hd)
def carrier_p(i, load):
    a = 2 * math.pi * i / NW; st = lambda p: (.34 * math.cos(p) - .02, max(0., -math.sin(p)) * .13, .5 * max(0, -math.cos(p + .5))); (xr, zr, tr), (xl, zl, tl) = st(a), st(a + math.pi); b = .014 * math.cos(2 * a); H = .93 - .015 + b
    return dict(hip=(0, 0, H), lean=.05, side=.03 * math.sin(a), twist=.09 * math.cos(a) * (0 if load else 1), hr=(.06, -.21, H + .93) if load else (-.24 * math.cos(a) + .06, -.30, H - .03), hl=(.06 + .24 * math.cos(a), .30, H - .03), tr=(.6, .8, .1) if load else (.9, 0, .2), tl=(.9, 0, .2), fr=(xr, -.09), fl=(xl, .09), zr=zr, zl=zl, toe=(tr * .8, tl * .8), curl=(.55 if load else .35, .35), er=(.25, -1, .1) if load else None)
@cached
def mason_cloth(look, low): return run_drape(man(look), lambda i: mason_p(i, low)[0], NC_, dhoti_shape(.60 if low else .56, look), loops=1)
@cached
def carrier_cloth(look): return run_drape(man(look), lambda i: carrier_p(i, True), NW, dhoti_shape(.54, look), loops=2)
def cyc(C, i): a = int(i) % len(C); k = i - int(i); return C[a] if k < 1e-6 else C[a] * (1 - k) + C[(a + 1) % len(C)] * k
def mason_raw(i, look=0, low=False, h=.016):
    p, (tip, ch, cd, d, hd) = mason_p(i, low); s = man(look); C, F = mason_cloth(look, low); s.pose(**p)
    e = s.grip['.R'][1] - hd; hd = hd + e; e = s.grip['.L'][1] - ch; tip, ch = tip + e, ch + e
    P = dress(s, look, h, (cyc(C, i), F)); w = Clay(); w.cone(hd - d * .07, hd + d * .24, .0145, .0125, k=.001); prop(P, w, 'toolwood', .005); t = Clay(); t.cone(ch + cd * .13, ch, .012, .012, k=.002).cone(ch, tip, .012, .009, k=.002).ell(ch + cd * .135, (.017, .017, .010), k=.003); hh = hd + d * .25; w = nrm(np.cross(np.cross(d, -cd), d)); t.box(hh, (.024, .030, .065), np.stack([d, np.cross(w, d), w], 1), .008, k=.001); prop(P, t, 'iron', .004); return P
@cached
def mason(i, look=0, low=False, h=.016): return mason_raw(i, look, low, h)
@cached
def carrier(i, look=0, load=True, h=.016):
    s = man(look); C, F = carrier_cloth(look); s.pose(**carrier_p(i, load)); P = dress(s, look, h, (C[i], F))
    if load:
        hd, R = s.head(); top = hd + v3(-.01, 0, .155); B = Clay()
        for j in range(9): r = .13 + .014 * j; t = np.linspace(0, 2 * np.pi, 21); B.chain([top + v3(r * math.cos(x), r * math.sin(x), .012 + .015 * j + .004 * math.sin(10 * x + j * math.pi)) for x in t], .0088, k=.002)
        B.ell(top + v3(0, 0, .02), (.15, .15, .015), k=.003); prop(P, B, 'basket', .008); C = Clay(); rg = np.random.RandomState(look); [C.box(top + v3(*(rg.uniform(-.13, .13, 2)), .15 + rg.uniform(0, .07)), rg.uniform(.04, .075, 3), Ro.random(random_state=rg.randint(999)).as_matrix(), .008, k=.001) for _ in range(12)]; prop(P, C, 'rubble', .012)
    return P
QP = dict(hip=(0, 0, .885), lean=.05, side=-.03, hr=(.36, -.24, 1.045), hl=(.34, .22, 1.045), tr=(.1, 1, 0), tl=(.1, -1, 0), curl=(.45, .45), look=.42, nod=.05, fr=(0, -.09), fl=(.04, .09))
@cached
def queen_cloth():
    def f(a, t): fr = max(0, math.cos(a)); pl = (.003 + .030 * t) * (.55 * math.sin(23 * a + .7 * math.sin(4 * a)) + .35 * math.sin(11 * a + 1) + 1.0 * math.sin(46 * a) * fr**6); bk = max(0, -math.cos(a)); return ((.140 + .20 * t + pl + .22 * t**3 * bk) * math.cos(a), (.168 + .17 * t + pl) * math.sin(a), .10 - (.975 + .10 * bk * t) * t)
    C, F = run_drape(woman(), lambda i: QP, 1, f, dict(REST, hip=(0, 0, .9)), n=170, m=44, hold=30, bend=.4, mass=.30); C[0][:, 2] = np.maximum(C[0][:, 2], .004); return C, F
@cached
def queen(i=0, h=.007):
    """at the balcony, seen from behind and a little from the side"""
    CQ = queen_cloth(); s = woman(); w = .010 * math.sin(i / 8 * 2 * math.pi); s.pose(**QP); V = s.skin(s.V, s.W); c = s.V[s.q].mean(1); arm = (np.abs(c[:, 1]) > .155 + .0 * c[:, 2]); hz = s.h['upperleg01.L'][2]; sh = s.h['upperarm01.L']; leg = (c[:, 2] < hz + .06) & (np.abs(c[:, 1]) < .30); el = s.h['lowerarm01.L']
    ua = s.h['lowerarm01.L'] - sh; m_ = c * np.where(c[:, 1:2] < 0, [[1, -1, 1]], [[1, 1, 1]]); al = (m_ - sh) @ ua / (ua @ ua); ub = np.where((np.abs(c[:, 1]) > sh[1] - .02) & (al > -.1), al < .50, (c[:, 2] > sh[2] - .22) & (c[:, 2] < sh[2] + .075 - .35 * np.abs(np.abs(c[:, 1]) - .10)) & (np.abs(c[:, 1]) < sh[1] + .06)); P = [('skinq', V, s.q[~leg], s.uv[~leg], None)]; N = smooth_n(V, s.q); X, G = patch(V, s.q[ub], .010, N); X = relax(X, G, 45) + N[np.unique(s.q[ub])] * .008; P.append(('blouse', patch(X, G, 0, N * 0, 6)[0], G, None, None))
    q = lambda a, b, z: s.hipv + s.Pe @ v3(a, b, z); C, F = CQ; P.append(('silkred', C[0], F[:-4 * 170], None, None)); P.append(('zari', C[0], F[-4 * 170:], None, None))
    ch = s.P['spine01']; Q = lambda a, b, z: s.hipv + s.C @ v3(a, b, z); n = 60; m = 26; U = np.linspace(0, 1, n); path = np.array([Q(.165, .10, .08), Q(.17, .02, .24), Q(.135, -.08, .39), Q(.02, -.125, .505), Q(-.095, -.105, .42), Q(-.150, -.075 + w, .22), Q(-.205, -.06 + 2 * w, -.05), Q(-.27, -.05 + 3 * w, -.36), Q(-.34, -.04 + 4 * w, -.66)]); wd = np.interp(np.linspace(0, 1, 9), [0, .35, .5, 1], [.17, .10, .075, .25])
    from scipy.interpolate import CubicSpline as CS; C1 = CS(np.linspace(0, 1, 9), path)(U); w1 = CS(np.linspace(0, 1, 9), wd)(U); g = []
    for t, p, x in zip(U, C1, w1): j = np.linspace(-1, 1, m); fo = .012 * np.sin(j * 11 + 1.5 * np.sin(3 * t)) * np.interp(t, [0, .4, 1], [.7, .6, 1.5]); out = nrm(p - (s.hipv + (p - s.hipv) * v3(0, 0, 1))) * v3(1, 1, .1); lat = nrm(np.cross(v3(0, 0, 1) if abs(t - .42) > .12 else out + v3(0, 0, .6), out)) if t < .3 or t > .55 else nrm(v3(.25, 1, 0)); g.append(p + lat * (j * x * .5)[:, None] + out * fo[:, None] - out * (j**2 * .025 * (x / .2))[:, None])
    G = np.array(g).reshape(-1, 3); i_ = np.arange(n * m).reshape(n, m); F = np.stack([i_[:-1, :-1], i_[:-1, 1:], i_[1:, 1:], i_[1:, :-1]], -1); e = np.zeros(F.shape[:2], bool); e[:, :2] = e[:, -2:] = True; e[-4:] = True; F = F.reshape(-1, 4); e = e.ravel(); P += [('silkred', G, F[~e], None, None), ('zari', G, F[e], None, None)]
    hc = s.h['head']; top = s.V[s.q.ravel()][:, 2].max(); sc = (c[:, 2] > top - .115 + .75 * np.maximum(0, c[:, 0] - hc[0] - .035)) & (c[:, 0] < hc[0] + .088); P.append(('hairm', *patch(V, s.q[sc], .006, N), None, None))
    v, q_, u, W = s.cloth(f'{MHD}/hair01/hair/rehmanpolanski_hair_bun_brown'); hv = s.skin(v, W); P.append(('bun', hv, q_, u, None)); [P.append((m_, s.skin(v, W), q_, u, None)) for m_, (v, q_, u, W) in (('eye', s.cloth(f'{MHD}/sys/eyes/high-poly')), ('brow', s.cloth(f'{MHD}/sys/eyebrows/eyebrow006')))]
    hd, H = s.head(); b = hv[hv[:, 0].argmin()] + v3(.03, 0, 0); J = Clay(); R = s.H; [J.ell(b + R @ v3(.02 + .008 * math.cos(5 * a), .062 * math.cos(a), .062 * math.sin(a)), (.0115,) * 3, k=.002) for a in np.arange(20) * math.pi / 10]; prop(P, J, 'jasmine', .004); Au = Clay(); nk = s.P['neck01']; [Au.ell(nk + s.C @ v3(.030 + .060 * math.cos(a), .068 * math.sin(a), -.012 - .042 * math.cos(a)), (.0065,) * 3, k=.002) for a in np.arange(34) * 2 * math.pi / 34]
    for S in ('.R', '.L'):
        w_, e_ = s.P['wrist' + S], s.P['lowerarm01' + S]; dr = nrm(e_ - w_); a1 = nrm(np.cross(dr, v3(0, 0, 1))); a2 = np.cross(dr, a1)
        for j in range(6): t = np.arange(19) * 2 * math.pi / 18; Au.chain([w_ + dr * (.028 + .010 * j) + .031 * (a1 * math.cos(x) + a2 * math.sin(x)) for x in t], .0030, k=.001)
        ea = hd + s.H @ v3(-.012, .076 * (1 if S == '.L' else -1), -.055); Au.ell(ea, (.008,) * 3, k=.002).cone(ea - v3(0, 0, .012), ea - v3(0, 0, .035), .004, .013, k=.002)
    t = np.arange(41) * 2 * math.pi / 40; Au.chain([q(.135 * math.cos(x), .160 * math.sin(x), .085 - .01 * math.cos(x)) for x in t], .008, k=.002); [Au.ell(q(.137 * math.cos(x), .162 * math.sin(x), .068), (.009,) * 3, k=.002) for x in t]; prop(P, Au, 'gold', .0035); return P
@cached
def deity(i=0, h=.02):
    """stone figures: real anatomy, tall crown, belt, sashes"""
    s = woman() if i == 3 else man([0, 2, 0][i % 3]); p = [dict(hip=(0, .05, .84), side=.20, hr=(.12, -.62, 1.52), hl=(.2, .55, 1.66), fr=(0, -.22), fl=(.18, .34), zl=.12, look=.25), dict(hip=(0, .06, .90), side=.12, hr=(.16, -.26, 1.10), hl=(.12, .34, .92), fr=(0, -.12), fl=(.08, .2)), dict(hip=(0, 0, .78), side=-.12, hr=(.1, -.45, 1.85), hl=(.15, .62, 1.35), fr=(0, -.38), fl=(0, .36), look=-.3), dict(hip=(0, .08, .87), side=.24, hr=(.15, -.30, 1.5), hl=(.1, .34, .90), fr=(0, -.05), fl=(.05, .16), look=.2)][i]; s.pose(curl=(.4, .4), **p); return stone(s, h, arms4=i in (0, 2))
def stone(s, h=.02, arms4=False, crown=True):
    V = s.skin(s.V, s.W); P = [('stone', V, s.q, None, None)]; hd, H = s.head(); q = lambda a, b, z: hd + H @ v3(a, b, z); c = Clay(); c.k = .01
    if crown:
        [c.ell(q(-.01, 0, z), (r, r * .95, .030), H) for z, r in ((.045, .110), (.105, .098), (.160, .084), (.212, .068), (.258, .050), (.295, .030))]
        c.cone(q(-.01, 0, .03), q(-.01, 0, .29), .088, .03); [c.ell(q(.02, y * .080, -.05), (.018, .016, .032), H, k=.004) for y in (-1, 1)]
    c.chain([s.P['neck01'] + s.C @ v3(.025 + .085 * math.cos(x), .090 * math.sin(x), .005 - .085 * math.cos(x)) for x in np.arange(21) * math.pi / 10], .014); c.chain([s.hipv + s.Pe @ v3(.135 * math.cos(x), .165 * math.sin(x), .085 - .02 * math.cos(x)) for x in np.arange(21) * math.pi / 10], .022).ell(s.hipv + s.Pe @ v3(0, 0, -.01), (.140, .178, .115), s.Pe, k=.03)
    for S, sg in (('.R', -1), ('.L', 1)):
        a, k, f = s.kn[S]; c.chain([a + (k - a) * .02, a * .5 + k * .5], [.10, .083], k=.04); w, e, u = (s.P[b + S] for b in ('wrist', 'lowerarm01', 'upperarm01')); [c.cone(p, p2, r, k=.004) for p, p2, r in ((w + (e - w) * .08, w + (e - w) * .2, .036), (u * .45 + e * .55, u * .38 + e * .62, .052), (f + v3(0, 0, .03), f + v3(0, 0, .055), .05))]
        pass
    P.append(('stone', *c.mesh(h)[:2], None, None))
    if arms4: hv = s.hipv; ce = s.V[s.q].mean(1); s.pose(**dict(s.pa, hr=hv + v3(-.02, -.52, .30), hl=hv + v3(-.02, .50, .28), curl=(.6, .3))); P.append(('stone', s.skin(s.V, s.W) - s.C @ v3(.055, 0, .02), s.q[np.abs(ce[:, 1]) > s.h['upperarm01.L'][1] - .015], None, None))
    return P
def flat(P):
    """one triangle mesh out of all parts (stone figures)"""
    V, F, n = [], [], 0
    for _, v, f, _, _ in P: f = np.asarray(f); f = np.vstack([f[:, :3], f[:, [0, 2, 3]]]) if f.shape[1] == 4 else f; V.append(v); F.append(f + n); n += len(v)
    return np.vstack(V), np.vstack(F)

class Fig:
    """gives human stone figures the .mesh(h) of sculpt.Clay"""
    def __init__(s, f, *a): s.f, s.a = f, a
    def mesh(s, h): V, F = flat(s.f(*s.a)); return V, F, np.zeros((len(V), 4), np.float32) + .5
@cached
def ravana():
    """relief: Shiva and Parvati on the mountain, ten-headed Ravana with twenty arms strains beneath it. Faces +x"""
    P = []; c = Clay(); rg = np.random.RandomState(4)
    for z in np.arange(3.0, 3.75, .25):
        for y in np.arange(-2.4, 2.41, .42): c.box((-.25 + rg.uniform(-.1, .12), y + rg.uniform(-.1, .1), z), (.55, .235, .14), rot('z', rg.uniform(-.2, .2)) @ rot('x', rg.uniform(-.12, .12)), .05, k=.012)
    P.append(('stone', *c.mesh(.03)[:2], None, None))
    def put(Q, o, k): P.extend([(m, v * k + v3(*o), f, None, None) for m, v, f, _, _ in Q])
    M_, W_ = man(0), woman(); M_.pose(hip=(0, 0, .19), side=-.12, hr=(.30, -.50, .34), hl=(.22, .60, .74), fr=(.50, -.42), fl=(.62, .22), zr=.02, look=.2, curl=(.4, .4)); put(stone(M_, .02, True), (.12, -.45, 3.72), 1.16)
    W_.pose(hip=(0, 0, .19), side=-.26, twist=-.4, hr=(.25, -.50, .75), hl=(.2, .42, .30), fr=(.45, .05), fl=(.5, .35), look=-.4, curl=(.4, .4)); put(stone(W_, .02), (.14, .66, 3.72), 1.0)
    for i, y in enumerate((-2.05, -1.42, 1.50, 2.08)): b = man([0, 2][i % 2]); b.pose(hip=(0, 0, .88), side=.1 * (-1)**i, hr=(.15, -.25, 1.45), hl=(.15, .28, 1.1 + .3 * (i % 2)), curl=(.3, .3)); put(stone(b, .024), (-.05, y, 3.70), .80)
    b = man(0); hv = v3(0, .05, .54); b.pose(hip=hv, lean=.05, hr=(.05, -.62, 1.55), hl=(.05, .66, 1.55), fr=(-.12, -.50), fl=(.42, .45), nod=.05, curl=(.25, .25)); R = stone(b, .018); hd, H = b.head(); ce = b.V[b.q].mean(1); neck = b.h['neck02'][2]; hf = b.q[ce[:, 2] > neck]; X = b.skin(b.V, b.W); ear = b.P['head']
    for j in range(1, 5):
        for sg in (-1, 1): R.append(('stone', (X - ear) * (1.02 - .03 * j) @ rot('z', .16 * j * sg).T + ear + v3(.02 - .032 * j, sg * .148 * j, -.012 * j), hf, None, None)); k = Clay(); o = ear + v3(.02 - .032 * j, sg * .148 * j, -.012 * j) + (hd - ear) + v3(0, 0, .02); k.k = .008; [k.ell(o + v3(-.01, 0, z), (r, r * .95, .026)) for z, r in ((.045, .098), (.10, .086), (.15, .070), (.20, .052), (.24, .032))]; R.append(('stone', *k.mesh(.018)[:2], None, None))
    af = b.q[np.abs(ce[:, 1]) > b.h['upperarm01.L'][1] - .015]
    for j in range(9): a = -.62 + j * .235; g = lambda sg: (.02 - .012 * j, sg * (.20 + .52 * math.cos(a)) + .03, 1.02 + .60 * math.sin(a) + .06); b.pose(**dict(b.pa, hr=g(-1), hl=g(1), er=(-.2, -.6, -1), el=(-.2, .6, -1), curl=(.25, .25))); R.append(('stone', b.skin(b.V, b.W) + v3(-.03 - .012 * j, 0, -.01 * j), af, None, None))
    put(R, (.10, 0, .12), 1.75); return P
