"""S44 · The plan: Harris sedates each boy so he stays calm, then a full-face mask is fitted for the dive out. On the ledge: high angle, slow crane."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M, cave
import bpy
from mathutils import Vector
from sets import ledge as LD, flooded as FL
DUR = 10.2
sc = core.reset(); core.set_range(DUR); F = core.secs
LD.build()
b = FL.rescue_boy("B04", pale=0.3)
bx, by = 0.2, 5.0; bz = LD.slope_h(bx, by)
anim.seat(b, (bx, by, bz), 0, anim.merge(anim.SIT_CROSS, {"head": (6, 0, 0)}), anim.SIT_CROSS_DROP, 0, DUR)
anim.lids(b, 0, 20); anim.lids(b, 6.5, 50)
h = human.cast(["HARRIS"], outfit_override="wetsuit")["HARRIS"]
for o in h.col.all_objects:
    if "_tank" in o.name: o.hide_render = True
hx, hy = 0.2, 4.3
h.place((hx, hy, LD.slope_h(hx, hy) - anim.KNEEL_DROP * h.H * h.drop_k), rot_z=180)
fit = anim.merge(anim.KNEEL, {"upperarm.L": (70, 0, -18), "upperarm.R": (70, 0, 18), "forearm.L": (55, 0, 0), "forearm.R": (55, 0, 0), "head": (8, 0, 0), "spine": (12, 0, 0)})
adj = anim.merge(fit, {"upperarm.L": (78, 0, -24), "forearm.L": (65, 0, 0)})
t = 0.0
while t < DUR:
    anim.pose(h, t, fit); anim.pose(h, t + 0.8, adj); t += 1.6
others = human.cast(["B01", "B07", "B11"], dirt=0.6, pale=0.3, lod=0)
for k, c in enumerate(others.values()):
    x = -1.6 + k * 1.6 + (0.8 if k == 2 else 0); y = 5.5
    anim.seat(c, (x, y, LD.slope_h(x, y)), random.Random(k).uniform(-20, 20), anim.HUDDLE, anim.HUDDLE_DROP, 0, DUR)
sd = human.cast(["SEAL"])["SEAL"]; sd.place((1.3, 4.6, LD.slope_h(1.3, 4.6)), rot_z=140); anim.hold(sd, 0, DUR, anim.STAND)
sd.add_lamp_lights(energy=300, spot=50, beams=False)
LD.bounce((bx, by, bz + 0.6), energy=110, color=(0.95, 0.92, 0.85), size=4, height=2.2, back=1.5)
core.light('SPOT', (bx - 1.2, by - 1.2, bz + 2.0), 500, color=(0.95, 0.97, 1.0), spot=45, blend=0.7, size=0.05, target=(bx, by, bz + 0.6))
cam = core.camera((0, 0, 0), lens=35)
core.key_cam(cam, 0.0, loc=(bx + 1.8, by - 2.2, bz + 2.4), look=(bx, by - 0.2, bz + 0.6))
core.key_cam(cam, DUR, loc=(bx + 1.2, by - 1.6, bz + 2.1), look=(bx, by - 0.2, bz + 0.6))
core.smooth_all(cam)
mode, pts = core.args()
core.render("S44", preview=(pts or [4.0]) if mode == "preview" else None)
