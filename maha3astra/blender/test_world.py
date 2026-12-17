import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from lib import core as C, look, vehicles as VH, world as Wd
t=time.time()
C.reset(); VH.clear_instances()
look.render_settings(samples=4)
mode = sys.argv[-2]
Wd.build("full", trucks=50)
cam = C.camera("Cam", 30)
if mode == "aerial":
    C.cam_key(cam, 1, (55, -60, 70), (55, 55, 0), lens=28)
elif mode == "road":
    C.cam_key(cam, 1, (-75, -14, 9), (-10, 25, 0), lens=24)
elif mode == "gate":
    C.cam_key(cam, 1, (60, 30, 1.6), (52, 10, 2.5), lens=26)
look.compositor()
print("build", time.time()-t)
bpy.context.scene.render.filepath = sys.argv[-1]
t=time.time(); bpy.ops.render.render(write_still=True); print("render", time.time()-t)
