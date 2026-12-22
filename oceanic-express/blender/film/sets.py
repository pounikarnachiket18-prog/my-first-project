"""Reusable sets: dusk yard, workshop, open sea and barge, comparison building, sandy sea floor."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from stage import *; import tram, growth
from mathutils import Vector
STRIP = dict(glass=False, doors=False, seats=False, trucks=False, polefit=False)       # the state in which the cars were sunk
link = lambda o: (bpy.context.scene.collection.objects.link(o), o)[1]

def inst(col, loc, rot=(0, 0, 0), s=1.):
    e = bpy.data.objects.new("car", None); e.instance_type = 'COLLECTION'; e.instance_collection = col; e.location = loc; e.rotation_euler = rot; e.scale = (s,)*3; return link(e)
def stash(col): bpy.context.scene.collection.children.unlink(col); return col
def light(kind, e, col, loc, tgt, **k):
    l = bpy.data.lights.new(kind, kind); l.energy = e; l.color = col; o = bpy.data.objects.new(kind, l); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); link(o)
    for a, b in k.items(): setattr(l, a, b)
    return o
def sky(rot=-112, strength=.40, hdr="belfast_sunset_puresky", dusk=True):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w
    if not w.node_tree: w.use_nodes = True
    q = NT(w.node_tree); bg = [n for n in w.node_tree.nodes if n.type == 'BACKGROUND'][0]; co = q.n('ShaderNodeTexCoord').outputs['Generated']
    env = q.n('ShaderNodeTexEnvironment', {0: q.n('ShaderNodeMapping', {'Vector': co, 'Rotation': (0, 0, math.radians(rot))})}, image=bpy.data.images.load(f"{PH}/{hdr}.hdr")).outputs[0]
    if dusk: el = q.n('ShaderNodeSeparateXYZ', {0: co}).outputs[2]; env = q.mix(1., env, q.mix(q.ramp(el, .16, .55), q.mix(q.ramp(el, .0, .20), (1.25, .60, .26), (.95, .50, .42)), (.46, .44, .66)), 'MULTIPLY')
    q.set(bg.inputs[0], env); bg.inputs[1].default_value = strength; return bg
def air(haze=(.46, .22, .15), start=14, dist=170, gain=.42, exp=1.):
    """Finishing for shots above water: depth haze, bloom, grade."""
    import cv2
    def g(rgb, f): return water.grade(rgb, exp, 1.1, 1.05, .30, .008, .6, seed=f)
    def look(rgb, z, cam, t): k = ((1-np.exp(-np.maximum(np.minimum(z, 260)-start, 0)/dist))*(z < 1e6)).astype(np.float32); k = cv2.GaussianBlur(k, (0, 0), .8)[..., None]; return rgb*(1-k)+k*np.array(haze)*gain
    return g, look

def yard(rows=(-15.2, -11.4, -7.6, -3.8, 0, 3.8, 7.6, 11.4, 15.2), depth=7):
    """Dusk depot. Returns the lamp emission sockets with their full strength."""
    sc = bpy.context.scene; r = np.random.default_rng(2); m, t, out_ = new_mat("WetSetts"); P = t.n('ShaderNodeNewGeometry').outputs['Position']; v = t.n('ShaderNodeMapping', {'Vector': P, 'Scale': (.42,)*3}); b = PH+"/cobblestone_floor_08/"
    d, h, ro = t.img(b+"Diffuse.jpg", v).outputs[0], t.img(b+"Displacement.jpg", v, True).outputs[0], t.img(b+"Rough.jpg", v, True).outputs[0]
    pud = t.ramp(t.math('SUBTRACT', t.noise(P, .42, 6, .58), t.math('MULTIPLY', h, .22)), .36, .44); d = t.mix(.5, d, (.10, .09, .085), 'MULTIPLY'); c = t.mix(pud, d, (.012, .013, .014)); dry = t.math('SUBTRACT', 1., pud)
    bp = t.n('ShaderNodeBump', {'Height': t.math('MULTIPLY', h, dry), 'Strength': .9, 'Distance': .03}); t.set(out_.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': t.math('ADD', t.math('MULTIPLY', dry, t.math('MULTIPLY', ro, .75)), .035), 'Normal': bp}))
    g = MB(); g.add([(-140, -40, 0), (140, -40, 0), (140, 220, 0), (-140, 220, 0)], [(0, 1, 2, 3)], m); g.obj("Yard")
    st = tram.aged("Rail", (.42, .40, .38), .22, 1.); dk = simple("Groove", (.01, .01, .01), .9); rl = MB()
    for x in rows:
        for s in (-1, 1): q = x+s*.7175; rl.box((q, 60, .006), (.066, 200, .02), st); rl.box((q-s*.055, 60, .004), (.045, 200, .012), dk); rl.box((q-s*.09, 60, .006), (.022, 200, .02), st)
    rl.obj("Rails", bevel=.003); hero, root, M, B = tram.build("hero", number="1907", lit=1.); F = B.xs+B.nose; root.rotation_euler = (0, 0, -math.pi/2); root.location = (0, F, 0)
    L2, L3 = stash(tram.build("fleetA", number="1912", lit=.75)[0]), stash(tram.build("fleetB", kind='classic', number="214", lit=.75)[0]); r2 = np.random.default_rng(8)
    for i, x in enumerate(rows):
        y = 15.4 if x == 0 else [5.2, 3.4, 9.5, 8.][i % 4]
        for k in range(depth): A = r2.random() < .72; h = F if A else 4.4; inst(L2 if A else L3, (x, y+h, 0), (0, 0, -math.pi/2)); y += 2*h+1.5
    ir = tram.aged("MastIron", (.02, .05, .05), .5, .4); w = MB(); X = (-13.3, -5.7, 5.7, 13.3)
    for y in (-1.5, 24, 50, 76, 102):
        for x in X: w.tube([(x, y, 0), (x, y, 7.4)], [.11, .065], ir, 14); w.lathe([(.19, 0), (.19, .5), (.14, .62), (.11, .7)], (x, y, 0), 'z', ir, 18)
        w.tube([(X[0], y, 6.7), (X[-1], y, 6.7)], .022, ir, 6)
    for x in rows: ys = np.linspace(-20, 130, 80); w.tube(np.stack([0*ys+x, ys, 5.62-.05*np.sin((ys+1.5)/25.5*math.pi)**2], 1), .009, ir, 6)
    w.obj("Overhead"); m, t, o_ = new_mat("CityLights"); P = t.n('ShaderNodeNewGeometry').outputs['Position']; sn = t.n('ShaderNodeVectorMath', {0: P, 1: (.62, .62, .33)}, operation='MULTIPLY').outputs[0]
    br = t.n('ShaderNodeTexWhiteNoise', {0: t.n('ShaderNodeVectorMath', {0: sn}, operation='FLOOR').outputs[0]}); s3 = t.n('ShaderNodeSeparateXYZ', {0: sn})
    win = t.math('MULTIPLY', t.math('MULTIPLY', t.math('GREATER_THAN', t.math('FRACT', s3.outputs[0]), .45), t.math('GREATER_THAN', t.math('FRACT', s3.outputs[2]), .45)), t.math('GREATER_THAN', br.outputs[0], .74))
    t.set(o_.inputs[0], t.n('ShaderNodeAddShader', {0: t.n('ShaderNodeBsdfPrincipled', {'Base Color': (.022, .021, .03), 'Roughness': .7}), 1: t.n('ShaderNodeEmission', {0: (1, .66, .34), 1: t.math('MULTIPLY', win, .55)})})); c = MB()
    for i in range(190):                                    # layered skyline with a few towers and setbacks
        x, y = r.uniform(-150, 160), r.uniform(170, 240); tall = r.random() < .16; h = r.uniform(9, 27)*(2.3 if tall else 1); d = r.uniform(7, 14); c.box((x, y, h/2), (d, d, h), m)
        if tall: c.box((x, y, h+h*.09), (d*.66, d*.66, h*.18), m); c.box((x, y, h*1.18+2), (d*.3, d*.3, 6), m); c.tube([(x, y, h*1.18), (x, y, h*1.18+13)], [.4, .08], m, 6)
        elif r.random() < .5: c.box((x+r.uniform(-2, 2), y, h+1.2), (d*.4, d*.4, 2.4), m)
    c.obj("Skyline"); sky(); light('SUN', 2.3, (1., .62, .36), (-14, -6, 5.2), (0, 3, 1), angle=.06); sp = light('SPOT', 90, (1, .8, .55), (0, -.25, 1.24), (0, -12, 0), spot_size=.9, spot_blend=.8, shadow_soft_size=.12); S = []
    for k in bpy.data.materials:
        for suf, v in (('_Bulb', 45), ('_Headlamp', 9)):
            if k.name.endswith(suf): S.append((k.node_tree.nodes['Emission'].inputs[1], v, 0 if k.name.startswith('hero') else .12 if 'fleetA' in k.name else .24))
    return S, sp

class Both:
    """Near and far sea share one clock."""
    def __init__(self, *q): self.q = q
    def __setattr__(self, k, v):
        if k == 'q': object.__setattr__(self, k, v)
        else: [setattr(x, k, v) for x in self.q]

def ocean(size=64, rep=6, res=13, wave=1.0, seed=3):
    me = bpy.data.meshes.new("sea"); me.from_pydata([(0, 0, 0)], [], []); o = link(bpy.data.objects.new("OpenSea", me)); q = o.modifiers.new("Ocean", 'OCEAN'); q.geometry_mode = 'GENERATE'; q.repeat_x = q.repeat_y = rep; q.spatial_size = size; q.resolution = q.viewport_resolution = res
    q.wave_scale = wave; q.choppiness = 1.15; q.wind_velocity = 8.5; q.wave_alignment = .35; q.wave_direction = .6; q.random_seed = seed; q.use_foam = True; q.foam_layer_name = "foam"; q.foam_coverage = .22; q.use_normals = False
    m, t, out = new_mat("SeaWater"); P = t.n('ShaderNodeNewGeometry').outputs['Position']; fo = t.n('ShaderNodeAttribute', attribute_name="foam").outputs[2]; br = t.noise(P, 1.7, 9, .72); f = t.ramp(t.math('ADD', t.math('MULTIPLY', fo, 1.2), t.math('MULTIPLY', t.math('SUBTRACT', br, .5), 1.5)), .42, .95)
    h = t.math('ADD', t.noise(P, 1.5, 6, .6), t.math('MULTIPLY', t.noise(P, 6, 5, .6), .25)); wake = t.n('ShaderNodeValue'); wake.name = 'WAKE'; z = t.n('ShaderNodeSeparateXYZ', {0: P}); thin = t.ramp(z.outputs[2], -.4, 1.1)
    bp = t.n('ShaderNodeBump', {'Height': h, 'Strength': .55, 'Distance': .16}); wa = t.n('ShaderNodeBsdfPrincipled', {'Base Color': t.mix(thin, (.004, .030, .040), (.016, .110, .115)), 'Roughness': .07, 'IOR': 1.33, 'Normal': bp})
    # churned water: a foam patch that spreads around the entry point, driven per frame
    c = t.n('ShaderNodeCombineXYZ'); c.name = 'FOAMC'; dist = t.n('ShaderNodeVectorMath', {0: P, 1: c.outputs[0]}, operation='DISTANCE').outputs[1]; rad = t.n('ShaderNodeValue'); rad.name = 'FOAMR'; rad.outputs[0].default_value = .01
    ch = t.math('MULTIPLY', t.ramp(t.math('DIVIDE', dist, rad.outputs[0]), 1.0, .35), t.ramp(t.noise(P, .9, 10, .75), .36, .56)); f = t.math('MAXIMUM', f, ch)
    t.set(out.inputs[0], t.n('ShaderNodeMixShader', {0: f, 1: wa, 2: t.n('ShaderNodeBsdfPrincipled', {'Base Color': (.62, .70, .72), 'Roughness': .8})})); me.materials.append(m); fl = MB(); fl.add([(-9000, -9000, -3.4), (9000, -9000, -3.4), (9000, 9000, -3.4), (-9000, 9000, -3.4)], [(0, 1, 2, 3)], m); flat = fl.obj('SeaFar'); o.location = (-size*(rep-1)/2, -size*(rep-1)/2, 0)
    # the same swell, coarser, carries on to the horizon; its shader hides it under the detailed centre
    n2, half, big = 14, size*rep/2-3, 230; o2 = link(bpy.data.objects.new("OpenSeaFar", bpy.data.meshes.new("seafar"))); o2.data.from_pydata([(0, 0, 0)], [], []); q2 = o2.modifiers.new("Ocean", 'OCEAN')
    for a in ('geometry_mode', 'spatial_size', 'wave_scale', 'choppiness', 'wind_velocity', 'wave_alignment', 'wave_direction', 'random_seed', 'use_foam', 'foam_layer_name', 'foam_coverage', 'use_normals'): setattr(q2, a, getattr(q, a))
    q2.repeat_x = q2.repeat_y = n2; q2.resolution = q2.viewport_resolution = 9; q2.spatial_size = big; a = .55; c = -big*(n2-1)/2; o2.rotation_euler.z = a; o2.location = (c*(math.cos(a)-math.sin(a)), c*(math.cos(a)+math.sin(a)), -1.2)   # larger, turned tile: no visible repeats
    m2 = m.copy(); m2.name = "SeaWaterFar"; o2.data.materials.append(m2); flat.data.materials[0] = m2; t2 = NT(m2.node_tree)
    # the detailed sea dissolves into the far one over its last 90 m, so there is no edge between them
    away = t.math('MAXIMUM', t.math('ABSOLUTE', z.outputs[0]), t.math('ABSOLUTE', z.outputs[1])); front = out.inputs[0].links[0].from_socket
    t.set(out.inputs[0], t.n('ShaderNodeMixShader', {0: t.ramp(away, half-90, half-4), 1: front, 2: t.n('ShaderNodeBsdfTransparent')})); xy = t2.n('ShaderNodeSeparateXYZ', {0: t2.n('ShaderNodeNewGeometry').outputs['Position']}); inside = t2.math('LESS_THAN', t2.math('MAXIMUM', t2.math('ABSOLUTE', xy.outputs[0]), t2.math('ABSOLUTE', xy.outputs[1])), float(half-94))
    out2 = [n for n in m2.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'][0]; old = out2.inputs[0].links[0].from_socket; t2.set(out2.inputs[0], t2.n('ShaderNodeMixShader', {0: inside, 1: old, 2: t2.n('ShaderNodeBsdfTransparent')}))
    return o, Both(q, q2), m.node_tree.nodes
def barge(L=60, W=17, deck=2.3):
    ir = tram.aged("BargeSteel", (.035, .040, .042), .65, .3, ) ; wd = simple("Fender", (.03, .022, .015), .9); m, t, out = new_mat("BargeDeck"); P = t.n('ShaderNodeNewGeometry').outputs['Position']; v = t.n('ShaderNodeMapping', {'Vector': P, 'Scale': (.45,)*3}); b = PH+"/brown_planks_09/"
    t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': t.mix(.55, t.img(b+"Diffuse.jpg", v).outputs[0], (.16, .13, .10), 'MULTIPLY'), 'Roughness': t.ramp(t.noise(P, .5, 5), .4, .6, .25, .85), 'Normal': t.n('ShaderNodeBump', {'Height': t.img(b+"Displacement.jpg", v, True).outputs[0], 'Strength': .7, 'Distance': .03})}))
    q = MB(); q.box((0, 0, deck/2-1.2), (L, W, deck+2.2), ir); q.box((0, 0, deck-.03), (L-.3, W-.3, .10), m)
    for s in (-1, 1):
        q.tube([(-L/2, s*W/2, deck-.25), (L/2, s*W/2, deck-.25)], .16, wd, 10)
        for x in np.arange(-L/2+2, L/2, 4): q.box((x, s*(W/2+.05), .7), (.35, .2, 2.4), wd); q.lathe([(.16, 0), (.13, .1), (.13, .32), (.2, .36), (.2, .42)], (x, s*(W/2-.35), deck), 'z', ir, 14)
    return q.obj("Barge", bevel=.02)

def tip(u, deck=2.3, edge=-8.5, h=6.5):
    """Pushed across the deck, balances on the edge, slides, then dives. Returns (y, z, pitch) of the car's rail-level centre."""
    a = 2.2; z0 = deck-.60
    if u < 0: return 0., z0, 0.
    if u < a: return edge*(u/a)**1.55, z0, 0.
    k = u-a; th = lambda q: min(.22*q+1.0*q*q, 1.12); s = lambda q: 3.0*q+2.6*q*q; b = .95; q = min(k, b); y, z = edge-s(q)*math.cos(th(q)), z0-s(q)*math.sin(th(q))
    if k > b: e = k-b; y -= 2.6*e; z -= 7.2*e+1.5*e*e
    return y, z, th(q)

def building(h=24.4, w=10.5, d=8.):
    """Eight-storey masonry block used only as a yardstick; its opacity is animatable."""
    m, t, out = new_mat("Masonry"); P = t.n('ShaderNodeNewGeometry').outputs['Position']; bk = t.n('ShaderNodeTexBrick', {'Vector': t.n('ShaderNodeMapping', {'Vector': P, 'Rotation': (math.pi/2, 0, 0)}), 'Color1': (.30, .10, .055, 1), 'Color2': (.20, .065, .040, 1), 'Mortar': (.24, .21, .17, 1), 'Scale': 4., 'Mortar Size': .012})
    M = [m]; op = []; brick = t.mix(t.ramp(t.noise(P, .7, 7, .65), .3, .75), bk.outputs[0], (.13, .06, .04)); b0 = t.n('ShaderNodeBsdfPrincipled', {'Base Color': brick, 'Roughness': .85})
    def fade(t, out, sh): mx = t.n('ShaderNodeMixShader', {0: 1., 1: t.n('ShaderNodeBsdfTransparent'), 2: sh}); op.append(mx.inputs[0]); t.set(out.inputs[0], mx)
    fade(t, out, b0); st, t, out = new_mat("Limestone"); fade(t, out, t.n('ShaderNodeBsdfPrincipled', {'Base Color': (.46, .41, .32), 'Roughness': .8})); gl, t, out = new_mat("Panes"); P = t.n('ShaderNodeNewGeometry').outputs['Position']
    rn = t.n('ShaderNodeTexWhiteNoise', {0: t.n('ShaderNodeVectorMath', {0: t.n('ShaderNodeVectorMath', {0: P, 1: (.476, .5, .328)}, operation='MULTIPLY').outputs[0]}, operation='FLOOR').outputs[0]}).outputs[0]
    fade(t, out, t.n('ShaderNodeAddShader', {0: t.n('ShaderNodeBsdfPrincipled', {'Base Color': (.02, .035, .04), 'Roughness': .12}), 1: t.n('ShaderNodeEmission', {0: (1, .62, .28), 1: t.ramp(rn, .35, .45, .02, .42)})})); q = MB(); q.box((0, 0, h/2), (w, d, h), m); fl = h/8; nx, ny = 5, 4
    for s, n, W in ((0, nx, w), (1, ny, d), (2, nx, w), (3, ny, d)):
        for f in range(8):
            for i in range(n):
                u = -W/2+W/n*(i+.5); z = f*fl+fl*.52; o = (d if s % 2 == 0 else w)/2; door = f == 0 and i == n//2; a = [(u, -o), (o, u), (-u, o), (-o, -u)][s]; R = lambda e, g, k: (e, g, k) if s % 2 == 0 else (g, e, k); wd = W/n*.50; hh = fl*(.86 if door else .60); z = hh/2 if door else z
                q.box((a[0], a[1], z), R(wd, .10, hh), gl); q.box((*(a[0]*1.006, a[1]*1.006), z-hh/2-.07), R(wd+.3, .34, .14), st); q.box((*(a[0]*1.004, a[1]*1.004), z+hh/2+.10), R(wd+.25, .26, .20), st)
                n3 = np.array([(0, -1), (1, 0), (0, 1), (-1, 0)][s])*.07; q.box((a[0]+n3[0], a[1]+n3[1], z), R(.07, .06, hh), st); q.box((a[0]+n3[0], a[1]+n3[1], z+.05), R(wd, .06, .06), st)
    for z, e, k in ((fl*1.0, .25, .22), (h-.9, .30, .20), (h-.2, .75, .45), (h+.25, .35, .5)): q.box((0, 0, z), (w+e, d+e, k), st)
    o = q.obj("EightStoreys", bevel=.015); o.visible_shadow = True; return o, op

def shells(n=120, area=7, seed=0, clear=(0, 0), pads=()):
    """Scallop, clam and moon-snail remains on open sand."""
    r = np.random.default_rng(seed); m, t, out = new_mat("Shell"); rd = t.n('ShaderNodeObjectInfo').outputs['Random']; t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': t.mix(rd, (.62, .54, .43), (.36, .24, .19)), 'Roughness': .45})); G = []
    for k in range(4):
        a, b = np.linspace(-1.25, 1.25, 26), np.linspace(0, 1, 9); V = [(q*math.sin(x), q*math.cos(x), .30*math.sin(q*2.6)*(1-.12*(x/1.25)**2)+.02*q*math.cos(x*(16+3*k))) for q in b for x in a]; q = MB(); q.add(V, [(i*26+j, i*26+j+1, i*26+27+j, i*26+26+j) for i in range(8) for j in range(25)], m, True); o = q.obj("shell"); G.append(o.data); bpy.data.objects.remove(o)
    for i in range(n): x, y = r.normal(0, area*.5, 2)+clear; rb.put(G[r.integers(4)], (x, y, float(rb.height(x, y, pads))-.004), r.random()*6.28, .018+.05*r.random()**3, r.normal(0, .35, 2))

def seafloor(pads=(), stones=260, grass=0, rocks=0, seed=5, area=15, cam=None, clear=(), size=60):
    rb.AMP[0] = .30; rb.bed(pads, size=size, sand=True); shells(150, area, seed, pads=pads)
    return rb.dress(seed, area, pads=pads, cam=cam, rocks=rocks, stones=stones, grass=grass, weeds=0, clear=clear) if stones+rocks+grass else None

def lerpk(K, t): return float(keys([(a, [b]) for a, b in K], t)[0])
def cruise(p0, p1, t0, t1, wob=.12, seed=0):
    p0, p1 = np.array(p0, float), np.array(p1, float); f = np.random.default_rng(seed).random(3)*6.28
    return lambda t: p0+(p1-p0)*(t-t0)/(t1-t0)+wob*np.sin(np.array([.9, 1.1, .7])*t+f)
def local(cx, cy, cz, ang): c, s = math.cos(ang), math.sin(ang); return lambda u, v, z: np.array([cx+u*c-v*s, cy+u*s+v*c, cz+z])
