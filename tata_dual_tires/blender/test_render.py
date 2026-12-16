import math
import sys
import time

import bpy
from mathutils import Vector

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import scene  # noqa: E402


def look_at(cam, target):
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


S = scene.build(engine=sys.argv[sys.argv.index("--engine")+1] if "--engine" in sys.argv else "BLENDER_EEVEE")
sc0 = bpy.context.scene
if sc0.render.engine == "CYCLES":
    sc0.cycles.samples = int(sys.argv[sys.argv.index("--samples")+1]) if "--samples" in sys.argv else 24
    sc0.cycles.use_denoising = True
    sc0.cycles.denoiser = "OPENIMAGEDENOISE"
    sc0.cycles.device = "CPU"
    sc0.cycles.max_bounces = 4
else:
    sc0.eevee.taa_render_samples = int(sys.argv[sys.argv.index("--samples")+1]) if "--samples" in sys.argv else 16

sc = bpy.context.scene
cd = bpy.data.cameras.new("Cam")
cd.sensor_fit = "HORIZONTAL"
cd.sensor_width = 36
cd.lens = float(sys.argv[sys.argv.index("--lens") + 1]) if "--lens" in sys.argv else 50
cam = bpy.data.objects.new("Cam", cd)
sc.collection.objects.link(cam)
sc.camera = cam
loc = [float(v) for v in sys.argv[sys.argv.index("--loc") + 1].split(",")]
tgt = [float(v) for v in sys.argv[sys.argv.index("--tgt") + 1].split(",")]
cam.location = loc
look_at(cam, tgt)
S["colls"]["cut"].hide_render = True
S["colls"]["wide"].hide_render = True
sc.render.resolution_x = 540
sc.render.resolution_y = 960
out = sys.argv[sys.argv.index("--out") + 1]
sc.render.filepath = out
t = time.time()
bpy.ops.render.render(write_still=True)
print("RENDER_TIME", time.time() - t)
