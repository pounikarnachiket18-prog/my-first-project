"""S36 · Option two: drill down from the mountain above. Teams cut into the jungle on the ridge and bored shafts; none reached the boys.
Overcast aerial orbit of a drill rig in a clearing on the hill."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M, cave
import bpy
from mathutils import Vector
from sets import landscape as LS, entrance as EN
DUR = 6.5
sc = core.reset(); core.set_range(DUR); F = core.secs
RX, RY = -310.0, 580.0          # a flat summit on the ridge above the cave line
def avoid_c(x, y): return math.hypot(x - RX, y - RY) < 16
hfn = W.karst_height_fn(LS.towers(3), seed=3, base=5.0, valley=(0, 0, 140))
W.terrain(hfn, size=(700, 700), center=(RX, RY), res=220)
rz = hfn(RX, RY)
tr = W.forest(hfn, 900, (RX - 260, RX + 260, RY - 220, RY + 260), seed=8, scale=(8, 15), max_slope=2.5, avoid=avoid_c)
W.sway(tr, amp=0.8)
bpy.ops.mesh.primitive_circle_add(vertices=40, radius=15, fill_type='NGON', location=(RX, RY, rz + 0.15)); cl = bpy.context.object
for v in cl.data.vertices: v.co.z = hfn(RX + v.co.x, RY + v.co.y) - rz + 0.15
cl.data.materials.append(M.mud((0.16, 0.11, 0.07), wet=0.4, name="ClearingMud"))
rig = W.drill_rig((RX, RY, rz), height=9.0, name="Rig")
crew = W.crowd((RX + 3, RY - 4, rz), (6, 5), 14, seed=36, helmets=True, hfn=hfn, name="Crew")
W.crowd_mill(crew, 0, DUR, step=0.6, seed=4)
for k in range(4):
    W.canopy_tent((RX - 9 + k * 4.5, RY + 9, hfn(RX - 9 + k * 4.5, RY + 9)), size=(3, 3), height=2.2, color=[(0.1, 0.25, 0.55), (0.85, 0.85, 0.82)][k % 2], name=f"RigTent{k}")
# rig vibrates while it bores
for i in range(int(DUR * 12)):
    rig.location.z = rz + (0.015 if i % 2 else 0.0); rig.keyframe_insert("location", index=2, frame=sc.frame_start + i)
EN.overcast(1.0)
W.cloud_layer(rz + 120, size=1500, color=(0.62, 0.63, 0.65), cover=0.7, scale=0.004, speed=(-8, -3), dur=DUR, name="RidgeCloud")
M.apply_haze(color=(0.6, 0.63, 0.64), start=40, end=700, max_amt=0.7, strength=0.3, skip=("RidgeCloud",))
cam = core.camera((0, 0, 0), lens=35)
cam.data.clip_end = 3000
for i in range(7):
    t = DUR * i / 6; a = math.radians(200 + 60 * i / 6)
    core.key_cam(cam, t, loc=(RX + math.cos(a) * 48, RY + math.sin(a) * 48, rz + 26 - 6 * i / 6), look=(RX, RY, rz + 3))
core.smooth_all(cam)
mode, pts = core.args()
core.render("S36", preview=(pts or [1.0, 5.5]) if mode == "preview" else None)
