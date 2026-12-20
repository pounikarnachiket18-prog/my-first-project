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
bpy.context.view_layer.update(); sc.frame_set(int(F(DUR / 2)))
hc = b.ffm.matrix_world.translation.copy()
# leak: small bubbles squeezing from the lower right edge of the skirt
FL.bubbles(b.ffm, 1.6, DUR, rate=8, rise=0.35, seed=5, size=(0.003, 0.009), name="Leak")
cam = core.camera((0, 0, 0), lens=50, dof=1.0, fstop=2.4)
core.key_cam(cam, 0.0, loc=(hc.x + 0.35, hc.y + 0.95, hc.z - 0.42), look=(hc.x, hc.y - 0.1, hc.z - 0.02), focus=1.1)
core.key_cam(cam, DUR, loc=(hc.x + 0.28, hc.y + 0.75, hc.z - 0.33), look=(hc.x, hc.y - 0.1, hc.z - 0.02), focus=0.88)
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.006, rot_amp=0.3, freq=0.4)
core.light('SPOT', (hc.x - 0.4, hc.y + 0.9, hc.z - 0.5), 200, color=(0.95, 0.97, 1.0), spot=40, blend=0.7, size=0.05, target=tuple(hc))
FL.ambience(cam, energy=18)
FL.finish()
mode, pts = core.args()
core.render("S45", preview=(pts or [3.5]) if mode == "preview" else None)
