"""The erupting volcano at night: ridged cone with lava streams, glowing crater, cauliflower ash column and thrown bombs. Metres, crater above the origin."""
from base import *
sys.path.insert(2, TOP + "/khaali_jet/blender")
_g = {}
def vnoise(x, y, seed):
    g = _g.setdefault(seed, np.random.default_rng(seed).random((256, 256))); xi = np.floor(x).astype(int); yi = np.floor(y).astype(int); fx = x - xi; fy = y - yi; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); q = lambda a, b: g[a % 256, b % 256]
    return (q(xi, yi) * (1 - fx) + q(xi + 1, yi) * fx) * (1 - fy) + (q(xi, yi + 1) * (1 - fx) + q(xi + 1, yi + 1) * fx) * fy
def fbm(x, y, sc, oc, seed, ridged=False):
    s = 0; a = 1; t = 0; x = np.asarray(x, float) / sc + 40; y = np.asarray(y, float) / sc + 40
    for o in range(oc): n = vnoise(x, y, seed + o); n = (1 - abs(2 * n - 1)) ** 1.6 if ridged else n; s = s + a * n; t += a; a *= .5; x = x * 2.03 + 7; y = y * 2.03 + 3
    return s / t
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
H = 2700.; RC = 260.                                     # summit height, crater radius
def cone(x, y):
    """height and lava amount"""
    r = np.hypot(x, y) + 1e-6; a = np.arctan2(y, x); wr = fbm(x, y, 900, 3, 11) - .5; q = r + 240 * wr * sm(200, 2500, r)
    z = H * np.exp(-np.maximum(q - RC, 0) / 2300) - 150 * sm(4000, 9000, r)
    # radial gullies deepen downhill; rounder ridges between
    u = a * 11 + 3.2 * (fbm(x, y, 1500, 3, 5) - .5) * sm(300, 3000, r); g = np.abs(np.sin(u)) ** .7; g2 = np.abs(np.sin(u * 2.7 + 1.3 + 2 * wr)) ** .8; dep = 190 * sm(RC, 1500, r) * (1 - .7 * sm(3500, 8000, r))
    z = z + dep * (g - .6) + .36 * dep * (g2 - .6) + (fbm(x, y, 420, 6, 21, True) - .45) * 150 * sm(RC, 900, r) + (fbm(x, y, 60, 4, 31) - .5) * 26
    cr = sm(RC * 1.02, RC * .55, r); rim = 60 * (fbm(np.cos(a) * 300, np.sin(a) * 300, 130, 3, 44) - .5) * np.exp(-((r - RC) / 160) ** 2); z = z + rim - 230 * cr
    # streams follow some of the gullies, thinning and breaking up on the way down
    k = np.round(u / np.pi); on = np.random.default_rng(8).random(64)[(k.astype(int)) % 64]; L = 900 + 3000 * np.random.default_rng(9).random(64)[(k.astype(int)) % 64]; d = np.abs(u - k * np.pi) * r / 11; wd = 22 + 34 * np.exp(-r / 900)
    lav = np.exp(-(d / wd) ** 2) * (on > .30) * sm(L, L * .55, r) * sm(RC * .8, RC * 1.05, r) * (.35 + .9 * fbm(x, y, 90, 3, 61)); return z, np.maximum(lav, 1.15 * sm(RC * .75, RC * .45, r) * (.55 + .6 * fbm(x, y, 70, 3, 63)))
def ground(C):
    # polar grid: fine at the summit, wide at the foot
    na = 1100; rr = np.concatenate([np.linspace(4, 420, 90)[:-1], 420 * (16000 / 420) ** np.linspace(0, 1, 300)]); a = np.linspace(0, 2 * np.pi, na, endpoint=False); R_, A_ = np.meshgrid(rr, a, indexing='ij'); X, Y = R_ * np.cos(A_), R_ * np.sin(A_); Z, L = cone(X, Y)
    k = M("lava_rock", (.03, .027, .026), .85); P = k.pos(); n = k.noise(.012, 8, P, .6); n2 = k.noise(.09, 5, P); k.base(k.mix(n, (.030, .030, .034), (.16, .145, .135))); k.bump(k.math('ADD', n2, k.math('MULTIPLY', n, 2.)), .8, 9.)
    l = k.node("Attribute", attribute_name="lava").outputs[2]; c = k.math('MULTIPLY', l, k.math('ADD', .45, k.math('MULTIPLY', k.noise(.05, 6, P, .65), 1.1))); col = k.ramp(c, [(0, (0, 0, 0)), (.18, (.10, .004, 0)), (.42, (.9, .10, .008)), (.75, (1, .33, .04)), (1., (1, .62, .20))]); k.link(col, k.b.inputs["Emission Color"]); v = k.node("Value"); v.name = "LAVA"; v.outputs[0].default_value = 9.; k.link(v.outputs[0], k.b.inputs["Emission Strength"])
    o = mesh("volcano", np.stack([X, Y, Z], -1).reshape(-1, 3), ring_faces(len(rr), na), k.m, C); at = o.data.attributes.new("lava", 'FLOAT', 'POINT'); at.data.foreach_set("value", L.ravel()); return o
def soft(k, a=.6, sc=.01):
    """Silhouettes dissolve like vapour instead of ending in a hard edge."""
    f = k.node("LayerWeight", {"Blend": .5}).outputs["Facing"]; n = k.noise(sc, 7, k.pos(), .68); k.link(mapr(k, k.math('ADD', f, k.math('MULTIPLY', k.math('SUBTRACT', n, .5), .7)), .99, a), k.b.inputs["Alpha"])
def puffs(t=0., seed=4, n=430, top=5200., wind=(.45, .12)):
    """centres and radii of the billows that make up the column"""
    g = np.random.default_rng(seed); h = g.random(n) ** 1.25; h = (h + t * .02) % 1.; z = H - 120 + h * top; w = 120 + 820 * h ** .85 + 1100 * sm(.72, 1., h); a = g.random(n) * 6.283; q = np.sqrt(g.random(n)); x = q * w * np.cos(a) + wind[0] * top * h ** 2.1; y = q * w * np.sin(a) + wind[1] * top * h ** 2.1; return np.stack([x, y, z], 1), (110 + 330 * h + 170 * sm(.7, 1, h)) * g.uniform(.62, 1.15, n)
def column(C, t=0., vox=25., name="ash", **kw):
    """Billows fused into one skin, then folded into ever smaller cauliflower lobes."""
    P, R = puffs(t, **kw); bm = bmesh.new()
    for p, r in zip(P, R): bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation(p))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); C.objects.link(o); m = o.modifiers.new("r", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m.use_smooth_shade = True
    dg = bpy.context.evaluated_depsgraph_get(); q = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); o.modifiers.clear(); o.data = q
    from mathutils import noise as N
    from scipy.spatial import cKDTree
    n = len(q.vertices); co = np.empty(n * 3, np.float32); q.vertices.foreach_get("co", co); co = co.reshape(-1, 3).astype(float)
    for sc, amp, sd in ((420., 120., 1), (190., 78., 2), (88., 42., 3), (42., 19., 4)):
        nr = np.empty(n * 3, np.float32); q.vertices.foreach_get("normal", nr); nr = nr.reshape(-1, 3); g = np.random.default_rng(sd); c = (co + (0, 0, -t * 40)) / sc; cell = np.floor(c).astype(int); d = np.full(n, 9.)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    k = cell + (dx, dy, dz); h = (k[:, 0] * 73856093 ^ k[:, 1] * 19349663 ^ k[:, 2] * 83492791 ^ sd * 7919) & 0x7fffffff; r = np.stack([(h * m_ % 1000003) / 1000003. for m_ in (16807, 48271, 69621)], 1); d = np.minimum(d, np.linalg.norm(k + r - c, axis=1))
        co = co + nr * (amp * (1 - 1.7 * np.clip(d, 0, 1) ** 1.6))[:, None]; q.vertices.foreach_set("co", co.astype(np.float32).ravel()); q.update()
    k = M("ash_" + name, (.10, .09, .088), 1., Specular_IOR_Level=0.); p = k.pos(); n1 = k.noise(.004, 7, p, .6); k.base(k.mix(n1, (.030, .028, .030), (.17, .15, .145))); k.bump(k.noise(.03, 6, p, .65), .7, 14.)
    s = k.node("SeparateXYZ", {0: p}); ht = mapr(k, s.outputs[2], H - 150, H + 1500); lw = k.node("LayerWeight", {"Blend": .35}).outputs["Facing"]; hot = k.math('MULTIPLY', k.math('POWER', k.math('SUBTRACT', 1., ht), 3.2), k.math('ADD', .12, k.math('MULTIPLY', mapr(k, n1, .42, .62), 1.2)))
    k.link(k.mix(ht, (1, .30, .045, 1), (.9, .06, .01, 1)), k.b.inputs["Emission Color"]); v = k.node("Value"); v.name = "UNDERGLOW"; v.outputs[0].default_value = 3.2; k.link(k.math('MULTIPLY', hot, v.outputs[0]), k.b.inputs["Emission Strength"]); soft(k, .62, .010); q.materials.clear(); q.materials.append(k.m); q.polygons.foreach_set("use_smooth", [True] * len(q.polygons)); return o
def fountain(C, t=0., n=900, seed=6, T=16.):
    """Incandescent bombs on ballistic arcs, drawn as short streaks."""
    g = np.random.default_rng(seed); k = M("bomb", (.02, .01, .01), .9); k.set("Emission Color", (1, .36, .06, 1)); k.set("Emission Strength", 22.); B = Batch("bombs", k.m, C)
    for i in range(n):
        a = g.random() * 6.283; v = g.uniform(60, 185); e = math.radians(g.uniform(58, 88)); q = (g.random() * T + t) % T; p = lambda u: Vector((40 * math.cos(a) + v * math.cos(e) * math.cos(a) * u, 40 * math.sin(a) + v * math.cos(e) * math.sin(a) * u, H - 90 + v * math.sin(e) * u - 4.9 * u * u)); b = p(q)
        if b.z < float(cone(np.array(b.x), np.array(b.y))[0]): continue
        r = g.uniform(1.2, 4.2); B.tube(p(max(q - .16, 0)), b, r * .3, r, 5)
    return B.done()
def glow(C):
    for n, p, e, s, c in (("crater", (0, 0, H + 260), 2.2e8, 180, (1, .30, .06)), ("throat", (0, 0, H + 900), 1.2e8, 260, (1, .22, .04))):
        l = bpy.data.lights.new(n, 'POINT'); l.energy = e; l.shadow_soft_size = s; l.color = c; o = bpy.data.objects.new(n, l); o.location = p; C.objects.link(o)
def bolt(C, a, b, seed, r=5., e=160., light=1.6e8, br=6):
    """One lightning stroke with side branches; the lamp lets it light the ash around it."""
    g = np.random.default_rng(seed); k = M("bolt", (0, 0, 0), 1.); k.set("Emission Color", (.62, .74, 1, 1)); k.set("Emission Strength", e); B = Batch("bolt", k.m, C); a, b = Vector(a), Vector(b)
    def run(p, q, r, n, dep):
        P = [p, q]
        while len(P) < n: P = [w for u, v_ in zip(P, P[1:]) for w in (u, (u + v_) / 2 + Vector(g.normal(0, 1, 3)) * (v_ - u).length * .115)] + [P[-1]]
        n = len(P) - 1; [B.tube(u, w, r * (1 - .6 * i / n), r * (1 - .6 * (i + 1) / n), 5) for i, (u, w) in enumerate(zip(P, P[1:]))]
        if dep:
            for _ in range(br if dep == 2 else 2): i = int(g.integers(1, n)); d = (q - p).normalized() + Vector(g.normal(0, .5, 3)); run(P[i], P[i] + d.normalized() * (q - p).length * g.uniform(.15, .42), r * .45, 16, dep - 1)
    run(a, b, r, 60, 2); o = B.done(); o.visible_shadow = False
    for u in (.2, .5, .8): l = bpy.data.lights.new("bolt", 'POINT'); l.energy = light / 3; l.color = (.55, .68, 1); l.shadow_soft_size = 40; q = bpy.data.objects.new("bolt_l", l); q.location = a.lerp(b, u); C.objects.link(q)
    return o
def build(t=0.): C = coll("VOLCANO"); ground(C); column(C, t); fountain(C, t); glow(C); return C
