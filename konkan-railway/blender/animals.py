"""Leopard and gaur: smooth implicit bodies (blended round cones, marching cubes) skinned to bones; every foot is placed by IK so nothing slides.  Also Man, a jointed site worker."""
import math, numpy as np, bpy
from mesh import *
from materials import M
from common import ss, lerp, fbm
from fisher import ell, bone
P3 = lambda *a: np.array(a, float)
def ik(a, b, l1, l2, s):
    """2-D (x, z) joint between a and b; s = side it bends to (+1 forward)"""
    d = b - a; L = np.linalg.norm(d); L = min(max(L, abs(l1 - l2) + 1e-3), l1 + l2 - 1e-3); d = d / np.linalg.norm(d); c = (l1 * l1 + L * L - l2 * l2) / (2 * L); h = math.sqrt(max(l1 * l1 - c * c, 0)); n = P3(-d[1], d[0]); return a + d * c + n * h * s, a + d * L
LEO = dict(vox=.0125, blend=.045, walk=.95, stride=.62, lift=.10, y=(.10, .10), body=[('chest', (.36, .60), (.10, .62), .135, .125, 1.), ('chest', (.42, .55), (.30, .56), .115, .125, .85), ('hip', (.10, .62), (-.30, .61), .122, .115, .95), ('hip', (-.28, .60), (-.42, .60), .115, .085, .9), ('neck', (.38, .64), (.60, .73), .10, .083, .95), ('head', (.64, .755), (.70, .75), .100, .084, 1.), ('head', (.70, .735), (.795, .712), .064, .050, .95), ('head', (.70, .70), (.77, .685), .038, .03, .9)],
    ears=((.625, .055, .835), .030), eye=(.733, .037, .772, .0115), nose=(.836, .725, .014), tail=[(-.45, .62), (-.60, .50), (-.76, .36), (-.95, .30), (-1.12, .38)], tr=(.040, .024), fr=((.36, .55), .27, .27, .062, .040, .030), hd=((-.36, .57), .25, .23, .17, .083, .042, .028), paw=.043)
GAU = dict(vox=.026, blend=.10, walk=1.05, stride=1.0, lift=.13, y=(.20, .19), body=[('chest', (.62, 1.22), (.20, 1.24), .34, .36, .8), ('chest', (.55, 1.50), (.05, 1.52), .16, .17, .55), ('hip', (.15, 1.18), (-.55, 1.14), .36, .30, .85), ('hip', (-.5, 1.18), (-.78, 1.14), .28, .19, .85), ('neck', (.70, 1.30), (1.08, 1.34), .25, .17, .62), ('head', (1.12, 1.40), (1.28, 1.20), .145, .115, .85), ('head', (1.28, 1.18), (1.42, .99), .10, .078, .95)],
    ears=((1.06, .21, 1.38), .055), eye=(1.24, .105, 1.29, .022), nose=(1.478, .985, .03), tail=[(-.95, 1.22), (-1.02, 1.0), (-1.03, .78), (-1.02, .60)], tr=(.035, .028), fr=((.52, 1.02), .46, .42, .13, .070, .052), hd=((-.66, 1.05), .46, .36, .36, .17, .075, .05), paw=.068)
CHI = dict(vox=.0135, blend=.045, walk=1., stride=.80, lift=.12, y=(.085, .085), body=[('chest', (.30, .78), (.05, .80), .150, .145, .82), ('hip', (.08, .80), (-.28, .82), .148, .135, .85), ('hip', (-.26, .82), (-.38, .80), .130, .085, .85), ('neck', (.34, .86), (.52, 1.10), .085, .058, .9), ('head', (.54, 1.17), (.61, 1.15), .066, .056, .9), ('head', (.61, 1.15), (.735, 1.075), .046, .028, .95)],
    ears=((.50, .050, 1.215), .034), eye=(.612, .047, 1.172, .0125), nose=(.762, 1.066, .012), tail=[(-.43, .84), (-.50, .76), (-.53, .66), (-.53, .60)], tr=(.034, .020), fr=((.29, .72), .32, .34, .062, .030, .020), hd=((-.31, .74), .30, .28, .26, .092, .034, .021), paw=.026)
class Beast:
    def __init__(s, kind, seed=0):
        from skimage.measure import marching_cubes
        s.c = c = dict(leopard=LEO, gaur=GAU, chital=CHI)[kind]; s.k = kind; s.up_ = 0; B = []           # name, a, b, ra, rb, flat, y
        for n, a, b, r0, r1, fl in c['body']: B.append((n, P3(a[0], 0, a[1]), P3(b[0], 0, b[1]), r0, r1, fl))
        T = c['tail']; [B.append((f't{i}', P3(T[i][0], 0, T[i][1]), P3(T[i + 1][0], 0, T[i + 1][1]), lerp(c['tr'][0], c['tr'][1], i / len(T)), lerp(c['tr'][0], c['tr'][1], (i + 1) / len(T)), 1.)) for i in range(len(T) - 1)]
        s.J = {}
        for i, sd in enumerate((1, -1)):
            (sx, sz), l1, l2, r0, r1, r2 = c['fr']; y = sd * c['y'][0]; sh = P3(sx, sz); an = P3(sx - .02, c['paw'] * 1.1); e, _ = ik(sh, an, l1, l2, -1 if 1 else 1); s.J[f'f{i}'] = (sh, e, an, y); V = lambda q: P3(q[0], y, q[1]); B += [(f'f{i}u', V(sh), V(e), r0 * 1.15, r1 * 1.15, 1.), (f'f{i}l', V(e), V(an), r1, r2, 1.), (f'f{i}p', V(an), V(an + P3(c['paw'] * .9, -.12 * c['paw'])), c['paw'] * .85, c['paw'] * .95, 1.)]
            (sx, sz), l1, l2, l3, r0, r1, r2 = c['hd']; y = sd * c['y'][1]; sh = P3(sx, sz); an = P3(sx - .10 * l1 / .25, c['paw'] * 1.1); hk = an + l3 * P3(-.32, .947); k, hk = ik(sh, hk, l1, l2, 1); s.J[f'h{i}'] = (sh, k, hk, an, y); B += [(f'h{i}u', V(sh), V(k), r0, r1 * 1.5, 1.), (f'h{i}l', V(k), V(hk), r1 * 1.4, r2 * 1.1, 1.), (f'h{i}m', V(hk), V(an), r2 * 1.1, r2, 1.), (f'h{i}p', V(an), V(an + P3(c['paw'] * .9, -.12 * c['paw'])), c['paw'] * .82, c['paw'] * .9, 1.)]
        ex, ey, ez = c['ears'][0]; er = c['ears'][1]
        for sd in (1, -1): B.append(('head', P3(ex + er * .3, sd * ey * .85, ez - er * .6), P3(ex, sd * (ey + er * (.25 if kind == 'leopard' else 2.2)), ez + er * (.35 if kind == 'leopard' else .2)), er, er * .75, .9))
        lo = np.min([np.minimum(b[1], b[2]) - max(b[3], b[4]) for b in B], 0) - .08; hi = np.max([np.maximum(b[1], b[2]) + max(b[3], b[4]) for b in B], 0) + .08; v = c['vox']; ax = [np.arange(l, h, v) for l, h in zip(lo, hi)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype(np.float32)
        D = lambda p: np.stack([s.dist(p, b) for b in B], -1); k = c['blend']; dn = np.zeros(G.shape[:3], np.float32); dh = dn.copy(); kh = k * .28
        for b in B:
            if b[0] == 'head': dh += np.exp(-np.minimum(s.dist(G, b) / kh, 40)); continue
            q = 1. if b[0][0] in 'chn' and b[0][1] not in '01' else .55; dn += np.exp(-np.minimum(s.dist(G, b) / (k * q), 40))
        d1, d2 = -np.log(dn + 1e-30) * k, -np.log(dh + 1e-30) * kh; h_ = np.clip(.5 + .5 * (d2 - d1) / k, 0, 1); V, F, _, _ = marching_cubes(d2 * (1 - h_) + d1 * h_ - k * h_ * (1 - h_), 0.); V = V * v + lo; V = V.astype(np.float64)
        F = F[:, ::-1] if np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]).ravel() @ (V[F[:, 0]] - V.mean(0)).ravel() < 0 else F
        d = D(V); names = [b[0] for b in B]; s.un = list(dict.fromkeys(names)); w = np.exp(-np.clip(d - d.min(1)[:, None], 0, 1) / (k * .55)); 
        for i, n in enumerate(names):                      # a leg never pulls on the other side
            if n[0] in 'fh' and n[1] in '01': w[:, i] *= (V[:, 1] * (1 if n[1] == '0' else -1) > -.01)
        W = np.stack([w[:, [i for i, n in enumerate(names) if n == u]].sum(1) for u in s.un], 1); W /= W.sum(1)[:, None]; col = s.paint(V, W, seed); ext = []
        def ball(p, r, cl):
            a = np.linspace(0, math.pi, 7); b = np.arange(10) * math.tau / 10; A_, B_ = np.meshgrid(a, b, indexing='ij'); v_ = np.stack([np.sin(A_) * np.cos(B_), np.sin(A_) * np.sin(B_), np.cos(A_)], -1).reshape(-1, 3) * r + p; ext.append((v_, [(i * 10 + j, (i + 1) * 10 + j, (i + 1) * 10 + (j + 1) % 10, i * 10 + (j + 1) % 10) for i in range(6) for j in range(10)], cl))
        x, y, z, r = c['eye']; e_ = V[W[:, s.un.index('head')] > .8]; near = lambda p: e_[np.argmin(((e_ - p)**2).sum(1))]; x, y, z = near(P3(x, y, z)) - P3(0, r * .35, 0); nz = near(P3(c['nose'][0] + .03, 0, c['nose'][1] + .005)); [ball(P3(x, sd * y, z), r * (1.15 if kind == 'leopard' else 1), (.75, .48, .04) if kind == 'leopard' else (.01, .008, .006)) for sd in (1, -1)]; [ball(P3(x + r * .75, sd * (y + r * .3), z), r * .62, (.004, .004, .004)) for sd in (1, -1)]; ball(nz - P3(c['nose'][2] * .4, 0, 0), c['nose'][2], (.10, .035, .03) if kind == 'leopard' else (.05, .04, .04))
        if kind == 'chital':
            for sd in (1, -1): m = MB(); m.tube([(.535, sd * .035, 1.22), (.46, sd * .10, 1.38), (.42, sd * .19, 1.55), (.46, sd * .20, 1.70), (.52, sd * .15, 1.82)], [.017, .015, .013, .010, .005], M['skin'], 7); m.tube([(.50, sd * .065, 1.29), (.58, sd * .08, 1.36), (.60, sd * .085, 1.43)], [.011, .009, .004], M['skin'], 6); m.tube([(.435, sd * .193, 1.61), (.38, sd * .17, 1.70), (.37, sd * .16, 1.76)], [.010, .008, .004], M['skin'], 6); ext.append((np.vstack(m.v), m.f, (.23, .14, .075)))
        if kind == 'gaur':
            for sd in (1, -1):
                Q = np.array([(1.10, sd * .10, 1.50), (1.06, sd * .27, 1.55), (1.05, sd * .40, 1.66), (1.08, sd * .40, 1.80), (1.12, sd * .33, 1.90)]); m = MB(); from common import catmull; Q = np.array([[np.interp(t, range(5), Q[:, j]) for j in range(3)] for t in np.linspace(0, 4, 13)]); m.tube(Q, np.linspace(.058, .010, 13), M['skin'], 10); v_ = np.vstack(m.v); g = np.repeat(np.linspace(0, 1, 13), 10)[:, None]; ext.append((v_, m.f, lerp(np.array([.42, .36, .20]), np.array([.02, .018, .015]), ss(.55, .85, g))))
        Fs = [tuple(f) for f in F]; Vs = [V]; Ws = [W]; Cs = [col]; n = len(V); hw_ = np.eye(len(s.un))[s.un.index('head')]
        for v_, f_, cl in ext: Fs += [(f[0] + n, f[j] + n, f[j + 1] + n) for f in f_ for j in range(1, len(f) - 1)]; Vs.append(v_); Ws.append(np.tile(hw_, (len(v_), 1))); Cs.append(np.broadcast_to(cl, (len(v_), 3))); n += len(v_)
        # coat: short hairs lying back along the body, skinned with the surface under them
        nf, fl_, fw = dict(leopard=(60000, .026, .0021), gaur=(26000, .040, .0050), chital=(26000, .020, .0024))[kind]; T3 = V[F]; fn = np.cross(T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0]); ar = np.linalg.norm(fn, axis=1); q = np.random.RandomState(9 + seed); i = q.choice(len(F), nf, p=ar / ar.sum()); nn = fn[i] / ar[i][:, None]; b3 = q.dirichlet((1, 1, 1), nf)[..., None]; p = (T3[i] * b3).sum(1); w3 = (W[F[i]] * b3).sum(1); c3 = (col[F[i]] * b3).sum(1) * q.uniform(.62, 1.42, (nf, 1)); lg = sum(w3[:, j] for j, u in enumerate(s.un) if u[0] in 'fh' and u[1] in '01'); hd_ = w3[:, s.un.index('head')]
        dr = np.stack([-1 + .9 * lg, 0 * lg, -.25 - .9 * lg], 1) + q.normal(size=(nf, 3)) * .22; dr -= nn * (dr * nn).sum(1)[:, None]; dr /= np.linalg.norm(dr, axis=1)[:, None] + 1e-9; sd_ = np.cross(nn, dr); L_ = (fl_ * q.uniform(.6, 1.3, nf) * (1 - .55 * np.maximum(hd_, lg)))[:, None]; tip = p + dr * L_ * .92 + nn * L_ * .34; tri = np.stack([p - sd_ * fw - nn * .003, p + sd_ * fw - nn * .003, tip], 1).reshape(-1, 3); Fs += (np.arange(nf * 3).reshape(-1, 3) + n).tolist(); Vs.append(tri); Ws.append(np.repeat(w3, 3, 0)); Cs.append(np.repeat(c3, 3, 0))
        s.V, s.W = np.vstack(Vs), np.vstack(Ws); C = np.vstack(Cs)
        sh = Sh('fur_' + kind); q = sh.objco(); M['fur_' + kind] = sh.out(sh.bsdf(sh.attr('col', 'Color'), .62 if kind == 'leopard' else .5, nrm=sh.bump(sh.noise(sh.scale(q, (1, 1, 1)), 60. if kind == 'leopard' else 30., 4, .7), .25, .01), spec=.25))
        s.o = raw_mesh(kind, s.V, Fs, M['fur_' + kind], True, {'col': (C, 'FLOAT_COLOR')}); print(kind, len(s.V), flush=True)
    @staticmethod
    def dist(p, b):
        _, A_, B_, r0, r1, fl = b; q = p - A_.astype(np.float32); d = (B_ - A_).astype(np.float32); u = np.clip((q @ d) / (d @ d), 0, 1); e = q - u[..., None] * d
        if fl != 1.: e = e * np.array([1, 1 / fl, 1], np.float32)
        return (np.linalg.norm(e, axis=-1) - (r0 + (r1 - r0) * u)) * min(fl, 1.)
    def paint(s, V, W, seed):
        x, y, z = V.T; n = fbm(x * 9 + 3 * y, z * 9 + 2 * y, 4, 7 + seed)[:, None]; leg = sum(W[:, i] for i, u in enumerate(s.un) if u[0] in 'fh' and u[1] in '01'); head = W[:, s.un.index('head')]
        if s.k == 'gaur':
            c = np.array([.034, .019, .012]) * (1 + .5 * n); c = lerp(c, np.array([.06, .036, .022]), (ss(1.35, 1.6, z) * .4)[:, None]); st = ss(.50, .42, z + .03 * n[:, 0]); c = lerp(c, np.array([.36, .28, .165]) * (1 + .35 * n), st[:, None]); c = lerp(c, np.array([.012, .010, .009]), ss(.075, .055, z)[:, None]); c = lerp(c, np.array([.40, .33, .26]), (ss(1.37, 1.43, x) * head * .7)[:, None]); return lerp(c, np.array([.36, .29, .20]), (head * ss(1.42, 1.5, z) * ss(1.0, 1.1, x) * .8)[:, None])
        if s.k == 'chital':
            c = np.array([.36, .145, .045]) * (1 + .3 * n); q = np.random.RandomState(3 + seed); from scipy.spatial import cKDTree; P = V[q.permutation(len(V))[:5000]]; C = []
            for p in P:
                if p[2] > .70 and p[0] < .42 and all(((p - k)**2).sum() > .060**2 for k in C): C.append(p)
            d = cKDTree(np.array(C)).query(V)[0]; c = lerp(c, np.array([.80, .74, .62]), (ss(.021, .013, d) * (z > .70) * (1 - head))[:, None]); c = lerp(c, np.array([.76, .70, .60]), (np.maximum(ss(.70, .655, z) * (1 - leg * .55), .8 * ss(1.10, 1.075, z) * head) * (x > -.42))[:, None]); return lerp(c, np.array([.02, .015, .012]), ss(.05, .035, z)[:, None])
        c = lerp(np.array([.36, .165, .040]), np.array([.44, .24, .085]), ss(.70, .50, z)[:, None]) * (1 + .22 * n); be = np.maximum(ss(.53, .475, z) * (1 - leg) * ss(-.52, -.44, x), ss(.725, .69, z) * head); c = lerp(c, np.array([.74, .66, .52]), be[:, None])
        q = np.random.RandomState(5 + seed); from scipy.spatial import cKDTree; P = V[q.permutation(len(V))]; big = []; grid = {}                                   # Poisson-disc rosette centres on the skin
        rr = lambda p, l, h: .056 if (l < .5 and h < .5 and p[0] > -.45 and p[2] > .48) else .034 if h < .5 else .024
        lg = dict(zip(map(tuple, V), leg)); hd = dict(zip(map(tuple, V), head))
        for p in P[:9000]:
            l, h = lg[tuple(p)], hd[tuple(p)]; r = rr(p, l, h); k = tuple((p // .06).astype(int)); ok = True
            for a in range(-1, 2):
                for b in range(-1, 2):
                    for e in range(-1, 2):
                        for g, rg in grid.get((k[0] + a, k[1] + b, k[2] + e), ()):
                            if ((g - p)**2).sum() < ((r + rg) / 2)**2: ok = False
            if ok: grid.setdefault(k, []).append((p, r)); big.append((p, r))
        C = np.array([b[0] for b in big]); R_ = np.array([b[1] for b in big]); d, i = cKDTree(C).query(V, 2); r = R_[i[:, 0]]; u = d[:, 0] / r * (1 + .22 * fbm(x * 40, (y + z) * 40, 3, 31)); ros = r > .05; ang = fbm(x * 26 + 9 * y, z * 26, 2, 57); ring = ss(.15, .20, u) * ss(.53, .47, u) * (ang > -.36); spot = ss(.46, .36, u); dk = np.where(ros, ring, spot); face = ss(.76, .80, x) * head; dk = dk * (1 - face); c = np.where((ros & (u < .3))[:, None], c * np.array([.80, .72, .62]), c)
        c = lerp(c, np.array([.014, .010, .008]), (dk * .98)[:, None]); return lerp(c, np.array([.016, .012, .01]), (ss(-1.04, -1.07, x))[:, None])
    def pose(s, ph, amp=1., look=0., nod=0., tail=0., crouch=0., crossfade=None):
        """ph: gait cycles; amp 0 = standing; returns posed vertices with the body moving in place (feet travel back under it)"""
        c = s.c; T = {}; st = c['stride']; bob = .012 * c['walk'] * math.sin(4 * math.pi * ph) * amp - crouch; rot = lambda th: np.array([[math.cos(th), 0, math.sin(th)], [0, 1, 0], [-math.sin(th), 0, math.cos(th)]])
        yaw = lambda th: np.array([[math.cos(th), -math.sin(th), 0], [math.sin(th), math.cos(th), 0], [0, 0, 1]]); U = P3(0, 0, bob)
        def seg(n, a, b, a2, b2, y): t0 = math.atan2(-(b - a)[1], (b - a)[0]); t1 = math.atan2(-(b2 - a2)[1], (b2 - a2)[0]); T[n] = (P3(a[0], y, a[1]), P3(a2[0], y, a2[1]), rot(t1 - t0))
        def foot(p):
            p %= 1.
            if p < .64: return st * .64 * (.5 - p / .64), 0., 0.
            v = (p - .64) / .36; e = v * v * (3 - 2 * v); return st * .64 * (-.5 + e), c['lift'] * math.sin(math.pi * v), math.sin(math.pi * v) * .9
        P0 = P3(0, 0, dict(leopard=.60, gaur=1.2, chital=.80)[s.k]); dz = .02 * amp * math.sin(4 * math.pi * ph + .8); T['chest'] = (P0, P0 + U + P3(0, 0, dz * .4), rot(dz * .5) @ yaw(.05 * amp * math.sin(2 * math.pi * ph))); T['hip'] = (P0, P0 + U + P3(0, 0, dz * .4), yaw(-.05 * amp * math.sin(2 * math.pi * ph)))
        n0 = P3(*dict(leopard=(.36, 0, .64), gaur=(.66, 0, 1.32), chital=(.32, 0, .86))[s.k]); h0 = P3(*dict(leopard=(.60, 0, .745), gaur=(1.10, 0, 1.38), chital=(.52, 0, 1.13))[s.k]); nr = yaw(look * .5) @ rot(nod * .6 + .03 * amp * math.sin(4 * math.pi * ph)); n1 = T['chest'][2] @ (n0 - P0) + T['chest'][1]; T['neck'] = (n0, n1, nr); T['head'] = (h0, nr @ (h0 - n0) + n1, yaw(look) @ rot(nod - .03 * amp * math.sin(4 * math.pi * ph)))
        for i, sd in enumerate((1, -1)):
            for nm, off in ((f'f{i}', .5 * i + .25), (f'h{i}', .5 * i)):
                j = s.J[nm]; y = j[-1]; fx, fz, cu = foot(ph + off); fx *= amp; fz *= amp; cu *= amp; sh = j[0] + P3(0, bob); an = j[-2] + P3(fx, fz)
                if nm[0] == 'f': l1, l2 = c['fr'][1:3]; e, an2 = ik(sh, an, l1, l2, -1); seg(nm + 'u', j[0], j[1], sh, e, y); seg(nm + 'l', j[1], j[2], e, an2, y)
                else: l1, l2, l3 = c['hd'][1:4]; a = -.32 - .9 * fx / st - .5 * cu; hk = an + l3 * P3(math.sin(a), math.cos(a)); k, hk = ik(sh, hk, l1, l2, 1); an2 = an; seg(nm + 'u', j[0], j[1], sh, k, y); seg(nm + 'l', j[1], j[2], k, hk, y); seg(nm + 'm', j[2], j[3], hk, an2, y)
                q = j[-2]; T[nm + 'p'] = (P3(q[0], y, q[1]), P3(an2[0], y, an2[1]), rot(cu * .8))
        tl = c['tail']; a = P3(tl[0][0], 0, tl[0][1]); pa = T['hip'][2] @ (a - P0) + T['hip'][1]; R_ = np.eye(3)
        for i in range(len(tl) - 1): R_ = R_ @ yaw((.10 + .10 * i) * math.sin(tail * 2.1 - .8 * i)) @ rot(.05 * math.sin(tail * 1.3 - i)); b = P3(tl[i + 1][0], 0, tl[i + 1][1]); T[f't{i}'] = (a, pa, R_); pa = R_ @ (b - a) + pa; a = b
        o = np.zeros_like(s.V)
        for i, u in enumerate(s.un): a, a2, R_ = T[u]; o += s.W[:, i:i + 1] * ((s.V - a) @ R_.T + a2)
        setco_(s.o, o)
def setco_(o, V): o.data.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); o.data.update()
class Body(MB):
    def tube(s, P, r, mat, n=8):
        P = np.asarray(P, float); r = np.broadcast_to(r, len(P)); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-12; ref = np.eye(3)[np.argmin(np.abs(D).max(0))]; u = np.cross(D, ref); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(D, u); a = np.arange(n) * math.tau / n
        V = P[:, None] + r[:, None, None] * (u[:, None] * np.cos(a)[None, :, None] + w[:, None] * np.sin(a)[None, :, None]); s.add(V.reshape(-1, 3), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)], mat, True)
class Man:
    """jointed worker, faces +x.  update(ph, mode): 'back' stepping backwards warily, 'run', 'pull' hauling a rope"""
    def __init__(s, hat='m_yel', coat='hiviz', trou='trou', k=1.): s.a = (hat, coat, trou); mb = s.mesh(0, 'back'); s.o = mb.obj('man'); s.o.scale = (k,) * 3
    def update(s, ph, mode): setco_(s.o, np.vstack(s.mesh(ph, mode).v))
    def mesh(s, ph, mode):
        hat, coat, tr = s.a; mb = Body(); sk = M['skin']; UP = P3(0, 0, 1); w = 2 * math.pi * ph; le, st, lf, hz = dict(back=(-.06, .22, .07, .88), run=(.30, .62, .26, .86), pull=(-.34, .10, .02, .74))[mode]; hz += (.05 * abs(math.sin(w)) if mode == 'run' else .012 * math.sin(2 * w)); ax = P3(math.sin(le), 0, math.cos(le)); hip = P3(0 if mode != 'pull' else -.28, 0, hz); ch = hip + ax * .46; hd = hip + (ax * .72 + P3(.03, 0, .01) if mode != 'pull' else ax * .70 + P3(.08, 0, .02)); F = P3(math.cos(le * .3), 0, -math.sin(le * .3)); U = np.cross(F, P3(0, 1, 0)); U = U if U[2] > 0 else -U
        ct = M[coat]; mb.tube([hip + ax * .02, hip - ax * .06, hip - ax * .13], [.158, .155, .10], M[tr], 12); mb.tube([hip - ax * .03, hip + ax * .10, ch, hip + ax * .55, hip + ax * .60], [.165, .165, .185, .13, .07], ct, 12)
        if coat == 'hiviz': mb.tube([hip + ax * .20, hip + ax * .25], [.178, .180], M['m_white'], 12)
        mb.tube([hip + ax * .57, hd], [.055, .05], sk, 8); ell(mb, hd, (.098, .128), sk); ell(mb, hd + F * .10 - U * .012, (.017, .030), sk, UP, 6); [ell(mb, hd + F * .086 + P3(0, y, 0) + U * .02, (.013, .013), M['m_dark'], UP, 6) for y in (-.036, .036)]; ell(mb, hd + F * .093 - U * .045, (.012, .036), M['m_dark'], P3(0, 1, 0), 6); mb.lathe(hd + U * .035, hd + U * .2, [(0, .150), (.012, .132), (.06, .125), (.105, .085), (.125, .01)], M[hat], 14)
        for y, o in ((.095, 0.), (-.095, .5)):
            p = (ph + o) % 1; q = .62 if mode == 'back' else .40
            if p < q: x = st * (.5 - p / q); z = 0
            else: v = (p - q) / (1 - q); x = st * (-.5 + v * v * (3 - 2 * v)); z = lf * math.sin(math.pi * v)
            if mode == 'back': x = -x
            if mode == 'pull': x, z = (.30, 0) if y > 0 else (.02, 0); x += .02 * math.sin(w)
            f = P3(x - (.10 if mode == 'run' and z > 0 else 0), y, z + .085); a = hip + P3(0, y, -.03); k, f = bone(a, f, .43, .43, P3(1, 0, .1)); mb.tube([a, k, f], [.10, .077, .055], M[tr], 9); tl = (.9 * z / lf if lf and mode == 'run' else .3 * z); mb.tube([f + P3(-.07, 0, -.035), f + P3(.03, 0, -.045), f + P3(.17 * math.cos(tl), 0, -.05 - .17 * math.sin(tl))], [.045, .05, .032], M['m_dark'], 7)
        for y, o in ((.20, .5), (-.20, 0.)):
            a = ch + ax * .05 + P3(0, y, 0); sw = math.sin(w + 2 * math.pi * o)
            h = {'back': a + P3(.36, .08 * np.sign(y) + .03 * sw, .10 + .03 * sw), 'run': a + P3(.12 + .26 * sw, -.05 * np.sign(y), -.25 + .16 * sw), 'pull': P3(.32 if y > 0 else .16, 0, 1.0 + .01 * math.sin(2 * w))}[mode]
            e, h = bone(a, h, .30, .27, P3(-.3, .5 * np.sign(y), -.8)); mb.tube([a, e, lerp(e, h, .9)], [.066, .054, .042], M['m_or'] if coat == 'hiviz' else ct, 8); d = (h - e) / np.linalg.norm(h - e); ell(mb, h + d * .04, (.036, .070), sk, d if mode != 'back' else UP, 7)
        return mb
