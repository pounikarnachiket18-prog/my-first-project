"""S52 · 9 and 10 July: four more each day; by the evening of the 10th, all twelve boys and their coach are out. Overcast day, crane up as ambulances leave."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M, cave
from sets import camp as CP, entrance as EN
import bpy
from mathutils import Vector
DUR = 5.1
sc = core.reset(); core.set_range(DUR); F = core.secs
d = CP.build(night=False, rain=False, crowd_n=180, dur=DUR, trees=220, ambulances=3)
G = EN.ground_h
for k, a in enumerate(d["ambulances"]):
    x0, y0 = a.location.x, a.location.y
    for t, dy in ((0, 0), (DUR, -4 - k)):
        a.location = (x0, y0 + dy, G(x0, y0 + dy)); a.keyframe_insert("location", frame=F(t))
    core.smooth_all(a, 'LINEAR')
cam = core.camera((0, 0, 0), lens=28)
core.key_cam(cam, 0.0, loc=(-2.0, -27.0, G(-2.0, -27.0) + 2.5), look=(0.5, -38, G(0.5, -38) + 1.2))
core.key_cam(cam, DUR, loc=(-1.0, -24.0, G(-1.0, -24.0) + 16.0), look=(0.5, -38, G(0.5, -38)))
core.smooth_all(cam)
CP.finish(night=False)
mode, pts = core.args()
core.render("S52", preview=(pts or [0.5, 4.5]) if mode == "preview" else None)
