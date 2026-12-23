"""Stylised painterly tropics: big-frond palms, chunky leaf bushes, rounded bush domes on brown rocky banks.
Islets and the ship's disguise share one kit, so the ship reads as one more islet."""
from .core import *
from . import ship as S
from .realisland import nfbm, smooth, scatter, sample
PALM = range(0, 4); BROAD = range(4, 6); BUSH = range(6, 9); DOME = range(9, 12); ROCK = range(12, 14); FERN = 14; BLOB = 15
TONES = {}
def kit(wilt=0):
    key = f'refkit{wilt}'
    if key in CACHE: return CACHE[key]
    rs = random.Random(5); col = CACHE[key] = bpy.data.collections.new(key); out = []
    def tone(a, b): return '#'+''.join('%02x' % int(int(a[i:i+2], 16)*(1-wilt)+int(b[i:i+2], 16)*wilt) for i in (1, 3, 5))
    def lm(n, a, b, tr=.25, sc=1.6): TONES[f'rf_{n}_{wilt}'] = (a, b); return mat(f'rf_{n}_{wilt}', tone(a, b), .34, .55, scale=sc, rnd=.30, trans=tr)
    green = lm('green', '#578f2d', '#b8701f'); lime = lm('lime', '#97bb30', '#d8962c'); gold = lm('gold', '#d0c63c', '#e0a63a'); deep = lm('deep', '#33692a', '#8f4f1c'); rib = lm('rib', '#ece468', '#f0cf6a', .1); trunk = mat('rf_trunk', '#8a5636', .4, .85, scale=3)
    domeA = lm('domeA', '#699636', '#b86f22', 0, .9); domeB = lm('domeB', '#3c7430', '#93551f', 0, .9); domeC = lm('domeC', '#97b03c', '#d39331', 0, .9); rock = mat('rf_rock', '#8b6353', .45, .85, scale=.9, rnd=.3)
    def frond(V, F, M, az, L, rise, droop, base, m, W=.27, nl=11, broad=False):
        """Feather blade: overlapping saw-tooth leaflets either side of a bright raised rib."""
        h = Vector((math.cos(az), math.sin(az), 0)); s = Vector((-h.y, h.x, 0)); P = [base+h*L*(t-.10*t*t)+Vector((0, 0, L*(rise*t-droop*t*t))) for t in np.linspace(0, 1, nl+1)]
        for i in range(nl):
            t = (i+.5)/nl; d = (P[i+1]-P[i]).normalized(); up = s.cross(d); up = up if up.z > 0 else -up; w = L*W*min(1, (t+.06)*4.2)*(1-t**3.2)**.6; cup = .16 if not broad else .05
            for g in (-1, 1):
                o = len(V); a, b = P[i], P[i+1]; j = rs.uniform(.9, 1.1); V += [a, b+d*L*.018, b+s*g*w*.62*j+d*L*.075+up*w*cup, a+s*g*w*j+d*L*(.15 if not broad else .11)-Vector((0, 0, w*.30)), a+s*g*w*.60+d*L*.015+up*w*cup*.8]
                f = (o, o+1, o+2, o+3, o+4); F.append(f if g > 0 else f[::-1]); M.append(m)
            o = len(V); q = L*.011*(1.25-t); V += [P[i]-s*q+up*.03, P[i]+s*q+up*.03, P[i+1]+s*q*.9+up*.03, P[i+1]-s*q*.9+up*.03]; F.append((o, o+1, o+2, o+3)); M.append(3)
    def palm(k, H, lean, n, L, W, mats, broad):
        V = []; F = []; M = []; pts = [(lean*t**1.8, .25*math.sin(t*2.2+k), -1.2+(H+1.2)*t) for t in np.linspace(0, 1, 8)]; tr = tube(pts, [.27-.12*t for t in np.linspace(0, 1, 8)], trunk, 8, smooth=False); top = Vector(pts[-1])
        for i in range(n): r = i % 3; frond(V, F, M, i*2.39996+k, L*rs.uniform(.86, 1.1), [.62, .36, .12][r]+rs.uniform(-.05, .05), [.78, .72, .66][r]*rs.uniform(.9, 1.1), top+Vector((0, 0, .05*(2-r))), [0, 1, 1, 2, 0, 1, 2][(i+k) % 7], W, 11 if not broad else 7, broad)
        out.append(join([tr, mesh('fr', V, F, mats, M)], f'a{len(out):02d}_palm'))
    palm(0, 5.6, .8, 13, 3.7, .27, [green, lime, gold, rib], False); palm(1, 7.0, -1.3, 14, 4.0, .26, [green, lime, lime, rib], False); palm(2, 4.4, .5, 12, 3.5, .29, [lime, green, gold, rib], False); palm(3, 6.2, 1.5, 13, 3.9, .27, [lime, green, gold, rib], False)
    palm(4, 4.6, -.6, 10, 3.0, .33, [lime, gold, green, rib], True); palm(5, 5.6, .9, 11, 3.2, .32, [green, lime, gold, rib], True)
    for k in range(3):     # chunky leaf bush, radius about 1
        V = []; F = []; M = []; N = 78
        for i in range(N):
            z = 1-1.7*(i+.5)/N; a = i*2.39996; q = math.sqrt(max(0, 1-z*z)); n = Vector((q*math.cos(a), q*math.sin(a), z)); u = n.cross(Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1)))).normalized(); w = n.cross(u); d = (u+n*rs.uniform(.15, .8)).normalized(); e = d.cross(w).normalized(); c = n*rs.uniform(.80, 1.0); L = rs.uniform(.50, .82); B = L*.36; o = len(V)
            V += [c-d*L*.45, c-w*B+e*.03, c-w*B*.8+d*L*.38, c+d*L*.75-n*.07, c+w*B*.8+d*L*.38, c+w*B+e*.03, c+d*L*.15-e*.05]; F += [(o, o+1, o+2, o+6), (o+6, o+2, o+3), (o+6, o+3, o+4), (o, o+6, o+4, o+5)]; M += [i*7 % 3 if i % 5 else 2]*4
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.86); out.append(join([mesh('lv', V, F, [[green, lime, deep], [lime, green, gold], [green, deep, lime]][k], M), from_bm('c', bm, deep)], f'a{len(out):02d}_bush'))
    def dome(loc, r, m, k):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
        for v in bm.verts: v.co *= 1+.16*noise.noise(v.co*1.5+Vector((k*3.1, 0, 0))); v.co.z *= .80; v.co.z = max(v.co.z, -.45)
        o = from_bm('d', bm, m); o.location = loc; o.scale = (r, r, r); return o
    for k in range(3):     # heap of rounded bush domes, radius about 2.6
        ps = [dome((0, 0, 1.55), 1.45, [domeA, domeC, domeB][k], k)]
        for i in range(8): a = i*.785+k; r = rs.uniform(.85, 1.25); ps.append(dome((1.75*math.cos(a), 1.75*math.sin(a), rs.uniform(.25, .95)), r, [domeA, domeB, domeC, domeA, domeB][(i+k) % 5], i+k*9))
        out.append(join(ps, f'a{len(out):02d}_dome'))
    for k in range(2):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
        for v in bm.verts: v.co *= 1+.22*noise.noise(v.co*1.1+Vector((k*7, 2, 0))); v.co.z *= .74
        o = from_bm('r', bm, rock, True); o.name = f'a{len(out):02d}_rock'; out.append(o)
    V = []; F = []; M = []
    for i in range(10): frond(V, F, M, i*2.4, 1.5*rs.uniform(.85, 1.15), .75, .85, Vector((0, 0, 0)), i % 3, .27, 8)
    out.append(mesh(f'a{len(out):02d}_fern', V, F, [lime, green, gold, rib], M)); o = dome((0, 0, 0), 1, domeB, 5); o.name = f'a{len(out):02d}_blob'; out.append(o)
    for o in out:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    return col
class Plant:
    def __init__(s, seed): s.r = np.random.RandomState(seed); s.P = []; s.I = []; s.C = []; s.Q = []
    def put(s, p, i, sc, rot=None, tilt=.12): s.P.append(tuple(p)); s.I.append(i if np.isscalar(i) else i[s.r.randint(len(i))]); s.C.append(sc); s.Q.append(rot or (s.r.uniform(-tilt, tilt), s.r.uniform(-tilt, tilt), s.r.rand()*6.283))
    def done(s, wilt=0, parent=None): o = scatter(s.P, s.I, s.C, s.Q, kit(wilt)); o.parent = parent; return o
def islet(limbs, hills, seed=0, step=1.25, ext=None, dens=1.):
    """limbs = [(x0,y0,x1,y1,r0,r1)] capsules; hills = [(x,y,h,s)]. Rocky bank all round, planted to the brink."""
    xs = [v for l in limbs for v in (l[0], l[2])]; ys = [v for l in limbs for v in (l[1], l[3])]; pad = max(max(l[4:]) for l in limbs)+8; gx = np.arange(min(xs)-pad, max(xs)+pad, step); gy = np.arange(min(ys)-pad, max(ys)+pad, step)
    def edge(X, Y):
        e = None; wx = X+4*nfbm(X, Y, 1/17, 3+seed, 3)+9*nfbm(X, Y, 1/52, 23+seed, 2); wy = Y+4*nfbm(X, Y, 1/17, 9+seed, 3)+9*nfbm(X, Y, 1/52, 29+seed, 2)
        for x0, y0, x1, y1, r0, r1 in limbs: vx, vy = x1-x0, y1-y0; t = np.clip(((wx-x0)*vx+(wy-y0)*vy)/(vx*vx+vy*vy+1e-6), 0, 1); q = r0+(r1-r0)*t-np.hypot(wx-x0-vx*t, wy-y0-vy*t); e = q if e is None else np.maximum(e, q)
        return e
    def height(X, Y): e = edge(X, Y); h = sum(a*np.exp(-(np.hypot(X-x, Y-y)/s)**2) for x, y, a, s in hills); return e, np.where(e < 0, -3*smooth(-e, 0, 2.5)-.3, 0)+2.1*smooth(e, -.4, 1.1)+h*smooth(e, 1.5, 11)
    X, Y = np.meshgrid(gx, gy, indexing='ij'); e, H = height(X, Y); n, k = X.shape; J = .5*nfbm(X, Y, 1/3., 40, 2); V = np.stack([X+J, Y-J, H], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n-1), np.arange(k-1), indexing='ij'); a = (i*k+j).ravel(); F = np.stack([a, a+k, a+k+1, a+1], 1)[(H[:-1, :-1] > -2.8).ravel()]
    mesh('islet', V, F, mat('rf_ground', '#7a5541', .5, .9, scale=.6)); p = Plant(seed+11); r = p.r
    def field(sp, lo, hi): x = np.arange(gx[0], gx[-1], sp); y = np.arange(gy[0], gy[-1], sp); A, B = np.meshgrid(x, y); A = A.ravel()+r.uniform(-.45, .45, A.size)*sp; B = B.ravel()+r.uniform(-.45, .45, B.size)*sp; e, h = height(A, B); m = (e > lo) & (e < hi) & (r.rand(A.size) < dens); return zip(A[m], B[m], h[m], e[m])
    for x, y, z, e_ in field(1.5, -1.3, .5): p.put((x, y, r.uniform(-.35, .35)), ROCK, r.uniform(.8, 2.1))
    for x, y, z, e_ in field(1.45, .35, 6): p.put((x, y, z+.2), BUSH if r.rand() < .8 else [FERN], r.uniform(1.0, 1.7))
    for x, y, z, e_ in field(4.2, 5, 99): p.put((x, y, z+.4), DOME, r.uniform(1.25, 2.3))
    for x, y, z, e_ in field(2.3, 5, 99): p.put((x, y, z+.4), [BLOB, 6, 7, FERN, BLOB], r.uniform(1.2, 2.2))
    for x, y, z, e_ in field(4.8, 1.0, 6.5): p.put((x, y, z), [0, 1, 2, 3, 3, 4, 5], r.uniform(.95, 1.35))
    for x, y, z, e_ in field(11., 8, 99): p.put((x, y, z+2.2), PALM, r.uniform(1.15, 1.6))
    return p.done()
def disguise(K, amount=1., wilt=0, seed=3):
    """Ship space, bow +X. Leaf bushes hug both sides to the waterline; domes, ferns and tall palms fill the deck."""
    p = Plant(seed); r = p.r; lim = S.L0-2+(S.L1-S.L0+5)*amount; ok = lambda x: x < lim
    for zf in np.linspace(.0, 1.0, 5):
        for x in np.arange(S.L0-.4, S.L1+.6, 1.05):
            for sy in (-1, 1):
                x_ = x+r.uniform(-.3, .3); xx = min(max(x_, S.L0), S.L1-.4); z = -.1+zf*(S.rail(xx)+.2)+r.uniform(-.2, .2); X, w = S.hp(xx, min(z, S.rail(xx)))
                if ok(x_): p.put((X+x_-xx, sy*(w-.1+r.uniform(0, .75)+.35*math.sin(x*1.1+sy)), z), BUSH, r.uniform(.95, 1.65), (-sy*r.uniform(.5, 1.3), 0, r.uniform(-.5, .5)))
    if ok(S.L0):
        for y in np.arange(-4.4, 4.5, .8):
            for z in np.arange(-.1, S.rail(S.L0)+.6, .85): p.put((S.L0-.7-r.uniform(0, .9)*(1-abs(y)/5.5), y+r.uniform(-.2, .2), z), BUSH, r.uniform(.85, 1.3), (r.uniform(-.3, .3), -1., r.rand()))
    env = lambda x: .5+1.5*math.exp(-((x-1)/9)**2)+.4*math.sin(x*.9)
    for x in np.arange(S.L0+.3, S.L1, 1.15):
        xx = min(x, S.L1-.6); w = S.half(xx)
        for y in np.arange(-w*.9, w*.92, 1.15):
            y_ = y+r.uniform(-.3, .3); z = S.deckz(xx)+.5+env(x)*(1-(y/(w+.4))**2)
            if ok(x): p.put((x+r.uniform(-.3, .3), y_, z), [6, 7, 8, BLOB, FERN], r.uniform(.95, 1.45))
    for i, x in enumerate(np.arange(S.L0+1.2, S.L1-.6, 2.05)):    # palm avenue, staggered; leans outward so crowns hide the outline
        w = S.half(min(x, S.L1-1)); y = (.62 if i % 2 else -.62)*w*r.uniform(.6, 1.1)
        if ok(x): p.put((x+r.uniform(-.4, .4), y, S.deckz(x)+.2), [0, 1, 2, 3, 0, 2, 3], r.uniform(.82, 1.12), (-y*.035, r.uniform(-.12, .12), r.rand()*6.28))
    for x, h in S.MASTS:
        if ok(x): p.put((x+.5, .3, S.deckz(x)+.6), [1, 3], 1.22, (0, 0, r.rand()*6)); p.put((x-.6, -.5, S.deckz(x)+.3), [0, 1], 1.15)
    return p.done(wilt, K['root'])
def sea(t=0, amp=.12):
    """Painterly teal water: soft cloud-like patches, brushed streaks, dark reflections near land; no foam lace."""
    from . import nature as N
    o = N.ocean(1600, t, amp=amp); m, T = newmat('refsea'); p = T.node('ShaderNodeNewGeometry').outputs['Position']; W = T.node('ShaderNodeValue'); W.name = 'seaT'
    def wv(vec, sc, det, dist, rough=.5): n = T.noise(vec, sc, det, dist, rough); nd = n.node; nd.noise_dimensions = '4D'; T.set(nd.inputs['W'], W.outputs[0]); return nd.outputs[0]
    f = T.mapping(p, (1, 1, 0)); a = wv(f, .055, 4, .5, .55); b = wv(T.mapping(p, (1, .55, 0)), .32, 5, .9, .6); col = T.ramp(T.math('ADD', T.math('MULTIPLY', a, .72), T.math('MULTIPLY', b, .28)), [(.34, hx('#22618c')), (.45, hx('#28809e')), (.53, hx('#2f9fa8')), (.62, hx('#5bbcb5')), (.72, hx('#92d2c2'))])
    s = T.node('ShaderNodeBsdfPrincipled'); T.set(s.inputs['Base Color'], col); s.inputs['Roughness'].default_value = .16; s.inputs['Specular IOR Level'].default_value = .5; bp = T.node('ShaderNodeBump'); bp.inputs['Strength'].default_value = .30; bp.inputs['Distance'].default_value = .3; T.set(bp.inputs['Height'], wv(f, .8, 4, .7)); T.l.new(bp.outputs[0], s.inputs['Normal']); finish(T, s.outputs[0]); o.data.materials.clear(); o.data.materials.append(m); return o
BERTH = (-12.2, -9.2, 63.6)      # moored tight along the left arm of the V, bow towards the apex
def v_island():
    islet([(0, 80, -62, -45, 21, 14), (0, 80, 66, -40, 21, 15)], [(0, 88, 19, 19), (-32, 24, 11, 14), (36, 26, 13, 15), (-56, -30, 6, 11), (56, -22, 8, 12)], 1)
def far_islets():
    islet([(-150, 150, -120, 172, 24, 18)], [(-140, 158, 17, 18)], 4, 2., dens=.8); islet([(120, 190, 160, 210, 26, 20)], [(135, 198, 20, 20)], 6, 2., dens=.8); islet([(-20, 300, 40, 310, 28, 22)], [(5, 305, 22, 24)], 8, 2., dens=.8)
def set_wilt(key, w):
    """Turn one kit's leaves from green (0) to dry orange (1) while the camera runs."""
    for n, (a, b) in TONES.items():
        if not n.endswith(f'_{key}'): continue
        A, B = hx(a), hx(b); c = [x+(y-x)*w for x, y in zip(A, B)][:3]; r = next(x for x in bpy.data.materials[n].node_tree.nodes if x.bl_idname == 'ShaderNodeValToRGB').color_ramp.elements
        for e, q in zip(r, ([x*.66 for x in c], c, [min(1, x*1.34+.01) for x in c])): e.color = (*q, 1)
def growable(ob):
    """Plants scale up as a front sweeps along +X of the object's own space. Returns the front's value socket."""
    g = ob.modifiers[0].node_group; t = NT(g); ip = next(n for n in g.nodes if n.bl_idname == 'GeometryNodeInstanceOnPoints'); src = ip.inputs['Scale'].links[0].from_socket
    v = t.node('ShaderNodeValue'); s = t.node('ShaderNodeSeparateXYZ'); t.l.new(t.node('GeometryNodeInputPosition').outputs[0], s.inputs[0]); r = t.node('FunctionNodeRandomValue', data_type='FLOAT'); lo, hi = [q for q in r.inputs if q.enabled and q.name in ('Min', 'Max')]; lo.default_value = -2.2; hi.default_value = 2.2
    k = t.step(t.math('SUBTRACT', t.math('SUBTRACT', v.outputs[0], s.outputs[0]), next(o for o in r.outputs if o.enabled)), 0, 1.6); t.l.new(t.math('MULTIPLY', src, k), ip.inputs['Scale']); return v.outputs[0]
def sea_time(t):
  if 'refsea' in bpy.data.materials: bpy.data.materials['refsea'].node_tree.nodes['seaT'].outputs[0].default_value = t*.16
