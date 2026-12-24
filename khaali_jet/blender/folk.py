"""Villagers and spectators: the plane film's cast posed, dressed for winter and baked to plain meshes for instancing."""
from base import *
import actors
from actors import fwd, spine, run_dirs, Rig
from mathutils import Euler
CAST = ("OWNER", "GUNNER", "CREW1", "CREW2", "PILOT")
SHIRT = [(.55, .05, .04), (.05, .22, .42), (.70, .38, .05), (.08, .28, .14), (.36, .08, .30), (.60, .55, .46), (.30, .16, .08), (.62, .16, .30)]
def pose(kind, ph=0.):
    if kind == "run": D = run_dirs(ph, 1.)
    elif kind == "panic":                      # sprinting with arms thrown up
        D = run_dirs(ph, 1.); a = 12 * math.sin(6.28 * ph)
        for s, g in (("l", 1), ("r", -1)): D[f"upperarm_{s}"] = fwd(118 + a * g, 34, g); D[f"lowerarm_{s}"] = fwd(158 + a * g, 12, g); D[f"hand_{s}"] = fwd(165, 8, g)
    elif kind == "duck":                       # crouched, forearms over the head
        D = {}
        for s, g in (("l", 1), ("r", -1)): D[f"thigh_{s}"] = fwd(88 + 8 * g, 14, g); D[f"calf_{s}"] = fwd(-38 + 6 * g, 4, g); D[f"foot_{s}"] = fwd(66, 8, g); D[f"upperarm_{s}"] = fwd(108, 30, g); D[f"lowerarm_{s}"] = Vector((-.55 * g, .35, .75)); D[f"hand_{s}"] = Vector((-.7 * g, .5, .2))
        D.update(spine(52)); D["neck_01"] = fwd(180 - 70); D["head"] = fwd(180 - 62)
    elif kind == "point":
        D = {}
        for s, g in (("l", 1), ("r", -1)): D[f"thigh_{s}"] = fwd(5 * g, 6, g); D[f"calf_{s}"] = fwd(5 * g - 5, 3, g); D[f"upperarm_{s}"] = fwd(138, 16, g) if g < 0 else fwd(12, 14, g); D[f"lowerarm_{s}"] = fwd(142, 12, g) if g < 0 else fwd(50, 0, g); D[f"hand_{s}"] = fwd(142, 10, g) if g < 0 else fwd(60, 0, g)
        D.update(spine(-6)); D["neck_01"] = fwd(180 + 16); D["head"] = fwd(180 + 26)
    else:                                      # cheer
        D = {}
        for s, g in (("l", 1), ("r", -1)): D[f"thigh_{s}"] = fwd(4 * g, 7, g); D[f"calf_{s}"] = fwd(4 * g - 4, 3, g); D[f"upperarm_{s}"] = fwd(150, 26, g); D[f"lowerarm_{s}"] = fwd(172, 8, g); D[f"hand_{s}"] = fwd(174, 4, g)
        D.update(spine(-4)); D["neck_01"] = fwd(180 + 12); D["head"] = fwd(180 + 20)
    return D
def recolour(mat, c, tag):
    m = mat.copy(); m.name = f"{mat.name}_{tag}"; b = m.node_tree.nodes.get("Principled BSDF"); k = M.__new__(M); k.m = m; k.nt = m.node_tree; k.n = k.nt.nodes; k.b = b; i = b.inputs["Base Color"]
    if i.links:
        s = i.links[0].from_socket; z = k.node("SeparateXYZ", {0: k.coord("Object")}).outputs[2]; hs = k.node("RGBToBW", {0: s}).outputs[0]
        up = k.mix(1., (*c, 1), k.node("CombineColor", {0: k.math('MULTIPLY', hs, 4.), 1: k.math('MULTIPLY', hs, 4.), 2: k.math('MULTIPLY', hs, 4.)}).outputs[0], 'MULTIPLY'); k.link(up, i)
    return m
def build(C, kinds, n_col=8):
    """Returns {kind: [collections]}; every collection holds one joined, posed person facing -Y with feet at z=0."""
    P = actors.load_people(CAST); dg = bpy.context.evaluated_depsgraph_get; out = {}; wool = {}
    for k, (kind, phases) in enumerate(kinds.items()):
        out[kind] = []
        for h, ph in enumerate(phases):
            nm = CAST[(h + k) % len(CAST)]; r = Rig(nm); Q = r.solve(pose(kind, ph)); Pm, q = Q
            for n in r.order: r.o.pose.bones[n].rotation_quaternion = q[n]
            bpy.context.view_layer.update(); d = dg(); V = []; F = []; mats = []; mi = []; col = SHIRT[(h * 3 + k) % 8]; me_all = []
            for o in [o for o in bpy.data.objects if o.type == 'MESH' and (o.parent == r.o or o.name.startswith(nm + "_"))]:
                me = bpy.data.meshes.new_from_object(o.evaluated_get(d), depsgraph=d); me.transform(r.o.matrix_world.inverted() @ o.matrix_world); q_ = bpy.data.objects.new("b", me); C.objects.link(q_)
                if "_cloth" in (me.materials[0].name if me.materials else ""): me.materials[0] = recolour(me.materials[0], col, f"{kind}{h}")
                me_all.append(q_)
            B = Pm["head"]; c = B.translation + (B.to_3x3().col[1].normalized() * .115); up = B.to_3x3().col[1].normalized(); cc = SHIRT[(h * 5 + 2 * k + 1) % 8]
            if cc not in wool: w = M(f"wool{len(wool)}", cc, .95, Sheen_Weight=.4); w.bump(w.noise(160, 2, w.coord()), .5, .006); wool[cc] = w.m
            b = Batch("cap", wool[cc], C); b.ball((0, 0, 0), .118, 16, 9, (.96, 1.08, 1.0)); q_ = b.done(); R = Vector((0, 0, 1)).rotation_difference(up).to_matrix().to_4x4(); q_.data.transform(Matrix.Translation(c + up * .052) @ R @ Matrix.Diagonal((1, 1, .80, 1))); me_all.append(q_)
            nk = Pm["neck_01"].translation; b = Batch("scarf", wool[cc], C); b.path([nk + Vector((.085 * math.cos(t), .012 + .085 * math.sin(t), .015 + .01 * math.sin(2 * t))) for t in np.linspace(0, 6.283, 17)], .034, 7); me_all.append(b.done())
            with bpy.context.temp_override(active_object=me_all[0], selected_editable_objects=me_all, selected_objects=me_all, object=me_all[0]): bpy.ops.object.join()
            o = me_all[0]; zmin = min(v.co.z for v in o.data.vertices); o.data.transform(Matrix.Translation((0, 0, -zmin))); o.name = f"P_{kind}{h}"; C.objects.unlink(o); cl = bpy.data.collections.new(o.name); cl.objects.link(o); out[kind].append(cl)
    for o in list(P.all_objects): o.hide_render = True
    return out
