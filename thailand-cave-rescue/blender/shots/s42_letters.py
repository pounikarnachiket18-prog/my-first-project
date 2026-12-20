"""S42 · Letters home, carried out by the divers. Side medium: hunched by torchlight, a pencil moves across a page by torchlight."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, materials as M, cave, world as W
from sets import ledge as LD
os.environ.setdefault("R_TAA", "8")
import bpy
from mathutils import Vector
DUR = 8.3
sc = core.reset(); core.set_range(DUR); F = core.secs
LD.build()
ek = human.cast(["EK"], dirt=0.6, pale=0.3)["EK"]
x, y = 0.4, 5.3; z = LD.slope_h(x, y)
write = anim.merge(anim.HUDDLE, {"spine": (24, 0, 0), "chest": (14, 0, 0), "neck": (20, 0, 0), "head": (16, 0, 0),
                                 "upperarm.R": (50, 0, -8), "forearm.R": (70, 0, 10), "upperarm.L": (45, 0, 10), "forearm.L": (75, 0, -12)})
anim.seat(ek, (x, y, z), 180, write, anim.HUDDLE_DROP, 0, DUR)
t = 0.0
while t < DUR:
    anim.pose(ek, t, write); anim.pose(ek, t + 0.35, anim.merge(write, {"forearm.R": (66, 0, 4), "upperarm.R": (48, 0, -12)})); t += 0.7
# page on a flat stone in front of him
bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y + 0.42, z + 0.16)); pg = bpy.context.object; pg.name = "Page"
pg.scale = (0.21, 0.297, 1); pg.rotation_euler.z = math.radians(8)
pg.data.materials.append(M.plain((0.78, 0.74, 0.62), rough=0.8, name="Paper"))
st = cave.rock((x, y + 0.42, z + 0.02), size=0.22, seed=77, squash=0.35, name="WriteStone")
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.004, depth=0.15); pen = bpy.context.object; pen.name = "Pencil"
pen.data.materials.append(M.plain((0.75, 0.55, 0.1), rough=0.5, name="PencilPaint"))
LD.attach(pen, ek, "hand.R", offset=(0, 0.06, 0), rot=(70, 0, 0))
sp, pl = LD.ground_torch((x - 0.35, y + 0.75, z + 0.06), (x, y + 0.42, z + 0.15), energy=200, spot=60)
LD.bounce((x, y + 0.4, z + 0.3), energy=25, size=2, height=1.4, back=0.6)
cam = core.camera((x + 1.9, y + 0.5, z + 0.9), lens=50, dof=1.9, fstop=2.8)
core.key_cam(cam, 0.0, loc=(x + 2.0, y + 0.55, z + 0.95), look=(x, y + 0.3, z + 0.45), focus=2.0)
core.key_cam(cam, DUR, loc=(x + 1.6, y + 0.45, z + 0.8), look=(x, y + 0.3, z + 0.42), focus=1.62)
core.smooth_all(cam)
mode, pts = core.args()
core.render("S42", preview=(pts or [3.0]) if mode == "preview" else None)
