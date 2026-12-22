"""Assembles the film. usage: scene.py <mode> <outdir> [args]
  frames W H SPP list|a:b[:step]   render frames (existing files are skipped, so a run can be resumed)"""
from kit import *
import sys, time, os
import choreo as ch, yellow, others, airfield, coast, actors
from choreo import FPS, N, SEA
FOVR = 2 * math.pi

def mat4(p, R): m = Matrix([list(map(float, r)) for r in R]).to_4x4(); m.translation = Vector(p); return m
def linear(o):
    ads = [o.animation_data] if getattr(o, "animation_data", None) else []
    for a in ads:
        for fc in coast.fcurves(o):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def key_path(o, fn, f0, f1):
    o.rotation_mode = 'QUATERNION'; last = None
    for f in range(max(f0, 0), min(f1, N + 1) + 1):
        m = mat4(*fn(f / FPS)); q = m.to_quaternion()
        if last and q.dot(last) < 0: q = -q
        last = q; o.location = m.translation; o.rotation_quaternion = q; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
    linear(o)
def visible(objs, on, f0, f1):
    a, b = int(on[0] * FPS), int(on[1] * FPS)
    for o in objs:
        for f, h in ((0, a > 0), (a, False), (b + 1, True)): o.hide_render = h; o.keyframe_insert("hide_render", frame=f)
        for fc in coast.fcurves(o):
            if fc.data_path == "hide_render":
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def spin(pr, rate, stop=None):
    """Blur disc turns slowly so the smear shimmers; stop = time the engine quits."""
    pr.rotation_euler = (0, 0, 0); pr.keyframe_insert("rotation_euler", frame=0); e = int((stop or 42) * FPS); pr.rotation_euler = (rate * e / FPS, 0, 0); pr.keyframe_insert("rotation_euler", frame=e); linear(pr)
def shown(o, times):
    for t, on in times: o.hide_render = not on; o.keyframe_insert("hide_render", frame=int(t * FPS))
    for fc in coast.fcurves(o):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# ------------------------------------------------------------------ ballistic particles (closed-form, geometry nodes)
def particles(name, C, pos, vel, born, size, mat, life=9., drag=.6, g=9.81, floor=None, seg=1, parent=None, grow=0., stretch=1.):
    n = len(pos); me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in pos], [], [])
    a = me.attributes.new("vel", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", np.asarray(vel, np.float32).ravel())
    for nm, v in (("born", born), ("size", size), ("life", np.broadcast_to(life, n))): a = me.attributes.new(nm, 'FLOAT', 'POINT'); a.data.foreach_set("value", np.asarray(v, np.float32).copy())
    o = bpy.data.objects.new(name, me); C.objects.link(o); 
    if parent: o.parent = parent
    G = bpy.data.node_groups.new(name, 'GeometryNodeTree'); G.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); G.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry'); Nn = G.nodes; L = G.links
    def mk(t, ins=(), **kw):
        q = Nn.new(t); [setattr(q, k, v) for k, v in kw.items()]
        for i, v in ins: L.new(v, q.inputs[i]) if isinstance(v, bpy.types.NodeSocket) else setattr(q.inputs[i], "default_value", v)
        return q
    def at(nm, ty): q = Nn.new("GeometryNodeInputNamedAttribute"); q.data_type = ty; q.inputs[0].default_value = nm; return [s for s in q.outputs if s.enabled][0]
    mt = lambda op, a, b=0., clamp=False: mk("ShaderNodeMath", ((0, a), (1, b)), operation=op, use_clamp=clamp).outputs[0]
    vm = lambda op, a, b: mk("ShaderNodeVectorMath", ((0, a), (1, b)), operation=op).outputs[0]
    gi = Nn.new("NodeGroupInput"); go = Nn.new("NodeGroupOutput"); T = Nn.new("GeometryNodeInputSceneTime").outputs[0]; age = mt('SUBTRACT', T, at("born", 'FLOAT')); ag = mt('MAXIMUM', age, 0.)
    # linear drag: s = v(1-e^-kt)/k ; fall = g/k (t - (1-e^-kt)/k)
    ek = mt('DIVIDE', mt('SUBTRACT', 1., mt('POWER', math.e, mt('MULTIPLY', ag, -drag))), drag); sc = mk("ShaderNodeVectorMath", ((0, at("vel", 'FLOAT_VECTOR')),), operation='SCALE'); L.new(ek, sc.inputs["Scale"]); fall = mt('MULTIPLY', mt('SUBTRACT', ag, ek), -g / drag); off = vm('ADD', sc.outputs[0], mk("ShaderNodeCombineXYZ", ((2, fall),)).outputs[0])
    sp = mk("GeometryNodeSetPosition"); L.new(gi.outputs[0], sp.inputs[0]); L.new(off, sp.inputs["Offset"]); u = mt('DIVIDE', ag, at("life", 'FLOAT')); s = mt('MULTIPLY', at("size", 'FLOAT'), mt('ADD', 1., mt('MULTIPLY', u, grow))); s = mt('MULTIPLY', s, mt('GREATER_THAN', age, 0.)); s = mt('MULTIPLY', s, mt('MULTIPLY', mt('SUBTRACT', 1., u), 4., True))
    if floor is not None: pz = mk("ShaderNodeSeparateXYZ", ((0, Nn.new("GeometryNodeInputPosition").outputs[0]),)).outputs[2]; s = mt('MULTIPLY', s, mt('GREATER_THAN', mt('ADD', pz, 0.), floor))
    stp = mk("GeometryNodeStoreNamedAttribute", data_type='FLOAT', domain='POINT'); stp.inputs["Name"].default_value = "scl"; L.new(sp.outputs[0], stp.inputs[0]); L.new(s, [q for q in stp.inputs if q.name == "Value" and q.enabled][0])
    ico = mk("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = 1.; ico.inputs["Subdivisions"].default_value = seg; sm = mk("GeometryNodeSetMaterial"); L.new(ico.outputs[0], sm.inputs[0]); sm.inputs["Material"].default_value = mat; ip = mk("GeometryNodeInstanceOnPoints"); L.new(stp.outputs[0], ip.inputs["Points"]); L.new(sm.outputs[0], ip.inputs["Instance"]); cs = mk("ShaderNodeCombineXYZ"); sv = at("scl", 'FLOAT'); [L.new(mt('MULTIPLY', sv, k), cs.inputs[i]) for i, k in enumerate((1., 1., stretch))]; L.new(cs.outputs[0], ip.inputs["Scale"]); L.new(ip.outputs[0], go.inputs[0]); o.modifiers.new("p", 'NODES').node_group = G; return o

def splash():
    C = coll("SPLASH"); g = np.random.default_rng(11); t0 = ch.SPLASH; p, R = ch.yellow(t0 + .45); nose = R[:, 0]; lf = R[:, 1].copy(); lf[2] = 0; lf /= np.linalg.norm(lf); fw = nose.copy(); fw[2] = 0; fw /= np.linalg.norm(fw); o = np.array([*ch.ypos(t0 + .3)[:2], SEA]) + fw * .5
    w = M("spray", (.93, .96, .97), .35, Transmission_Weight=0.); w.set("Emission Color", (.75, .85, .92, 1)); w.set("Emission Strength", .12); P = []; V = []; B = []; S = []
    # jets rise as tall narrow plumes strung along the wing, fuselage strongest; wing tips hit slightly later
    jets = [(s, max(8., 15.2 - .95 * abs(s) + g.uniform(-4, 2.4))) for s in np.linspace(-5.7, 5.7, 17)]
    for s, v in jets:
        n = int(520 * v); u = 1 - g.random(n) ** .55 * .97; v = v * 1.12; tilt = g.normal(0, .05, 2); c = o + lf * (s + g.uniform(-.2, .2)) + fw * g.uniform(-.2, .6); sp = v * (.08 + .92 * u); j = g.normal(0, 1, (n, 2)) * (.012 + .075 * (1 - u) ** 1.4)[:, None]; V.append(lf * ((tilt[0] + j[:, :1]) * sp[:, None]) + fw * ((tilt[1] + .05 + j[:, 1:]) * sp[:, None]) + np.array([0, 0, 1.]) * sp[:, None]); P.append(c + lf * g.normal(0, .16, (n, 1)) + fw * g.normal(0, .16, (n, 1))); B.append(t0 - .03 + .13 * abs(s) / 5.6 + g.exponential(.07, n)); S.append(.004 + .011 * g.random(n) ** 3 + .008 * (1 - u) ** 3)
    n = 15000; s = g.uniform(-5.8, 5.8, n); a = g.uniform(0, 6.28, n); v = g.uniform(1.5, 6.5, n); P.append(o + lf * s[:, None] + fw * g.normal(0, .4, (n, 1))); V.append(np.c_[np.cos(a) * v * .7, np.sin(a) * v * .7, g.uniform(1, 5.5, n)]); B.append(t0 - .02 + .025 * abs(s) + g.exponential(.12, n)); S.append(.005 + .015 * g.random(n) ** 2.5)
    P, V, B, S = map(np.concatenate, (P, V, B, S)); particles("spray", C, P, V, B, S, w.m, 3.0, .42, floor=SEA - .4, seg=1, stretch=1.7); print("spray", len(P))
    # soft body of the water columns: view-faded puffs
    k = M("mist", (.92, .96, .98), .9); k.set("Emission Color", (.7, .8, .88, 1)); k.set("Emission Strength", .15); lw = k.node("LayerWeight", {"Blend": .5}); k.link(k.math('MULTIPLY', k.math('POWER', k.math('SUBTRACT', 1., lw.outputs[1]), 1.6), k.math('MULTIPLY', k.math('SUBTRACT', k.noise(3.2, 6, k.pos(), .75), .42), 1.5, clamp=True), clamp=True), k.b.inputs["Alpha"]); P = []; V = []; B = []; S = []; Lf = []
    for s, v in jets:
        n = 26; u = np.linspace(.05, .9, n); sp = v * (.1 + .9 * u); P.append(o + lf * (s + g.normal(0, .12, (n, 1))) + fw * g.normal(.2, .12, (n, 1))); V.append(np.c_[g.normal(0, .25, (n, 2)), sp]); B.append(t0 - .02 + .13 * abs(s) / 5.6 + g.random(n) * .05); S.append(.20 - .15 * u + g.uniform(-.05, .05, n)); Lf.append(.55 + .55 * (1 - u) + g.uniform(0, .2, n))
    P, V, B, S, Lf = map(np.concatenate, (P, V, B, S, Lf)); particles("mist", C, P, V, B, S, k.m, Lf, .5, floor=SEA - .3, seg=3, grow=1.2, stretch=3.)
    nt = bpy.data.materials["sea_near"].node_tree
    for f in range(int(t0 * FPS) - 2, N + 2):
        t = f / FPS - t0; r = 0 if t < 0 else 4.2 * (1 - math.exp(-t * 3.2)) + 2.0 * t ** .6 + .8; al = min(1, max(0, t / .12)) * (1 - .18 * min(1, max(0, t - 1.) / 1.2))
        for nm, v in (("FOAM_R", r), ("FOAM_A", al)): s = nt.nodes[nm].outputs[0]; s.default_value = v; s.keyframe_insert("default_value", frame=f)

def petals(C, root, i, c, h, mat):
    """Torn skin standing up round a strike, appearing with the hit."""
    b = Batch(f"petal{i}", mat, C, False); g = np.random.default_rng(i)
    for a in np.arange(5) * 1.2566 + g.uniform(0, 1):
        u = Vector((math.cos(a), math.sin(a), 0)); v = Vector((-u.y, u.x, 0)); H = g.uniform(.12, .30); b.add([u * .09 + v * .06, u * .09 - v * .06, u * .15 - v * .03 + Vector((0, 0, H * .6)), u * .12 + Vector((-.05, 0, H))], [(0, 1, 2), (0, 2, 3)])
    o = b.done(); o.parent = root; o.location = tuple(c)
    for t, s in ((0, .001), (h, .001), (h + .07, 1.), (h + .4, .85)): o.scale = (s,) * 3; o.keyframe_insert("scale", frame=int(t * FPS))
    linear(o)
def wing_hits(root, C):
    """Strikes on the right wing: yellow skin fragments, sparks and a thin dust that all stream aft."""
    g = np.random.default_rng(5); y = M("frag", (.82, .33, .015), .6).m; sk = M("spark"); sk.set("Emission Color", (1, .55, .18, 1)); sk.set("Emission Strength", 28.); dk = M("dust", (.62, .50, .30), .95); lw = dk.node("LayerWeight", {"Blend": .5}); dk.link(dk.math('MULTIPLY', dk.math('POWER', dk.math('SUBTRACT', 1., lw.outputs[1]), 2.), .22), dk.b.inputs["Alpha"]); f = ([], [], [], []); s = ([], [], [], []); d = ([], [], [], [])
    for i, h in enumerate((28.66, 28.79, 28.92, 29.05, 29.18)):
        c = np.array([-.05 + .1 * (i % 2), -4.75 + .52 * i, .90]); petals(C, root, i, c, h, y); actors.flash(f'hit{i}', C, root, tuple(c + [0, 0, .10]), .62, [(h, h + .16)], int(h * FPS) - 3, int(h * FPS) + 9, 5, seed=i, stretch=1.)
        for L, n, v0, sp, sz, jt in ((f, 26, -9, 3.2, (.012, .055), .05), (s, 12, -6, 4.5, (.007, .014), .03), (d, 5, -5, .7, (.09, .16), .06)):
            L[0].append(c + g.normal(0, .08, (n, 3)) * [1, 1, .2]); L[1].append(np.c_[g.normal(v0, 3, n), g.normal(0, sp * .5, n), g.normal(1.2, sp * .55, n)]); L[2].append(h + g.random(n) * jt); L[3].append(g.uniform(*sz, n))
    f, s, d = ([np.concatenate(a) for a in L] for L in (f, s, d)); a = particles("frag", C, *f, y, 1.5, 1.2, 4., parent=root); particles("spark", C, *s, sk.m, .22, 2., 3., parent=root); particles("dust", C, *d, dk.m, .55, 1.5, 0., parent=root, seg=3, grow=2.5)
    return a

def build(f0, f1):
    """Builds only what the frame range can see."""
    t0, t1 = f0 / FPS, f1 / FPS; reset(); X = coll("FX"); near = t0 < 9.5
    sea_end = t1 > 36.3; airfield.library()
    if t0 < 14: 
        _l = airfield.library; airfield.library = lambda: bpy.data.collections["LIB"]; airfield.build(near=near); airfield.library = _l
    coast.build(patch=sea_end); setup_render(); sky(0., 1., 46, 215); cam = airfield.view(t0); key_path(cam, ch.camera, f0 - 2, f1 + 2)
    _, y = yellow.build(); key_path(y, ch.yellow, f0 - 2, f1 + 2); spin(bpy.data.objects["YELLOW_prop"], 4.3, 39.34); shown(bpy.data.objects["YELLOW_blades"], ((0, False), (39.36, True))); shown(bpy.data.objects["YELLOW_disc"], ((0, True), (39.36, False)))
    for m in bpy.data.materials:      # a touch of self-fill keeps shaded saffron paint warm instead of turning green under blue skylight
        b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes and m.name.startswith("YELLOW_") else None
        if b and b.inputs["Base Color"].links and not any(q in m.name for q in ("disc", "glass", "wood")): m.node_tree.links.new(b.inputs["Base Color"].links[0].from_socket, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .16; b.inputs["Coat Weight"].default_value = min(.15, b.inputs["Coat Weight"].default_value)
    for m in bpy.data.materials:
        if m.use_nodes and "DAMAGE" in m.node_tree.nodes:
            s = m.node_tree.nodes["DAMAGE"].outputs[0]; s.default_value = float(t0 > ch.HIT)
            for t, v in ((0, 0.), (ch.HIT, 0.), (ch.HIT + .1, .5), (29.2, 1.)): s.default_value = v; s.keyframe_insert("default_value", frame=int(t * FPS))
    if t0 < 10:
        actors.load_people(["OWNER", "CREW1", "CREW2"]); actors.animate_owner(max(0, f0 - 1), min(f1 + 1, 75)); linear(bpy.data.objects["OWNER_rig"]); actors.stand("CREW1", (28, 80.5, .04), 215, 1); actors.stand("CREW2", (60.5, 83, .04), 200, 0)
        for i, (nm, tint, loc, h) in enumerate((("P_red", (.55, .05, .02), (-2, 92, 0), 196), ("P_white", (.72, .70, .64), (36, 93, 0), 168), ("P_blue", (.05, .16, .36), (133, 91, 0), 186), ("P_hang", (.75, .74, .70), (289, 76, 0), 268))):
            _, r = yellow.build(nm, tintc=tint); p, R = np.array(loc) + (0, 0, 1.53), ch.rotm(h, 10.5, 0); m = mat4(p, R); r.location = m.translation; r.rotation_quaternion = m.to_quaternion(); bpy.data.objects[nm + "_disc"].hide_render = True
        _, r = others.chase("P_chase", interior=False); m = mat4((160, 88, 1.62), ch.rotm(150, 10, 0)); r.location = m.translation; r.rotation_quaternion = m.to_quaternion(); bpy.data.objects["P_chase_disc"].hide_render = True
    if t1 > ch.CHASE_ON[0] and t0 < ch.CHASE_ON[1]:
        c, r = others.chase(); key_path(r, ch.chase, max(f0 - 2, 340), min(f1 + 2, 850)); spin(bpy.data.objects["CHASE_prop"], 4.7); shown(bpy.data.objects["CHASE_blades"], ((0, False),)); actors.load_people(["GUNNER", "PILOT"]); a, b = max(f0 - 1, 345), min(f1 + 1, 846); actors.animate_gunner(r, a, b); actors.seat_pilot(r)
        for o in list(bpy.data.objects):
            if o.animation_data and (o.name.startswith(("GUN", "scarf"))): linear(o)
        vis = [o for n in ("CHASE", "GUNNER", "PILOT", "GUNNER_KIT", "PILOT_KIT") for o in bpy.data.collections[n].all_objects if not o.name.endswith("_blades") and o.type != 'EMPTY' or o.type == 'ARMATURE']; visible([o for o in vis if o.type == 'MESH'], ch.CHASE_ON, f0, f1)
    if t1 > 28 and t0 < 36.5:
        c, r = others.jet(); key_path(r, ch.jet, max(f0 - 2, 838), min(f1 + 2, 970)); visible([o for o in c.all_objects if o.type == 'MESH'], ch.JET_ON, f0, f1); a, b = max(f0 - 1, 840), min(f1 + 1, 1090)
        for s in (1, -1): actors.flash(f"jf{s}", X, r, (6.7, s * .18, -.2), 1.0, [ch.FIRE_JET], a, b, 1, seed=7 + s)
        wing_hits(y, X)
        for nm, fn, on, fire in (("NAVY1", ch.navy1, ch.N1_ON, ch.FIRE_N1), ("NAVY2", ch.navy2, ch.N2_ON, ch.FIRE_N2)):
            c, r = others.fighter(nm); q0, q1 = int(on[0] * FPS), int(on[1] * FPS); key_path(r, fn, max(f0 - 2, q0 - 2), min(f1 + 2, q1 + 3)); spin(bpy.data.objects[nm + "_prop"], 5.1); shown(bpy.data.objects[nm + "_blades"], ((0, False),)); visible([o for o in c.all_objects if o.type == 'MESH' and not o.name.endswith("_blades")], on, f0, f1)
            for s in (1, -1): actors.flash(f"{nm}f{s}", X, r, (2.1, s * 2.25, -.24), .7, [fire], a, b, 1, seed=11 + s)
    if sea_end: splash()
    s = bpy.context.scene; s.render.use_motion_blur = True; s.render.motion_blur_position = 'CENTER'
    for t, v in ((0, .45), (.25, .3), (9.0, .35), (9.6, .14), (13.6, .14), (14.3, .3), (26.5, .3), (27.0, .16), (27.5, .3), (36.4, .3), (37, .16), (38.2, .2), (38.8, .3)): s.render.motion_blur_shutter = v; s.render.keyframe_insert("motion_blur_shutter", frame=int(t * FPS))
    s.frame_start = 0; s.frame_end = N - 1
    return cam

SECT = [(0, 344), (345, 852), (853, 1242)]
if os.environ.get('SECTIONS'): SECT = [SECT[int(i)] for i in os.environ['SECTIONS']]
def main():
    mode, out = sys.argv[1:3]; W, H, spp = map(int, sys.argv[3:6]); q = sys.argv[6]
    fr = list(range(*[int(x) for x in q.split(":")])) if ":" in q else [int(float(x)) for x in q.split(",")]; os.makedirs(out, exist_ok=True)
    thr = int(os.environ.get("THREADS", 4))
    for a, b in SECT:
        todo = [f for f in fr if a <= f <= b and not os.path.exists(f"{out}/{f:04d}.png")]
        if not todo: continue
        t = time.time(); build(todo[0], todo[-1]); s = setup_render(W, H, spp, cpu=thr); print(f"built {a}-{b} {time.time() - t:.0f}s", flush=True); 
        if mode == "save": bpy.ops.wm.save_as_mainfile(filepath=f"{out}/s{a}.blend"); continue
        for f in todo:
            t = time.time(); s.frame_set(f); tmp = f"{out}/_t{f:04d}.png"; still(tmp); os.replace(tmp, f"{out}/{f:04d}.png"); print(f"F {f} {time.time() - t:.1f}s", flush=True)
if __name__ == "__main__": main()
