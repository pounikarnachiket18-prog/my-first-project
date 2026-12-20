"""S26 · Days pass outside. Locked wide on the camp: a time-lapse of day, dusk, night and dawn in under four seconds."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M, cave
from sets import camp as CP, entrance as EN
import bpy
from mathutils import Vector
DUR = 3.9
sc = core.reset(); core.set_range(DUR); F = core.secs
d = CP.build(night=True, rain=False, crowd_n=120, dur=DUR, trees=200)
W.crowd_mill(d["crowd"], 0, DUR, step=2.5, seed=9)
wb = sc.world.node_tree.nodes["Background"]
sun = core.light('SUN', (0, 0, 60), 0, color=(1.0, 0.95, 0.88), size=8, name="TLSun")
cyc = [(0.0, 1.0), (1.0, 0.45), (1.6, 0.0), (2.6, 0.0), (3.3, 0.5), (DUR, 1.0)]     # daylight amount over time
for t, a in cyc:
    wb.inputs[0].default_value = (0.025 + a * 0.6, 0.03 + a * 0.6, 0.042 + a * 0.58, 1); wb.inputs[0].keyframe_insert("default_value", frame=F(t))
    wb.inputs[1].default_value = 1.0 if a < 0.1 else 0.6; wb.inputs[1].keyframe_insert("default_value", frame=F(t))
    sun.data.energy = a * 3.0; sun.data.keyframe_insert("energy", frame=F(t))
    sun.data.color = (1.0, 0.7 + a * 0.25, 0.5 + a * 0.38); sun.data.keyframe_insert("color", frame=F(t))
    for fl in d["floods"]:
        fl.data.energy = 9000 * (1 - a) if True else 0; fl.data.keyframe_insert("energy", frame=F(t))
sun.rotation_euler = (math.radians(70), 0, math.radians(120)); sun.keyframe_insert("rotation_euler", frame=F(0))
sun.rotation_euler = (math.radians(20), 0, math.radians(300)); sun.keyframe_insert("rotation_euler", frame=F(DUR))
W.cloud_layer(260, size=900, color=(0.6, 0.62, 0.65), cover=0.6, scale=0.006, speed=(-120, -60), dur=DUR, name="TLClouds")
cam = core.camera((-1.0, -37.5, 9.0), look_at=(0, -12, 1.5), lens=28)
CP.finish(night=False)
mode, pts = core.args()
core.render("S26", preview=(pts or [0.3, 2.0]) if mode == "preview" else None)
