"""House set with the couple: 1.6 (doorway, diya), 4.6 (couple step out, night), 7.1 (day courtyard).
usage: python3 shot_people_house.py -- <shot> <out.png> [w h samples]"""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import core, people  # noqa: E402
import scene_konkan_house as K  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shot = args[0] if args else "1.6"
out = args[1] if len(args) > 1 else "/tmp/ph.png"
res = (int(args[2]), int(args[3])) if len(args) > 3 else (540, 960)
samples = int(args[4]) if len(args) > 4 else 32
hx, hy = K.HOUSE

LOOK_UP = {"neck01": [("rot", "X", 6)], "head": [("rot", "X", 14), ("rot", "Z", -18)]}


def place(S, who, lx, ly, yaw, spec, cane=False):
    gz = S["gz"] - 0.02 + S["house"]["plinth"]
    return people.person(who, loc=(hx + lx, hy + ly, gz), yaw=yaw, pose_spec=spec, with_cane=cane)


core.reset(res=res, samples=samples)
t0 = time.time()
if shot == "1.6":
    cxy = (hx + 0.55, hy - 4.1)
    S = K.build(time_of_day="night", cam_xy=cxy, with_train=False, door_open=0.85)
    ma = people.preset("stand", extra=LOOK_UP)
    ma["upperarm01.L"] = [("aim", (0.35, -0.15, -1))]
    ma["lowerarm01.L"] = [("aim", (0.3, -0.2, -1))]
    place(S, "vatsalabai", 0.08, -0.42, -68, ma)
    pa = people.preset("stoop", extra={"head": [("rot", "Z", -10)]})
    pa["upperarm01.R"] = [("aim", (-0.15, -0.35, -1))]
    pa["lowerarm01.R"] = [("aim", (-0.05, -0.9, -0.5))]
    place(S, "ganpatrao", -0.82, -0.62, -22, pa, cane=True)
    gz = S["gz"]
    core.camera(loc=(cxy[0], cxy[1], gz + 1.45), target=(hx - 0.4, hy - 0.4, gz + 1.72), lens=36, fstop=2.8)
    import bpy
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and "interior_glow" in ob.name:
            ob.data.energy = 260
            ob.location.z -= 0.5
    fill = bpy.data.lights.new("moon_fill", "AREA")
    fill.energy, fill.size, fill.color = 45, 3.0, (0.55, 0.66, 1.0)
    fo = bpy.data.objects.new("moon_fill", fill)
    core.link(fo)
    fo.location = (hx - 3.5, hy - 6.0, gz + 4.5)
    core.look_at(fo, (hx - 0.3, hy - 0.5, gz + 1.5))
print("BUILD_S", round(time.time() - t0, 1))
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1))
