"""5.1  Inside the Jadhav house before dawn: Madhav's framed photo on the wooden shelf, a sandalwood garland over
the frame, a lit diya in front. Focus on the flame, the photo soft behind it; the slow push is done in the edit.
The photo is renders/stills/madhav_photo.png (shot_photo.py, aged by tools/age_photo.py): taken from behind.
usage: python3 shot_shrine.py -- <out.png> [w h samples]"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402
from lib import core, konkan  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = args[0] if args else "/tmp/shrine.png"
res = (int(args[1]), int(args[2])) if len(args) > 2 else (540, 960)
samples = int(args[3]) if len(args) > 3 else 48
sc = core.reset(res=res, samples=samples)
t0 = time.time()
coll = core.collection("SHRINE")
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PHOTO = os.path.join(R, "renders", "stills", "madhav_photo.png")
rng = np.random.default_rng(51)

bg = sc.world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.012, 0.016, 0.03, 1)
bg.inputs[1].default_value = 1.0
sc.view_settings.exposure = float(os.environ.get("EXPOSURE", "0.0"))

# limewashed wall and a teak shelf
wall = core.prim("cube", "wall", loc=(0, 0.06, 1.2), scale=(1.6, 0.06, 1.2), mat=konkan.whitewash_mat(), coll=coll)
SH = 1.0
wood = konkan.wood_mat("shelf_teak", base=(0.1, 0.045, 0.018), dark=(0.035, 0.016, 0.008), grain_scale=(18.0, 1.0, 1.0))
shelf = core.prim("cube", "shelf", loc=(0, -0.13, SH - 0.02), scale=(0.62, 0.13, 0.02), mat=wood, coll=coll)
core.bevel(shelf, 0.004, 2)
for x in (-0.5, 0.5):
    core.prim("cube", f"bracket{x}", loc=(x, -0.06, SH - 0.12), scale=(0.02, 0.06, 0.09), mat=wood, coll=coll)

# the photo frame, leaning back against the wall
FW, FH, B = 0.24, 0.30, 0.028
tilt = math.radians(9)
frame_m = konkan.wood_mat("frame_wood", base=(0.06, 0.025, 0.012), dark=(0.02, 0.01, 0.005))
fc = Vector((0, -0.012 - math.sin(tilt) * (FH / 2 + B), SH + math.cos(tilt) * (FH / 2 + B)))
pivot = bpy.data.objects.new("frame_root", None)
core.link(pivot, coll)
pivot.location = fc
pivot.rotation_euler = (-tilt, 0, 0)
parts = []
for nm, loc, sc_ in (("top", (0, 0, FH / 2 + B / 2), (FW / 2 + B, 0.012, B / 2)),
                     ("bot", (0, 0, -FH / 2 - B / 2), (FW / 2 + B, 0.012, B / 2)),
                     ("l", (-FW / 2 - B / 2, 0, 0), (B / 2, 0.012, FH / 2)),
                     ("r", (FW / 2 + B / 2, 0, 0), (B / 2, 0.012, FH / 2))):
    p = core.prim("cube", f"frame_{nm}", loc=loc, scale=sc_, mat=frame_m, coll=coll)
    core.bevel(p, 0.005, 2)
    parts.append(p)
if os.path.exists(PHOTO):
    ph = core.image_mat("madhav_photo", PHOTO, rough=0.5, alpha=False)
    b = core.bsdf_of(ph)
    b.inputs["Coat Weight"].default_value = 1.0          # the glass
    b.inputs["Coat Roughness"].default_value = 0.03
else:
    ph = core.simple("photo_missing", (0.4, 0.4, 0.4))
pl = core.prim("plane", "photo", loc=(0, -0.006, 0), rot=(math.pi / 2, 0, 0), scale=(FW / 2, FH / 2, 1), mat=ph, coll=coll)
parts.append(pl)
back = core.prim("cube", "frame_back", loc=(0, 0.008, 0), scale=(FW / 2 + B, 0.004, FH / 2 + B), mat=frame_m, coll=coll)
parts.append(back)
for p in parts:
    p.parent = pivot
bpy.context.view_layer.update()
PM = pivot.matrix_world

# sandalwood-bead garland over the two top corners, sagging across the lower part of the picture
bead_m = core.simple("sandal_bead", (0.32, 0.17, 0.08), rough=0.55)
red_m = core.simple("garland_red", (0.45, 0.03, 0.02), rough=0.6)
a0 = PM @ Vector((-FW / 2 - B * 0.4, -0.03, FH / 2 + B * 0.6))
a1 = PM @ Vector((FW / 2 + B * 0.4, -0.03, FH / 2 + B * 0.6))
n = 120
for k in range(n):
    u = k / (n - 1)
    p = a0.lerp(a1, u)
    sag = 0.2 * (1 - (2 * u - 1) ** 2) ** 0.8
    fwd = 0.02 + 0.035 * (1 - (2 * u - 1) ** 2)
    p = p + Vector((0, -fwd * math.cos(tilt), -sag))
    r = 0.0052 + rng.uniform(-0.0005, 0.0005)
    core.prim("sphere", f"bead{k}", loc=tuple(p), scale=(r, r, r), mat=red_m if k % 25 == 12 else bead_m,
              coll=coll, segments=10, ring_count=6)

# the lit diya on a small brass plate, a brass kalash and a few marigolds
brass = core.simple("puja_brass", (0.6, 0.42, 0.16), rough=0.25, metal=1.0)
DY = Vector((0.1, -0.2, SH))
core.prim("cyl", "thali", loc=tuple(DY + Vector((0, 0, 0.003))), scale=(0.085, 0.085, 0.003), mat=brass, coll=coll, vertices=40)
konkan.diya(coll, tuple(DY + Vector((-0.025, 0, 0.006))), lit=True, scale=1.0)
for ob in bpy.data.objects:
    if ob.name.startswith("diya_light"):
        ob.data.energy = float(os.environ.get("DIYA_W", "6.0"))
    if ob.name.startswith("diya_flame"):
        ob.scale = (ob.scale[0] * 0.8, ob.scale[1] * 0.8, ob.scale[2] * 1.15)   # slimmer, taller tongue
for nd in bpy.data.materials["flame"].node_tree.nodes:
    if nd.type == "EMISSION":
        nd.inputs["Strength"].default_value = 9.0     # keep the colour gradient instead of clipping to white
konkan.brass_pot(coll, (-0.2, -0.16, SH), r=0.06)
# a few loose marigold petals and grains of rice on the shelf
pet = [core.simple("petal_o", (0.85, 0.3, 0.02), rough=0.6), core.simple("petal_y", (0.9, 0.58, 0.04), rough=0.6)]
rice = core.simple("rice", (0.75, 0.72, 0.62), rough=0.5)
for k in range(22):
    p = Vector((rng.uniform(-0.12, 0.05), rng.uniform(-0.25, -0.12), SH + 0.0015))
    f = core.prim("cyl", f"petal{k}", loc=tuple(p), rot=(rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0, 3.1)),
                  scale=(0.009, 0.005, 0.0008), mat=pet[k % 2], coll=coll, vertices=10)
for k in range(30):
    p = Vector((rng.uniform(-0.1, 0.2), rng.uniform(-0.27, -0.14), SH + 0.0012))
    core.prim("sphere", f"rice{k}", loc=tuple(p), rot=(0, 0, rng.uniform(0, 3.1)), scale=(0.0035, 0.0013, 0.0012),
              mat=rice, coll=coll, segments=8, ring_count=4)

# cold pre-dawn window light from the left, very weak
ld = bpy.data.lights.new("window", "AREA")
ld.energy, ld.size, ld.color = 6.0, 0.8, (0.55, 0.68, 1.0)
lo = bpy.data.objects.new("window", ld)
core.link(lo, coll)
lo.location = (-1.4, -0.9, 1.5)
core.look_at(lo, (0, -0.1, 1.1))

flame = Vector((DY.x + 0.033, DY.y, DY.z + 0.06))
cam = Vector((0.26, -1.45, SH + 0.15))
core.camera(loc=tuple(cam), target=(0.035, -0.05, SH + 0.17), lens=80, fstop=float(os.environ.get("FSTOP", "2.0")))
sc.camera.data.dof.focus_distance = (flame - cam).length
print("BUILD_S", round(time.time() - t0, 1))
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1))
