"""S02 · The droplet falls into a still pool; the camera follows it through the surface.
Under water: suspended particles, blue-green attenuation, a distant torch beam appears."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, cave, human, materials as M
import bpy
from mathutils import Vector

DUR = 4.0
sc = core.reset(); core.set_range(DUR)
F = core.secs

# flooded passage: wide pool at the camera, narrowing away along +Y
tun = cave.tunnel([(0, -3, 0.4), (0, 2, 0.0), (0.4, 8, -0.4), (-0.3, 14, -0.8), (0.2, 22, -1.0)], radius=2.2, width=1.2, height=0.9,
                  radius_fn=lambda s: 1.3 - 0.6 * s, floor=0.75, seed=21, rough=1.1, stalactites=25,
                  wall_mat=M.limestone((0.36, 0.32, 0.27), wet=0.9), floor_mat=M.mud(wet=0.15), name="PoolTunnel")
# water: surface at z=0, clear blue-green volume below
w = cave.water_plane(0.0, size=(8, 30), center=(0, 10), color=(0.02, 0.04, 0.035), speed=0.05, ripple=6)
w.data.materials[0].node_tree.nodes['RIPPLE'].inputs['Scale'].default_value = 2.5
w.data.materials[0].node_tree.nodes['RIPPLE_BUMP'].inputs['Strength'].default_value = 0.012  # a still pool
_r2 = w.data.materials[0].node_tree.nodes['RIPPLE2']; _r2.inputs['Scale'].default_value = 3.0; _r2.inputs['Detail'].default_value = 0.0
# impact rings live in the water shader (no extra geometry)
M.add_ring_ripple(w.data.materials[0], center=(0, 0), t0=1.2, speed=0.22, k=80, amp=0.05, decay=1.2, fps=core.RENDER_FPS)
vol = cave.water_volume(-0.002, size=(8, 34, 4), center=(0, 10), kind="clear")
parts = cave.particles((0, 4, -0.9), (3.0, 8.0, 1.6), count=900, seed=5, radius=(0.002, 0.006), color=(0.6, 0.75, 0.7), drift=(0.01, -0.02, 0.005), glow=0.35)

# droplet continues from S01
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=0.006, location=(0, 0, 0.6))
dr = bpy.context.object; dr.name = "Droplet"
dr.data.materials.append(M.plain((0.8, 0.9, 1.0), rough=0.0, coat=1.0, emit=(0.5, 0.3, 0.15), estr=0.6, name="DropFake"))
for t, z, sz in ((0.0, 0.62, 1.0), (1.18, 0.006, 1.0), (1.22, -0.004, 0.2), (1.3, -0.02, 0.0)):
    dr.location.z = z; dr.scale = (sz, sz, sz * (1.25 if sz else 1))
    dr.keyframe_insert("location", index=2, frame=F(t)); dr.keyframe_insert("scale", frame=F(t))
core.smooth_all(dr, 'LINEAR')

# lights: warm lamp above (continuity with S01), torch far ahead under water
core.set_world_color((0.02, 0.025, 0.03), 1.0)
core.light('POINT', (1.2, -1.5, 1.6), 350, color=(1.0, 0.7, 0.42), size=0.05)
core.light('AREA', (0, 3, 1.4), 120, color=(1.0, 0.75, 0.5), size=2.0, target=(0, 3, 0)).data.specular_factor = 0.0
sheen = core.light('AREA', (0, 4.0, 1.2), 190, color=(1.0, 0.78, 0.55), size=10.0, target=(0, 0, 0)); sheen.data.shape = 'DISK'; sheen.data.diffuse_factor = 0.15; sheen.data.use_shadow = False
sheen.data.keyframe_insert('energy', frame=F(1.8)); sheen.data.energy = 0.0; sheen.data.keyframe_insert('energy', frame=F(2.1))
core.light('AREA', (0, 6, -0.3), 90, color=(0.35, 0.7, 0.65), size=4.0, target=(0, 6, -2))
core.light('AREA', (0, 1.5, -0.4), 25, color=(0.3, 0.65, 0.6), size=2.5, target=(0, 1.5, -2))
for ob in bpy.data.objects:
    if ob.type == 'LIGHT' and ob.data.type == 'AREA': ob.data.volume_factor = 0.0   # no square glow patches in the volume
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=0.35, fill_type='NGON', location=(0, 1.3, 0.75), rotation=(math.radians(80), 0, 0))
gl = bpy.context.object; gl.data.materials.append(M.emission((1.0, 0.72, 0.45), 14, name="WarmGlowS02"))
torch = core.light('SPOT', (0.5, 15, -0.9), 0, color=(1.0, 0.9, 0.75), spot=26, blend=0.6, target=(0.1, 0, -0.7))
torch.data.energy = 0; torch.data.keyframe_insert("energy", frame=F(2.4))
torch.data.energy = 1500; torch.data.keyframe_insert("energy", frame=F(3.6))
beam = human.make_beam(9.0, math.radians(12), (0.8, 0.95, 0.9), 0.0)
beam.parent = torch
bm_s = beam.data.materials[0].node_tree.nodes["BEAM_STRENGTH"].inputs[1]
bm_s.default_value = 0.0; bm_s.keyframe_insert("default_value", frame=F(2.4))
bm_s.default_value = 0.12; bm_s.keyframe_insert("default_value", frame=F(3.6))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, location=(0.5, 15.05, -0.9))
glow = bpy.context.object; glow.data.materials.append(M.emission((1.0, 0.92, 0.8), 0.0, name="TorchGlowS02"))
gs = glow.data.materials[0].node_tree.nodes['Emission'].inputs[1]
gs.default_value = 0; gs.keyframe_insert("default_value", frame=F(2.4)); gs.default_value = 80; gs.keyframe_insert("default_value", frame=F(3.6))

# camera: follow the drop down, plunge through, level out looking down the tunnel
cam = core.camera((0, -0.45, 0.62), lens=35, dof=0.45, fstop=2.8)
core.key_cam(cam, 0.0, loc=(0, -0.42, 0.66), look=(0, 0, 0.6), focus=0.42)
core.key_cam(cam, 1.1, loc=(0, -0.42, 0.25), look=(0, 0, 0.0), focus=0.48)
core.key_cam(cam, 1.9, loc=(0, -0.30, 0.06), look=(0, 0.2, -0.05), focus=0.4)
core.key_cam(cam, 2.5, loc=(0, -0.15, -0.18), look=(0, 3.0, -0.35), focus=3.0)
core.key_cam(cam, 4.0, loc=(0, 0.35, -0.42), look=(0.3, 12.0, -0.8), focus=8.0)
core.smooth_all(cam)
sc.eevee.volumetric_end = 40

mode, pts = core.args()
core.render("S02", preview=(pts or [0.6, 1.4, 2.2, 3.6]) if mode == "preview" else None)
