"""S22 · Diver POV in zero visibility: brown silt, a gloved hand feeling along the guideline, the headlamp lighting only murk."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, cave, materials as M
from sets import flooded as FL
import bpy
from mathutils import Vector
DUR = 5.9
sc = core.reset(); core.set_range(DUR); F = core.secs
tun, vol, gl = FL.build(murk=1.0, span=(-4, 14), particles=1800)
# camera crawls along the line, close to it
P0 = Vector((0.05, -3.0, -0.75)); P1 = Vector((0.25, 2.6, -0.85))
cam = core.camera(tuple(P0), lens=20)
core.key_cam(cam, 0.0, loc=tuple(P0), look=(0.45, 6, -0.9))
core.key_cam(cam, DUR, loc=tuple(P1), look=(0.6, 11, -1.1))
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.03, rot_amp=1.2, freq=0.45)
# headlamp: a hard cone into the silt; most of it comes back as backscatter
hl = core.light('SPOT', (0, 0, 0), 900, color=(0.95, 0.97, 1.0), spot=32, blend=0.6, size=0.03, name="Headlamp")
hl.parent = cam; hl.location = (0.1, 0.15, 0)
FL.ambience(cam, energy=25)
from lib import human
FL.silt_glow(cam, strength=0.4)
# gloved hand: palm + fingers, slides forward along the line with a grip-release rhythm (camera-relative)
glove = M.plain((0.02, 0.02, 0.022), rough=0.45, coat=0.2, name="Glove")
root = bpy.data.objects.new("Hand", None); sc.collection.objects.link(root); root.parent = cam
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1); palm = bpy.context.object
palm.scale = (0.045, 0.02, 0.055); palm.parent = root; palm.data.materials.append(glove)
for i, x in enumerate((-0.03, -0.01, 0.01, 0.03)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.0085, depth=0.065, location=(x, 0.006, 0.075 - abs(x) * 0.4))
    fg = bpy.context.object; fg.parent = root; fg.data.materials.append(glove); fg.rotation_euler.x = math.radians(-25)
bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.01, depth=0.06, location=(-0.05, 0.0, 0.01)); th = bpy.context.object
th.parent = root; th.rotation_euler = (0, math.radians(50), 0); th.data.materials.append(glove)
bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.04, depth=0.3, location=(0, 0, -0.17)); wr = bpy.context.object
wr.parent = root; wr.data.materials.append(M.wetsuit())
root.rotation_euler = (math.radians(-80), 0, math.radians(-10))
t = 0.0
while t < DUR:
    for dt, loc in ((0.0, (0.16, -0.12, -0.42)), (0.55, (0.17, -0.1, -0.62)), (1.0, (0.16, -0.12, -0.42))):
        root.location = loc; root.keyframe_insert("location", frame=F(t + dt))
    t += 1.1
# exhaled bubbles drifting up past the lens
FL.bubbles(Vector((0.1, -2.6, -0.95)), 0.8, DUR, rate=1.2, seed=3)
FL.finish()
mode, pts = core.args()
sc.eevee.volumetric_tile_size = '4'
core.render("S22", preview=(pts or [2.0]) if mode == "preview" else None)
