"""Look-dev still: shot 1.5 — loco bursts out of the tunnel at 4:12 AM, rail-level low angle."""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import core  # noqa: E402
import scene_ghat_tunnel as G  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = args[0] if args else "/tmp/lookdev.png"
res = (int(args[1]), int(args[2])) if len(args) > 2 else (540, 960)
samples = int(args[3]) if len(args) > 3 else 64
tod = args[4] if len(args) > 4 else "night"
engine = args[5] if len(args) > 5 else "CYCLES"

core.reset(res=res, samples=samples, engine=engine)
path, tr, ground = G.build(time_of_day=tod, n_coaches=6, cam_s=200)
tr.place(path, G.PORTAL_S + 11)
cam_p, cam_t, cam_l = path.at(200)
cam = cam_p + cam_l * 2.6
tgt, _, _ = path.at(G.PORTAL_S + 4)
core.camera(loc=(cam[0], cam[1], cam[2] + 0.7), target=(tgt[0], tgt[1], tgt[2] + 4.2), lens=30, fstop=5.6)
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1))
