"""The bush pilot: flying suit with harness, gloves, green aviation headset, and the camera he carries. One man, the same in every shot.
usage: aviator.py <mh_assets_dir> [preview.png]  -> assets/gen/aviator.blend / .npz  (vertex clips + camera matrix per pose)"""
import sys, os
_a = sys.argv[:]; H_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(H_) + "/khaali_jet/blender"); sys.path.insert(1, os.path.dirname(H_) + "/konkan_aviation/blender"); sys.argv = [_a[0], _a[1], "9"]
import cast, pilot
from pilot import *
from actors import Rig, curl, fwd
GEN = H_ + "/assets/gen/"; N_ = "P1"
B2 = lambda **k: {q.replace('_', f'-{s}-', 1).replace('_', '-'): v for s in ('left', 'right') for q, v in k.items()}
XP = ['mouth-open', 'mouth-depression', 'mouth-corner-puller', 'mouth-part-later', 'mouth-elevation', 'mouth-retraction'] + [f'{a}-{s}-{b}' for s in ('left', 'right') for a, b in (('eye', 'opened-up'), ('eye', 'closure'), ('eye', 'slit'), ('eyebrows', 'up'), ('eyebrows', 'inner-up'), ('eyebrows', 'down'))]
cast.FACE[0] = 'all'; cast.FACES['all'] = {t: 0. for t in XP if os.path.exists(cast.UNITS + t + ".target.gz")}
pilot.person = lambda *a: cast.person(a[0], 1, "middleage_caucasian_male", (.80, .60, .47), .46, .52, .58, *a[7:10], a[10], "short02", a[12] if len(a) > 12 else "shoes03", (.030, .018, .011))
ss = pilot.ss; S_ = lambda a: math.sin(2 * math.pi * a)
FC = dict(calm=B2(eyebrows_down=.10), keen={**B2(eyebrows_down=.35, eye_slit=.30)}, awe={'mouth-open': .16, **B2(eye_opened_up=.55, eyebrows_up=.65, eyebrows_inner_up=.25)}, shock={'mouth-open': .50, 'mouth-depression': .18, **B2(eye_opened_up=1., eyebrows_up=1., eyebrows_inner_up=.45)})
def mixf(a, b, u): return {k: FC[a].get(k, 0) * (1 - u) + FC[b].get(k, 0) * u for k in set(FC[a]) | set(FC[b])}
def headset(b, rig, C):
    ev = b.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; hi = b.vertex_groups["head"].index; hv = [v.co.copy() for v in ev.vertices if any(q.group == hi and q.weight > .8 for q in v.groups)]; zt = max(v.z for v in hv); up = [v for v in hv if v.z > zt - .13]; y0, y1 = min(v.y for v in up), max(v.y for v in up); xm = max(abs(v.x) for v in up); ez = zt - .125; zt += .018; ey = (y0 + y1) / 2 + .012
    gr = M("hs_green", (.050, .085, .055), .38, Coat_Weight=.3).m; bk = M("hs_black", (.012, .012, .013), .55).m; st = M("hs_steel", (.55, .55, .55), .3, 1.).m
    def rigid(o, bone="head"): me = o.data; mt = list(me.materials); q = add(o.name + "_r", me, mt, C, b, rig); q.vertex_groups[bone].add(range(len(me.vertices)), 1., 'REPLACE'); bpy.data.objects.remove(o); return q
    G, K, T = Batch("P1_cup", gr, C), Batch("P1_pad", bk, C), Batch("P1_band", st, C)
    for g in (1, -1): x = g * (xm + .004); K.ball((x + g * .006, ey, ez), .036, 24, 16, (.42, .82, 1.08)); G.ball((x + g * .023, ey, ez), .037, 24, 16, (.50, .80, 1.05)); T.tube((x + g * .030, ey, ez + .02), (x + g * .027, ey, ez + .062), .0032, None, 8)
    arc = [(math.sin(a) * (xm + .024), ey, ez + .045 + (zt - ez - .045 + .016) * math.cos(a)) for a in np.linspace(-1.5, 1.5, 33)]; [T.path([(x, y + d, z) for x, y, z in arc], .0024, 8) for d in (-.010, .010)]; K.path(arc[7:26], .0125, 10)
    mo = Vector((0, y0 - .004, zt - .208)); K.path([(xm + .035, ey - .012, ez - .022), (xm + .012, ey - .07, ez - .055), (.050, y0 + .012, mo.z + .006), (.018, mo.y - .012, mo.z)], .0030, 8); K.ball((.010, mo.y - .013, mo.z), .0115, 14, 10, (1.25, .85, .85)); [rigid(q.done()) for q in (G, K, T)]
def dress(b, rig, C):
    """Khaki cap under the headset, cotton scarf at the neck, two days of stubble."""
    ev = b.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; hi = b.vertex_groups["head"].index; hv = [v.co.copy() for v in ev.vertices if any(q.group == hi and q.weight > .8 for q in v.groups)]; zt = max(v.z for v in hv); up = [v for v in hv if v.z > zt - .12]; y0, y1 = min(v.y for v in up), max(v.y for v in up); xm = max(abs(v.x) for v in up); yc = (y0 + y1) / 2; rx, ry = xm + .017, (y1 - y0) / 2 + .018; z0 = zt - .068
    k = M("P1_cap", (.235, .175, .095), .9, Sheen_Weight=.25); P = rest(k); x, y, z = k.node("SeparateXYZ", {0: P}).outputs[:3]; m = k.math; an = m('ARCTAN2', x, m('SUBTRACT', y, yc)); se = m('LESS_THAN', m('ABSOLUTE', m('SUBTRACT', m('FRACT', m('ADD', m('MULTIPLY', an, 6 / 6.28318), .5)), .5)), .010); c = k.mix(mapr(k, k.noise(11, 5, P, .65), .35, .7, 0, .55), (.26, .195, .105, 1), (.155, .112, .060, 1)); c = k.mix(m('MULTIPLY', se, .6), c, (.07, .05, .03, 1)); k.base(c); k.bump(m('ADD', k.noise(420, 2, P), m('MULTIPLY', k.noise(20, 5, P), 1.4)), .5, .003)
    def rig_(nm, V, F, thick): me = bpy.data.meshes.new(nm); me.from_pydata([tuple(v) for v in V], [], F); o = add(N_ + "_" + nm, me, [k.m], C, b, rig); o.vertex_groups["head"].add(range(len(V)), 1., 'REPLACE'); q = o.modifiers.new("s", 'SOLIDIFY'); q.thickness = thick; return o
    n = 72; rows = [(-.012, 1.), (.010, 1.015), (.035, 1.0), (.055, .93), (.070, .78), (.079, .55), (.083, .28), (.084, .02)]; from scipy.interpolate import CubicSpline; cs = CubicSpline(range(len(rows)), rows); R_ = [cs(t) for t in np.linspace(0, 7, 24)]; V = [(rx * r * math.sin(a), yc - ry * r * math.cos(a), z0 + h + .018 * math.cos(a) * (1 - i / 23)) for i, (h, r) in enumerate(R_) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]; rig_("cap", V, [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(23) for i in range(n)], .003)
    V = [(rx * 1.0 * math.sin(u) * (1 + .02 * v), yc - ry * math.cos(u) - .058 * v * max(0, math.cos(u * 1.25)) ** .6, z0 - .012 + .018 * math.cos(u) - .012 * v ** 1.3 - .020 * v * (1 - math.cos(u))) for u in np.linspace(-1.22, 1.22, 41) for v in np.linspace(0, 1, 9)]; rig_("brim", V, [(i * 9 + j, i * 9 + j + 1, i * 9 + j + 10, i * 9 + j + 9) for i in range(40) for j in range(8)], .003)
    nk = rig.data.bones["neck_01"].matrix_local.translation; S = Shell(b, lambda co, w: co.z > nk.z - .055 and co.z < nk.z + .085 and w.get("head", 0) < .7 and abs(co.x) < .105 and bw(w, ARM) < .2, 2, 18); me = S.push(lambda co, w, v: .024 + .010 * math.sin(co.z * 140 + 3 * math.atan2(co.y, co.x)) + .014 * (float(fbm(co.x * 14 + 30, co.z * 16 + 30 + co.y * 9, 1., 3, 3)) - .5)); add(N_ + "_scarf", me, [m_wool(N_ + "_scarf", (.30, .245, .165), None)], C, b, rig)
    hb = rig.data.bones["head"].matrix_local.translation; zc = min(v.z for v in hv); hh = zt - zc; bo = b.data; kb = bo.shape_keys; B0 = np.array([q.co for q in kb.key_blocks[0].data]); co = B0 + sum(q.value * (np.array([p.co for p in q.data]) - B0) for q in kb.key_blocks[1:]); r = lambda a, bb, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (bb - a), 0, 1)); h = (co[:, 2] - zc) / hh; fy = (y1 - co[:, 1]) / (y1 - y0); jaw = r(.40, .30, h) * r(-.16, -.04, h) * r(.42, .58, fy) * (np.abs(co[:, 0]) < .12); up_ = np.exp(-((h - .315) / .035) ** 2) * (np.abs(co[:, 0]) < .034) * r(.85, .95, fy); lips = np.exp(-((h - .235) / .030) ** 2) * np.exp(-(co[:, 0] / .022) ** 4) * r(.9, .97, fy); st = np.clip(np.maximum(jaw, up_) * (1 - lips), 0, 1); bo.attributes.new("stub", 'FLOAT', 'POINT').data.foreach_set("value", st.astype(np.float32)); print("stub", st.sum(), len(st))
    mt = b.data.materials[0].node_tree; pb = mt.nodes["Principled BSDF"]; s = pb.inputs["Base Color"].links[0].from_socket; at = mt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "stub"; tc = mt.nodes.new("ShaderNodeTexCoord"); nz = mt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 700; mt.links.new(tc.outputs["Object"], nz.inputs[0]); mu = mt.nodes.new("ShaderNodeMath"); mu.operation = 'MULTIPLY'; mt.links.new(at.outputs[2], mu.inputs[0]); mt.links.new(nz.outputs[0], mu.inputs[1]); mx = mt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mt.links.new(mu.outputs[0], mx.inputs[0]); mt.links.new(s, mx.inputs[6]); mx.inputs[7].default_value = (.050, .034, .024, 1); mt.links.new(mx.outputs[2], pb.inputs["Base Color"])
def camera(C):
    """A well used SLR: black body, silver top plate, big lens. +y is where it looks."""
    e = bpy.data.objects.new("SLR", None); C.objects.link(e); bk = M("slr_black", (.014, .014, .015), .5); bk.bump(bk.noise(500, 2, bk.coord()), .35, .0008); sv = M("slr_silver", (.42, .42, .43), .32, 1.).m; gl = M("slr_glass", (.010, .012, .022), .03, Coat_Weight=1.).m; rd = M("slr_red", (.5, .02, .02), .4).m; B = Batch("slr_b", bk.m, C); B.box((0, 0, 0), (.142, .046, .072)); B.box((-.062, .012, -.002), (.022, .056, .070)); o1 = B.done(); q = o1.modifiers.new("b", 'BEVEL'); q.width = .006; q.segments = 3
    B = Batch("slr_t", sv, C); B.box((0, 0, .043), (.140, .044, .016)); B.box((0, .004, .060), (.044, .046, .030)); o2 = B.done(); q = o2.modifiers.new("b", 'BEVEL'); q.width = .005; q.segments = 3; B = Batch("slr_l", bk.m, C)
    for a, b_, r in ((.02, .055, .034), (.055, .085, .0365), (.085, .092, .034), (.092, .118, .0365), (.118, .124, .038)): B.tube((0, a, -.002), (0, b_, -.002), r, None, 40)
    B.box((0, .012, .083), (.040, .030, .020)); o3 = B.done(); B = Batch("slr_g", gl, C); B.ball((0, .117, -.002), .031, 32, 16, (1, .32, 1)); o4 = B.done(); B = Batch("slr_k", sv, C); B.tube((-.050, 0, .051), (-.050, 0, .060), .009, None, 20); B.tube((.050, 0, .051), (.050, 0, .058), .012, None, 24); o5 = B.done(); B = Batch("slr_r", rd, C); B.box((.022, .028, .062), (.008, .001, .004)); o6 = B.done(); fm = M("slr_flash", (.9, .9, .92), .2); fm.set("Emission Color", (1, 1, 1, 1)); fm.set("Emission Strength", 0.); B = Batch("slr_f", fm.m, C); B.box((0, .0285, .083), (.034, .002, .014)); o7 = B.done()
    for o in (o1, o2, o3, o4, o5, o6, o7): o.parent = e
    return e
def look(D, pre, az, down, lean=0., side=0., tw=0.):
    """turn to azimuth az (degrees, + = his left) and down; the neck and chest take part of it."""
    A_ = math.radians(az); d = lambda k: Vector((math.sin(A_) * math.sin(math.radians(k)), -math.cos(A_) * math.sin(math.radians(k)), math.cos(math.radians(k)))); s0 = fwd(180 - lean); s0.x += math.sin(math.radians(side)); [D.__setitem__(n, s0) for n in ("spine_01", "spine_02", "spine_03")]; [pre.__setitem__(n, math.radians(tw / 3)) for n in ("spine_01", "spine_02", "spine_03")]
    D["neck_01"] = (d(down * .5 - 6) + s0 * .3).normalized(); pre["neck_01"] = math.radians((az - tw) * .4); D["head"] = d(down - 3); pre["head"] = math.radians((az - tw) * .6)
class Man:
    def __init__(s):
        s.r = Rig(N_); s.C = bpy.data.collections[N_]; s.kb = bpy.data.objects[N_ + "_body"].data.shape_keys.key_blocks; e = next(o for o in s.C.objects if "high-poly" in o.name); ev = e.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; co = np.array([v.co for v in ev.vertices]); s.eye = s.r.R["head"].inverted() @ Vector(co.mean(0)); s.T = coll("TMPA"); s.base = None
    def pose(s, az=0, down=0, lean=-3, side=0, tw=0, face=None, hands=None, cam=None, grip=26, leg=0):
        """hands: {side: wrist point relative to the pelvis} ; cam: distance in front of the eyes, or a point (relative to the pelvis) plus direction."""
        D = {}; pre = {}; look(D, pre, az, down, lean, side, tw); r = s.r; pv = r.R["pelvis"].translation; out = Matrix.Identity(4)
        for q, g in (("l", 1), ("r", -1)): D[f"thigh_{q}"] = fwd(84, 9 + leg * g, g); D[f"calf_{q}"] = fwd(24, 2, g); D[f"foot_{q}"] = fwd(74, 6, g)
        P, Q = r.solve(D, pre); hd = P["head"]; q0 = hd.to_3x3() @ r.R["head"].to_3x3().inverted(); f = (q0 @ Vector((0, -1, 0))).normalized(); u = (q0 @ Vector((0, 0, 1))).normalized(); ey = hd @ s.eye; s.f = f
        if cam is not None:
            if isinstance(cam, tuple): p = pv + Vector(cam[0]); f = Vector(cam[1]).normalized(); u = Vector((0, 0, 1)); w = cam[2]
            else: w = 0; p = ey + f * cam - u * .010
            if w: p2 = ey + s.f * .070 - Vector((0, 0, .010)); p = p.lerp(p2, w); f = f.lerp(s.f, w).normalized()
            x = f.cross(u).normalized(); u = x.cross(f); out = Matrix((x, f, u)).transposed().to_4x4(); out.translation = p; T = {"r": p + x * .083 - f * .062 - u * .032, "l": p - x * .050 - f * .040 - u * .085}      # right hand on the grip and shutter, left under the lens
        else: T = {q: pv + Vector(v) for q, v in hands.items()}
        for q, g in (("l", 1), ("r", -1)):
            e = r.ik(P, q, T[q], Vector((g * .55, .25, -1)))[0]; a = P[f"upperarm_{q}"].translation; l1 = (r.R[f"lowerarm_{q}"].translation - r.R[f"upperarm_{q}"].translation).length; el = a + e * l1; D[f"upperarm_{q}"] = e; la = (T[q] - el).normalized(); D[f"lowerarm_{q}"] = la
            if cam is not None: h = (f * .75 + x * (-.45 if q == "r" else .30) + u * (.25 if q == "r" else .45)).normalized(); pl = -x if q == "r" else u
            else: h = (la + Vector((0, -.55, -.10))).normalized(); pl = Vector((0, 0, -1)) if q == "l" else Vector((.8, 0, -.3))
            D[f"hand_{q}"] = h; curl(P, r, q, grip if cam is None else (17 if q == "r" else 20), D, h, pl)
        P, Q = r.solve(D, pre)
        for n in r.order: r.o.pose.bones[n].rotation_mode = 'QUATERNION'; r.o.pose.bones[n].rotation_quaternion = Q[n]
        w = face or FC['calm']
        for k in s.kb:
            if k.name.startswith("xp_"): k.value = w.get(k.name[3:], 0.)
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); inv = r.o.matrix_world.inverted(); obs = []
        for o in [o for o in s.C.all_objects if o.type == 'MESH']: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); me.transform(inv @ o.matrix_world); q = bpy.data.objects.new("b", me); s.T.objects.link(q); q.data.shade_smooth(); obs.append(q)
        with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, selected_objects=obs, object=obs[0]): bpy.ops.object.join()
        o = obs[0]; o.data.transform(Matrix.Translation(-pv)); co = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", co); out.translation -= pv
        if s.base is None: s.base = o; o.name = "AVIATOR"
        else: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        return co, np.array(out)
STICK, THR, KNEE = (-.075, -.40, .185), (.20, -.42, .13), (-.14, -.33, .16)
def lerp3(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b))
def clips(m):
    A_ = {}; F0 = lambda p, d=0.: dict(l=lerp3(THR, (THR[0], THR[1] - .03, THR[2]), .5 + .5 * S_(p)), r=(STICK[0] + .006 * S_(2 * p), STICK[1] + .012 * S_(p + .2), STICK[2]))
    A_["fly"] = [m.pose(az=3 * S_(p), down=1 + 1.5 * S_(p + .3), side=.8 * S_(p), hands=F0(p), face=FC['calm']) for p in np.arange(12) / 12]
    A_["notice"] = [(lambda u, v: m.pose(az=4 + 50 * u, down=2 + 24 * u, lean=-3 + 3 * u, side=5 * u, tw=14 * u, hands=F0(.0), face=mixf('calm', 'keen', v) if v < 1 else mixf('keen', 'awe', ss(.62, .85, p))))(ss(.10, .48, p), min(1, ss(.2, .5, p) + (p > .5))) for p in np.linspace(0, 1, 26)]
    A_["raise"] = [(lambda u: m.pose(az=54 + 2 * S_(p), down=26, lean=0, side=5, tw=14 + 3 * u, cam=((.02, -.30, .10), (.45, -.85, -.25), u), face=mixf('awe', 'keen', u)))(ss(.12, .72, p)) for p in np.linspace(0, 1, 26)]
    A_["shoot"] = [m.pose(az=56 + 3 * S_(p), down=27 + 1.5 * S_(p + .3), lean=0, side=5 + .6 * S_(p), tw=17, cam=((.02, -.30, .10), (.45, -.85, -.25), 1.), face=FC['keen']) for p in np.arange(12) / 12]
    A_["shock"] = [(lambda u: m.pose(az=56 - 4 * u, down=27 - 15 * u, lean=0 - 6 * u, side=5 - 4 * u, tw=17 - 4 * u, cam=((.06, -.30, .20), (.50, -.80, -.30), 1 - u), face=mixf('keen', 'shock', ss(.15, .55, p))))(ss(.05, .50, p)) for p in np.linspace(0, 1, 26)]
    return A_
if __name__ == "__main__":
    t0 = time.time(); pilot.build(); C = bpy.data.collections[N_]
    for o in list(C.objects):
        if any(q in o.name for q in ("_helm", "_visor", "_hw", "_pack", "_rip")): bpy.data.objects.remove(o)
    b = bpy.data.objects[N_ + "_body"]; rig = bpy.data.objects[N_ + "_rig"]; dress(b, rig, C); headset(b, rig, C)
    for o in C.objects:
        if o.type == 'MESH' and "high-poly" in o.name:
            for mt in o.data.materials: n = mt.node_tree.nodes; pb = n["Principled BSDF"]; tx = next(q for q in n if q.type == 'TEX_IMAGE'); gt = n.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .9; mt.node_tree.links.new(tx.outputs[1], gt.inputs[0]); mt.node_tree.links.new(gt.outputs[0], pb.inputs["Alpha"])
    bpy.context.view_layer.update(); m = Man(); A_ = clips(m); print("baked", {k: len(v) for k, v in A_.items()}, round(time.time() - t0, 1), flush=True); V = coll("CAMX"); e = camera(V); bpy.ops.file.pack_all(); np.savez(GEN + "aviator.npz", **{k: np.array([q[0] for q in v]) for k, v in A_.items()}, **{k + "_cam": np.array([q[1] for q in v]) for k, v in A_.items()})
    keep = bpy.data.collections.new("AVIATOR"); keep.objects.link(m.base); [keep.objects.link(o) for o in V.objects]; bpy.data.libraries.write(GEN + "aviator.blend", {keep}, fake_user=True)
    if len(_a) > 2:
        C.hide_render = True; W = coll("SHOW"); V.hide_render = True; m.base.hide_render = True
        for i, (c, j, rz) in enumerate((("fly", 0, .5), ("shock", 25, 0.), ("notice", 25, 0.))):
            me = m.base.data.copy(); me.vertices.foreach_set("co", A_[c][j][0]); me.update(); o = bpy.data.objects.new("s", me); W.objects.link(o); o.location = (i * .62, 0, 0); o.rotation_euler.z = rz
        setup_render(1400, 700, 24, .4, cpu=4); sky(0, 1, 40, 150, 4.); look_cam((.62, -6, .72), (.62, 0, .56), 6.2); still(_a[2]); print("done", time.time() - t0)
