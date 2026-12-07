"""Build a shot, save its .blend, export 2D anchors for Remotion, and render frames.

python3 render_shot.py <shot> [--pct 50] [--samples 16] [--frames 1-300] [--step 1] [--no-render] [--out DIR]
"""
import sys, os, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from lib_core import ROOT, render_settings
import shots

ap = argparse.ArgumentParser()
ap.add_argument("shot")
ap.add_argument("--pct", type=int, default=50)
ap.add_argument("--samples", type=int, default=16)
ap.add_argument("--frames", default=None)
ap.add_argument("--step", type=int, default=1)
ap.add_argument("--no-render", action="store_true")
ap.add_argument("--out", default=None)
ap.add_argument("--save-blend", action="store_true")
ap.add_argument("--no-mb", action="store_true")
ap.add_argument("--threads", type=int, default=0)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

from lib_core import clear_scene
clear_scene()
info = shots.SHOTS[a.shot]()
s = render_settings(pct=a.pct, samples=a.samples, exposure=info.get("exposure", -0.25))
s.frame_start, s.frame_end = 1, info["frames"]
if a.threads:
    s.render.threads_mode = "FIXED"
    s.render.threads = a.threads
if a.no_mb:
    s.render.use_motion_blur = False
cam = info["cam"]

# ---- anchors -> normalised screen coords per frame (x right, y down)
data = {"shot": a.shot, "frames": info["frames"], "anchors": {}}
for name, p in info.get("anchors", {}).items():
    track = []
    for f in range(1, info["frames"] + 1):
        s.frame_set(f)
        wp = p.matrix_world.translation if hasattr(p, "matrix_world") else p
        co = world_to_camera_view(s, cam, Vector(wp))
        track.append([round(co.x, 4), round(1 - co.y, 4), round(co.z, 3)])
    data["anchors"][name] = track
data.update(info.get("data", {}))
dd = os.path.join(ROOT, "remotion", "public", "data")
os.makedirs(dd, exist_ok=True)
with open(os.path.join(dd, f"{a.shot}.json"), "w") as fh:
    json.dump(data, fh)

if a.save_blend:
    bd = os.path.join(ROOT, "blender", "scenes")
    os.makedirs(bd, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(bd, f"{a.shot}.blend"), compress=True)

if not a.no_render:
    out = a.out or os.path.join(ROOT, "blender", "renders", a.shot)
    os.makedirs(out, exist_ok=True)
    f0, f1 = (map(int, a.frames.split("-")) if a.frames else (1, info["frames"]))
    import time
    for f in range(f0, f1 + 1, a.step):
        p = os.path.join(out, f"{f:04d}.jpg")
        if os.path.exists(p):
            continue
        t = time.time()
        s.frame_set(f)
        s.render.filepath = p
        bpy.ops.render.render(write_still=True)
        print(f"FRAME {a.shot} {f} {time.time() - t:.1f}s", flush=True)
