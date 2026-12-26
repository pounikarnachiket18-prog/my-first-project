"""The mountain from sim/mountain.py as a mesh, with cooling lava, incandescent rock and thrown bombs."""
from night import *
from chain import CHAIN
def mountain(C, npz, lava=1.):
    Z = np.load(npz); h = Z['h'].astype(np.float32); lv = Z['lava']; wm = Z['warm']; L = float(Z['L']); n = h.shape[0]; c = np.linspace(-L / 2, L / 2, n, dtype=np.float32); X, Y = np.meshgrid(c, c, indexing='ij'); r = np.clip((np.hypot(X, Y) / (L / 2) - .66) / .32, 0, 1); h = h - 1250 * r * r * (3 - 2 * r); v = np.stack([X, Y, h], -1).reshape(-1, 3); i = np.arange(n * n, dtype=np.int32).reshape(n, n); f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("mountain"); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 4, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    for q, a in (("lava", lv), ("warm", wm)): me.attributes.new(q, 'FLOAT', 'POINT').data.foreach_set("value", a.astype(np.float32).ravel())
    me.update(calc_edges=True); o = bpy.data.objects.new("mountain", me); C.objects.link(o)
    k = M("basalt", (.03, .03, .03), .82); p = k.pos(); big = k.noise(.004, 6, p, .6); mid = k.noise(.03, 8, p, .7); fine = k.noise(.16, 6, p, .7); sp = k.node("SeparateXYZ", {0: k.node("NewGeometry").outputs["Normal"]}); flat = mapr(k, sp.outputs[2], .62, .90); c = k.mix(mid, (.012, .012, .013), (.060, .054, .050)); c = k.mix(k.math('MULTIPLY', flat, .75), c, k.mix(big, (.075, .072, .070), (.15, .14, .135))); w = k.node("Attribute", attribute_name="warm").outputs[2]; c = k.mix(k.math('MULTIPLY', w, .8), c, (.012, .010, .010)); k.base(c); k.bump(k.math('ADD', k.math('MULTIPLY', mid, 1.6), k.math('MULTIPLY', fine, .5)), 1., 16.)
    l = k.node("Attribute", attribute_name="lava").outputs[2]; crust = k.noise(.06, 7, p, .72); q = k.math('SUBTRACT', k.math('MULTIPLY', l, 1.55), k.math('MULTIPLY', mapr(k, crust, .36, .66), .75)); col = k.ramp(q, [(0, (0, 0, 0)), (.10, (.05, .002, 0)), (.32, (.55, .035, .002)), (.62, (1.0, .125, .006)), (1., (1, .27, .030))]); k.link(col, k.b.inputs["Emission Color"]); k.link(k.math('MULTIPLY', lava, k.math('ADD', .6, k.math('MULTIPLY', k.math('POWER', k.math('MAXIMUM', q, 0.), 1.8), 8.))), k.b.inputs["Emission Strength"]); k.haze(30000., .9, (.018, .030, .060)); me.materials.append(k.m)
    n = 260; c = np.linspace(-42000, 42000, n); X, Y = np.meshgrid(c, c, indexing='ij'); g = np.random.default_rng(3); z = 20 + sum(a * np.sin(X * p + s) * np.sin(Y * q + t) for a, p, q, s, t in zip((45, 35, 25, 18), g.uniform(.0006, .0030, 4), g.uniform(.0006, .0030, 4), g.uniform(0, 6, 4), g.uniform(0, 6, 4))); mesh('plain', np.stack([X, Y, z], -1).reshape(-1, 3).tolist(), [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)], k.m, C); return o
def bombs(C, t=0., n=1500, seed=6, T=15., shutter=.10):
    """Glowing rock on true ballistic arcs: bright small cores, many sizes, more of them low down."""
    g = np.random.default_rng(seed); Bs = []
    for i, (c, e) in enumerate((((1, .50, .12), 60.), ((1, .24, .03), 26.), ((1, .10, .01), 9.))): k = M(f"bomb{i}", (.02, .01, .01), .9); k.set("Emission Color", (*c, 1)); k.set("Emission Strength", e); Bs.append(Batch(f"bombs{i}", k.m, C))
    for i in range(n):
        a = g.normal(-.9, 1.5); v = 50 + 95 * g.random() ** 1.6; e = math.radians(g.uniform(50, 88)); q = (g.random() * T + t) % T; r = .7 + 2.6 * g.random() ** 4; ss = 110 * math.sqrt(g.random()); b0 = g.random() * 6.283; P = lambda u: Vector((ss * math.cos(b0) + v * math.cos(e) * math.cos(a) * u, ss * math.sin(b0) + v * math.cos(e) * math.sin(a) * u, 2620 + v * math.sin(e) * u - 4.9 * u * u)); b = P(q); R_ = math.hypot(b.x, b.y)
        if b.z < 2700 * math.exp(-max(R_ - 270, 0) / 2350) - (200 if R_ < 250 else 0): continue
        Bs[min(int(q / 4.2 + g.random() * .8), 2)].tube(P(max(q - shutter * 1.6, 0)), b, r * .35, r, 5)
    [B.done() for B in Bs]
def firelight(C, e=1.):
    for z, w, s in ((2820, 1.5e8, 150), (3150, 1.1e8, 260)): l = bpy.data.lights.new("fire", 'POINT'); l.energy = w * e; l.shadow_soft_size = s; l.color = (1, .27, .045); o = bpy.data.objects.new("fire", l); o.location = (0, 0, z); C.objects.link(o)
def chain(C, lit=True):
    """Eight more mountains share the first one's mesh, each turned and sized differently."""
    o = bpy.data.objects["mountain"]; bs = [b for b in C.objects if b.name.startswith("bombs")]
    for x, y, z, s, a, v in CHAIN[1:]:
        for q in [o] + bs: n = bpy.data.objects.new(q.name + "_i", q.data); n.location = (x, y, z); n.scale = (s, s, s); n.rotation_euler = (0, 0, a); C.objects.link(n)
        if not lit: continue
        l = bpy.data.lights.new("fire", 'POINT'); l.energy = 2e8 * s * s; l.shadow_soft_size = 250; l.color = (1, .27, .045); n = bpy.data.objects.new("fire", l); n.location = (x, y, z + 2950 * s); C.objects.link(n)
