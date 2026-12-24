"""Foreground wipes for the cuts: real 3D objects sweeping past the lens, rendered with alpha.
wipes.py names w h spp -> remotion/public/wipes/<name>_NN.png   18 frames at 30 fps, frame fully covered at 8-9 where the cut hides"""
import sys, os, bpy, math, numpy as np; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from mathutils import Vector
from lib import world as W, materials as M
names, w, h, spp = sys.argv[1].split(","), *map(int, sys.argv[2:5]); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "remotion", "public", "wipes"); os.makedirs(OUT, exist_ok=True); N = 18; MID = 8.5
def base():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); s.collection.objects.link(o); s.camera = o; c.type = 'ORTHO'; c.ortho_scale = 1.; c.sensor_fit = 'HORIZONTAL'; o.location = (0, -6, 0); o.rotation_euler = (math.pi/2, 0, 0)
    r = s.render; r.engine = 'CYCLES'; r.film_transparent = True; r.resolution_x, r.resolution_y = w, h; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.use_motion_blur = True; r.motion_blur_shutter = .35; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 4; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    wd = bpy.data.worlds.new("w"); s.world = wd; wd.node_tree.nodes["Background"].inputs[0].default_value = (.9, .75, .62, 1); wd.node_tree.nodes["Background"].inputs[1].default_value = .55; W.area("k", (-2.5, -4, 2.5), (0, 0, 0), 1.2, 230, "#ffdcb0"); W.area("r", (3, -1.5, -1), (0, 0, 0), .8, 90, "#ffb27a"); return s
def cloth(col, gold, axis, wide, folds):
    """a long sheet pulled across the lens; axis 'x' or 'z' = direction of travel"""
    m, nt, b = M.new("wipe"+col); nx, ny = 150, 60; me = bpy.data.meshes.new("cl"); me.from_pydata([(0, 0, 0)]*(nx*ny), [], [(j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]); ul = me.uv_layers.new(name="UV"); L = nt.links
    ul.data.foreach_set("uv", np.array([(l.vertex_index % nx/(nx-1), l.vertex_index//nx/(ny-1)) for l in me.loops], np.float32).ravel()); tc = M.N(nt, 'ShaderNodeTexCoord'); sp = M.N(nt, 'ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'], sp.inputs[0]); o_, z_ = (0,)*3, (1,)*3
    bd = M.ramp(nt, sp.outputs[0], [(0, z_), (.035, z_), (.036, o_), (.045, o_), (.046, z_), (.052, z_), (.053, o_), (.947, o_), (.948, z_), (.954, z_), (.955, o_), (.964, o_), (.965, z_), (1, z_)]) if gold else None
    if gold:
        mp = M.N(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (wide*7, 14, 1); L.new(tc.outputs['UV'], mp.inputs[0]); v = M.N(nt, 'ShaderNodeTexVoronoi'); v.inputs['Randomness'].default_value = 0; v.inputs['Scale'].default_value = 1; L.new(mp.outputs[0], v.inputs['Vector']); dt = M.ramp(nt, v.outputs['Distance'], [(.10, z_), (.12, o_)]); f = M.N(nt, 'ShaderNodeMath', operation='MAXIMUM'); L.new(bd, f.inputs[0]); L.new(dt, f.inputs[1]); L.new(M.mix(nt, W.srgb(col), W.srgb("#e6b85a"), f.outputs[0]), b.inputs['Base Color']); L.new(f.outputs[0], b.inputs['Metallic'])
    else: b.inputs['Base Color'].default_value = (*W.srgb(col), 1)
    M.val(b, Roughness=.45); b.inputs['Sheen Weight'].default_value = .3; me.materials.append(m); me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); o = bpy.data.objects.new("cl", me); bpy.context.scene.collection.objects.link(o); U, V = np.meshgrid(np.linspace(-.5, .5, nx), np.linspace(-.5, .5, ny))
    def at(f):
        t = f/N; s = U*wide; q = V*2.6; y = .05*np.sin(s*folds+t*5+V*2)+.03*np.sin(s*folds*2.3-t*7+V*4); e = .09*np.sin(V*7+t*6)+.10*V; c = (f-MID)/MID*(wide/2+(.62 if axis == 'x' else 1.05)); a, b_ = s+c+e, q+.03*np.sin(s*5+t*4)
        P = np.stack([a, y, b_], -1) if axis == 'x' else np.stack([b_*.75, y, a], -1); return P.reshape(-1, 3)
    def pose(f):
        if not me.shape_keys: o.shape_key_add(name="B"); o.shape_key_add(name="K")
        for k, q in zip(me.shape_keys.key_blocks, (f, f+1)): k.data.foreach_set("co", at(q).astype(np.float32).ravel())
        k = me.shape_keys.key_blocks["K"]; k.value = 0; k.keyframe_insert("value", frame=1); k.value = 1; k.keyframe_insert("value", frame=2)
    return pose
def pillar():
    O = [W.sc("dancers", 3.3, (0, 0, -1.5), 0, .95)]; e = bpy.data.objects.new("e", None); bpy.context.scene.collection.objects.link(e)
    for o in O: o.parent = e
    def pose(f):
        for q in (0, 1): e.location = ((f+q-MID)/MID*1.85, 0, 0); e.rotation_euler = (0, 0, (f+q)*.05); e.keyframe_insert("location", frame=1+q); e.keyframe_insert("rotation_euler", frame=1+q)
    return pose
def swarm(cols, L, wd, n):
    r = np.random.default_rng(5); O = []
    P = [W.petal(f"wp{i}", W.leafy(f"wpm{i}", c, d, .3, .4), L, wd, .7, .8, 11, 13) for i, (c, d) in enumerate(cols)]
    for i in range(n): o = P[i % len(P)].copy(); bpy.context.scene.collection.objects.link(o); s = r.uniform(.8, 1.35); o.scale = (s,)*3; O.append((o, r.uniform(-.95, .95), r.uniform(-1.05, 1.05), r.uniform(-1, .6), r.uniform(0, 6.28, 3), r.uniform(-.10, .10, 3)))
    for p in P: p.hide_render = True
    def pose(f):
        for o, a, z, y, R, dR in O:
            for q in (0, 1): t = (f+q-MID)/MID; o.location = (a+t*2.1+.0, y, z+t*.5+.10*math.sin(R[0]+t*3)); o.rotation_euler = [R[k]+dR[k]*(f+q)*2 for k in range(3)]; [o.keyframe_insert(k, frame=1+q) for k in ("location", "rotation_euler")]
    return pose
def one():
    o = W.petal("one", W.leafy("onem", "#a80d28", "#d2233f", .3, .4), 2.7, 2.15, .55, .5, 60, 80); bpy.context.scene.collection.objects.link(o) if o.name not in bpy.context.scene.collection.objects else None; me = o.data; n = len(me.vertices); c = np.empty(n*3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); c = c-(c.max(0)+c.min(0))/2; me.vertices.foreach_set("co", c.ravel()); me.polygons.foreach_set("use_smooth", [True]*len(me.polygons))
    m, nt, b = M.new("veined"); L = nt.links; tc = M.N(nt, 'ShaderNodeTexCoord'); mp = M.N(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (26, 1.6, 1.6); L.new(tc.outputs['Generated'], mp.inputs[0]); nz = M.N(nt, 'ShaderNodeTexNoise'); nz.inputs['Detail'].default_value = 6; nz.inputs['Scale'].default_value = 1; nz.inputs['Distortion'].default_value = .5; L.new(mp.outputs[0], nz.inputs['Vector'])
    L.new(M.ramp(nt, nz.outputs[0], [(.32, W.srgb("#4a0512")), (.5, W.srgb("#96102a")), (.68, W.srgb("#cf3a4c"))]), b.inputs['Base Color']); bp = M.N(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .03; L.new(nz.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); M.val(b, Roughness=.42); b.inputs['Sheen Weight'].default_value = .5; me.materials.clear(); me.materials.append(m); W.area("pk", (-1.6, -.9, 1.7), (.2, 0, -.2), .5, 60, "#ffe2c4")
    def pose(f):
        for q in (0, 1): t = (f+q-MID)/MID; o.location = (t*2.75, 0, .22*t); o.rotation_euler = (math.pi/2+.25*math.sin(t*2), .5*t, .35*t); o.keyframe_insert("location", frame=1+q); o.keyframe_insert("rotation_euler", frame=1+q)
    return pose
KIND = dict(petal=one, silk=lambda: cloth("#a80f2b", True, 'x', 2.3, 9), curtain=lambda: cloth("#efe4d0", False, 'z', 3.4, 8), pillar=pillar, rose=lambda: swarm((("#a80d28", "#d2233f"), ("#8a0a20", "#c01f38")), .42, .25, 270), marigold=lambda: swarm((("#e07a10", "#ffb02e"), ("#c95f0a", "#f59a1c")), .40, .24, 270), lilac=lambda: swarm((("#6f58b0", "#b7a2e0"), ("#8a74c8", "#d0c0f0")), .40, .24, 270))
for n in names:
    s = base(); pose = KIND[n]()
    for f in range(N): pose(f); s.frame_set(1); s.render.filepath = f"{OUT}/{n}_{f:02d}.png"; bpy.ops.render.render(write_still=True)
    print("WIPE", n, flush=True)
