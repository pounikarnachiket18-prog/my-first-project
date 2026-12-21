"""S55 · Dawn over Doi Nang Non, the range the cave runs beneath: low sun, mist lying in the valleys, birds returning. Slow crane up."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, world as W, materials as M
from sets import landscape as LS
import bpy
from mathutils import Vector

DUR = 6.2
sc = core.reset(); core.set_range(DUR)
h, ter, trees = LS.build(trees=2200, res=420, sway=True, tree_region=(-450, 350, -420, 700))
LS.sun(elev=5, azim=100, energy=5.5, color=(1.0, 0.6, 0.34), sky_strength=0.3, angle=2.5)
W.cloud_layer(900, color=(1.0, 0.72, 0.55), cover=0.4, dur=DUR, speed=(10, 2))
W.birds(9, (-40, -200, 120), (-260, 300, 160), 0, DUR, seed=11, spread=12, size=0.7)
M.apply_haze(color=(1.0, 0.74, 0.58), start=150, end=2600, max_amt=0.58, strength=0.75)

cam = core.camera((-70, -330, 170), lens=35)
core.key_cam(cam, 0.0, loc=(-80, -380, 70), look=(-300, 700, 160))
core.key_cam(cam, DUR, loc=(-90, -420, 190), look=(-320, 700, 180))
core.smooth_all(cam)
sc.render.use_motion_blur = False
cam.data.clip_end = 6000

mode, pts = core.args()
core.render("S55", preview=(pts or [0.5, 5.5]) if mode == "preview" else None)
