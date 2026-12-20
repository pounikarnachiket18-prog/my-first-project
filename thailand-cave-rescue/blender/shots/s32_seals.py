"""S32 · Four Navy SEALs, one a doctor, stay on the ledge with the boys: checking, sharing food, foil blankets. Medium tracking."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, materials as M, cave, world as W
from sets import ledge as LD
import bpy
from mathutils import Vector
DUR = 6.0
sc = core.reset(); core.set_range(DUR); F = core.secs
LD.build()
boys = human.cast(["B02", "B04", "B07", "B09", "B12"], dirt=0.6, pale=0.3)
seals = human.cast(["SEAL", "SEAL#2", "SEAL#3"])
for k, c in enumerate(boys.values()):
    x = -2.0 + k * 1.0; y = 5.1 + (k % 2) * 0.35
    anim.seat(c, (x, y, LD.slope_h(x, y)), random.Random(k).uniform(-12, 12), anim.HUDDLE, anim.HUDDLE_DROP, 0, DUR)
    anim.breathe(c, rate=0.3, amp=1.0); anim.blink(c, 0, DUR, seed=k)
    if k in (0, 2, 3):
        W.foil_blanket((x, y + 0.05, LD.slope_h(x, y) + 0.42), size=(0.55, 0.45), seed=k, rot=(math.radians(-70), 0, 0))
for k, (c, x) in enumerate(zip(seals.values(), (-1.5, 0.5, 2.2))):
    y = 4.35; c.place((x, y, LD.slope_h(x, y) - anim.KNEEL_DROP * c.H * c.drop_k), rot_z=180)
    check = anim.merge(anim.KNEEL, {"upperarm.R": (55, 0, 6), "forearm.R": (45, 0, 0), "head": (14, 0, 0)})
    anim.pose(c, 0, anim.KNEEL); anim.pose(c, 1.2 + k * 0.6, check); anim.pose(c, 3.5 + k * 0.4, anim.KNEEL); anim.pose(c, DUR, anim.KNEEL)
    c.add_lamp_lights(energy=160, spot=50, beams=True, beam_len=2.5, beam_strength=0.03, color=(0.95, 0.97, 1.0))
lan = core.light('POINT', (0.0, 4.9, LD.slope_h(0, 4.9) + 0.25), 60, color=(1.0, 0.85, 0.6), size=0.3)
LD.bounce((0, 5.0, LD.slope_h(0, 5.0) + 0.6), energy=45, size=5)
z = LD.slope_h(0, 4.6)
cam = core.camera((-2.5, 2.4, z + 1.2), lens=32)
core.key_cam(cam, 0.0, loc=(-2.4, 1.7, z + 1.75), look=(-1.2, 5.0, z + 0.45))
core.key_cam(cam, DUR, loc=(1.0, 1.7, z + 1.75), look=(1.4, 5.0, z + 0.45))
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.006, rot_amp=0.25, freq=0.5)
mode, pts = core.args()
core.render("S32", preview=(pts or [2.5]) if mode == "preview" else None)
