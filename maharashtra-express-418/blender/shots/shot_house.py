"""House-set stills: 1.4 (night mist, diya), 4.4 (wide through palms), 9.3 (sunrise).
usage: python3 shot_house.py -- <shot> <out.png> [w h samples]"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import core  # noqa: E402
import scene_konkan_house as K  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shot = args[0] if args else "1.4"
out = args[1] if len(args) > 1 else "/tmp/house.png"
res = (int(args[2]), int(args[3])) if len(args) > 3 else (540, 960)
samples = int(args[4]) if len(args) > 4 else 48
hx, hy = K.HOUSE
mx, my = K.milestone_xy()
SHOTS = {
    # shot: (tod, cam xy, cam height above ground, target, lens, fstop)
    "1.4": ("night", (hx - 1.0, hy - 10.3), 1.6, (hx + 1.9, hy, 1.9), 28, 4.0),
    "4.4": ("night", (mx - 1.3, my - 1.4), 1.7, (hx + 0.5, hy, 2.4), 30, 5.6),
    "9.3": ("gold", (hx - 14.0, hy - 27.0), 1.6, (hx, hy, 2.8), 30, 8.0),
}
tod, cxy, ch, tgt, lens, fstop = SHOTS[shot]
core.reset(res=res, samples=samples)
t0 = time.time()
S = K.build(time_of_day=tod, cam_xy=cxy, with_train=False)
print("BUILD_S", round(time.time() - t0, 1))
cz = (core.ground_z(*cxy) or 0) + ch
gz = S["gz"]
core.camera(loc=(cxy[0], cxy[1], cz), target=(tgt[0], tgt[1], gz + tgt[2]), lens=lens, fstop=fstop)
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1))
