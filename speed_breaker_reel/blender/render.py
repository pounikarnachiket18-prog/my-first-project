"""Usage: python3 render.py SHOT [f0 f1 step] [--res 720] [--samples 40] [--out DIR] [--exposure 0]"""
import argparse
import os
import sys
import time

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import world  # noqa
import shots  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("shot")
ap.add_argument("range", nargs="*", type=int)
ap.add_argument("--res", type=int, default=720)
ap.add_argument("--samples", type=int, default=40)
ap.add_argument("--out", default=None)
ap.add_argument("--exposure", type=float, default=None)
ap.add_argument("--step", type=int, default=1)
ap.add_argument("--skip", action="store_true", help="skip frames already on disk")
ap.add_argument("--blend", default=None, help="start from a saved build (build_blend.py) instead of building")
a = ap.parse_args()

t0 = time.time()
if a.blend:
    bpy.ops.wm.open_mainfile(filepath=a.blend)
    W = None
else:
    W = world.build()
print("ready in", round(time.time() - t0, 1), "s", flush=True)
shot_list = list(shots.SHOTS) if a.shot == "ALL" else a.shot.split(",")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPO = {"S05": 0.0, "S06": 0.0}
for shot in shot_list:
    cam = bpy.data.objects[shot] if W is None else shots.setup(shot, W)
    bpy.context.scene.camera = cam
    f0, f1 = shots.SHOTS[shot]
    step = a.step
    if a.range:
        f0 = a.range[0] if len(a.range) > 0 else f0
        f1 = a.range[1] if len(a.range) > 1 else f0
        step = a.range[2] if len(a.range) > 2 else 1
    shots.render_settings(a.res, int(a.res * 16 / 9), a.samples, motion_blur=shot in ("S08", "S10") and a.step == 1)
    bpy.context.scene.view_settings.exposure = a.exposure if a.exposure is not None else EXPO.get(shot, 0.0)
    out = a.out or os.path.join(ROOT, "renders", shot)
    os.makedirs(out, exist_ok=True)
    for f in range(f0, f1 + 1, step):
        fp = os.path.join(out, f"{f:04d}.png")
        if a.skip and os.path.exists(fp):
            continue
        bpy.context.scene.frame_set(f)
        bpy.context.scene.render.filepath = fp
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"{shot} frame {f} {time.time() - t:.1f}s", flush=True)
