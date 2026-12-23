import sys, os, bpy, math, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lib import sets as S
bpy.ops.wm.read_factory_settings(use_empty=True); v, out, rx, ry, spp = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); t = time.time()
if v == "ots":   # over the bench toward Wren Hill
    S.heart_garden((0, -3.2), view=(0, -4.2, 0, 32)); S.camera((.9, -4.3, 1.35), (.05, 8, 2.1), 34, 2.8, 4.4)
elif v == "aerial":
    S.heart_garden((0, 0), detail=.6, near_r=4, carpet=True); S.camera((0, -150, 175), (0, 25, 0), 40)
S.bench((0, 0, 0), math.pi); S.country(); S.tower((6, S.HILL[1]-8, float(S.height(6, S.HILL[1]-8))-1), 1.5)
sk = S.sky("golden"); S.aim_sun(sk, -62, 19); S.haze(1500 if v == 'ots' else 2600, (.84, .74, .64), .60)
S.render(rx, ry, spp, out); print("built", time.time()-t); bpy.ops.render.render(write_still=True); print("total", time.time()-t)
