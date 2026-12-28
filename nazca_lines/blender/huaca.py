"""Huacachina: the green lagoon among the dunes. The basin and the great dunes follow the real relief; crests, water, palms and the old spa houses are modelled."""
from land import *
import jungle
LAND = Land("huaca", 0., 2.0); Z0 = float(LAND([0.], [0.])[0])
def lake(x, y): an = np.arctan2(y, x); return np.hypot(x / 112., y / 50.) * (1 + .07 * np.sin(2 * an + .6) + .05 * np.sin(3 * an))          # 1 at the shore
def shape(x, y, z):
    r = np.hypot(x, y * 1.25); wx = x + 90 * (fbm(x, y, .0024, 3, 5) - .5) * 2; wy = y + 90 * (fbm(x, y, .0024, 3, 6) - .5) * 2; out = ss(150, 420, r); town = ss(500, 1500, x)
    f = vnoise(wx * .0046, wy * .0034, 11); a = 1 - np.abs(2 * f - 1); f2 = vnoise(wx * .0115 + 7, wy * .0085, 12); b = 1 - np.abs(2 * f2 - 1); d = 78 * a ** 1.5 + 20 * b ** 1.4 * (.35 + a) - 20; rise = 34 * ss(170, 900, r) * (1 - town); z = Z0 + (z - Z0) * .75 * out + (d + rise) * out * (1 - town); l = lake(x, y); return np.where(l < 1.35, z - 3.2 * (1 - ss(.80, 1.35, l)), z) - Z0
LAND.shape = shape
def sand():
    k = M("dune", rough=.92, Specular_IOR_Level=.2, Sheen_Weight=.10); p = k.pos(); m = k.math; n1, n2 = k.noise(.012, 5, p, .55), k.noise(.35, 5, p, .6); c = k.mix(mapr(k, n1, .3, .7), (.50, .300, .140, 1), (.66, .430, .225, 1)); c = k.mix(mapr(k, n2, .4, .7, 0, .22), c, (.42, .245, .115, 1)); sx = k.node("SeparateXYZ", {0: p}).outputs; far = k.math('MAXIMUM', sx[0], 0.); c = k.mix(mapr(k, sx[0], 900, 1700), c, satcolour(k, "huaca", .66, 1.2, 1.15)); wet = k.node("Attribute", attribute_name="shore").outputs[2]; c = k.mix(m('MULTIPLY', wet, .75), c, k.mix(n2, (.085, .115, .030, 1), (.16, .14, .055, 1))); k.base(c)
    w = k.node("TexWave", {"Vector": p, "Scale": .55, "Distortion": 5., "Detail": 3., "Detail Scale": .35}); near = m('SUBTRACT', 1., mapr(k, k.node("CameraData").outputs["View Distance"], 60, 420)); k.bump(m('ADD', m('MULTIPLY', m('MULTIPLY', w.outputs[1], near), .10), m('ADD', m('MULTIPLY', n1, 1.2), m('MULTIPLY', n2, .12))), .8, 1.); return fog(k).m
def water(C):
    k = M("lagoon", (.018, .075, .040), .04, Coat_Weight=.6); p = k.pos(); n = k.noise(.9, 4, p, .6); k.base(k.mix(k.noise(.03, 4, p), (.014, .070, .036, 1), (.045, .120, .048, 1))); k.bump(n, .10, .05); fmesh("lagoon", [(-150, -80, -1.15), (150, -80, -1.15), (150, 80, -1.15), (-150, 80, -1.15)], [(0, 1, 2, 3)], fog(k).m, C)
def spa(C):
    """low plastered houses with tiled roofs and an arcade along the east and south shore."""
    R = np.random.default_rng(2); cols = [(.80, .72, .58), (.78, .52, .32), (.82, .78, .70), (.70, .36, .24), (.62, .70, .66)]; W = [fog(M(f"pl{i}", c, .9)).m for i, c in enumerate(cols)]; t = M("tile", (.42, .14, .06), .85); w = t.node("TexWave", {"Vector": t.coord(), "Scale": 1.6}); t.base(t.mix(w.outputs[1], (.24, .075, .035, 1), (.50, .19, .085, 1))); t.bump(w.outputs[1], .7, .08); tl = fog(t).m; dk = fog(M("win", (.035, .040, .045), .25)).m; P = []
    for i, a in enumerate(np.radians([-72, -56, -40, -25, -10, 6, 22, 38, 54, 70, -88, 88])):
        q = 1.62 + R.uniform(0, .10); x, y = 112 * q * math.cos(a), 50 * q * 1.12 * math.sin(a); L, D, H = R.uniform(16, 27), R.uniform(9, 12), R.choice([4.2, 7.4], p=[.6, .4]); z = float(LAND([x], [y])[0]); yaw = math.atan2(-y * 2.2, -x); Rm = Matrix.Rotation(yaw, 3, 'Z'); f = lambda *v: Vector((x, y, z)) + Rm @ Vector(v); B = Batch(f"spa{i}", W[i % 5], C); B.box(f(0, 0, H / 2 - 1), (D, L, H + 2), Rm); B.done(); T = Batch(f"roof{i}", tl, C); o = .8; T.add([f(-D / 2 - o, -L / 2 - o, H), f(D / 2 + o, -L / 2 - o, H), f(D / 2 + o, L / 2 + o, H), f(-D / 2 - o, L / 2 + o, H), f(0, -L / 2 + D * .45, H + D * .26), f(0, L / 2 - D * .45, H + D * .26)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (3, 2, 1, 0)]); T.done(); Q = Batch(f"open{i}", dk, C)
        for fl in range(1 if H < 5 else 2):
            for s in np.arange(-L / 2 + 1.8, L / 2 - 1., 3.1): Q.box(f(D / 2 + .02, s, 1.55 + fl * 3.3), (.06, 1.15, 2.1), Rm)
            for j, s in enumerate(np.arange(-L / 2 + 2., L / 2 - 1., 3.1)): door = fl == 0 and j % 4 == 1; Q.box(f(-D / 2 - .02, s, (1.15 if door else 1.75) + fl * 3.3), (.06, 1.2, 2.3 if door else 1.4), Rm)
            for e_ in (-1, 1): [Q.box(f(s, e_ * (L / 2 + .02), 1.75 + fl * 3.3), (1.1, .06, 1.4), Rm) for s in (-D / 4, D / 4)]
        Q.done(); P.append((x, y))
    return np.array(P)
def palms(C, houses):
    m = jungle.mats(); lib = [jungle.palm(f"hp{i}", 21 + i, h, l, 26, m['palm'], m['bark'], C, leaf=20, arch=a) for i, (h, l, a) in enumerate(((15, 4.0, 1.0), (11, 3.8, 1.2), (19, 4.1, .95), (7, 3.4, 1.3)))] + [jungle.tree(f"ht{i}", 70 + i, h, r, .8, m['mid' if i else 'olive'], m['bark2'], 2600, .5, C, 20) for i, (h, r) in enumerate(((9, 4.2), (7, 3.6)))]; [setattr(o, 'hide_render', True) for o in lib]; r = np.random.default_rng(5); n = 1500; a = r.uniform(0, 6.283, n); q = 1.10 + np.abs(r.normal(0, .26, n)); P = np.stack([112 * q * np.cos(a), 50 * q * np.sin(a) * 1.05, a * 0], 1); ok = (lake(P[:, 0], P[:, 1]) > 1.05) & (np.min(np.hypot(P[:, None, 0] - houses[None, :, 0], P[:, None, 1] - houses[None, :, 1]), 1) > 9); P = P[ok]; keep = []
    for i, p in enumerate(P):
        if all(np.hypot(*(p[:2] - P[j][:2])) > 3.4 for j in keep): keep.append(i)
    P = P[keep]; P[:, 2] = LAND(P[:, 0], P[:, 1]) - .1; n = len(P); print("palms", n, flush=True); scatter("palms", P, r.choice(6, n, p=[.27, .22, .14, .13, .13, .11]), r.uniform(0, 6.28, n), r.uniform(.75, 1.15, n), lib, C, r.random(n), tilt=r.normal(0, .07, (n, 2)))
def build(C, cam, tr=True):
    FOG.update(col=(.68, .74, .82), low=(.92, .88, .80), dist=30000., h=60., dens=.00001, maxi=.9); g = sand(); at = lambda X, Y, Z: dict(shore=1 - ss(1.0, 1.5, lake(X, Y))); LAND.patch("hu_fine", -900, 900, -900, 900, 1.6, g, C, attrs=at); LAND.patch("hu_near", -5900, 5900, -5900, 5900, 11., g, C, holes=((-889, 889, -889, 889),), attrs=at, sink=.4); LAND.patch("hu_far", -27900, 27900, -27900, 27900, 80., g, C, holes=((-5830, 5830, -5830, 5830),), attrs=at, sink=6.); water(C); palms(C, spa(C))
VIEWS = dict(oasis=dict(cam=((300, 215, 150), (-45, -40, 6), 50), sun=(30, 165, 7.5), expo=.35, rot=200, plane=((269.5, 191.5, 137.5), 2.75, .03, .40)))
