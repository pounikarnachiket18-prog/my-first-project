"""S43 · Dr Richard Harris, an Australian anaesthetist and cave diver, is asked to help. Inside a camp tent, rain on the canvas: he studies the survey of the cave, then looks up."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M, cave
import bpy
from mathutils import Vector
DUR = 8.9
sc = core.reset(); core.set_range(DUR); F = core.secs
core.set_world_color((0.01, 0.012, 0.016), 1.0)
bpy.ops.mesh.primitive_plane_add(size=12); fl = bpy.context.object; fl.data.materials.append(M.mud((0.11, 0.08, 0.05), wet=0.6, name="TentFloor"))
W.canopy_tent((0, 0, 0), size=(4.0, 4.0), height=2.3, color=(0.75, 0.74, 0.7), walls=True, name="HTent")
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.6, 0.38)); tb = bpy.context.object; tb.scale = (1.6, 0.8, 0.76)
tb.data.materials.append(M.plain((0.32, 0.24, 0.16), rough=0.6, name="TableWood"))
bpy.ops.mesh.primitive_plane_add(size=1, location=(0.05, 0.6, 0.765)); mp = bpy.context.object; mp.scale = (0.9, 0.6, 1); mp.rotation_euler.z = 0.08
g = M.G("SurveyMap"); tc = g.n("ShaderNodeTexCoord")
nz = g.noise(3.0, 4, 0.6, tc.outputs['Generated'])
rp = g.ramp(nz.outputs['Fac'], [(0.47, (0.85, 0.82, 0.72)), (0.5, (0.1, 0.25, 0.55)), (0.53, (0.85, 0.82, 0.72))])
mp.data.materials.append(g.done(g.bsdf(Base_Color=(0.8, 0.78, 0.7, 1), Roughness=0.8)))
nt = mp.data.materials[0].node_tree; b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]; nt.links.new(rp.outputs[0], b.inputs['Base Color'])
h = human.cast(["HARRIS"])["HARRIS"]
h.place((0.1, -0.15, 0), rot_z=180)
lean = anim.merge(anim.STAND, {"spine": (22, 0, 0), "chest": (10, 0, 0), "neck": (10, 0, 0), "head": (18, 0, 0),
                               "upperarm.L": (40, 0, -14), "upperarm.R": (40, 0, 14), "forearm.L": (30, 0, 0), "forearm.R": (30, 0, 0)})
up = anim.merge(lean, {"spine": (14, 0, 0), "neck": (0, 0, 0), "head": (-6, 0, 0)})
anim.pose(h, 0, lean); anim.pose(h, 5.0, lean); anim.pose(h, 6.0, up); anim.pose(h, DUR, up)
anim.breathe(h, rate=0.25, amp=1.0); anim.blink(h, 0, DUR, seed=3); anim.face(h, 0, worry=0.3); anim.face(h, 6.0, worry=0.5, frown=0.2)
bulb = core.light('POINT', (0.0, 0.3, 1.95), 70, color=(1.0, 0.78, 0.5), size=0.06, name="TentBulb")
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04, location=(0.0, 0.3, 1.95)); bpy.context.object.data.materials.append(M.emission((1.0, 0.8, 0.55), 40, name="BulbGlow2"))
core.light('AREA', (0, -3, 1.5), 12, color=(0.5, 0.58, 0.75), size=2, target=(0, 0, 1.2))
core.light('AREA', (0.8, 1.3, 1.0), 30, color=(1.0, 0.82, 0.6), size=1.2, target=(0.1, -0.1, 1.3))
cam = core.camera((0, 0, 0), lens=30, dof=1.9, fstop=2.8)  # stays inside the tent walls (at y=2.0)
core.key_cam(cam, 0.0, loc=(1.05, 1.82, 1.45), look=(0.1, 0.0, 1.1), focus=2.1)
core.key_cam(cam, DUR, loc=(0.85, 1.55, 1.45), look=(0.1, -0.1, 1.25), focus=1.8)
core.smooth_all(cam)
mode, pts = core.args()
core.render("S43", preview=(pts or [2.0, 7.0]) if mode == "preview" else None)
