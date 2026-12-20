"""S20 · Some 10,000 people took part. Top-down over the camp at night, slow rotation."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M, cave
from sets import camp as CP, entrance as EN
import bpy
from mathutils import Vector
DUR = 3.6
sc = core.reset(); core.set_range(DUR); F = core.secs
d = CP.build(night=True, rain=False, crowd_n=320, dur=DUR, trees=200)
cam = core.camera((0, -22, 42), lens=35)
cam.rotation_euler = (0, 0, math.radians(10)); cam.keyframe_insert("rotation_euler", frame=F(0))
cam.rotation_euler = (0, 0, math.radians(22)); cam.keyframe_insert("rotation_euler", frame=F(DUR))
cam.location = (0, -22, 42); cam.keyframe_insert("location", frame=F(0)); cam.location = (0, -22, 38); cam.keyframe_insert("location", frame=F(DUR))
core.light('AREA', (0, -22, 30), 3000, color=(0.95, 0.92, 0.85), size=30, target=(0, -22, 0))
CP.finish(night=True)
mode, pts = core.args()
core.render("S20", preview=(pts or [1.8]) if mode == "preview" else None)
