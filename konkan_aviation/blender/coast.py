"""Konkan coast seen from the air: terrain, town, creeks, bridge, trees, boats, sea, Sahyadri range."""
from kit import *
from airfield import instance, library, plain, palm_mesh, view
SEA = -40.; HZ = 14500.
MX0, MX1, MY0, MY1 = -1500, 9500, -6500, 3500

def mapuv(k): 
    p = k.pos(); m = k.node("Mapping", {0: p}); m.inputs["Location"].default_value = (-MX0 / (MX1 - MX0), -MY0 / (MY1 - MY0), 0); m.inputs["Scale"].default_value = (1 / (MX1 - MX0), 1 / (MY1 - MY0), 1); return p, m.outputs[0]

def land_mat():
    k = M("land", rough=.95); k.set("Specular IOR Level", .1); p, uv = mapuv(k); a = k.tex(GEN + "land_albedo.png", vec=uv, ext='EXTEND').outputs[0]
    n = k.noise(.03, 7, p, .65); n2 = k.noise(.25, 4, p, .7); a = k.mix(1., a, k.mix(n, (.55, .58, .55, 1), (1.5, 1.42, 1.4, 1)), 'MULTIPLY'); a = k.mix(1., a, k.mix(n2, (.6, .6, .6, 1), (1.4, 1.4, 1.4, 1)), 'MULTIPLY'); k.base(a); k.bump(k.math('ADD', n, k.math('MULTIPLY', n2, .3)), .5, 6.); return k.haze(HZ).m
def far_mat():
    k = M("farland", rough=1.); k.set("Specular IOR Level", 0.); p = k.pos(); n = k.noise(.0021, 9, p, .62); n2 = k.noise(.012, 6, p, .65); c = k.ramp(n, [(.3, (.030, .050, .016)), (.5, (.062, .080, .026)), (.62, (.12, .115, .045)), (.75, (.17, .10, .05))]); k.base(k.mix(1., c, k.mix(n2, (.5, .5, .5, 1), (1.5, 1.5, 1.5, 1)), 'MULTIPLY')); return k.haze(HZ).m
def sea_mat(name="sea", near=False):
    k = M(name, (.01, .09, .15), .12); p, uv = mapuv(k); w = k.tex(GEN + "water_map.png", True, uv, ext='EXTEND').outputs[0]; s = k.node("SeparateColor", {0: w})
    d = k.math('ADD', s.outputs[0], k.math('MULTIPLY', k.math('SUBTRACT', k.noise(.0016, 5, p), .5), .35)); cn = k.noise(.004, 5, k.scale(p, (1, .35, 1)))
    ps = k.node('SeparateXYZ', {0: p}); out_ = k.math('MAXIMUM', k.math('DIVIDE', k.math('SUBTRACT', -5900., ps.outputs[1]), 500., clamp=True), k.math('DIVIDE', k.math('SUBTRACT', ps.outputs[0], 9000.), 400., clamp=True), clamp=True); d = k.math('MAXIMUM', d, out_)
    c = k.ramp(d, [(0., (.12, .30, .27)), (.16, (.035, .22, .25)), (.45, (.007, .125, .19)), (.85, (.004, .072, .130)), (1., (.003, .058, .115))]); c = k.mix(1., c, k.mix(cn, (.72, .8, .85, 1), (1.3, 1.22, 1.15, 1)), 'MULTIPLY'); c = k.mix(1., c, k.mix(k.math('MULTIPLY', k.math('SUBTRACT', k.noise(.013, 7, k.scale(p, (1, .6, 1)), .68), .3), 2.4, clamp=True), (.52, .62, .70, 1), (1.55, 1.42, 1.32, 1)), 'MULTIPLY')
    if near:
        from choreo import ypos, SPLASH
        o_ = ypos(SPLASH + .3); vd = k.n.new("ShaderNodeVectorMath"); vd.operation = 'DISTANCE'; k.link(p, vd.inputs[0]); vd.inputs[1].default_value = (o_[0], o_[1], SEA); nf = k.math('SUBTRACT', 1.15, k.math('DIVIDE', vd.outputs[1], 215.), clamp=True); c = k.mix(k.math('MULTIPLY', nf, .75), c, (.0035, .036, .072, 1))
    fo = k.math('MULTIPLY', k.math('MULTIPLY', s.outputs[1], k.math('SUBTRACT', 1., out_)), k.math('GREATER_THAN', k.noise(.10, 5, p, .7), .47)); c = k.mix(fo, c, (.75, .80, .80, 1))
    if near: c = foam_nodes(k, p, c)
    k.base(c); dist = k.node("CameraData").outputs["View Distance"]; k.rough(k.math('ADD', .10, k.math('MULTIPLY', k.math('DIVIDE', dist, 2600.), .30), clamp=True)); k.set("IOR", 1.33); k.set("Specular IOR Level", .42)
    pt = p
    h = k.math('ADD', k.math('MULTIPLY', k.noise(.018, 5, k.scale(pt, (1, .55, 1)), .62), 3.2), k.math('MULTIPLY', k.noise(.12, 5, k.scale(pt, (1, .5, 1)), .6), .75))
    if near: h = k.math('ADD', k.math('MULTIPLY', h, k.math('SUBTRACT', 1., k.math('MULTIPLY', nf, .8))), k.math('MULTIPLY', k.noise(.9, 6, k.scale(pt, (1, .6, 1)), .62), .30))
    k.bump(h, .55, 1.); return k.haze(HZ * .9).m
def foam_nodes(k, p, c):
    """Impact foam ring: grows with the FOAM_R value, fades with FOAM_A; both keyed by the scene script."""
    from choreo import ypos, SPLASH
    o = ypos(SPLASH + .3); r = k.node("Value"); r.name = "FOAM_R"; r.outputs[0].default_value = 0.; a = k.node("Value"); a.name = "FOAM_A"; a.outputs[0].default_value = 0.
    q = k.n.new("ShaderNodeVectorMath"); q.operation = 'SUBTRACT'; k.link(p, q.inputs[0]); q.inputs[1].default_value = (o[0], o[1], 0); s = k.node("SeparateXYZ", {0: q.outputs[0]})
    # ellipse aligned with the wing
    x = s.outputs[0]; y = s.outputs[1]; wob = k.math('MULTIPLY', k.math('SUBTRACT', k.noise(.35, 5, p, .65), .5), 5.5)
    dd = k.math('ADD', k.math('SQRT', k.math('ADD', k.math('MULTIPLY', k.math('MULTIPLY', x, x), .62), k.math('MULTIPLY', y, y))), wob)
    inside = k.math('MULTIPLY', k.math('SUBTRACT', r.outputs[0], dd), .55, clamp=True)
    lace = k.node("TexVoronoi", {"Scale": 1.5, "Vector": k.scale(p, 1.)}, feature='DISTANCE_TO_EDGE').outputs[0]; lace2 = k.node("TexVoronoi", {"Scale": 4.2}, feature='DISTANCE_TO_EDGE'); k.link(p, lace2.inputs["Vector"]); nn = k.noise(1.1, 7, p, .72)
    web = k.math('ADD', k.math('MULTIPLY', k.math('SUBTRACT', .26, lace), 2.0, clamp=True), k.math('MULTIPLY', k.math('SUBTRACT', .16, lace2.outputs[0]), 2.6, clamp=True)); web = k.math('MULTIPLY', web, k.math('MULTIPLY', k.math('SUBTRACT', nn, .33), 3.4, clamp=True), clamp=True)
    core = k.math('MULTIPLY', k.math('SUBTRACT', k.math('MULTIPLY', r.outputs[0], .55), dd), .4, clamp=True); f = k.math('MULTIPLY', k.math('MULTIPLY', k.math('MAXIMUM', web, k.math('MULTIPLY', core, k.math('MULTIPLY', k.math('SUBTRACT', nn, .25), 2.6, clamp=True))), inside), a.outputs[0], clamp=True)
    c = k.mix(k.math('MULTIPLY', inside, k.math('MULTIPLY', a.outputs[0], .75)), c, (.02, .20, .20, 1)); return k.mix(f, c, (.80, .86, .86, 1))

def grid(name, xs, ys, Z, mat, C, drop=None):
    nx, ny = len(xs), len(ys); X, Y = np.meshgrid(xs, ys); V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1).astype(np.float32); i = np.arange((ny - 1) * (nx - 1)); r = i // (nx - 1); c = i % (nx - 1); a = r * nx + c; F = np.stack([a, a + 1, a + nx + 1, a + nx], 1)
    if drop is not None: F = F[~drop[r, c]]
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.materials.append(mat); o = bpy.data.objects.new(name, me); C.objects.link(o); return o

def houses(lib):
    """Konkan tiled houses and small-town RCC blocks, front to -Y, origin at ground."""
    k = M("tile", (.42, .13, .06), .8); oi = k.node("ObjectInfo"); w = k.math('SINE', k.math('MULTIPLY', k.node("SeparateXYZ", {0: k.coord()}).outputs[0], 14.), 0.); k.base(k.ramp(oi.outputs["Random"], [(0, (.30, .085, .042)), (.35, (.44, .135, .06)), (.6, (.36, .15, .085)), (.8, (.24, .10, .07)), (1, (.50, .20, .10))])); k.bump(w, .4, .05); tile = k.haze(HZ).m
    def wallm(nm, st): q = M(nm, rough=.85); r = q.node("ObjectInfo"); q.base(q.ramp(r.outputs["Random"], st)); return q.haze(HZ).m
    w1 = wallm("wall1", [(0, (.62, .55, .42)), (.3, (.70, .66, .58)), (.5, (.42, .52, .55)), (.7, (.62, .42, .26)), (1, (.72, .62, .30))]); w2 = wallm("wall2", [(0, (.72, .60, .42)), (.25, (.78, .70, .56)), (.5, (.62, .40, .26)), (.75, (.74, .62, .38)), (1, (.46, .56, .58))])
    dk = plain("hwin", (.05, .06, .065), .4); fl = plain("slab", (.42, .34, .27), .9); tin = plain("tin", (.45, .47, .48), .5)
    hc = coll("HOUSES", lib); bc = coll("BLOCKS", lib)
    def hip(b, w, d, z, r, o=.9): b.add([(-w / 2 - o, -d / 2 - o, z), (w / 2 + o, -d / 2 - o, z), (w / 2 + o, d / 2 + o, z), (-w / 2 - o, d / 2 + o, z), (-(w - d) / 2 - .3, 0, z + r), ((w - d) / 2 + .3, 0, z + r)], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (3, 2, 1, 0)])
    for i, (w, d, h) in enumerate(((11, 7.5, 3.4), (14, 8, 3.6), (9, 7, 5.8), (12, 9, 3.4))):
        c = coll(f"h{i}", hc); b = Batch(f"h{i}w", w1, c, False); b.box((0, 0, h / 2), (w, d, h)); b.done(); b = Batch(f"h{i}r", tile, c, False); hip(b, w, d, h, d * .38)
        if i in (0, 1, 3): b.add([(-w / 2 - .5, -d / 2 - 3.2, 2.5), (w / 2 + .5, -d / 2 - 3.2, 2.5), (w / 2 + .5, -d / 2, h - .3), (-w / 2 - .5, -d / 2, h - .3)], [(0, 1, 2, 3)])
        if i == 1: b.add([(q[0] * .5 + 5.5, q[1] * .9 + 6, q[2]) for q in [(-9, -5, 3.2), (9, -5, 3.2), (9, 5, 3.2), (-9, 5, 3.2), (-9, 0, 5.6), (9, 0, 5.6)]], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])
        b.done(); b = Batch(f"h{i}g", dk, c, False); [b.box((x, -d / 2 - .02, h * .5), (1.1, .1, 1.3)) for x in np.linspace(-w / 2 + 1.5, w / 2 - 1.5, 4)]; [b.box((s * (w / 2 + .02), 0, h * .5), (.1, 1.4, 1.3)) for s in (1, -1)]; b.done()
    rr = np.random.default_rng(2)
    for i, (w, d, f) in enumerate(((13, 11, 3), (15, 12, 2), (12, 12, 4), (16, 11, 3), (12, 10, 2), (14, 12, 3))):
        c = coll(f"b{i}", bc); h = f * 3.2; b = Batch(f"b{i}w", w2, c, False); b.box((0, 0, h / 2), (w, d, h)); [b.box((s * w / 2, 0, h + .45), (.25, d, .9)) for s in (1, -1)]; [b.box((0, s * d / 2, h + .45), (w, .25, .9)) for s in (1, -1)]; b.box((w * .22, d * .2, h + 1.3), (3.6, 3.2, 2.6)); b.done()
        b = Batch(f"b{i}f", fl, c, False); b.box((0, 0, h + .04), (w - .3, d - .3, .1)); [b.box((0, -d / 2 - .5, 3.2 * q), (w * .9, 1.1, .15)) for q in range(1, f)]; b.done(); b = Batch(f"b{i}g", dk, c, False)
        for q in range(f):
            for x in np.linspace(-w / 2 + 1.6, w / 2 - 1.6, 4): b.box((x, -d / 2, 1.7 + q * 3.2), (1.5, .12, 1.4)); b.box((x, d / 2, 1.7 + q * 3.2), (1.5, .12, 1.4))
            for y in np.linspace(-d / 2 + 2, d / 2 - 2, 3): b.box((w / 2, y, 1.7 + q * 3.2), (.12, 1.4, 1.4)); b.box((-w / 2, y, 1.7 + q * 3.2), (.12, 1.4, 1.4))
        b.done()
        if i in (0, 2, 3, 4): b = Batch(f"b{i}t", tile, c, False); hip(b, w, d, h + .9, 3.0, .7); b.done()
        else: b = Batch(f"b{i}k", dk if i == 1 else tin, c); b.tube((-w * .25, d * .2, h), (-w * .25, d * .2, h + 1.6), .8, n=12); b.done()
    return hc, bc

def trees(lib):
    tc = coll("FTREES", lib); g = np.random.default_rng(6); k = M("canopy", rough=.9); oi = k.node("ObjectInfo"); p = k.pos(); n = k.noise(.55, 4, p, .7); c = k.ramp(oi.outputs["Random"], [(0, (.022, .042, .012)), (.4, (.036, .064, .017)), (.75, (.055, .085, .022)), (1, (.095, .110, .030))]); k.base(k.mix(1., c, k.mix(n, (.45, .5, .45, 1), (1.6, 1.55, 1.5, 1)), 'MULTIPLY')); k.set("Specular IOR Level", .15); m = k.haze(HZ).m
    for i in range(6):
        b = Batch(f"ft{i}", m, tc); H = g.uniform(8, 13); R = g.uniform(3.6, 5.8)
        for j in range(5): a = j * 1.4 + g.uniform(0, .5); q = R * (.45 if j else 0); b.ball((q * math.cos(a), q * math.sin(a), H * (.62 if j else .74)), R * g.uniform(.52, .68), 8, 5, (1, 1, .82))
        b.tube((0, 0, 0), (0, 0, H * .5), .3, n=4); b.v = [(x + g.normal() * .28, y + g.normal() * .28, z + g.normal() * .25) for x, y, z in b.v]; b.done()
    return tc

def bridge(C, a, b, z=SEA + 13):
    c = coll("BRIDGE", C); con = M("bridgecon", (.42, .40, .36), .9); con = con.haze(HZ).m; rd = plain("bridgeroad", (.08, .08, .08), .9); A = Vector((*a, z)); B = Vector((*b, z)); d = B - A; L = d.length; u = d / L; v = Vector((-u.y, u.x, 0)); ang = math.atan2(u.y, u.x); R = Matrix.Rotation(ang, 3, 'Z'); q = Batch("br", con, c, False); q.box((A + B) / 2, (L, 11, .9), R); [q.box((A + B) / 2 + v * s * 5.4 + Vector((0, 0, 1)), (L, .25, 1.1), R) for s in (1, -1)]; n = int(L / 38)
    for i in range(n + 1): p = A + u * L * i / n; q.box(p - Vector((0, 0, 8)), (2.2, 7, 16), R); q.box(p - Vector((0, 0, 1.4)), (3.2, 10, 1.6), R)
    for i in range(n):   # bowstring arches over the middle spans
        if n // 2 - 2 <= i <= n // 2 + 1:
            for s in (1, -1):
                pts = [A + u * L * (i + t) / n + v * s * 5.6 + Vector((0, 0, 8.5 * math.sin(math.pi * t) + .3)) for t in np.linspace(0, 1, 11)]; q.path(pts, .55, 6); [q.tube(w, (w.x, w.y, z), .14, n=4) for w in pts[1:-1]]
    q.done(); q = Batch("brr", rd, c, False); q.box((A + B) / 2 + Vector((0, 0, .5)), (L, 9.6, .1), R); q.done()

def boats(lib):
    bc = coll("BOATS", lib)
    for i, col in enumerate(((.05, .20, .42), (.55, .10, .05), (.70, .45, .06))):
        c = coll(f"boat{i}", bc); L, W = 12, 3.4; xs = np.linspace(-L / 2, L / 2, 13); V = []
        for x in xs: t = (x + L / 2) / L; w = W / 2 * (1 - max(0, t - .45) ** 2 * 3.2) * (.82 + .18 * min(1, t * 4)); w = max(w, .05); z = .9 + 1.3 * max(0, t - .4) ** 2 * 3; V += [(x, -w, z), (x, -w * .7, .1), (x, 0, -.3), (x, w * .7, .1), (x, w, z)]
        h = M(f"hull{i}", col, .5).haze(HZ).m; dk = M(f"deck{i}", (.45, .32, .18), .8).haze(HZ).m; wh = M(f"cab{i}", (.75, .74, .68), .6).haze(HZ).m
        mesh(f"b{i}h", V, [(j * 5 + a, j * 5 + a + 1, (j + 1) * 5 + a + 1, (j + 1) * 5 + a) for j in range(12) for a in range(4)] + [(0, 1, 2, 3, 4)], h, c); mesh(f"b{i}d", [(V[j * 5][0], V[j * 5 + s][1] * .95, V[j * 5][2] - .3) for j in range(13) for s in (0, 4)], [(j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2) for j in range(12)], dk, c); b = Batch(f"b{i}c", wh, c, False); b.box((-3, 0, 1.9), (2.6, 2.1, 1.9)); b.box((-3, 0, 2.95), (3.2, 2.6, .15)); b.tube((1, 0, .6), (1, 0, 5.5), .08); b.tube((1, 0, 5.2), (-3, 0, 3.2), .03, n=4); b.done()
    return bc

def build(detail=True, patch=False):
    C = coll("COAST"); lib = bpy.data.collections.get("LIB") or library(); g = np.load(GEN + "geo.npz"); h = g["h"].copy(); hx = g["hx"]; hy = g["hy"]
    X, Y = np.meshgrid(hx, hy); af = np.clip(1.25 - np.maximum(np.abs(X - 90) / 420, np.abs(Y - 30) / 330), 0, .25) > .2; h[af] -= .6
    grid("land", hx, hy, h, land_mat(), C)
    # coarse outer country and the Sahyadri wall to the east
    r = np.random.default_rng(12); fx = np.linspace(-1600, 62000, 260); fy = np.linspace(-46000, 46000, 300); FX, FY = np.meshgrid(fx, fy)
    from scipy.ndimage import map_coordinates
    def nz(cell, s): q = np.random.default_rng(s); gh = q.standard_normal((int(92000 / cell) + 4, int(64000 / cell) + 4)); return map_coordinates(gh, [(FY + 46000) / cell + 1, (FX + 1600) / cell + 1], order=3)
    f = nz(9000, 1) + .5 * nz(4200, 2) + .3 * nz(1900, 3); ridge = np.clip((FX - 17000 - 2600 * nz(12000, 5)) / 9000, 0, 1); ridge = ridge * ridge * (3 - 2 * ridge); H = -14 + 26 * np.clip(f, -1, 2.5) + ridge * (560 + 190 * nz(6000, 7) + 130 * np.abs(nz(2600, 8)) + 60 * nz(900, 9)) + np.clip((FX - 9000) / 9000, 0, 1) * 70 * np.abs(nz(2500, 11))
    coastx = 8200 + 1500 * np.sin(FY / 5200.) + 900 * nz(3800, 14) + np.clip((-6200 - FY) / 5000, 0, 1) * 27000; H = np.where((FY < -5600) & (FX < coastx), SEA - 40, H); H = np.where((FY >= 3300) & (FX < -900 + 500 * nz(3000, 15)), SEA - 40, H); inner = (FX > MX0 + 60) & (FX < MX1 - 120) & (FY > MY0 + 60) & (FY < MY1 - 120); H = np.where(inner, SEA - 60, H)
    grid("far", fx, fy, H, far_mat(), C)
    # sea
    from choreo import ypos, SPLASH
    o = ypos(SPLASH + .3); sm = sea_mat(); W = 70000.; q = 250.
    if patch: ex = [-W, o[0] - q, o[0] + q, W]; ey = [-W, o[1] - q, o[1] + q, W]; mesh("seaplane", [(x, y, SEA) for y in ey for x in ex], [(j * 4 + i, j * 4 + i + 1, (j + 1) * 4 + i + 1, (j + 1) * 4 + i) for j in range(3) for i in range(3) if not (i == 1 and j == 1)], sm, C, smooth=False)
    else: mesh("seaplane", [(-W, -W, SEA), (W, -W, SEA), (W, W, SEA), (-W, W, SEA)], [(0, 1, 2, 3)], sm, C, smooth=False)
    if patch:      # sloping skirt closes the gap where a wave trough meets the inner edge of the flat sea
        c4 = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; mesh("seaskirt", [(o[0] + x * q, o[1] + y * q, SEA) for x, y in c4] + [(o[0] + x * (q - 14), o[1] + y * (q - 14), SEA - 2.6) for x, y in c4], [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], sm, C, smooth=False)
    if patch: ocean(C, o)
    if detail:
        hc, bc = houses(lib); H_ = g["house"]; B_ = g["block"]; T_ = g["tree"]; P_ = g["palm"]; rr = np.random.default_rng(1); n = len(H_); instance("ihouse", H_[:, :3] - [0, 0, .2], rr.uniform(.85, 1.2, n), H_[:, 3], hc, C, rr.integers(0, 4, n)); n = len(B_); instance("iblock", B_[:, :3] - [0, 0, .2], rr.uniform(.85, 1.1, n), B_[:, 3], bc, C, rr.integers(0, 6, n))
        tc = trees(lib); n = len(T_); instance("itree", T_ - [0, 0, .5], rr.uniform(.6, 1.25, n), rr.uniform(0, 6.28, n), tc, C, rr.integers(0, 6, n)); pc = coll("FPALMS", lib); [palm_mesh(f"fp{i}", pc, 50 + i, .5) for i in range(4)]; n = len(P_); instance("ipalm", P_, rr.uniform(.7, 1.2, n), rr.uniform(0, 6.28, n), pc, C, rr.integers(0, 4, n))
        bb = boats(lib); D = g["boat"]; n = len(D); instance("iboat", np.c_[D, np.full(n, SEA + .1)], np.full(n, 1.15), rr.uniform(0, 6.28, n), bb, C, rr.integers(0, 3, n)); bridge(C, (3090, -1095), (3640, -1180))
    return C

def ocean(C, o):
    """Displaced sea around the ditching point: tileable Ocean modifier, 2x2 tiles of 256 m."""
    me = bpy.data.meshes.new("seapatch"); ob = bpy.data.objects.new("seapatch", me); C.objects.link(ob); m = ob.modifiers.new("oc", 'OCEAN'); m.geometry_mode = 'GENERATE'; m.repeat_x = 2; m.repeat_y = 2; m.spatial_size = 256; m.size = 1.; m.resolution = 15; m.viewport_resolution = 15; m.wave_scale = .85; m.wind_velocity = 7.5; m.wave_alignment = .35; m.choppiness = 1.05; m.wave_scale_min = .3; m.random_seed = 4; m.depth = 200
    m.time = 0; m.keyframe_insert("time", frame=0); m.time = 60; m.keyframe_insert("time", frame=1800)
    for fc in fcurves(ob): 
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    bpy.context.view_layer.update(); ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); co = np.empty(len(ev.vertices) * 3, np.float32); ev.vertices.foreach_get("co", co); co = co.reshape(-1, 3); lo, hi = co.min(0), co.max(0); print("OCEAN", lo, hi)
    ob.location = (o[0] - (lo[0] + hi[0]) / 2, o[1] - (lo[1] + hi[1]) / 2, SEA); k = sea_mat("sea_near", True); me.materials.append(k); return ob
def fcurves(ob):
    a = ob.animation_data.action
    try: return list(a.fcurves)
    except AttributeError: return [f for l in a.layers for s in l.strips for b in s.channelbags for f in b.fcurves]
if __name__ == "__main__":
    import sys, time
    reset(); t0 = time.time(); build(patch=True); print("built", time.time() - t0); setup_render(360, 640, 10); sky(0., 1., 46, 215)
    for i, t in enumerate((8., 11., 12.3, 13.5, 16., 29, 37.6, 40.5)): view(t); bpy.context.scene.frame_set(int(t * 30)); t0 = time.time(); still(f"{sys.argv[-1]}/c{i}.png"); print(t, time.time() - t0)
