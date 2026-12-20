"""S07 · Limestone mountains above the football field. High aerial crane descends toward the pitch, golden afternoon."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, world as W, materials as M
from sets import landscape as LS
import bpy
from mathutils import Vector

DUR = 4.8
sc = core.reset(); core.set_range(DUR)
h, ter, trees = LS.build(trees=2200, sway=True, tree_region=(-450, 350, -420, 700))
LS.sun(elev=16, azim=235, energy=6.5, sky_strength=0.22)
W.cloud_layer(900, color=(0.95, 0.88, 0.8), cover=0.35, dur=DUR, speed=(14, 3))
# the team on the pitch: tiny figures in maroon kit
kit = [(0.23, 0.02, 0.03)]
boys = W.crowd((6, -4, 0.1), (9, 5), 12, seed=4, colors=kit, skin=(0.3, 0.16, 0.085), scale=(0.75, 0.92), hfn=h)
ek = W.crowd((0, -2, 0.1), (1, 1), 1, seed=9, colors=[(0.07, 0.08, 0.09)], hfn=h, name="Coach")
W.crowd_mill(boys + ek, 0, DUR, step=1.4, seed=2)
W.birds(7, (-140, 60, 60), (60, -20, 75), 0, DUR, seed=3, spread=10, size=0.6)
M.apply_haze(color=(0.78, 0.66, 0.52), start=150, end=3000, max_amt=0.6, strength=0.24)

cam = core.camera((-70, -330, 170), lens=35)
core.key_cam(cam, 0.0, loc=(-60, -340, 165), look=(-120, 500, 120))
core.key_cam(cam, DUR, loc=(-12, -95, 36), look=(2, 0, 2))
core.smooth_all(cam)
sc.render.use_motion_blur = False
cam.data.clip_end = 6000

mode, pts = core.args()
core.render("S07", preview=(pts or [0.2, 2.4, 4.7]) if mode == "preview" else None)
