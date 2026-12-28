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
    ey = next(o for o in C.objects if "high-poly" in o.name); ev = ey.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; ec = np.array([v.co for v in ev.vertices]); eyes = {g: Vector(ec[ec[:, 0] * g > 0].mean(0)) for g in (1, -1)}; fr = min(ec[:, 1]); R_ = Batch("P1_rims", bs, C); L_ = Batch("P1_glass", glass("P1_lens", (.80, .70, .52), .16), C); F_ = Batch("P1_cushion", dk, C)
    print("eyes", eyes, "front", fr, "head", c, rx, ry); out_ = {}
    for g in (1, -1):
        nz = Vector((g * .20, -1, 0)).normalized(); xh = Vector((0, 0, 1)).cross(nz).normalized(); yh = nz.cross(xh); o_ = Vector((g * .0345, fr - .016, eyes[g].z + .001)); el_ = lambda s_, d_, a: o_ + xh * (.0300 * s_ * math.cos(a)) + yh * (.0255 * s_ * math.sin(a)) + nz * d_; A_ = np.linspace(0, 2 * math.pi, 49)
        R_.path([el_(1, .004, a) for a in A_], .0030, 10); R_.path([el_(1.03, -.003, a) for a in A_], .0026, 8)
        rows = [[el_(q, d_, a) for a in A_[:-1]] for q, d_ in ((1.00, .000), (1.08, -.005), (1.14, -.012), (1.16, -.020), (1.10, -.030))]; F_.add([v for r in rows for v in r], [(r * 48 + j, r * 48 + (j + 1) % 48, (r + 1) * 48 + (j + 1) % 48, (r + 1) * 48 + j) for r in range(4) for j in range(48)])
        q = [el_(.98, .004, a) for a in A_[:-1]]; q2 = [el_(.55, .0085, a) for a in A_[:-1]]; L_.add(q + q2 + [el_(0, .010, 0)], [(j, (j + 1) % 48, 48 + (j + 1) % 48, 48 + j) for j in range(48)] + [(48 + j, 48 + (j + 1) % 48, 96) for j in range(48)]); side = 0 if xh.x * g > 0 else math.pi; out_[g] = el_(1.10, -.004, side); R_.ball(out_[g], .0060, 12, 8)
    R_.tube(out_[1] * 0 + Vector((.0075, fr - .013, eyes[1].z + .004)), Vector((-.0075, fr - .013, eyes[1].z + .004)), .0032, None, 10)
    z_ = eyes[1].z; phz = math.degrees(math.acos(max(-1, min(1, (z_ + .012 - c.z) / rz)))) if z_ + .012 > c.z else 90 + 60 * (c.z - z_ - .012) / (1.02 * rz)
    for h in (-.0065, 0, .0065): E.path([out_[1] + Vector((0, 0, h))] + [pt(t, phz, 1.035) + Vector((0, 0, h)) for t in np.linspace(1.30, 2 * math.pi - 1.30, 49)] + [out_[-1] + Vector((0, 0, h))], .0040, 8)
    rigid(E.done()); [rigid(q.done()) for q in (R_, L_, F_)]
    # a silk scarf wound twice round the neck and tucked into the collar
    nk = rig.data.bones["neck_01"].matrix_local.translation; bo = np.array([v.co for v in b.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices]); sl = bo[(np.abs(bo[:, 2] - nk.z - .035) < .012) & (np.abs(bo[:, 0]) < .09)]; cy = (sl[:, 1].min() + sl[:, 1].max()) / 2; ax_, ay_ = np.abs(sl[:, 0]).max(), (sl[:, 1].max() - sl[:, 1].min()) / 2; cy, ax_, ay_ = nk.y - .008, .064, .066; VV = []; FF = []; nu, nv = 128, 22
    for w_, (z0_, rr, hh_, tl, sd) in enumerate(((-.012, .020, .024, .010, 1.), (.016, .014, .018, -.008, 2.6))):
        i0 = len(VV)
        for u in range(nu):
            t = 2 * math.pi * u / nu; fr_ = max(0, math.cos(t)) ** 2; bx, by = (ax_ + .010) * math.sin(t), -(ay_ + .010) * math.cos(t); n_ = Vector((math.sin(t), -math.cos(t), 0))
            for v in range(nv): a = 2 * math.pi * v / nv; fold = 1 + .13 * math.sin(3 * a + 2.2 * math.sin(t + sd) + sd) + .07 * math.sin(5 * a - 3 * t + sd); VV.append(Vector((bx, cy + by, nk.z + z0_ + tl * math.sin(t + sd) - .016 * fr_)) + n_ * (rr * (1 + .25 * fr_) * fold * math.cos(a)) + Vector((0, 0, hh_ * fold * math.sin(a))))
        FF += [(i0 + u * nv + v, i0 + ((u + 1) % nu) * nv + v, i0 + ((u + 1) % nu) * nv + (v + 1) % nv, i0 + u * nv + (v + 1) % nv) for u in range(nu) for v in range(nv)]
    me = bpy.data.meshes.new("scarf2"); me.from_pydata([tuple(v) for v in VV], [], FF); o = add("P1_scarf2", me, [silk()], C, b, rig); me.shade_smooth(); o.vertex_groups["neck_01"].add(range(len(VV)), .75, 'REPLACE'); o.vertex_groups["spine_03"].add(range(len(VV)), .25, 'REPLACE'); bpy.data.objects.remove(bpy.data.objects["P1_scarf"])
    for o in list(C.objects):
        if "short02" in o.name: bpy.data.objects.remove(o)
if __name__ == "__main__":''')
P_ = os.path.dirname(os.path.dirname(os.path.dirname(SRC))) + "/khaali_jet/blender/pilot.py"; BADGE = '''    B_ = bpy.data.objects[N_ + "_rig"].data.bones; a_ = B_["upperarm_l"].matrix_local.translation; h_ = B_["hand_l"].matrix_local.translation; d_ = h_ - a_; d_.y = 0; d_.normalize()
    al = m('ADD', m('MULTIPLY', sub(x, a_.x), d_.x), m('MULTIPLY', sub(z, a_.z), d_.z)); ou = m('ADD', m('MULTIPLY', sub(x, a_.x), -d_.z), m('MULTIPLY', sub(z, a_.z), d_.x)); u_ = m('ADD', m('DIVIDE', sub(y, a_.y), .116), .5); v_ = m('SUBTRACT', .5, m('DIVIDE', sub(al, .070), .116)); cb = k.node("CombineXYZ", {0: u_, 1: v_}); t_ = k.tex("%s", vec=cb.outputs[0], ext='CLIP')
    bd = mul(t_.outputs[1], gt(x, 0.), gt(ou, 0.)); c = k.mix(bd, c, t_.outputs[0])
''' % (NAZ + "/textures/badge.png")
_find = __import__("importlib.util").util.spec_from_file_location; L_ = open(P_).read().split("\n"); i = next(n for n, l in enumerate(L_) if l.startswith("    al = sub(ax, xs")); assert L_[i + 1].startswith("    for o, q in T"); L_[i - 1:i + 2] = BADGE.rstrip("\n").split("\n")
class _Pilot(__import__("importlib.abc").abc.Loader, __import__("importlib.abc").abc.MetaPathFinder):          # the suit without its tricolour, with the badge on the left sleeve
    def find_spec(s, name, path, target=None): return __import__("importlib.util").util.spec_from_loader(name, s) if name == "pilot" else None
    def create_module(s, spec): return None
    def exec_module(s, mod): mod.__file__ = P_; exec(compile("\n".join(L_), P_, "exec"), mod.__dict__)
sys.meta_path.insert(0, _Pilot())
exec(compile(s, SRC, "exec"))
