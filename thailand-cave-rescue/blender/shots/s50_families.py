"""S50 · Families wait in the rain; ambulances stand by, strobes turning. Slow push."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M, cave
from sets import camp as CP, entrance as EN
import bpy
from mathutils import Vector
DUR = 4.0
sc = core.reset(); core.set_range(DUR); F = core.secs
d = CP.build(night=True, rain=True, crowd_n=50, dur=DUR, trees=160, ambulances=2)
G = EN.ground_h
fam = W.crowd((0.5, -28.5, 0), (3.0, 1.3), 22, seed=52, hfn=G, name="Wait")
um = M.plain((0.03, 0.03, 0.035), rough=0.4, name="Umbrella")
for k, o in enumerate(fam):
    o.rotation_euler.z = math.radians(180 + random.Random(k).uniform(-30, 30))
    if k % 3 == 0:
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.55, radius2=0.0, depth=0.25, location=o.location + Vector((0, 0, 1.95)))
        bpy.context.object.data.materials.append(um)
W.crowd_mill(fam, 0, DUR, step=0.12, seed=5)
cam = core.camera((0, 0, 0), lens=65)
core.key_cam(cam, 0.0, loc=(2.5, -39.5, G(2.5, -39.5) + 1.6), look=(0.5, -28.5, G(0.5, -28.5) + 1.1))
core.key_cam(cam, DUR, loc=(2.2, -37.8, G(2.2, -37.8) + 1.55), look=(0.5, -28.5, G(0.5, -28.5) + 1.1))
core.smooth_all(cam)
CP.near_rain(cam, DUR, density=0.25, dist=5.0)
CP.finish(night=True)
mode, pts = core.args()
core.render("S50", preview=(pts or [2.0]) if mode == "preview" else None)
