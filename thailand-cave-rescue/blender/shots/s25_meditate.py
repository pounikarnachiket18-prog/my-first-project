"""S25 · Coach Ek teaches them to meditate, to save strength and stay calm. Slow push-in arc; one warm torch."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, materials as M, cave, world as W
from sets import ledge as LD
os.environ.setdefault("R_TAA", "8")
import bpy
from mathutils import Vector
DUR = 8.8
sc = core.reset(); core.set_range(DUR); F = core.secs
LD.build()
ids = ["EK", "B01", "B04", "B05", "B08", "B09", "B12"]
cs = human.cast(ids, dirt=0.45, pale=0.12)
ex, ey = 0.0, 5.0
anim.seat(cs["EK"], (ex, ey, LD.slope_h(ex, ey)), 0, anim.MEDITATE, anim.SIT_CROSS_DROP, 0, DUR)
for k, i in enumerate(ids[1:]):
    a = math.radians(-60 + k * 24); r = 1.25
    x = ex + math.sin(a) * r; y = ey + 0.25 + math.cos(a) * r * 0.55 + 0.4
    face = math.degrees(math.atan2(x - ex, -(y - ey))) + 180
    anim.seat(cs[i], (x, y, LD.slope_h(x, y)), face, anim.MEDITATE, anim.SIT_CROSS_DROP, 0, DUR)
for k, c in enumerate(cs.values()):
    anim.breathe(c, rate=0.16, amp=2.2); anim.lids(c, 0, 58)
    anim.lids(c, 0.01, 58)
sp, pl = LD.ground_torch((ex + 0.35, ey + 0.55, LD.slope_h(ex + 0.35, ey + 0.55) + 0.04), (ex + 0.2, ey + 3, 3.4), energy=700, spot=85)
pl.data.energy = 220
LD.bounce((ex, ey + 0.3, LD.slope_h(ex, ey) + 0.6), energy=130, size=3)
core.light('AREA', (0, 2.5, 3.0), 10, color=(0.5, 0.55, 0.7), size=3, target=(0, 5, 1.6))
z = LD.slope_h(ex, ey)
cam = core.camera((0, 1.5, z + 0.9), lens=35)
core.key_cam(cam, 0.0, loc=(-1.6, 1.6, z + 0.95), look=(ex, ey + 0.4, z + 0.55))
core.key_cam(cam, DUR, loc=(-0.3, 2.65, z + 0.75), look=(ex, ey + 0.4, z + 0.6))
core.smooth_all(cam)
mode, pts = core.args()
core.render("S25", preview=(pts or [4.0]) if mode == "preview" else None)
