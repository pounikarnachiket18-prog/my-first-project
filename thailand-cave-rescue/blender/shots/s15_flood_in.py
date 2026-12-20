"""S15 · Water seeps in and swallows the path behind them. Ground-level dolly back over footprints; cool residual light."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, cave, materials as M, world as W
from sets import dry_tunnel as DT
import bpy
DUR = 6.7
sc = core.reset(); core.set_range(DUR)
F = core.secs
DT.build(wet=0.8)
r = random.Random(3)
prints = []
for k in range(26):
    y = 0.6 + k * 0.36; x = (0.13 if k % 2 else -0.13) + r.uniform(-0.04, 0.04) + 0.1 * math.sin(y * 0.3)
    prints.append((x, y, DT.gz(x, y) + 0.004))
DT.footprints(prints)
w = cave.water_plane(-0.5, size=(6, 50), center=(0, 16), color=(0.12, 0.09, 0.05), speed=0.18, ripple=4)
w.location.z = -0.52; w.keyframe_insert("location", index=2, frame=F(0))
w.location.z = -0.2; w.keyframe_insert("location", index=2, frame=F(DUR))
core.smooth_all(w, 'LINEAR')
cave.particles((0, 4, 0.6), (2.0, 10, 1.4), count=300, seed=9, radius=(0.001, 0.003), color=(0.6, 0.65, 0.7), drift=(0, -0.01, 0.0), glow=0.03)
core.light('AREA', (0.2, 14, 1.4), 40, color=(0.55, 0.7, 0.9), size=1.5, target=(0, 4, -0.3))
# a dropped torch lying in the mud further in, raking light back along the floor
core.light('SPOT', (0.35, 10.5, DT.gz(0.35, 10.5) + 0.12), 260, color=(0.75, 0.85, 1.0), spot=55, blend=0.6, size=0.05, target=(0.0, 0.0, -0.35))
core.light('AREA', (0, 5, 1.3), 55, color=(0.5, 0.6, 0.75), size=3.0, target=(0, 5, -0.5))
core.light('POINT', (0, 2, 0.8), 6, color=(0.5, 0.6, 0.8), size=0.5)
cam = core.camera((0, 0.5, -0.15), lens=24)
core.key_cam(cam, 0.0, loc=(0.05, 3.8, -0.12), look=(0.1, 12, -0.2))
core.key_cam(cam, DUR, loc=(0.0, 0.6, -0.05), look=(0.0, 10, -0.15))
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.004, rot_amp=0.15, freq=0.3)
mode, pts = core.args()
core.render("S15", preview=(pts or [0.5, 6.3]) if mode == "preview" else None)
