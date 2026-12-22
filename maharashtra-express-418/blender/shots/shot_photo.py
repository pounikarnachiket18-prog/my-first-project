"""The picture inside Madhav's photo frame (used as a texture in 5.1): Madhav in uniform on the Keshavwadi
platform beside his loco, seen from behind, right hand on the cab handrail, looking up at the cab.
Faceless by construction. Output is then aged into a print by tools/age_photo.py.
usage: python3 shot_photo.py -- <out.png> [w h samples]"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import core, people  # noqa: E402
import scene_station as ST  # noqa: E402
import bpy  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = args[0] if args else "/tmp/photo.png"
res = (int(args[1]), int(args[2])) if len(args) > 2 else (960, 1200)
samples = int(args[3]) if len(args) > 3 else 32
core.reset(res=res, samples=samples)
t0 = time.time()
LOCO_X = float(os.environ.get("LOCO_X", "34.0"))
S = ST.build(time_of_day="morning", cam_xy=(LOCO_X + 12.0, 6.0), trees=True, grass=True, with_train=True, n_coaches=2)
S["train"].place(S["path"], ST.s_at_x(S["path"], LOCO_X))
from lib import sky  # noqa: E402
for ob in [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]:
    bpy.data.objects.remove(ob)
sky.gold(elev=24, azimuth=55, sun_energy=3.4)     # mid-morning, raking along the loco's platform side
bpy.context.scene.view_settings.exposure = 0.4
PZ = 0.84
DOOR_X = LOCO_X + 8.35                 # train.cab_end: front cab door centre; grab rails at +-0.45
RAIL = (DOOR_X + 0.45, 1.655, 2.16)
dl = (0.0, -1.0, 0.2)
spec = people.preset("stand", curl_L=0.8, curl_R=0.3,
                     extra={"neck01": [("rot", "X", -8)], "head": [("rot", "X", -12), ("rot", "Z", 6)]})
people.person("madhav", loc=(DOOR_X + 0.08, 2.2, PZ), yaw=-6, pose_spec=spec,
              ik=[("L", RAIL, (0.6, 0.4, -0.6), dl, {"palm": people.palm_dir("L", dl, (-1.0, 0.0, 0.0))})])
core.camera(loc=(DOOR_X + 3.6, 6.4, PZ + 1.45), target=(DOOR_X - 0.2, 1.6, PZ + 1.35), lens=35, fstop=4.0)
bpy.context.scene.camera.data.dof.focus_distance = 5.2
print("BUILD_S", round(time.time() - t0, 1))
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1))
