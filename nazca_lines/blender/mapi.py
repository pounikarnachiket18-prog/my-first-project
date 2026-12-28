"""Machu Picchu on its real mountain: terraces, plaza, roofless stone houses, and Huayna Picchu behind. Heights are real; the horn, the terraces and the town are modelled, since the 30 m elevation data cannot hold them."""
from land import *
import jungle
Z0 = 2436.
CY = [-520, -450, -330, -200, -100, 0, 60, 200]; CX = [48, 48, 12, 10, -10, -55, -80, -100]; CZ = [2492, 2470, 2443, 2440, 2441, 2437, 2424, 2388]
cx = lambda y: np.interp(y, CY, CX); cz = lambda y: np.interp(y, CY, CZ)
def smax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b + (a - b) * h + k * h * (1 - h)
def rock(x, y, s, a, sd): return a * (np.abs(fbm(x, y, s, 5, sd) * 2 - 1) * -2 + .6)
def horn(x, y, px, py, top, sx, sy, k):
    """a blunt granite horn: rounded head, sheer flanks, gullies."""
    wx = 26 * (fbm(x, y, .012, 4, 51) - .5) * 2; wy = 26 * (fbm(x, y, .012, 4, 52) - .5) * 2; X, Y = (x - px + wx) / sx, (y - py + wy) / sy; an = np.arctan2(Y, X); d = np.hypot(X, Y); fl = 1 + .10 * np.sin(3 * an + .8) + .07 * np.sin(7 * an + 2 + d * .010); r = 62.
    return top - k * (np.sqrt((d * fl) ** 2 + r * r) - r) - 15 * np.clip(d / 90, 0, 1) * np.abs(fbm(x, y, .022, 5, 53) * 2 - 1) * 2.2 - 5 * (fbm(x, y, .09, 4, 54) - .5) * np.clip(d / 60, 0, 1)
def urban(x, y):
    """0..1 weight of the modelled town, and the distance east of the crest."""
    d = x - cx(y); return ss(-560, -470, y) * (1 - ss(70, 170, y)) * ss(-150, -95, d) * (1 - ss(185, 260, d)), d
def profile(d, y): z = np.interp(d, [-150, -95, -22, -14, 16, 30, 62, 74, 112, 122, 185, 260], [-125, -72, -6, 0, 0, -9, -9.5, -5, -8, -14, -66, -128]); ag = 1 - ss(-335, -300, y); zs = np.interp(d, [-150, -95, -22, -10, 10, 185, 260], [-125, -72, -8, 0, 0, -78, -128]); sp = np.where((d > 30) & (d < 63), 3.2 * (ss(-190, -188.5, y) - 1) + 3.2 * (ss(-105, -103.5, y)), 0) * (1 - ag); hill = 15 * np.clip(1 - np.hypot((d + 6) / 24, (y + 62) / 34), 0, 1) ** .8; return cz(y) + z * (1 - ag) + zs * ag + hill + sp
STEP = 3.4
def terr(z): q = z / STEP; f = q - np.floor(q); return (np.floor(q) + np.clip((f - .80) / .16, 0, 1)) * STEP
def shape(x, y, z):
    z = z + rock(x, y, .010, 14, 3) * np.clip((np.abs(z - 2436)) / 200, 0, 1); z = smax(z, horn(x, y, -45, 610, 2712, .92, 1.15, 2.15), 20); z = smax(z, horn(x, y, -215, 455, 2512, .9, 1.1, 2.1), 16); w, d = urban(x, y)
    if (w > 0).any(): p = profile(d, y); fl = (d > -14) & (d < 118) & (y > -300); t = np.where(fl, np.where((d > 29) & (d < 64), p, terr(p + 1.2 + 5.5 * (vnoise(x * .045, y * .045, 6) - .5))), terr(p + 1.0 * (fbm(x, y, .02, 2, 8) - .5) * 4)); z = z * (1 - w) + t * w
    return z
LAND = Land("mapi", Z0, 1.6, shape)
def kinds(X, Y, Z):
    gx, gy = np.gradient(Z, X[1, 0] - X[0, 0], Y[0, 1] - Y[0, 0]); sl = np.hypot(gx, gy); w, d = urban(X, Y); return dict(slope=sl, town=w, path=((np.abs(d - 23 - 1.5 * np.sin(Y / 17)) < 1.3) | (np.abs(d - 69 + 1.2 * np.sin(Y / 23)) < 1.1) | ((np.abs(Y + 292 + .1 * d) < 1.4) & (d > -90) & (d < 150))) * (Y > -300) * (Y < 20) * 1., green=(d > 30) * (d < 63) * (Y > -260) * (Y < -30) * 1.)
def ground():
    k = M("mp_ground", rough=.95, Specular_IOR_Level=.15); p = k.pos(); c = satcolour(k, "mapi", 2.7, 1.05, .90); at = lambda n: k.node("Attribute", attribute_name=n).outputs[2]; m = k.math
    n1, n2, n3 = k.noise(.05, 6, p, .65), k.noise(.6, 5, p, .7), k.noise(3.5, 4, p, .7); c = k.mix(mapr(k, n1, .35, .65, 0, .55), c, k.mix(1., c, (.62, .70, .50, 1), 'MULTIPLY')); vo = k.node("TexVoronoi", {"Vector": p, "Scale": .11}); vo.distance = 'EUCLIDEAN'; can = vo.outputs[0]; c = k.mix(mapr(k, can, .15, .75, 0, .72), c, k.mix(1., c, (.30, .36, .24, 1), 'MULTIPLY'))
    rk = k.mix(mapr(k, k.noise(.11, 7, p, .72), .36, .64), (.070, .064, .054, 1), (.27, .245, .205, 1)); st = k.scale(p, (.12, .12, .016)); rk = k.mix(mapr(k, k.noise(1., 5, st, .7), .42, .62, 0, .6), rk, (.080, .088, .050, 1)); c = k.mix(mapr(k, m('ADD', at("slope"), m('MULTIPLY', m('SUBTRACT', n1, .5), 2.2)), 1.75, 2.35), c, rk)
    gr = k.mix(mapr(k, n2, .3, .7), (.095, .122, .034, 1), (.190, .200, .078, 1)); gr = k.mix(mapr(k, n1, .45, .68, 0, .5), gr, (.27, .25, .10, 1)); gr = k.mix(at("green"), gr, k.mix(n2, (.095, .150, .034, 1), (.150, .195, .055, 1))); br = k.node("TexVoronoi", {"Vector": k.scale(p, (1.5, 1.5, 2.4)), "Scale": 1.}, feature='DISTANCE_TO_EDGE'); sc = k.node("TexVoronoi", {"Vector": k.scale(p, (1.5, 1.5, 2.4)), "Scale": 1.}); sg = k.mix(k.node("SeparateColor", {0: sc.outputs[1]}).outputs[0], (.15, .14, .115, 1), (.38, .355, .30, 1)); sg = k.mix(mapr(k, br.outputs[0], .02, .10), (.055, .055, .042, 1), sg); wall = mapr(k, at("slope"), .95, 1.5)
    tw = k.mix(wall, gr, sg); tw = k.mix(at("path"), tw, k.mix(n2, (.24, .21, .155, 1), (.36, .32, .24, 1))); c = k.mix(mapr(k, at("town"), .55, .75), c, tw); k.base(c); h = m('ADD', m('MULTIPLY', can, m('MULTIPLY', m('SUBTRACT', 1., at("town")), -6.)), m('ADD', m('MULTIPLY', n1, 3.), m('MULTIPLY', n2, .5))); k.bump(h, .75, 1.); return fog(k).m
def houses(C):
    """six ruined houses: battered walls of fitted stone, gables, a doorway; the last two keep a thatched roof."""
    k = M("mp_wall", rough=.95); p = k.coord(); v = k.node("TexVoronoi", {"Vector": k.scale(p, (2.1, 2.1, 3.2)), "Scale": 1.}); e = k.node("TexVoronoi", {"Vector": k.scale(p, (2.1, 2.1, 3.2)), "Scale": 1.}, feature='DISTANCE_TO_EDGE'); q = k.mix(k.node("SeparateColor", {0: v.outputs[1]}).outputs[0], (.19, .175, .145, 1), (.46, .43, .365, 1)); q = k.mix(mapr(k, k.noise(1.1, 5, p, .7), .5, .72, 0, .5), q, (.20, .20, .13, 1)); k.base(k.mix(mapr(k, e.outputs[0], .01, .08), (.075, .072, .058, 1), q)); k.bump(mapr(k, e.outputs[0], 0, .12), .7, .05); wl = fog(k).m
    t = M("mp_thatch", rough=1.); p = t.scale(t.coord(), (30, 2, 2)); t.base(t.mix(t.noise(1., 4, p), (.17, .115, .055, 1), (.40, .30, .16, 1))); t.bump(t.noise(1., 4, p), .8, .05); th = fog(t).m; R = np.random.default_rng(4); out = []
    for i in range(7):
        L, W, H = [(9.5, 6.2, 3.1), (7.5, 5.4, 2.8), (11.5, 6.0, 3.3), (6.2, 5.0, 2.4), (8.4, 5.8, 2.0), (9.0, 6.0, 3.0), (7.4, 5.4, 2.9)][i]; T = .85; roof = i > 4; gab = roof or i in (0, 2); B = Batch(f"house{i}", wl, C, sharp=30)
        def block(x0, x1, y0, y1, z0, z1): b = .035; B.add([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0 + b * np.sign(-x0) * (z1 - z0) * .4, y0 + b * np.sign(-y0) * (z1 - z0) * .4, z1), (x1 - b * np.sign(x1) * (z1 - z0) * .4, y0 + b * np.sign(-y0) * (z1 - z0) * .4, z1), (x1 - b * np.sign(x1) * (z1 - z0) * .4, y1 - b * np.sign(y1) * (z1 - z0) * .4, z1), (x0 + b * np.sign(-x0) * (z1 - z0) * .4, y1 - b * np.sign(y1) * (z1 - z0) * .4, z1)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        xs = np.linspace(-L / 2, L / 2, 8)
        for a, b in zip(xs, xs[1:]):                                         # long walls (y = +-W/2), doors in the front one, broken tops
            for s_ in (1, -1):
                h = H * (1 if roof else R.uniform(.72, 1.)); y0, y1 = sorted((s_ * W / 2, s_ * (W / 2 - T))); door = s_ > 0 and (abs((a + b) / 2) < L / 13)
                if door: block(a, b, y0, y1, 2.0, h) if h > 2.2 else None
                else: block(a, b, y0, y1, -3., h)
        for s_ in (1, -1):
            ys = np.linspace(-W / 2, W / 2, 9)
            for a, b in zip(ys, ys[1:]): h = H + (W / 2 - abs((a + b) / 2)) * 1.15 * gab * (1 if roof else R.uniform(.75, 1.)); x0, x1 = sorted((s_ * L / 2, s_ * (L / 2 - T))); block(x0, x1, a, b, -3., h)
        o = B.done()
        if roof:
            Q = Batch(f"thatch{i}", th, C); z1 = H + W / 2 * 1.15 + .5
            for s_ in (1, -1): Q.add([(-L / 2 - .7, s_ * (W / 2 + .7), H - .5), (L / 2 + .7, s_ * (W / 2 + .7), H - .5), (L / 2 + .5, 0, z1), (-L / 2 - .5, 0, z1), (-L / 2 - .7, s_ * (W / 2 + .7), H - .95), (L / 2 + .7, s_ * (W / 2 + .7), H - .95), (L / 2 + .5, 0, z1 - .5), (-L / 2 - .5, 0, z1 - .5)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (3, 7, 4, 0)])
            u = Q.done()
            with bpy.context.temp_override(active_object=o, selected_editable_objects=[o, u], object=o, selected_objects=[o, u]): bpy.ops.object.join()
        o.hide_render = True; out.append(o)
    return out
def town(C):
    R = np.random.default_rng(12); P = []; I = []; A_ = []; S_ = []; LN = [9.5, 7.5, 11.5, 6.2, 8.4, 9.0, 7.4]; rows = [(-19, -250, -110), (-10, -290, -100), (0, -290, -96), (9.5, -288, -20), (18, -270, -30), (-14, -26, 30), (-3, -28, 26), (8, -20, 20), (77, -275, 14), (86, -280, 18), (95, -280, 14), (104.5, -270, 8), (114, -262, -20), (123, -240, -60)]
    for d, y0, y1 in rows:
        y = y0 + R.uniform(0, 8)
        while y < y1:
            i = int(R.choice(7, p=[.22, .22, .10, .22, .15, .045, .045])); L = LN[i]; k = R.uniform(.72, 1.08); turn = R.random() < .22
            if R.random() > .13: yy = y + L * k / 2; x = float(cx(yy)) + d + R.normal(0, .9); P.append((x, yy, min(float(LAND([x + a], [yy + b])[0]) for a in (-1.5, 1.5) for b in (-1.5, 1.5)))); I.append(i); S_.append((k, k * (.9 if turn else 1), R.uniform(.8, 1.12))); A_.append(math.pi / 2 - math.atan(float(cx(yy + 5) - cx(yy - 5)) / 10) + (math.pi if d > 100 or d in (18,) else 0) + (math.pi / 2 if turn else 0) + R.normal(0, .055))
            y += L * k + R.choice([.8, 1.6, 5.0, 9.], p=[.5, .27, .15, .08])
    print("houses", len(P), flush=True); scatter("town", np.array(P), I, A_, np.array(S_), houses(C), C)
def trees(C, cam, far=1900., sp=8.5):
    cams = cam if isinstance(cam, list) else [cam]; seen = jungle.Seen(cams); x, y, r = jungle.points((-1500, 1500, -900, 2200), sp, 5); P = np.stack([x, y, x * 0], 1); P[:, 2] = LAND(x, y); w, d = urban(x, y); e = 5.; sl = np.hypot(LAND(x + e, y) - LAND(x - e, y), LAND(x, y + e) - LAND(x, y - e)) / (2 * e); D = np.min([np.linalg.norm(P - np.array(c[0]), axis=1) for c in cams], 0); ok = (w < .35) & (sl < 1.55 + r.uniform(-.35, .25, len(x))) & seen(P, 0, far) & (D > 60) & (P[:, 2] < 420); P = P[ok]; n = len(P); T, W = jungle.protos(C, 'far'); W = np.array(W); W[-2:] = 0; W[[i for i, q in enumerate(jungle.SPEC) if q[7] > 0]] = 0; W /= W.sum(); s_ = r.uniform(.30, .62, n); t = np.clip(.42 + .9 * (fbm(P[:, 0], P[:, 1], .011, 3, 41) - .5) + r.normal(0, .2, n), 0, 1); scatter("Fmp", P, r.choice(len(T), n, p=W), r.uniform(0, 6.28, n), np.stack([s_ * 1.15, s_ * 1.15, s_], 1), T, C, t); print("trees", n, flush=True)
def build(C, cam, tr=True):
    FOG.update(col=(.56, .70, .86), low=(.92, .94, .94), dist=30000., h=70., dens=.00016, maxi=.88); g = ground(); fine = (-260, 330, -640, 260); LAND.patch("mp_fine", *fine, .9, g, C, attrs=kinds); hn = (-620, 560, 252, 1160); LAND.patch("mp_horn", *hn, 2.5, g, C, attrs=kinds); LAND.patch("mp_near", -5900, 5900, -5900, 5900, 14., g, C, holes=((-252, 322, -632, 252), (-606, 546, 266, 1146)), attrs=kinds); LAND.patch("mp_far", -27900, 27900, -27900, 27900, 62., g, C, holes=((-5830, 5830, -5830, 5830),), attrs=kinds, sink=8.); town(C); tr and trees(C, cam)
VIEWS = dict(plane=dict(cam=((78, -560, 118), (-28, 80, 4), 50), sun=(36, 108, 8.2), expo=.62, plane=((73.0, -533.5, 115.2), 2.55, .04, .42)))
