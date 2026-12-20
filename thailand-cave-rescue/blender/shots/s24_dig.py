"""S24 · Digging at the wall with stones, hoping for a way out. Side profile, static; a torch on the floor."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, materials as M, cave, world as W
from sets import ledge as LD
import bpy
from mathutils import Vector
DUR = 4.7
sc = core.reset(); core.set_range(DUR); F = core.secs
LD.build()
cs = human.cast(["B06", "B10"], dirt=0.45, pale=0.1)
for k, (i, x) in enumerate((("B06", -0.35), ("B10", 0.45))):
    c = cs[i]; y = 6.45; z = LD.slope_h(x, y)
    c.place((x, y, z - anim.KNEEL_DROP * c.H * c.drop_k), rot_z=180)
    up = anim.merge(anim.KNEEL, {"upperarm.R": (95, 0, 8), "forearm.R": (35, 0, 0), "upperarm.L": (60, 0, -6), "forearm.L": (50, 0, 0), "spine": (14, 0, 0), "head": (-10, 0, 0)})
    dn = anim.merge(up, {"upperarm.R": (62, 0, 8), "forearm.R": (62, 0, 0)})
    t = k * 0.25
    while t < DUR:
        anim.pose(c, t, up); anim.pose(c, t + 0.28, dn); t += 0.6 + k * 0.08
    anim.breathe(c, rate=0.4, amp=1.2)
    st = cave.rock((0, 0, 0), size=0.05, seed=90 + k, squash=0.7, name=f"Stone{k}")
    LD.attach(st, c, "hand.R", offset=(0, 0.05, 0))
    anim.face(c, 0.0, frown=0.3, worry=0.4)
sp, pl = LD.ground_torch((0.1, 5.6, LD.slope_h(0.1, 5.6) + 0.04), (0.05, 7.0, LD.slope_h(0.05, 7.0) + 0.5), energy=900, spot=75)
LD.bounce((0.05, 6.4, LD.slope_h(0, 6.4) + 0.6), energy=140)
core.light('AREA', (2.0, 5.2, 2.6), 15, color=(0.5, 0.56, 0.68), size=2, target=(0, 6.5, 1.8))
z0 = LD.slope_h(0, 6.3)
cam = core.camera((4.6, 5.3, z0 + 0.85), lens=40, dof=4.5, fstop=4)
core.aim(cam, (0.05, 6.6, z0 + 0.55))
core.handheld(cam, 0, DUR, amp=0.002, rot_amp=0.08, freq=0.3)
mode, pts = core.args()
core.render("S24", preview=(pts or [1.0]) if mode == "preview" else None)
