"""S41 · More rain is coming. Darker storm; slow push toward the ridge."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core
from sets import storm
DUR = 7.2
sc = core.reset(); core.set_range(DUR)
h = storm.build(DUR, dark=1.0)
cam = core.camera((-300, -180, 70), lens=35)
core.key_cam(cam, 0.0, loc=(-320, -190, 75), look=(-380, 700, 200))
core.key_cam(cam, DUR, loc=(-325, -140, 72), look=(-380, 700, 200))
core.smooth_all(cam); cam.data.clip_end = 6000
mode, pts = core.args()
core.render("S41", preview=(pts or [0.3, 6.8]) if mode == "preview" else None)
