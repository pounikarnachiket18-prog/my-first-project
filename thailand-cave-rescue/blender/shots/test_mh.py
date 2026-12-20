"""Look test for MakeHuman-based characters: full body + face close-ups."""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, mhuman, anim, materials as M
import bpy
sc = core.reset()
sc.eevee.taa_render_samples = 32
core.set_world_color((0.35, 0.37, 0.4), 0.5)
ids = sys.argv[sys.argv.index("--")+1].split(",") if "--" in sys.argv else ["B05", "EK"]
t = time.time()
cs = mhuman.cast(ids)
print("built", time.time() - t)
for i, (k, c) in enumerate(cs.items()):
    c.place((i*0.9 - (len(cs)-1)*0.45, 0, 0), 0)
    anim.hold(c, 0, 1, anim.STAND)
bpy.ops.mesh.primitive_plane_add(size=20); bpy.context.object.data.materials.append(M.plain((0.3, 0.3, 0.3), 0.8, name="Floor"))
core.light("AREA", (2.5, -2.5, 2.5), 500, size=1.2, target=(0, 0, 1.2))
core.light('AREA', (-3, -1, 2), 150, color=(0.8, 0.9, 1), size=3, target=(0, 0, 1))
core.light('AREA', (0, 3, 3), 300, size=2, target=(0, 0, 1.2))
cam = core.camera((0, -4.2, 1.0), look_at=(0, 0, 0.85), lens=45)
out = os.path.join(core.RENDERS, "_preview"); os.makedirs(out, exist_ok=True)
sc.render.resolution_percentage = 60
sc.render.filepath = os.path.join(out, "mh_front.jpg"); bpy.ops.render.render(write_still=True)
for k, c in cs.items():
    hc = c.arm.matrix_world @ c.head_center
    cam.location = (hc.x - 0.25, hc.y - 0.7, hc.z + 0.02); core.aim(cam, hc); cam.data.lens = 85
    sc.render.filepath = os.path.join(out, f"mh_face_{k}.jpg"); bpy.ops.render.render(write_still=True)
c = list(cs.values())[0]; hc = c.arm.matrix_world @ c.head_center
cam.location = (hc.x + 0.9, hc.y + 1.6, hc.z - 0.2); core.aim(cam, hc - __import__('mathutils').Vector((0, 0, 0.35))); cam.data.lens = 50
sc.render.filepath = os.path.join(out, "mh_back.jpg"); bpy.ops.render.render(write_still=True)
print("done", time.time() - t)
