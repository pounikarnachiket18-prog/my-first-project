"""Digital clay: statues and people built from blended round shapes (signed distance fields) and turned into meshes. Pure numpy; results are cached.
Units metres, z up, everything faces +x."""
import os, math, hashlib, pickle, numpy as np
from skimage.measure import marching_cubes
CACHE = os.environ.get('KCACHE', '/tmp/kcache'); os.makedirs(CACHE, exist_ok=True)
v3 = lambda *a: np.array(a, float)
def rot(ax, a):
    c, s = math.cos(a), math.sin(a); return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax], float)
class Clay:
    def __init__(s): s.p = []; s.M = np.eye(3); s.o = np.zeros(3); s.s = 1.; s.c = (.5, .5, .5); s.k = .05
    def _t(s, a): return s.M @ (np.asarray(a, float) * s.s) + s.o
    def cone(s, a, b, ra, rb=None, c=None, k=None): s.p.append(('c', s._t(a), s._t(b), ra * s.s, (ra if rb is None else rb) * s.s, c or s.c, (s.k if k is None else k) * s.s)); return s
    def ell(s, a, r, R=None, c=None, k=None): s.p.append(('e', s._t(a), np.asarray(r, float) * s.s, s.M @ (np.eye(3) if R is None else R), None, c or s.c, (s.k if k is None else k) * s.s)); return s
    def box(s, a, r, R=None, rd=.03, c=None, k=None): s.p.append(('b', s._t(a), np.asarray(r, float) * s.s, s.M @ (np.eye(3) if R is None else R), rd * s.s, c or s.c, (s.k if k is None else k) * s.s)); return s
    def chain(s, P, r, c=None, k=None):
        r = np.broadcast_to(r, len(P)); [s.cone(P[i], P[i + 1], r[i], r[i + 1], c, k) for i in range(len(P) - 1)]; return s
    def mesh(s, h, clip=None):
        """-> V, F, vertex colours"""
        key = hashlib.md5(pickle.dumps((s.p, h, clip, 3))).hexdigest(); f = f'{CACHE}/{key}.npz'
        if os.path.exists(f): z = np.load(f); return z['V'], z['F'], z['C']
        lo, hi = [], []
        for p in s.p:
            if p[0] == 'c': lo.append(np.minimum(p[1] - p[3], p[2] - p[4])); hi.append(np.maximum(p[1] + p[3], p[2] + p[4]))
            else: e = np.abs(p[3]) @ p[2]; lo.append(p[1] - e); hi.append(p[1] + e)
        L = np.min(lo, 0) - 3 * h; H = np.max(hi, 0) + 3 * h
        if clip: L = np.maximum(L, clip[0]); H = np.minimum(H, clip[1])
        n = np.ceil((H - L) / h).astype(int) + 1; D = np.full(n, 9., np.float32); B = np.full(n, 9., np.float32); I = np.zeros(n, np.int16); cols = sorted({p[5] for p in s.p})
        for p, l, u in zip(s.p, lo, hi):
            m = 2 * p[6] + 3 * h; a = np.clip(np.floor((l - m - L) / h).astype(int), 0, n); b = np.clip(np.ceil((u + m - L) / h).astype(int) + 1, 0, n)
            if (b <= a).any(): continue
            sl = tuple(slice(i, j) for i, j in zip(a, b)); X = np.stack(np.meshgrid(*[L[i] + h * np.arange(a[i], b[i]) for i in range(3)], indexing='ij'), -1)
            if p[0] == 'c':
                q = X - p[1]; ba = p[2] - p[1]; t = np.clip((q @ ba) / max(ba @ ba, 1e-9), 0, 1); d = np.linalg.norm(q - t[..., None] * ba, axis=-1) - (p[3] + (p[4] - p[3]) * t)
            elif p[0] == 'e':
                q = (X - p[1]) @ p[3]; k0 = np.linalg.norm(q / p[2], axis=-1); k1 = np.linalg.norm(q / p[2]**2, axis=-1); d = k0 * (k0 - 1) / np.maximum(k1, 1e-6)
            else:
                q = np.abs((X - p[1]) @ p[3]) - p[2] + p[4]; d = np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - p[4]
            o = D[sl]; w = np.clip(.5 + .5 * (o - d) / max(p[6], 1e-6), 0, 1); D[sl] = o * (1 - w) + d * w - p[6] * w * (1 - w); g = d < B[sl]; I[sl][g] = cols.index(p[5]); B[sl] = np.minimum(B[sl], d)
        if clip: D[0], D[-1], D[:, 0], D[:, -1], D[:, :, 0], D[:, :, -1] = (h,) * 6
        V, F, _, _ = marching_cubes(D, 0.); i = np.rint(V).astype(int); C = np.array(cols, np.float32)[I[i[:, 0], i[:, 1], i[:, 2]]]; V = (V * h + L).astype(np.float32); F = F.astype(np.int32)
        np.savez(f, V=V, F=F, C=C); return V, F, C
def bone(a, b, l1, l2, hint):
    a, b, h = (np.array(q, float) for q in (a, b, hint)); d = b - a; L = np.linalg.norm(d); d = d / L
    if L > (l1 + l2) * .995: L = (l1 + l2) * .995; b = a + d * L
    k = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = h - d * h.dot(d); h /= np.linalg.norm(h) + 1e-9; return a + d * k + h * math.sqrt(max(l1 * l1 - k * k, 0)), b
ST = (.5, .5, .5); SKIN = (.27, .115, .050); SKIN2 = (.36, .165, .075); HAIR = (.012, .009, .008); GOLD = (.75, .42, .08)
# ------------------------------------------------------------------ animals
def elephant(c=None, full=True, trunk=0):
    c = c or Clay(); c.k = .14
    c.ell((0, 0, 2.02), (1.4, .80, .92)).ell((-.75, 0, 2.0), (.8, .74, .88)).ell((.85, 0, 2.12), (.7, .70, .85))
    c.ell((1.55, 0, 2.62), (.56, .50, .62)).ell((1.72, .2, 2.95), (.27, .25, .26)).ell((1.72, -.2, 2.95), (.27, .25, .26))
    T = {0: [(1.95, 0, 2.45), (2.22, 0, 1.95), (2.28, 0, 1.35), (2.24, 0, .85), (2.34, 0, .48), (2.56, 0, .50)], 1: [(1.95, 0, 2.45), (2.3, 0, 2.05), (2.5, 0, 1.6), (2.78, 0, 1.45), (2.98, 0, 1.72), (2.9, 0, 2.0)]}[trunk]
    c.chain(T, [.33, .25, .20, .165, .135, .10])
    for s in (-1, 1):
        c.ell((1.22, s * .70, 2.38), (.40, .085, .62), rot('z', s * .5) @ rot('x', -s * .12), k=.05); c.ell((1.12, s * .78, 2.02), (.26, .07, .34), rot('z', s * .5), k=.05)
        c.chain([(1.86, s * .27, 2.28), (2.18, s * .33, 1.98), (2.52, s * .30, 1.98)], [.10, .075, .03], k=.04); c.ell((1.94, s * .36, 2.66), (.05, .035, .06), k=.03)
        for x in (.92, -.98): c.chain([(x, s * .42, 1.7), (x + .03, s * .43, .85), (x, s * .43, .18)], [.38, .27, .29]); c.ell((x + .08, s * .43, .1), (.34, .31, .13), k=.05)
    c.chain([(-1.42, 0, 2.3), (-1.58, 0, 1.7), (-1.55, 0, 1.05)], [.09, .05, .07], k=.05); return c
def lion(c=None):
    """rampant-proud temple lion"""
    c = c or Clay(); c.k = .06; c.ell((0, 0, .95), (.72, .30, .34)).ell((.5, 0, 1.12), (.36, .36, .46)).ell((-.55, 0, .92), (.34, .30, .36)).ell((.80, 0, 1.62), (.26, .25, .27)).ell((1.03, 0, 1.52), (.19, .16, .13)).ell((1.05, 0, 1.40), (.14, .12, .06), k=.02)
    for i in range(11): a = math.pi * 2 * i / 11; c.ell((.60 + .05 * math.cos(a), .31 * math.sin(a), 1.62 + .31 * math.cos(a)), (.17, .13, .13), k=.03)
    for s in (-1, 1):
        c.ell((.92, s * .12, 1.72), (.06, .05, .05), k=.02); c.ell((.68, s * .2, 1.90), (.05, .07, .09), k=.02); c.chain([(.62, s * .22, 1.0), (.66, s * .23, .5), (.68, s * .23, .12)], [.17, .11, .11]); c.ell((.78, s * .23, .08), (.18, .12, .08)); c.chain([(-.6, s * .22, .9), (-.72, s * .24, .5), (-.6, s * .24, .12)], [.22, .12, .10]); c.ell((-.5, s * .24, .08), (.18, .12, .08))
    c.chain([(-.85, 0, 1.05), (-1.12, 0, 1.35), (-1.0, 0, 1.75), (-.72, 0, 1.72)], [.07, .055, .05, .09]); return c
def nandi(c=None):
    c = c or Clay(); c.k = .12; c.ell((0, 0, .72), (1.2, .58, .62)).ell((.55, 0, 1.32), (.40, .28, .36)).ell((-.7, 0, .7), (.62, .60, .55)).cone((.85, 0, 1.05), (1.35, 0, 1.62), .42, .28).ell((1.55, 0, 1.70), (.32, .24, .25)).ell((1.86, 0, 1.56), (.2, .16, .15), k=.06)
    for s in (-1, 1): c.chain([(1.42, s * .16, 1.9), (1.44, s * .27, 2.12), (1.52, s * .2, 2.32)], [.07, .055, .02], k=.03); c.ell((1.35, s * .36, 1.72), (.08, .2, .09), k=.03); c.chain([(.8, s * .42, .5), (1.35, s * .46, .22), (.85, s * .5, .14)], [.24, .15, .12], k=.05); c.chain([(-.6, s * .5, .5), (-.15, s * .68, .25), (-.7, s * .7, .13)], [.32, .17, .12], k=.05)
    for i in range(12): a = math.pi * i / 11 - math.pi / 2; c.ell((1.08 + .16 * math.cos(a), .43 * math.sin(a), 1.12 + -.18 * math.cos(a)), (.06,) * 3, k=.01)
    return c
# ------------------------------------------------------------------ people
def human(c=None, hip=(0, 0, .92), lean=0., side=0., twist=0., hr=(.2, -.3, .85), hl=(.2, .3, .85), fr=(0, -.11), fl=(0, .11), zr=0., zl=0., skin=SKIN, low='dhoti', cloth=(.62, .56, .44), top=None, head='turban', tcol=(.55, .10, .03), female=False, nod=0., arms=True, face=True, hand=True, elr=None, ell_=None):
    c = c or Clay(); c.k = .045; hip = np.array(hip, float); ax = rot('y', lean) @ rot('x', -side) @ v3(0, 0, 1); f = rot('z', twist) @ rot('y', lean) @ v3(1, 0, 0); r = np.cross(f, ax); r /= np.linalg.norm(r); f = np.cross(ax, r); R = np.stack([f, -r, ax], 1); tc = top or skin
    P = lambda a, b, z: hip + f * a - r * b + ax * z; w = .85 if female else 1.
    c.ell(P(0, 0, .02), (.125, .168, .12), R, c=cloth).ell(P(.005, 0, .16), (.098 * w, .135 * w, .15), R, c=skin if female else tc).ell(P(.0, 0, .36), (.115, .172 * (.9 if female else 1), .17), R, c=tc).cone(P(-.01, 0, .50), P(.012, 0, .60), .058, .052, c=skin)
    if female: [c.ell(P(.09, s * .075, .36), (.07, .07, .07), R, c=tc, k=.03) for s in (-1, 1)]
    else: [c.ell(P(.065, s * .075, .405), (.06, .085, .06), R, c=tc) for s in (-1, 1)]
    H = R @ rot('y', nod); hd = P(.022, 0, .70); q = lambda a, b, z: hd + H @ v3(a, b, z)
    c.ell(hd, (.095, .078, .118), H, c=skin, k=.02).ell(q(.035, 0, -.065), (.058, .052, .055), H, c=skin)
    if face:
        c.ell(q(.100, 0, -.008), (.020, .014, .030), H, c=skin, k=.012); c.ell(q(.088, 0, -.055), (.014, .026, .010), H, c=tuple(v * .62 for v in skin), k=.004)
        for s in (-1, 1): c.ell(q(.012, s * .080, -.005), (.022, .010, .032), H, c=skin, k=.01); c.ell(q(.086, s * .034, .016), (.010, .017, .008), H, c=(.02, .015, .012), k=.003); c.ell(q(.090, s * .034, .040), (.008, .024, .006), H, c=HAIR, k=.004)
        if not female and head == 'turban': c.ell(q(.094, 0, -.040), (.012, .040, .010), H, c=HAIR, k=.004)
    if head == 'turban':
        for i, (z, rr, t) in enumerate(((.055, .088, .034), (.088, .084, .038), (.118, .062, .036))):
            n = 12; tl = .16 * (-1)**i; [c.cone(q(rr * math.cos(a) * 1.08 - .006, rr * math.sin(a), z + tl * rr * math.sin(a) + .02 * math.cos(a)), q(rr * math.cos(b) * 1.08 - .006, rr * math.sin(b), z + tl * rr * math.sin(b) + .02 * math.cos(b)), t, c=tcol, k=.006) for a, b in zip(np.arange(n) * 2 * np.pi / n, (np.arange(n) + 1) * 2 * np.pi / n)]
        c.ell(q(-.005, 0, .115), (.07, .065, .05), H, c=tcol).chain([q(-.09, .02, .05), q(-.12, .03, -.05), q(-.115, .03, -.16)], [.03, .03, .018], c=tcol)
    elif head == 'crown':
        c.cone(q(-.005, 0, .06), q(-.005, 0, .09), .098, .10, k=.01).cone(q(-.005, 0, .09), q(-.012, 0, .30), .085, .045, k=.015).ell(q(-.012, 0, .345), (.035,) * 3, k=.01); [c.ell(q(-.005 + .098 * math.cos(a), .098 * math.sin(a), .085), (.017,) * 3, k=.005) for a in np.arange(8) * math.pi / 4]
    elif head == 'hair': c.ell(q(-.018, 0, .022), (.098, .088, .112), H, c=HAIR, k=.01)
    for s, h, hn in ((-1, hr, elr), (1, hl, ell_)):
        if not arms: break
        sh = P(0, s * .178, .425); h = np.array(h, float); e, h = bone(sh, h, .285, .26, (np.array(hn) if hn is not None else -v3(0, 0, .8) + s * -r * .5 - f * .5)); a = 0.8 if female else 1.
        c.ell(sh, (.064 * a, .064 * a, .066 * a), c=tc).chain([sh, sh * .55 + e * .45, e], [.054 * a, .050 * a, .038 * a], c=skin); c.chain([e, e * .65 + h * .35, h], [.040 * a, .042 * a, .025 * a], c=skin)
        if hand: d = (h - e) / np.linalg.norm(h - e); c.ell(h + d * .045, (.036, .036, .042), c=skin, k=.02)
        if female or head == 'crown': [c.cone(h - d * (.03 + .018 * i), h - d * (.036 + .018 * i), .034 * a, c=GOLD if female else skin, k=.002) for i in range(3)]
    if low == 'saree':
        n = 14
        c.chain([P(0, 0, .02), hip * .5 + v3(-.02, 0, .30), v3(hip[0] - .03, 0, .06)], [.165, .195, .25], c=cloth, k=.05)
        for i in range(n * 2): a = math.pi * i / n; c.chain([hip + v3(.12 * math.cos(a), .15 * math.sin(a), -.06), v3(hip[0] - .03 + .24 * math.cos(a), .24 * math.sin(a), .03)], [.018, .036], c=cloth, k=.02)
        return c
    for s, ft, z in ((-1, fr, zr), (1, fl, zl)):
        h = hip - r * s * .088 * 1. * (1) if False else P(0, s * .09, -.03); an = v3(ft[0], ft[1], .085 + z); kn, an = bone(h, an, .43, .42, v3(1, s * .12, .15)); 
        if low == 'dhoti': c.chain([h, h * .5 + kn * .5, kn], [.098, .10, .082], c=cloth).cone(kn, kn * .75 + an * .25, .078, .070, c=cloth)
        else: c.chain([h, h * .5 + kn * .5, kn], [.088, .078, .056], c=skin)
        c.chain([kn, kn * .62 + an * .38, an], [.052, .054, .034], c=skin).cone(an - v3(.03, 0, .045), an + v3(.14, 0, -.055), .036, .026, c=skin)
    if low == 'dhoti': c.chain([P(.10, 0, .0), P(.13, 0, -.20), P(.10, 0, -.38)], [.045, .05, .03], c=cloth, k=.03); c.ell(P(0, 0, .085), (.128, .165, .03), R, c=tuple(v * .75 for v in cloth), k=.01)
    return c
def deity(i=0):
    """niche figures; stone. 0 dancing, 1 standing at ease, 2 warrior with raised arms, 3 river goddess"""
    kw = dict(skin=ST, cloth=ST, head='crown', low='bare'); c = Clay(); c.c = ST
    p = [dict(hip=(0, .05, .86), side=.16, hr=(.12, -.62, 1.5), hl=(.2, .55, 1.62), fr=(0, -.22), fl=(.16, .34), zl=.10), dict(hip=(0, .05, .9), side=.08, hr=(.12, -.24, 1.02), hl=(.1, .38, .92), fr=(0, -.12), fl=(.08, .2)), dict(hip=(0, 0, .80), side=-.10, hr=(.1, -.45, 1.85), hl=(.15, .60, 1.35), fr=(0, -.38), fl=(0, .36)), dict(hip=(0, .08, .9), side=.2, hr=(.15, -.30, 1.6), hl=(.1, .36, .9), fr=(0, -.05), fl=(.05, .16), female=True)][i]
    human(c, **{**kw, **p}); sh = 1.30
    if i in (0, 2): d = Clay(); [c.chain([v3(-.03, s * .17, sh), v3(-.02, s * .42, sh + .12 * q), v3(.1, s * .60, sh + .32 * q - .1)], [.05, .042, .035], c=ST) for s in (-1, 1) for q in ((-1.6,) if i == 0 else (.4,))]
    c.chain([(-.06, -.17, 1.35), (.11, 0, 1.12), (-.02, .15, .95)], .014, c=ST, k=.01); c.cone((.02, 0, .82), (.02, 0, .87), .17, .165, c=ST, k=.02); return c
def ravana():
    """relief: Shiva and Parvati at ease on the mountain while ten-headed Ravana strains beneath it. Faces +x, 5.2 wide, 6 high"""
    c = Clay(); c.c = ST; rg = np.random.RandomState(4)
    for z in np.arange(3.0, 3.75, .28):                    # the mountain: stacked angular boulders
        for y in np.arange(-2.4, 2.41, .46): c.box((-.25 + rg.uniform(-.1, .12), y + rg.uniform(-.1, .1), z), (.55, .25, .16), rot('z', rg.uniform(-.2, .2)), .06, k=.02)
    kw = dict(skin=ST, cloth=ST, low='bare', head='crown')
    def at(o, s, R=np.eye(3)): c.o, c.s, c.M = v3(*o), s, R
    at((.12, -.45, 3.75), 1.18); human(c, hip=(0, 0, .16), side=-.12, hr=(.28, -.50, .30), hl=(.22, .62, .72), fr=(.50, -.42), fl=(.62, .22), **kw)
    c.chain([(0, .17, .58), (.05, .45, .72), (.12, .58, 1.05)], [.05, .04, .034], k=.03).chain([(0, -.17, .58), (.05, -.46, .72), (.12, -.55, 1.1)], [.05, .04, .034], k=.03)
    at((.14, .62, 3.75), 1.02); human(c, hip=(0, 0, .16), side=-.30, twist=-.5, hr=(.25, -.55, .75), hl=(.2, .42, .25), fr=(.45, .05), fl=(.5, .35), **{**kw, 'female': True})
    for i, y in enumerate((-2.0, -1.45, 1.55, 2.05)): at((-.05, y, 3.72), .82); human(c, hip=(0, 0, .88), side=.1 * (-1)**i, hr=(.15, -.25, 1.45), hl=(.15, .28, 1.1 + .3 * (i % 2)), **kw)
    at((.10, 0, .12), 1.75)                                  # Ravana, kneeling, twenty arms spread against the mountain
    human(c, hip=(0, .05, .52), lean=.05, hr=(.05, -.70, 1.52), hl=(.05, .70, 1.52), fr=(-.1, -.50), fl=(.40, .45), **kw)
    for s in (-1, 1):
        for j in range(8): a = -.5 + j * .24; e = v3(.02, s * (.40 + .05 * math.cos(a)), 1.0 + .28 * math.sin(a) + .05); h = v3(.10, s * (.80 + .16 * math.cos(a)), .98 + .62 * math.sin(a) + .12); c.chain([(-.04, s * .17, .97), e, h], [.052, .044, .032], k=.02).ell(h, (.045,) * 3, k=.02)
        for j in range(1, 5): y = s * .150 * j * (1 - .02 * j); z = 1.235 - .012 * j * j; x = .06 - .035 * j; c.ell((x, y, z), (.085, .070, .105), k=.008).cone((x, y, z + .07), (x - .01, y, z + .23), .072, .034, k=.008).ell((x - .01, y, z + .26), (.027,) * 3, k=.005).ell((x + .088, y, z - .01), (.017, .013, .025), k=.008); [c.ell((x + .076, y + q * .028, z + .02), (.011, .015, .009), k=.004) for q in (-1, 1)]
    at((0, 0, 0), 1.); return c
# ------------------------------------------------------------------ animated workers and the queen
def tool(c, a, b, ra, col, k=.004): c.cone(a, b, ra, c=col, k=k)
WOOD = (.20, .10, .04); IRON = (.05, .052, .058)
LOOKS = [dict(tcol=(.62, .07, .02), cloth=(.66, .60, .48)), dict(tcol=(.72, .34, .03), cloth=(.50, .44, .34), skin=SKIN2), dict(tcol=(.62, .58, .50), cloth=(.55, .30, .12)), dict(tcol=(.10, .18, .30), cloth=(.64, .60, .52), skin=SKIN2)]
NC_, NW = 10, 12
def mason(i, look=0, low=False):
    """hammer and chisel; i of NC_ poses in one blow"""
    u = i / NC_; fl = low; q = .5 - .5 * math.cos(2 * math.pi * u**.62); L = LOOKS[look]; c = Clay(); zc = .24 if low else 1.12                      # slow lift, fast blow
    tip = v3(.72, 0, zc - .12); ch = v3(.52, .06, zc + .06); hd = v3(.42 - .30 * q, -.06 - .20 * q, zc + .16 + .52 * q); hip = (0, 0, .56) if low else (-.04, 0, .88)
    human(c, hip=hip, lean=(.66 if low else .24) - .18 * q, twist=-.35 * q, hr=hd, hl=ch, fr=(-.28, -.20), fl=(.30, .18), nod=.25, **L)
    tool(c, ch + (ch - tip) * .35, tip, .017, IRON); d = v3(.30, .12, -.10 + .75 * q); d /= np.linalg.norm(d); hh = hd + d * .24; tool(c, hd - d * .08, hh, .018, WOOD); w = np.cross(d, v3(0, 1, 0)); w /= np.linalg.norm(w); c.cone(hh - w * .075, hh + w * .075, .042, c=IRON, k=.004); return c
def carrier(i, look=0, load=True):
    """walks with a basket of broken stone on the head; i of NW poses in one stride of 1.3 m"""
    a = 2 * math.pi * i / NW; c = Clay(); L = LOOKS[look]; st = lambda p: (.33 * math.cos(p), max(0., -math.sin(p)) * .15); (xr, zr), (xl, zl) = st(a), st(a + math.pi); b = .015 * math.cos(2 * a)
    top = v3(.03, 0, 1.80 + b); human(c, hip=(0, 0, .90 + b), lean=.03, hr=(.05, -.22, 1.84 + b) if load else (-.25 * math.cos(a) + .05, -.27, .92), hl=(.05 + .25 * math.cos(a), .27, .93), fr=(xr, -.09), fl=(xl, .09), zr=zr, zl=zl, elr=(.2, -1, .2) if load else None, **L)
    if load:
        B = (.34, .20, .07); [c.ell(top + v3(0, 0, .03 + .035 * j), (.15 + .024 * j, .15 + .024 * j, .032), c=B, k=.006) for j in range(5)]; rg = np.random.RandomState(look); [c.ell(top + v3(*(rg.uniform(-.13, .13, 2)), .20 + rg.uniform(0, .05)), rg.uniform(.055, .085, 3), c=(.26, .235, .21), k=.004) for _ in range(9)]
    return c
def queen(i=0):
    """seen from behind at the balcony; i sways the loose end of her veil"""
    c = Clay(); SR, BL, V = (.50, .012, .045), (.62, .30, .02), (.62, .03, .06); s = .012 * math.sin(i / 8 * 2 * math.pi)
    human(c, hip=(0, 0, .95), lean=.04, hr=(.36, -.26, 1.06), hl=(.30, .16, 1.30), female=True, low='saree', cloth=SR, top=BL, head='hair', skin=SKIN2, nod=.02)
    hd = v3(.045, 0, 1.65); c.ell(hd + v3(-.115, 0, -.005), (.062, .070, .066), c=HAIR, k=.015)                                                      # bun with jasmine
    [c.ell(hd + v3(-.115 + .012 * math.cos(3 * a), .072 * math.cos(a), -.005 + .070 * math.sin(a)), (.017,) * 3, c=(.85, .82, .72), k=.002) for a in np.arange(14) * math.pi / 7]
    c.cone(hd + v3(-.165, -.03, .02), hd + v3(-.185, .03, .01), .010, c=GOLD, k=.002); [c.chain([hd + v3(.02, q * .083, -.03), hd + v3(.02, q * .088, -.075)], [.014, .022], c=GOLD, k=.002) for q in (-1, 1)]
    [c.ell(v3(.03 + .092 * math.cos(a), .088 * math.sin(a), 1.475 - .012 * math.cos(a)), (.013,) * 3, c=GOLD, k=.002) for a in np.arange(22) * 2 * math.pi / 22]
    for j in range(7):                                                                                                                                # veil: seven soft pleats side by side
        o = (j - 3) * .026; e = GOLD if j in (0, 6) else V; g = .006 * (j % 2)
        c.chain([(.135 + g, .05 + o, 1.10), (.12 + g, -.07 + o * .8, 1.28), (.035, -.135 + o * .55, 1.435 - abs(o) * .3), (-.085 - g, -.10 + o * .8, 1.36), (-.135 - g, -.06 + o * 1.1 + s, 1.12), (-.20 - g, -.05 + o * 1.35 + 2 * s, .72), (-.27 - g, -.04 + o * 1.7 + 3.5 * s, .30)], [.017, .018, .018, .019, .020, .024, .029], c=e, k=.012)
    for q in np.arange(14) * 2 * math.pi / 14: c.ell((.0 + .13 * math.cos(q), .17 * math.sin(q), 1.035), (.016,) * 3, c=GOLD, k=.004)
    [c.ell((-.03 + .275 * math.cos(q), .275 * math.sin(q), .05), (.03, .03, .022), c=GOLD, k=.01) for q in np.arange(40) * 2 * math.pi / 40]; return c
if __name__ == '__main__':
    import sys, time
    from multiprocessing import Pool
    def job(f): t = time.time(); V, F, _ = f[1]().mesh(f[2]); return f[0], len(V), len(F), round(time.time() - t, 1), (V.min(0).round(2), V.max(0).round(2))
    J = [('elephant', elephant, .05), ('lion', lion, .03), ('nandi', nandi, .035), ('deity0', lambda: deity(0), .02), ('ravana', ravana, .035), ('mason', lambda: mason(3), .014), ('carrier', lambda: carrier(2), .014), ('queen', queen, .008)]
    for j in J: print(*job(j), flush=True)
