"""Approval shot A: hero heritage tram at the head of the dusk tram yard (set for the 18-23 s beat).  usage: shot_A.py out_prefix [pct] [samples]"""
import sys, os, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "lib"))
from core import *; import tram; from mathutils import Vector
out = sys.argv[1]; pct = int(sys.argv[2]) if len(sys.argv) > 2 else 35; smp = int(sys.argv[3]) if len(sys.argv) > 3 else 24
sc = reset(); T0 = time.time(); r = np.random.default_rng(2)
def ground():
    m, t, out_ = new_mat("WetSetts"); P = t.n('ShaderNodeNewGeometry').outputs['Position']; v = t.n('ShaderNodeMapping', {'Vector': P, 'Scale': (.42,)*3}); b = PH+"/cobblestone_floor_08/"
    d, h, ro = t.img(b+"Diffuse.jpg", v).outputs[0], t.img(b+"Displacement.jpg", v, True).outputs[0], t.img(b+"Rough.jpg", v, True).outputs[0]
    pud = t.ramp(t.math('SUBTRACT', t.noise(P, .42, 6, .58), t.math('MULTIPLY', h, .22)), .36, .44); d = t.mix(.5, d, (.10, .09, .085), 'MULTIPLY'); c = t.mix(pud, d, (.012, .013, .014))
    hh = t.math('MULTIPLY', h, t.math('SUBTRACT', 1., pud)); bp = t.n('ShaderNodeBump', {'Height': hh, 'Strength': .9, 'Distance': .03})
    t.set(out_.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': t.math('ADD', t.math('MULTIPLY', t.math('SUBTRACT', 1., pud), t.math('MULTIPLY', ro, .75)), .035), 'Normal': bp})); return m
g = MB(); G = ground(); g.add([(-90, -40, 0), (90, -40, 0), (90, 160, 0), (-90, 160, 0)], [(0, 1, 2, 3)], G); g.obj("Yard")
st = tram.aged("Rail", (.42, .40, .38), .22, 1.); dk = simple("Groove", (.01, .01, .01), .9); rl = MB(); tracks = [-7.6, -3.8, 0, 3.8, 7.6]
for x in tracks:
    for s in (-1, 1):
        q = x+s*.7175; rl.box((q, 60, .006), (.066, 200, .02), st); rl.box((q-s*.055, 60, .004), (.045, 200, .012), dk); rl.box((q-s*.09, 60, .006), (.022, 200, .02), st)
rl.obj("Rails", bevel=.003)
hero, root, M, B = tram.build("hero", number="1907", lit=1., age=0.); M['head'].node_tree.nodes['Emission'].inputs[1].default_value = 9
L2 = tram.build("fleetA", number="1912", lit=.75)[0:2]; L3 = tram.build("fleetB", kind='classic', number="214", lit=.75)[0:2]
for k in ('fleetA_Headlamp', 'fleetB_Headlamp'): bpy.data.materials[k].node_tree.nodes['Emission'].inputs[1].default_value = 7
for k in bpy.data.materials:
    if k.name.endswith('_Bulb'): k.node_tree.nodes['Emission'].inputs[1].default_value = 45
F = B.xs+B.nose; root.rotation_euler = (0, 0, -math.pi/2); root.location = (0, F, 0)
for c, rt in (L2, L3): sc.collection.children.unlink(c)
def inst(c, x, y):
    e = bpy.data.objects.new("fleet", None); e.instance_type = 'COLLECTION'; e.instance_collection = c; e.location = (x, y, 0); e.rotation_euler = (0, 0, -math.pi/2); sc.collection.objects.link(e)
for x, y0, seq in ((0, 15.4, 'AAB'), (-3.8, 5.2, 'BAAA'), (3.8, 3.4, 'ABAA'), (-7.6, 9.5, 'AABA'), (7.6, 8., 'BAAA')):
    y = y0
    for k in seq: h = F if k == 'A' else 4.4; inst((L2 if k == 'A' else L3)[0], x, y+h); y += 2*h+1.5
ir = tram.aged("MastIron", (.02, .05, .05), .5, .4); w = MB()                       # catenary masts, brackets, wires
for y in (-1.5, 24, 50, 76):
    for x in (-5.7, 5.7):
        w.tube([(x, y, 0), (x, y, 7.4)], [.11, .065], ir, 14); w.lathe([(.19, 0), (.19, .5), (.14, .62), (.11, .7)], (x, y, 0), 'z', ir, 18); w.lathe([(0, .22), (.05, .16), (.09, .08), (.07, 0)], (x, y, 7.4), 'z', ir, 14)
    w.tube([(-5.7, y, 6.7), (5.7, y, 6.7)], .022, ir, 6); w.tube([(-5.7, y, 7.1), (0, y, 6.72), (5.7, y, 7.1)], .012, ir, 6)
for x in tracks:
    ys = np.linspace(-20, 100, 60); w.tube(np.stack([0*ys+x, ys, 5.62-.05*np.sin((ys+1.5)/25.5*math.pi)**2], 1), .009, ir, 6)
w.obj("Overhead")
fac, wl = simple("Facade", (.035, .034, .042), .85), new_mat("CityLights"); m, t, o_ = wl; P = t.n('ShaderNodeNewGeometry').outputs['Position']
br = t.n('ShaderNodeTexWhiteNoise', {0: t.n('ShaderNodeVectorMath', {0: P, 1: (.62, .62, .33)}, operation='MULTIPLY').outputs[0]}); s3 = t.n('ShaderNodeSeparateXYZ', {0: t.n('ShaderNodeVectorMath', {0: P, 1: (.62, .62, .33)}, operation='MULTIPLY').outputs[0]})
sn = t.n('ShaderNodeVectorMath', {0: P, 1: (.62, .62, .33)}, operation='MULTIPLY'); fl = t.n('ShaderNodeVectorMath', {0: sn.outputs[0]}, operation='FLOOR'); t.set(br.inputs[0], fl.outputs[0]); fx = t.math('FRACT', s3.outputs[0]); fz = t.math('FRACT', s3.outputs[2])
win = t.math('MULTIPLY', t.math('MULTIPLY', t.math('GREATER_THAN', fx, .45), t.math('GREATER_THAN', fz, .45)), t.math('GREATER_THAN', br.outputs[0], .74))
t.set(o_.inputs[0], t.n('ShaderNodeAddShader', {0: t.n('ShaderNodeBsdfPrincipled', {'Base Color': (.022, .021, .03), 'Roughness': .7}), 1: t.n('ShaderNodeEmission', {0: (1, .66, .34), 1: t.math('MULTIPLY', win, .55)})}))
c = MB()
for i in range(130):
    x, y = r.uniform(-110, 130), r.uniform(150, 210); h = r.uniform(8, 26)*(1+1.1*(r.random() < .2)); d = r.uniform(6, 13); c.box((x, y, h/2), (d, d, h), m)
    if r.random() < .5: c.box((x+r.uniform(-2, 2), y, h+1.2), (d*.4, d*.4, 2.4), m)
c.obj("Skyline")
w_ = bpy.data.worlds.new("w"); sc.world = w_
if not w_.node_tree: w_.use_nodes = True
q = NT(w_.node_tree); bg = [n for n in w_.node_tree.nodes if n.type == 'BACKGROUND'][0]; mp = q.n('ShaderNodeMapping', {'Vector': q.n('ShaderNodeTexCoord').outputs['Generated'], 'Rotation': (0, 0, math.radians(float(os.environ.get('ROT', -112))))})
env = q.n('ShaderNodeTexEnvironment', {0: mp}, image=bpy.data.images.load(PH+"/belfast_sunset_puresky.hdr")).outputs[0]
el = q.n('ShaderNodeSeparateXYZ', {0: q.n('ShaderNodeTexCoord').outputs['Generated']}).outputs[2]                      # dusk tint: amber horizon into violet
tint = q.mix(q.ramp(el, .16, .55), q.mix(q.ramp(el, .0, .20), (1.25, .60, .26), (.95, .50, .42)), (.46, .44, .66))
env = q.n('ShaderNodeGamma', {0: env, 1: 1.0}); q.set(bg.inputs[0], q.mix(1., env, tint, 'MULTIPLY')); bg.inputs[1].default_value = .40
def lamp(kind, e, col, loc, tgt, **k):
    l = bpy.data.lights.new(kind, kind); l.energy = e; l.color = col; o = bpy.data.objects.new(kind, l); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
    for a, b in k.items(): setattr(l, a, b)
lamp('SUN', 2.3, (1., .62, .36), (-14, -6, 5.2), (0, 3, 1), angle=.06)
for x, y in ((0, 0), ): lamp('SPOT', 90, (1, .8, .55), (x, y-.25, 1.24), (x, y-12, 0), spot_size=.9, spot_blend=.8, shadow_soft_size=.12)
cam = camera((-3.55, -7.6, 1.15), (-.35, 0, 2.35), 30, focus=8.2, fstop=2.8)
cycles(1080, 1920, pct, smp, out+".exr", 6); print("scene", round(time.time()-T0), "s")
if '--save' in sys.argv: bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=out+".blend", compress=True)
T0 = time.time(); bpy.ops.render.render(write_still=True); print("render", round(time.time()-T0), "s")
