import sys, os, math; sys.path.insert(0, "/home/user/my-first-project/wind-blade-india/blender")
import bpy
from mathutils import Vector
import vehicle as V, motion as Mo
sc = bpy.context.scene
rig = V.Rig()
s = 600; tilt = math.radians(float(sys.argv[-1])) if len(sys.argv) > 1 and sys.argv[-1].replace('.','').isdigit() else math.radians(40)
Mt, Mtr = rig.key(1, s, tilt, 0.0, spinner=0.0)
sc.frame_set(1)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.clip_end = 9000; cam.data.clip_start = 0.05
def look(loc, tgt, lens):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
W = lambda M, v: M @ Vector(v)
views = {
 'side': (W(Mtr, (-22, -6, 9)), W(Mtr, (0, -10, 5)), 18),
 'lifter': (W(Mtr, (-7, -14, 4.5)), W(Mtr, (0, -19, 4)), 22),
 'front': (W(Mt, (4, 14, 3.0)), W(Mt, (0, 4, 2.4)), 28),
 'cab': (W(Mt, (-0.4, 5.75, 3.25)), W(Mt, (0.58, 4.7, 2.9)), 16),
}
which = [a for a in sys.argv if a in views] or list(views)
for k in which:
    look(*views[k]); sc.render.filepath = f'/tmp/claude-0/s/487507000360/scratchpad/rig_{k}.jpg'
    bpy.ops.render.render(write_still=True)
