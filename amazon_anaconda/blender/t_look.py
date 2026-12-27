import sys
from jungle import *
which, out = sys.argv[1], sys.argv[2]; w, h, spp = [int(v) for v in sys.argv[3:6]]; T0 = time.time(); reset(); C = coll("W"); setup_render(w, h, spp, float(os.environ.get("EXP", ".55")), 4)
cams = dict(wide=((-150, -900, 235), (120, 1400, 0), 52), mid=((-60, -190, 95), (-20, 120, 0), 50), low=((-120, -330, 62), (-60, 200, 30), 50), falls=((250, 380, 190), (980, 1100, 90), 52)); cam = cams[which]
sky(float(os.environ.get("ROT", "110")), 1.0, float(os.environ.get("EL", "30")), float(os.environ.get("AZ", "250")), float(os.environ.get("SUN", "7"))); sc = Seen([cam]); FM = float(os.environ.get("FM", "5200")); reg = (-5000, 5500, -1200, 7000)
xs = axis(0, 90, 6500, 2.2, 110); ys = axis(0, 130, 8000, 2.2, 110); terrain(C, xs, ys); water(C, (-6000, 6000, -7000, 9000)); forest(C, sc, reg, far_max=FM); under(C, sc, (-900, 900, -1200, 2400))
if which in ('wide', 'falls'): falls(C, cam[0])
look_cam(*cam); print("built", time.time() - T0, flush=True); still(out); print("done", time.time() - T0)
