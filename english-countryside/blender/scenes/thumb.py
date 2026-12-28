"""YouTube thumbnail plate: old Henry close to the lens, the ring of oaks and the empty place behind him (set of shot 01r).
usage: WIDE=1 thumb.py OUT.png rx ry spp"""
import sys, os, bpy, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from mathutils import Vector
from lib import anim as an, characters as ch, cast, sets as S
from scenes import film as F
out, rx, ry, spp = os.path.abspath(sys.argv[1]), *map(int, sys.argv[2:5])
keep = {}; build = ch.build
def grab(c, *a, **k): r = build(c, *a, **k); keep["A"] = r; return r
ch.build = grab; sky = S.sky
def grabsky(*a, **k): keep["sk"] = sky(*a, **k); return keep["sk"]
S.sky = grabsky
s, kw = F.setup("01r"); A = keep["A"]; s.frame_set(250)
for o in (A["rig"], s.camera): o.animation_data_clear()
P = an.Pose(A["rig"]); A["rig"].matrix_world = F.wm(.31, 40.2, -14)
an.stand(P, lean=3, breath=.3, sway=0); [an.rest_arm(P, sd, fwd=.02, out=.06, bend=.25) for sd in "LR"]; an.head_look(P, yaw=-4, pitch=-5, roll=2, eyes=(0, 0)); P.key(250)
F.face(A, eyebrows_left_inner_up=.9, eyebrows_right_inner_up=.9, mouth_corner_puller=.35)
cam = s.camera; cam.rotation_mode = 'QUATERNION'; c = Vector((0, 39.40, 1.66)); t = Vector((.02, 40.2, 1.62)); cam.location = c; cam.rotation_quaternion = (t-c).to_track_quat('-Z', 'Y'); cam.data.animation_data_clear(); cam.data.lens = 30
d = cam.data.dof; d.focus_object = None; d.focus_distance = .80; d.aperture_fstop = 11
S.aim_sun(keep["sk"], 228, 40); keep["sk"]["sun"].data.color = (1, .90, .76); F.fill(cam, 1.5); bpy.data.lights["Fill"].color = (1, .96, .92); S.render(rx, ry, spp, threads=0, **kw); s.render.use_motion_blur = False
s.render.filepath = out; bpy.ops.render.render(write_still=True)
