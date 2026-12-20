"""S49 · Through the dry stretches, a human chain of rescuers passes each stretcher hand to hand; ropes haul it over rises. Long lens down the line."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M, cave
import bpy
from mathutils import Vector
from sets import dry_tunnel as DT
DUR = 6.1
sc = core.reset(); core.set_range(DUR); F = core.secs
DT.build(radius=2.1, stal=30, wet=0.6)
ids = ["DIVER", "SEAL", "DIVER#2", "SEAL#2", "DIVER#3", "SEAL#3", "DIVER#4", "SEAL#4"]
cs = human.cast(ids, lod=0)
for c in cs.values():
    for o in c.col.all_objects:
        if "_tank" in o.name or "_fin" in o.name: o.hide_render = True
Y = [1.0 + k * 1.15 for k in range(len(ids))]
for k, (i, y) in enumerate(zip(ids, Y)):
    x = 0.55 * (1 if k % 2 else -1) + 0.1
    z = DT.gz(x, y) or 0.0
    cs[i].place((x, y, z), rot_z=90 if k % 2 else -90)
pass_t = lambda y: (y - 1.0) / (Y[-1] - 1.0) * (DUR - 0.6) + 0.3
for k, (i, y) in enumerate(zip(ids, Y)):
    c = cs[i]; tp = pass_t(y)
    rest = anim.merge(anim.STAND, {"upperarm.L": (20, 0, -8), "upperarm.R": (20, 0, 8), "forearm.L": (35, 0, 0), "forearm.R": (35, 0, 0)})
    carry = anim.merge(anim.STAND, {"spine": (10, 0, 0), "upperarm.L": (55, 0, -20), "upperarm.R": (55, 0, 20), "forearm.L": (40, 0, 0), "forearm.R": (40, 0, 0)})
    anim.pose(c, 0, rest); anim.pose(c, max(0.01, tp - 0.7), rest); anim.pose(c, tp, carry); anim.pose(c, tp + 0.8, rest); anim.pose(c, DUR, rest)
    c.add_lamp_lights(energy=120, spot=45, beam_len=2.0, beam_strength=0.012)
sk = W.sked_stretcher((0, 0, 0), name="Stretcher")
for y in (Y[0] - 0.5, Y[-1] + 0.5):
    t = pass_t(min(max(y, Y[0]), Y[-1]))
    sk.location = (0.1, y, (DT.gz(0.1, y) or 0) + 1.05); sk.rotation_euler.z = math.radians(90); sk.keyframe_insert("location", frame=F(t))
core.smooth_all(sk, 'LINEAR')
core.light('AREA', (0, 15.5, 2.0), 220, color=(0.95, 0.95, 1.0), size=2, target=(0, 5, 1.0))
core.light('AREA', (0, 5, 2.3), 260, color=(1.0, 0.86, 0.68), size=4, target=(0, 5, 0))
cam = core.camera((0, 0, 0), lens=85, dof=12.0, fstop=4)
core.key_cam(cam, 0.0, loc=(0.0, 17.5, 1.5), look=(0.0, 2.0, 1.0), focus=11)
core.key_cam(cam, DUR, loc=(0.05, 17.2, 1.5), look=(0.05, 2.0, 1.0), focus=9)
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.004, rot_amp=0.05, freq=0.3)
mode, pts = core.args()
core.render("S49", preview=(pts or [3.0]) if mode == "preview" else None)
