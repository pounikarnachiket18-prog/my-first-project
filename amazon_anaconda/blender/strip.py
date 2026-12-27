"""The jungle airfield: paved runway cut out of the forest, hangars, workshop, tower, fuel, vehicles, wind-blown grass. Runway along +y, plane parked at the origin."""
from flora import *
import airfield as af, others
BIG = (15., 128., 104., 216.)                     # the wide-body stand: x0, x1, y0, y1
def hs(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float); d = np.maximum(np.maximum(-52 - x, x - 78 - 140 * ss(60, 100, y) * ss(260, 222, y)), np.maximum(-150 - y, y - 640)); f = np.hypot(x, y - 200); return (fbm(x, y, .006, 4, 5) - .35) * 26 * ss(10, 260, d) + (fbm(x, y, .10, 3, 6) - .5) * .30 * ss(17, 26, np.abs(x)) * (1 - (x > 14) * (x < 36) * (y > -50) * (y < 92)) * (1 - (x > 14) * (x < 215) * (y > 100) * (y < 220)) + 420 * ss(1500, 5200, f) * fbm(x, y, .0007, 4, 61)
def ground(C):
    """A proper paved runway: 30 m of asphalt with threshold bars, centreline, touchdown and edge markings, rubber streaks, a concrete apron with slab joints and yellow taxi lines."""
    k = M("strip", rough=.9); P = k.pos(); m = k.math; x, y, z = k.node("SeparateXYZ", {0: P}).outputs[:3]; ax = m('ABSOLUTE', x)
    def bx(v, a, b): return m('MULTIPLY', m('GREATER_THAN', v, a), m('LESS_THAN', v, b))
    def rc(vx, x0, x1, y0, y1): return m('MULTIPLY', bx(vx, x0, x1), bx(y, y0, y1))
    def rep(v, o, p): return m('MULTIPLY', m('FRACT', m('DIVIDE', m('SUBTRACT', v, o), p)), p)
    def any_(*L):
        r = L[0]
        for q in L[1:]: r = m('MAXIMUM', r, q)
        return r
    gr, gg, gn = pbr(k, "grass_path_2", .25, P, .75, .8); gr = k.mix(1., k.mix(.45, gr, (.75, .75, .70, 1)), k.mix(mapr(k, k.noise(.11, 5, P, .6), .35, .65), (.055, .110, .018, 1), (.150, .175, .038, 1)), 'MULTIPLY')
    az, ar, an_ = pbr(k, "asphalt_02", .22, P, .35, .40); az = k.mix(mapr(k, k.noise(.055, 5, P, .6), .35, .7, 0, .55), az, (.030, .031, .034, 1)); jo = any_(m('LESS_THAN', rep(x, -15., 7.5), .05), m('LESS_THAN', rep(y, 0., 60.), .06)); az = k.mix(m('MULTIPLY', jo, .7), az, (.008, .008, .009, 1))
    lane = m('MAXIMUM', mapr(k, m('ABSOLUTE', m('SUBTRACT', ax, 1.06)), .55, .12), mapr(k, m('ABSOLUTE', m('SUBTRACT', ax, 3.4)), 1.3, .3, 0, .7)); rub = m('MULTIPLY', m('MULTIPLY', lane, mapr(k, k.noise(1., 5, k.node("Mapping", {"Vector": P, "Scale": (2.2, .035, 1.)}).outputs[0]), .40, .62)), m('MULTIPLY', mapr(k, y, 60., 110.), mapr(k, y, 360., 240.)))
    cz, cr, cn = pbr(k, "concrete_floor_worn_001", .20, P, .5, .78); cj = m('MAXIMUM', m('LESS_THAN', rep(x, 15., 5.), .05), m('LESS_THAN', rep(y, 0., 5.), .05)); cz = k.mix(m('MULTIPLY', cj, .75), cz, (.03, .03, .03, 1)); cz = k.mix(mapr(k, k.noise(.5, 5, P, .7), .56, .72, 0, .5), cz, (.10, .09, .08, 1))
    apron = m('MAXIMUM', rc(x, 15., 34., -46., 88.), rc(x, *BIG)); rw = rc(ax, -1., 15., -70., 620.)
    white = any_(rc(ax, 13.6, 14.4, -60., 612.), m('MULTIPLY', rc(ax, 1.2, 13.1, -56., -28.), m('LESS_THAN', rep(ax, 1.2, 3.), 1.8)), m('MULTIPLY', rc(ax, -1., .24, -3., 600.), m('LESS_THAN', rep(y, -3., 24.), 15.)), rc(ax, -1., 14.4, -61.5, -60.), rc(ax, 4., 8.2, 150., 190.), m('MULTIPLY', rc(ax, 4., 9.4, 70., 92.), m('LESS_THAN', rep(ax, 4., 1.9), 1.2)))
    wear = mapr(k, k.noise(1.6, 7, P, .72), .30, .44, .35, 1.); pv = k.mix(m('MULTIPLY', white, m('MULTIPLY', wear, .93)), az, (.74, .74, .71, 1)); pv = k.mix(m('MULTIPLY', rub, .82), pv, (.012, .012, .013, 1))
    dq = m('SQRT', m('ADD', m('POWER', m('SUBTRACT', x, 10.), 2.), m('POWER', m('SUBTRACT', y, 26.), 2.))); yel = any_(m('MULTIPLY', bx(dq, 9.9, 10.1), m('MULTIPLY', m('LESS_THAN', y, 26.), m('GREATER_THAN', x, 10.))), rc(x, 19.9, 20.1, 26., 80.), rc(x, 19.9, 20.1, -40., 26.), rc(x, 15.3, 15.45, -46., 88.), rc(x, 15.7, 15.85, -46., 88.), rc(x, 20., 29., 29.9, 30.1), rc(x, 20., 29., -8.1, -7.9), rc(x, 15., 116., 159.85, 160.15), rc(x, 46., 46.3, 154., 166.), rc(x, 34., 34.2, 108., 212.)); on = m('MAXIMUM', rw, apron); pv = k.mix(m('MULTIPLY', apron, m('SUBTRACT', 1., rw)), pv, cz); pv = k.mix(m('MULTIPLY', yel, m('MULTIPLY', wear, .9)), pv, (.78, .46, .03, 1)); k.base(k.mix(on, gr, pv)); k.link(m('SUBTRACT', .92, m('MULTIPLY', on, m('ADD', .16, m('MULTIPLY', white, .10)))), k.b.inputs["Roughness"]); mx = k.node("Mix", data_type='VECTOR'); k.link(on, mx.inputs[0]); k.link(gn, mx.inputs[4]); k.link(an_, mx.inputs[5]); k.bump(k.noise(3., 5, P), .15, .02, mx.outputs[1])
    paint = M("paint", (.74, .74, .71), .75).m
    for ch, px in (("0", -2.6), ("9", 2.6)): cu = bpy.data.curves.new("num", 'FONT'); cu.body = ch; cu.size = 1.; cu.align_x = 'CENTER'; cu.materials.append(paint); o = bpy.data.objects.new("num", cu); C.objects.link(o); o.location = (px, -24., .03); o.scale = (5.6, 15., 1.)
    B = Batch("lamps", M("lampbase", (.75, .55, .05), .5).m, C); G_ = Batch("lampglass", M("lampglass", (.9, .9, .8), .2).m, C)
    for y_ in range(-60, 621, 30):
        for s in (1, -1): px = s * 14.85; B.tube((px, y_, 0), (px, y_, .16), .10, .08, 12); G_.ball((px, y_, .20), .085, 10, 8)
    B.done(); g = G_.done(); g.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, .85, .55, 1); g.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4.
    W = Batch("papi", M("papi", (.82, .82, .80), .5).m, C); [(W.box((-20 - 3 * q, 150, .55), (1.1, .8, .45)), W.tube((-20 - 3 * q - .4, 150, 0), (-20 - 3 * q - .4, 150, .4), .04), W.tube((-20 - 3 * q + .4, 150, 0), (-20 - 3 * q + .4, 150, .4), .04)) for q in range(4)]; W.done()
    xs = axis(0, 60, 6500, .9, 120); ys = axis(150, 330, 6500, 1.6, 120); X, Y = np.meshgrid(xs, ys, indexing='ij'); return fmesh("strip", np.stack([X, Y, hs(X, Y)], -1).reshape(-1, 3), grid(xs, ys), fog(k).m, C)
def buildings(C):
    m = af.mats(); q = math.pi / 2; af.hangar("HA", (41, 30, 0), 30, 24, 8.5, 4.2, m.cream, m.rroof, m.green2, C, m, -q); af.hangar("HB", (42, -8, 0), 24, 20, 7., 3.6, m.grey, m.roof, m.red, C, m, -q); af.hut("OPS", (36, 58, 0), 13, 7, 3.6, m.white, m.troof, C, m, -q); af.hut("ST", (37, 78, 0), 9, 6, 3.2, m.green, m.roof, C, m, -q); af.hut("WS", (38, -34, 0), 11, 7, 3.4, m.cream, m.rroof, C, m, -q)
    t = af.tower(C, m, 52., 92.); [setattr(o, 'hide_render', True) for o in t.objects if "sign" in o.name]; af.truck("FT", C, m, m.red, (30.5, 11, 0), q * .92); af.jeep("JP", C, m, m.green, (24, 46, 0), -q * 1.3); af.jeep("JP2", C, m, m.cream, (28, -22, 0), q * .4)
    r = np.random.default_rng(4); dr = [m.red, m.blue, m.yel, m.green2]
    for j, mt in enumerate(dr):
        B = Batch(f"drum{j}", mt, C)
        for i in range(9): x, y = (29.5 + r.uniform(0, 2.6), 49 + r.uniform(0, 4.5)) if i % 2 else (33 + r.uniform(0, 2), -20.5 + r.uniform(0, 3.5)); B.tube((x, y, 0), (x, y, .88), .29, None, 18); [B.tube((x, y, z), (x, y, z + .03), .305, None, 18) for z in (.28, .58, .86)]
        B.done()
    wd = M("crate", (.30, .19, .10), .85); wd.bump(wd.noise(14, 5, wd.coord()), .4, .01); B = Batch("crates", wd.m, C, False); [B.box((33 + r.uniform(-1.5, 2), 14 + i * 1.5 + r.uniform(-.2, .2), .5 + (i % 3 == 1) * 1.), (1., 1., 1.), Matrix.Rotation(r.uniform(-.3, .3), 3, 'Z')) for i in range(6)]; [B.box((-33, y, .55), (.10, .10, 1.1)) for y in np.arange(-60, 330, 3.2)]; B.done(); B = Batch("rails", M("wire", (.35, .33, .30), .5, .6).m, C); [B.path([(-33, y, z) for y in np.arange(-60, 330, 12.8)], .012, 5) for z in (.45, .85)]; B.done()
    wh = M("cone", (.80, .78, .72), .7).m; B = Batch("pole", wh, C); B.tube((-24, 40, 0), (-24, 40, 7.2), .06, .045, 12); B.done()
def standing(C):
    """The parked aircraft: the jumbo of the volcano film on its stand, a second one inside the big hangar, two-seaters by the small hangars."""
    m = af.mats(); af.hangar("BIGH", (130, 160, 0), 88, 78, 23, 7., m.cream, m.roof, m.blue, C, m, -math.pi / 2, door=.84)
    with bpy.data.libraries.load(OUT + "jumbo.blend", link=False) as (a, b): b.collections = ["JUMBO_PARKED"]
    J = b.collections[0]
    def inst(c, p, yaw): o = bpy.data.objects.new("stand", None); o.instance_type = 'COLLECTION'; o.instance_collection = c; o.location = p; o.rotation_euler = (0, 0, yaw); C.objects.link(o); return o
    inst(J, (80, 160, 0), math.pi); inst(J, (172, 160, 0), math.pi)
    c, r = others.chase("P_chase", interior=False); r.location = (0, 0, 1.62); hold = c; [q.children.unlink(c) for q in list(bpy.data.collections) + [bpy.context.scene.collection] if c.name in q.children]
    for p, yaw in (((25.5, -9, 0), math.pi * .94), ((25.5, -27, 0), math.pi * 1.05), ((46, 30, 0), math.pi), ((26, 32, 0), math.pi * .97)): inst(hold, p, yaw)
    L = bpy.data.lights.new("hall", 'AREA'); L.energy = 26000; L.size = 50; L.color = (1., .95, .85); o = bpy.data.objects.new("hall", L); C.objects.link(o); o.location = (168, 160, 26)
def sock(C):
    k = M("sock", (.85, .22, .03), .75); s = k.node("SeparateXYZ", {0: k.coord()}).outputs[0]; k.base(k.mix(k.math('GREATER_THAN', k.math('FRACT', k.math('MULTIPLY', s, .56)), .5), (.85, .20, .025, 1), (.85, .82, .76, 1))); n, a = 14, 16; o = fmesh("sock", np.zeros((n * (a + 1), 3)), grid(np.arange(n), np.arange(a + 1)), k.m, C); o.location = (-24, 40, 7.0); o.rotation_euler = (0, 0, 1.9)
    def up(t): u = np.linspace(0, 1, n); al = np.linspace(0, 2 * np.pi, a + 1); r = .42 - .22 * u; x = 3.4 * u; y = .16 * u * np.sin(t * 5.2 - u * 5); z = -1.15 * u ** 1.6 + .14 * u * np.sin(t * 6.3 - u * 6); V = np.stack([np.repeat(x, a + 1), np.repeat(y, a + 1) + np.repeat(r, a + 1) * np.tile(np.cos(al), n), np.repeat(z, a + 1) + np.repeat(r, a + 1) * np.tile(np.sin(al), n)], 1); o.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); o.data.update()
    return up
def grassfield(C, seen, dmax=85., n=90000, seed=2):
    g = [o for o in ph("grass_medium_02", C, .42, 1.15, .75) if "geo" not in o.name]; w = ph("weed_plant_02", C, .30, 1.1, .85); lib = g + w; r = np.random.default_rng(seed); c = np.array(seen.c[0][0]); x = r.uniform(-50, 60, n); y = c[1] + r.uniform(-dmax, dmax, n) * 1.2; e = np.abs(x) + (fbm(x, y, .35, 3, 71) - .5) * 7; ok = (np.abs(x) > 15.4) & (e > 14.5) & ~((x > 14) & (x < 36) & (y > -47) & (y < 89)) & ~((x > 14) & (y > 103) & (y < 217)) & (x < 40) & (fbm(x, y, .13, 3, 73) > .33); P = np.stack([x, y, np.zeros(n)], 1)[ok]; P = P[seen(P, 0, dmax)]; P[:, 2] = hs(P[:, 0], P[:, 1]) - .02; m = len(P); print("grass", m, flush=True); return scatter("grass", P, np.where(r.random(m) < .9, r.integers(0, len(g), m), len(g) + r.integers(0, len(w), m)), r.uniform(0, 6.28, m), r.uniform(.6, 1.35, m), lib, C, r.random(m), r.normal(0, .08, (m, 2)))
def field(C, seen, grass=True, near=70, mid=300):
    ground(C); buildings(C); standing(C); cl = lambda x, y: ((x > -50) & (x < 78) & (y > -150) & (y < 640)) | ((x > 0) & (x < 222) & (y > 92) & (y < 232)); forest(C, seen, (-3200, 3200, -900, 5200), clear=cl, near_d=near, mid_d=mid, hf=hs, edge_ok=False, sp=8.6); under(C, seen, (-130, 170, -230, 760), clear=lambda x, y: ((x > -47) & (x < 74) & (y > -146) & (y < 634)) | ((x > 0) & (x < 217) & (y > 96) & (y < 227)), hf=hs, edge_ok=False, sp=2.6, dmax=700); return sock(C), (grassfield(C, seen) if grass else None)
