import sys
from craft import *
out = sys.argv[1]; w, h, spp = [int(v) for v in sys.argv[2:5]]; T0 = time.time(); reset(); setup_render(w, h, spp, .5, 4); sky(110, 1.15, 45, 290, 8); a = Plane(); a.put((0, 0, 0), math.pi / 2, 0, .3)
V = dict(cock=("fly", 0., (1.55, .55, .40), (-.15, 0, .30), 40), left=("notice", 1., (.35, 1.15, .28), (-.12, 0, .38), 40), shoot=("shoot", 0., (.75, 1.35, .22), (-.05, .08, .36), 34), shock=("shock", 1., (.42, 1.10, .20), (-.12, .02, .42), 34), ext=("fly", 0, (6, 7, 1.8), (-.8, 0, 0), 60))
for n in sys.argv[5:]: c, u, p, t, f = V[n]; a.pose(c, u); look_cam(a.w(p), a.w(t), f); still(f"{out}/p_{n}.png"); print(n, time.time() - T0, flush=True)
