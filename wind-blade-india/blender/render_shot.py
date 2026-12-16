"""Render one shot from the shared master scene.

usage: python render_shot.py S07 [--step 10] [--pct 50] [--samples 8] [--only 450,480]
Frames are written as renders/frames/<shot>/<global frame>.jpg; label anchors
(projected to screen) go to renders/labels/<shot>.json.
"""
import sys, os, json, time, argparse
HERE = "/home/user/my-first-project/wind-blade-india/blender"
sys.path.insert(0, HERE)
import bpy
from bpy_extras.object_utils import world_to_camera_view

ap = argparse.ArgumentParser()
ap.add_argument("shot")
ap.add_argument("--step", type=int, default=1)
ap.add_argument("--pct", type=int, default=100)
ap.add_argument("--samples", type=int, default=8)
ap.add_argument("--only", default="")
ap.add_argument("--out", default="/home/user/my-first-project/wind-blade-india/renders")
ap.add_argument("--base", default="/home/user/my-first-project/wind-blade-india/renders/base.blend")
args = ap.parse_args(sys.argv[1:])

bpy.ops.wm.open_mainfile(filepath=args.base)
import shots as SH, motion as Mo

t0 = time.time()
ctx = SH.Ctx(args.shot)
ctx.layout_path = os.path.join(os.path.dirname(args.base), "layout.json")
SH.setup_common(ctx)
SH.SHOT_FN[args.shot](ctx)
sc = bpy.context.scene
sc.render.resolution_percentage = args.pct
sc.eevee.taa_render_samples = args.samples
print("setup", round(time.time() - t0, 1))

odir = os.path.join(args.out, "frames" if args.pct == 100 else f"preview{args.pct}", args.shot)
os.makedirs(odir, exist_ok=True)
frames = [int(x) for x in args.only.split(",") if x] or list(range(ctx.f0, ctx.f1, args.step))

# label anchors for every frame of the shot (cheap: no rendering)
if ctx.labels:
    lab = []
    for text, fi, fo, fn in ctx.labels:
        pts = {}
        for f in range(max(fi, ctx.f0), min(fo, ctx.f1)):
            sc.frame_set(f)
            p = world_to_camera_view(sc, sc.camera, fn(f))
            pts[f] = [round(p.x, 4), round(p.y, 4), round(p.z, 2)]
        lab.append(dict(text=text, f_in=fi, f_out=fo, pts=pts))
    os.makedirs(os.path.join(args.out, "labels"), exist_ok=True)
    json.dump(lab, open(os.path.join(args.out, "labels", args.shot + ".json"), "w"))

for f in frames:
    if os.path.exists(os.path.join(odir, f"{f:04d}.jpg")) and not args.only:
        continue
    t1 = time.time()
    sc.frame_set(f)
    sc.render.filepath = os.path.join(odir, f"{f:04d}.jpg")
    bpy.ops.render.render(write_still=True)
    print(f"frame {f} {time.time() - t1:.1f}s", flush=True)
print("done", args.shot, round(time.time() - t0, 1))
