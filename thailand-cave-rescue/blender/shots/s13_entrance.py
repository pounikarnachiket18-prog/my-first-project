"""S13 · The cave mouth swallows the team. Wide static 24mm, overcast; the last boy's torch clicks on."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M
from sets import entrance as EN
import bpy
from mathutils import Vector

DUR = 6.5
sc = core.reset(); core.set_range(DUR)
F = core.secs
EN.build()
EN.overcast(0.9)
# bikes left in a row by the path
for k in range(6):
    W.bicycle((-5.2 + k * 0.35, -9.5 - k * 0.2, EN.ground_h(-5.2, -9.5) + 0.0), rot_z=math.radians(80 + k * 4), color=[(0.6, 0.05, 0.04), (0.05, 0.15, 0.5), (0.1, 0.1, 0.1)][k % 3], name=f"Bike{k}", lying=False)
ids = ["EK"] + [f"B{i:02d}" for i in range(1, 13)]
cs = human.cast(ids, dirt=0.1, lod=0)
r = random.Random(5)
for k, i in enumerate(ids):
    lag = k * 0.28 + r.uniform(0, 0.15)
    x0 = r.uniform(-1.3, 1.3); y0 = -9.5 - k * 0.55
    path = [(x0, y0, EN.ground_h(x0, y0)), (x0 * 0.6, -3.0, EN.ground_h(x0 * 0.6, -3)), (x0 * 0.4, 3.5, 1.2), (x0 * 0.3, 9.5, 1.15)]
    anim.walk(cs[i], 0, DUR, path, phase=r.random())
lamp = human.handheld_torch(cs["B12"], energy=0, spot=30, beam_len=4.0, beam_strength=0.05)
sp, beam = lamp
sp.data.energy = 0; sp.data.keyframe_insert("energy", frame=F(4.2)); sp.data.energy = 220; sp.data.keyframe_insert("energy", frame=F(4.3))
bs = beam.data.materials[0].node_tree.nodes["BEAM_STRENGTH"].inputs[1]
v = bs.default_value; bs.default_value = 0; bs.keyframe_insert("default_value", frame=F(4.2)); bs.default_value = v; bs.keyframe_insert("default_value", frame=F(4.3))
M.apply_haze(color=(0.55, 0.6, 0.6), start=40, end=500, max_amt=0.45, strength=0.22)

cam = core.camera((2.5, -24, 1.6), look_at=(0, 0, 3.5), lens=24)
core.handheld(cam, 0, DUR, amp=0.004, rot_amp=0.12, freq=0.3)
mode, pts = core.args()
core.render("S13", preview=(pts or [0.5, 5.5]) if mode == "preview" else None)
