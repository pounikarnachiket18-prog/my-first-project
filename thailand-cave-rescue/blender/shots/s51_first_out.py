"""S51 · 8 July evening: the first boy is carried out of the mouth on a stretcher, under floodlights. Wide."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M, cave
from sets import camp as CP, entrance as EN
import bpy
from mathutils import Vector
DUR = 5.3
sc = core.reset(); core.set_range(DUR); F = core.secs
d = CP.build(night=True, rain=True, crowd_n=60, dur=DUR, trees=160, ambulances=1)
G = EN.ground_h
team = human.cast(["SEAL", "SEAL#2", "DIVER", "DIVER#2"], outfit_override="raincoat", dirt=0.4)
hold_pose = anim.merge(anim.STAND, {"upperarm.L": (25, 0, -6), "upperarm.R": (25, 0, 6), "forearm.L": (45, 0, 0), "forearm.R": (45, 0, 0)})
offs = [(-0.45, 0.7), (0.45, 0.7), (-0.45, -0.7), (0.45, -0.7)]
for k, c in enumerate(team.values()):
    ox, oy = offs[k]
    pts = [(ox, 6.0 + oy, 1.0), (ox * 1.1, 0.0 + oy, G(0, 0)), (ox + 0.3, -9 + oy, G(0.3, -9)), (ox + 0.6, -14 + oy, G(0.6, -14))]
    anim.walk(c, 0, DUR, pts, amp=0.6, phase=k * 0.25, arms=False)
    anim.hold(c, 0, DUR, hold_pose)
sk = W.sked_stretcher((0, 0, 0), name="Stretcher")
for t, (x, y) in ((0, (0, 6.0)), (DUR * 0.3, (0.05, 0.0)), (DUR * 0.8, (0.35, -9)), (DUR, (0.6, -14))):
    sk.location = (x, y, (G(x, y) if y < 0 else 0.4) + 0.78); sk.rotation_euler.z = math.radians(90); sk.keyframe_insert("location", frame=F(t))
core.smooth_all(sk, 'LINEAR')
fl = W.floodlight((3, -6, G(3, -6) + 4), (0, 0, 1.5), energy=7000, spot=55, name="MouthFlood")
cam = core.camera((0, 0, 0), lens=35)
core.key_cam(cam, 0.0, loc=(4.5, -26, 2.4), look=(0, -2, 1.6))
core.key_cam(cam, DUR, loc=(4.0, -24.5, 2.2), look=(0.4, -9, 1.2))
core.smooth_all(cam)
CP.finish(night=True)
mode, pts = core.args()
core.render("S51", preview=(pts or [2.5]) if mode == "preview" else None)
