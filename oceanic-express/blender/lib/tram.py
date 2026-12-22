"""Heritage Oceanic Express tram. X = length, Y = width, Z = up, rail head at z=0. Units: metres.
build(state=...) gives one vehicle in any story state: complete, stripped, or aged on the riverbed."""
import bpy, math
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from core import *

Z0, FLOOR, DOOR0, BELT, SILL, HEAD, FASCIA, EAVE = .62, .86, .78, 1.60, 1.72, 2.66, 2.80, 3.12
HW = 1.25

class Body:
    def __init__(s, xs=5.4, nose=1.15):
        s.xs, s.nose = xs, nose
        t = np.linspace(-np.pi/2, np.pi/2, 200); n = 2/2.7
        nx = xs + nose*np.abs(np.cos(t))**n; ny = HW*np.sign(np.sin(t))*np.abs(np.sin(t))**n
        P = np.concatenate([[(-xs, -HW)], np.stack([nx, ny], 1), np.stack([-nx, -ny], 1)])
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        keep = np.r_[True, np.diff(d) > 1e-6]; s.P, s.d = P[keep], d[keep]; s.per = s.d[-1]
        s.N = (s.per - 4*xs)/2
        s.front = 2*xs + s.N/2; s.rear = s.per - s.N/2
    def xy(s, S):
        S = np.mod(S, s.per); return np.stack([np.interp(S, s.d, s.P[:, 0]), np.interp(S, s.d, s.P[:, 1])], -1)
    def nrm(s, S):
        a, b = s.xy(np.asarray(S) - .02), s.xy(np.asarray(S) + .02); T = b - a
        T /= np.linalg.norm(T, axis=-1, keepdims=True); return np.stack([T[..., 1], -T[..., 0]], -1)
    def map(s, S, Z, off=0.):
        S, Z = np.asarray(S, float), np.asarray(Z, float)
        tuck = .10*np.clip((1.05 - Z)/.45, 0, 1)**2
        p = s.xy(S) + s.nrm(S)*(np.asarray(off) - tuck)[..., None]
        return np.concatenate([p, Z[..., None]], -1)
    def side(s, x, far=False):
        """perimeter coordinate of a given x on the near (y<0) or far side"""
        return x + s.xs if not far else 2*s.xs + s.N + (s.xs - x)

def rrect(c, w, z0, z1, r, n=5, rt=None):
    """Rounded rectangle loop in (s,z), counter-clockwise; rt = top corner radius."""
    rt = r if rt is None else rt; P = []
    for cx, cz, rad, a0 in ((c+w/2-r, z0+r, r, -90), (c+w/2-rt, z1-rt, rt, 0), (c-w/2+rt, z1-rt, rt, 90), (c-w/2+r, z0+r, r, 180)):
        for a in np.radians(np.linspace(a0, a0+90, n+1)): P.append((cx+rad*math.cos(a), cz+rad*math.sin(a)))
    P = np.array(P)
    Q = []                                   # densify so loops follow the curved nose
    for i in range(len(P)):
        a, b = P[i], P[(i+1) % len(P)]; k = max(1, int(np.linalg.norm(b-a)/.12))
        Q += [a + (b-a)*j/k for j in range(k)]
    return np.array(Q)

def inside(P, pts):
    x, y = pts[:, 0], pts[:, 1]; c = np.zeros(len(pts), bool)
    for i in range(len(P)):
        (x1, y1), (x2, y2) = P[i], P[i-1]
        with np.errstate(divide='ignore', invalid='ignore'):
            c ^= ((y1 > y) != (y2 > y)) & (x < (x2-x1)*(y-y1)/(y2-y1) + x1)
    return c

def sweep(mb, B, loop, w, o0, o1, m, closed=True):
    """Rectangular-section trim following a loop on the body surface."""
    L = np.asarray(loop, float)
    T = (np.roll(L, -1, 0) - np.roll(L, 1, 0)) if closed else np.gradient(L, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N = np.stack([T[:, 1], -T[:, 0]], 1)
    rows = [B.map(*(L + N*a).T, np.full(len(L), o)) for a, o in ((-w/2, o0), (-w/2, o1), (w/2, o1), (w/2, o0))]
    V = np.stack(rows, 1).reshape(-1, 3); k = len(L)
    F = [(i*4+j, i*4+(j+1) % 4, ((i+1) % k)*4+(j+1) % 4, ((i+1) % k)*4+j) for i in range(k if closed else k-1) for j in range(4)]
    if not closed: F += [(0, 1, 2, 3), tuple((k-1)*4+j for j in (3, 2, 1, 0))]
    mb.add(V, F, m, True)

def pane(mb, B, loop, off, m):
    """Flat/curved infill for a loop."""
    c = loop.mean(0); pts = [Vector(p) for p in loop]
    lo, hi = loop.min(0), loop.max(0)
    g = np.array([(a, b) for a in np.arange(lo[0]+.1, hi[0], .1) for b in (lo[1]*.67+hi[1]*.33, lo[1]*.33+hi[1]*.67)])
    g = g[inside(loop, g)] if len(g) else g
    n = len(pts); v, _, f, *_ = delaunay_2d_cdt(pts + [Vector(p) for p in g], [(i, (i+1) % n) for i in range(n)], [], 0, 1e-5)
    v = np.array([tuple(p) for p in v]); f = [t for t in f if inside(loop, v[list(t)].mean(0)[None])[0]]
    mb.add(B.map(v[:, 0], v[:, 1], np.full(len(v), off)), f, m, True)

# ------------------------------------------------------------------ materials
def aged(name, col, rough, metal=0., coat=0., age=0., algae=0., wood=False, scale=1.):
    """Painted / metal surface with crevice dirt; age → rust and faded paint, algae → biofilm and sediment on upward faces."""
    m, t, out = new_mat(name)
    geo = t.n('ShaderNodeNewGeometry'); co = t.n('ShaderNodeTexCoord').outputs['Object']
    sep = t.n('ShaderNodeSeparateXYZ', {0: co}); nz = t.n('ShaderNodeSeparateXYZ', {0: geo.outputs['Normal']}).outputs[2]
    ao = t.n('ShaderNodeAmbientOcclusion', {'Distance': .12}, samples=4, only_local=True).outputs['AO']
    big, fine = t.noise(co, 1.7*scale, 8, .62), t.noise(co, 26*scale, 6, .6)
    if wood:
        w = t.n('ShaderNodeMapping', {'Vector': co, 'Scale': (1.2, 14, 14)}).outputs[0]
        g = t.noise(w, 3, 8, .65, .6); c = t.mix(t.ramp(g, .3, .7), [k*.45 for k in col], col)
    else: c = t.mix(t.ramp(big, .35, .7), [k*.86 for k in col], col)
    # grime: crevices and lower panels
    low = t.ramp(sep.outputs[2], 1.5, .6); streak = t.noise(t.n('ShaderNodeMapping', {'Vector': co, 'Scale': (9, 9, .5)}).outputs[0], 1.6, 5)
    dirt = t.math('MULTIPLY', t.math('ADD', t.ramp(ao, .85, .3), t.math('MULTIPLY', low, t.ramp(streak, .42, .72))), .45 + .4*age, clamp=True)
    c = t.mix(dirt, c, (.035, .028, .02)); r = t.math('ADD', rough, t.math('MULTIPLY', dirt, .35), clamp=True)
    r = t.math('ADD', r, t.math('MULTIPLY', t.math('SUBTRACT', fine, .5), .12), clamp=True)
    met, h = metal, t.math('MULTIPLY', fine, .15)
    if age:
        f = t.math('ADD', t.math('MULTIPLY', big, .75), t.math('MULTIPLY', fine, .25))
        f = t.math('ADD', f, t.math('MULTIPLY', t.ramp(ao, .9, .3), .14))
        rust = t.ramp(f, .70 - .16*age, .76 - .16*age)
        rc = t.mix(t.ramp(fine, .3, .7), (.05, .018, .008), (.21, .075, .024))
        c = t.mix(rust, t.mix(.35*age, c, (.16, .22, .2)), rc); r = t.math('ADD', r, t.math('MULTIPLY', rust, .5), clamp=True)
        met = t.math('MULTIPLY', t.math('SUBTRACT', 1., rust), metal); h = t.math('ADD', h, t.math('MULTIPLY', rust, .5)); coat *= 1 - age
    if algae:
        up = t.ramp(nz, -.1, .95); a1 = t.noise(co, 3.1, 9, .7); a2 = t.noise(co, 55, 4, .7)
        k = t.math('ADD', a1, t.math('MULTIPLY', up, .30)); k = t.math('ADD', k, t.math('MULTIPLY', t.math('SUBTRACT', a2, .5), .3))
        film = t.ramp(k, .80 - .34*algae, .98 - .34*algae)
        gc = t.mix(t.ramp(a2, .3, .7), (.018, .03, .008), (.085, .105, .028))
        gc = t.mix(t.math('MULTIPLY', t.ramp(nz, .5, .95), t.ramp(a1, .4, .6)), gc, (.17, .145, .09))     # settled silt
        c = t.mix(t.math('MULTIPLY', film, .93), c, gc); r = t.math('ADD', r, t.math('MULTIPLY', film, .6), clamp=True)
        met = t.math('MULTIPLY', t.math('SUBTRACT', 1., film), met)
        h = t.math('ADD', h, t.math('MULTIPLY', film, t.math('ADD', .8, t.math('MULTIPLY', a2, 1.6)))); coat = 0
    bump = t.n('ShaderNodeBump', {'Height': h, 'Strength': .25 if not (age or algae) else .7, 'Distance': .004 if not algae else .012})
    b = t.n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': r, 'Metallic': met, 'Normal': bump, 'Coat Weight': coat, 'Coat Roughness': .06})
    t.set(out.inputs[0], b); return m

def materials(tag, age=0., algae=0., lit=0., style='heritage'):
    A = dict(age=age, algae=algae)
    M = dict(
        teal=aged(tag+"PaintTurquoise", (.004, .125, .135), .28, coat=.8, **A),
        ivory=aged(tag+"PaintIvory", (.74, .62, .40), .32, coat=.6, **A),
        deep=aged(tag+"PaintFadedRed", (.235, .026, .018), .3, coat=.7, **A),
        roof=aged(tag+"RoofCanvas", (.42, .40, .34), .7, **A),
        brass=aged(tag+"Brass", (.72, .44, .13), .24, 1., **A),
        steel=aged(tag+"Steel", (.38, .37, .35), .38, 1., **A),
        iron=aged(tag+"CastIron", (.035, .036, .038), .55, .6, **A),
        wood=aged(tag+"Mahogany", (.24, .085, .028), .35, coat=.4, wood=True, **A),
        slat=aged(tag+"OakSlats", (.42, .22, .08), .4, coat=.3, wood=True, **A),
        cream=aged(tag+"CeilingIvory", (.72, .64, .47), .45, **A),
        rubber=simple(tag+"Rubber", (.012, .012, .012), .7),
        leather=simple(tag+"Leather", (.10, .035, .015), .45),
        gold=aged(tag+"GoldLeaf", (.83, .55, .17), .3, .9, age=age*.6, algae=algae*.55))
    m, t, out = new_mat(tag+"Glass")
    if algae:      # any surviving pane is filmed over
        b = t.n('ShaderNodeBsdfPrincipled', {'Base Color': (.05, .08, .05), 'Roughness': .4, 'Alpha': .55}); t.set(out.inputs[0], b)
    else:          # thin architectural glass: fresnel reflection over a faintly tinted transparent pane
        co = t.n('ShaderNodeTexCoord').outputs['Object']
        bp = t.n('ShaderNodeBump', {'Height': t.noise(co, 1.3, 2), 'Strength': .06, 'Distance': .1})
        f = t.n('ShaderNodeFresnel', {'IOR': 1.52, 'Normal': bp}); g = t.n('ShaderNodeBsdfGlossy', {'Roughness': .02, 'Normal': bp})
        tr = t.n('ShaderNodeBsdfTransparent', {0: (.86, .93, .90)})
        t.set(out.inputs[0], t.n('ShaderNodeMixShader', {0: t.math('MULTIPLY', f, 1.6, clamp=True), 1: tr, 2: g}))
    M['glass'] = m
    if style == 'steel':                                    # the newer fleet: bare fluted stainless with a blue band
        for k in ('teal', 'ivory', 'cream', 'roof'):
            m, t, out = new_mat(tag+"Stainless_"+k); co = t.n('ShaderNodeTexCoord').outputs['Object']; z = t.n('ShaderNodeSeparateXYZ', {0: co}).outputs[2]
            fl = t.math('ABSOLUTE', t.math('SINE', t.math('MULTIPLY', z, 42.))); sp = t.noise(t.n('ShaderNodeMapping', {'Vector': co, 'Scale': (.6, 9, 40)}).outputs[0], 3, 5)
            bp = t.n('ShaderNodeBump', {'Height': fl if k != 'cream' else sp, 'Strength': .9 if k in ('teal', 'roof') else .12, 'Distance': .02})
            t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': t.mix(sp, (.66, .68, .69), (.88, .89, .89)), 'Metallic': .55, 'Roughness': .24, 'Normal': bp})); M[k] = m
        M['deep'] = simple(tag+"BlueBand", (.012, .07, .24), .3); M['gold'] = M['brass'] = M['wood'] = simple(tag+"Trim", (.55, .56, .57), .25, 1.)
    def lamp(n, col, s):
        m, t, out = new_mat(tag+n); t.set(out.inputs[0], t.n('ShaderNodeEmission', {0: col, 1: s})) if s else \
            t.set(out.inputs[0], t.n('ShaderNodeBsdfPrincipled', {'Base Color': (.6, .6, .5), 'Roughness': .15})); return m
    M['bulb'] = lamp("Bulb", (1, .66, .30), 14*lit); M['head'] = lamp("Headlamp", (1, .80, .52), 60*lit); M['tail'] = lamp("Marker", (1, .55, .2), 9*lit)
    M['sign'] = lamp("SignGlow", (1, .75, .42), 2.2*lit)
    return M

# ------------------------------------------------------------------ parts
def openings(B, kind):
    """(loops, type) for every window and door."""
    W, D, F = [], [], []
    if kind == 'long': doors, bays = [(-4.72, .98), (0, 1.25), (4.72, .98)], [(-4.02, -.80, 4), (.80, 4.02, 4)]
    else: doors, bays = [(-2.75, .9), (2.75, .9)], [(-2.10, 2.10, 6)]
    for far in (0, 1):
        for x, w in doors: D.append((B.side(x, far), w))
        for a, b, n in bays:
            p = (b-a)/n
            for i in range(n): W.append((B.side(a+p*(i+.5), far), p-.13))
        if kind == 'long':
            for x in (-5.33, 5.33): pass
    for c in (B.front, B.rear):
        for k, w in ((-.86, .60), (0, .84), (.86, .60)): F.append((c+k, w))
    return W, D, F

def wall(B, M, loops):
    z_lines = [Z0, .72, .84, .96, 1.08, BELT, FASCIA, EAVE]
    pts, edges = [], []
    def poly(P, closed):
        o = len(pts); pts.extend(Vector(p) for p in P); n = len(P)
        edges.extend((o+i, o+(i+1) % n) for i in range(n if closed else n-1))
    S = np.unique(np.concatenate([np.linspace(0, 2*B.xs, 23), 2*B.xs+np.linspace(0, B.N, 48),
                                  2*B.xs+B.N+np.linspace(0, 2*B.xs, 23), 4*B.xs+B.N+np.linspace(0, B.N, 48)]).round(5))
    for z in z_lines: poly([(a, z) for a in S], False)
    for z in np.linspace(1.2, 2.7, 9): pts.extend(Vector((a, z)) for a in S)
    for L in loops: poly(L, True)
    v, _, f, *_ = delaunay_2d_cdt(pts, edges, [], 0, 1e-5)
    v = np.array([tuple(p) for p in v]); f = np.array([t for t in f if len(t) == 3]); c = v[f].mean(1)
    hole = np.zeros(len(f), bool)
    for L in loops: hole |= inside(L, c)
    f, c = f[~hole], c[~hole]
    mb = MB(); V = B.map(v[:, 0], v[:, 1])
    order = [M['teal'], M['ivory'], M['deep'], M['wood'], M['wood'], M['cream']]
    mb.v = [tuple(p) for p in V]; mb.f = [tuple(map(int, t)) for t in f]
    mb.m = [0 if z < BELT else 1 if z < FASCIA else 2 for z in c[:, 1]]; mb.mats = order
    import bmesh
    me = bpy.data.meshes.new("wall"); me.from_pydata(mb.v, [], mb.f)
    for m in order: me.materials.append(m)
    me.polygons.foreach_set("material_index", mb.m)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    flat = lambda q: abs(q.center.x) < B.xs - .01 and q.center.z > 1.08      # planar panels stay perfectly flat
    sm = [not flat(q) for q in me.polygons]; me.set_sharp_from_angle(angle=math.radians(30)); me.polygons.foreach_set("use_smooth", sm)
    o = bpy.data.objects.new("wall", me)
    so = o.modifiers.new("thick", "SOLIDIFY"); so.thickness = .06; so.offset = -1; so.material_offset = 3; so.material_offset_rim = 3
    return o

def roof(mb, B, M, kind):
    t = np.linspace(0, 2*np.pi, 1, endpoint=False)
    S = np.unique(np.concatenate([np.linspace(0, 2*B.xs, 9), 2*B.xs+np.linspace(0, B.N, 40), 2*B.xs+B.N+np.linspace(0, 2*B.xs, 9),
                                  4*B.xs+B.N+np.linspace(0, B.N, 40)[:-1]]).round(5))[:]
    base = B.xy(S) + B.nrm(S)*.07; n = len(S)
    def ring(k, z, sx=None):
        x = np.sign(base[:, 0])*(np.minimum(np.abs(base[:, 0]), B.xs) + np.maximum(np.abs(base[:, 0])-B.xs, 0)*(k if sx is None else sx))
        return np.stack([x, base[:, 1]*k, np.full(n, z)], 1)
    def skin(R, m):
        V = np.concatenate(R); F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(R)-1) for j in range(n)]
        mb.add(V, F, m, True)
    a = np.radians(np.linspace(0, 84, 12)); H = .36
    prof = [(1-(1-math.cos(x))*1.0, EAVE+.05+H*math.sin(x)) for x in a]
    skin([ring(.97, EAVE-.03), ring(1, EAVE-.03), ring(1, EAVE+.05)], M['ivory'])       # gutter
    R = [ring(k, z) for k, z in prof]; skin(R, M['roof'])
    top = R[-1]; q = len(S)
    skin([ring(.95, EAVE-.02), ring(.80, EAVE+.18), ring(.3, EAVE+.30)], M['cream'])      # ceiling
    V = ring(.3, EAVE+.30); mb.add(V, [tuple(range(n))], M['cream'])
    mb.add(top, [tuple(range(n))], M['roof'])
    if kind == 'long' or kind == 'classic':
        # clerestory lantern
        x0 = B.xs + .25; hw, z0, z1 = .56, EAVE+.22, EAVE+.60
        m = 28; th = np.linspace(-np.pi/2, np.pi/2, m)
        P = np.concatenate([np.stack([x0-hw+hw*1.15*np.cos(th), hw*np.sin(th)], 1), np.stack([-(x0-hw+hw*1.15*np.cos(th)), -hw*np.sin(th)], 1)])
        c = len(P); rows = [np.c_[P, np.full(c, z0)], np.c_[P, np.full(c, z1)]]
        P2 = P + np.sign(P)*.05
        for k, z in [(1, z1), (1, z1+.035)] + [(math.cos(x), z1+.035+.10*math.sin(x)) for x in np.radians([20, 40, 60, 80])]:
            rows.append(np.c_[np.sign(P2[:, 0])*(np.abs(P2[:, 0])-(1-k)*hw), P2[:, 1]*k, np.full(c, z)])
        V = np.concatenate(rows); mk = lambda i: [(i*c+j, i*c+(j+1) % c, (i+1)*c+(j+1) % c, (i+1)*c+j) for j in range(c)]
        mb.add(V, mk(0), M['ivory'], True)
        for i in range(1, len(rows)-1): mb.add(V, mk(i), M['roof'], True)
        mb.add(rows[-1], [tuple(range(c))], M['roof'])
        k = int((x0-hw)*2/.78); xs = np.linspace(-(x0-hw)+.3, (x0-hw)-.3, k)
        for x in xs:
            for s in (-1, 1):
                mb.box((x, s*(hw+.004), z0+.23), (.60, .02, .20), M['wood']); mb.box((x, s*(hw+.012), z0+.23), (.53, .02, .14), M['sign'])
                mb.box((x, s*(hw+.018), z0+.23), (.02, .02, .15), M['wood'])
    for x in np.linspace(-B.xs*.75, B.xs*.75, 5 if kind == 'long' else 3):      # ventilator cowls
        mb.lathe([(.0, .23), (.10, .22), (.13, .17), (.13, .15), (.07, .14), (.07, 0)], (x, 0, EAVE+.70), 'z', M['steel'], 20)
    for y in (-.98, .98): mb.box((0, y, EAVE+.27), (B.xs*1.7, .10, .03), M['slat'])       # roof walk boards
    for x in np.linspace(-B.xs*.8, B.xs*.8, 8):
        for y in (-.98, .98): mb.box((x, y, EAVE+.22), (.05, .10, .10), M['iron'])

def pole(mb, M, B, down=False):
    x = -.6; z = EAVE+.86; mb.box((x, 0, z-.08), (.9, .34, .06), M['iron']); mb.lathe([(.13, 0), (.13, .10), (.07, .16), (.07, .24)], (x, 0, z-.05), 'z', M['iron'], 20)
    e = (-B.xs-1.2, 0, z+(.30 if down else 1.55)); mb.tube([(x+.1, 0, z+.16), e], [.030, .016], M['steel']); mb.tube([(x+.35, -.07, z+.10), (x-.55, -.05, z+.14)], .03, M['steel'])
    mb.tube([(x+.35, .07, z+.10), (x-.55, .05, z+.14)], .03, M['steel']); mb.lathe([(.0, -.02), (.05, -.02), (.035, 0), (.05, .02), (0, .02)], (e[0], 0, e[2]+.03), 'y', M['brass'], 16)

def truck(mb, M, cx, wb=1.55):
    for sx in (-1, 1):
        x = cx + sx*wb/2; mb.tube([(x, -.95, .34), (x, .95, .34)], .06, M['steel'], 14)
        for s in (-1, 1):
            y = s*.7175
            p = [(.07, -.07), (.10, -.07), (.10, -.045), (.13, -.02), (.25, -.012), (.285, -.045), (.34, -.045), (.345, .035), (.375, .042), (.375, .07), (.29, .07), (.25, .02), (.13, .02), (.10, .05), (.07, .05)]
            mb.lathe([(r, -a*s) for r, a in p], (x, y, .345), 'y', M['steel'], 48)
            mb.box((x, s*.985, .345), (.23, .17, .24), M['iron']); mb.lathe([(0, s*.025), (.075, s*.02), (.085, 0)], (x, s*1.07, .345), 'y', M['iron'], 18)
            for dx in (-.17, .17):                              # primary coil springs
                h = np.linspace(0, 1, 70); mb.tube(np.stack([x+dx+.042*np.cos(h*30), s*.985+.042*np.sin(h*30), .36+.17*h], 1), .012, M['steel'], 6)
    for s in (-1, 1):
        y = s*.985
        mb.box((cx, y, .56), (wb+.75, .09, .07), M['iron']); mb.box((cx, y, .25), (wb-.35, .06, .05), M['iron'])
        for d in (-.45, .45): mb.box((cx+d, y, .40), (.07, .07, .30), M['iron'])
        for k in range(6): mb.box((cx, y+s*.02, .33+k*.026), (.86-.12*k, .08, .02), M['steel'])   # leaf spring
        for sx in (-1, 1):                                         # brake shoes
            mb.box((cx+sx*(wb/2-.42), s*.72, .36), (.07, .10, .30), M['iron'])
    mb.box((cx, 0, .50), (.32, 1.95, .13), M['iron']); mb.lathe([(.22, -.55), (.25, -.5), (.25, .4), (.2, .45)], (cx+.38, 0, .36), 'y', M['iron'], 20)

def interior(mb, M, B, seats, kind):
    fx = B.xs+.75; mb.box((0, 0, FLOOR-.04), (2*B.xs+.3, 2.30, .06), M['slat'])
    for s in (-1, 1): mb.box((s*(B.xs+.45), 0, FLOOR-.04), (.75, 1.9, .06), M['slat'])
    for y in np.linspace(-1.05, 1.05, 22): mb.box((0, y, FLOOR-.006), (2*B.xs, .012, .012), M['iron'])
    for x in np.linspace(-B.xs+.3, B.xs-.3, 9):                             # ceiling ribs + globe lamps
        mb.tube([(x, -1.1, EAVE), (x, -.85, EAVE+.18), (x, 0, EAVE+.285), (x, .85, EAVE+.18), (x, 1.1, EAVE)], .018, M['wood'], 6)
    for x in np.linspace(-B.xs+.65, B.xs-.65, 7):
        mb.lathe([(.07, .24), (.06, .21), (.035, .20)], (x, 0, EAVE+.03), 'z', M['brass'], 16)
        mb.lathe([(.03, .20), (.075, .16), (.085, .11), (.06, .05), (0, .035)], (x, 0, EAVE+.03), 'z', M['bulb'], 16)
    for y in (-.62, .62):                                             # grab rail and leather straps
        mb.tube([(-B.xs+.4, y, 2.78), (B.xs-.4, y, 2.78)], .016, M['brass'], 8)
        for x in np.arange(-B.xs+.7, B.xs-.5, .38):
            mb.box((x, y, 2.67), (.028, .008, .20), M['leather']); a = np.linspace(0, 2*np.pi, 13)
            mb.tube(np.stack([x+.055*np.sin(a), np.full(13, y), 2.52+.055*np.cos(a)], 1), .009, M['ivory'], 6, False)
    for x in ((-3.9, -1.0, 1.0, 3.9) if kind == 'long' else (-2.1, 2.1)):
        for y in (-.42, .42): mb.tube([(x, y, FLOOR), (x, y, EAVE+.24)], .019, M['brass'], 10)
    if seats:
        for x, y in seat_spots(B, kind): seat(mb, M, x, y)

def seat_spots(B, kind):
    return [(x, sd*.80) for x in np.arange(-B.xs+1.6, B.xs-1.5, .78) if kind != 'long' or abs(x) > 1.05 for sd in (-1, 1)]
def seat(mb, M, x, y):
    """Reversible slatted bench on brass frames."""
    for k in range(6): mb.box((x-.17+.07*k, y, FLOOR+.44+.004*abs(k-3)), (.055, .72, .02), M['slat'])
    for k in range(5): mb.box((x-.24-.018*k, y, FLOOR+.53+.075*k), (.018, .72, .058), M['slat'])
    for e in (-.36, .36):
        mb.tube([(x+.2, y+e, FLOOR+.42), (x-.2, y+e, FLOOR+.42), (x-.25, y+e, FLOOR+.5), (x-.34, y+e, FLOOR+.93)], .014, M['brass'], 8)
        mb.tube([(x+.12, y+e, FLOOR+.42), (x+.14, y+e, FLOOR)], .016, M['iron'], 8); mb.tube([(x-.14, y+e, FLOOR+.42), (x-.16, y+e, FLOOR)], .016, M['iron'], 8)

def text(body, size, loc, rot, m, col, ext=.004, space=1.12):
    c = bpy.data.curves.new("txt", 'FONT'); c.body = body; c.size = size; c.extrude = ext; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_character = space
    c.font = bpy.data.fonts.load("/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf", check_existing=True)
    o = bpy.data.objects.new("txt", c); o.location = loc; o.rotation_euler = rot; o.data.materials.append(m); col.objects.link(o); return o

def wrap(B, body, size, s0, z0, m, col, off=.003):
    """Signwriting that follows the curved nose."""
    o = text(body, size, (0, 0, 0), (0, 0, 0), m, col, 0., 1.1); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    V = np.empty(len(me.vertices)*3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3)
    me.vertices.foreach_set("co", B.map(s0+V[:, 0], z0+V[:, 1], np.full(len(V), off)).ravel()); me.update()
    if not me.materials: me.materials.append(m)
    q = bpy.data.objects.new("number", me); col.objects.link(q); return q

def build(name="tram", kind='long', number="1907", age=0., algae=0., lit=0., glass=True, doors=True, seats=True, trucks=True, polefit=True, open_doors=0., split=False, glow=False, style='heritage'):
    """Returns a collection holding the whole vehicle, all parented to an empty called <name>_root."""
    B = Body() if kind == 'long' else Body(xs=3.35, nose=1.05)
    M = materials(name+"_", age, algae, lit, style); col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(col)
    W, D, F = openings(B, kind)
    wl = [rrect(c, w, SILL, HEAD, .05, rt=.16) for c, w in W]; dl = [rrect(c, w, DOOR0, HEAD+.05, .03, rt=.12) for c, w in D]
    fl = [rrect(c, w, SILL-.02, HEAD, .06, rt=.12) for c, w in F]
    col.objects.link(wall(B, M, wl+dl+fl))
    t = MB(); parts = []
    def part(kind, c):
        """Own object per removable part when split, else the shared fittings mesh."""
        if not split: return t
        q = MB(); parts.append((kind, c, q)); return q
    if glow:
        m, tt, out = new_mat(name+"_Glow"); P = tt.n('ShaderNodeTexCoord').outputs['Object']; g = tt.ramp(tt.n('ShaderNodeSeparateXYZ', {0: P}).outputs[2], .8, 2.7, .45, 1.1)
        em = tt.n('ShaderNodeEmission', {0: tt.mix(tt.noise(P, 1.1, 3), (1, .40, .10), (1, .62, .26)), 1: 0.}); em.name = 'GLOW'; tt.set(out.inputs[0], em); M['glow'] = m; gm = MB()
        for L in wl+dl+fl: pane(gm, B, L, -.16, m)
        go = gm.obj("windowglow", col=col); go.hide_render = True; M['glowobj'] = go
    for L in wl+fl: sweep(t, B, L, .045, -.05, .014, M['wood'])
    for L in dl: sweep(t, B, L, .05, -.06, .016, M['brass'])
    ds = sorted((c-w/2-.03, c+w/2+.03) for c, w in D)
    def band(z, h, o0, o1, m, skip=True):
        cuts = ds if skip else []; a = 0.
        for lo, hi in [(p, q) for p, q in cuts] + [(B.per, None)]:
            if lo > a: S = np.linspace(a, lo, max(2, int((lo-a)/.05))); sweep(t, B, np.c_[S, np.full(len(S), z)], h, -.005, o1, m, False)
            a = hi
    band(BELT, .05, 0, .022, M['brass']); band(1.52, .012, 0, .006, M['gold']); band(FASCIA, .03, 0, .02, M['wood'], False); band(Z0+.03, .07, 0, .015, M['iron'], False)
    band(EAVE-.05, .012, 0, .006, M['gold'], False)
    # coach-lined panels between doors, rivet rows
    pan = []
    for i in range(len(ds)):
        a = ds[i][1]; b = ds[(i+1) % len(ds)][0] + (B.per if i == len(ds)-1 else 0)
        if b-a > .5: pan.append(((a+b)/2, b-a-.16))
    for c, w in pan:
        P = rrect(c, w, .90, 1.44, .10); sweep(t, B, P, .012, -.002, .0035, M['gold']); P = rrect(c, w-.07, .935, 1.405, .08); sweep(t, B, P, .005, -.002, .003, M['ivory'])
    ico = [(0, 0, 1)] + [(math.cos(a), math.sin(a), 0) for a in np.arange(6)*np.pi/3]
    def rivets(S, z):
        for s in S:
            p, n = B.map(s, z), B.nrm(s); u = np.array([-n[1], n[0], 0]); w3 = np.array([n[0], n[1], 0]); r = .009
            t.add([p + r*(a*u + b*np.array([0, 0, 1]) + .7*c*w3) for a, b, c in ico], [(0, i+1, (i+1) % 6+1) for i in range(6)], M['teal'], True)
    free = lambda S: [s for s in S if not any(a-.03 < s % B.per < b+.03 for a, b in ds)]
    rivets(free(np.arange(0, B.per, .115)), 1.565); rivets(free(np.arange(0, B.per, .115)), .755)
    # window transom bars and glass
    for L in wl:
        c = L[:, 0].mean(); w = np.ptp(L[:, 0])
        if glass:
            q = part('glass', c); pane(q, B, L, -.03, M['glass']); sweep(q, B, np.array([(c-w/2, 2.38), (c, 2.38), (c+w/2, 2.38)]), .035, -.045, -.01, M['wood'], False)
    for L in fl:
        if glass: pane(part('glass', L[:, 0].mean()), B, L, -.03, M['glass'])
    if doors:
        for c, w in D:
            for k in (-1, 1):                                    # two folding leaves
                q_ = part('door', c + k*w/4)
                lw = w/2-.02; lc = c + k*(w/4) ; sgn = open_doors
                if sgn: lc = c + k*(w/4 + w*.42*sgn)
                o = -.045 if not sgn else -.10
                P = rrect(lc, lw, DOOR0+.02, HEAD+.03, .02, rt=.05); G = rrect(lc, lw-.13, 1.42, HEAD-.06, .04, rt=.05)
                sweep(q_, B, G, .05, o-.02, o+.022, M['wood'])
                sweep(q_, B, rrect(lc, lw-.05, DOOR0+.045, HEAD+.005, .02), .055, o-.02, o+.018, M['teal'])
                S = np.linspace(lc-lw/2+.03, lc+lw/2-.03, 5); sweep(q_, B, np.c_[S, np.full(5, 1.10)], .60, o-.012, o+.010, M['teal'], False)
                if glass: pane(q_, B, G, o, M['glass'])
                sweep(q_, B, rrect(lc, lw-.18, .90, 1.30, .04), .01, o, o+.014, M['gold'])
                q = lc - k*(lw/2-.05); H = np.linspace(1.15, 1.75, 5); q_.tube(B.map(np.full(5, q), H, o+np.array([.02, .06, .06, .06, .02])), .012, M['brass'], 8)
    for c, w in D:                                                 # steps and grab rails
        p, n = B.map(c, .5), B.nrm(c); a = math.atan2(n[1], n[0]); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        t.box(p + np.array([*n*.10, -.06]), (.30, w+.1, .035), M['slat'], R); t.box(p + np.array([*n*.255, -.06]), (.015, w+.1, .05), M['brass'], R)
        for e in (-1, 1):
            q = c + e*(w/2+.075); H = np.linspace(1.0, 2.35, 9); o = np.full(9, .065); o[[0, -1]] = 0
            t.tube(B.map(np.full(9, q), H, o), .014, M['brass'], 8)
            t.box(p + np.array([*(n*.06 + e*np.array([-n[1], n[0]])*w/2), .02]), (.2, .03, .16), M['iron'], R)
    # ends: bumper, headlamp, destination box, coupler, lifeguard
    for c, sg in ((B.front, 1), (B.rear, -1)):
        S = np.linspace(c-B.N*.40, c+B.N*.40, 50)
        for k in range(3): sweep(t, B, np.c_[S, np.full(50, .66+.055*k)], .03, -.01, .13, M['iron'], False)
        x = float(B.map(c, 1.28)[0])
        t.lathe([(0, 0), (.19, 0), (.215, .05*sg), (.215, .16*sg), (.20, .175*sg), (.19, .16*sg), (.175, .10*sg)], (x, 0, 1.24), 'x', M['brass'], 40)
        t.lathe([(.178, .13*sg), (.12, .16*sg), (0, .175*sg)], (x, 0, 1.24), 'x', M['head'], 32)
        for y in (-.72, .72):
            q = B.map(c+y*sg*1.08, 2.93); n = B.nrm(c+y*sg*1.08)
            t.lathe([(.055, 0), (.055, .05*sg), (.045, .055*sg)], q, 'x', M['brass'], 18); t.lathe([(.045, .05*sg), (0, .07*sg)], q, 'x', M['tail'], 14)
        t.box((sg*(B.xs+.50), 0, EAVE+.50), (.26, 1.30, .30), M['deep']); t.box((sg*(B.xs+.62), 0, EAVE+.50), (.03, 1.20, .22), M['sign'])
        for dz in (-.13, .13): t.box((sg*(B.xs+.64), 0, EAVE+.50+dz), (.03, 1.30, .025), M['brass'])
        for dy in (-.64, .64): t.box((sg*(B.xs+.64), dy, EAVE+.50), (.03, .025, .28), M['brass'])
        r = (math.pi/2, 0, sg*math.pi/2)
        text("OCEANIC EXPRESS", .125, (sg*(B.xs+.6365), 0, EAVE+.50), r, M['rubber'], col, .003, 1.05)
        wrap(B, number, .20, c-.62, 1.22, M['gold'], col)
        t.tube([(sg*(B.xs+.6), 0, .5), (sg*(B.xs+B.nose+.38), 0, .5)], .045, M['iron']); t.box((sg*(B.xs+B.nose+.40), 0, .5), (.14, .20, .16), M['iron'])
        if trucks:
            for y in np.linspace(-.85, .85, 9): t.tube([(sg*(B.xs+.75), y, .42), (sg*(B.xs+1.05), y, .12)], .014, M['iron'], 6)
            for q in ((.75, .42), (1.05, .12)): t.tube([(sg*(B.xs+q[0]), -.9, q[1]), (sg*(B.xs+q[0]), .9, q[1])], .02, M['iron'], 8)
        for y in (-.40, .40): t.tube([(sg*(x*sg+.03), y, 1.62), (sg*(x*sg+.03), y*.55, 2.35)], .006, M['iron'], 6)
        for e in (-1.26, 1.26):
            H = np.linspace(1.0, 2.5, 9); o = np.full(9, .06); o[[0, -1]] = 0; t.tube(B.map(np.full(9, c+e), H, o), .013, M['brass'], 8)
    sp = 2.42 if kind == 'long' else 0
    for sx in ((-1, 1) if sp else (0,)):
        for s, r in ((-1, (math.pi/2, 0, 0)), (1, (math.pi/2, 0, math.pi))):
            text("OCEANIC  EXPRESS", .20, (sx*sp, s*(HW+.004), 2.955), r, M['gold'], col); text(number, .25, (sx*sp, s*(HW+.004), 1.17), r, M['gold'], col)
    # underframe
    for y in (-.85, .85): t.box((0, y, .67), (2*B.xs+.8, .10, .14), M['iron'])
    t.box((0, 0, .70), (2*B.xs+.6, 2.2, .06), M['iron'])
    if trucks:
        for i, x in enumerate(np.linspace(-1.1, 1.1, 4)): t.box((x, -.80, .43), (.46, .5, .36), M['iron'])
        t.lathe([(0, -.6), (.12, -.58), (.17, -.5), (.17, .5), (.12, .58), (0, .6)], (0, .8, .42), 'x', M['iron'], 24)
        tr = MB()
        for x in ((-3.55, 3.55) if kind == 'long' else (0,)): truck(tr, M, x, 1.55 if kind == 'long' else 2.1)
        o = tr.obj("undercarriage", col=col)
    roof(t, B, M, kind)
    if polefit: pole(t, M, B, not lit)
    i = MB(); interior(i, M, B, seats and not split, kind); i.obj("interior", col=col)
    if split and seats:
        for x, y in seat_spots(B, kind): q = MB(); seat(q, M, 0, 0); parts.append(('seat', (x, y), q))
    t.obj("fittings", col=col); M['parts'] = []
    for kind_, c, q in parts:
        o = q.obj(kind_, col=col); M['parts'].append((kind_, c, o))
        if kind_ == 'seat': o.location = (c[0], c[1], 0)
        else:                                               # re-origin at the part centre so it can tumble
            V = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co", V); V = V.reshape(-1, 3); k = V.mean(0); o.data.vertices.foreach_set("co", (V-k).ravel()); o.data.update(); o.location = k
    root = bpy.data.objects.new(name+"_root", None); col.objects.link(root)
    for o in col.objects:
        if o is not root: o.parent = root
    col["B"] = B.per
    return col, root, M, B
