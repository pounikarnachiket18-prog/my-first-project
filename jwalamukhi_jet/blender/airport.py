"""Night airport. Runway along +X, ground at z = 0, terminal on the +Y side. Metres."""
from base import *
import volcano as V
def emis(n, c, s): k = M(n, (0, 0, 0), .6); k.set("Emission Color", (*c, 1)); k.set("Emission Strength", s); return k.m
def ground(C):
    def quad(n, x0, x1, y0, y1, z, mat): return mesh(n, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], mat, C)
    k = M("grass", (.022, .040, .018), .9); p = k.pos(); k.base(k.mix(k.noise(.05, 7, p), (.010, .020, .010), (.045, .070, .028))); k.bump(k.noise(3., 4, p), .8, .1); quad("grass", -9000, 9000, -9000, 9000, -.06, k.m)
    # tarmac after rain: dark, patchy, with damp shine and tyre marks
    def tar(n, base, rub):
        k = M(n, base, .4); p = k.pos(); a = k.noise(.035, 6, p, .6); b = k.noise(9., 5, p); s = k.node("SeparateXYZ", {0: p}); c = k.mix(a, tuple(v * .6 for v in base), tuple(v * 1.45 for v in base)); c = k.mix(k.math('MULTIPLY', b, .45), c, tuple(v * .45 for v in base))
        if rub: y = k.math('ABSOLUTE', s.outputs[1]); w = k.math('MULTIPLY', mapr(k, k.math('ABSOLUTE', k.math('SUBTRACT', y, 4.2)), 3.2, .3), k.noise(1., 5, k.scale(p, (.012, 2.2, 1)))); c = k.mix(k.math('MULTIPLY', w, 1.1), c, (.006, .006, .007))
        j = k.math('LESS_THAN', k.math('FRACT', k.math('MULTIPLY', s.outputs[0], 1 / 22.5)), .003); c = k.mix(j, c, (.008, .008, .009)); k.base(c); k.rough(k.math('ADD', .10, k.math('MULTIPLY', mapr(k, a, .40, .62), .42))); k.bump(b, .25, .012); return k.m
    rw = tar("runway", (.050, .052, .056), True); tx = tar("taxi", (.075, .076, .078), False); quad("runway", -1900, 1900, -30, 30, 0, rw); quad("shoulder", -1960, 1960, -37, 37, -.02, tx); quad("taxiway", -1900, 1900, 118, 142, 0, tx); quad("apron", -900, 700, 175, 420, 0, tx)
    for x in (-1880, -1100, -300, 500, 1300, 1880): quad("link", x - 13, x + 13, 28, 180, -.01, tx)
    k = M("paint", (.62, .62, .58), .45); n = k.noise(2.2, 6, k.pos()); k.base(k.mix(mapr(k, n, .5, .7), (.62, .62, .58), (.20, .20, .20))); B = Batch("marks", k.m, C, smooth=False); r = lambda x, y, l, w: B.add([(x - l / 2, y - w / 2, .012), (x + l / 2, y - w / 2, .012), (x + l / 2, y + w / 2, .012), (x - l / 2, y + w / 2, .012)], [(0, 1, 2, 3)])
    for x in range(-1780, 1780, 50): r(x, 0, 30, .9)
    for s in (1, -1):
        r(0, s * 28.6, 3790, .9)
        for e in (1, -1):
            for i in range(8): r(e * 1868, s * (2.7 + i * 3.4), 30, 1.8)
            r(e * 1500, s * 9, 45, 6)
            for d in (1750, 1650, 1350): [r(e * d, s * (9 + 3 * q), 22.5, 1.8) for q in range(3 if d == 1750 else 2 if d == 1650 else 1)]
    B.done(); k = M("yellow", (.62, .40, .03), .5); B = Batch("ymarks", k.m, C, smooth=False); r = lambda x, y, l, w: B.add([(x - l / 2, y - w / 2, .012), (x + l / 2, y - w / 2, .012), (x + l / 2, y + w / 2, .012), (x - l / 2, y + w / 2, .012)], [(0, 1, 2, 3)]); r(0, 130, 3790, .3); r(-100, 200, 1580, .3); [r(x, 290, .3, 170) for x in range(-840, 680, 120)]; B.done()
def lights(C):
    fx = Batch("fixtures", M("fix", (.35, .25, .03), .5).m, C); lit = {n: Batch("L_" + n, emis("e_" + n, c, s), C) for n, c, s in (("white", (1, .90, .72), 70), ("blue", (.06, .18, 1), 60), ("green", (.05, 1, .30), 60), ("red", (1, .03, .02), 60), ("amber", (1, .52, .10), 60))}
    def L(n, x, y, r=.17, h=.38): fx.tube((x, y, 0), (x, y, h - .1), .05, n=6); lit[n].ball((x, y, h), r, 8, 5)
    for x in range(-1860, 1861, 60): [L("white" if abs(x) < 1300 or x < 0 else "amber", x, s * 31.5) for s in (1, -1)]
    for x in range(-1860, 1861, 30): lit["white"].ball((x, 0, .03), .11, 6, 4)
    for y in np.arange(-30, 30.1, 3): L("green", -1902, y); L("red", 1902, y)
    for x in range(-1880, 1881, 30): [L("blue", x, y, .14) for y in (116, 144)]
    for i in range(1, 16): [L("white", -1902 - 30 * i, y, .2, .6 + .1 * i) for y in ((-2, -1, 0, 1, 2) if i != 10 else np.arange(-15, 15.1, 1.5))]
    for x in range(-880, 700, 40): L("blue", x, 176, .14)
    fx.done(); [b.done() for b in lit.values()]
def buildings(C):
    g = np.random.default_rng(4); wall = M("concrete", (.42, .42, .41), .7).m; steel = M("steel", (.55, .57, .60), .35, .8).m; dark = M("frame", (.05, .055, .06), .4, .5).m; k = M("lobby", (.05, .05, .05), .12); p = k.pos(); s = k.node("SeparateXYZ", {0: p}); n = k.node("TexNoise", {"Vector": k.scale(p, (.16, 0, .35)), "Scale": 1., "Detail": 2}).outputs[0]; k.link(k.mix(n, (1, .62, .28), (1, .90, .70)), k.b.inputs["Emission Color"]); k.link(k.math('MULTIPLY', mapr(k, n, .33, .62, .25, 1.), 2.6), k.b.inputs["Emission Strength"]); lob = k.m
    W = Batch("walls", wall, C, smooth=False); G = Batch("glass", lob, C, smooth=False); D = Batch("mull", dark, C, smooth=False); R = Batch("roof", steel, C)
    x0, x1, y, h = -620, 380, 440, 19.
    G.add([(x0, y, 1.2), (x1, y, 1.2), (x1, y, h), (x0, y, h)], [(0, 1, 2, 3)]); W.box(((x0 + x1) / 2, y + 34, .6), (x1 - x0, 70, 1.2)); W.box(((x0 + x1) / 2, y - .3, 8.4), (x1 - x0, 1.2, 1.1))
    for x in np.arange(x0, x1 + 1, 5.): D.box((x, y - .15, h / 2), (.28, .4, h))
    for z in (4.6, 12.4, 15.8): D.box(((x0 + x1) / 2, y - .12, z), (x1 - x0, .3, .18))
    # wavy steel roof
    xs = np.linspace(x0 - 12, x1 + 12, 180); ys = np.linspace(y - 16, y + 80, 10); v = [(a, b, h + 3.2 + 2.6 * abs(math.sin((a - x0) / 50 * math.pi)) ** 1. + (b - y) * .06 + q) for q in (0, .7) for a in xs for b in ys]; n = len(ys); f = [(o + i * n + j, o + (i + 1) * n + j, o + (i + 1) * n + j + 1, o + i * n + j + 1) for o in (0, len(xs) * n) for i in range(len(xs) - 1) for j in range(n - 1)]; R.add(v, f); [R.tube((x, y - 12, 0), (x, y - 12, h + 3.4), .45, n=10) for x in np.arange(x0 + 25, x1, 50)]
    # jet bridges
    for x in range(-600, 380, 120): W.box((x + 22, y - 24, 5.2), (3.2, 50, 3.)); G.box((x + 22, y - 24, 5.4), (3.3, 44, .9)); D.box((x + 22, y - 44, 2), (1., 1., 4)); W.box((x + 22, y - 50, 5.2), (5, 5, 3.4))
    # tower
    tx, ty = 470, 400; R.tube((tx, ty, 0), (tx, ty, 58), 5.2, 3.9, 28); W.tube((tx, ty, 56), (tx, ty, 61), 4.4, 8.6, 28); G.tube((tx, ty, 61), (tx, ty, 65.5), 7.8, 9., 24); D.tube((tx, ty, 65.5), (tx, ty, 66.6), 9.8, 9.2, 24); [D.tube((tx + 7.9 * math.cos(a), ty + 7.9 * math.sin(a), 61), (tx + 9.1 * math.cos(a), ty + 9.1 * math.sin(a), 65.5), .16) for a in np.linspace(0, 6.283, 13)]; D.tube((tx, ty, 66), (tx, ty, 79), .25)
    # hangars and low sheds
    for x, w, hh in ((-1080, 90, 26), (-970, 90, 26), (620, 80, 22), (740, 110, 28), (900, 70, 16), (-1230, 120, 18)): W.box((x, 480, hh / 2), (w, 90, hh)); D.box((x, 434.6, hh * .42), (w * .8, .6, hh * .8)); G.box((x, 434.2, hh * .9), (w * .7, .4, 1.)); [D.box((x + i * w * .1, 434.2, hh * .42), (.4, .5, hh * .8)) for i in range(-4, 5)]
    [b.done() for b in (W, G, D, R)]
    # masts with real floodlight pools
    P = Batch("masts", steel, C); E = Batch("floods", emis("flood", (1, .82, .55), 90), C, smooth=False)
    for x in range(-880, 700, 130):
        P.tube((x, 424, 0), (x, 424, 30), .5, .25, 10); P.box((x, 423.4, 30), (6, .6, .5)); [E.box((x + i * 1.2, 422.8, 29.6), (.9, .5, .6)) for i in range(-2, 3)]; l = bpy.data.lights.new("fl", 'SPOT'); l.energy = 2.6e5; l.color = (1, .80, .54); l.spot_size = 2.1; l.spot_blend = .7; l.shadow_soft_size = 1.; o = bpy.data.objects.new("fl", l); o.location = (x, 422, 29.5); o.rotation_euler = (math.radians(-46), 0, 0); C.objects.link(o)
    P.done(); E.done(); B = Batch("beacon", emis("tb", (1, .05, .03), 60), C); B.ball((tx, ty, 79.2), .5); B.done()
def palms(C, n=130):
    g = np.random.default_rng(12); T = Batch("trunk", M("trunk", (.11, .085, .06), .9).m, C); k = M("frond", (.030, .075, .022), .6); F_ = Batch("frond", k.m, C)
    for i in range(n):
        x = g.uniform(-1700, 1700); s = -1 if i % 3 else 1; y = -g.uniform(95, 330) if s < 0 else g.uniform(530, 700); h = g.uniform(8, 15); le = g.normal(0, .8, 2); P = [Vector((x + le[0] * (q / 5) ** 2, y + le[1] * (q / 5) ** 2, h * q / 5)) for q in range(6)]; [T.tube(a, b, .26 - .02 * j, .24 - .02 * j, 7) for j, (a, b) in enumerate(zip(P, P[1:]))]
        for j in range(15):
            a = j * 2.4 + g.uniform(-.2, .2); up = g.uniform(-.1, 1.); L = g.uniform(3., 4.4); d = Vector((math.cos(a), math.sin(a), 0)); sd = Vector((-math.sin(a), math.cos(a), 0)); Q = [P[-1] + d * L * u * (.55 + .45 * (1 - up)) + Vector((0, 0, up * 1.7 * u - 2.5 * u * u * (.5 + .4 * (1 - up)))) for u in np.linspace(0, 1, 8)]; V_ = []; f = []
            for q in range(7):
                for z in (-1, 1): w = (.95 if q else .3) * math.sin(math.pi * min(1, (q + .8) / 7.6)); b = len(V_); V_ += [Q[q], Q[q] + (Q[q + 1] - Q[q]) * .55, (Q[q] + Q[q + 1]) / 2 + sd * z * w + d * .35 + Vector((0, 0, -.35 * w))]; f.append((b, b + 1, b + 2))
            F_.add(V_, f)
    T.done(); F_.done()
def city(C, n=5200):
    """Far town: thousands of small lit windows and street lamps beyond the field."""
    g = np.random.default_rng(3); c = [Batch("city%d" % i, emis("city%d" % i, q, s), C, smooth=False) for i, (q, s) in enumerate((((1, .60, .22), 26), ((1, .85, .62), 22), ((.62, .80, 1), 18)))]; a = g.uniform(0, 6.283, n); r = 2600 + 6200 * g.random(n) ** 1.4; X, Y = r * np.cos(a), r * np.sin(a); H_ = np.where(V.fbm(X, Y, 900, 3, 9) > .52, g.random(n) ** 2 * 70, g.random(n) * 9)
    for x, y, h in zip(X, Y, H_): s = g.uniform(1.1, 2.6) * (1 + math.hypot(x, y) / 9000); c[g.choice(3, p=[.6, .28, .12])].box((x, y, 3 + h), (s, s, s))
    [b.done() for b in c]
def build(): C = coll("AIRPORT"); ground(C); lights(C); buildings(C); palms(C); city(C); return C
