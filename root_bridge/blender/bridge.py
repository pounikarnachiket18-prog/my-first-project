"""The living bridge: a rubber fig on the left bank whose aerial roots are led across the river, thicken year by year and knit together. Also the bamboo bridge the flood takes."""
from gorge import *
L_ = 16.6; W2 = .72                                                               # half span, half width of the walkway
def deckz(x): return DECK + .25 + .55 * (np.abs(x) / L_) ** 2 * 1.6 - .55
def rootmat(name="root", col=(.30, .215, .140), moss=.75):
    k = M(name, rough=.82); P = k.coord(); m = k.math; g = k.node("NewGeometry"); nz = k.node("SeparateXYZ", {0: g.outputs["Normal"]}).outputs[2]; ln = k.node("Attribute", attribute_name="ln").outputs[2]; rd = k.node("Attribute", attribute_name="rd").outputs[2]
    st = k.node("CombineXYZ", {0: m('MULTIPLY', ln, 1.3), 1: m('MULTIPLY', rd, 37.), 2: k.node("Attribute", attribute_name="an").outputs[2]}).outputs[0]; f = k.noise(4., 5, k.node("Mapping", {"Vector": st, "Scale": (.8, 1., 2.6)}).outputs[0], .65); c = k.mix(mapr(k, f, .32, .68), (*[v * .42 for v in col], 1), (*[v * 1.35 for v in col], 1)); c = k.mix(m('MULTIPLY', mapr(k, rd, .55, 1.), .45), c, (.30, .27, .23, 1))
    ms = m('MULTIPLY', mapr(k, m('ADD', nz, m('MULTIPLY', m('SUBTRACT', k.noise(1.9, 6, P, .7), .5), 2.2)), .50, 1.05), moss); c = k.mix(ms, c, k.mix(k.noise(9., 4, P), (.030, .068, .009, 1), (.095, .160, .020, 1))); k.base(c); rings = k.noise(26., 3, k.node("CombineXYZ", {0: m('MULTIPLY', ln, 1.), 1: rd, 2: 0.}).outputs[0], .5); k.bump(m('ADD', m('MULTIPLY', f, 1.), m('MULTIPLY', rings, .35)), .75, .022); return fog(k).m
def sm(P, n):
    """smooth curve through the points."""
    from scipy.interpolate import CubicSpline
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return CubicSpline(d / d[-1], P)(np.linspace(0, 1, n))
class Strands:
    def __init__(s, seed=1): s.r = np.random.default_rng(seed); s.L = []
    def add(s, P, R, k=7, t0=0., t1=1.): s.L.append((np.asarray(P, float), np.asarray(R, float) * np.ones(len(P)), k, t0, t1, s.r.random()))
    def build(s, name, C, mat, grow=1., thick=lambda x: 1.):
        """grow: 0..1 of the bridge's life. A strand creeps from its foot (t0) to its far end (t1) and then thickens."""
        V = []; F = []; A_ = dict(ln=[], rd=[], an=[]); o = 0
        for P, R, k, t0, t1, rd in s.L:
            u = (grow - t0) / max(t1 - t0, 1e-6)
            if u <= .02: continue
            if u < 1: n = max(3, int(math.ceil(len(P) * u))); P = P[:n].copy(); R = R[:n] * np.linspace(1, .25, n)
            q = thick(max(0., grow - t1)); v, f = limb(P, np.maximum(R * q, .004), k); lump = 1 + .13 * np.sin(np.arange(len(P)) * .9 + rd * 40) * np.sin(np.arange(len(P)) * .37 + rd * 9); c = np.repeat(P, k, 0); v = c + (v - c) * np.repeat(lump, k)[:, None]; V.append(v); F.append(f + o); o += len(v); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; A_['ln'].append(np.repeat(l, k) + rd * 50); A_['rd'].append(np.full(len(v), rd)); A_['an'].append(np.tile(np.sin(np.linspace(0, 2 * np.pi, k, endpoint=False)), len(P)))
        return fmesh(name, np.concatenate(V), np.concatenate(F), mat, C, {q: np.concatenate(a) for q, a in A_.items()})
def across(S, y0, z0, amp, tw, r0, x0=-L_, x1=L_, n=90, phase=None, t=(0., 1.), k=7, wander=.0, down=True):
    """a root that follows the walkway line at (y0, z0), twisting about it."""
    r = S.r; x = np.linspace(x0, x1, n); ph = r.uniform(0, 6.28) if phase is None else phase; w1, w2 = r.uniform(.25, .55, 2); a = tw * x + ph; y = y0 + amp * np.cos(a) + wander * np.sin(w1 * x + ph) ; z = deckz(x) + z0 + amp * np.sin(a) + wander * .15 * np.sin(w2 * x + 2 * ph)
    z = z + .05 * np.sin(1.9 * x + ph * 3) * np.sin(.7 * x + ph) ; y = y + .035 * np.sin(2.3 * x + ph * 5); r0 = r0 * 1.45; P = np.stack([x, y, z], 1)
    if down and x1 >= L_ - .5:                                                    # on the far bank it dives into the ground, spreading
        e = P[-1]; a = r.uniform(-1.1, 1.1); q = [e + np.array([1.2 * j, a * 1.1 * j, 0]) for j in (.7, 1.6, 2.6)]
        for j, v in enumerate(q): v[2] = gz(v[0], v[1]) + (.10, .02, -.35)[j]
        P = np.concatenate([P, sm([P[-2], e, *q], 16)[3:]])
    return S.add(P, r0 * np.interp(np.arange(len(P)), [0, n * .5, n, len(P)], [1.35, .95, 1.1, .5]) , k, *t)
def plan(seed=4):
    S = Strands(seed); r = S.r
    for sd in (-1, 1):
        for i in range(13): across(S, sd * W2, -.02, .16 + .05 * r.random(), .55 + .25 * r.random(), r.uniform(.045, .095), t=(.02 + .05 * r.random(), .34 + .1 * r.random()))
        for i in range(9): across(S, sd * (W2 + .16), 1.02, .09 + .06 * r.random(), .8 + .3 * r.random(), r.uniform(.03, .062), t=(.15 + .05 * r.random(), .50 + .08 * r.random()), wander=.03)
        for i in range(6): across(S, sd * (W2 + .10), .25 + .13 * i, .08, .7, r.uniform(.018, .034), t=(.3, .62), wander=.10)
        for x in np.arange(-L_ + .5, L_ - .3, .105):                               # the woven sides
            a = x + r.normal(0, .10); b = a + r.choice([-1, 1]) * r.uniform(.05, .75); p = [(a, sd * (W2 + .18), float(deckz(a)) + 1.06), ((a + b) / 2 + r.normal(0, .07), sd * (W2 + .10 + r.normal(.02, .05)), float(deckz(a)) + .52), (b, sd * (W2 + .02), float(deckz(b)) - .06), (b + r.normal(0, .15), sd * (W2 - .30), float(deckz(b)) - .16)]; S.add(sm(p, 14), r.uniform(.012, .042) * (1 + (r.random() < .12)), 6, .48 + .12 * r.random(), .70 + .12 * r.random())
    for i in range(26): across(S, r.uniform(-.62, .62), -.10 + .03 * r.normal(), .04, .5, r.uniform(.026, .068), t=(.05 + .2 * r.random(), .45 + .15 * r.random()), wander=.16)
    for x in np.arange(-L_ + .2, L_, .30): S.add(sm([(x + r.normal(0, .1), -W2 - .06, float(deckz(x)) - .02), (x + r.normal(0, .15), -.3, float(deckz(x)) - .13), (x + r.normal(0, .15), .3, float(deckz(x)) - .13), (x + r.normal(0, .1), W2 + .06, float(deckz(x)) - .02)], 12), r.uniform(.016, .036), 6, .42, .66)
    for i in range(150):                                                            # rootlets that hang below
        x = r.uniform(-L_, L_ * .8); y = r.uniform(-W2, W2); l = r.gamma(2., .45); z = float(deckz(x)) - .15; S.add(sm([(x, y, z), (x + r.normal(0, .06), y + r.normal(0, .06), z - l * .5), (x + r.normal(0, .10), y + r.normal(0, .10), z - l)], 9), np.linspace(.012, .004, 9), 5, .6, .9)
    # stays: aerial roots from the limbs of the fig down to the rails
    for i in range(22):
        sd = r.choice([-1, 1]); x = -L_ + 1.5 + 13 * r.random() ** 1.5; z = float(deckz(x)) + 1.05; a = np.array([-L_ - .6 + r.normal(0, .5) + .32 * (x + L_), sd * r.uniform(.3, 1.6), z + 4.0 + 3.4 * r.random()]); b = np.array([x, sd * (W2 + .16), z]); c = (a * .45 + b * .55) + [r.normal(0, .2), sd * .12, -.45]; S.add(sm([a, c, b, b + [.5 + r.random(), 0, -.05 + .02]], 26), np.interp(np.linspace(0, 1, 26), [0, 1], [.095, .050]) * r.uniform(.6, 1.45), 6, .2 + .3 * r.random(), .62 + .1 * r.random())
    return S
TREE = (-L_ - 2.2, .4)
def fig(C, seen=None, crown='near'):
    """Ficus elastica: many trunks grown into one, roots like walls over the rocks, a dark glossy crown."""
    S = Strands(9); r = S.r; tx, ty = TREE; z0 = gz(tx, ty); mt = mats()
    for i in range(40):
        a = i / 40 * 6.283 + r.normal(0, .10); q = 1.05 + .28 * math.sin(a * 3 + 1) + r.normal(0, .08); f = r.uniform(2.6, 6.0); fx, fy = tx + f * math.cos(a), ty + f * math.sin(a) * 1.1
        if math.cos(a) > .3 and abs(math.sin(a) * f) < 1.6: f = 2.0; fx, fy = tx + f * math.cos(a), ty + (2.0 + .6 * r.random()) * (1 if math.sin(a) > 0 else -1)
        p = [(fx, fy, gz(fx, fy) - .22), (tx + (f * .55) * math.cos(a + .1), ty + f * .55 * math.sin(a + .1), gz(tx + f * .55 * math.cos(a), ty + f * .55 * math.sin(a)) + .22), (tx + q * 1.15 * math.cos(a), ty + q * 1.15 * math.sin(a), z0 + .95 + .5 * r.random()), (tx + q * .85 * math.cos(a + .25), ty + q * .85 * math.sin(a + .25), z0 + 3.2), (tx + q * .72 * math.cos(a + .5), ty + q * .72 * math.sin(a + .5), z0 + 6.2)]; S.add(sm(p, 46), np.interp(np.linspace(0, 1, 46), [0, .3, .55, 1], [.05, .15, .23, .20]) * r.uniform(.65, 1.35), 9)
    S.add([(tx, ty, z0 - 1), (tx, ty, z0 + 2), (tx, ty, z0 + 7)], [1.15, .85, .7], 14)
    ends = []
    for i in range(13):
        a = i * 2.399; l = r.uniform(4.5, 8.5); lean = .9 * (math.cos(a) > -.2); p = [(tx + .5 * math.cos(a), ty + .5 * math.sin(a), z0 + 5.0 + 1.6 * r.random()), (tx + l * .4 * math.cos(a) + lean * .5, ty + l * .4 * math.sin(a), z0 + 7.8 + r.random()), (tx + l * math.cos(a) + lean * 1.8, ty + l * math.sin(a), z0 + 13.2 - .50 * l + 1.8 * r.random())]; S.add(sm(p, 24), np.linspace(.42, .09, 24) * r.uniform(.8, 1.15), 9); ends.append(p[-1]); ends.append(tuple(np.array(p[1]) * .4 + np.array(p[2]) * .6 + [0, 0, 1.4]))
        for j in range(3): u = r.uniform(.4, 1.); q = np.array(p[1]) * (1 - u) + np.array(p[2]) * u; h = r.uniform(1.5, 5.5); S.add(sm([q, q + [r.normal(0, .15), r.normal(0, .15), -h * .5], q + [r.normal(0, .3), r.normal(0, .3), -h]], 14), np.linspace(.035, .010, 14), 5)
    S.build("fig", C, rootmat("figbark", (.34, .275, .205), .5)); lm = leafmat('fig', (.010, .040, .010), (.022, .080, .016), (.060, .150, .026), tr=.22, gloss=.24); LP = []; LN = []; LV = []; DP = []
    for e in ends + [(tx + 2.6 * math.cos(j * 1.05) * (j > 0), ty + 2.6 * math.sin(j * 1.05) * (j > 0), z0 + (15.6 if j == 0 else 14.0 + .5 * (j % 2))) for j in range(7)] + [(tx + 5.4 * math.cos(j * .7), ty + 5.4 * math.sin(j * .7), z0 + 12. + .7 * (j % 3)) for j in range(9)]:
        R = r.uniform(1.7, 2.7); n = int(dict(near=2300, mid=1100)[crown] * (R / 2.2) ** 2); d = r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d[:, 2] = np.where(d[:, 2] < -.3, -d[:, 2], d[:, 2]); q = R * r.uniform(.3, 1, n) ** .45 * (1 + .2 * np.sin(d[:, 0] * 5 + e[0]) * np.sin(d[:, 1] * 5)); LP.append(np.array(e) + d * q[:, None] * [1, 1, .66]); nn = d * .6 + [0, 0, .8] + r.normal(0, .4, (n, 3)); LN.append(nn / np.linalg.norm(nn, axis=1)[:, None]); LV.append(np.clip(r.uniform(.2, .7) + r.normal(0, .2, n), 0, 1)); DP.append(np.clip((q / R - .3) / .7, 0, 1) * np.clip(.4 + .6 * d[:, 2], .1, 1))
    V, F, at = leaves(np.concatenate(LP), np.concatenate(LN), dict(near=.15, mid=.21)[crown], r, np.concatenate(LV), np.concatenate(DP), long=2.1); return fmesh("figleaves", V, F, lm, C, at)
def slabs(C, grow=1.):
    """flat stones laid on the roots to walk on."""
    import bmesh
    r = np.random.default_rng(5); lib = []; mt = boulderlib(C)[0].data.materials[0]
    for i in range(6):
        o = bpy.data.objects.new(f"sl{i}", boulderlib(C)[i].data.copy()); co = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3) * [1, 1, .20]; o.data.vertices.foreach_set("co", co.ravel()); C.objects.link(o); o.hide_render = True; lib.append(o)
    P = []; x = -L_
    while x < L_:
        for y in (-.42, .0, .42): P.append((x + r.normal(0, .07), y + r.normal(0, .05), float(deckz(x)) - .035 + r.normal(0, .010)))
        x += .40
    P = np.array(P); n = len(P); return scatter("slabs", P, r.integers(0, 6, n), r.uniform(0, 6.28, n), r.uniform(.17, .25, n), lib, C, r.random(n), r.normal(0, .035, (n, 2)))
def living(C, grow=1., stones=True, seen=None, crown='near'):
    S = plan(); o = S.build("bridge", C, rootmat(), grow, lambda x: .28 + 1.35 * x); fig(C, seen, crown)
    if stones: slabs(C)
    return S, o
# ------------------------------------------------------------------ bamboo
def bamboomat(name="bamboo", col=(.42, .33, .13)):
    k = M(name, rough=.38); m = k.math; ln = k.node("Attribute", attribute_name="ln").outputs[2]; rd = k.node("Attribute", attribute_name="rd").outputs[2]; P = k.coord(); c = k.mix(rd, (*col, 1), (.30, .30, .10, 1)); c = k.mix(mapr(k, k.noise(3., 5, P, .65), .45, .7, 0, .7), c, (.20, .15, .075, 1)); nd = m('PINGPONG', ln, .19); ring = mapr(k, nd, .014, .0); c = k.mix(m('MULTIPLY', ring, .75), c, (.10, .07, .03, 1)); k.base(c); k.bump(m('ADD', ring, m('MULTIPLY', k.noise(30., 3, P), .1)), .6, .008); return fog(k).m
class Bamboo:
    """The village's bamboo bridge at y = yb: crossed legs, three long poles, slats, rails. Every bay is its own piece so the flood can take it."""
    def __init__(s, C, yb=0., z=4.1, half=13.6, bays=9):
        s.y = yb; s.z = z; mt = bamboomat(); rp = M("rope", (.16, .11, .06), .95).m; s.P = []; r = np.random.default_rng(3); w = 2 * half / bays
        for b in range(bays):
            S = Strands(30 + b); x0, x1 = -w / 2 - .25, w / 2 + .25
            for y in (-.42, 0, .42): S.add([(x0, y + r.normal(0, .02), r.normal(0, .02)), (0, y, -.03), (x1, y + r.normal(0, .02), r.normal(0, .02))], .055, 8)
            for x in np.arange(-w / 2, w / 2, .125): S.add([(x + r.normal(0, .012), -.62 + r.normal(0, .03), .075), (x + r.normal(0, .012), .62 + r.normal(0, .03), .075)], .026, 6)
            for sd in (-1, 1): S.add([(x0, sd * .66, 1.0), (x1, sd * .66, 1.0 + r.normal(0, .03))], .036, 7); S.add([(x0, sd * .62, .55), (x1, sd * .62, .52)], .026, 7); [S.add([(x, sd * .60, -.12), (x + r.normal(0, .04), sd * .67, 1.12)], .032, 7) for x in (-w * .32, w * .32)]
            xc = (b + .5) * w - half
            for sd in (-1, 1): S.add([(w / 2, sd * 1.55, -7.2), (w / 2, sd * .05, .1), (w / 2, -sd * .85, 1.6)], .055, 8)
            o = S.build(f"bam{b}", C, mt); s.P.append((o, xc, r.random(3)))
    def rest(s):
        for o, x, q in s.P: o.location = (x, s.y, s.z); o.rotation_euler = (0, 0, 0)
    def swept(s, t, rv, first=5):
        """t seconds after the first bay goes. The water shoves the middle, bays swing and go under, the rest hang from the banks."""
        for i, (o, x, q) in enumerate(s.P):
            u = t - .26 * abs(i - first) - .1 * q[0]
            if u <= 0 or i in (0, len(s.P) - 1): sw = max(0., t) * .5; g = math.exp(-abs(i - first) * .55) * min(sw, 1.); o.location = (x, s.y - 1.1 * g, s.z - .5 * g); o.rotation_euler = (.25 * g, .10 * g * (1 if i < first else -1), .28 * g * (1 if i < first else -1)); continue
            y = s.y - (1.1 + 2.2 * u + 2.6 * u * u / (1 + .55 * u)); xx = x + (q[1] - .5) * 2.2 * min(u, 2); zz = rv.z(xx, y) + .15 + .35 * math.sin(3.1 * u + 6 * q[2]) * math.exp(-.3 * u); k = min(u / .8, 1.); k = k * k * (3 - 2 * k); o.location = (xx, y, s.z * (1 - k) + zz * k); o.rotation_euler = ((q[0] - .2) * 1.5 * k + .3 * math.sin(2.3 * u), (q[1] - .5) * 1.1 * k + .22 * math.sin(2.9 * u + 1), (q[2] - .5) * 2.6 * k + .25 * u * (q[2] - .5))
