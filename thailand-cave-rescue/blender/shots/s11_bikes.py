"""S11 · Bicycles ride toward the mountain. Low tracking beside the wheels, rising to a wide; late sun through trees."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M
from sets import landscape as LS
import bpy
from mathutils import Vector

DUR = 4.1
sc = core.reset(); core.set_range(DUR)
F = core.secs
h, ter, tr = LS.build(trees=900, res=200, tree_region=(-260, 40, -40, 300), sway=True, field=True)
LS.sun(elev=9, azim=200, energy=7.5, sky_strength=0.2)
W.cloud_layer(900, color=(0.98, 0.84, 0.68), cover=0.3, dur=DUR, speed=(10, 2))

A, B = Vector((-44, 34, 0)), Vector((-110, 110, 0)); d = (B - A).normalized(); side = Vector((-d.y, d.x, 0))
heading = math.atan2(d.y, d.x)
riders = ["B05", "B08", "B01", "B10", "EK"]
cs = human.cast(riders, dirt=0.1)
cols = [(0.6, 0.05, 0.04), (0.05, 0.15, 0.5), (0.08, 0.3, 0.1), (0.5, 0.45, 0.05), (0.08, 0.08, 0.09)]
v = 4.6
for k, rid in enumerate(riders):
    s0 = A + d * (-k * 3.2) + side * (0.8 if k % 2 else -0.6)
    root, wheels = W.bicycle((s0.x, s0.y, h(s0.x, s0.y) + 0.05), rot_z=heading, color=cols[k], name=f"Bike{k}")
    s1 = s0 + d * v * DUR
    root.keyframe_insert("location", frame=F(0)); root.location = (s1.x, s1.y, h(s1.x, s1.y) + 0.05); root.keyframe_insert("location", frame=F(DUR))
    core.smooth_all(root, 'LINEAR')
    W.spin_wheels(wheels, 0, DUR, v)
    anim.ride(cs[rid], root, 0, DUR, cadence=1.25, phase=k * 0.9)
    anim.blink(cs[rid], 0, DUR, seed=k); anim.face(cs[rid], 0.0, smile=0.4)
M.apply_haze(color=(0.85, 0.66, 0.48), start=80, end=2600, max_amt=0.65, strength=0.26)

# camera: starts low beside the lead bike's wheels, rises and drifts back to a wide as the group passes
lead0 = A
c0 = lead0 + side * -2.2 + d * 0.5
cam = core.camera((c0.x, c0.y, 0.35), lens=28)
core.key_cam(cam, 0.0, loc=(c0.x, c0.y, h(c0.x, c0.y) + 0.35), look=tuple(lead0 + d * 1.2 + Vector((0, 0, 0.35))))
mid = A + d * v * 1.6 + side * -2.4
core.key_cam(cam, 1.6, loc=(mid.x, mid.y, h(mid.x, mid.y) + 0.4), look=tuple(A + d * v * 1.6 + Vector((0, 0, 0.5))))
end = A + d * (v * DUR - 14) + side * -1.0 + Vector((0, 0, h(A.x, A.y) + 3.2))
core.key_cam(cam, DUR, loc=tuple(end), look=tuple(A + d * (v * DUR + 22) + Vector((0, 0, 1.5))))
core.smooth_all(cam)
cam.data.clip_end = 6000
mode, pts = core.args()
core.render("S11", preview=(pts or [0.4, 3.9]) if mode == "preview" else None)
