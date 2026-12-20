"""S48 · 8 July: each sedated boy, in a full-face mask, is guided out by a diver holding his harness. Underwater tracking."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, materials as M
from sets import flooded as FL
import bpy
from mathutils import Vector
DUR = 6.3
sc = core.reset(); core.set_range(DUR); F = core.secs
FL.build(murk=0.3, span=(-4, 14), particles=1200)
for o in [o for o in bpy.data.objects if o.name.startswith("Rock")]: bpy.data.objects.remove(o)
d = human.cast(["DIVER"])["DIVER"]
b = FL.rescue_boy("B10")
P = [(0.1, -0.5, -0.9), (0.25, 6.5, -1.15)]
anim.swim(d, 0.0, DUR, P, kick_period=1.4,
          arms_pose={"upperarm.L": (-5, 0, -12), "upperarm.R": (30, 0, 40), "forearm.R": (20, 0, 0), "forearm.L": (30, 0, 0)})
# the boy lies beside and just below the diver, held by the harness: same path, offset
anim.swim(b, 0.0, DUR, [(p[0] + 0.42, p[1] - 0.15, p[2] - 0.2) for p in P], kick_period=99,
          arms_pose={"upperarm.L": (0, 0, -6), "upperarm.R": (0, 0, 6), "forearm.L": (8, 0, 0), "forearm.R": (8, 0, 0)})
anim.hold(b, 0.01, DUR, anim.merge(anim.SWIM, {"thigh.L": (-5, 0, 3), "thigh.R": (-5, 0, -3), "shin.L": (-10, 0, 0), "shin.R": (-10, 0, 0),
                                               "upperarm.L": (0, 0, -6), "upperarm.R": (0, 0, 6), "forearm.L": (8, 0, 0), "forearm.R": (8, 0, 0)}))
anim.lids(b, 0, 58)
d.add_lamp_lights(energy=1500, spot=32, beam_len=5.0, beam_strength=0.035, color=(0.92, 0.98, 1.0))
FL.bubbles(d.arm, 0.2, DUR, rate=1.2, seed=8)
FL.bubbles(b.ffm, 0.6, DUR, rate=1.0, seed=9, size=(0.005, 0.015))
cam = core.camera((0, 0, 0), lens=28)
core.key_cam(cam, 0.0, loc=(0.6, 1.7, -1.3), look=(0.3, -0.5, -1.05))
core.key_cam(cam, DUR, loc=(0.6, 8.5, -1.5), look=(0.35, 6.0, -1.25))
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.02, rot_amp=0.5, freq=0.35)
FL.ambience(cam, energy=70)
FL.finish()
mode, pts = core.args()
core.render("S48", preview=(pts or [3.0]) if mode == "preview" else None)
