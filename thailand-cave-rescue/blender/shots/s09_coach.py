"""S09 · Coach Ek on the touchline. Slow push-in, low-angle MCU, 85mm f/2; boys pass behind, backlit."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M
from sets import field
import bpy

DUR = 4.7
sc = core.reset(); core.set_range(DUR)
F = core.secs
h, sun = field.build(sun_elev=14, sun_from=45, trees=500)

cs = human.cast(["EK", "B04", "B07", "B09", "B12"], dirt=0.1)
ek = cs["EK"]
ek.place((-2.0, -19.0, 0.16), rot_z=-28)
anim.hold(ek, 0, DUR, anim.merge(anim.STAND, {"head": (-4, 8, 0)}))
anim.breathe(ek, rate=0.24, amp=1.4); anim.sway(ek, amp=0.5)
anim.blink(ek, 0, DUR, seed=3)
anim.face(ek, 0.0, smile=0.15); anim.face(ek, 1.8, smile=0.15); anim.face(ek, 2.8, smile=0.6)
anim.gaze(ek, 0.0, yaw=18, pitch=-2); anim.gaze(ek, 2.2, yaw=18, pitch=-2); anim.gaze(ek, 2.7, yaw=-4, pitch=0)
r = random.Random(2)
for k, i in enumerate(["B04", "B07", "B09", "B12"]):
    y = -13.5 + k * 0.9; x0 = -9 + k * 1.3
    anim.walk(cs[i], 0, DUR, [(x0, y, 0.16), (x0 + 5.5, y, 0.16)], phase=r.random())
# sun bounce off the pitch as a warm side key on his face
core.light('AREA', (0.2, -21.2, 1.5), 90, color=(1.0, 0.78, 0.55), size=1.5, target=(-2.0, -19.0, 1.55))
core.light('AREA', (-4.5, -21.5, 1.2), 25, color=(0.6, 0.7, 0.9), size=2.0, target=(-2.0, -19.0, 1.5))
field.finish()

cam = core.camera((-1.0, -22, 1.25), lens=85, dof=3.0, fstop=2.0)
core.key_cam(cam, 0.0, loc=(-0.95, -22.15, 1.22), look=(-2.0, -19.0, 1.6), focus=3.3)
core.key_cam(cam, DUR, loc=(-1.25, -21.45, 1.28), look=(-2.0, -19.0, 1.62), focus=2.65)
core.smooth_all(cam)
cam.data.clip_end = 6000

mode, pts = core.args()
core.render("S09", preview=(pts or [0.5, 3.8]) if mode == "preview" else None)
