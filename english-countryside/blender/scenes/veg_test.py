import sys, os, bpy, math, time, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import vegetation as v, materials as M
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; mode, out = sys.argv[1:3]; t = time.time()
def put(me, loc, sc=1): o = bpy.data.objects.new(me.name, me); s.collection.objects.link(o); o.location = loc; o.scale = (sc,)*3; return o
bpy.ops.mesh.primitive_plane_add(size=400); bpy.context.object.data.materials.append(M.simple("g", (.10, .17, .04), 1))
if mode == "trees":
    x = -22
    for k, dx in (("oak", 13), ("willow", 11), ("cherry", 9), ("maple", 6), ("sapling", 3)): put(v.tree(k, 3), (x, 0, 0), 1); x += dx; print(k, len(bpy.data.meshes[f"{k}_3"].polygons), bpy.data.objects[f"{k}_3"].dimensions[:])
    cl, ct, lens = (-3, -40, 4), (-3, 0, 5), 32; rx, ry = 1100, 480
else:
    for i in range(3): put(v.daffodil(i), (-.55+i*.13, 0, 0)); put(v.bluebell(i), (-.1+i*.12, 0, 0)); put(v.daisy(i), (.28+i*.12, 0, 0)); put(v.grass(i), (-.5+i*.4, .35, 0))
    for i, k in enumerate(("rose", "hydrangea", "lavender", "hedge")): put(v.shrub(i, k), (-1.5+i*1.1, 1.9, 0), .8)
    rng = np.random.default_rng(1); P = np.column_stack([rng.uniform(-1.5, 1.5, 300), rng.uniform(.6, 1.2, 300), np.zeros(300)]); v.scatter("sc", [v.daffodil(i) for i in range(6)], P, (.8, 1.1))
    cl, ct, lens = (0, -1.75, .55), (0, .3, .24), 42; rx, ry = 1100, 620
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); s.collection.objects.link(co); s.camera = co; cam.lens = lens; co.location = cl; co.rotation_euler = (Vector(ct)-Vector(cl)).to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.new("w"); s.world = w; nt = w.node_tree; e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.abspath("assets/hdri/kloofendal_48d_partly_cloudy_puresky.hdr")); nt.links.new(e.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = .8
l = bpy.data.lights.new("sun", 'SUN'); l.energy = 3.5; l.color = (1, .9, .74); l.angle = .02; o = bpy.data.objects.new("sun", l); s.collection.objects.link(o); o.rotation_euler = (math.radians(52), 0, math.radians(-38))
s.render.engine = 'CYCLES'; s.cycles.samples = 16; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.resolution_x = rx; s.render.resolution_y = ry; s.render.filepath = os.path.abspath(out); print("built", time.time()-t); bpy.ops.render.render(write_still=True); print("total", time.time()-t)
