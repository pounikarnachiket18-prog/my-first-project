import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
from lib import core, track, train
out = sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "/tmp/test.png"
view = sys.argv[sys.argv.index("--")+2] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--")+2 else "front"
sc = core.reset(res=(540, 960), samples=48)
w = sc.world.node_tree
sky = w.nodes.new("ShaderNodeTexSky"); sky.sky_type = "MULTIPLE_SCATTERING"
sky.sun_elevation = math.radians(25); sky.sun_rotation = math.radians(200)
bg = w.nodes["Background"]; w.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.08
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 1.6; sun.angle = math.radians(1.5)
so = bpy.data.objects.new("sun", sun); core.link(so); so.rotation_euler = (math.radians(65), 0, math.radians(200))
p = track.Path([(-80, 0, 0), (0, 0, 0), (80, 0, 0)])
track.build(p, 0, 160, stone_range=(60, 110), ohe=True)
g = core.prim("plane", "ground", loc=(0, 0, -0.5), scale=(200, 200, 1), mat=core.simple("grass", (0.05, 0.12, 0.03), rough=0.9))
t = train.Train(n_coaches=2)
t.place(p, 90)
if view == "front":
    core.camera(loc=(33, -8, 2.4), target=(19, 0, 2.3), lens=40)
elif view == "side":
    core.camera(loc=(0, -16, 2.2), target=(0, 0, 2.2), lens=35)
else:
    core.camera(loc=(26, -3.2, 0.45), target=(19, 0, 1.8), lens=24)
t0 = time.time(); core.render(out); print("RENDER_S", time.time() - t0)
