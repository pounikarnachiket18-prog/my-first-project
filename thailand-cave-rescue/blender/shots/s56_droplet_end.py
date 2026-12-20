"""S56 · Bookend, for Saman Kunan: the same stalactite, now in a warm shaft of light; one droplet gathers and falls."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, cave, materials as M
import bpy, bmesh
from mathutils import Vector, noise

DUR = 4.5
sc = core.reset(); core.set_range(DUR)
core.set_world_color((0.0, 0.0, 0.0), 0.0)

# hero stalactite (tip at origin, pointing down)
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=0.045, radius2=0.0035, depth=0.5)
vert_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.1]
bmesh.ops.subdivide_edges(bm, edges=vert_edges, cuts=120)
for v in bm.verts:
    v.co.z = -v.co.z + 0.25  # wide base at z=0.5, tip at 0
    k = 1 + 0.22 * noise.fractal(v.co * 18, 0.6, 2.0, 4) + 0.06 * math.sin(v.co.z * 260)
    v.co.x *= k; v.co.y *= k
me = bpy.data.meshes.new("HeroStal"); bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
st = bpy.data.objects.new("HeroStal", me); bpy.context.collection.objects.link(st)
st.data.materials.append(M.limestone((0.20, 0.16, 0.12), wet=1.0, scale=9.0, name="HeroFlowstone"))
st.modifiers.new("ss", 'SUBSURF').render_levels = 2

# background ceiling and other stalactites, out of focus
ceil = cave.chamber((0, 1.5, 0.6), size=(6, 6, 2.2), seed=11, stalactites=40, name="Ceiling")

# soft background stalactites (out of focus), catching the distant lamp
import random
rr = random.Random(4)
for k in range(14):
    o = bpy.data.objects.new(f"BgStal{k}", st.data); bpy.context.collection.objects.link(o)
    o.location = (rr.uniform(-0.6, 0.6), rr.uniform(0.5, 2.2), rr.uniform(0.0, 0.25))
    sz = rr.uniform(0.8, 2.5); o.scale = (sz, sz, sz * rr.uniform(0.8, 1.6))
# droplet
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=0.006)
dr = bpy.context.object; dr.name = "Droplet"
for p in dr.data.polygons: p.use_smooth = True
wm = M.G("DropletWater")
tc = wm.n("ShaderNodeTexCoord"); sep = wm.n("ShaderNodeSeparateXYZ"); wm.l(tc.outputs['Object'], sep.inputs[0])
grad = wm.ramp(sep.outputs['Z'], [(0.0, (0.0,) * 3), (0.5, (0.0,) * 3)])
mr = wm.n("ShaderNodeMapRange"); wm.l(sep.outputs['Z'], mr.inputs[0]); mr.inputs[1].default_value = 0.006; mr.inputs[2].default_value = -0.006
inner = wm.ramp(mr.outputs[0], [(0.0, (0.02, 0.012, 0.006)), (0.55, (0.10, 0.055, 0.025)), (0.85, (0.55, 0.32, 0.14)), (1.0, (0.9, 0.6, 0.3))])
em = wm.n("ShaderNodeEmission"); wm.l(inner.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.4
gl = wm.n("ShaderNodeBsdfGlossy"); gl.inputs['Roughness'].default_value = 0.0
fr = wm.n("ShaderNodeFresnel"); fr.inputs['IOR'].default_value = 1.33
mx = wm.n("ShaderNodeMixShader"); wm.l(fr.outputs[0], mx.inputs[0]); wm.l(em.outputs[0], mx.inputs[1]); wm.l(gl.outputs[0], mx.inputs[2])
wm.done(mx); dr.data.materials.append(wm.m)
# form -> elongate -> detach -> slow fall
F = core.secs
keys = [(0.0, (0.2, 0.2, 0.2), -0.002), (1.6, (0.75, 0.75, 0.8), -0.004), (2.6, (1.0, 1.0, 1.1), -0.0055),
        (3.05, (0.95, 0.95, 1.35), -0.0075), (3.25, (1.0, 1.0, 1.05), -0.012), (4.0, (1.0, 1.0, 1.2), -0.085), (4.5, (1.0, 1.0, 1.25), -0.19)]
for t, s, z in keys:
    dr.scale = s; dr.location = (0, 0, z)
    dr.keyframe_insert("scale", frame=F(t)); dr.keyframe_insert("location", frame=F(t))
core.smooth_all(dr)

# light: warm key from the side, cool rim from behind, distant lamp as a small bokeh ball
lamp = core.light('POINT', (0.95, 3.6, 0.25), 4, color=(1.0, 0.72, 0.42), size=0.01)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.008, location=(0.95, 3.6, 0.25))
bpy.context.object.data.materials.append(M.emission((1.0, 0.7, 0.4), 30, name="LampGlow"))
core.light('AREA', (0.16, -0.10, 0.10), 0.8, color=(1.0, 0.82, 0.6), size=0.10, target=(0, 0, 0.02))
core.light('AREA', (-0.05, 0.28, 0.02), 4, color=(0.6, 0.75, 1.0), size=0.12, target=(0, 0, -0.004))
core.light('AREA', (-0.25, -0.2, -0.1), 1.5, color=(0.5, 0.6, 0.8), size=0.3, target=(0, 0, 0.05))
core.light('POINT', (0.4, 1.2, 0.3), 5, color=(1.0, 0.75, 0.5), size=0.3)
core.light('AREA', (0.0, 0.9, -0.6), 30, color=(1.0, 0.7, 0.45), size=1.5, target=(0, 1.5, 0.2))
# warm daylight shaft falling past the tip from a crack above
core.light('SPOT', (-0.35, 0.5, 1.4), 60, color=(1.0, 0.8, 0.5), spot=12, blend=0.6, size=0.02, target=(0.02, 0.1, -0.1), name="Shaft")
from lib import human
sh = human.make_beam(1.8, math.radians(5), (1.0, 0.82, 0.55), 0.18, name="ShaftBeam")
sh.location = (-0.35, 0.5, 1.4); core.aim(sh, (0.02, 0.1, -0.1))
for L in bpy.data.lights:
    if L.type == 'AREA': L.shape = 'DISK'
# camera: 100mm macro, slow 2% push, focus on droplet
cam = core.camera((0.0, -0.32, -0.012), look_at=(0, 0, -0.006), lens=100, dof=0.32, fstop=4.0)
core.key_cam(cam, 0.0, loc=(0.0, -0.32, -0.010), look=(0, 0, -0.006), focus=0.32)
core.key_cam(cam, 3.0, loc=(0.0, -0.305, -0.012), look=(0, 0, -0.008), focus=0.305)
core.key_cam(cam, 4.0, loc=(0.0, -0.30, -0.03), look=(0, 0, -0.05), focus=0.31)
core.key_cam(cam, 4.5, loc=(0.0, -0.30, -0.05), look=(0, 0, -0.12), focus=0.32)
core.smooth_all(cam)
sc.eevee.taa_render_samples = 10


mode, pts = core.args()
core.render("S56", preview=pts or [2.8, 4.2] if mode == "preview" else None)
