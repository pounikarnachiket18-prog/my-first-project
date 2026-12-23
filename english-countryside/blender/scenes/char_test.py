import sys, os, bpy, math, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import cast, characters as ch
who, view, out = sys.argv[1:4]; res = int(sys.argv[4]) if len(sys.argv) > 4 else 400; spp = int(sys.argv[5]) if len(sys.argv) > 5 else 24
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; t = time.time()
c = ch.build(getattr(cast, who)); print("built", time.time()-t)
for e in sys.argv[6:]:
    k, v = e.split("="); c["body"].data.shape_keys.key_blocks[k].value = float(v)
J = c["J"]; top = J["joint-head-2"][2]
def light(n, loc, size, pw, col):
    l = bpy.data.lights.new(n, 'AREA'); l.size = size; l.energy = pw; l.color = col; o = bpy.data.objects.new(n, l); s.collection.objects.link(o); o.location = loc
    from mathutils import Vector
    o.rotation_euler = (Vector((0, 0, 1.2))-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
light("key", (-2.2, -3, 3.2), 1.6, 190, (1, .92, .82)); light("fill", (3, -2.5, 1.6), 3, 55, (.8, .9, 1)); light("rim", (1.6, 2.6, 2.8), 1.2, 230, (1, .88, .7))
w = bpy.data.worlds.new("w"); s.world = w; w.color = (.35, .38, .40)
if not w.node_tree: w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.32, .36, .38, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .6
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); s.collection.objects.link(co); s.camera = co
from mathutils import Vector
ang = dict(face=0, face34=38, face90=90, full=0, full34=35, back=180)[view]; H = 1.95
if view.startswith("face"): tgt = Vector((0, -.02, J["joint-l-eye"][2]-.02)); dist = 1.35; cam.lens = 85; s.render.resolution_x = res; s.render.resolution_y = int(res*1.2)
else: tgt = Vector((0, 0, .97)); dist = 5.2; cam.lens = 85; s.render.resolution_x = int(res*.62); s.render.resolution_y = res; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36.5
a = math.radians(ang); co.location = tgt+Vector((math.sin(a)*dist, -math.cos(a)*dist, .06)); co.rotation_euler = (tgt-co.location).to_track_quat('-Z', 'Y').to_euler()
s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
s.render.filepath = os.path.abspath(out); t = time.time(); bpy.ops.render.render(write_still=True); print("render", time.time()-t)
