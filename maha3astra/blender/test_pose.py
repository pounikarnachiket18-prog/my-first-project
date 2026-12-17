import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from lib import core as C, look, cast, chars
C.reset()
look.render_settings(samples=3)
look.world("night", 0.8)
look.sun("Key", (55, 0, 20), 4.0, "fff1dd")
look.sun("Fill", (60, 0, -140), 1.2, "a8b8ff", shadow=False)
C.box("floor", (40, 20, 0.1), (0, 0, -0.05), C.mat("floor", "b09670", rough=0.9))
P = {
 "waveR_up": dict(shR=(0, 150, 0), elR=(0, 0, 40), wrR=(0,0,0)), "waveR_side": dict(shR=(-30, 100, 0), elR=(0, 60, 0)),
 "point_fwdR": dict(shR=(-80, 10, 0), elR=(-10, 0, 0)),
 "chinR": dict(shR=(-55, 25, 0), elR=(-130, 0, 30), wrR=(0, 0, 0), shL=(-30,-10,0), elL=(-80,0,-30)),
 "give_cashR": dict(shR=(-55, 20, 25), elR=(-35, 0, 0)),
 "open_hands": dict(shL=(-30,-25,0), elL=(-60,0,-20), wrL=(0,-40,0), shR=(-30,25,0), elR=(-60,0,20), wrR=(0,40,0)),
 "torchR": dict(shR=(-75, 12, 0), elR=(-20, 0, 0)),
 "sit": dict(hipL=(-90,0,0), hipR=(-90,0,0), knL=(90,0,0), knR=(90,0,0), shL=(-40,0,0), elL=(-60,0,0), shR=(-40,0,0), elR=(-60,0,0)),
 "crouch": dict(hipL=(-115,-10,0), hipR=(-115,10,0), knL=(140,0,0), knR=(140,0,0), spine=(30,0,0), shR=(-60,0,0), elR=(-40,0,0)),
}
names = list(P)
for i, k in enumerate(names):
    r = cast.make("neeraj", name=f"N{i}", loc=((i-4)*1.15, 0, -0.4 if k=="sit" else (-0.45 if k=="crouch" else 0)), face=0)
    chars.stand(r, 1, P[k])
cam = C.camera("Cam", 50)
C.cam_key(cam, 1, (0, -14, 1.6), (0, 0, 1.0)); cam.data.lens=40
bpy.context.scene.render.filepath = sys.argv[-1]
bpy.ops.render.render(write_still=True)
