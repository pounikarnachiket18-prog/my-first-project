import sys, bpy, math, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
from lib.act import Actor
n, out = sys.argv[1], sys.argv[2]
bpy.ops.wm.open_mainfile(filepath=f"{os.environ['DAM_ASSETS']}/build/{n}.blend"); sc = bpy.context.scene
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
l = bpy.data.lights.new('s', 'SUN'); l.energy = 4; l.angle = .03; o = bpy.data.objects.new('s', l); sc.collection.objects.link(o); o.rotation_euler = (.8, 0, -.6)
bpy.ops.mesh.primitive_plane_add(size=9)
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; r.resolution_x, r.resolution_y = 480, 760; sc.view_settings.view_transform = 'AgX'
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.sensor_fit = 'VERTICAL'; c.angle = math.radians(26)
A = Actor(n); A.stand(); A.mix({'smile': .8}); A.apply(1); sc.frame_set(1)
for k, (p, t, f) in enumerate([((1.2, -4.2, 1.5), (0, 0, .9), 26), ((-1.5, 4.2, 1.9), (0, 0, .9), 26), ((.35, -1.5, 1.65), (0, 0, 1.55), 20)]):
    co.location = p; co.rotation_euler = (Vector(t)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.angle = math.radians(f); r.filepath = f'{out}/{n}_{k}.png'; t0 = time.time(); bpy.ops.render.render(write_still=True); print('T', time.time()-t0, flush=True)
