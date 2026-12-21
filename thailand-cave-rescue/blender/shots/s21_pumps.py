"""S21 · Pumps run day and night; over a billion litres were drawn out. Low tracking along the throbbing pump hoses in the rain."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M, cave
from sets import camp as CP, entrance as EN
import bpy
from mathutils import Vector
DUR = 6.4
sc = core.reset(); core.set_range(DUR); F = core.secs
d = CP.build(night=True, rain=True, crowd_n=40, dur=DUR, trees=160, ambulances=0)
G = EN.ground_h
# pumps: hoses throb with the flow
for k, h in enumerate(d["hoses"]):
    for i in range(int(DUR * 4) + 1):
        t = i / 4; f = 1.0 + 0.12 * (i % 2)
        h.data.bevel_depth = (0.07 if k < 2 else 0.05) * f
        h.data.keyframe_insert("bevel_depth", frame=F(t + k * 0.07))
# clear the undergrowth from the low camera's path so leaves don't wipe across the lens
from mathutils.geometry import intersect_point_line
A, B = Vector((0.8, -2.5, 0)), Vector((5.2, -12.0, 0))
for o in [o for o in bpy.data.objects if any(c.name.endswith("Veg") for c in o.users_collection)]:
    p = Vector((o.location.x, o.location.y, 0)); q, f = intersect_point_line(p, A, B)
    if -0.1 < f < 1.1 and (p - q).length < 2.2: bpy.data.objects.remove(o, do_unlink=True)
cam = core.camera((0, 0, 0), lens=35)
def P(x, y, h): return (x, y, G(x, y) + h)
core.key_cam(cam, 0.0, loc=P(1.6, -4.0, 0.6), look=P(3.5, -9, 0.1))
core.key_cam(cam, DUR, loc=P(3.2, -7.6, 0.45), look=P(7.0, -14.0, 0.05))
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.01, rot_amp=0.2, freq=0.5)
CP.finish(night=True)
mode, pts = core.args()
core.render("S21", preview=(pts or [5.8]) if mode == "preview" else None)
