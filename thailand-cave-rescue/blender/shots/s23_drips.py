"""S23 · Drinking drips from the rock. Side medium: a boy tips his head back under a stalactite and catches the drops; rack focus."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, materials as M, cave
from sets import ledge as LD
import bpy
DUR = 5.0
sc = core.reset(); core.set_range(DUR); F = core.secs
LD.build()
b = human.cast(["B03"], dirt=0.45, pale=0.1)["B03"]
x, y = 3.8, 6.3; z = LD.slope_h(x, y)
b.place((x, y, z - anim.KNEEL_DROP * b.H * b.drop_k * 1.9), rot_z=-40)
look_up = anim.merge(anim.HUDDLE, {"neck": (-26, 0, 0), "head": (-24, 0, 0), "chest": (-4, 0, 0), "upperarm.L": (18, 0, -10), "upperarm.R": (18, 0, 10), "forearm.L": (35, 0, 0), "forearm.R": (35, 0, 0)})
swallow = anim.merge(look_up, {"neck": (-6, 0, 0), "head": (-4, 0, 0)})
anim.pose(b, 0, look_up); anim.pose(b, 3.3, look_up); anim.pose(b, 4.0, swallow); anim.pose(b, DUR, swallow)
anim.face(b, 0.0, open=0.0); anim.face(b, 0.6, open=0.55); anim.face(b, 1.55, open=0.55); anim.face(b, 1.8, open=0.05)
anim.face(b, 2.6, open=0.5); anim.face(b, 3.1, open=0.5); anim.face(b, 3.4, open=0.0, worry=0.2)
anim.blink(b, 0, DUR, seed=4); anim.lids(b, 3.6, 30); anim.breathe(b, rate=0.3, amp=1.0)
anim.gaze(b, 0, pitch=20); anim.gaze(b, 3.3, pitch=20); anim.gaze(b, 4.0, pitch=0)
# where are the hands? evaluate and drop the drip right into them
sc.frame_set(int(F(1.5)))
dg = bpy.context.evaluated_depsgraph_get()
pb = b.arm.pose.bones
import mathutils
hh = b.arm.matrix_world @ pb["head"].head; ht = b.arm.matrix_world @ pb["head"].tail
fwd = mathutils.Vector((-0.68, -0.73, 0))
hc = hh + (ht - hh) * 0.28 + fwd * 0.085          # the open mouth
head = hh + (ht - hh) * 0.55
bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.006, location=(hc.x, hc.y, hc.z + 0.6))
dr = bpy.context.object; dr.name = "Drip"
dr.data.materials.append(M.plain((0.8, 0.9, 1.0), rough=0.0, coat=1.0, emit=(1.0, 0.8, 0.55), estr=1.2, name="DripFake"))
for t, zz, sc_ in ((1.05, hc.z + 0.6, 1), (1.45, hc.z + 0.01, 1), (1.5, hc.z, 0), (2.4, hc.z + 0.6, 0), (2.7, hc.z + 0.6, 1), (3.1, hc.z + 0.01, 1), (3.15, hc.z, 0)):
    dr.location.z = zz; dr.keyframe_insert("location", index=2, frame=F(t)); dr.scale = (sc_,) * 3; dr.keyframe_insert("scale", frame=F(t))
core.smooth_all(dr, 'LINEAR')
# the stalactite tip it falls from + a tiny splash ring of glints
bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.05, radius2=0.004, depth=0.5, location=(hc.x, hc.y, hc.z + 0.85), rotation=(math.pi, 0, 0))
bpy.context.object.data.materials.append(M.limestone((0.3, 0.27, 0.22), wet=0.9))
tl = hc + fwd * 0.9 + mathutils.Vector((0.35, 0, -0.25))
sp, pl = LD.ground_torch(tuple(tl), (hc.x, hc.y, hc.z + 0.25), energy=900, spot=60)
LD.bounce((hc.x, hc.y, hc.z), energy=70, size=2.5, height=1.8, back=1.2)
core.light('AREA', tuple(hc + fwd * 1.2 + mathutils.Vector((-0.8, 0.3, 0.8))), 14, color=(0.55, 0.62, 0.75), size=1.0, target=tuple(head))
mid = (hc * 0.5 + head * 0.5)
side = mathutils.Vector((0.73, -0.68, 0))
cpos = mid + side * 2.1 + fwd * 0.75 + mathutils.Vector((0, 0, -0.15))
cam = core.camera(tuple(cpos), lens=45, dof=1.4, fstop=2.2)
core.aim(cam, tuple(mid + mathutils.Vector((0, 0, 0.2))))
d_hands = (cam.location - hc).length; d_face = (cam.location - head).length
cam.data.dof.focus_distance = d_face + 0.25; cam.data.dof.keyframe_insert("focus_distance", frame=F(0.4))
cam.data.dof.focus_distance = d_face; cam.data.dof.keyframe_insert("focus_distance", frame=F(1.6))
core.handheld(cam, 0, DUR, amp=0.002, rot_amp=0.12, freq=0.5)
mode, pts = core.args()
core.render("S23", preview=(pts or [1.3, 4.0]) if mode == "preview" else None)
