"""Freshwater colonisers for the sunk trams: zebra mussels, encrusting/fingered river sponge, algae tufts, silt."""
import bpy, math
import numpy as np
from core import *
from riverbed import vnoise, leaf_mat, ribbon_clump

def mussel(name, seed):
    """Zebra mussel: keeled D-shaped paired valves."""
    r = np.random.default_rng(seed); V, F = [], []; n, k = 12, 7
    for s in (-1, 1):
        o = len(V)
        for i in range(k):
            q = i/(k-1)
            for j in range(n):
                a = 2*math.pi*j/n; x = .5+.5*math.cos(a); w = (.23+.10*math.sin(3*x))*x**.35*(1-.12*x); V.append(((.5+(x-.5)*(1-q))-.1*q, w*math.sin(a)*(1-q)+.03*q, s*(.015+.24*math.sqrt(max(0, 1-(1-q)**2)))))
        F += [(o+i*n+j, o+i*n+(j+1) % n, o+(i+1)*n+(j+1) % n, o+(i+1)*n+j) for i in range(k-1) for j in range(n)]
    V = np.array(V) - [.05, 0, 0]; c, s = V[:, 0].copy(), V[:, 2].copy(); V = np.stack([s, V[:, 1], c], 1)          # hinge end down
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.polygons.foreach_set("use_smooth", [True]*len(F)); fix_normals(me)
    m = bpy.data.materials.get("ZebraMussel")
    if not m:
        m, t, out = new_mat("ZebraMussel"); P = t.n('ShaderNodeTexCoord').outputs['Object']; w = t.n('ShaderNodeTexWave', {'Vector': P, 'Scale': 2.6, 'Distortion': 5., 'Detail': 2.}, bands_direction='Z').outputs[1]
        rd = t.n('ShaderNodeObjectInfo').outputs['Random']; c = t.mix(t.ramp(w, .35, .6), (.010, .012, .022), (.045, .055, .095)); c = t.mix(t.math('MULTIPLY', rd, .6), c, (.05, .045, .04))
        t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .38, 'Specular IOR Level': .5}))
    me.materials.append(m); return me

def sponge(name, seed, fingers):
    """Spongilla: lumpy crust, optionally with blunt branching fingers."""
    r = np.random.default_rng(seed); me = bpy.data.metaballs.new(name) if 0 else None
    import bmesh; bm = bmesh.new()
    def blob(c, s): 
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=4, radius=1); tmp = bpy.data.meshes.new("t"); 
        for v in b.verts:
            p = np.array(v.co); q = 1+.55*vnoise(np.array([p[0]*2.1+seed*7+30]), np.array([p[1]*2.1+p[2]*1.7+30]), seed)[0]+.25*vnoise(np.array([p[0]*6+90]), np.array([p[1]*6+p[2]*5+90]), seed+1)[0]; v.co = p*q*s+c
        b.to_mesh(tmp); b.free(); bm.from_mesh(tmp); bpy.data.meshes.remove(tmp)
    for i in range(4): a = r.random()*6.28; blob(np.array([math.cos(a), math.sin(a), 0])*r.uniform(0, .55), np.array([.5, .5, .26])*r.uniform(.7, 1.1))
    if fingers:
        for i in range(7):
            a, d = r.random()*6.28, r.uniform(.1, .6); p = np.array([math.cos(a)*d, math.sin(a)*d, .15]); g = np.array([math.cos(a)*.35, math.sin(a)*.35, 1.]); n = r.integers(3, 6)
            for j in range(n): blob(p, np.array([.17, .17, .22])*(1-.09*j)); p = p + g*.21 + r.normal(0, .04, 3)
    m2 = bpy.data.meshes.new(name); bm.to_mesh(m2); bm.free(); m2.polygons.foreach_set("use_smooth", [True]*len(m2.polygons))
    m = bpy.data.materials.get("RiverSponge")
    if not m:
        m, t, out = new_mat("RiverSponge"); P = t.n('ShaderNodeTexCoord').outputs['Object']; W = t.n('ShaderNodeNewGeometry').outputs['Position']; pore = t.n('ShaderNodeTexVoronoi', {'Vector': P, 'Scale': 13.}).outputs[0]
        rd = t.n('ShaderNodeObjectInfo').outputs['Random']; c = t.mix(t.math('GREATER_THAN', rd, .42), (.62, .13, .025), t.mix(t.math('GREATER_THAN', rd, .74), (.62, .36, .05), (.55, .42, .30))); c = t.mix(t.ramp(pore, .22, .05), c, (.03, .035, .012)); c = t.mix(t.math('MULTIPLY', t.ramp(t.noise(W, 9, 5), .5, .7), .5), c, (.14, .11, .06))
        b = t.n('ShaderNodeBump', {'Height': t.math('ADD', pore, t.noise(P, 24, 4)), 'Strength': .6, 'Distance': .02})
        t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .85, 'Normal': b, 'Subsurface Weight': .25, 'Subsurface Scale': .02}))
    m2.materials.append(m); return m2

def anemone(name, seed):
    """Plumose anemone: smooth column, frilled crown."""
    r = np.random.default_rng(seed); mb = MB(); m = [_anem(k) for k in (0, 1)][seed % 2]; prof = [(.26, 0), (.20, .05), (.15, .25), (.15, .55), (.20, .72), (.30, .80), (.12, .83), (0, .80)]; mb.lathe(prof, (0, 0, 0), 'z', m, 20)
    for i in range(170):
        a = r.random()*6.28; q = r.random()**.6*.30; d = np.array([math.cos(a), math.sin(a), 0]); p = d*q+[0, 0, .80]; l = r.uniform(.16, .30); o = d*(q*2.2)+[0, 0, .75]+r.normal(0, .18, 3); mb.tube([p, p+o*l*.6, p+o*l+[0, 0, -.05*q]], [.013, .009, .003], m, 4, False)
    o = mb.obj(name); me = o.data; bpy.data.objects.remove(o); return me
def _anem(k):
    n = "Anemone%d" % k; m = bpy.data.materials.get(n)
    if m: return m
    m, t, out = new_mat(n); c = [(.72, .66, .54), (.62, .25, .20)][k]; t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .45, 'Subsurface Weight': .5, 'Subsurface Scale': .03})); return m
def whip(name, seed):
    """Sea whip: slender forked colony."""
    r = np.random.default_rng(seed); mb = MB(); n = "SeaWhip%d" % (seed % 2); m = bpy.data.materials.get(n) or simple(n, [(.52, .11, .02), (.24, .05, .17)][seed % 2], .75)
    def grow(p, d, l, w, k):
        P = [p]; 
        for i in range(6): d = d+r.normal(0, .10, 3)+[0, 0, .08]; d /= np.linalg.norm(d); p = p+d*l/6; P.append(p)
        mb.tube(P, np.linspace(w, w*.75, 7), m, 6)
        if k:
            for j in (2, 3, 5): e = d+r.normal(0, .55, 3); e[2] = abs(e[2])+.3; grow(np.array(P[j]), e/np.linalg.norm(e), l*.72, w*.8, k-1)
    grow(np.zeros(3), np.array([0, 0, 1.]), .55, .020, 2); o = mb.obj(name); me = o.data; bpy.data.objects.remove(o); return me

def colonise(objs, seed=0, mussels=2600, sponges=60, tufts=220, amount=1., zmin=0., lean=(.55, .2), marine=True, col=None):
    """Scatter growth on the evaluated tram surface: patchy, denser on ledges and the roof, never covering the livery."""
    from mathutils import Vector, Quaternion
    r = np.random.default_rng(seed); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); T, N = [], []
    for o in objs:
        if o.type != 'MESH': continue
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); n = len(me.loop_triangles); vi = np.empty(n*3, int); me.loop_triangles.foreach_get("vertices", vi); co = np.empty(len(me.vertices)*3); me.vertices.foreach_get("co", co)
        M = np.array(o.matrix_world); P = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; T.append(P[vi.reshape(-1, 3)]); e.to_mesh_clear()
    T = np.concatenate(T); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); A = np.linalg.norm(N, axis=1); N /= A[:, None]+1e-12
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([tuple(p) for p in T.reshape(-1, 3)], [(i*3, i*3+1, i*3+2) for i in range(len(T))])
    def pick(n, up):
        w = A*np.clip(up(N), 0, None); i = r.choice(len(T), n, p=w/w.sum()); a, b = r.random(n), r.random(n); f = a+b > 1; a[f], b[f] = 1-a[f], 1-b[f]; t = T[i]
        return t[:, 0]+(t[:, 1]-t[:, 0])*a[:, None]+(t[:, 2]-t[:, 0])*b[:, None], N[i]
    patch = lambda p, s, k: vnoise(p[:, 0]*s+11+k, (p[:, 1]*.9+p[:, 2])*s+23+k, 20+k)
    def orient(n, jitter):
        n = Vector(n + r.normal(0, jitter, 3)).normalized(); return (n.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), r.random()*6.28)).to_euler()
    C = col or bpy.data.collections.new("growth")
    if not col: bpy.context.scene.collection.children.link(C)
    made = []
    def inst(me, p, rot, s): o = bpy.data.objects.new("g", me); o.location = p; o.rotation_euler = rot; o.scale = s if hasattr(s, '__len__') else (s,)*3; C.objects.link(o); made.append(o)
    MM = [mussel(f"mus{k}", k) for k in range(4)]; p, n = pick(int(mussels*9*amount), lambda N: .35+.65*np.clip(N[:, 2], -.3, 1)); ok = (patch(p, 1.15, 0)+.55*patch(p, 4.2, 1) > .27) & (p[:, 2] > zmin); p, n = p[ok][:int(mussels*amount)], n[ok]
    for a, b in zip(p, n): inst(MM[r.integers(4)], a, orient(b, .55), r.uniform(.028, .062))
    SS = [sponge(f"sp{k}", k, k > 2) for k in range(6)]; p, n = pick(int(sponges*8*amount), lambda N: np.clip(N[:, 2]+.62, 0, 1)); ok = (patch(p, .8, 3) > .12) & (p[:, 2] > zmin+.2); p, n = p[ok][:int(sponges*amount)], n[ok]
    for a, b in zip(p, n): s = r.uniform(.05, .17); inst(SS[r.integers(6)], a, orient(b*.6+np.array([0, 0, .4]), .12), (s, s, s*r.uniform(.8, 1.2)))
    g = leaf_mat("Bryozoan", (.09, .035, .02), (.24, .15, .07)); G = [ribbon_clump(f"alg{k}", 80+k, g, 30, (.05, .24), .0045, lean, spread=.05) for k in range(5)]
    p, n = pick(int(tufts*6*amount), lambda N: np.clip(N[:, 2]+.12, 0, 1)); ok = (patch(p, 1.0, 5) > .02) & (p[:, 2] > zmin); p = p[ok][:int(tufts*amount)]
    for a in p: inst(G[r.integers(5)], a, (0, 0, r.normal(0, .4)), r.uniform(.5, 1.3))
    if marine:
        AA = [anemone(f"an{k}", k) for k in range(4)]; WW = [whip(f"wh{k}", k) for k in range(5)]
        p, n = pick(int(sponges*9), lambda N: np.clip(N[:, 2]-.15, 0, 1)); ok = (patch(p, .9, 7) > .04) & (p[:, 2] > zmin+.2); p, n = p[ok][:int(sponges*1.2)], n[ok]
        for a, b in zip(p, n): inst(AA[r.integers(4)], a, orient(b*.35+np.array([0, 0, .8]), .15), r.uniform(.09, .24))
        p, n = pick(int(sponges*7), lambda N: np.clip(N[:, 2]+.1, 0, 1)); ok = (patch(p, .8, 9) > .06) & (p[:, 2] > zmin+.2); p, n = p[ok][:int(sponges*.8)], n[ok]
        for a, b in zip(p, n): inst(WW[r.integers(5)], a, orient(b*.4+np.array([0, 0, .6]), .15), r.uniform(.30, .70))
    colonise.made = made; return bvh
