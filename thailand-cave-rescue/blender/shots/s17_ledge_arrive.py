"""S17 · A ledge about 4 km in. They climb out of the water, sit and huddle; the torches die one by one.
Wide high angle with a slow pull back."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, materials as M
from sets import ledge as LD
import bpy
DUR = 11.1
sc = core.reset(); core.set_range(DUR)
F = core.secs
LD.build()
ids = ["EK"] + [f"B{i:02d}" for i in range(1, 13)]
cs = human.cast(ids, dirt=0.35, lod=0)
spots = LD.spots()
r = random.Random(17)
order = list(range(13)); r.shuffle(order)
for k, i in enumerate(ids):
    sx, sy, sz = spots[order[k]]
    x0 = sx * 0.6 + r.uniform(-0.6, 0.6); y0 = 0.2 + r.uniform(-0.3, 0.2)
    t_arrive = 2.2 + k * 0.32 + r.uniform(0, 0.3)
    anim.hold(cs[i], 0, 0.01, anim.STAND)
    anim.walk(cs[i], 0.0, t_arrive, [(x0, y0, LD.slope_h(x0, y0)), ((x0 + sx) / 2, 2.4, LD.slope_h((x0 + sx) / 2, 2.4)), (sx, sy - 0.25, sz)],
              amp=0.8, tired=0.6, phase=r.random())
    p, drop = (anim.HUDDLE, anim.HUDDLE_DROP) if k % 3 == 0 else (anim.SIT_CROSS, anim.SIT_CROSS_DROP)
    anim.sit_down(cs[i], t_arrive + 0.05, t_arrive + 0.9, p, drop, hold_until=DUR)
    anim.breathe(cs[i], rate=0.3, amp=1.0)
torches = []
for i, e in (("EK", 200), ("B05", 150), ("B08", 150), ("B11", 130)):
    sp, bm = human.handheld_torch(cs[i], energy=e, spot=36, beam_len=3.0, beam_strength=0.09)
    pl = core.light('POINT', (0, 0, 0), e * 0.9, color=(1.0, 0.8, 0.55), size=0.4); pl.parent = sp; pl.location = (0, 0, -0.5)
    torches.append((sp, pl, bm, e))
# torches die one by one: flicker then off
for n, (sp, pl, bm, e) in enumerate(torches):
    td = 6.6 + n * 1.15
    bs = bm.data.materials[0].node_tree.nodes["BEAM_STRENGTH"].inputs[1]; b0 = bs.default_value
    seq = [(td - 0.01, 1.0), (td + 0.08, 0.3), (td + 0.16, 0.9), (td + 0.26, 0.15), (td + 0.34, 0.7), (td + 0.5, 0.0)]
    for lt, k0 in ((sp.data, e), (pl.data, e * 0.9)):
        lt.energy = k0; lt.keyframe_insert("energy", frame=F(0))
        for t, f in seq:
            lt.energy = k0 * f; lt.keyframe_insert("energy", frame=F(t))
    bs.keyframe_insert("default_value", frame=F(0))
    for t, f in seq:
        bs.default_value = b0 * f; bs.keyframe_insert("default_value", frame=F(t))
amb = core.light('AREA', (0, 3, 4.2), 160, color=(1.0, 0.78, 0.55), size=5, target=(0, 4.8, 1.5))
for t, e in ((6.6, 160), (7.1, 115), (8.25, 75), (9.4, 40), (10.55, 4)):
    amb.data.energy = e; amb.data.keyframe_insert("energy", frame=F(t))
cam = core.camera((0, -3, 3.4), lens=21)
core.key_cam(cam, 0.0, loc=(0.4, -2.6, 3.3), look=(0, 4.6, 1.2))
core.key_cam(cam, DUR, loc=(0.2, -5.2, 3.9), look=(0, 4.8, 1.3))
core.smooth_all(cam)
mode, pts = core.args()
core.render("S17", preview=(pts or [1.5, 5.5, 10.0]) if mode == "preview" else None)
