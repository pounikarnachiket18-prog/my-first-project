"""S39 · 6 July. Still black water under the ledge; drips fall into it one by one. Locked 50mm, near-silence."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, human, anim, world as W, materials as M, cave
import bpy
from mathutils import Vector
from sets import ledge as LD
DUR = 3.8
sc = core.reset(); core.set_range(DUR); F = core.secs
LD.build()
w = bpy.data.objects["WaterLedge"]
mat = w.data.materials[0]
mat.node_tree.nodes["RIPPLE_BUMP"].inputs["Strength"].default_value = 0.02
drops = [(0.15, -1.1, 0.4), (-0.35, -0.6, 1.5), (0.4, -0.3, 2.6), (-0.1, -1.4, 3.3)]
for k, (x, y, t) in enumerate(drops):
    M.add_ring_ripple(mat, center=(x, y), t0=t, speed=0.22, k=90, amp=0.05, decay=1.2)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.006); d = bpy.context.object; d.name = f"Drop{k}"
    d.data.materials.append(M.plain((0.9, 0.95, 1.0), rough=0.0, coat=1.0, emit=(1.0, 0.85, 0.6), estr=0.8, name="DropFake"))
    d.location = (x, y, 1.4); d.keyframe_insert("location", frame=F(t - 0.5)); d.location = (x, y, -0.14); d.keyframe_insert("location", frame=F(t))
    d.scale = (1, 1, 1); d.keyframe_insert("scale", frame=F(t)); d.scale = (0.01,) * 3; d.keyframe_insert("scale", frame=F(t + 0.04))
    core.smooth_all(d, 'LINEAR')
core.light('SPOT', (1.5, -3.2, 1.2), 160, color=(1.0, 0.82, 0.6), spot=40, blend=0.8, size=0.2, target=(0, -0.9, -0.15))
core.light('AREA', (-1.0, 0.5, 2.0), 15, color=(0.5, 0.58, 0.72), size=3, target=(0, -1, -0.15))
# a ground torch up on the ledge: its glow is what the black water reflects, and the rings break it up
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(0.3, 4.2, LD.slope_h(0.3, 4.2) + 0.1)); bpy.context.object.data.materials.append(M.emission((1.0, 0.8, 0.55), 60, name="LedgeGlow"))
core.light('POINT', (0.3, 4.0, LD.slope_h(0.3, 4.0) + 0.3), 120, color=(1.0, 0.8, 0.55), size=0.3)
LD.bounce((0, 3, 1.0), energy=40, size=4)
# a soft warm source mirrored in the water: the rings show as ripples running through its reflection
sh = core.light('AREA', (0, 3.6, 1.75), 45, color=(1.0, 0.82, 0.6), size=2.2, target=(0, -0.8, -0.15), name="Sheen", shadow=False)
sh.data.shape = 'DISK'; sh.data.diffuse_factor = 0.0; sh.data.volume_factor = 0.0
cam = core.camera((0.0, -3.0, 0.8), look_at=(0.0, -0.8, -0.15), lens=50, dof=2.4, fstop=2.8)
mode, pts = core.args()
core.render("S39", preview=(pts or [2.7]) if mode == "preview" else None)
