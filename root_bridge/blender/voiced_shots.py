"""Shots made for the voiceover: the opening dive, the root tips, the waiting, the calendar, the ageing concrete bridge. Loaded by film.py inside its own namespace."""
CAL_ = RB + "/assets/gen/cal/"
def spin(t, days, wide=34.):
    """the sun swinging over the valley: days going by."""
    sun = bpy.data.objects["sun"]
    if "q0" not in sun: sun["q0"] = tuple(sun.rotation_quaternion)
    sun.rotation_quaternion = Quaternion((0, 0, 1), math.radians(-wide * math.cos(2 * PI * days))) @ Quaternion(sun["q0"])
# ------------------------------------------------------------------ one take: down over the river, along the living rail
def track(K):
    from scipy.interpolate import CubicSpline as CS
    T = [k[0] for k in K]; p = CS(T, [k[1] for k in K], bc_type='natural'); q = CS(T, [k[2] for k in K], bc_type='natural'); f = CS(T, [k[3] for k in K], bc_type='natural'); return lambda t: (V3(*p(t)) + hand(t, .4), V3(*q(t)) + hand(t + 5, .3), float(f(t)))
@shot("p_dive", 5.2, fogk=dict(dens=.006), shutter=.35)
def _(L):
    cam = track([(0., (9., -47, 24.), (-1., 2., 7.4), 62), (.9, (8.6, -26, 14.8), (-1.2, 1., 7.3), 62), (1.75, (7.0, -10.2, 9.2), (-.8, 0., 7.2), 58), (2.5, (4.6, -4.2, 7.75), (-1.6, -.3, 7.1), 52), (3.4, (2.7, -2.55, 7.38), (-2.4, -.62, 6.95), 48), (5.2, (-1.7, -2.15, 7.30), (-6.4, -.60, 7.0), 46)])
    rv, sn, F, tk = world(L, cam, lambda x, y: (y < 0) & (y > -52) & (rdist(x, y) < 13), fine=(-34, 30), keep=5.); living(W_); moss_plants(); F.file((-14.6, -12.6, -10.2, 6.6, 8.2), .15, 1, 5); return tk, cam
# ------------------------------------------------------------------ ugaya!
@shot("v_tip", 1.9, strength=3.0, expo=1.25, fogk=dict(dens=.010), shutter=.3)
def _(L):
    R = lambda t: -11.4 + 1.55 * t; cam = lambda t: (V3(R(t) + 1.75, .22 - .1 * t, 7.72) + hand(t, .4), V3(R(t) - 1.1, .0, 7.02), 52.); rv, sn, F, tk = world(L, cam, lambda x, y: (np.abs(y) < 9) & (x < 0) & (rdist(x, y) < 12)); fig(W_); youth.guides(W_); mt = rootmat("young", (.44, .28, .17), .10); z = float(deckz(-14.4)) - youth.PLAT + .01; F.stand(-14.2, -1.10, "K3", "carry", .2, PI, 0, z); F.stand(-14.9, 1.10, "K1", "carry", .6, .1, 0, z); Y = [None]
    def go(t): tk(t); Y[0] and bpy.data.meshes.remove(Y[0].data); Y[0] = youth.young(W_, mt, R(t), thick=1.35)
    return go, cam
# ------------------------------------------------------------------ they wait
@shot("t_wait", 2.3, strength=2.4, fogk=dict(dens=.008))
def _(L):
    cam = move(L, (-10.2, -4.9, 7.75), (-10.7, -4.5, 7.75), (-14.25, -1.1, 7.58), (-14.25, -1.1, 7.55), (35, 33), .3, lambda u: u); rv, sn, F, tk = world(L, cam, lambda x, y: (np.abs(y) < 11) & (x < 0) & (rdist(x, y) < 12)); fig(W_); youth.guides(W_); mt = rootmat("young", (.42, .27, .16), .15); z = float(deckz(-14.4)) - youth.PLAT + .01; Y = [None]
    for x, y, n, p, a in ((-13.4, -1.32, "K1", .03, 1.8), (-14.35, -1.45, "K4", .52, 2.3), (-15.2, -1.30, "K2", .03, 2.0), (-13.4, 1.30, "K3", .53, .5)): F.stand(x, y, n, "walk", p, a, 0, z)
    def go(t): tk(t); spin(t, 1.3 * t, 40); Y[0] and bpy.data.meshes.remove(Y[0].data); Y[0] = youth.young(W_, mt, -10.8 + .5 * t)
    return go, cam
# ------------------------------------------------------------------ the calendar
class Calendar:
    """a shop calendar hung on a bamboo frame. Pages leave one after another: they curl up from the foot, tear off at the top, and the wind takes them."""
    W, H, HEAD = .62, .64, .21
    def __init__(s, C, M4, leave):
        s.M = M4; s.leave = leave; s.C = C; n = 15; s.n = n; u = np.linspace(0, 1, n); s.U, s.V = [q.ravel() for q in np.meshgrid(u, u)]; s.F = grid(np.arange(n), np.arange(n)); s.P = []; r = np.random.default_rng(5); s.r = r.random((len(leave), 5))
        for i, (png, t) in enumerate(leave): k = M(f"page{i}", rough=.75); k.base(k.tex(CAL_ + png, ext='EXTEND').outputs[0]); o = fmesh(f"page{i}", np.zeros((n * n, 3)), s.F, k.m, C, uv=list(zip(s.U, 1 - s.V))); s.P.append(o)
        k = M("calhead", rough=.5); k.base(k.tex(CAL_ + "head.png", ext='EXTEND').outputs[0]); w, h = s.W / 2 + .012, s.HEAD; s._box("head", (-w, .0, 0), (w, .014, h), k.m, True); b = M("calback", (.50, .40, .27), .9).m; s._box("back", (-w, .016, -s.H - .01), (w, .024, h), b); mt = M("calrod", (.55, .56, .58), .3, .9).m; s._box("rod", (-w - .004, -.010, -.012), (w + .004, .012, .010), mt)
        S = Strands(3); bm = bamboomat("calbam"); [S.add([(x, .07, .52), (x, .07, -3.2)], .036, 12) for x in (-.43, .43)]; [S.add([(-.62, .06 + d, z), (.62, .06 + d, z)], .028, 12) for z, d in ((.38, .055), (-.92, .055))]; o = S.build("calframe", C, bm); o.matrix_world = M4; S = Strands(4); [S.add([(x, .012, h), (0, .10, .395)], .0035, 5) for x in (-.2, .2)]; [S.add([(x + .040 * math.cos(a), .075 + .046 * math.sin(a), z + .004 * a) for a in np.linspace(0, 25, 90)], .0045, 5) for x in (-.43, .43) for z in (.33, -.97)]; o = S.build("calrope", C, M("calrope", (.42, .32, .18), .95).m); o.matrix_world = M4
    def _box(s, n, a, b, m, uv=False):
        (x0, y0, z0), (x1, y1, z1) = a, b; V = [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]; F = [(0, 1, 2, 3), (5, 4, 7, 6), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (4, 5, 1, 0)]; o = fmesh(n, V, F, m, s.C, smooth=False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)] * 2 if uv else None); o.matrix_world = s.M; return o
    def tick(s, t):
        cur = next((i for i, (p, T) in enumerate(s.leave) if T > t), len(s.leave) - 1)
        for i, (o, (p, T)) in enumerate(zip(s.P, s.leave)):
            a = t - T; o.hide_render = a > .62 or i > cur + 1
            if o.hide_render: continue
            r = s.r[i]; v = s.V * s.H; x = (s.U - .5) * s.W; lift_ = .010 * np.sin(5.2 * t + 3 * s.U) * s.V ** 2 + .008; c = min(max(a + .10, 0) / .24, 1.); c = c * c * (3 - 2 * c)                      # c: how far the foot of the page has swung up
            th = (2.5 * c * (.35 + .65 * s.V) + .30 * c * (s.U - .5) * s.V * (r[0] - .3) * 2); dv = s.H / (s.n - 1); R = th.reshape(s.n, s.n); y = -np.cumsum(np.sin(R), 0) * dv; z = -np.cumsum(np.cos(R), 0) * dv; y = (y - y[0]).ravel(); z = (z - z[0]).ravel(); P = np.stack([x, y - lift_ * (1 - c) - .0016 * (len(s.P) - i), z], 1); b = max(a - .10, 0)
            if b > 0: cen = P.mean(0); q = Matrix.Rotation(b * (3.5 + 4 * r[1]), 3, 'X') @ Matrix.Rotation(b * (r[2] - .3) * 5, 3, 'Y') @ Matrix.Rotation(b * (r[3] - .5) * 5, 3, 'Z'); P = (P - cen) @ np.array(q).T + cen; bend = .10 * min(b * 4, 1) * np.sin(3 * s.U + 9 * b + 6 * r[4]); P[:, 1] += bend; P = P + np.array([(2.6 + 1.6 * r[1]) * b + 4.5 * b * b, -.7 * b * (r[2] - .3), .9 * b - (2.2 + 2. * r[3]) * b * b])
            o.data.vertices.foreach_set("co", P.astype(np.float32).ravel()); o.data.update(); o.matrix_world = s.M
CAL0 = 26.25                                                                      # where this shot starts in the voiceover
@shot("s_cal", 5.8, strength=2.3, fogk=dict(dens=.004), shutter=.35)
def _(L):
    A, B = V3(11.2, -11.4, 9.5), V3(11.0, -11.1, 9.42); TA, TB = V3(-4.6, .6, 4.3), V3(-4.6, .6, 4.5); cam = lambda t: (lerp(A, B, ez(t / L)) + hand(t, .10), lerp(TA, TB, ez(t / L)) + hand(t + 5, .10), 55.)
    rv, sn, F, tk = world(L, cam, lambda x, y: NEAR(x, y) | (np.hypot(x - 11, y + 11) < 5)); fig(W_); GS, bm = youth.guides(W_, x1=14.); bpy.data.meshes.remove(youth.G_.pop().data); GL = GS.L[:]; off = np.random.default_rng(3).uniform(.30, .60, len(GL)); mt = rootmat(); ym = rootmat("young", (.42, .27, .16), .15); S = plan(); O = []; G = youth.G_[:]; sl = slabs(W_)
    d = (TA - A).normalized(); right = d.cross(V3(0, 0, 1)).normalized(); up = right.cross(d); C0 = A + d * 2.75 + up * -.13 + right * .0; f = Matrix.Rotation(-.13, 3, up) @ d; f = V3(f.x, f.y, f.z * .55).normalized(); X = f.cross(V3(0, 0, 1)).normalized(); Z = X.cross(f); R = Matrix((X, f, Z)).transposed().to_4x4(); M4 = Matrix.Translation(C0) @ R
    at = lambda v: v - CAL0; mo = [(f"m{i:02d}.png", .30 + 1.78 * (i / 11) ** .92) for i in range(12)]; y1, y5, y15, y20 = at(28.30), at(29.38), at(30.50), at(31.14); mo[-1] = ("m11.png", y1 - .06)
    lv = {1: y1 + .60, **{i: y1 + .60 + (y5 - y1 - .66) * (i - 1) / 3 for i in (2, 3, 4)}, 5: y5 + .58, **{i: y5 + .58 + (y15 - y5 - .64) * (i - 5) / 9 for i in range(6, 15)}, 15: y15 + .32, **{i: y15 + .32 + (y20 - y15 - .36) * (i - 15) / 4 for i in range(16, 20)}, 20: 99.}; cal = Calendar(W_, M4, mo + [(f"y{i:02d}.png", lv[i]) for i in range(1, 21)]); print("pages", [(p, round(q + CAL0, 2)) for p, q in cal.leave if p[0] == "y"], flush=True); Q = [(0, .10), (y1, .17), (y1 + .5, .20), (y5, .40), (y5 + .5, .45), (y15, .78), (y15 + .3, .84), (y20 + .1, 1.), (99, 1.)]
    def go(t):
        tk(t); cal.tick(t); g = float(np.interp(t, *zip(*Q)))
        while O: bpy.data.meshes.remove(O.pop().data)
        O.append(S.build("bridge", W_, mt, g, lambda x: .28 + 1.35 * x)); O.append(youth.young(W_, ym, min(-13. + 40 * g, 14), thick=1.)); GS.L = [(P, R_ * min((q - g) / .07, 1), *z) for (P, R_, *z), q in zip(GL, off) if q - g > .006]; GS.L and O.append(GS.build('scaf', W_, bm)); [setattr(o, 'hide_render', g > .34 + .30 * i / len(G)) for i, o in enumerate(G)]
        sl.location = (0, 0, -.22 * (1 - float(ss(.70, .85, g)))); sl.hide_render = g < .70; spin(t, .75 * t, 24)
    return go, cam
# ------------------------------------------------------------------ our bridges: concrete, ageing
@shot("u_old", 2.7, sun=(50, 150, 7.0), strength=1.9, fogk=dict(dens=.006))
def _(L):
    cam = move(L, (8.6, -9.4, 5.6), (6.4, -8.0, 5.3), (-1.6, .2, 6.5), (-1.0, .2, 6.2), (54, 50), .6); rv, sn, F, tk = world(L, cam, NEAR); T = []; mth = lambda k: k.math
    def aged(name, rust=False):
        k = M(name, rough=.85); m = k.math; P = k.coord("Object") if False else k.node("Attribute", attribute_name="rest").outputs[1]; a = k.node("Value"); T.append(a.outputs[0]); a = a.outputs[0]; st = k.node("Mapping", {"Vector": P, "Scale": (2.2, 2.2, .22)}).outputs[0]; n1 = k.noise(1.1, 8, P, .65); n2 = k.noise(1.3, 6, st, .65)
        if rust: c = k.mix(m('MULTIPLY', mapr(k, n1, .62, .38), a), (.30, .34, .36, 1), (.22, .065, .018, 1)); c = k.mix(m('MULTIPLY', mapr(k, k.noise(7., 5, P), .5, .7), a), c, (.36, .13, .03, 1)); k.base(c); k.bump(k.noise(26., 5, P), .5, .01); return fog(k).m
        W = k.node("VectorMath", {0: P, 1: k.node("VectorMath", {0: k.node("TexNoise", {"Vector": P, "Scale": 1.6, "Detail": 5.}).outputs[1], 1: (.55, .55, .55)}, operation='MULTIPLY').outputs[0]}, operation='ADD').outputs[0]
        def cr(sc, w): return m('MULTIPLY', m('LESS_THAN', k.node("TexVoronoi", {"Vector": W, "Scale": sc}, feature='DISTANCE_TO_EDGE').outputs[0], m('MULTIPLY', w, m('SUBTRACT', m('MULTIPLY', a, 1.6), m('MULTIPLY', n1, 1.25)))), 1.)
        ck = m('MAXIMUM', cr(.55, .017), cr(1.4, .0075)); c = k.mix(mapr(k, n1, .3, .7), (.42, .395, .35, 1), (.55, .52, .46, 1)); c = k.mix(m('MULTIPLY', mapr(k, n2, .62, .40), m('MULTIPLY', a, .85)), c, (.105, .095, .075, 1)); c = k.mix(m('MULTIPLY', mapr(k, k.noise(1.7, 6, st, .6), .54, .66), a), c, (.27, .095, .025, 1)); c = k.mix(m('MULTIPLY', mapr(k, k.noise(.8, 7, P, .7), .56, .68), m('MULTIPLY', a, .7)), c, (.06, .10, .03, 1)); c = k.mix(ck, c, (.012, .010, .008, 1)); k.base(c); k.bump(m('SUBTRACT', m('MULTIPLY', k.noise(18., 5, P), .15), ck), .8, .03); return fog(k).m
    con, rus = aged("oldconc"), aged("oldrust", True); kk = M('broken', rough=.9); kk.base(kk.mix(mapr(kk, kk.noise(4., 6), .35, .65), (.24, .22, .19, 1), (.50, .47, .42, 1))); brk = fog(kk).m; O = []; Z0 = 7.1
    def beam(name, x0, x1, y0, y1, z0, z1, mt, n=60):
        xs = np.linspace(x0, x1, n); V = []; [V.extend([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]) for x in xs]; F = [(4 * i + j, 4 * i + 4 + j, 4 * i + 4 + (j + 1) % 4, 4 * i + (j + 1) % 4) for i in range(n - 1) for j in range(4)] + [(0, 1, 2, 3), (4 * n - 1, 4 * n - 2, 4 * n - 3, 4 * n - 4)]; o = fmesh(name, V, F, mt, W_, smooth=False); add(o, np.array(V, float)); return o
    def add(o, V):
        a = o.data.attributes.new("rest", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", V.astype(np.float32).ravel()); O.append((o, V))
    beam("slab", -17, 17, -1.5, 1.5, Z0 - .28, Z0, con, 120); [beam(f"curb{s}", -17, 17, s * 1.5 - .13, s * 1.5 + .13, Z0 - .34, Z0 + .22, con, 120) for s in (-1, 1)]; [beam(f"gird{s}", -17, 17, s * .95 - .16, s * .95 + .16, Z0 - .95, Z0 - .28, con, 120) for s in (-1, 1)]; [beam(f"cross{i}", x - .12, x + .12, -.9, .9, Z0 - .82, Z0 - .28, con, 3) for i, x in enumerate(np.arange(-15, 16, 3.))]
    for x in (-6.2, 6.2): beam(f"cap{x}", x - .45, x + .45, -1.6, 1.6, Z0 - 1.45, Z0 - .95, con, 6); [beam(f"pier{x}{s}", x - .33, x + .33, s * .95 - .33, s * .95 + .33, -2.5, Z0 - 1.45, con, 3) for s in (-1, 1)]
    for s in (-1, 1):
        [beam(f"post{s}{i}", x - .07, x + .07, s * 1.5 - .07, s * 1.5 + .07, Z0 + .2, Z0 + 1.1, con, 2) for i, x in enumerate(np.arange(-16, 16.5, 1.6))]; Q = Strands(5); [Q.add([(x, s * 1.5, Z0 + h) for x in np.linspace(-17, 17, 120)], .032, 8) for h in (.45, .72, .99)]; o = Q.build(f"rail{s}", W_, rus); c = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", c); add(o, c.reshape(-1, 3).astype(float))
    Q = Strands(6); r = np.random.default_rng(8); [Q.add([(x, -1.62 + .02 * j, Z0 - .04 - .05 * j), (x + .5 * r.random() + .3, -1.66 - .05 * r.random(), Z0 - .10 - .05 * j - .22 * r.random())], .011, 5) for x in (-2.6, -1.4, -.2, 1.1, 2.4) for j in range(4)]; bar = Q.build("rebar", W_, rus); c = np.empty(len(bar.data.vertices) * 3, np.float32); bar.data.vertices.foreach_get("co", c); add(bar, c.reshape(-1, 3).astype(float))
    lib = boulderlib(W_); B = []; r = np.random.default_rng(2)
    for i in range(30):
        q = bpy.data.objects.new(f"chunk{i}", lib[i % len(lib)].data.copy()); q.data.materials.clear(); q.data.materials.append(brk); W_.objects.link(q); n = len(q.data.vertices); c = np.empty(n * 3, np.float32); q.data.vertices.foreach_get("co", c); a = q.data.attributes.new("rest", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", c * .3); q.scale = (r.uniform(.05, .22),) * 3; B.append((q, r.uniform(-3.4, 3.4), -1.62 + .1 * r.random(), r.uniform(.75, 2.3), r.random(4)))
    spl = Splash(W_, [(x, y - .4, 3.0, t0 + .72, t0 + 1.2, .28) for _, x, y, t0, _ in B[:14]], n=60); fig(W_, None, 'mid')
    def go(t):
        tk(t); a = float(ss(.05, 1.75, t)); [setattr(v, 'default_value', a) for v in T]; spin(t, .8 * min(t, 2.), 26); g = .34 * a ** 2 + .12 * float(ss(1.5, 2.5, t))
        for o, V in O:
            P = V.copy(); w = np.clip(1 - np.abs(V[:, 0]) / 6.2, 0, 1); k = (V[:, 2] > Z0 - 1.); P[:, 2] -= k * g * w ** .8; o.name.startswith("rail-1") and P.__setitem__((slice(None), 1), P[:, 1] - .30 * a * w * np.sin(V[:, 0] * 1.3) ** 2); o.data.vertices.foreach_set("co", P.astype(np.float32).ravel()); o.data.update()
        bar.hide_render = a < .5
        for q, x, y, t0, p in B: u = max(t - t0, 0); q.hide_render = u <= 0; q.location = (x + .5 * (p[0] - .5) * u, y - .5 * p[1] * u, Z0 - .15 - .3 - 4.9 * u * u); q.rotation_euler = (6 * p[2] * u, 7 * p[3] * u, 3 * u)
        spl.tick(t)
    return go, cam
