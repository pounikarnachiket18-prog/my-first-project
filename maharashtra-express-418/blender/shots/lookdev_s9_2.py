"""Look-dev still: golden sunrise — Maharashtra Express on the valley curve, seen from the hillside."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import core  # noqa: E402
import scene_ghat_tunnel as G  # noqa: E402
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = args[0]; res = (int(args[1]), int(args[2])); samples = int(args[3])
core.reset(res=res, samples=samples)
import math
from lib import sky
path, tr, ground = G.build(time_of_day="none", n_coaches=12, cam_s=215, near_r=180)
pt, tt, lt = path.at(300)
az = math.degrees(math.atan2(tt[1], tt[0])) + 6
sky.gold(elev=12.0, azimuth=az)
FOG = float(os.environ.get("FOG", "0.006"))
if FOG > 0: sky.fog_volume(density=FOG, color=(1.0, 0.9, 0.8), size=(700, 520, 30), loc=(60, 20, 2), falloff_height=-0.5, anisotropy=0.8)
tr.place(path, 335)
p, t, l = path.at(215)
cam = p - l * 9.5
cz = core.ground_z(cam[0], cam[1]) + 16.0
tg, _, _ = path.at(300)
core.camera(loc=(cam[0], cam[1], cz), target=(tg[0], tg[1], tg[2] + 7), lens=45, fstop=8)
ok, blocker = core.line_of_sight((cam[0], cam[1], cz), (tg[0], tg[1], tg[2] + 2))
print("CAM", [round(float(v), 1) for v in (cam[0], cam[1], cz)], "LOS", ok, blocker)
t0 = time.time(); core.render(out); print("RENDER_S", round(time.time() - t0, 1))
