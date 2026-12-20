"""S38 · Oxygen in the chamber falls. The boys huddle, breathing slowly; the light dims and drains of colour. Slow push."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, materials as M, cave, world as W
from sets import ledge as LD
os.environ.setdefault("R_TAA", "8")
import bpy
from mathutils import Vector
DUR = 7.8
sc = core.reset(); core.set_range(DUR); F = core.secs
LD.build()
ids = ["EK", "B01", "B03", "B05", "B08", "B10", "B11"]
cs = human.cast(ids, dirt=0.65, pale=0.35)
for k, i in enumerate(ids):
    a = k / len(ids) * 6.28; x = math.cos(a) * 0.75; y = 5.4 + math.sin(a) * 0.45
    face = math.degrees(math.atan2(-x, y - 5.4))
    anim.seat(cs[i], (x, y, LD.slope_h(x, y)), face, anim.HUDDLE, anim.HUDDLE_DROP, 0, DUR)
    anim.breathe(cs[i], rate=0.2, amp=2.4); anim.lids(cs[i], 0, 40); anim.blink(cs[i], 0, DUR, seed=k, every=(3, 6), open_lid=20)
lt = core.light('POINT', (0.0, 5.4, LD.slope_h(0, 5.4) + 0.3), 70, color=(0.95, 0.85, 0.7), size=0.25)
lt.data.keyframe_insert("energy", frame=F(0)); lt.data.energy = 22; lt.data.keyframe_insert("energy", frame=F(DUR))
fill = core.light('AREA', (0, 2.8, 3.0), 18, color=(0.5, 0.56, 0.7), size=3, target=(0, 5.4, 1.6))
z = LD.slope_h(0, 5.4)
cam = core.camera((0.4, 3.1, z + 1.2), lens=30)
core.key_cam(cam, 0.0, loc=(0.5, 2.3, z + 1.65), look=(0, 5.4, z + 0.5))
core.key_cam(cam, DUR, loc=(0.35, 3.0, z + 1.45), look=(0, 5.4, z + 0.5))
core.smooth_all(cam)
mode, pts = core.args()
core.render("S38", preview=(pts or [3.5]) if mode == "preview" else None)
