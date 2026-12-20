"""S14 · Monsoon rain hits the mountain. Time-lapse wide with a slow push; clouds roll, rain curtains sweep."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core
from sets import storm
DUR = 4.6
sc = core.reset(); core.set_range(DUR)
h = storm.build(DUR, dark=0.0)
cam = core.camera((40, -260, 40), lens=35)
core.key_cam(cam, 0.0, loc=(40, -270, 38), look=(-120, 700, 160))
core.key_cam(cam, DUR, loc=(30, -235, 36), look=(-120, 700, 160))
core.smooth_all(cam); cam.data.clip_end = 6000
mode, pts = core.args()
core.render("S14", preview=(pts or [0.3, 4.3]) if mode == "preview" else None)
