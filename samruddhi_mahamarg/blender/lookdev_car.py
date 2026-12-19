"""Look-dev test renders of the hero car (rear chase + front 3/4) on a simple expressway patch."""
import bpy, os, math, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUTDIR = os.path.join(ROOT, "renders/lookdev")
os.makedirs(OUTDIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
with bpy.data.libraries.load(os.path.join(HERE, "car.blend")) as (src, dst):
    dst.collections = ["HeroCar"]
sc.collection.children.link(dst.collections[0])

def mat(name, rgb, rough=0.8):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    return m

def box(name, loc, size, m):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name = name; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    o.data.materials.append(m); return o

asphalt = mat("asphalt", (0.055, 0.057, 0.062), 0.9)
grass = mat("grass", (0.16, 0.42, 0.06), 0.95)
white = mat("paint_white", (0.85, 0.85, 0.85), 0.6)
yellow = mat("paint_yellow", (0.85, 0.62, 0.02), 0.6)
concrete = mat("concrete", (0.62, 0.6, 0.56), 0.85)

box("grass", (0, 0, -0.05), (400, 800, 0.1), grass)
box("road", (0, 0, 0.0), (15.0, 800, 0.04), asphalt)            # 3 lanes x 3.75 + shoulders
for x in (-1.875, 1.875):
    for k in range(-60, 60):
        box("dash", (x, k * 12, 0.025), (0.15, 4.5, 0.01), white)
box("edgeL", (-5.75, 0, 0.025), (0.15, 800, 0.01), yellow)
box("edgeR", (5.75, 0, 0.025), (0.15, 800, 0.01), white)
box("barrier", (-7.4, 0, 0.45), (0.5, 800, 0.9), concrete)       # median crash barrier

sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.2; sun.angle = math.radians(1.5)
so = bpy.data.objects.new("sun", sun); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(50), math.radians(10), math.radians(150))

w = bpy.data.worlds.new("sky"); sc.world = w; w.use_nodes = True
nt = w.node_tree
sky = nt.nodes.new("ShaderNodeTexSky")
try:
    sky.sky_type = "MULTIPLE_SCATTERING"
except Exception:
    pass
sky.sun_elevation = math.radians(40); sky.sun_rotation = math.radians(150)
nt.links.new(sky.outputs["Color"], nt.nodes["Background"].inputs["Color"])
nt.nodes["Background"].inputs["Strength"].default_value = 0.12

r = sc.render
r.engine = "CYCLES"
sc.cycles.device = "CPU"; sc.cycles.samples = int(os.environ.get("SAMPLES", 48))
sc.cycles.use_denoising = True
r.resolution_x, r.resolution_y = 720, 1280
r.resolution_percentage = int(os.environ.get("PCT", 75))
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
sc.camera = cam

def shoot(name, loc, target, lens):
    cam.location = loc; cam.data.lens = lens
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    r.filepath = os.path.join(OUTDIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("wrote", r.filepath)

shoot("car_rear_chase", (0.0, -9.5, 2.4), (0, 2.0, 0.6), 30)
shoot("car_front_34", (4.6, 5.6, 1.25), (0, 0.4, 0.55), 32)
shoot("car_rear_34_low", (-2.6, -6.2, 0.9), (0, -0.6, 0.55), 35)
