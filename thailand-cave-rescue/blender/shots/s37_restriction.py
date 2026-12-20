"""S37 · The tightest squeeze is about 38 cm. Close underwater: a diver edges through a slot, tank first, scraping the rock."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, materials as M, cave
from sets import flooded as FL
import bpy
from mathutils import Vector
DUR = 9.0
sc = core.reset(); core.set_range(DUR); F = core.secs
path = [(0, -5, -1.0), (0.1, 0, -1.0), (0.0, 3, -1.05), (-0.1, 6, -1.0), (0.1, 11, -1.1)]
def rf(s):
    return 1.0 - 0.78 * math.exp(-((s - 0.5) / 0.09) ** 2)
FL.build(path=path, radius=1.2, radius_fn=rf, murk=0.35, span=(-4, 10), stal=6, particles=900, line=False)
d = human.cast(["DIVER"])["DIVER"]
for o in d.col.all_objects:
    if o.name.endswith("_tank-1"): o.hide_render = True          # one cylinder unclipped and pushed ahead
anim.swim(d, 0.0, DUR, [(0.0, -2.4, -1.02), (0.02, 1.2, -1.03), (0.0, 2.6, -1.04)], kick_period=2.4,
          arms_pose={"upperarm.L": (-165, 0, -8), "upperarm.R": (-165, 0, 8), "forearm.L": (5, 0, 0), "forearm.R": (5, 0, 0), "head": (-18, 0, 0)})
tk = None
from lib import world as W
tk = W.scuba_tank((0, 0, 0), name="PushTank")
for t, y in ((0, -0.7), (DUR * 0.55, 2.7), (DUR, 4.0)):
    tk.location = (0.0, y, -1.02); tk.rotation_euler = (math.radians(-90), 0, 0)
    tk.keyframe_insert("location", frame=F(t)); tk.keyframe_insert("rotation_euler", frame=F(t))
lamps = d.add_lamp_lights(energy=900, spot=34, beam_len=3.0, beam_strength=0.05, color=(0.92, 0.98, 1.0))
# silt puffs where the tank scrapes
cave.particles((0, 2.6, -1.25), (0.25, 0.4, 0.15), count=500, seed=6, radius=(0.002, 0.007), color=(0.6, 0.5, 0.35), drift=(0.0, 0.05, 0.03), glow=0.03)
cam = core.camera((0, 0, 0), lens=24)
core.key_cam(cam, 0.0, loc=(0.0, 4.6, -0.95), look=(0.0, 1.0, -1.05))
core.key_cam(cam, DUR, loc=(0.0, 4.9, -0.97), look=(0.0, 2.2, -1.05))
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.01, rot_amp=0.3, freq=0.3)
FL.ambience(cam, energy=40)
core.light('POINT', (0.0, 3.8, -0.7), 30, color=(0.55, 0.6, 0.45), size=0.5)
FL.bubbles(d.arm, 0.5, DUR, rate=0.9, seed=4)
FL.finish()
mode, pts = core.args()
core.render("S37", preview=(pts or [5.0]) if mode == "preview" else None)
