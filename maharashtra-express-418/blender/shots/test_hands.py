"""Hand pose check: close-up of a right hand with several curls (sign of the local axis)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, sky, people  # noqa: E402
args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
core.reset(res=(1280, 720), samples=24)
core.prim("plane", "floor", scale=(30, 30, 1), mat=core.simple("floor", (0.18, 0.18, 0.18), 0.8))
for i, c in enumerate((0.0, 0.4, 0.9, -0.4)):
    spec = people.preset("reach_hand", side="R", curl_R=c)
    people.person("ganpatrao", loc=(i * 0.7, 0, 0), yaw=0, pose_spec=spec)
sky._world((0.5, 0.5, 0.55), (0.6, 0.6, 0.62), 0.6)
sky.sun("key", 3.0, 200, 45)
core.camera(loc=(1.05, -2.6, 1.6), target=(1.05, -0.5, 1.15), lens=50)
core.render(out)
