import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from lib import core as C, look, vehicles as VH
C.reset(); VH.clear_instances()
look.render_settings(samples=6)
look.world("night", 0.7)
look.sun("Key", (55, 0, 35), 3.5, "fff1dd")
look.sun("Fill", (60, 0, -140), 1.0, "a8b8ff", shadow=False)
C.box("floor", (200, 200, 0.1), (0, 0, -0.05), C.mat("floor", "b09670", rough=0.9))
mode = sys.argv[-2]
if mode == "a":
    for i in range(6):
        VH.fleet_truck(i, f"T{i}", loc=((i-2.5)*3.6, 0, 0), heading=0, lights_on=(i%2==0))
    cam = C.camera("Cam", 35); C.cam_key(cam, 1, (9, 22, 5), (0, 0, 1.6))
elif mode == "b":
    for i in range(6, 12):
        VH.fleet_truck(i, f"T{i}", loc=((i-8.5)*3.6, 0, 0), heading=0)
    s = VH.police_suv("SUV", loc=(14, 4, 0), heading=-20)
    cam = C.camera("Cam", 35); C.cam_key(cam, 1, (9, 22, 5), (0, 0, 1.6))
else:
    for i in range(4):
        VH.fleet_truck(i, f"T{i}", loc=((i-1.5)*3.6, 0, 0), heading=0)
    cam = C.camera("Cam", 35); C.cam_key(cam, 1, (-8, -18, 6), (0, -2, 1.6))
look.compositor()
bpy.context.scene.render.filepath = sys.argv[-1]
bpy.ops.render.render(write_still=True)
