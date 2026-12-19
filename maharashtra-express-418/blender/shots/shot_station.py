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
    "2.3": ("night", (-60.0, 2.6), 1.6, "signal", 5.4, 85, 4.0),
    "3.1": ("morning", (30.0, 3.4), 1.7, "cabin", 1.4, 32, 5.6),
    "1.1": ("night", None, 0.0, "clock", 0.0, 70, 2.8),
}
tod, cxy, cz, key, tdz, lens, fstop = SHOTS[shot]
core.reset(res=res, samples=samples)
t0 = time.time()
S = ST.build(time_of_day=tod, cam_xy=cxy or (2.0, 3.0), trees=cxy is not None, grass=cxy is not None)
print("BUILD_S", round(time.time() - t0, 1), flush=True)
if cxy is None:  # macro: camera straight out from the clock dial
    import math
    cl = S["clock"]
    p, t, l = S["path"].at(ST.s_at_x(S["path"], cl[0]))
    cam = cl - l * 1.75 + t * 0.2
    cxy = (cam[0], cam[1])
    S["_cam_z"] = cl[2] - 0.05
tgt = S[key][0] if key == "cabin" else S[key]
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
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1), flush=True)
