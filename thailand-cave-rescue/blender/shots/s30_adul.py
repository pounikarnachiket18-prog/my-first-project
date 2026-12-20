"""S30 · Adul answers the diver in English. Over-the-shoulder; headlamp key. ('How many of you?' / 'Thirteen.')"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, materials as M, cave, world as W
from sets import ledge as LD
import bpy
from mathutils import Vector
DUR = 7.7
sc = core.reset(); core.set_range(DUR); F = core.secs
LD.build()
dv = human.cast(["DIVER"])["DIVER"]
ad = human.cast(["B08"], dirt=0.6, pale=0.2)["B08"]
dx, dy = 0.3, 1.0; ax, ay = 0.15, 2.35
dv.place((dx, dy, LD.slope_h(dx, dy)), rot_z=180)
anim.hold(dv, 0, DUR, anim.merge(anim.STAND, {"head": (-14, 0, 0), "neck": (-6, 0, 0)}))
ad.place((ax, ay, LD.slope_h(ax, ay)), rot_z=-4)
anim.hold(ad, 0, DUR, anim.merge(anim.STAND_TIRED, {"head": (8, 0, 0)}))
anim.breathe(ad, rate=0.3, amp=1.2); anim.blink(ad, 0, DUR, seed=2)
anim.face(ad, 0, worry=0.4); anim.face(ad, 3.4, worry=0.2, raise_=0.4)
anim.talk(ad, 5.5, 6.2, syllables_per_s=4.0, amount=0.55)
anim.face(ad, 6.6, smile=0.45)
anim.gaze(ad, 0, pitch=12, yaw=-4)
lamps = dv.add_lamp_lights(energy=90, spot=40, beams=True, beam_len=3.0, beam_strength=0.03, color=(0.92, 0.97, 1.0))
others = human.cast(["B03", "B06", "B10"], dirt=0.6, pale=0.35, lod=0)
for k, c in enumerate(others.values()):
    x = -1.3 + k * 1.1 + (0.6 if k == 2 else 0); y = 3.2 + (k % 2) * 0.4
    c.place((x, y, LD.slope_h(x, y)), rot_z=-10 + k * 10); anim.hold(c, 0, DUR, anim.STAND_TIRED)
z = LD.slope_h(dx, dy)
LD.bounce((ax, ay + 0.8, LD.slope_h(ax, ay) + 1.0), energy=30, color=(0.8, 0.88, 1.0), size=4)
cam = core.camera((dx + 0.45, dy - 0.75, z + 1.72), lens=50, dof=1.6, fstop=2.2)
core.key_cam(cam, 0.0, loc=(dx + 0.46, dy - 0.78, z + 1.72), look=(ax, ay, LD.slope_h(ax, ay) + 1.32), focus=2.25)
core.key_cam(cam, DUR, loc=(dx + 0.4, dy - 0.6, z + 1.7), look=(ax, ay, LD.slope_h(ax, ay) + 1.32), focus=2.1)
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.004, rot_amp=0.2, freq=0.5)
mode, pts = core.args()
core.render("S30", preview=(pts or [5.8]) if mode == "preview" else None)
