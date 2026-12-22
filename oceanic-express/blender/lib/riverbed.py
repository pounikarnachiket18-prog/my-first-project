"""Freshwater riverbed: sculpted silt and gravel, scanned rocks and driftwood, eelgrass and pondweed."""
import bpy, math, os
import numpy as np
from core import *

def vnoise(x, y, seed=0):
    r = np.random.default_rng(seed).random((64, 64)); xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x-xi, y-yi
    s = lambda t: t*t*(3-2*t); g = lambda a, b: r[(yi+b) % 64, (xi+a) % 64]; u, v = s(fx), s(fy)
    return (g(0, 0)*(1-u)+g(1, 0)*u)*(1-v) + (g(0, 1)*(1-u)+g(1, 1)*u)*v - .5
AMP = [1.0]            # overall relief; the sea floor uses less
def height(x, y, pads=()):
    """Bed elevation. pads = [(x, y, half-length, half-width, angle, depth)]: scour and silt banked around a sunk tram."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    h = AMP[0]*1.1*vnoise(x*.09+3, y*.09+7, 1) + AMP[0]*.40*vnoise(x*.28, y*.28, 2) + .10*vnoise(x*.9, y*.9, 3) + .035*vnoise(x*2.7, y*2.7, 4)
    rp = np.sin((x*.9+y*.45)*5.2 + 5*vnoise(x*.35, y*.35, 5)); h = h + .018*rp*np.clip(.5+2*vnoise(x*.2, y*.2, 6), 0, 1)
    for px, py, L, W, a, d in pads:
        c, s = math.cos(a), math.sin(a); u, v = (x-px)*c+(y-py)*s, -(x-px)*s+(y-py)*c
        e = np.maximum(np.abs(u)-L, np.abs(v)-W); k = np.clip(1-e/2.2, 0, 1); k = k*k*(3-2*k)
        h = h*(1-k) + d*k + .16*np.exp(-((e-.25)/.5)**2)*(1+1.6*vnoise(x*.8, y*.8, 8))
    return h

def bed(pads=(), size=46, n=620, center=(0, 0), sand=False):
    a = np.linspace(-1, 1, n); a = np.sign(a)*np.abs(a)**1.5*size/2*1.6; X, Y = np.meshgrid(a+center[0], a+center[1]); Z = height(X, Y, pads)
    i = np.arange(n*n).reshape(n, n); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("bed"); me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3), [], F); me.polygons.foreach_set("use_smooth", [True]*len(F))
    m, t, out = new_mat("Riverbed"); P = t.n('ShaderNodeNewGeometry').outputs['Position']
    def layer(a, s, rot=0):
        v = t.n('ShaderNodeMapping', {'Vector': P, 'Scale': (s,)*3, 'Rotation': (0, 0, rot)}); b = f"{PH}/{a}/"
        return [t.img(b+"Diffuse.jpg", v).outputs[0], t.img(b+"Displacement.jpg", v, True).outputs[0], t.img(b+"nor_gl.jpg", v, True).outputs[0]]
    G, S = layer("ganges_river_pebbles", .42, .4), layer("sandy_gravel_02", .36, 1.1); R = layer("river_small_rocks", .5, 2.)
    n1 = t.noise(P, .33, 5, .6); n2 = t.noise(P, 1.9, 6, .62)
    f = t.math('ADD', t.math('ADD', n1, t.math('MULTIPLY', t.math('SUBTRACT', n2, .5), .45)), t.math('MULTIPLY', t.math('SUBTRACT', G[1], .5), .25)); f1 = t.ramp(f, .46, .60) if not sand else t.ramp(f, .72, .84)
    f2 = t.ramp(t.math('ADD', t.noise(t.n('ShaderNodeMapping', {'Vector': P, 'Location': (9, 4, 0)}), .4, 5), t.math('MULTIPLY', R[1], .1)), .56, .66) if not sand else 0.
    c = t.mix(f2, t.mix(f1, S[0], G[0]), R[0]); hh = t.mix(f2, t.mix(f1, S[1], G[1]), R[1])
    silt = t.math('MULTIPLY', t.ramp(t.noise(P, .8, 8, .7), .40, .66), .72); fine = t.noise(P, 90, 4, .7)
    c = t.mix(silt, c, t.mix(fine, (.15, .125, .078) if not sand else (.31, .275, .215), (.27, .225, .145) if not sand else (.47, .42, .335)))
    alg = t.math('MULTIPLY', t.ramp(t.noise(P, 1.3, 9, .72),   .52, .68), .55 if not sand else .10); c = t.mix(alg, c, (.055, .075, .022)); c = t.mix(1., c, (.92, .86, .74), 'MULTIPLY')
    b = t.n('ShaderNodeBump', {'Height': t.math('ADD', t.math('MULTIPLY', hh, t.math('SUBTRACT', 1.1, silt)), t.math('MULTIPLY', fine, .06)), 'Strength': .9, 'Distance': .045})
    t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .82, 'Specular IOR Level': .2, 'Normal': b}))
    me.materials.append(m); far = MB(); far.add([(-375, -375, -1.1), (375, -375, -1.1), (375, 375, -1.1), (-375, 375, -1.1)], [(0, 1, 2, 3)], m); far.obj('FarBed'); o = bpy.data.objects.new("Riverbed", me); bpy.context.scene.collection.objects.link(o); return o

def scan(asset):
    """Imports a scanned asset once; returns its meshes re-origined at the base, with an algae/silt overlay."""
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{PH}/{asset}/{asset}.gltf"); new = [o for o in bpy.data.objects if o not in before]; L = []
    for o in new:
        if o.type != 'MESH': continue
        V = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co", V); V = V.reshape(-1, 3); M = np.array(o.matrix_world)[:3, :3]; V = V @ M.T
        c = (V.min(0)+V.max(0))/2; V -= [c[0], c[1], V[:, 2].min()]; o.data.vertices.foreach_set("co", V.ravel()); o.data.update(); L.append((o.data, np.ptp(V, axis=0)))
        for m in o.data.materials: submerge(m)
    for o in new: bpy.data.objects.remove(o)
    return L
def submerge(m):
    if m.get("wet"): return
    m["wet"] = 1; t = NT(m.node_tree); b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b: return
    s = b.inputs['Base Color']; src = s.links[0].from_socket if s.links else None
    g = t.n('ShaderNodeNewGeometry'); nz = t.n('ShaderNodeSeparateXYZ', {0: g.outputs['Normal']}).outputs[2]; P = g.outputs['Position']
    k = t.math('MULTIPLY', t.ramp(t.math('ADD', nz, t.math('MULTIPLY', t.math('SUBTRACT', t.noise(P, 3.5, 8, .7), .5), 1.8)), .25, .95), .8)
    gc = t.mix(t.noise(P, 40, 4), (.02, .032, .01), (.12, .115, .05)); base = src if src else tuple(s.default_value)[:3]
    t.set(s, t.mix(k, t.mix(1., base, (.62, .60, .52), 'MULTIPLY'), gc)); b.inputs['Specular IOR Level'].default_value = .25

def leaf_mat(name, a, b, trans=.45):
    m, t, out = new_mat(name); P = t.n('ShaderNodeNewGeometry').outputs['Position']; r = t.n('ShaderNodeObjectInfo').outputs['Random']
    uv = t.n('ShaderNodeUVMap').outputs[0]; v = t.n('ShaderNodeSeparateXYZ', {0: uv})
    c = t.mix(t.math('ADD', t.math('MULTIPLY', t.noise(P, 5, 5), .7), t.math('MULTIPLY', r, .3)), a, b)
    c = t.mix(t.math('MULTIPLY', t.ramp(t.noise(P, 22, 6, .7), .55, .72), .7), c, (.09, .07, .028))                     # epiphytes and wear
    rib = t.math('ABSOLUTE', t.math('SUBTRACT', v.outputs[0], .5)); c = t.mix(t.ramp(rib, .10, .0), c, [k*1.5 for k in b])
    d = t.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .45, 'Specular IOR Level': .35}); tr = t.n('ShaderNodeBsdfTranslucent', {0: t.mix(1., c, (1.4, 1.5, .8), 'MULTIPLY')})
    t.set(out.inputs[0], t.n('ShaderNodeMixShader', {0: trans, 1: d, 2: tr})); return m

def ribbon_clump(name, seed, m, blades=34, L=(.5, 1.5), w=.017, lean=(.55, .2), t=0., spread=.22):
    """Eelgrass: long thin blades curving with the current; t animates sway."""
    r = np.random.default_rng(seed); V, F, U = [], [], []
    for _ in range(blades):
        a, d = r.random()*6.28, r.random()**.6*spread; p = np.array([d*math.cos(a), d*math.sin(a), -.03]); l = r.uniform(*L); n = 14; ww = w*r.uniform(.7, 1.3)
        dirx = np.array([math.cos(a), math.sin(a)])*r.uniform(.05, .4) + np.array(lean)*r.uniform(.5, 1.3); tw = r.random()*3.1; ph = r.random()*6.28
        s = np.linspace(0, 1, n); bend = s**1.7*l*.75; sway = .10*l*s**1.5*np.sin(t*1.5+ph-s*3.2)
        x = p[0]+dirx[0]*bend+sway*.8; y = p[1]+dirx[1]*bend+sway*.5; z = p[2]+l*s*(1-.30*s*min(1, np.hypot(*dirx)))
        q = tw + s*r.uniform(-1.4, 1.4); hw = ww/2*np.clip(1.15-s**6, .1, 1)
        for k in range(n):
            o = len(V); e = np.array([math.cos(q[k]), math.sin(q[k]), 0])*hw[k]; c = np.array([x[k], y[k], z[k]]); V += [c-e, c+e]; U += [(0, s[k]), (1, s[k])]
            if k: F.append((o-2, o-1, o+1, o))
    return leafmesh(name, V, F, U, m)
def pondweed(name, seed, m, stems=7, H=(.6, 1.6), t=0.):
    """Broad-leaved pondweed: jointed stems with alternating wavy leaves."""
    r = np.random.default_rng(seed); V, F, U = [], [], []
    for _ in range(stems):
        h = r.uniform(*H); a = r.random()*6.28; p0 = np.array([math.cos(a), math.sin(a), 0])*r.random()*.18; ln = r.normal(.22, .12, 2); ph = r.random()*6
        P = lambda s: p0 + np.array([ln[0]*h*s**1.6 + .05*h*s*math.sin(t*1.3+ph-2*s), ln[1]*h*s**1.6, h*s-.03])
        ss = np.linspace(0, 1, 16)
        for k, s in enumerate(ss):
            c = P(s); o = len(V); V += [c-[.004, 0, 0], c+[.004, 0, 0]]; U += [(0, 0), (1, 0)]
            if k: F.append((o-2, o-1, o+1, o))
        for k in range(int(h*17)):
            s = .12 + .86*k/(h*17); c = P(s); az = k*2.4+a; d = np.array([math.cos(az), math.sin(az), 0]); sd = np.array([-d[1], d[0], 0]); l = r.uniform(.09, .15)*(1.15-.5*s); w = l*.30; dr = r.uniform(-.1, .75)
            for i, u in enumerate(np.linspace(0, 1, 7)):
                q = c + d*l*u + np.array([0, 0, l*(dr*u-.9*u*u*.6)]); e = sd*w*math.sin(math.pi*min(1, u*.93+.05))**.8 + np.array([0, 0, .006*math.sin(u*14+k)]); o = len(V); V += [q-e, q+e]; U += [(0, u), (1, u)]
                if i: F.append((o-2, o-1, o+1, o))
    return leafmesh(name, V, F, U, m)
def leafmesh(name, V, F, U, m):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], F); uv = me.uv_layers.new(); li = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", li)
    uv.data.foreach_set("uv", np.array(U, float)[li].ravel()); me.polygons.foreach_set("use_smooth", [True]*len(F)); me.materials.append(m); return me

def put(me, loc, rot=0., s=1., tilt=(0, 0), name="i"):
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = (tilt[0], tilt[1], rot); o.scale = (s,)*3; bpy.context.scene.collection.objects.link(o); return o

def dress(seed=0, area=16, clear=(), pads=(), rocks=70, stones=500, grass=150, weeds=50, cam=None, center=(0, 0), t=0.):
    """Scatter. clear = [(x, y, r)] keep-outs; blocked() also protects tram footprints."""
    r = np.random.default_rng(seed)
    def blocked(x, y, pad=0):
        if cam is not None and math.hypot(x-cam[0], y-cam[1]) < 2.5+pad: return True
        if any(math.hypot(x-a, y-b) < q+pad for a, b, q in clear): return True
        for px, py, L, W, a, d in pads:
            u, v = (x-px)*math.cos(a)+(y-py)*math.sin(a), -(x-px)*math.sin(a)+(y-py)*math.cos(a)
            if abs(u) < L+pad and abs(v) < W+pad: return True
        return False
    R = [q for a in ("rock_moss_set_01", "rock_moss_set_02", "namaqualand_boulder_02", "stone_01") for q in scan(a)]
    def rock(x, y, size):
        me, e = R[r.integers(len(R))]; s = size/max(e); o = put(me, (x, y, float(height(x, y, pads))-.24*s*e[2]), r.random()*6.28, s, r.normal(0, .12, 2)); return o
    spots = [center + r.normal(0, area*.45, 2) for _ in range(11)]
    for i in range(rocks):
        p = spots[r.integers(11)] + r.normal(0, 1.1, 2); s = .16 + .8*r.random()**3.2
        if not blocked(*p, s*.6): rock(*p, s)
    for i in range(stones):
        p = center + r.normal(0, area*.42, 2); s = .035 + .11*r.random()**2
        if not blocked(*p, .05): rock(*p, s)
    ga, gb = leaf_mat("Vallisneria", (.035, .085, .012), (.13, .19, .035)), leaf_mat("Pondweed", (.05, .08, .012), (.19, .16, .035))
    A = [ribbon_clump(f"val{k}", k, ga, t=t) for k in range(7)] + [ribbon_clump(f"tuft{k}", 40+k, ga, 26, (.12, .42), .009, t=t, spread=.12) for k in range(4)]; Bm = [pondweed(f"pw{k}", k, gb, t=t) for k in range(6)]
    gs = [center + r.normal(0, area*.5, 2) for _ in range(9)]
    for i in range(grass):
        p = gs[r.integers(9)] + r.normal(0, 1.0, 2)
        if not blocked(*p, .3): put(A[r.integers(len(A))], (*p, float(height(*p, pads))), r.normal(0, .35), r.uniform(.6, 1.15))
    for i in range(weeds):
        p = gs[r.integers(9)] + r.normal(0, 1.5, 2)
        if not blocked(*p, .35): put(Bm[r.integers(len(Bm))], (*p, float(height(*p, pads))), r.random()*6.28, r.uniform(.6, 1.05))
    return R, A, Bm, rock
