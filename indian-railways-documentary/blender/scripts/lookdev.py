"""Quick turntable-style stills of the assets for inspection.

python3 lookdev.py <view> <out.jpg>   views: nose, side, bogie, cabinet, detector
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from lib_core import *
import assets_track as T
import assets_train as TR
import assets_env as E

view, out = sys.argv[-2], sys.argv[-1]
clear_scene()
build_materials()
sky_world(40, 210, 0.35, 3.5)
E.ground()
E.scatter(E.random_points(60, (-150, 150), (12, 200), 1), 'tree')
E.scatter(E.random_points(40, (-150, 150), (-200, -14), 2), 'tree')
T.ohe_line(-80, 80)
T.track_section(-60, 40, rock_x=(-14, 14), rock_count=20000)
tr, ax = TR.vande_bharat(3)
tr.location.x = 6.0
cab = T.axle_cabinet((2.0, -3.3, 0.0))
det, gl = T.axle_detector(1.0, 0.0, -1)
T.cable([gl, (gl.x - 0.2, gl.y - 0.15, -0.04), (gl.x, -2.0, -0.05), (1.5, -2.9, -0.04), (2.0, -3.17, 0.2), (2.0, -3.17, 0.33)], 0.012)
V = {
    "nose": ((16, -10, 2.0), (3, 0, 1.8), 32),
    "side": ((-8, -16, 2.0), (-8, 0, 2.2), 40),
    "bogie": ((-12.0, -3.2, 0.55), (-15.5, 0, 0.75), 30),
    "cabinet": ((2.2, -5.6, 0.55), (2.0, -3.3, 0.7), 40),
    "detector": ((0.4, -1.5, 0.45), (1.0, -0.85, 0.12), 40),
}
loc, tgt, lens = V[view]
camera(loc, tgt, lens)
render_settings(pct=30, samples=12)
bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True)
