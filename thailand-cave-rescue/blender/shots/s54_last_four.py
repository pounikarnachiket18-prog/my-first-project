"""S54 · 10 July: the last four, three SEALs and their doctor, surface at the dive base. Water level, floodlights behind."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M, cave
from sets import divebase as DB
import bpy
from mathutils import Vector
DUR = 5.7
sc = core.reset(); core.set_range(DUR); F = core.secs
DB.build()
ds = human.cast(["SEAL", "SEAL#2", "SEAL#3", "SEAL#4"])
for k, c in enumerate(ds.values()):
    x = -1.2 + k * 0.8; y = 6.2 + (k % 2) * 0.6
    c.place((x, y, DB.WATER_Z - 2.0), rot_z=(k - 1.5) * 14)
    t0 = 0.4 + k * 0.7
    c.arm.keyframe_insert("location", index=2, frame=F(t0))
    c.arm.location.z = DB.WATER_Z - 1.45; c.arm.keyframe_insert("location", index=2, frame=F(t0 + 0.9))
    c.arm.location.z = DB.WATER_Z - 1.4; c.arm.keyframe_insert("location", index=2, frame=F(DUR))
    up = anim.merge(anim.STAND, {"upperarm.L": (35, 0, -20), "upperarm.R": (35, 0, 20), "forearm.L": (40, 0, 0), "forearm.R": (40, 0, 0), "head": (-10, 0, 0)})
    anim.hold(c, 0, DUR, up)
    c.add_lamp_lights(energy=350, spot=34, beams=False, beam_len=3.0, beam_strength=0.04, color=(0.92, 0.98, 1.0))
    for o in c.objects():
        if o.type == 'LIGHT': o.data.specular_factor = 0.0     # lamps sit just above the water: their highlights read as glowing domes
    M.add_ring_ripple(bpy.data.objects["Sump"].data.materials[0], center=(x, y), t0=t0 + 0.5, speed=0.45, k=35, amp=0.07, decay=0.6)
cam = core.camera((0, 0, 0), lens=35)
core.key_cam(cam, 0.0, loc=(0.3, 3.5, DB.WATER_Z + 0.2), look=(0.0, 7.0, DB.WATER_Z + 0.35))
core.key_cam(cam, DUR, loc=(0.2, 3.75, DB.WATER_Z + 0.24), look=(0.0, 7.0, DB.WATER_Z + 0.4))
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.008, rot_amp=0.2, freq=0.4)
core.light('AREA', (0, 3.6, 2.0), 110, color=(1.0, 0.9, 0.75), size=4, target=(0, 6.5, -0.3))
mode, pts_ = core.args()
core.render("S54", preview=(pts_ or [4.5]) if mode == "preview" else None)
