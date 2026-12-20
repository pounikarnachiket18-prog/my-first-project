"""S28 · Day 10: two divers surface in the air pocket below the ledge. Water level; a head breaks the surface, the beam sweeps."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, materials as M, cave, world as W
from sets import ledge as LD
import bpy
from mathutils import Vector
DUR = 4.5
sc = core.reset(); core.set_range(DUR); F = core.secs
LD.build()
dv = human.cast(["DIVER"])["DIVER"]
dv.place((0.4, -1.0, -2.05), rot_z=180)
reach = anim.merge(anim.STAND, {"upperarm.L": (40, 0, -15), "upperarm.R": (40, 0, 15), "forearm.L": (40, 0, 0), "forearm.R": (40, 0, 0)})
anim.hold(dv, 0, DUR, reach)
dv.arm.keyframe_insert("location", index=2, frame=F(0.6))
dv.arm.location.z = -1.45; dv.arm.keyframe_insert("location", index=2, frame=F(1.6))
dv.arm.location.z = -1.4; dv.arm.keyframe_insert("location", index=2, frame=F(DUR))
for t, yaw in ((0, 0), (1.8, 0), (2.8, 32), (3.7, -28), (DUR, -20)):
    anim.pose(dv, t, anim.merge(reach, {"head": (-8, yaw, 0), "neck": (0, yaw * 0.4, 0)}))
lamps = dv.add_lamp_lights(energy=1400, spot=30, beams=True, beam_len=6.0, beam_strength=0.035, color=(0.9, 0.97, 1.0))
# silhouettes of the boys on the shelf, revealed by the sweep
boys = human.cast([f"B{i:02d}" for i in (1, 3, 5, 7, 9, 11)], dirt=0.6, pale=0.3, lod=0)
for k, c in enumerate(boys.values()):
    x = -2.2 + k * 0.9; y = 5.1 + (k % 2) * 0.5
    anim.seat(c, (x, y, LD.slope_h(x, y)), 0, anim.HUDDLE, anim.HUDDLE_DROP, 0, DUR)
w = bpy.data.objects["WaterLedge"]
# cave.particles((0.4, -1.0, -0.12), (1.2, 1.2, 0.1), count=60, seed=3, radius=(0.004, 0.012), color=(0.9, 0.95, 1.0), drift=(0, 0, 0.0), glow=0.3)
LD.bounce((0, 5.2, 1.9), energy=70, color=(0.8, 0.88, 1.0), size=5)
cam = core.camera((1.0, -2.7, 0.02), lens=30)
core.key_cam(cam, 0.0, loc=(1.0, -2.7, 0.02), look=(0.3, 0.5, 0.1))
core.key_cam(cam, 1.6, loc=(1.0, -2.7, 0.04), look=(0.3, 0.5, 0.25))
core.key_cam(cam, DUR, loc=(0.95, -2.5, 0.08), look=(-0.2, 4.8, 1.6))
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.01, rot_amp=0.3, freq=0.5)
mode, pts = core.args()
core.render("S28", preview=(pts or [3.0]) if mode == "preview" else None)
