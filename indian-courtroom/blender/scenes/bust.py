"""quick look-dev bust. bust.py WHO out.png [spp] [yaw] [mode=bust|full]"""
import sys, os, bpy, math, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from mathutils import Vector
from lib import cast, characters as ch, anim as an, materials as M
who, out = sys.argv[1:3]; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 24; yaw = float(sys.argv[4]) if len(sys.argv) > 4 else 25; mode = sys.argv[5] if len(sys.argv) > 5 else "bust"; t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; A = ch.build(getattr(cast, who)); print("BUILT", time.time()-t0); rig = A["rig"]; P = an.Pose(rig)
[an.rest_arm(P, x, fwd=.03, out=.06, bend=.18, curl=15) for x in "LR"]; P.key(1); s.frame_set(1); rig.rotation_euler[2] = math.radians(yaw); ez = A["J"]["joint-l-eye"][2]
for i, (loc, sz, pw, col) in enumerate((((-1.5, -2.2, ez+1.1), 1.0, 75, (1, .86, .70)), ((2.2, -1.8, ez+.2), 2, 16, (.75, .87, 1)), ((1.3, 1.8, ez+.9), .8, 90, (1, .80, .58)), ((-1.6, 1.6, ez+.5), .8, 30, (.8, .9, 1)), ((-.35, -2.2, ez+.45), .12, 3, (1, .95, .9)))):
    l = bpy.data.lights.new("l", 'AREA'); l.size = sz; l.energy = pw; l.color = col; o = bpy.data.objects.new("l", l); s.collection.objects.link(o); o.visible_glossy = i != 1; o.location = loc; o.rotation_euler = (Vector((0, 0, ez-.1))-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.new("w"); s.world = w; w.node_tree.nodes["Background"].inputs[0].default_value = (.16, .13, .11, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8
c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); s.collection.objects.link(co); s.camera = co; tgt = Vector((0, 0, ez-.055 if mode == "bust" else ez*.53)); co.location = tgt+Vector((0, -1.7 if mode == "bust" else -6, .02)); co.rotation_euler = (tgt-co.location).to_track_quat('-Z', 'Y').to_euler(); c.lens = 85
s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = (560, 700) if mode == "bust" else (480, 900); s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.filepath = os.path.abspath(out); t0 = time.time(); bpy.ops.render.render(write_still=True); print("RENDER", time.time()-t0)
