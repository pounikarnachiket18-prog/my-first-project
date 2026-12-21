"""S45 · If the mask slips, water gets in. Macro underwater: a sleeping boy's full-face mask; a thread of bubbles leaks at the seal."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, anim, materials as M
from sets import flooded as FL
import bpy
from mathutils import Vector
DUR = 6.1
sc = core.reset(); core.set_range(DUR); F = core.secs
FL.build(murk=0.5, span=(-4, 12), particles=900, line=False)
b = FL.rescue_boy("B06")
lie = anim.merge(anim.SWIM, {"upperarm.L": (0, 0, -8), "upperarm.R": (0, 0, 8), "forearm.L": (10, 0, 0), "forearm.R": (10, 0, 0), "head": (-10, 0, 0), "neck": (-10, 0, 0)})
# drifting slowly, prone, lying along +Y with a gentle bob
b.arm.rotation_mode = 'XYZ'
for t, y, z in ((0, 2.0, -1.05), (DUR / 2, 2.35, -1.0), (DUR, 2.7, -1.04)):
    b.place((0.0, y - 0.5 * b.H, z), rot_z=180); b.arm.rotation_euler.x = math.radians(90)
    b.arm.keyframe_insert("location", frame=F(t)); b.arm.keyframe_insert("rotation_euler", frame=F(t))
anim.hold(b, 0, DUR, lie)
anim.lids(b, 0, 58)
def mask_at(t):
    sc.frame_set(int(F(t))); bpy.context.view_layer.update(); return b.ffm.matrix_world.translation.copy()
h0, hc, h1 = mask_at(0), mask_at(DUR / 2), mask_at(DUR)
# leak: a thread of bubbles squeezing from the edge of the skirt (big enough to read at this distance)
FL.bubbles(b.ffm, 1.4, DUR, rate=16, rise=0.35, seed=5, size=(0.006, 0.016), name="Leak")
# the camera drifts with the boy (he moves ~0.7 m along +Y), pushing in slightly: the mask stays framed and in focus
cam = core.camera((0, 0, 0), lens=50, dof=1.0, fstop=2.8)
core.key_cam(cam, 0.0, loc=(h0.x + 0.38, h0.y + 0.98, h0.z - 0.42), look=(h0.x, h0.y - 0.08, h0.z - 0.02), focus=1.12)
core.key_cam(cam, DUR, loc=(h1.x + 0.32, h1.y + 0.82, h1.z - 0.36), look=(h1.x, h1.y - 0.08, h1.z - 0.02), focus=0.95)
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.005, rot_amp=0.25, freq=0.4)
core.light('SPOT', (hc.x - 0.4, hc.y + 0.9, hc.z - 0.5), 200, color=(0.95, 0.97, 1.0), spot=40, blend=0.7, size=0.05, target=tuple(hc))
FL.ambience(cam, energy=18)
FL.finish()
mode, pts = core.args()
core.render("S45", preview=(pts or [3.5]) if mode == "preview" else None)
