"""S27 · Rick Stanton and John Volanthen push on through the flooded passages, laying guideline from a reel. Underwater tracking beside."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, materials as M
from sets import flooded as FL
import bpy
from mathutils import Vector
DUR = 8.7
sc = core.reset(); core.set_range(DUR); F = core.secs
tun, vol, gl = FL.build(murk=0.25, span=(-4, 16), line=False, particles=1200)
dv = human.cast(["DIVER", "DIVER#2"])
lead, back = dv["DIVER"], dv["DIVER#2"]
arms_reel = {"upperarm.L": (-5, 0, -12), "upperarm.R": (60, 0, 10), "forearm.L": (30, 0, 0), "forearm.R": (40, 0, 0)}
anim.swim(lead, 0.0, DUR, [(0.1, 1.0, -1.0), (0.2, 7.5, -1.25)], kick_period=1.5, arms_pose=arms_reel)
anim.swim(back, 0.0, DUR, [(-0.25, -1.4, -0.85), (0.0, 5.2, -1.1)], kick_period=1.35,
          arms_pose={"upperarm.L": (-5, 0, -12), "upperarm.R": (-5, 0, 12), "forearm.L": (30, 0, 0), "forearm.R": (30, 0, 0)})
for d in (lead, back):
    d.add_lamp_lights(energy=1600, spot=30, beam_len=6.0, beam_strength=0.035, color=(0.92, 0.98, 1.0))
# the reel in the lead diver's right hand and the line paying out from a tie-off behind
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.06, depth=0.05); reel = bpy.context.object; reel.name = "Reel"
reel.data.materials.append(M.plain((0.85, 0.4, 0.05), rough=0.4, name="ReelOrange"))
reel.parent = lead.arm; reel.parent_type = 'BONE'; reel.parent_bone = "hand.R"; reel.location = (0, 0.06, 0); reel.rotation_euler = (0, 0, math.radians(90))
anchor = Vector((0.6, -3.5, -1.55))
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.0035, depth=1.0); line = bpy.context.object; line.name = "LaidLine"
line.data.materials.append(M.plain((0.9, 0.9, 0.85), rough=0.6, name="LineWhite"))
me = line.data
for v in me.vertices: v.co.z += 0.5          # origin at one end, extends +Z
line.location = anchor
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    hp = reel.matrix_world.translation
    d = hp - anchor
    line.rotation_mode = 'QUATERNION'
    line.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    line.scale = (1, 1, d.length)
    line.keyframe_insert("rotation_quaternion", frame=f); line.keyframe_insert("scale", frame=f)
FL.bubbles(lead.arm, 0.3, DUR, rate=1.1, seed=2)
cam = core.camera((0, 0, 0), lens=20)
core.key_cam(cam, 0.0, loc=(-1.1, -0.9, -0.55), look=(0.2, 2.4, -1.1))
core.key_cam(cam, DUR, loc=(-1.05, 4.6, -0.75), look=(0.25, 8.0, -1.3))
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.02, rot_amp=0.5, freq=0.35)
FL.ambience(cam, energy=60)
FL.finish()
mode, pts = core.args()
core.render("S27", preview=(pts or [4.0]) if mode == "preview" else None)
