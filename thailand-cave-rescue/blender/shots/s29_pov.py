"""S29 · Diver POV: thin, pale faces come down the slope into the beam. Slow pan; headlamp only."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, materials as M, cave, world as W
from sets import ledge as LD
import bpy
from mathutils import Vector
DUR = 4.2
sc = core.reset(); core.set_range(DUR); F = core.secs
LD.build()
ids = ["B02", "B05", "B08", "B11", "B12"]
cs = human.cast(ids, dirt=0.6, pale=0.35)
r = random.Random(9)
for k, i in enumerate(ids):
    x0 = -1.4 + k * 0.7; y0 = 4.6 + r.uniform(-0.2, 0.3); y1 = 2.6 + r.uniform(-0.3, 0.3)
    anim.walk(cs[i], 0, DUR, [(x0, y0, LD.slope_h(x0, y0)), (x0 * 0.8, y1, LD.slope_h(x0 * 0.8, y1))], amp=0.6, tired=0.9, phase=r.random())
    anim.face(cs[i], 0, worry=0.5, smile=0.0); anim.face(cs[i], 2.5 + k * 0.2, smile=0.35, worry=0.2); anim.blink(cs[i], 0, DUR, seed=k)
    anim.gaze(cs[i], 0, pitch=-12)
rest = human.cast(["B01", "B04", "EK"], dirt=0.6, pale=0.35, lod=0)
for k, c in enumerate(rest.values()):
    x = 1.8 + k * 0.8; y = 5.3
    anim.seat(c, (x, y, LD.slope_h(x, y)), 10, anim.HUDDLE, anim.HUDDLE_DROP, 0, DUR)
cam = core.camera((0, -0.6, 0.35), lens=28)
core.key_cam(cam, 0.0, loc=(0.3, -0.7, 0.3), look=(1.4, 4.5, 2.5))
core.key_cam(cam, DUR, loc=(0.1, -0.5, 0.35), look=(-0.3, 4.0, 2.2))
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.012, rot_amp=0.45, freq=0.7)
hl = core.light('SPOT', (0, 0, 0), 1400, color=(0.92, 0.97, 1.0), spot=30, blend=0.55, size=0.04); hl.parent = cam; hl.location = (0.08, 0.06, 0)
hl2 = core.light('SPOT', (0, 0, 0), 500, color=(0.92, 0.97, 1.0), spot=55, blend=0.9, size=0.04); hl2.parent = cam; hl2.location = (-0.08, 0.06, 0)
mode, pts = core.args()
core.render("S29", preview=(pts or [3.0]) if mode == "preview" else None)
