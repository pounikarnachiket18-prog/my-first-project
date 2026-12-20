"""S12 · X-ray of the mountain: the rock turns translucent and the ~10 km cave route draws itself inside. Slow orbit, dusk."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, world as W, materials as M
from sets import landscape as LS
import bpy
from mathutils import Vector, noise

DUR = 4.4
sc = core.reset(); core.set_range(DUR)
F = core.secs
# a single massif, ~1.4 km model units across (graphic, not to scale)
T = [(-420, 60, 300, 170), (-150, 120, 380, 200), (140, 60, 340, 190), (400, 140, 280, 160), (0, 330, 260, 200), (-300, 300, 220, 150)]
hfn = W.karst_height_fn(T, seed=5, base=4.0)
ter = W.terrain(hfn, size=(1600, 1100), center=(0, 150), res=200)
# x-ray material: normal terrain look -> glassy shell with a cool fresnel rim
g = M.G("XRay", blend='BLENDED')
base = M.terrain_mat("XRayBase")
# reuse the terrain look as a node group would be heavy; approximate with a simple shaded green/grey
b = g.bsdf(Base_Color=(0.05, 0.1, 0.03, 1), Roughness=0.9)
co = g.coord("Object")
col = g.ramp(g.noise(0.01, 6, 0.6, co).outputs['Fac'], [(0.35, (0.02, 0.05, 0.015)), (0.65, (0.06, 0.1, 0.03))])
g.l(col.outputs[0], b.inputs['Base Color'])
lw = g.n("ShaderNodeLayerWeight", i_Blend=0.25)
rim = g.n("ShaderNodeEmission"); rim.inputs[0].default_value = (0.45, 0.75, 1.0, 1)
rs = g.n("ShaderNodeMath", operation='MULTIPLY'); g.l(lw.outputs['Facing'], rs.inputs[0]); rs.inputs[1].default_value = 0.45; g.l(rs.outputs[0], rim.inputs[1])
tr = g.n("ShaderNodeBsdfTransparent")
glass = g.n("ShaderNodeAddShader"); g.l(rim.outputs[0], glass.inputs[0]); g.l(tr.outputs[0], glass.inputs[1])
mix = g.n("ShaderNodeMixShader"); mix.name = "XMIX"; g.l(b.outputs[0], mix.inputs[1]); g.l(glass.outputs[0], mix.inputs[2])
m = g.done(mix); ter.data.materials.clear(); ter.data.materials.append(m)
try: m.use_backface_culling = False
except Exception: pass
fac = mix.inputs[0]
fac.default_value = 0.0; fac.keyframe_insert("default_value", frame=F(0.4))
fac.default_value = 0.92; fac.keyframe_insert("default_value", frame=F(1.6))
# the cave: entrance at the south foot, winding north-west under the ridge (graphic route)
pts = [(-520, -160, 18), (-470, -90, 30), (-400, -70, 42), (-350, 10, 50), (-260, 0, 60), (-200, 60, 68), (-120, 30, 78), (-60, 80, 84), (30, 40, 90), (90, 110, 95), (170, 90, 99), (230, 160, 103), (300, 140, 106), (340, 200, 108)]
cu = bpy.data.curves.new("Route", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 7; cu.bevel_resolution = 3
sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
for p, q in zip(sp.points, pts): p.co = (*q, 1)
sp.use_endpoint_u = True; sp.order_u = 4
route = bpy.data.objects.new("Route", cu); bpy.context.collection.objects.link(route)
cu.materials.append(M.emission((1.0, 0.32, 0.04), 4.5, name="RouteGlow"))
cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=F(1.3))
cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=F(3.6))
for fc in core.fcurves_of(cu.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'SINE'
# entrance marker and the ledge marker (pulse)
for nm, p, c in (("EntrMark", pts[0], (1.0, 0.9, 0.6)), ("LedgeMark", pts[-1], (1.0, 0.3, 0.2))):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=14, location=p); o = bpy.context.object; o.name = nm
    o.data.materials.append(M.emission(c, 20, name=nm + "Mat"))
    o.scale = (0, 0, 0); o.keyframe_insert("scale", frame=F(1.2 if nm == "EntrMark" else 3.5))
    o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=F(1.5 if nm == "EntrMark" else 3.8))
core.world_sky(sun_elev=2, sun_rot=250, strength=0.25)
sun = core.light('SUN', (0, 0, 100), 2.5, color=(1.0, 0.6, 0.4), size=2, name="Sun"); sun.rotation_euler = (math.radians(86), 0, math.radians(300))
M.apply_haze(color=(0.35, 0.33, 0.42), start=600, end=4000, max_amt=0.5, strength=0.3, skip=("Beam", "Clouds", "XRay", "Route", "EntrMark", "LedgeMark"))
cam = core.camera((0, -1500, 700), lens=50)
for t, a in ((0.0, -112), (DUR / 2, -100), (DUR, -88)):
    r = 2500; core.key_cam(cam, t, loc=(r * math.cos(math.radians(a)) - 60, r * math.sin(math.radians(a)) + 150, 1250 - t * 30), look=(-30, 170, 150))
core.smooth_all(cam)
cam.data.clip_end = 8000
mode, pts_ = core.args()
core.render("S12", preview=(pts_ or [0.3, 2.4, 4.2]) if mode == "preview" else None)
