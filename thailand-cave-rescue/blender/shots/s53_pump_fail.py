"""S53 · Hours after the last boy was out, a main pump failed; water surged back as the final SEALs and their doctor made their way out. Handheld, wading."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M, cave
import bpy
from mathutils import Vector
from sets import dry_tunnel as DT
DUR = 8.6
sc = core.reset(); core.set_range(DUR); F = core.secs
DT.build(radius=2.1, stal=30, wet=0.9)
w = cave.water_plane(-0.35, size=(8, 50), center=(0, 16), murk=0.8, color=(0.08, 0.06, 0.035), speed=1.2, ripple=5.0, name="Surge")
w.keyframe_insert("location", index=2, frame=F(0)); w.location.z = 0.45; w.keyframe_insert("location", index=2, frame=F(DUR))
mat = w.data.materials[0]; mat.node_tree.nodes["RIPPLE_BUMP"].inputs["Strength"].default_value = 0.35
cave.particles((0, 8, 0.2), (1.6, 8, 0.5), count=500, seed=53, radius=(0.004, 0.012), color=(0.7, 0.65, 0.55), drift=(0, -0.6, 0.02), dur=DUR, glow=0.05)
ids = ["SEAL", "SEAL#2", "SEAL#3", "SEAL#4"]
cs = human.cast(ids, lod=1)
for k, i in enumerate(ids):
    c = cs[i]
    for o in c.col.all_objects:
        if "_fin" in o.name: o.hide_render = True
    x0 = -0.4 + (k % 2) * 0.8; y0 = 6.0 + k * 1.3
    pts = [(x0, y0, DT.gz(x0, y0) or 0), (x0 * 0.8, y0 - 5.5, DT.gz(x0 * 0.8, y0 - 5.5) or 0)]
    anim.walk(c, 0, DUR, pts, amp=0.7, tired=0.7, phase=k * 0.3)
    c.add_lamp_lights(energy=320, spot=36, beam_len=3.5, beam_strength=0.05)
cam = core.camera((0, 0, 0), lens=24)
core.key_cam(cam, 0.0, loc=(0.3, 2.2, 1.2), look=(0.0, 9.0, 0.9))
core.key_cam(cam, DUR, loc=(0.25, -1.6, 1.15), look=(0.0, 5.0, 0.8))
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.03, rot_amp=0.9, freq=0.8)
core.light('AREA', (0, 6, 2.4), 90, color=(0.95, 0.9, 0.8), size=4, target=(0, 6, 0))
mode, pts = core.args()
core.render("S53", preview=(pts or [4.0]) if mode == "preview" else None)
