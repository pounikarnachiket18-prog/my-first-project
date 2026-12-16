"""QC: find frames where a shot's camera is inside, or too close to, scene geometry.

  python blender/scenes/qc_camera.py S11 [--min 1.5]
Casts 26 rays from the camera eye each frame; a hit whose normal faces along the ray means
the eye is inside a closed mesh. Reports the nearest surface and the object hit.
"""
import argparse, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import bpy  # noqa
from mathutils import Vector  # noqa
from sanyuan import assemble, lighting, shots  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("shot")
ap.add_argument("--min", type=float, default=1.5)
ap.add_argument("--step", type=int, default=2)
a = ap.parse_args()

S = assemble.build()
shots.M = S["M"]
scene = S["scene"]
cam = lighting.camera("Cam", lens=26)
spec = shots.SHOTS[a.shot](S, cam)
dirs = []
for ix in (-1, 0, 1):
    for iy in (-1, 0, 1):
        for iz in (-1, 0, 1):
            if ix or iy or iz:
                dirs.append(Vector((ix, iy, iz)).normalized())
bad = 0
for f in range(spec["f0"], spec["f1"] + 1, a.step):
    scene.frame_set(f)
    spec["per_frame"](f)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    eye = cam.matrix_world.translation.copy()
    best = (1e9, None, False)
    for d in dirs:
        hit, loc, nor, idx, ob, mx = scene.ray_cast(dg, eye, d, distance=50.0)
        if hit and not ob.hide_render:
            dist = (loc - eye).length
            if dist < best[0]:
                best = (dist, ob.name, nor.dot(d) > 0)
    if best[2] or best[0] < a.min:
        bad += 1
        print(f"[{a.shot}] f{f} eye=({eye.x:.1f},{eye.y:.1f},{eye.z:.1f}) near={best[0]:.2f} obj={best[1]} inside={best[2]}", flush=True)
print(f"[{a.shot}] QC done, {bad} flagged", flush=True)
