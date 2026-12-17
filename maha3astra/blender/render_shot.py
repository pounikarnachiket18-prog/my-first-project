"""Render one shot to renders/SXX/####.png (global frame numbers).

usage: python render_shot.py S07 [--frames 690,730] [--samples 3] [--pct 100] [--out DIR] [--blend]
"""
import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402

import shots  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("shot")
ap.add_argument("--frames", default="")
ap.add_argument("--samples", type=int, default=3)
ap.add_argument("--pct", type=int, default=100)
ap.add_argument("--out", default="")
ap.add_argument("--blend", action="store_true")
a = ap.parse_args()

t0 = time.time()
f0, f1 = shots.SHOTS[a.shot]()
sc = bpy.context.scene
sc.camera = bpy.data.objects["Cam"]
sc.eevee.taa_render_samples = a.samples
sc.render.resolution_percentage = a.pct
sc.frame_start, sc.frame_end = f0, f1
out = a.out or os.path.join(HERE, "..", "renders", a.shot)
os.makedirs(out, exist_ok=True)
sc.render.filepath = os.path.join(out, "")
print(f"[{a.shot}] built in {time.time() - t0:.1f}s  frames {f0}-{f1}", flush=True)
if a.blend:
    os.makedirs(os.path.join(HERE, "..", "scenes"), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "..", "scenes", a.shot + ".blend"), compress=True)
if a.frames:
    presets = {"mid": [(f0 + f1) // 2], "ends": [f0 + 2, (f0 + f1) // 2, f1 - 2]}
    for f in presets.get(a.frames) or [int(x) for x in a.frames.split(",")]:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out, f"{f:04d}.png")
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"  frame {f}: {time.time() - t:.1f}s", flush=True)
else:
    bpy.ops.render.render(animation=True)
print(f"[{a.shot}] done in {time.time() - t0:.1f}s", flush=True)
