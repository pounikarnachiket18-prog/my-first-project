"""Station-set stills. usage: python3 shot_station.py -- <shot> <out.png> [w h samples]"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from lib import core  # noqa: E402
import scene_station as ST  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shot = args[0] if args else "2.1"
out = args[1] if len(args) > 1 else "/tmp/st.png"
res = (int(args[2]), int(args[3])) if len(args) > 3 else (540, 960)
samples = int(args[4]) if len(args) > 4 else 48
# shot: (tod, cam xy, cam z above platform/ground, target key or xyz, target dz, lens, fstop)
SHOTS = {
    "2.1": ("night", (27.0, -6.5), 3.2, "board", 1.6, 30, 5.6),
    "2.3": ("night", (-142.0, 1.1), 1.3, "signal", 5.0, 85, 4.0),   # from the approach side: the signal faces -X
    "3.1": ("morning", (14.6, 4.1), 1.45, (9.0, 3.45, 0.84 + 1.05), 0.0, 50, 3.2),
    "1.1": ("night", None, 0.0, "clock", 0.0, 70, 2.8),
    "2.6": ("night", (25.9, 1.95), 1.74, (-70.0, 0.75, 1.6), 0.0, 38, 2.8),
}
tod, cxy, cz, key, tdz, lens, fstop = SHOTS[shot]
core.reset(res=res, samples=samples)
t0 = time.time()
S = ST.build(time_of_day=tod, cam_xy=cxy or (2.0, 3.0), trees=cxy is not None, grass=cxy is not None,
             aspect=os.environ.get("ASPECT", "green"))   # 2.3: render ASPECT=red and green, cross-fade in the edit
print("BUILD_S", round(time.time() - t0, 1), flush=True)
if cxy is None:  # macro: camera straight out from the clock dial
    import math
    cl = S["clock"]
    p, t, l = S["path"].at(ST.s_at_x(S["path"], cl[0]))
    cam = cl - l * 1.75 + t * 0.2
    cxy = (cam[0], cam[1])
    S["_cam_z"] = cl[2] - 0.05
tgt = key if isinstance(key, tuple) else (S[key][0] if key == "cabin" else S[key])
tgt = np.array([tgt[0], tgt[1], (tgt[2] if len(tgt) > 2 else 0) + tdz])
gz = core.ground_z(*cxy)
plat_z = 0.84
z = S["_cam_z"] if "_cam_z" in S else max(gz or 0, plat_z if 1.6 < cxy[1] < 7.3 and -70 < cxy[0] < 60 else -10) + cz
cam = core.camera(loc=(cxy[0], cxy[1], z), target=tuple(tgt), lens=lens, fstop=fstop)
if key == "clock":
    import bpy, math
    # warm practical from the nearest sodium lamp, plus a soft fill from the cabin window
    for nm, off, en, col, size in (("clock_key", (0.9, -0.7, 0.8), 25, (1.0, 0.55, 0.2), 0.4), ("clock_fill", (-0.8, -0.9, -0.5), 6, (0.75, 0.85, 1.0), 0.8)):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy, ld.color, ld.size = en, col, size
        lo = bpy.data.objects.new(nm, ld)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = (tgt[0] + off[0], tgt[1] + off[1], tgt[2] + off[2])
        core.look_at(lo, tuple(tgt))
    mode = args[5] if len(args) > 5 else "full"
    hand_names = [o.name for o in bpy.data.objects if o.name.startswith("station_clock_") and any(k in o.name for k in ("hour", "minute", "second"))]
    if mode == "dial":
        for n_ in hand_names:
            bpy.data.objects[n_].hide_render = True
    elif mode in ("hour", "minute", "second"):
        # one hand at 12 o'clock on transparent film; everything else holds out
        bpy.context.scene.render.film_transparent = True
        for o in bpy.data.objects:
            if o.type == "MESH" and o.name not in hand_names:
                o.is_holdout = True
            if o.name in hand_names and mode not in o.name:
                o.hide_render = True
        for k in ("hour", "minute", "second"):
            S["hands"][k].rotation_euler = (0, 0, 0)
if shot in ("2.6", "3.1"):
    import bpy, math
    from lib import people
    PZ = 0.84
    if shot == "2.6":
        spec = people.preset("stand", extra={"neck01": [("rot", "X", -5)], "head": [("rot", "X", -8)]})
        a = people.person("aditya", loc=(24.1, 2.28, PZ), yaw=-84, pose_spec=spec)
        # far headlight down the line: twin lamps + a long spot that lights the mist
        for k, dy in enumerate((-0.45, 0.45)):
            core.prim("sphere", f"hl{k}", loc=(-150.0, dy, 3.3), scale=(0.18, 0.18, 0.18),
                      mat=core.emission("headlamp_far", (1.0, 0.92, 0.75), 600.0))
        ld = bpy.data.lights.new("headlight_beam", "SPOT")
        ld.energy, ld.spot_size, ld.spot_blend, ld.color = 3.0e5, math.radians(14), 0.5, (1.0, 0.92, 0.78)
        lo = bpy.data.objects.new("headlight_beam", ld)
        core.link(lo)
        lo.location = (-149.0, 0.0, 3.3)
        core.look_at(lo, (0.0, 0.0, 1.5))
        cam.data.dof.focus_distance = 1.85  # Aditya's shoulder sharp, the light blooms in the mist
    if shot == "3.1":
        from lib import sky
        for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]:
            bpy.data.objects.remove(o)
        sky.gold(elev=17, azimuth=-40, sun_energy=3.0)
        bp = people.preset("stand", curl_R=0.8, curl_L=0.75,
                           extra={"upperarm01.R": [("aim", (-0.12, 0.02, -1))], "lowerarm01.R": [("aim", (-0.05, -0.12, -1))],
                                  "upperarm01.L": [("aim", (0.2, -0.05, -1))], "lowerarm01.L": [("aim", (0.1, -0.5, -0.85))],
                                  "spine04": [("rot", "X", 4)], "head": [("rot", "X", 6)]})
        b = people.person("bapurao", loc=(9.0, 4.15, PZ), yaw=-42, pose_spec=bp)
        people.lantern(b["rig"], b["coll"], "R", lit=False)
        people.flags(b["rig"], b["coll"], "L")
        ap = people.preset("stand", curl_R=0.55, extra={"upperarm01.R": [("aim", (-0.15, -0.25, -1))],
                                                         "lowerarm01.R": [("aim", (-0.15, -0.9, 0.45))],
                                                         "head": [("rot", "X", 5)]})
        a = people.person("aditya", loc=(8.6, 2.85, PZ), yaw=205, pose_spec=ap)
        people.chai_glass(a["rig"], a["coll"], "R")
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1), flush=True)
