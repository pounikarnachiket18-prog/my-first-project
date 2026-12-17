import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from lib import core as C, look, vehicles as VH, world as Wd
C.reset(); VH.clear_instances()
sc = look.render_settings(samples=4)
f = int(sys.argv[-3])
t=time.time()
Wd.build("full", trucks=50, f0=0, f1=120)
cam = C.camera("Cam", 30)
mode = sys.argv[-2]
if mode == "close": C.cam_key(cam, f, (-33, 13, 3.2), (-40, 23, 1.2), lens=28)
elif mode == "s01": C.cam_key(cam, f, (-70, -13, 6.5), (-45, 18, 2), lens=24)
look.compositor()
print("build", time.time()-t)
sc.frame_set(f)
sc.render.filepath = sys.argv[-1]
t=time.time(); bpy.ops.render.render(write_still=True); print("render", time.time()-t)
