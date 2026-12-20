"""S47 · 8 July: the rescue begins. Wide in the Chamber 3 dive base: divers check kit, tanks lined up, floodlights."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M, cave
from sets import divebase as DB
import bpy
from mathutils import Vector
DUR = 2.9
sc = core.reset(); core.set_range(DUR); F = core.secs
DB.build()
ds = human.cast(["DIVER", "DIVER#2", "SEAL", "SEAL#2", "DIVER#3"])
spots = [(-1.5, 0.5, 20), (0.4, 2.2, 170), (1.8, 0.0, -30), (-3.0, -0.4, 60), (2.6, 2.0, 200)]
for k, (c, (x, y, r)) in enumerate(zip(ds.values(), spots)):
    c.place((x, y, DB.floor_h(x, y) - (anim.KNEEL_DROP * c.H * c.drop_k if k in (2, 3) else 0)), rot_z=r)
    p = anim.KNEEL if k in (2, 3) else anim.STAND
    work = anim.merge(p, {"upperarm.L": (45, 0, -8), "upperarm.R": (50, 0, 8), "forearm.L": (50, 0, 0), "forearm.R": (45, 0, 0), "head": (18, 0, 0)})
    anim.pose(c, 0, work); anim.pose(c, 1.4 + k * 0.1, anim.merge(work, {"forearm.R": (70, 0, 0)})); anim.pose(c, DUR, work)
    c.add_lamp_lights(energy=200, spot=40, beams=False)
cam = core.camera((0, 0, 0), lens=24)
core.key_cam(cam, 0.0, loc=(-5.5, -4.6, 1.9), look=(0.5, 2.5, 0.6))
core.key_cam(cam, DUR, loc=(-5.0, -4.6, 1.95), look=(0.7, 2.5, 0.6))
core.smooth_all(cam)
mode, pts_ = core.args()
core.render("S47", preview=(pts_ or [1.5]) if mode == "preview" else None)
