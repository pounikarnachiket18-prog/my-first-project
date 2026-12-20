"""S46 · Harris believed the boys might not survive the dive, but he went in anyway. Low, behind: he wades into the black sump under the floodlights."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M, cave
from sets import divebase as DB
import bpy
from mathutils import Vector
DUR = 8.2
sc = core.reset(); core.set_range(DUR); F = core.secs
DB.build()
h = human.cast(["HARRIS"], outfit_override="wetsuit")["HARRIS"]
pts = [(0.6, 1.2, DB.floor_h(0.6, 1.2)), (0.7, 3.4, DB.floor_h(0.7, 3.4)), (0.75, 5.0, DB.floor_h(0.75, 5.0))]
anim.walk(h, 0.0, 5.6, pts, amp=0.5, tired=0.2)
h.arm.keyframe_insert("location", frame=F(5.6))
h.arm.location.z = DB.WATER_Z - 1.7; h.arm.location.y = 6.0; h.arm.keyframe_insert("location", frame=F(DUR))
anim.hold(h, 5.6, DUR, anim.merge(anim.STAND, {"spine": (30, 0, 0), "upperarm.L": (40, 0, -10), "upperarm.R": (40, 0, 10)}))
lamps = h.add_lamp_lights(energy=900, spot=30, beam_len=4.0, beam_strength=0.05, color=(0.92, 0.98, 1.0))
w = bpy.data.objects["Sump"]
M.add_ring_ripple(w.data.materials[0], center=(0.75, 5.6), t0=5.0, speed=0.5, k=30, amp=0.1, decay=0.4)
cam = core.camera((0, 0, 0), lens=28)
core.key_cam(cam, 0.0, loc=(0.1, -2.6, 1.25), look=(0.7, 3.5, 0.7))
core.key_cam(cam, DUR, loc=(0.3, -1.6, 1.2), look=(0.8, 6.0, -0.2))
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.006, rot_amp=0.15, freq=0.3)
mode, pts_ = core.args()
core.render("S46", preview=(pts_ or [2.0, 7.0]) if mode == "preview" else None)
