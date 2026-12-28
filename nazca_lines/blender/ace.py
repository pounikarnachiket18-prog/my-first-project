"""The biplane pilot: the bush pilot's body and acting, dressed in a leather flying helmet, goggles and a cream silk scarf.
usage: ace.py <mh_assets_dir>  -> nazca_lines/assets/gen/aviator.blend / .npz"""
import os, sys
NAZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC = os.path.dirname(NAZ) + "/amazon_anaconda/blender/aviator.py"; os.makedirs(NAZ + "/assets/gen", exist_ok=True); __file__ = SRC; s = open(SRC).read()
def sub(a, b): global s; assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
sub('GEN = H_ + "/assets/gen/"', f'GEN = "{NAZ}/assets/gen/"'); sub("def rig_(nm, V, F, thick): me", "def rig_(nm, V, F, thick): return; me")            # no cap
sub('m_wool(N_ + "_scarf", (.30, .245, .165), None)', 'silk()'); sub('if __name__ == "__main__":', '''def silk():
    k = M("P1_silk", (.80, .73, .58), .42, Sheen_Weight=.4); P = rest(k); k.bump(k.math('ADD', k.noise(34, 4, P, .55), k.math('MULTIPLY', k.noise(500, 2, P), .15)), .45, .004); return k.m
def headset(b, rig, C):
    ev = b.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; hi = b.vertex_groups["head"].index; hv = [v.co.copy() for v in ev.vertices if any(q.group == hi and q.weight > .8 for q in v.groups)]; zt = max(v.z for v in hv); up = [v for v in hv if v.z > zt - .13]; y0, y1 = min(v.y for v in up), max(v.y for v in up); xm = max(abs(v.x) for v in up); c = Vector((0, (y0 + y1) / 2 + .003, zt - .112)); rx, ry, rz = xm + .014, (y1 - y0) / 2 + .014, .129
    def rigid(o, bone="head"): me = o.data; mt = list(me.materials); q = add(o.name + "_r", me, mt, C, b, rig); q.data.shade_smooth(); q.vertex_groups[bone].add(range(len(me.vertices)), 1., 'REPLACE'); bpy.data.objects.remove(o); return q
    def pt(th, ph, k=1.):
        a = math.radians(ph); v = max(0., (ph - 90) / 60); r = (math.sin(a) if ph < 90 else 1 - .17 * v ** 1.7) * k; z = math.cos(a) if ph < 90 else -1.02 * v; return c + Vector((rx * r * math.sin(th), -ry * r * math.cos(th) * (1 if math.cos(th) > 0 else 1.0), rz * z * (k if z > 0 else 1)))
    def low(th): d = abs(math.degrees(math.atan2(math.sin(th), math.cos(th)))); return 66 + 84 * float(ss(50, 74, d)) - 10 * float(ss(120, 180, d))
    k = M("P1_leather", (.17, .070, .030), .42, Coat_Weight=.25, Coat_Roughness=.2); P = rest(k); n = k.noise(16, 5, P, .65); q = k.mix(mapr(k, n, .32, .7), (.205, .088, .038, 1), (.085, .034, .015, 1)); x = k.node("SeparateXYZ", {0: P}).outputs[0]; seam = k.math('LESS_THAN', k.math('ABSOLUTE', k.math('SUBTRACT', k.math('ABSOLUTE', x), .030)), .0011); q = k.mix(k.math('MULTIPLY', seam, .75), q, (.035, .014, .007, 1)); k.base(q); k.bump(k.math('ADD', k.math('MULTIPLY', k.noise(150, 4, P), .5), k.math('SUBTRACT', n, k.math('MULTIPLY', seam, .8))), .5, .003)
    nt, nr = 96, 30; T = np.linspace(0, 2 * math.pi, nt, endpoint=False); V = [pt(t, 1.5 + (low(t) - 1.5) * r / (nr - 1)) for r in range(nr) for t in T]; me = bpy.data.meshes.new("helm"); me.from_pydata([tuple(v) for v in V], [], [(r * nt + i, r * nt + (i + 1) % nt, (r + 1) * nt + (i + 1) % nt, (r + 1) * nt + i) for r in range(nr - 1) for i in range(nt)] + [tuple(range(nt))[::-1]]); o = add("P1_helmL", me, [k.m], C, b, rig); me.shade_smooth(); o.vertex_groups["head"].add(range(len(V)), 1., 'REPLACE'); m = o.modifiers.new("s", 'SOLIDIFY'); m.thickness = .004; m.offset = 1
    dk = M("P1_dark", (.045, .020, .010), .5).m; bs = M("P1_brass", (.60, .40, .16), .25, 1.).m; gl = M("P1_lens", (.030, .028, .022), .04, Coat_Weight=1.).m; fur = M("P1_fur", (.55, .42, .27), .95, Sheen_Weight=.6).m; E = Batch("P1_edge", dk, C); E.path([pt(t, low(t), 1.012) for t in list(T) + [T[0]]], .0042, 8)
    for g in (1, -1): a = pt(g * 1.50, 112, 1.03); E.ball(a, .034, 22, 14, (.42, .95, 1.15))
    chin = min(v.z for v in hv if v.y < y0 + .06); a, d = pt(1.02, 140, 1.0), pt(-1.02, 140, 1.0); E.path([a, Vector((a.x * .78, a.y - .012, chin + .012)), Vector((0, a.y - .022, chin - .006)), Vector((d.x * .78, d.y - .012, chin + .012)), d], .0050, 8)
    E.path([pt(t, 57 + 8 * (1 - math.cos(t)) / 2, 1.045) for t in np.linspace(0, 2 * math.pi, 73)], .0062, 8); rigid(E.done()); R_ = Batch("P1_rims", bs, C); L_ = Batch("P1_glass", gl, C); F_ = Batch("P1_cushion", dk, C)
    for g in (1, -1):
        o_ = pt(g * .36, 57, 1.10); nz = (o_ - pt(g * .36, 57, .5)).normalized(); xh = Vector((0, 0, 1)).cross(nz).normalized(); yh = nz.cross(xh); ring = lambda s_, d_: [o_ + xh * (.034 * s_ * math.cos(t)) + yh * (.026 * s_ * math.sin(t)) + nz * d_ for t in np.linspace(0, 2 * math.pi, 41)]; R_.path(ring(1, .010), .0032, 8); F_.path(ring(1.04, .001), .0075, 8); i = len(L_.v); q = ring(.98, .010)[:-1]; L_.add([o_ + nz * .0145] + q, [(0, 1 + j, 1 + (j + 1) % 40) for j in range(40)])
    R_.tube(pt(.10, 57, 1.17), pt(-.10, 57, 1.17), .0035, None, 8); [rigid(q.done()) for q in (R_, L_, F_)]
    for o in list(C.objects):
        if "short02" in o.name: bpy.data.objects.remove(o)
if __name__ == "__main__":''')
exec(compile(s, SRC, "exec"))
