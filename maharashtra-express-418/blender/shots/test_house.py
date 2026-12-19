"""Quick model check of the Konkan house + props (neutral light)."""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, sky, konkan, terrain  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = args[0] if args else "/tmp/house.png"
tod = args[1] if len(args) > 1 else "day"
cam_set = args[2] if len(args) > 2 else "front"
core.reset(res=(720, 540) if cam_set != "tall" else (540, 960), samples=32)
g = core.prim("plane", "ground", scale=(60, 60, 1), mat=konkan.earth_floor_mat())
h = konkan.build_house(diya_lit=(tod != "day"), door_open=0.25)
konkan.tulsi_vrindavan(None, (2.2, -6.2, 0))
konkan.milestone(None, (-6.0, -9.0, 0), yaw=0.2)
konkan.compound_wall(None, [(-9, -11), (-1.5, -11)])
konkan.compound_wall(None, [(1.5, -11), (9, -11), (9, 6)])
pc = terrain.palm_collection()
for i, (x, y) in enumerate(((-7.5, -4.0), (7.6, -2.5))):
    o = pc.objects[i].copy()
    core.link(o)
    o.location = (x, y, 0)
if tod == "day":
    sky._world((0.35, 0.5, 0.8), (0.8, 0.8, 0.85), 1.0)
    sky.sun("sun", 3.0, 210, 40)
else:
    sky.night()
cams = {"front": ((6, -22, 4.5), (0, 0, 2.4), 32), "tall": ((-3, -15, 1.7), (1.5, 0, 2.2), 28), "diya": ((4.6, -2.2, 1.75), (3.12, -0.04, 1.65), 50), "top": ((0.01, -2, 40), (0, -2, 0), 40), "side": ((-24, -8, 5), (0, 0, 2.4), 32)}
loc, tgt, lens = cams[cam_set]
core.camera(loc=loc, target=tgt, lens=lens)
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1))
