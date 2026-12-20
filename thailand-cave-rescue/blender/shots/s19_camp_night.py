"""S19 · The world arrives: night, rain, floodlights. High crane over the camp in front of the cave mouth."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, world as W
from sets import camp as CP
import bpy
DUR = 10.4
sc = core.reset(); core.set_range(DUR); F = core.secs
d = CP.build(night=True, rain=True, crowd_n=160, dur=DUR)
# a few figures walking in and out with gear
for k, o in enumerate(d["crowd"][:14]):
    o.animation_data_clear()
    x0, y0 = o.location.x, o.location.y; y1 = y0 + (6 if k % 2 else -6)
    W.walker_path(o, 0, DUR, [(x0, y0, CP.G(x0, y0)), (x0 * 0.8, y1, CP.G(x0 * 0.8, y1))])
cam = core.camera((0, 0, 0), lens=28)
core.key_cam(cam, 0.0, loc=(-1.0, -37.5, 7.5), look=(0, -14, 1.2))
core.key_cam(cam, DUR, loc=(-0.6, -35, 15.0), look=(0, -8, 2.5))
core.smooth_all(cam)
CP.finish(night=True)
mode, pts = core.args()
core.render("S19", preview=(pts or [1.0, 9.0]) if mode == "preview" else None)
