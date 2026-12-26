"""The four-engine jumbo jet in Just KnowIt livery, about 70 m long. build() returns the root empty; aircraft frame +X nose, +Y left, +Z up."""
from base import *
from shape import *
G = OUT
def paint_mat(n, side):
    k = M("body_" + side, rough=.28, Coat_Weight=.5, Coat_Roughness=.06); uv = k.coord("UV"); k.base(k.tex(G + n + ".png", vec=uv, ext='EXTEND').outputs[0]); k.bump(k.tex(G + n + "_h.png", True, uv, ext='EXTEND').outputs[0], .5, .012)
    k.link(k.tex(G + n + "_lit.png", vec=uv, ext='EXTEND').outputs[0], k.b.inputs["Emission Color"]); v = k.node("Value"); v.label = v.name = "CABIN"; v.outputs[0].default_value = 9.; k.link(v.outputs[0], k.b.inputs["Emission Strength"]); return k.m
def inside(x, y, z):
    if x > 32.3: return False
    q = surf(np.array([x]), np.array([math.atan2(y, z - float((fb[1](x) + fb[2](x)) / 2))]))[0]; zc = float((fb[1](x) + fb[2](x)) / 2); return math.hypot(y, z - zc) < math.hypot(q[1], q[2] - zc)
SK = [None]
def _table():
    """Reach of the skin from x = 25 for every bearing and height, solved once for all and kept on disk."""
    f = G + "skin.npz"; P = np.radians(np.arange(-125, 125.01, .5)); Zs = np.arange(2.5, 4.62, .015); key = np.array([fh(26.), fb[0](27.), 1.])
    if os.path.exists(f):
        q = np.load(f)
        if np.allclose(q["key"], key): return q["R"], P, Zs
    p, z = (v.ravel() for v in np.meshgrid(P, Zs, indexing='ij')); lo = np.zeros(p.size); hi = np.full(p.size, 8.)
    for _ in range(24): m = (lo + hi) / 2; x = 25. + m * np.cos(p); y = m * np.sin(p); X = np.minimum(x, 32.3); zc = (fb[1](X) + fb[2](X)) / 2; q = surf(X, np.arctan2(y, z - zc)); ok = (x <= 32.3) & (np.hypot(y, z - zc) < np.hypot(q[:, 1], q[:, 2] - zc)); lo = np.where(ok, m, lo); hi = np.where(ok, hi, m)
    R = lo.reshape(len(P), len(Zs)); np.savez(f, R=R, key=key); return R, P, Zs
def skin(phi, z, off=0., x0=25.):
    """Point where a level ray from inside the flight deck leaves the skin."""
    if SK[0] is None: SK[0] = _table()
    R, P, Zs = SK[0]; phi = (phi + math.pi) % (2 * math.pi) - math.pi; u = (phi - P[0]) / (P[1] - P[0]); v = (z - Zs[0]) / (Zs[1] - Zs[0]); c, s = math.cos(phi), math.sin(phi)
    if x0 == 25. and 0 <= u < len(P) - 1 and 0 <= v < len(Zs) - 1: i, j = int(u), int(v); u -= i; v -= j; r = (R[i, j] * (1 - v) + R[i, j + 1] * v) * (1 - u) + (R[i + 1, j] * (1 - v) + R[i + 1, j + 1] * v) * u; return (x0 + (r + off) * c, (r + off) * s, z)
    lo, hi = 0., 8.
    for _ in range(26): m = (lo + hi) / 2; lo, hi = (m, hi) if inside(x0 + m * c, m * s, z) else (lo, m)
    return (x0 + (lo + off) * c, (lo + off) * s, z)
def patch(B, f, nu=6, nv=4): V = [f(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]; B.add(V, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)])
def lathe(name, prof, mat, C, n=64, uv=True, org=(0, 0, 0), sharp=35):
    """Turned around the X axis; prof = [(x, r)]. Seam duplicated so the sheet wraps cleanly."""
    P = np.array(prof, float); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); L /= L[-1]; V, U = [], []
    for (x, r), l in zip(P, L):
        for i in range(n + 1): t = 2 * math.pi * i / n; V.append((org[0] + x, org[1] + r * math.sin(t), org[2] + r * math.cos(t))); U.append((i / n, 1 - l))
    m = n + 1; F_ = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(len(P) - 1) for i in range(n)]; return mesh(name, V, F_, mat, C, uvs=U, sharp=sharp)
def foil_loft(name, secs, mats, C, place, uv, t=.10):
    """secs: (s, x_le, chord, thickness). place(s, x, half_thickness_coord) -> xyz"""
    F0 = naca(t, 0.0, .4, 16); n = len(F0); V, U = [], []
    for s, xl, c, ts in secs:
        for a, b, _ in F0: p = place(s, xl - a * c, b * c * ts); V.append(p); U.append(uv(p))
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(secs) - 1) for i in range(n - 1)]; e = (len(secs) - 1) * n; f += [(e + i, e + i + 1, e + n - 2 - i, e + n - 1 - i) for i in range(n // 2)]
    o = mesh(name, V, f, mats, C, uvs=U, sharp=50); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def engine(i, y, sd, C, m, root):
    """High-bypass engine: polished lip, cowl, 38 fan blades, spinner, core and plug; hangs from a pylon."""
    cx = wle(y) + 4.6; cz = float(wz(y)) - 2.05; O = (cx, sd * y, cz); E = empty(f"ENG{i}", C, root); E.location = O; out = []
    A_ = lambda o: (setattr(o, 'parent', E), out.append(o), o)[2]
    A_(lathe(f"lip{i}", [(-.62, 1.155), (-.30, 1.17), (-.12, 1.20), (-.03, 1.245), (0, 1.29), (-.03, 1.335), (-.12, 1.375), (-.30, 1.41)], m['chrome'], C)); A_(lathe(f"cowl{i}", [(-.30, 1.41), (-.7, 1.46), (-1.4, 1.50), (-2.2, 1.49), (-3., 1.42), (-3.7, 1.30), (-4.25, 1.16)], m['nac'], C)); A_(lathe(f"duct{i}", [(-4.25, 1.15), (-3.6, 1.20), (-2.6, 1.24), (-1.5, 1.20), (-.62, 1.155)], m['duct'], C))
    A_(lathe(f"core{i}", [(-2.4, .86), (-3.6, .92), (-4.5, .84), (-5.5, .66), (-5.9, .60), (-5.9, .57), (-5.0, .60)], m['hot'], C)); A_(lathe(f"plug{i}", [(-4.6, .40), (-5.5, .40), (-6.1, .24), (-6.55, .03)], m['hot'], C)); A_(lathe(f"bulk{i}", [(-1.62, 1.18), (-1.62, .05)], m['black'], C)); A_(lathe(f"bulk2{i}", [(-5.05, .60), (-5.05, .38)], m['burn'], C)); A_(lathe(f"bulk3{i}", [(-2.5, 1.22), (-2.5, .84)], m['black'], C))
    fan = empty(f"FAN{i}", C, E); fan.location = (-1.18, 0, 0); B = Batch(f"blades{i}", m['blade'], C, sharp=60)
    for q in range(38):
        a = 2 * math.pi * q / 38; V = []; nr = 7
        for j in range(nr):
            r = .33 + (1.145 - .33) * j / (nr - 1); tw = math.radians(28 + 34 * j / (nr - 1)); ch = .20 + .07 * math.sin(math.pi * j / (nr - 1))
            for u in (-.5, -.17, .17, .5): h = .012 * (1 - 4 * u * u) * 3; ax = -u * ch * math.cos(tw) + h * math.sin(tw); ta = u * ch * math.sin(tw) + h * math.cos(tw); b = a + ta / r; V.append((ax, r * math.sin(b), r * math.cos(b)))
        B.add(V, [(j * 4 + i_, j * 4 + i_ + 1, (j + 1) * 4 + i_ + 1, (j + 1) * 4 + i_) for j in range(nr - 1) for i_ in range(3)])
    B.done().parent = fan; sp = lathe(f"spin{i}", [(.62, .005), (.56, .09), (.38, .20), (.12, .30), (-.14, .345), (-.3, .345)], m['spin'], C); sp.parent = fan
    # pylon, from the cowl crown back to the wing's under surface
    zt = float(wz(y)); foil_loft(f"pylon{i}", [(cz + 1.05, cx - 1.15, 7.0, .55), (cz + 1.46, cx - 1.75, 6.9, .55), (zt - .12, cx - 3.9, 6.6, .6), (zt + .25, cx - 4.6, 5.8, .5)], m['white'], C, lambda s, x, h: (x, sd * y + h, s), lambda p: (0, 0)); return E
GROUND = -5.45                                           # tyres touch here
def gear(C, m, root):
    """Four main bogies and the nose leg, with doors; parent empty GEAR can be hidden or folded."""
    g = coll("GEAR", C); G_ = empty("GEAR", g, root); T = Batch("tyres", m['tyre'], g); H_ = Batch("hubs", m['strut'], g); S = Batch("struts", m['strut'], g); D = Batch("gdoors", m['white'], g); r = .63; z = GROUND + r
    for x, y, top in ((.6, 5.5, -2.2), (.6, -5.5, -2.2), (-2.7, 1.95, -3.2), (-2.7, -1.95, -3.2)):
        for dx in (-.74, .74):
            for dy in (-.56, .56): T.wheel((x + dx, y + dy, z), r, .46, 32); H_.tube((x + dx, y + dy - .20, z), (x + dx, y + dy + .20, z), .33, n=18); H_.tube((x + dx, y + dy - .24, z), (x + dx, y + dy + .24, z), .11, n=12)
            S.tube((x + dx, y - .5, z), (x + dx, y + .5, z), .10)
        S.tube((x - .8, y, z), (x + .8, y, z), .15, n=12); S.tube((x, y, z), (x, y, z + 1.3), .13, n=14); S.tube((x, y, z + 1.), (x, y, top), .21, n=14); S.tube((x, y, z + 1.6), (x + 1.7, y * .92, top), .08); S.tube((x, y, z + 1.6), (x, y - math.copysign(1.4, y), top), .08); S.path([(x - .16, y, z + 1.2), (x - .42, y, z + .75), (x - .16, y, z + .28)], .045); D.box((x, y + math.copysign(.95, y), z + 1.75), (2.1, .06, 1.3), Matrix.Rotation(math.copysign(.18, y), 3, 'X'))
    x = 24.4
    for dy in (-.46, .46): T.wheel((x, dy, z), r, .42, 32); H_.tube((x, dy - .18, z), (x, dy + .18, z), .32, n=18)
    S.tube((x, -.5, z), (x, .5, z), .09); S.tube((x, 0, z), (x + .15, 0, -2.6), .16, n=14); S.tube((x, 0, z + 1.1), (x - 1.5, 0, -2.8), .07); [D.box((x + .3, s * .85, -3.55), (2.6, .05, .95), Matrix.Rotation(s * .12, 3, 'X')) for s in (1, -1)]
    [b.done() for b in (T, H_, S, D)]; [setattr(o, 'parent', G_) for o in g.objects if o != G_]; return g
def landing_lights(C, root, e=2.2e4):
    """Lamps in the wing roots and on the nose leg, with visible bright lenses."""
    k = M("landing", (0, 0, 0), .5); k.set("Emission Color", (1, .93, .80, 1)); k.set("Emission Strength", 260.); B = Batch("lenses", k.m, C)
    for x, y, z in ((9.6, 3.9, -1.72), (9.6, -3.9, -1.72), (24.75, .28, -3.7), (24.75, -.28, -3.7)):
        B.ball((x, y, z), .15, 14, 8, (.4, 1, 1)); l = bpy.data.lights.new("land", 'SPOT'); l.energy = e; l.color = (1, .92, .78); l.spot_size = .5; l.spot_blend = .8; l.shadow_soft_size = .15; o = bpy.data.objects.new("land", l); C.objects.link(o); o.parent = root; o.location = (x + .4, y, z); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((-1, 0, .10)).to_track_quat('Z', 'Y')
    B.done().parent = root
def exhaust(C, E, i):
    """Flame tongue behind a core and light inside the intake; returns set(flame 0..1, glow 0..1, t)."""
    k = M(f"flame{i}", (0, 0, 0), 1., Specular_IOR_Level=0.); P = k.coord("Object"); mp = k.node("Mapping", {0: P}); mp.inputs["Scale"].default_value = (.35, 1.6, 1.6); n = k.noise(1.5, 5, mp.outputs[0], .6); s = k.node("SeparateXYZ", {0: P}); u = k.math('DIVIDE', k.math('MULTIPLY', s.outputs[0], -1.), 9.); fc = k.node("LayerWeight", {"Blend": .5}).outputs["Facing"]; v = k.node("Value"); a = k.math('MULTIPLY', k.math('SUBTRACT', 1., u), k.math('POWER', k.math('SUBTRACT', 1., fc), 1.6)); a = k.math('MULTIPLY', a, mapr(k, n, .34, .62)); a = k.math('MULTIPLY', a, v.outputs[0]); k.link(k.mix(u, (1, .62, .22, 1), (1, .16, .02, 1)), k.b.inputs["Emission Color"]); k.link(k.math('MULTIPLY', a, 26.), k.b.inputs["Emission Strength"]); k.link(k.math('MINIMUM', a, .9), k.b.inputs["Alpha"])
    o = lathe(f"flame{i}", [(0, .30), (-.8, .52), (-2.2, .66), (-4.2, .60), (-6.4, .40), (-8.2, .18), (-9., .02)], k.m, C, 40); o.parent = E; o.location = (-5.5, 0, 0); o.visible_shadow = False
    L = []
    for n_, x, c, sz in (("in", -.75, (.50, .62, 1), .5), ("out", -8.2, (1, .38, .08), .5)): l = bpy.data.lights.new(n_, 'POINT'); l.color = c; l.shadow_soft_size = sz; q = bpy.data.objects.new(n_, l); q.location = (x, 0, 0); C.objects.link(q); q.parent = E; L.append(l)
    def set_(flame, glow, t): f = .72 + .28 * math.sin(t * 23 + i * 2) * math.sin(t * 14.3 + i); v.outputs[0].default_value = max(flame, 0) * 2.1 * f; mp.inputs["Location"].default_value = (t * 9, i * 3.3, t * 1.2); L[0].energy = glow * 230 * (.7 + .3 * f); L[1].energy = max(flame, 0) * 2600 * f; o.hide_render = flame <= .01
    return set_
def build(C=None):
    C = C or coll("JUMBO"); root = empty("JUMBO_ROOT", C); m = {}
    P = lambda n, c, r=.3, me=0., **kw: M(n, c, r, me, **kw).m
    m['white'] = P("white", (.80, .80, .79), .28, 0, Coat_Weight=.5); m['chrome'] = P("chrome", (.83, .84, .86), .13, 1.); m['black'] = P("blk", (.012, .012, .014), .6); m['duct'] = P("duct", (.30, .31, .33), .4, .7); m['blade'] = P("blade", (.40, .41, .43), .27, 1.); m['tyre'] = P("tyre", (.02, .02, .02), .8); m['strut'] = P("strut", (.62, .63, .65), .3, .8)
    k = M("hot", (.30, .25, .21), .33, 1.); k.base(k.mix(k.noise(3.2, 5, k.coord("Object")), (.34, .28, .23), (.14, .12, .12))); m['hot'] = k.m
    k = M("burn", (.02, .01, .01), .7); v = k.node("Value"); v.name = "BURN"; v.outputs[0].default_value = 0.; k.set("Emission Color", (1, .34, .07, 1)); k.link(v.outputs[0], k.b.inputs["Emission Strength"]); m['burn'] = k.m
    k = M("nacelle", rough=.26, Coat_Weight=.5); k.base(k.tex(G + "nacelle.png", vec=k.coord("UV")).outputs[0]); m['nac'] = k.m
    k = M("spinner", (.03, .03, .035), .3); x = k.node("SeparateXYZ", {0: k.coord("Object")}); a = k.math('ARCTAN2', x.outputs[1], x.outputs[2]); r = k.math('SQRT', k.math('ADD', k.math('MULTIPLY', x.outputs[1], x.outputs[1]), k.math('MULTIPLY', x.outputs[2], x.outputs[2]))); w = k.math('FRACT', k.math('SUBTRACT', k.math('DIVIDE', a, 2 * math.pi), k.math('MULTIPLY', r, 3.0))); k.base(k.mix(k.math('MULTIPLY', k.math('LESS_THAN', w, .14), k.math('GREATER_THAN', r, .06)), (.03, .03, .035), (.9, .9, .9))); m['spin'] = k.m
    # fuselage: nose stations bunched so the glass sits on a round surface
    n = 144; xs = np.concatenate([np.linspace(-36.4, -30, 18)[:-1], np.linspace(-30, 4, 60)[:-1], np.linspace(4, 24, 46)[:-1], np.linspace(24, 31, 56)[:-1], 32.35 - 1.35 * np.linspace(1, 0, 22) ** 2]); a = np.linspace(0, 2 * np.pi, n, endpoint=False); X, A_ = np.meshgrid(xs, a, indexing='ij'); V = surf(X, A_).reshape(-1, 3); f = ring_faces(len(xs), n)
    e0 = tuple(range(n))[::-1]; e1 = tuple((len(xs) - 1) * n + i for i in range(n)); f += [e0, e1]
    mats = [paint_mat("body_R", "R"), paint_mat("body_L", "L")]; body = mesh("fuselage", V, f, mats, C, sharp=60); bm = bmesh.new(); bm.from_mesh(body.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(body.data); bm.free(); me = body.data
    cen = np.array([p.center for p in me.polygons]); mi = (cen[:, 1] > 0).astype(int); me.polygons.foreach_set("material_index", mi); uv = me.uv_layers.new(name="UV"); co = np.array([v.co for v in me.vertices]); li = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", li); lm = np.repeat(mi, [p.loop_total for p in me.polygons]); u = (co[li, 0] - U0) / (U1 - U0); u = np.where(lm == 1, 1 - u, u); uv.data.foreach_set("uv", np.stack([u, (co[li, 2] - V0) / (V1 - V0)], 1).ravel()); me.update()
    # flight-deck glass: three panes a side, each in a dark seal
    gl = M("deckglass", (.01, .012, .016), .06, 0., Coat_Weight=1.); v = gl.node("Value"); v.name = "DECK"; v.outputs[0].default_value = .14; gl.set("Emission Color", (1, .55, .22, 1)); gl.link(gl.math('MULTIPLY', v.outputs[0], gl.math('ADD', .15, gl.math('MULTIPLY', gl.noise(1.7, 2, gl.coord("Object")), .5))), gl.b.inputs["Emission Strength"]); m['deck'] = gl.m; g = Batch("deck_glass", gl.m, C); s_ = Batch("deck_seal", m['black'], C)
    for sd in (1, -1):
        for p0, p1, z0, z1, z2, z3 in ((1.6, 24, 3.33, 4.02, 3.36, 4.03), (26.6, 52, 3.36, 4.03, 3.45, 3.99), (55, 80, 3.47, 3.98, 3.56, 3.92)):
            q = lambda u, v, e=0., o=.034: skin(sd * math.radians(p0 - e * 1.1 + u * (p1 - p0 + 2.2 * e)), (z0 - e * .045) + (z1 - z0 + .09 * e) * v + u * ((z2 - z0) * (1 - v) + (z3 - z1) * v), o)
            patch(g, q); patch(s_, lambda u, v: q(u, v, 1., .016))
    g.done(); s_.done()
    # belly fairing, wings, tail
    w = Batch("fairing", M("belly", (.42, .44, .47), .35, .3).m, C); w.ball((1.6, 0, -2.42), 1., 48, 24, (12.5, 3.75, 1.62)); w.done()
    k = M("wingskin", rough=.36, metal=.35); uvn = k.coord("UV"); k.base(k.tex(G + "wing.png", vec=uvn, ext='EXTEND').outputs[0]); k.bump(k.tex(G + "wing_h.png", True, uvn, ext='EXTEND').outputs[0], .5, .012); m['wing'] = k.m; ya = np.array([s[0] for s in WING]); ST = []
    for y in sorted(set(np.round(np.concatenate([ya, np.linspace(1.2, 29.2, 26)]), 3))): ST.append((y, *[float(np.interp(y, ya, [s[j] for s in WING])) for j in (1, 2)], float(wz(y)) if y > 3 else -2.05, float(np.interp(y, ya, [s[4] for s in WING])), 1.8 - .13 * y))
    cn = Batch("canoes", m['white'], C); gt = Batch("lamps_r", None, C)
    for sd in (1, -1):
        wing("wing", ST, m['wing'], C, sd, naca(.125, .018, .45, 22))
        for y, l in ((5.6, 3.3), (9.3, 2.9), (14.6, 2.5), (18.4, 2.2)):
            te = wle(y) - float(np.interp(y, ya, [s[2] for s in WING])); cn.ball((te + 1.0, sd * y, float(wz(y)) - .34), 1., 18, 12, (l, .27, .40))
        foil_loft("tailplane", [(.6, -24.6, 9.6, 1.), (2., -25.8, 8.6, 1.), (6., -29.2, 5.9, .95), (10.4, -32.95, 2.9, .9), (11., -33.7, 2.2, .7)], m['white'], C, lambda s, x, h: (x, sd * s, 1.55 + .125 * s + h), lambda p: (0, 0))
    cn.done(); fm = []
    for sd in "RL": k = M("fin_" + sd, rough=.26, Coat_Weight=.6); k.base(k.tex(G + f"fin_{sd}.png", vec=k.coord("UV"), ext='EXTEND').outputs[0]); fm.append(k.m)
    fin = foil_loft("fin", [(2.6, -17.6, 14.6, .85), (3.4, -20.2, 12.4, .95), (4.2, -21.6, 11.4, 1.), (9., -26.0, 8.2, 1.), (13.6, -30.2, 5.1, 1.), (14.2, -31.0, 4.2, .7)], fm, C, lambda s, x, h: (x, h, s), lambda p: ((p[0] + 36) / 18, (p[2] - 2) / 13)); [setattr(p, 'material_index', int(p.center[1] > 0)) for p in fin.data.polygons]
    eng = [engine(1, 20.9, 1, C, m, root), engine(2, 11.9, 1, C, m, root), engine(3, 11.9, -1, C, m, root), engine(4, 20.9, -1, C, m, root)]
    # aerials, wipers, tail cone, lights
    b = Batch("bits", m['white'], C); [b.box((x, 0, z), (.55, .035, .42)) for x, z in ((9., 4.0), (-4, 3.42), (-15, 3.42))]; b.box((13., 0, -3.4), (.5, .04, .4)); b.done()
    def lamp(n, p, c, s, r=.10): q = M("lamp_" + n, (0, 0, 0), .5); q.set("Emission Color", (*c, 1)); q.set("Emission Strength", s); w = Batch("lamp_" + n, q.m, C); [w.ball(z, r, 10, 6) for z in p]; w.done()
    tip = wle(29.6) - .5; tz = float(wz(29.7)); lamp("red", [(tip, 29.85, tz)], (1, .03, .02), 60); lamp("green", [(tip, -29.85, tz)], (.02, 1, .25), 60); lamp("tail", [(-36.45, 0, 2.3)], (1, .95, .85), 40); lamp("beacon", [(2., 0, 3.35), (4., 0, -4.05)], (1, .04, .02), 30, .14)
    parent_all(C, root); bpy.data.materials["body_R"]; return root, C, m, eng
