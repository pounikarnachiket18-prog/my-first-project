"""S10 · It is Night's 16th birthday. Close-up, handheld drift; friends grin and pat his shoulder."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M
from sets import field
import bpy

DUR = 4.4
sc = core.reset(); core.set_range(DUR)
F = core.secs
h, sun = field.build(sun_elev=14, sun_from=45, trees=500)
cs = human.cast(["B05", "B08", "B02"], dirt=0.1)
night, b8, b2 = cs["B05"], cs["B08"], cs["B02"]
night.place((0.0, -16.0, 0.16), rot_z=-8)
b8.place((0.62, -15.75, 0.16), rot_z=-30)
b2.place((-0.65, -15.7, 0.16), rot_z=20)
anim.hold(night, 0, DUR, anim.merge(anim.STAND, {"head": (-3, 0, -4)}))
anim.hold(b2, 0, DUR, anim.merge(anim.STAND, {"head": (0, -18, 0)}))
# Adul-height friend drapes an arm over Night's shoulder, two pats
over = anim.merge(anim.STAND, {"upperarm.R": (22, 0, -68), "forearm.R": (38, 0, 0), "head": (0, 22, 0), "chest": (0, -6, 0)})
pat = anim.merge(over, {"forearm.R": (55, 0, 0), "upperarm.R": (22, 0, -63)})
anim.pose(b8, 0.0, anim.STAND); anim.pose(b8, 0.9, over); anim.pose(b8, 1.5, pat); anim.pose(b8, 1.75, over)
anim.pose(b8, 2.0, pat); anim.pose(b8, 2.25, over); anim.pose(b8, DUR, over)
for c, sd in ((night, 1), (b8, 2), (b2, 3)):
    anim.breathe(c, rate=0.28, amp=1.2); anim.blink(c, 0, DUR, seed=sd)
anim.face(night, 0.0, smile=0.3); anim.face(night, 1.2, smile=0.95, open=0.25)
anim.face(b8, 0.0, smile=0.6, open=0.1); anim.face(b2, 0.0, smile=0.5); anim.face(b2, 1.6, smile=0.8, open=0.3)
anim.gaze(night, 0.0, yaw=0); anim.gaze(night, 1.4, yaw=-25); anim.gaze(night, 2.6, yaw=3)
core.light('AREA', (1.4, -18.3, 1.6), 70, color=(1.0, 0.78, 0.55), size=1.5, target=(0, -16, 1.4))
core.light('AREA', (-2.0, -18.0, 1.3), 20, color=(0.6, 0.7, 0.9), size=2.0, target=(0, -16, 1.4))
field.finish()

cam = core.camera((0.2, -18.4, 1.38), lens=65, dof=2.4, fstop=2.4)
core.key_cam(cam, 0.0, loc=(0.25, -18.45, 1.36), look=(0.05, -16.0, 1.38), focus=2.45)
core.key_cam(cam, DUR, loc=(0.05, -18.3, 1.38), look=(0.0, -16.0, 1.4), focus=2.3)
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.012, rot_amp=0.45, freq=0.6)
cam.data.clip_end = 6000

mode, pts = core.args()
core.render("S10", preview=(pts or [0.4, 2.0]) if mode == "preview" else None)
