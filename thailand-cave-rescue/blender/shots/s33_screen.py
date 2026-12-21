"""S33 · News of survival goes round the world; families cheer at a screen under a tent. Experts know the hardest part is next.
Slow push over silhouetted heads towards the screen's glow."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M, cave
from sets import camp as CP, entrance as EN
import bpy
from mathutils import Vector
DUR = 7.1
sc = core.reset(); core.set_range(DUR); F = core.secs
d = CP.build(night=True, rain=False, crowd_n=60, dur=DUR, trees=160, ambulances=0)
# screen under the near-left tent
sx, sy = -7.0, -13.0; z0 = EN.ground_h(sx, sy)
bpy.ops.mesh.primitive_plane_add(size=1, location=(sx, sy + 1.2, z0 + 1.45), rotation=(math.radians(90), 0, 0)); scr = bpy.context.object
scr.scale = (1.6, 0.9, 1); scr.name = "Screen"
g = M.G("ScreenMat"); tc = g.n("ShaderNodeTexCoord")
wv = g.n("ShaderNodeTexWave"); wv.inputs['Scale'].default_value = 1.2; g.l(tc.outputs['Generated'], wv.inputs['Vector'])
rp = g.ramp(wv.outputs['Fac'], [(0.0, (0.05, 0.12, 0.3)), (0.6, (0.25, 0.45, 0.8)), (1.0, (0.85, 0.9, 1.0))])
em = g.n("ShaderNodeEmission"); g.l(rp.outputs[0], em.inputs[0]); em.inputs[1].default_value = 6.0
scr.data.materials.append(g.done(em))
glow = core.light('AREA', (sx, sy + 1.1, z0 + 1.45), 160, color=(0.6, 0.75, 1.0), size=1.6, target=(sx, sy - 3, z0 + 1.4))
for t, e in ((0, 160), (1.5, 210), (2.0, 140), (3.5, 190), (5.0, 150), (DUR, 170)):
    glow.data.energy = e; glow.data.keyframe_insert("energy", frame=F(t))
fam = W.crowd((sx, sy - 2.2, z0), (1.6, 1.2), 14, seed=44, hfn=EN.ground_h, name="Fam")
for o in fam: o.rotation_euler.z = math.radians(180 + random.Random(o.name).uniform(-25, 25))   # facing the screen, backs to camera
# cheer: a few heads bob up
for k, o in enumerate(fam[::2]):
    z = o.location.z
    for t, dz in ((0.6, 0), (1.0, 0.12), (1.4, 0), (1.8, 0.1), (2.3, 0), (4.0, 0)):
        o.location.z = z + dz; o.keyframe_insert("location", index=2, frame=F(t + k * 0.05))
# night: the camp floods are dimmed so the screen's blue glow is what lights the families (no flat grey figures)
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.name.startswith(("Flood", "SkyGlow")): o.data.energy *= 0.3
cam = core.camera((0, 0, 0), lens=50, dof=12.0, fstop=4)
core.key_cam(cam, 0.0, loc=(sx + 1.7, sy - 13.5, z0 + 2.0), look=(sx, sy + 1.0, z0 + 1.3), focus=14.0)
core.key_cam(cam, DUR, loc=(sx + 1.4, sy - 10.5, z0 + 1.9), look=(sx, sy + 1.0, z0 + 1.3), focus=11.0)
core.smooth_all(cam)
CP.finish(night=True)
mode, pts = core.args()
core.render("S33", preview=(pts or [3.0]) if mode == "preview" else None)
