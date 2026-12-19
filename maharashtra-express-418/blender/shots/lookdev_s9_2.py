"""Look-dev still: golden sunrise — Maharashtra Express on the valley curve, seen from the hillside."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import core  # noqa: E402
import scene_ghat_tunnel as G  # noqa: E402
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = args[0]; res = (int(args[1]), int(args[2])); samples = int(args[3])
core.reset(res=res, samples=samples)
path, tr, ground = G.build(time_of_day="gold", n_coaches=12, cam_s=268, near_r=200)
tr.place(path, 285)
p, t, l = path.at(250)
cam = p - l * 48
cz = core.ground_z(cam[0], cam[1]) + 4.0
tg, _, _ = path.at(296)
core.camera(loc=(cam[0], cam[1], cz), target=(tg[0], tg[1], tg[2] + 9), lens=40, fstop=8)
ok, blocker = core.line_of_sight((cam[0], cam[1], cz), (tg[0], tg[1], tg[2] + 3))
print("CAM", [round(v, 1) for v in (cam[0], cam[1], cz)], "LOS", ok, blocker)
t0 = time.time(); core.render(out); print("RENDER_S", round(time.time() - t0, 1))
