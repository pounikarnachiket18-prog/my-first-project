"""S04 · Reveal: an enormous chamber; a tiny figure stands at the edge of a single torch's light."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, cave, human, anim, materials as M
import bpy
from mathutils import Vector

DUR = 5.6
sc = core.reset(); core.set_range(DUR)
F = core.secs
core.set_world_color((0.0, 0.0, 0.0), 0.0)

ch = cave.chamber((0, 0, 0), size=(72, 52, 26), seed=44, stalactites=45, rough=1.1)
ledge = cave.rock((9, 7, -5.2), size=7.0, seed=12, squash=0.45, name="Ledge", mat=M.limestone((0.17, 0.145, 0.12), wet=0.8))
for i in range(9):
    r = random.Random(i)
    cave.rock((r.uniform(-25, 25), r.uniform(-18, 18), -5.0), size=r.uniform(1.0, 3.5), seed=100 + i, squash=0.5)
w = cave.water_plane(-4.1, size=(70, 50), color=(0.02, 0.03, 0.032), speed=0.04, ripple=1.5)

# the figure: coach Ek, torch in the right hand pointed at the ground ahead
ek = human.cast(["EK"], dirt=0.3)["EK"]
gx, gy = 8.2, 6.0
gz = core.ground(gx, gy, ignore=("EK",))
ek.place((gx, gy, gz), rot_z=215)
print('EK ground z', gz)
torch_pose = merge = anim.merge(anim.STAND_TIRED, {"upperarm.R": (38, 0, 6), "forearm.R": (28, 0, 0), "hand.R": (10, 0, 0)})
anim.hold(ek, 0.0, DUR, torch_pose)
anim.breathe(ek, rate=0.22, amp=2.0)
anim.sway(ek, amp=0.8)
spot, beam = human.handheld_torch(ek, energy=1400, spot=34, beam_len=4.5, beam_strength=0.22)

# faint bounce so the vault reads; a cold distant glimmer on the water
core.light('AREA', (6, 4, 0.5), 450, color=(1.0, 0.8, 0.6), size=6, target=(8, 6, -4))
core.light('AREA', (-15, -10, 6), 9000, color=(0.45, 0.55, 0.7), size=20, target=(0, 5, 10))
pl = core.light('POINT', (12, 12, 3), 3000, color=(1.0, 0.85, 0.65), size=2); pl.data.specular_factor = 0.0

# falling drips catching the light
for k in range(6):
    r = random.Random(50 + k)
    x, y = gx + r.uniform(-6, 4), gy + r.uniform(-5, 4)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.025, location=(x, y, 9))
    dp = bpy.context.object; dp.name = f"Drip{k}"
    dp.data.materials.append(M.plain((0.9, 0.95, 1.0), rough=0.0, coat=1.0, emit=(1.0, 0.85, 0.6), estr=3.0, name="DripGlow"))
    t0 = r.uniform(0, DUR - 1.5)
    dp.location.z = 10; dp.keyframe_insert("location", index=2, frame=F(t0))
    dp.location.z = -4.1; dp.keyframe_insert("location", index=2, frame=F(t0 + 1.45))
    core.smooth_all(dp, 'LINEAR')
    dp.scale = (1, 1, 3)

vl = core.light('AREA', (20, 15, -2), 6000, color=(0.9, 0.7, 0.5), size=15, target=(20, 25, 8)); vl.data.use_shadow = False
# far-side skimming light: glints on the rippled water toward camera
gl = core.light('AREA', (30, 26, -2.6), 2500, color=(0.75, 0.85, 1.0), size=12, target=(-5, -4, -4.1)); gl.data.diffuse_factor = 0.0
sc.view_settings.exposure = 0.4
# warm glow on the rock behind Ek so he reads as a silhouette
core.light('AREA', (11.5, 9.5, -2.5), 1800, color=(1.0, 0.72, 0.45), size=3, target=(14, 13, -3))
cam = core.camera((-16, -11, 6), lens=18)
core.key_cam(cam, 0.0, loc=(-16, -11.5, 6.5), look=(4, 3, -3.0))
core.key_cam(cam, DUR, loc=(-11, -7.5, 0.8), look=(7, 5, -3.2))
core.smooth_all(cam)

mode, pts = core.args()
core.render("S04", preview=(pts or [0.5, 5.0]) if mode == "preview" else None)
