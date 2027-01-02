"""The hoarding and everything that gets built inside it. Every moving part is its own object with a sensible pivot; film.py animates them.
Axes: X runs along the hoarding, the ad faces -Y (the highway), Z is up. Floor top = FL."""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix
from mesh import *
import mats
from mats import M, ART
from world import quad
FL = 9.05; ZB, ZT = 8.5, 13.9; HW = 4.8; G = 1.6; WIN = (2.3, 10.77); WR = .56
POSTS_F = [-4.8, -3.6, -2.4, -1.2, .0, 1.35, 3.25, 4.8]; POSTS_B = [-4.8, -3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6, 4.8]
O = {}; LX = (-4.2, -1.55, 2.75, 4.5)
def sheet(name, y, hole, mat, uv_flip, n=(64, 36)):
    """panel skin in the XZ plane; with a round hole it is built as a grid warped onto the circle. `gust` shape key bellies it out."""
    cx, cz = WIN; V, F = [], []
    if hole:      # four sectors between the hole and the panel edge, as one polar strip set
        N = 128; rings = 12; th = np.linspace(0, 2*math.pi, N, endpoint=False)
        # make sure corners are hit
        cor = [math.atan2(z-cz, x-cx) % (2*math.pi) for x in (-HW, HW) for z in (ZB, ZT)]
        for a in cor: th[np.argmin(abs(th-a))] = a
        for k in range(rings+1):
            for a in th:
                c, s = math.cos(a), math.sin(a); R = min((HW-cx)/c if c > 1e-9 else 1e9, (-HW-cx)/c if c < -1e-9 else 1e9, (ZT-cz)/s if s > 1e-9 else 1e9, (ZB-cz)/s if s < -1e-9 else 1e9); r = WR+(R-WR)*(k/rings)**1.3; V.append((cx+r*c, y, cz+r*s))
        for k in range(rings):
            for j in range(N): F.append((k*N+j, k*N+(j+1) % N, (k+1)*N+(j+1) % N, (k+1)*N+j))
    else:
        for z in np.linspace(ZB, ZT, n[1]): V += [(x, y, z) for x in np.linspace(-HW, HW, n[0])]
        F = [tuple(f) for f in grid_faces(n[1], n[0])]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); uv = me.uv_layers.new(name='UV')
    for l in me.loops: v = me.vertices[l.vertex_index].co; u = (v.x+HW)/(2*HW); uv.data[l.index].uv = (1-u if uv_flip else u, (v.z-ZB)/(ZT-ZB))
    me.materials.append(mat); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.shape_key_add(name='Basis'); g = o.shape_key_add(name='gust'); g.value = 0; g.slider_min = -1.5; g.slider_max = 1.5
    for i, v in enumerate(me.vertices): fx = math.cos(math.pi*v.co.x/(2*HW)); fz = math.sin(math.pi*(v.co.z-ZB)/(ZT-ZB)); g.data[i].co = v.co+Vector((0, .11*fx*fz*(1+.5*math.sin(v.co.x*2.1+1)), 0))
    return o
def ibeam(m, a, b, w, h, mat, t=.03):
    a, b = Vector(a), Vector(b); d = b-a; L = d.length; M4 = Matrix.Translation((a+b)/2)@Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z')
    for z in (-h/2+t/2, h/2-t/2): m.box((0, 0, z), (L, w, t), mat, M=M4)
    m.box((0, 0, 0), (L, t, h), mat, M=M4)
def bar(m, a, b, r, mat, n=12): m.cyl(a, b, r, mat, n)
def cable(name, P, r, mat, n=6):
    m = MB(); Q = [Vector(p) for p in P]; C = []
    for i in range(len(Q)-1):
        p0, p1, p2, p3 = Q[max(0, i-1)], Q[i], Q[i+1], Q[min(len(Q)-1, i+2)]
        for t in np.linspace(0, 1, 7)[:-1]: C.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    C.append(Q[-1]); m.tube([tuple(c) for c in C], r, mat, n); return m.obj(name)
def put(n, o, own=True):
    O[n] = o; return o
def frame():
    m = MB(); s = M['steel']; b = M['beam']
    m.lathe((0, 0, -.3), (0, 0, 9), [(0, .55), (8.68, .55)], M['poleblue'], 40); m.lathe((0, 0, 8.28), (0, 0, 9), [(0, .78), (.06, .78), (.06, .6), (.10, .6)], s, 32); [bar(m, (.68*math.cos(a), .68*math.sin(a), 8.24), (.68*math.cos(a), .68*math.sin(a), 8.42), .035, s, 6) for a in np.arange(0, 6.28, .5236)]
    ibeam(m, (-5.3, 0, 8.69), (5.3, 0, 8.69), .42, .62, b, .045)
    for x in (-4., -1.3, 1.3, 4.): ibeam(m, (x, -2.0, 8.52), (x, 1.75, 8.52), .20, .26, s, .025)
    m.obj('beam', .004); m = MB()
    for sg, P in ((-1, POSTS_F), (1, POSTS_B)):
        y = sg*(G-.10)
        for x in P: ibeam_v(m, x, y, 8.35, 13.98, s)
        for z in (12.95, 13.9): m.box((0, sg*(G-.055), z), (2*HW, .06, .10), s)
        m.box((0, sg*(G-.055), 8.62), (2*HW, .06, .12), s)
        for x in (-HW, HW): m.box((x+.03*np.sign(x), sg*(G+.01), (ZB+ZT)/2), (.07, .20, ZT-ZB+.12), M['trim'])
        for z in (ZB-.03, ZT+.03): m.box((0, sg*(G+.01), z), (2*HW+.13, .20, .07), M['trim'])
    m.obj('frame', .004)
    # catwalk, lamp arms, brand plate on the road side
    m = MB(); [m.box((0, y, 8.28), (10.4, .05, .07), s) for y in (-1.95, -2.55)]; [m.box((x, -2.25, 8.29), (.04, .62, .03), s) for x in np.arange(-5.1, 5.15, .16)]; m.obj('catwalk'); m = MB(); f = MB()
    for x in LX: bar(m, (x, -2.5, 8.25), (x, -3.75, 7.95), .035, s, 8); c = Vector((x, -3.85, 7.98)); R = Matrix.Translation(c)@Matrix.Rotation(math.radians(-38), 4, 'X'); m.box((0, 0, 0), (.62, .34, .14), M['black'], M=R); f.box((0, .0, .075), (.54, .27, .012), M['floodface'], M=R)
    m.obj('lamps', .006); f.obj('lampglass'); m = MB(); m.box((.6, -2.62, 7.96), (3.1, .05, .68), M['white']); [bar(m, (x, -2.58, 8.1), (x, -2.55, 8.3), .025, s, 6) for x in (-.6, 1.8)]; m.obj('plateback'); quad('plate', (.6, -2.65, 7.96), (1, 0, 0), (0, 0, 1), 3.0, .63, mats.pic_mat('plate'))
    # footing with whitewash and a geru band, like every roadside pole
    m = MB(); m.lathe((0, 0, -.1), (0, 0, 1), [(0, 1.12), (.55, 1.05), (.62, .98), (.62, .2)], M['chuna'], 40); m.lathe((0, 0, .12), (0, 0, 1), [(0, 1.118), (.16, 1.105)], M['geru'], 40, False); m.lathe((0, 0, .9), (0, 0, 2), [(0, .554), (.5, .554)], M['kerb_y'], 40, False); m.lathe((0, 0, 1.4), (0, 0, 2), [(0, .554), (.25, .554)], M['black'], 40, False); m.obj('FOOT'); quad('num', (0, -.56, 2.35), (1, 0, 0), (0, 0, 1), .62, .15, mats.pic_mat('numY'))
def ibeam_v(m, x, y, z0, z1, mat): h = (z1-z0); zc = (z0+z1)/2; [m.box((x+d, y, zc), (.016, .15, h), mat) for d in (-.062, .062)]; m.box((x, y, zc), (.13, .018, h), mat)
def skins():
    ad = mats.pic_mat('ad', .42); put('skinF_out', sheet('skinF_out', -G-.03, True, ad, False)); put('skinF_in', sheet('skinF_in', -G+.0, True, M['ply'], False)); put('skinB_out', sheet('skinB_out', G+.03, False, mats.pic_mat('back', .45), True)); put('skinB_in', sheet('skinB_in', G-.0, False, M['ply'], False))
    m = MB(); N = 72; V = [(WIN[0]+WR*math.cos(a), y, WIN[1]+WR*math.sin(a)) for y in (-G-.03, -G) for a in np.linspace(0, 2*math.pi, N, endpoint=False)]; m.add(V, [(j, (j+1) % N, N+(j+1) % N, N+j) for j in range(N)], M['cut'], True); put('rim', m.obj('rim'))
    # the cut-out disc, hinged on its left edge
    h = Vector((WIN[0]-WR, -G-.03, WIN[1])); a = np.linspace(0, 2*math.pi, N, endpoint=False); r = WR-.004; me = bpy.data.meshes.new('disc'); V = [(WIN[0]+r*math.cos(t)-h.x, y-h.y, r*math.sin(t)) for y in (-G-.032, -G+.002) for t in a]; me.from_pydata(V, [], [tuple(range(N)), tuple(range(N, 2*N))[::-1]]+[(j, N+j, N+(j+1) % N, (j+1) % N) for j in range(N)]); uv = me.uv_layers.new(name='UV')
    for l in me.loops: v = me.vertices[l.vertex_index].co+h; uv.data[l.index].uv = ((v.x+HW)/(2*HW), (v.z-ZB)/(ZT-ZB))
    [me.materials.append(q) for q in (ad, M['cut'])]; [setattr(p, 'material_index', 0 if i == 0 else 1) for i, p in enumerate(me.polygons)]; o = bpy.data.objects.new('disc', me); bpy.context.scene.collection.objects.link(o); o.location = h; put('disc', o)
    # the saw line that grows as the cut goes round: 24 little arcs switched on in turn
    for i in range(24):
        m = MB(); t0 = math.pi/2-i*2*math.pi/24; P = [(WIN[0]+WR*math.cos(t0-k*.2618/5), -G+.012, WIN[1]+WR*math.sin(t0-k*.2618/5)) for k in range(6)]; m.tube(P, .011, M['black'], 5); put(f'kerf{i}', m.obj('kerf'))
def ladder():
    """bamboo ladder leaning on the beam end; saw cut splits it into a stub that stays and a long part that falls"""
    a, b = Vector((6.55, 0, 0)), Vector((5.42, 0, 10.05)); at = lambda z: a+(b-a)*(z/10.05); cut = 9.02
    def part(name, z0, z1, piv):
        m = MB()
        for s in (-1, 1): p, q = at(z0), at(z1); w0, w1 = .30-.006*z0, .30-.006*z1; m.cyl((p.x, s*w0, p.z), (q.x, s*w1, q.z), .036, M['bamboo'], 14, .032)
        for z in np.arange(.35, 9.3, .315):
            if z0 < z < z1: p = at(z); w = .30-.006*z; bar(m, (p.x, -w-.05, p.z), (p.x, w+.05, p.z), .019, M['bamboo'], 8); [m.torus((p.x, s*w, p.z), (.3, 0, 1), .042, .011, M['rope'], 10, 5) for s in (-1, 1)]
        if z1 > 10: [m.box((5.30, t*.235, 9.10), (.50, .035, .05), M['steel']) for t in (-1, 1)]; [m.torus((5.53, t*.243, 9.11), (0, 0, 1), .046, .014, M['rope'], 12, 6) for t in (-1, 1)]
        return m.obj(name, loc=piv)
    put('stub', part('stub', cut, 10.05, (0, 0, 0))); put('lad', part('lad', 0, cut-.01, tuple(a)))
    O['ladder_at'] = at; O['cut'] = cut
def ropeladder():
    m = MB(); n = 26; zt = 8.98; x = 5.52; V0, V1 = [], []; sp, st = .315, .052
    # build extended; the 'bundle' key is the same rungs pulled up into a tidy stack
    def add(P0, P1, r, mat, nn):
        k = m.n; m.tube(P0, r, mat, nn); V0.append(m.v[-1]); q = MB(); q.tube(P1, r, mat, nn); V1.append(q.v[-1])
    for i in range(n):
        z0, z1 = zt-sp*(i+1), zt-st*(i+1)
        add([(x, -.27, z0), (x, 0, z0), (x, .27, z0)], [(x, -.27, z1), (x, 0, z1), (x, .27, z1)], .019, M['rung'], 8)
    for s in (-1, 1):
        K = n*2+1; add([(x+.0, s*.235, zt+.34-(sp*n+.34)*k/(K-1)) for k in range(K)], [(x+(.05 if k % 2 else -.03), s*(.235+(.03 if k % 2 else 0)), zt+.34-(st*n+.34)*k/(K-1)) for k in range(K)], .010, M['ropewhite'], 6)
    o = m.obj('ropeladder'); o.shape_key_add(name='Basis'); g = o.shape_key_add(name='bundle'); g.value = 0; g.data.foreach_set('co', np.vstack(V1).astype(np.float32).ravel()); sw = o.shape_key_add(name='sway'); sw.value = 0; P = np.vstack(V0).copy(); d = np.clip(zt-P[:, 2], 0, 99); P[:, 0] += .004*d**2; P[:, 1] += .05*np.sin(d*.9)*d/8; sw.slider_min = -3; sw.slider_max = 3; sw.data.foreach_set('co', P.astype(np.float32).ravel()); return put('ropeladder', o)
def floor():
    r = random.Random(2)
    for i in range(34): m = MB(); w = .292; y0 = r.uniform(-.04, .04); m.box((0, y0, -.025), (w, 3.02+r.uniform(-.05, .05), .05), M['plank']); [m.cyl((dx, y0+y, -.002), (dx, y0+y, .002), .011, M['steel'], 6) for dx in (-.08, .08) for y in (-1.25, 0., 1.25)]; o = m.obj(f'plank{i}', .004); o.location = (4.95-.3*i, 0, FL); put(f'plank{i}', o)
def truss(i, x):
    """A-shaped brace: two legs to the walls, apex gusset, tie across. Nothing in it can fold."""
    m = MB(); b = M['brace']; zb, za, zt = 11.05, 13.05, 12.35; yb = G-.20; f = lambda z: yb*(za-z)/(za-zb)
    for s in (-1, 1):
        bar(m, (0, s*yb, zb), (0, .05*s, za), .040, b, 14); m.box((0, s*(yb+.03), zb), (.16, .07, .34), b); [bar(m, (d, s*(yb-.01), zb+e), (d, s*(yb-.035), zb+e), .02, M['chrome'], 6) for d in (-.045, .045) for e in (-.12, .12)]; bar(m, (0, 0, za), (0, s*(yb+.04), 13.38), .034, b, 12)
    bar(m, (0, -yb-.05, zt), (0, yb+.05, zt), .036, b, 14); m.cyl((-.045, 0, za), (.045, 0, za), .13, M['steel'], 18); bar(m, (-.06, 0, za), (.06, 0, za), .03, M['chrome'], 6)
    o = m.obj(f'truss{i}', .003, loc=(0, 0, 12.)); o.location = (x, 0, 12.); return put(f'truss{i}', o)
def tarp():
    nx, ny = 56, 22; X = np.linspace(-5.15, 5.25, nx); Y = np.linspace(-1.72, 1.72, ny); r = np.random.default_rng(1); xx, yy = np.meshgrid(X, Y); u = (xx+5.15)/10.4; gut = 13.92-.95*np.exp(-((xx+2.0)/3.4)**2)-.10; wav = .05*np.sin(xx*3.1)*(1-(yy/1.72)**2)+.03*np.sin(xx*7+yy*3)
    edge = 14.04+.02*np.sin(xx*5); z = gut+(edge-gut)*np.abs(yy/1.72)**1.7+wav*(.4+.6*np.abs(yy/1.72)); A0 = np.stack([xx, yy, z], -1).reshape(-1, 3)
    o = raw_mesh('tarp', A0, grid_faces(ny, nx), M['tirpal'], True); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='bundle'); k.value = 0       # gathered in his raised hands
    c = np.array([2.2, 0, 11.05]); th = u*18; B = np.stack([c[0]+.20*np.cos(th*1.3)*(.4+u*.6)+.1*np.sin(yy*9), c[1]+yy*.24+.05*np.sin(th*2), c[2]+.10+.10*np.sin(th)+.05*np.cos(yy*11+th)], -1).reshape(-1, 3); k.data.foreach_set('co', B.astype(np.float32).ravel())
    f = o.shape_key_add(name='billow'); f.value = 0; f.slider_min = -2; f.slider_max = 2; C = A0.copy(); C[:, 2] += (.16*np.sin(xx*1.9)*np.cos(yy*.9)).reshape(-1); f.data.foreach_set('co', C.astype(np.float32).ravel()); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .006; put('tarp', o)
    m = MB()        # eyelets and ties along the edges
    for s in (-1, 1):
        for x in np.arange(-4.8, 4.9, 1.2): m.torus((x, s*1.70, 14.02), (0, 0, 1), .035, .010, M['brass'], 10, 5); m.tube([(x, s*1.70, 14.02), (x+.03, s*1.74, 13.9), (x, s*1.70, 13.7)], .007, M['rope'], 4)
    put('ties', m.obj('ties'))
def water():
    x = -1.9; m = MB(); m.box((0, 0, -.03), (1.15, 2.85, .05), M['plank']); [m.box((d, 0, -.09), (.07, 2.95, .07), M['brace']) for d in (-.42, .42)]
    m.lathe((0, 0, 0), (0, 0, 2), [(0, .42), (.03, .46), (.18, .47), (.20, .455), (.34, .455), (.36, .47), (.52, .47), (.54, .455), (.66, .455), (.68, .47), (.80, .46), (.92, .30), (.94, .22), (1.0, .22)], M['tankblue'], 40); put('tank', m.obj('tank', loc=(0, 0, 0)))
    n = 24; V, F = [], []; R = .473; span = 1.9     # पानी painted on the tank, curved to it, facing +X
    me = bpy.data.meshes.new('tl')
    for z in (.20, .66): V += [(R*math.cos(a), R*math.sin(a), z) for a in np.linspace(-span/2, span/2, n)]
    me.from_pydata(V, [], [(j, j+1, n+j+1, n+j) for j in range(n-1)]); uv = me.uv_layers.new(name='UV')
    for l in me.loops: i = l.vertex_index; uv.data[l.index].uv = ((i % n)/(n-1), i//n)
    me.materials.append(mats.pic_mat('tank', alpha=True)); q = bpy.data.objects.new('tanklabel', me); bpy.context.scene.collection.objects.link(q); q.parent = O['tank']; O['tank'].location = (x, 0, 11.14)
    m = MB(); P = M['pvc']      # CPVC down-pipe, brass tap, shower rose
    for a, b in (((.40, .0, .08), (.62, 0, .08)), ((.62, 0, .08), (.62, 0, -.22)), ((.62, 0, -.22), (.62, .55, -.22)), ((.62, .55, -.22), (.62, .55, -.9))): bar(m, a, b, .024, P, 12)
    for c in ((.62, 0, .08), (.62, 0, -.22), (.62, .55, -.22)): m.lathe((c[0], c[1], c[2]-.04), (c[0], c[1], c[2]+1), [(0, .034), (.08, .034)], P, 12)
    m.lathe((.62, .0, -.14), (.62, 0, -2), [(0, .03), (.06, .04), (.09, .115), (.115, .115)], M['brass'], 24); m.box((.62, -.05, -.05), (.03, .09, .02), M['plasticred']); m.lathe((.62, .55, -.82), (.62, .55, -2), [(0, .03), (.05, .035), (.10, .02)], M['brass'], 12); m.cyl((.62, .55, -.86), (.72, .55, -.88), .014, M['brass'], 8); pi = m.obj('pipe'); pi.parent = O['tank']; O['pipe'] = pi
    m = MB(); m.lathe((-1.28, 1.05, FL), (-1.28, 1.05, FL+1), [(0, .13), (.02, .14), (.28, .175), (.30, .18)], M['plasticgreen'], 24, False); m.lathe((-1.28, 1.05, FL+.25), (-1.28, 1.05, FL+1), [(0, .0), (.001, .165)], M['waterflat'], 24, False); m.lathe((-1.0, 1.0, FL), (-1.0, 1.0, FL+1), [(0, .055), (.11, .065)], M['bstl'], 16, False); o = m.obj('bucket'); put('bucket', o)
    # the runnel from the tarp into the tank, and the shower itself (long columns of drops that scroll; the shader clips them)
    m = MB(); m.tube([(x+.03*math.sin(i), .02*math.cos(i*1.7), 12.95-.07*i) for i in range(10)], [.05, .04, .035, .035, .03, .035, .03, .035, .03, .04], M['water'], 8); put('runnel', m.obj('runnel'))
    r = np.random.default_rng(4); m = MB()
    for i in range(1500): a, d = r.uniform(0, 6.28), .035+.20*r.random()**.6; z = r.uniform(0, 10.); px, py = x+.62+d*math.cos(a)*.62, d*math.sin(a); L = r.uniform(.05, .16); w = r.uniform(.0035, .007); m.cyl((px, py, z), (px, py, z+L), w, M['showerdrop'], 4, w*.5, False)
    put('shower', m.obj('shower'))
def rain():
    r = np.random.default_rng(6)
    def col(name, n, box, L, w, mat, h=14.):
        x, y = r.uniform(*box[0], n), r.uniform(*box[1], n); z = r.uniform(0, h, n); l = r.uniform(.5, 1.3, n)*L; ww = r.uniform(.6, 1.3, n)*w; a = r.uniform(0, math.pi, n); dx, dy = np.cos(a)*ww, np.sin(a)*ww; V = []
        for ox in (0, h): q = np.stack([np.stack([x-dx, y-dy, z+ox], 1), np.stack([x+dx, y+dy, z+ox], 1), np.stack([x+dx, y+dy, z+l+ox], 1), np.stack([x-dx, y-dy, z+l+ox], 1)], 1).reshape(-1, 3); V.append(q)
        V = np.vstack(V); return put(name, raw_mesh(name, V, np.arange(len(V)).reshape(-1, 4), mat, False))
    col('rain_in', 1100, ((-5, 7.5), (-1.6, 1.6)), .55, .0032, M['rainin']); O['rain_out'] = col('rain_out', 7000, ((-16, 22), (-14, 14)), .6, .0045, M['rainout'])
def leaves():
    r = np.random.default_rng(9); n = 420; V = []; c = np.stack([r.uniform(3.5, 12, n), r.uniform(-4, 4, n), r.uniform(0, 14, n)], 1)
    for i in range(n): a, b = r.normal(size=3), r.normal(size=3); a /= np.linalg.norm(a); b = np.cross(a, b); b /= np.linalg.norm(b); L = r.uniform(.05, .09); V += [c[i]-a*L, c[i]+b*L*.45, c[i]+a*L, c[i]-b*L*.45]
    put('leaves', raw_mesh('leaves', np.array(V), np.arange(n*4).reshape(-1, 4), M['dryleaf'], False))
def hay():
    r = np.random.default_rng(3); V = []; m = MB(); m.lathe((0, 0, -.1), (0, 0, 2), [(0, 1.25), (.35, 1.2), (.75, .85), (1.0, .4), (1.08, .05)], M['hay'], 20); n = 2600
    for i in range(n): a = r.uniform(0, 6.28); h = r.uniform(0, 1.0); R = 1.28*(1-(h/1.15)**2)**.5; p = np.array([R*math.cos(a), R*math.sin(a), h]); d = r.normal(size=3); d[2] *= .5; d /= np.linalg.norm(d); w = np.cross(d, r.normal(size=3)); w /= np.linalg.norm(w); V += [p-d*.16-w*.008, p-d*.16+w*.008, p+d*.16+w*.008, p+d*.16-w*.008]
    m.add(V, [tuple(range(4*i, 4*i+4)) for i in range(n)], M['hay']); put('hay', m.obj('hay'))
def grp(name, m, loc, rz=0, bevel=0): o = m.obj(name, bevel); o.location = loc; o.rotation_euler = (0, 0, rz); return put(name, o)
def home():
    T = M['teak']
    quadrug = quad('rug', (0, 0, .012), (0, 1, 0), (-1, 0, 0), 2.3, 2.3, mats.pic_mat('rug', .95, alpha=True)); quadrug.location = (.75, .12, FL); put('rug', quadrug)
    m = MB(); [m.box((0, 0, z), (.58, .58, .42), M['fridge']) for z in ()]; m.box((0, 0, .66), (.60, .56, 1.24), M['fridge']); m.box((.315, 0, 1.03), (.05, .55, .46), M['fridge']); m.box((.315, 0, .41), (.05, .55, .72), M['fridge']); [m.box((.36, -.2, z), (.03, .025, .2), M['chrome']) for z in (.95, .62)]; m.box((.343, .05, 1.14), (.01, .2, .045), M['chrome']); [m.box((a, b, .02), (.05, .05, .05), M['black']) for a in (-.24, .24) for b in (-.22, .22)]; m.lathe((0, .08, 1.28), (0, .08, 3), [(0, .05), (.05, .075), (.11, .06), (.15, .035), (.18, .045)], M['brass'], 16); [m.box((.345, -.05+.13*i, .55+.06*(i % 2)), (.006, .07, .05), M[k]) for i, k in enumerate(('marigold_y', 'plasticgreen'))]; grp('fridge', m, (-1.15, -1.14, FL), 0, .012)
    # lamp: enamel shade on a cord from the truss tie
    m = MB(); m.lathe((0, 0, 0), (0, 0, 1), [(0, .225), (.015, .222), (.10, .12), (.15, .055), (.21, .045), (.23, .02)], M['enamel'], 32, False); m.lathe((0, 0, .004), (0, 0, 1), [(0, .215), (.10, .112), (.15, .05)], M['white'], 32, False); m.lathe((0, 0, -.045), (0, 0, 1), [(0, .005), (.012, .035), (.045, .048), (.08, .035), (.12, .025)], M['lampbulb'], 16); bar(m, (0, 0, .2), (0, 0, 1.26), .006, M['black'], 6); m = m.obj('lamp', loc=(0, 0, 1.26)); m.location = (.9, .0, 12.33); put('lamp', m)
    # table fan, TV on a painted trunk, diwan
    m = MB(); m.lathe((0, 0, 0), (0, 0, 1), [(0, .13), (.03, .13), (.05, .05), (.22, .028), (.24, .045), (.34, .045)], M['fan'], 20); m.cyl((.10, 0, .33), (-.13, 0, .33), .055, M['fan'], 16, .035); [m.torus((.13+d, 0, .33), (1, 0, 0), .19, .006, M['chrome'], 28, 6) for d in (0, .07)]; [bar(m, (.20, 0, .33), (.17, .19*math.cos(a), .33+.19*math.sin(a)), .0025, M['chrome'], 4) for a in np.arange(0, 6.28, .2618)]; grp('fan', m, (1.35, 1.12, FL), .1)
    m = MB(); [m.add([(0, 0, 0), (.02, .05*math.cos(a)-.0, .05*math.sin(a)), (.035, .17*math.cos(a+.25), .17*math.sin(a+.25)), (.0, .17*math.cos(a+1.0), .17*math.sin(a+1.0)), (-.015, .06*math.cos(a+1.2), .06*math.sin(a+1.2))], [(0, 1, 2, 3, 4)], M['bstl']) for a in np.arange(0, 6.28, 2.0944)]; b = m.obj('blades'); b.parent = O['fan']; b.location = (.16, 0, .33); put('blades', b)
    m = MB(); m.box((0, 0, .22), (1.15, .50, .44), M['sandook']); [m.box((x, 0, .22), (.05, .52, .46), M['brass']) for x in (-.45, .45)]; m.box((0, -.255, .33), (.12, .02, .12), M['brass']); m.box((0, 0, .47), (1.0, .42, .012), M['quilt']); m.box((0, .02, .50), (.45, .2, .03), M['black']); m.box((0, .03, .87), (1.12, .05, .67), M['black']); bar(m, (0, .05, 1.2), (-.22, .1, 1.62), .004, M['chrome'], 5); bar(m, (0, .05, 1.2), (.24, .1, 1.6), .004, M['chrome'], 5); grp('tv', m, (.25, 1.08, FL), math.radians(38), .006)
    s = Sh('tvscreen'); i = s.n('ShaderNodeTexImage', {'Vector': s.n('ShaderNodeUVMap').outputs[0]}); im = bpy.data.images.load(ART+'/tv/tv_0001.png'); im.source = 'SEQUENCE'; i.image = im; i.image_user.frame_duration = 48; i.image_user.use_cyclic = True; i.image_user.use_auto_refresh = True; i.image_user.frame_start = 1; e = s.n('ShaderNodeEmission', {0: i.outputs[0], 1: 0.}); M['tvscreen'] = s.out(e.outputs[0], False); O['tv_em'] = e.inputs[1]
    q = quad('tvq', (0, .003, .87), (1, 0, 0), (0, 0, 1), 1.06, .61, M['tvscreen']); q.parent = O['tv']; put('tvq', q)
    m = MB(); w, d = 1.75, .82; m.box((0, 0, .17), (w, d, .10), T); [m.box((a*(w/2-.05), b*(d/2-.05), .09), (.08, .08, .2), T) for a in (-1, 1) for b in (-1, 1)]; m.box((0, -d/2+.03, .52), (w, .06, .62), T); m.obj; grp('sofa', m, (.12, -1.06, FL), 0, .01)
    c = MB(); c.box((0, .03, .31), (w-.04, d-.08, .20), M['fabric']); q = c.obj('gaddi', .05); q.modifiers['b'].segments = 4; q.parent = O['sofa']; c = MB()
    for x in (-.58, 0., .58): R = Matrix.Translation((x, -.24, .62))@Matrix.Rotation(math.radians(-14), 4, 'X'); c.box((0, 0, 0), (.54, .15, .42), M['quilt'], M=R)
    q = c.obj('cushions', .06); q.modifiers['b'].segments = 4; q.parent = O['sofa']; c = MB(); [c.lathe((s*.86, -.30, .50), (s*.86, .9, .50), [(0, .02), (.02, .09), (.05, .11), (.60, .11), (.63, .09), (.65, .02)], M['fabric'], 20) for s in (-1, 1)]; q = c.obj('bolsters'); q.parent = O['sofa']
    # kitchen on the back wall
    m = MB(); m.box((0, 0, .78), (1.15, .52, .05), M['concrete']); [m.box((x, .0, .38), (.06, .5, .76), M['w_white']) for x in (-.54, .1)]; m.box((-.22, .02, .40), (.58, .46, .02), T); m.box((.1, -.02, .85), (.56, .34, .08), M['bstl'])
    for x in (-.02, .24): m.torus((x, -.02, .90), (0, 0, 1), .075, .009, M['black'], 18, 6)
    m.lathe((.24, -.02, .91), (.24, -.02, 2), [(0, .09), (.02, .115), (.14, .115), (.15, .12), (.17, .09), (.19, .02), (.23, .016)], M['bstl'], 24); m.box((.24, -.18, 1.05), (.03, .15, .025), M['black']); m.lathe((-.02, -.02, .91), (-.02, -.02, 2), [(0, .07), (.10, .085), (.13, .05), (.15, .01)], M['bstl'], 20)
    m.lathe((.36, .02, 0), (.36, .02, 1), [(0, .13), (.03, .15), (.08, .16), (.44, .16), (.52, .12), (.56, .05), (.60, .05)], M['lpg'], 24); m.torus((.36, .02, .63), (0, 0, 1), .10, .012, M['lpg'], 20, 6); m.lathe((-.40, .0, .81), (-.40, 0, 2), [(0, .05), (.05, .15), (.16, .185), (.26, .14), (.30, .085), (.33, .10)], M['clay'], 24); m.lathe((-.40, 0, 1.13), (-.40, 0, 2), [(0, .11), (.015, .11), (.03, .02)], M['bstl'], 20)
    m.box((0, .17, 1.42), (1.2, .22, .025), T); m.box((0, .17, 1.72), (1.2, .22, .025), T)
    for i in range(7): h = (.19, .16, .13)[i % 3]; r = .068; m.lathe((-.5+.165*i, .16, 1.435), (-.5+.165*i, .16, 3), [(0, r), (h, r), (h+.008, r+.004), (h+.03, r+.004), (h+.036, .02)], M['bstl'], 18)
    for i in range(6): m.lathe((-.48+.19*i, .16, 1.735), (-.48+.19*i, .16, 3), [(0, .055), (.13, .06), (.135, .045), (.16, .05)], M[('plasticred', 'marigold_y', 'plasticgreen', 'cream', 'bstl', 'clay')[i]], 14)
    for i, L in enumerate((.3, .26, .32, .24)): bar(m, (-.45+.12*i, .18, 1.38), (-.45+.12*i, .18, 1.38-L), .005, M['bstl'], 5); m.lathe((-.45+.12*i, .18, 1.36-L), (-.45+.12*i, .18, 2), [(0, .01), (.02, .034), (.04, .01)], M['bstl'], 10)
    grp('kitchen', m, (-1.12+.02, 1.19, FL), 0, .004)
    # walls: calendar, toran, ganpati shelf, torch hook
    c = quad('cal', (0, 0, 0), (-1, 0, 0), (0, 0, 1), .46, .66, mats.pic_mat('calendar')); c.location = (1.75, G-.02, 11.15); put('cal', c); r = random.Random(1); m = MB()
    for i in range(40): t = i/39; y = -1.4+2.8*t; z = 12.30-.28*4*t*(1-t); [m.lathe((0.02*r.random(), y, z-.06*k-.03), (0, y, z-.06*k+.3), [(0, .012), (.012, .034), (.035, .036), (.05, .012)], M['marigold_o' if (i+k) % 2 else 'marigold_y'], 8) for k in range(1+(i % 5 == 0)*4)]
    o = m.obj('toran'); o.location = (-.55, 0, 0); put('toran', o); m = MB(); m.box((0, 0, 0), (.42, .18, .025), T); m.lathe((.0, 0, .012), (0, 0, 1), [(0, .05), (.03, .06), (.05, .02), (.10, .05), (.15, .045), (.17, .025), (.20, .03), (.23, .005)], M['brass'], 14); m.lathe((.13, .02, .012), (.13, .02, 1), [(0, .025), (.02, .03), (.03, .01)], M['clay'], 10); m.lathe((.13, .02, .04), (.13, .02, 1), [(0, .006), (.015, .009), (.035, .001)], M['lampbulb'], 8); o = m.obj('devghar'); o.location = (-.3, -G+.12, 11.2); put('devghar', o)
    # cable, switchboard, plug
    put('cable_out', cable('cable_out', [(3.9, -3.75, 7.98), (4.3, -3.1, 7.6), (4.75, -2.4, 7.75), (5.02, -1.85, 8.6), (4.98, -1.5, 9.25), (4.6, -1.44, 9.14), (4.05, -1.44, 9.15), (3.62, -1.46, 9.5)], .014, M['orangecord'])); put('cable_in', cable('cable_in', [(3.62, -1.46, 9.46), (3.45, -1.40, 9.08), (2.9, -1.36, 9.075), (1.6, -1.34, 9.075), (-.9, -1.46, 9.075), (-1.0, -1.45, 11.9), (-.7, -1.36, 12.38), (.9, -1.3, 12.40), (.9, 0, 12.40)], .011, M['orangecord'])); m = MB(); m.box((0, 0, 0), (.20, .05, .14), M['white']); [m.box((d, .028, .02), (.035, .01, .05), M['cream']) for d in (-.06, 0)]; m.lathe((.055, .026, -.02), (.055, 1, -.02), [(0, .02), (.004, .02)], M['black'], 10); m.box((.055, .05, -.02), (.05, .05, .045), M['black']); o = m.obj('socket', .004); o.location = (3.62, -G+.03, 9.55); put('socket', o)
    # fairy lights swagged along both walls
    m = MB(); w = MB()
    for s in (-1, 1):
        P = []
        for k, (a, b) in enumerate(zip(np.arange(-4.7, 4.7, 1.55), np.arange(-3.15, 6.3, 1.55))):
            for t in np.linspace(0, 1, 9): P.append((a+(b-a)*t, s*(G-.24), 12.86-.42*4*t*(1-t)))
        w.tube(P, .004, M['wire'], 4); [m.lathe((p[0], p[1], p[2]-.055), (p[0], p[1], p[2]), [(0, .004), (.015, .022), (.035, .022), (.05, .008)], M['fairy'], 8) for i, p in enumerate(P) if i % 9 != 8]
    a = m.obj('fairyb'); b = w.obj('fairyw'); put('fairyb', a); put('fairyw', b)
def tools():
    m = MB(); m.box((0, 0, .225), (.78, .46, .05), M['teak']); [m.box((a*.32, b*.17, .10), (.06, .06, .2), M['teak']) for a in (-1, 1) for b in (-1, 1)]; [m.box((0, b*.17, .15), (.62, .035, .05), M['teak']) for b in (-1, 1)]; grp('stool', m, (2.36, -1.12, FL), 0, .006)
    m = MB(); m.box((0, 0, 0), (.20, .065, .05), M['toolred']); m.box((-.02, 0, -.065), (.10, .06, .09), M['toolred']); m.box((-.07, 0, .07), (.15, .04, .035), M['black']); m.box((.0, 0, -.115), (.16, .08, .012), M['chrome']); m.box((.05, 0, -.17), (.02, .003, .12), M['bstl']); put('jigsaw', m.obj('jigsaw', .006))
    m = MB(); m.add([(0, -.002, 0), (.66, -.002, .03), (.66, -.002, .07), (0, -.002, .13), (0, .002, 0), (.66, .002, .03), (.66, .002, .07), (0, .002, .13)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)], M['bstl']); m.box((-.06, 0, .07), (.13, .03, .05), M['toolred']); m.box((-.11, 0, .02), (.03, .03, .12), M['toolred']); put('handsaw', m.obj('handsaw', .003))
def prize(i, loc, rz):
    """the house on offer: a little Konkan cottage with a veranda, gift-wrapped"""
    m = MB(); W, D, H = 7.0, 4.0, 2.75; w = M['w_cream']; m.box((0, 0, .22), (W+.5, D+1.9, .44), M['geru']); m.box((0, .3, .44+H/2), (W, D, H), w); z = .44
    for x in (-2.3, 2.3): m.box((x, .3-D/2-.02, z+1.45), (1.25, .08, 1.25), T := M['teak']); m.box((x, .3-D/2-.05, z+1.45), (1.02, .06, 1.02), M['winlit2']); [m.box((x+d, .3-D/2-.09, z+1.45), (.025, .025, 1.02), M['black']) for d in (-.3, 0, .3)]
    for s in (-1, 1): m.box((s*(W/2+.02), .3, z+1.45), (.08, 1.35, 1.25), M['teak']); m.box((s*(W/2+.05), .3, z+1.45), (.06, 1.1, 1.02), M['winlit2']); [m.box((s*(W/2+.09), .3+d, z+1.45), (.025, .025, 1.02), M['black']) for d in (-.3, 0, .3)]
    m.box((0, .3-D/2-.03, z+1.05), (1.1, .08, 2.1), M['door2']); rh = 1.35; e = .45; y0, y1 = .3-D/2-1.45, .3+D/2+e; yr = .3; zt = z+H; R = M['roof']
    for a, b, c, d in ((y0, zt-.45, yr, zt+rh), (yr, zt+rh, y1, zt-.20)):
        V = [(-W/2-e, a, b), (W/2+e, a, b), (W/2+e, c, d), (-W/2-e, c, d)]; V += [(x, y, zz-.10) for x, y, zz in V]; m.add(V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], R)
    for s in (-1, 1): m.add([(s*W/2, .3-D/2, zt), (s*W/2, .3+D/2, zt), (s*W/2, .3, zt+rh-.12)], [(0, 1, 2)], w)
    m.cyl((-W/2-e-.03, .3, zt+rh+.03), (W/2+e+.03, .3, zt+rh+.03), .12, R, 10)
    for x in (-3.3, -1.15, 1.15, 3.3): m.cyl((x, y0+.25, z), (x, y0+.25, zt-.42), .07, M['teak'], 10); m.box((x, y0+.25, z+.1), (.26, .26, .2), M['chuna'])
    m.lathe((2.2, y0+.0, z-.44), (2.2, y0, 2), [(0, .16), (.1, .2), (.28, .22), (.30, .24)], M['clay'], 12)
    # satin ribbon right over the roof, with the bow on the ridge
    rb = M['ribbon']; V = []; n = Vector((0, 0, .03))
    path = [(y0-.02, z), (y0-.02, zt-.45), (yr, zt+rh+.16), (y1+.02, zt-.16), (y1+.02, z)]; V = [(x, y, zz+.03) for y, zz in path for x in (-.27, .27)]; m.add(V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(1, 3)], rb); m.add([(x, .3-D/2-.10, zz) for zz in (z+2.2, zt-.15) for x in (-.27, .27)], [(0, 1, 3, 2)], rb)
    top = Vector((0, yr, zt+rh+.2))
    for s in (-1, 1):
        L = []; 
        for a in np.linspace(0, 2*math.pi, 22): r = .95*abs(math.sin(a/2))**1.2; L.append((s*(.06+r*math.cos((a-math.pi)*.30)), r*.62*math.sin((a-math.pi)*.9)*.9, 0))
        V = []
        for p in L:
            for d in (-.24, .24): V.append((p[0], yr+d*(1 if abs(p[0]) > .3 else .6), top.z+.05+p[1]*.9+.18*abs(p[0])))
        m.add(V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(L)-1)], rb, True); m.add([(s*.05, yr-.12, top.z), (s*.05, yr+.12, top.z), (s*.9, yr-.35, top.z-.18), (s*.75, yr-.10, top.z-.18)], [(0, 1, 3, 2)], rb)
    m.lathe((0, yr, top.z-.10), (0, yr, top.z+1), [(0, .1), (.06, .19), (.22, .19), (.30, .05)], rb, 16); r = random.Random(3)
    for k in range(34): x = -3.3+6.6*k/33; m.lathe((x, y0+.16, zt-.55-.16*abs(math.sin(k*math.pi/11))), (x, y0+.16, zt+1), [(0, .02), (.02, .07), (.08, .07), (.11, .02)], M['marigold_o' if k % 2 else 'marigold_y'], 8)
    o = m.obj(f'prize{i}', .012); o.location = loc; o.rotation_euler = (0, 0, rz); put(f'prize{i}', o); q = quad('np', (0, .3-D/2-.12, z+2.38), (1, 0, 0), (0, 0, 1), 1.35, .36, mats.pic_mat('nameplate')); q.parent = o
    return o
def dust(name, n=26, R=5.2):
    """puffs kicked up when a house lands: soft-edged balls that grow and thin out"""
    r = random.Random(7); L = []; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1); b = bpy.context.object; b.data.materials.append(M['dust']); b.data.polygons.foreach_set('use_smooth', [True]*len(b.data.polygons)); b.hide_render = True
    for i in range(n): a = 6.283*i/n+r.uniform(-.1, .1); o = bpy.data.objects.new(name, b.data); bpy.context.scene.collection.objects.link(o); L.append((o, a, r.uniform(.45, 1.0), r.uniform(.7, 1.2)))
    return L
def extra_mats():
    from mats import pl, tx, em
    pl('trim', (.50, .56, .60), .35, .6); pl('tankblue', (.018, .020, .024), .30, spec=.55); pl('toolred', (.62, .03, .02), .3); pl('ribbon', (.90, .50, .03), .28, .25); pl('door2', (.06, .24, .30), .45); tx('w_cream', 'white_plaster_rough_01', .4, (1.55, 1.35, .98), .95, dirt=.12, bump=.3); em('winlit2', (1., .70, .36), .55, 2.2); pl('waterflat', (.05, .10, .12), .05)
    pl('dryleaf', (.72, .40, .05), .6); pl('hay', (.66, .48, .17), .9)
    s = Sh('water'); M['water'] = s.out(s.n('ShaderNodeMixShader', {0: .45, 1: s.n('ShaderNodeBsdfTransparent').outputs[0], 2: s.bsdf((.75, .88, 1.), .08, spec=.9)}).outputs[0], False)
    def drop(name, a, em_, clip=None):
        s = Sh(name); p = s.n('ShaderNodeSeparateXYZ', {0: s.pos()}); k = a
        if clip: k = s.math('MULTIPLY', a, clip(s, p))
        sh = s.n('ShaderNodeMixShader', {0: k, 1: s.n('ShaderNodeBsdfTransparent').outputs[0], 2: s.n('ShaderNodeEmission', {0: (.80, .90, 1., 1), 1: em_}).outputs[0]}); M[name] = s.out(sh.outputs[0], False); return s
    z = lambda lo, hi: (lambda s, p: s.math('MULTIPLY', s.math('GREATER_THAN', p.outputs[2], lo), s.math('LESS_THAN', p.outputs[2], hi)))
    drop('showerdrop', .62, .95, z(FL, 10.88)); drop('rainin', .42, .85, z(FL, 20.)); ins = lambda s, p: s.math('SUBTRACT', 1, s.math('MULTIPLY', s.math('LESS_THAN', s.math('ABSOLUTE', p.outputs[1]), 1.75), s.math('LESS_THAN', s.math('ABSOLUTE', p.outputs[0]), 5.2))); drop('rainout', .30, .80, ins)
    s = Sh('dust'); lw = s.n('ShaderNodeLayerWeight', {0: .35}).outputs[1]; oi = s.n('ShaderNodeObjectInfo').outputs['Alpha']; k = s.math('MULTIPLY', s.math('MULTIPLY', s.smooth(lw, .95, .25), s.smooth(s.noise(s.objco(), 1.6, 3), .25, .6)), oi); M['dust'] = s.out(s.n('ShaderNodeMixShader', {0: k, 1: s.n('ShaderNodeBsdfTransparent').outputs[0], 2: s.n('ShaderNodeBsdfDiffuse', {0: (.66, .47, .33, 1)}).outputs[0]}).outputs[0], False)
def lights(sc):
    """lamps that exist only at night or inside the home"""
    def L(n, ty, e, col, loc, aim=None, **k):
        l = bpy.data.lights.new(n, ty); l.energy = e; l.color = col; [setattr(l, a, b) for a, b in k.items()]; o = bpy.data.objects.new(n, l); sc.collection.objects.link(o); o.location = loc
        if aim: o.rotation_euler = (Vector(aim)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        return put(n, o)
    for i, x in enumerate(LX): L(f'flood{i}', 'SPOT', 0, (1., .94, .82), (x, -3.80, 8.15), (x*.92, -1.6, 11.4), spot_size=math.radians(118), spot_blend=.9, shadow_soft_size=.12)
    L('bulb', 'POINT', 0, (1., .66, .34), (.9, 0, 11.12), shadow_soft_size=.06); L('tvglow', 'AREA', 0, (.55, .78, 1.), (.45, .72, 9.93), (.9, -1.0, 9.6), size=.9); L('fill', 'AREA', 0, (1., .62, .34), (5.2, 0, 13.0), (1.5, 0, 9.6), size=2.2); L('moon', 'SUN', 0, (.50, .66, 1.), (0, 0, 30), (-8, 10, 0), angle=.02)
    for i, x in enumerate((-2.5, 1.5, 4.)): L(f'fairyl{i}', 'AREA', 0, (1., .70, .36), (x, 0, 12.7), (x, 0, 9), size=2.4)
def eyes():
    """the painted eyes as layers, so they can look around, blink and wink"""
    y = -G-.03; W, I, MO = mats.pic_mat('eyewhite', .42, alpha=True), mats.pic_mat('eyeiris', .42, alpha=True), mats.pic_mat('moustache', .42, alpha=True); mats.pl('lidskin', (.86, .42, .03), .45); mats.pl('lash', (.010, .016, .05), .5)
    for k, x in (('L', -2.3), ('R', 2.3)):
        put('eyew'+k, quad('eyew'+k, (x, y-.006, WIN[1]), (1, 0, 0), (0, 0, 1), 3., 3., W)); q = quad('iris'+k, (0, 0, 0), (1, 0, 0), (0, 0, 1), 2.2, 2.2, I); q.location = (x, y-.011, WIN[1]); put('iris'+k, q)
        R = 1.515; n = 48; rows = 9; B, C = [], []
        for j in range(rows+1):
            for i in range(n+1):
                u = -R+2*R*i/n; h = math.sqrt(max(0, R*R-u*u)); v = j/rows if j < rows else 1.; lo = -.86*h; s = j/(rows-1) if j < rows else 1.; z = h+(lo-h)*s-(.085*(h/R)**.5 if j == rows else 0); B.append((u, 0, h)); C.append((u, 0, z))
        F = [(j*(n+1)+i, (j+1)*(n+1)+i, (j+1)*(n+1)+i+1, j*(n+1)+i+1) for j in range(rows) for i in range(n)]; me = bpy.data.meshes.new('lid'+k); me.from_pydata(B, [], F); [me.materials.append(M[q_]) for q_ in ('lidskin', 'lash')]
        for p in me.polygons: p.material_index = 1 if p.index >= (rows-1)*n else 0
        o = bpy.data.objects.new('lid'+k, me); bpy.context.scene.collection.objects.link(o); o.location = (x, y-.016, WIN[1]); o.shape_key_add(name='Basis'); g = o.shape_key_add(name='shut'); [setattr(g.data[i], 'co', Vector(c)) for i, c in enumerate(C)]; put('lid'+k, o)
    put('tash', quad('tash', (0, y-.021, 13.9-1400/320), (1, 0, 0), (0, 0, 1), 4.0, 1.25, MO))
def growpole():
    """inner pole that stays on the ground while the hoarding climbs, with height-chart plates"""
    m = MB(); m.lathe((0, 0, 0), (0, 0, 9), [(0, .50), (8.3, .50)], M['trim'], 40); [m.lathe((0, 0, z), (0, 0, 20), [(0, .506), (.09, .506)], M['toolred'], 40, False) for z in np.arange(.6, 8.3, .6)]; m.obj('FOOTpole')
    r = Vector((.53, .85, 0)).normalized(); f = Vector((.85, -.53, 0)).normalized()
    for i in range(6): q = quad(f'FOOTft{i}', (0, 0, 0), r, (0, 0, 1), 3.0, 1.09, mats.pic_mat(f'ft{i}')); q.location = f*.62+Vector((0, 0, 3.0+1.28*i)); put(f'ft{i}', q)
def build(sc):
    extra_mats(); frame(); skins(); floor(); [truss(i, x) for i, x in enumerate((3.6, .9, -1.9, -4.4))]; tarp(); water(); home(); tools(); rain(); ladder(); ropeladder(); eyes(); growpole(); h = bpy.data.objects.new('HOARD', None); sc.collection.objects.link(h); O['HOARD'] = h
    return O
