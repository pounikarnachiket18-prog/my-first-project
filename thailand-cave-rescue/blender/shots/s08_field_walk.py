"""S08 · Twelve boys walk off the pitch after practice. Side tracking at hip height, warm backlight."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M
from sets import field
import bpy
from mathutils import Vector

DUR = 4.3
sc = core.reset(); core.set_range(DUR)
F = core.secs
h, sun = field.build(sun_elev=10, sun_from=90)

ids = [f"B{i:02d}" for i in range(1, 13)]
cs = human.cast(ids, dirt=0.15)
rnd = random.Random(8)
# loose group along the touchline heading +X toward the road
for k, i in enumerate(ids):
    row, col = divmod(k, 4)
    x0 = -9 + col * 1.6 + rnd.uniform(-0.4, 0.4) - row * 0.9
    y0 = -18.5 + row * 1.3 + rnd.uniform(-0.25, 0.25)
    sp = rnd.uniform(1.05, 1.25)
    anim.walk(cs[i], 0, DUR, [(x0, y0, 0.16), (x0 + sp * DUR, y0 + rnd.uniform(-0.3, 0.3), 0.16)], amp=1.0, phase=rnd.random())
    anim.blink(cs[i], 0, DUR, seed=k)
    anim.face(cs[i], 0.0, smile=rnd.uniform(0.2, 0.6))
    anim.gaze(cs[i], 0.0, yaw=rnd.uniform(-20, 20))
# B03 bounces a ball in front of himself as he walks
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=0.11)
ball = bpy.context.object; ball.name = "Ball"
g = M.G("BallMat"); co = g.coord("Object")
vor = g.n("ShaderNodeTexVoronoi", i_Scale=3.0); g.l(co, vor.inputs['Vector'])
col = g.ramp(vor.outputs['Distance'], [(0.25, (0.02, 0.02, 0.02)), (0.3, (0.85, 0.85, 0.82))])
b = g.bsdf(Roughness=0.4); g.l(col.outputs[0], b.inputs['Base Color']); ball.data.materials.append(g.done(b))
ball.parent = cs["B03"].arm
t = 0.0
while t <= DUR:
    for dt, z in ((0.0, 0.25), (0.3, 0.95)):
        ball.location = (0.05, -0.42, z); ball.keyframe_insert("location", frame=F(t + dt))
    ball.rotation_euler.x = t * 6; ball.keyframe_insert("rotation_euler", index=0, frame=F(t))
    t += 0.6
field.finish()

cam = core.camera((0, -26, 1.0), lens=50, dof=8.0, fstop=4)
core.key_cam(cam, 0.0, loc=(-5.5, -26.5, 0.95), look=(-5.0, -18, 0.9), focus=8.0)
core.key_cam(cam, DUR, loc=(-0.3, -26.5, 0.95), look=(0.3, -18, 0.9), focus=8.0)
core.smooth_all(cam); core.handheld(cam, 0, DUR, amp=0.008, rot_amp=0.25, freq=0.5)
cam.data.clip_end = 6000

mode, pts = core.args()
core.render("S08", preview=(pts or [0.5, 3.8]) if mode == "preview" else None)
