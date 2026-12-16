"""Render one shot (or all) on the shared master scene.

  python blender/scenes/render_shot.py S07 [--scale 0.5] [--samples 8] [--tag preview] [--step 1] [--only 760,800]
"""
import argparse, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.dirname(HERE))
import bpy  # noqa
from sanyuan import assemble, lighting, shots, shotkit  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("shot")
ap.add_argument("--scale", type=float, default=0.5)
ap.add_argument("--samples", type=int, default=8)
ap.add_argument("--tag", default="preview")
ap.add_argument("--step", type=int, default=1)
ap.add_argument("--only", default="")
a = ap.parse_args([x for x in sys.argv[1:]])

t0 = time.time()
S = assemble.build()
shots.M = S["M"]
scene = S["scene"]
scene.render.resolution_percentage = int(round(100 * a.scale))
scene.eevee.taa_render_samples = a.samples
cam = lighting.camera("Cam", lens=26)
spec = shots.SHOTS[a.shot](S, cam)
print(f"BUILT {a.shot} in {time.time() - t0:.1f}s frames {spec['f0']}-{spec['f1']}", flush=True)
if spec.get("anchors"):
    shotkit.export_anchors(scene, cam, spec["anchors"], spec["f0"], spec["f1"],
                           os.path.join(ROOT, "production", "anchors", f"{a.shot}.json"))
only = [int(x) for x in a.only.split(",") if x] or None
shotkit.render_range(scene, spec["f0"], spec["f1"], os.path.join(ROOT, "renders", f"frames_{a.tag}"),
                     spec["per_frame"], step=a.step, only=only)
print(f"DONE {a.shot} total {time.time() - t0:.1f}s", flush=True)
