import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from lib import core as C, look, cast, chars
C.reset()
look.render_settings(samples=6, res=(1920, 1080))
look.world("night", 0.6)
look.sun("Key", (55, 0, 20), 4.0, "fff1dd")
look.sun("Fill", (60, 0, -140), 0.8, "a8b8ff", shadow=False)
g = C.box("floor", (40, 20, 0.1), (0, 0, -0.05), C.mat("floor", "b09670", rough=0.9))
roles = list(cast.CAST.keys())
n = len(roles)
for i, r in enumerate(roles):
    x = (i - (n - 1) / 2) * 0.9
    rig = cast.make(r, loc=(x, 0, 0), face=0)
    if r == "rathod":
        rig.brow(1, "angry")
cam = C.camera("Cam", 50)
import sys as _s
mode=_s.argv[-2]
if mode=="close": C.cam_key(cam, 1, (-2.2, -4.5, 1.75), (-2.2, 0, 1.6), lens=50)
else: C.cam_key(cam, 1, (0, -13, 1.4), (0, 0, 1.0), lens=50)
look.compositor()
bpy.context.scene.render.filepath = sys.argv[-1]
bpy.context.scene.frame_set(1)
bpy.ops.render.render(write_still=True)
