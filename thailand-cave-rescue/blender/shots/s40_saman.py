"""S40 · 6 July: former Navy SEAL Saman Kunan, placing air tanks along the route, ran out of air on the way back. Respectful: he swims away carrying tanks; his light fades. No depiction of death."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, materials as M, world as W
from sets import flooded as FL
import bpy
from mathutils import Vector
DUR = 11.7
sc = core.reset(); core.set_range(DUR); F = core.secs
FL.build(murk=0.35, span=(-4, 20), particles=1300)
s = human.cast(["SAMAN"])["SAMAN"]
anim.swim(s, 0.0, DUR, [(0.0, 0.5, -1.0), (0.3, 5.0, -1.15), (-0.2, 10.5, -1.35)], kick_period=1.6,
          arms_pose={"upperarm.L": (-5, 0, -12), "upperarm.R": (20, 0, 18), "forearm.L": (30, 0, 0), "forearm.R": (40, 0, 0)})
for k in range(2):
    t = W.scuba_tank((0, 0, 0), color=(0.62, 0.62, 0.6), name=f"Carry{k}")
    t.parent = s.arm; t.parent_type = 'BONE'; t.parent_bone = "forearm.R"
    t.location = (0.06 * (k * 2 - 1), 0.1, 0.08); t.rotation_euler = (0, 0, 0)
lamps = s.add_lamp_lights(energy=1500, spot=30, beam_len=6.0, beam_strength=0.07, color=(0.92, 0.98, 1.0))
# the light lingers, then fades out with him
for lo in lamps:
    lo.data.keyframe_insert("energy", frame=F(6.5)); lo.data.energy = 0; lo.data.keyframe_insert("energy", frame=F(10.8))
for m in bpy.data.materials:
    if m.name.startswith("Beam_"):
        n = m.node_tree.nodes["BEAM_STRENGTH"].inputs[1]
        n.keyframe_insert("default_value", frame=F(6.5)); n.default_value = 0; n.keyframe_insert("default_value", frame=F(10.8))
cam = core.camera((0, 0, 0), lens=35)
core.key_cam(cam, 0.0, loc=(-0.4, -0.9, -0.85), look=(0.0, 2.0, -1.1))
core.key_cam(cam, DUR, loc=(-0.2, -3.2, -0.85), look=(0.0, 8.0, -1.25))
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.012, rot_amp=0.25, freq=0.25)
amb = FL.ambience(cam, energy=150)
core.light('AREA', (0, 4, 0.4), 90, color=(0.55, 0.6, 0.42), size=4, target=(0, 4, -1.5))
amb.data.keyframe_insert("energy", frame=F(7.0)); amb.data.energy = 8; amb.data.keyframe_insert("energy", frame=F(11.2))
FL.bubbles(s.arm, 0.4, 7.5, rate=1.0, seed=7)
FL.finish()
mode, pts = core.args()
core.render("S40", preview=(pts or [2.0, 9.5]) if mode == "preview" else None)
