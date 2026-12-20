"""S31 · All thirteen, alive. Wide, static; two divers' lamps light the shelf."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, materials as M, cave, world as W
from sets import ledge as LD
import bpy
from mathutils import Vector
DUR = 3.4
sc = core.reset(); core.set_range(DUR); F = core.secs
LD.build()
ids = ["EK"] + [f"B{i:02d}" for i in range(1, 13)]
cs = human.cast(ids, dirt=0.6, pale=0.35, lod=0)
sp_ = LD.spots()
for k, i in enumerate(ids):
    x, y, z = sp_[k]
    if k in (2, 6, 9):
        cs[i].place((x, y - 0.3, LD.slope_h(x, y - 0.3)), rot_z=random.Random(k).uniform(-20, 20)); anim.hold(cs[i], 0, DUR, anim.STAND_TIRED)
    else:
        p, d = (anim.SIT_CROSS, anim.SIT_CROSS_DROP) if k % 2 else (anim.HUDDLE, anim.HUDDLE_DROP)
        anim.seat(cs[i], (x, y, z), random.Random(k).uniform(-15, 15), p, d, 0, DUR)
    anim.breathe(cs[i], rate=0.3, amp=1.0)
dvs = human.cast(["DIVER", "DIVER#2"])
for k, (c, x) in enumerate(zip(dvs.values(), (-1.0, 1.1))):
    y = 0.9 + k * 0.4; c.place((x, y, LD.slope_h(x, y)), rot_z=180 + (-12 if k else 14))
    anim.hold(c, 0, DUR, anim.merge(anim.STAND, {"head": (-16, 0, 0)}))
    c.add_lamp_lights(energy=900, spot=48, beams=True, beam_len=5.0, beam_strength=0.07, color=(0.92, 0.97, 1.0))
core.light('AREA', (0, 2.5, 3.5), 90, color=(0.6, 0.66, 0.78), size=6, target=(0, 5, 1.6))
LD.bounce(target=(0, 5.2, 1.6), energy=160, size=6.0)                       # lamp light bouncing off the roof
core.light('AREA', (1.8, -2.2, 2.6), 35, color=(0.55, 0.62, 0.75), size=3, target=(0, 1.2, 1.2), name="CamFill")
cam = core.camera((0.2, -2.6, 1.6), lens=28)
core.aim(cam, (0, 4.6, 1.3)); core.handheld(cam, 0, DUR, amp=0.003, rot_amp=0.08, freq=0.3)
mode, pts = core.args()
core.render("S31", preview=(pts or [1.5]) if mode == "preview" else None)
