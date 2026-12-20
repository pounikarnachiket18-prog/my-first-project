"""S16 · They push deeper. Handheld follow behind the group; a few small torches, warm."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, cave, materials as M, world as W
from sets import dry_tunnel as DT
import bpy
DUR = 6.1
sc = core.reset(); core.set_range(DUR)
F = core.secs
DT.build(narrow=0.35, wet=0.5)
ids = ["EK", "B05", "B01", "B08", "B11", "B03"]
cs = human.cast(ids, dirt=0.3)
r = random.Random(4)
for k, i in enumerate(ids):
    y0 = 1.0 + (len(ids) - k) * 0.9 + r.uniform(-0.2, 0.2); x0 = r.uniform(-0.35, 0.35)
    y1 = y0 + 5.5
    pts = [(x0, y0, DT.gz(x0, y0)), (x0 * 0.5, (y0 + y1) / 2, DT.gz(x0 * 0.5, (y0 + y1) / 2)), (x0, y1, DT.gz(x0, y1))]
    anim.walk(cs[i], 0, DUR, pts, amp=0.85, tired=0.2, phase=r.random())
for i, e in (("EK", 520), ("B05", 320), ("B11", 300)):
    sp, bm = human.handheld_torch(cs[i], energy=e, spot=34, beam_len=4.0, beam_strength=0.1)
    pl = core.light('POINT', (0, 0, 0), e * 0.35, color=(1.0, 0.8, 0.55), size=0.4); pl.parent = sp; pl.location = (0, 0, -0.8)
bounce = core.light('POINT', (0, 8, 1.0), 40, color=(1.0, 0.75, 0.5), size=1.0)
bounce.keyframe_insert('location', frame=F(0)); bounce.location = (0, 13, 1.0); bounce.keyframe_insert('location', frame=F(DUR))
cam = core.camera((0, -1.5, 1.2), lens=28)
core.key_cam(cam, 0.0, loc=(0.1, -1.8, 1.25), look=(0.0, 8, 0.7))
core.key_cam(cam, DUR, loc=(-0.05, 3.6, 1.15), look=(0.0, 14, 0.6))
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.03, rot_amp=0.9, freq=0.9)
# the follower's own torch, just below the lens
ft = core.light('SPOT', (0, 0, 0), 180, color=(1.0, 0.85, 0.65), spot=45, blend=0.7, size=0.05); ft.parent = cam; ft.location = (0.15, -0.25, 0); ft.rotation_euler = (math.radians(-6), 0, 0)
mode, pts = core.args()
core.render("S16", preview=(pts or [0.5, 5.5]) if mode == "preview" else None)
