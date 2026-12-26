"""Inside a tunnel heading: rock bore along +x, face at x = 0, two-boom drill rig and crew."""
from konkan import *
import machines as K
R = 4.1
class Heading:
    def __init__(w):
        bpy.ops.wm.read_factory_settings(use_empty=True); w.sc = bpy.context.scene; w.up = []; w.pre = True; Konkan.setup(w); w.sun.data.energy = 0; w.bg.inputs[1].default_value = 0; w.amb.inputs[1].default_value = .05; set_haze(9, 60, (.30, .22, .15), .8)
        s = Sh('rockin'); p = s.pos(); n = s.noise(p, .8, 5, .65); r = s.tint(s.img('worn_rock_natural_01', s.scale(p, .30), box=True), (.82, .66, .54), .75); r2 = s.tint(s.img('cliff_side', s.scale(p, .22), box=True), (.72, .58, .50), .7); M['rockin'] = s.out(s.bsdf(s.mix(s.smooth(n, .4, .6), r, r2), .62, nrm=s.bump(s.noise(p, 2.6, 6, .7), 1., .22), spec=.4))
        a = np.linspace(-.42, math.pi + .42, 90); xs = np.arange(-46, .01, .16); X, A_ = np.meshgrid(xs, a, indexing='ij'); d = R + .55 * fbm(X * .8, A_ * 2.4, 4, 3) + .22 * fbm(X * 3, A_ * 8, 3, 9); V = np.stack([X, -np.cos(A_) * d, 1.7 + np.sin(A_) * d], -1); raw_mesh('bore', V.reshape(-1, 3), grid_faces(len(xs), len(a)), M['rockin'], False)
        g = np.linspace(0, 1, 40); G, A2 = np.meshgrid(g, a, indexing='ij'); e = V[-1]; c = np.array([0, 0, 2.2]); F = c + (e[None] - c) * G[..., None]; F[..., 0] += .9 * fbm(F[..., 1] * .7, F[..., 2] * .7, 4, 17) * (1 - G**6) + .25 * fbm(F[..., 1] * 3, F[..., 2] * 3, 3, 27) * (1 - G**6); raw_mesh('face', F.reshape(-1, 3), grid_faces(40, len(a)), M['rockin'], False)
        xs = np.arange(-46, 1, .25); ys = np.arange(-5, 5.1, .25); X, Y = np.meshgrid(xs, ys); raw_mesh('floor', np.stack([X, Y, .12 * fbm(X, Y, 4, 5) + .8 * ss(-2.2, 0, X + .8 * fbm(X, Y, 3, 8)) ], -1).reshape(-1, 3), grid_faces(len(ys), len(xs)), M['earth'], True)
        q = np.random.RandomState(2); mb = MB()
        for i in range(140): x, y, r = -1.8 * q.rand()**1.6 - .3, q.uniform(-3.4, 3.4), q.uniform(.08, .34); V = q.normal(size=(9, 3)); V /= np.linalg.norm(V, axis=1)[:, None]; import scipy.spatial as sp; h = sp.ConvexHull(V); mb.add(V * r + [x, y, .55 + .3 * x / 2 + r * .4 + .25], [tuple(f) for f in h.simplices], M['rockin'])
        mb.box((.9, 0, 1.2), (1.2, 10, 3.4), M['rockin']); mb.obj('muck')
        # rig: chassis, canopy, booms
        b = MB(); Y_, D = M['m_yel'], M['m_dark']; b.box((-9., 0, 1.05), (5.4, 1.9, .8), Y_); b.box((-10.6, 0, 1.75), (2.2, 1.9, .9), Y_); [K.wheel(b, x, y, .62, .42) for x in (-10.9, -7.3) for y in (-1.05, 1.05)]; b.box((-8., 0, 3.15), (2.4, 2.1, .12), Y_); [b.cyl((x, y, 1.4), (x, y, 3.1), .05, D, 6) for x in (-9.1, -6.9) for y in (-.95, .95)]; b.box((-7.1, 0, 1.75), (.5, .9, .7), D); [b.box((-6.75, y, 2.95), (.12, .3, .2), M['m_head']) for y in (-.7, .7)]; [b.box((-6.2, y, .75), (.3, .3, 1.2), D) for y in (-1.2, 1.2)]; b.obj('rig'); w.dr = []
        for s, z in ((-1, 2.1), (1, 3.1)):
            B = MB(); B.tube([(-6.4, s * .55, 1.55), (-4.6, s * 1.0, z * .72 + .3), (-3.2, s * 1.35, z)], [.17, .15, .12], Y_, 8); B.cyl((-6.2, s * .55, 1.2), (-4.4, s * 1.0, z * .7), .07, M['steel'], 8); B.obj('boom'); f = MB(); f.box((-2.6, s * 1.35, z + .12), (4.2, .24, .16), Y_); f.box((-.5, s * 1.35, z + .26), (.2, .3, .3), D); f.obj('feed'); m = MB(); m.box((0, 0, .18), (.7, .3, .32), M['m_or']); m.cyl((.3, 0, .16), (3.3, 0, .16), .035, M['steel'], 8); m.tube([(-.3, 0, .3), (-1.4, 0, .7), (-2.6, -s * .6, .1)], .05, D, 6); m = m.obj('drill'); w.dr.append((m, s, z))
        for i, (p, h, x, y, a) in enumerate(((3, 'm_white', -2.0, -2.2, .3), (0, 'm_yel', -5.2, 2.7, -.2), (1, 'm_yel', -2.6, 2.5, .1), (0, 'm_red', -12.6, -2.5, .1), (2, 'm_yel', -14.5, 2.3, .0), (1, 'm_blue', -3.4, .1, .2), (0, 'm_yel', -7.8, 0, 0.))): o = K.worker(p, h); o.location = (x, y, .1 if i < 6 else 1.45); o.rotation_euler.z = a; w.up.append(lambda t, S, o=o, a=a, i=i: setattr(o, 'rotation_euler', (0, .05 * math.sin(3 * t + i), a + .12 * math.sin(1.1 * t + i))))
        def lamp(x, y, z, e, col=(1, .72, .42), r=.35): l = bpy.data.lights.new('l', 'POINT'); l.energy = e; l.color = col; l.shadow_soft_size = r; o = bpy.data.objects.new('l', l); o.location = (x, y, z); w.sc.collection.objects.link(o)
        mb = MB(); 
        for x in np.arange(-40, -2, 6.): [mb.box((x, s * 3.55, 3.7), (.5, .14, .2), M['lamp']) for s in (-1, 1)]; lamp(x, 0, 4.4, 420)
        mb.tube([(x, -3.2, 4.6 + .12 * math.sin(x * 1.05)) for x in np.arange(-46, -8, 1.)], .36, M['m_yel'], 12); mb.tube([(x, 3.7, 3.4 + .08 * math.sin(x * 2)) for x in np.arange(-46, -2, .7)], .035, M['m_dark'], 5); mb.obj('services'); lamp(-6., -.8, 3.6, 900, (1, .9, .75), .2); lamp(-6., .8, 3.6, 900, (1, .9, .75), .2)
        # drilling dust and sparks
        q = np.random.RandomState(5); s = Sh('spark'); M['spark'] = s.out(s.bsdf((1, .5, .1), .5, emit=(1., .45, .08), es=14.), haze=False); w.sp = raw_mesh('spk', np.zeros((4 * 160, 3)), np.arange(640).reshape(-1, 4), M['spark'], False); w.q = q.rand(160, 5)
    def update(w, t, S):
        for f in w.up: f(t, S)
        for m, s, z in w.dr: m.location = (-3.9 + .55 * ((t * .35 + .3 * s) % 1) + .012 * math.sin(90 * t), s * 1.35, z + .1); m.rotation_euler = (0, 0, 0)
        q = w.q; a = (t * (1.3 + q[:, 0]) + q[:, 1]) % 1; s = np.where(np.arange(160) % 2, 1, -1); z0 = np.where(s > 0, 3.36, 2.36); v = np.stack([-(1.5 + 3 * q[:, 2]), 2.6 * (q[:, 3] - .5), 2.4 * (q[:, 4] - .3)], 1); u = a[:, None] * .6; P = np.stack([0 * a - .35, s * 1.35, z0], 1) + v * u; P[:, 2] -= 4.9 * u[:, 0]**2; d = v + np.array([0, 0, -9.8]) * u; d /= np.linalg.norm(d, axis=1)[:, None]; L = .10 * (1 - a)[:, None] + .01; e = np.array([0, 0, .009]); setco(w.sp, np.stack([P - d * L - e, P + d * L - e, P + d * L + e, P - d * L + e], 1).reshape(-1, 3))
class Soft(Heading):
    """soft ground: a clay heading on steel ribs, the crown lets go and the crew runs for it (camera looks along +x, way out is -x)"""
    def __init__(w):
        import animals as An
        bpy.ops.wm.read_factory_settings(use_empty=True); w.sc = bpy.context.scene; w.up = []; w.pre = True; Konkan.setup(w); w.sun.data.energy = 0; w.bg.inputs[1].default_value = 0; w.amb.inputs[1].default_value = .05; set_haze(9, 55, (.34, .20, .12), .8)
        s = Sh('clay'); p = s.pos(); n = s.noise(p, .9, 5, .65); r = s.tint(s.img('red_laterite_soil_stones', s.scale(p, .33), box=True), (.95, .50, .30), .6); c = s.mix(s.smooth(n, .35, .65), r, s.tint(s.img('brown_mud_rocks_01', s.scale(p, .3), box=True), (.62, .33, .20), .7)); wet = s.smooth(s.noise(p, .5, 4, .6), .45, .6); M['clay'] = s.out(s.bsdf(c, s.math('SUBTRACT', .8, s.math('MULTIPLY', wet, .48)), nrm=s.bump(s.noise(p, 3., 6, .7), .9, .16), spec=.4))
        a = np.linspace(-.42, math.pi + .42, 110); xs = np.arange(-46, .01, .16); X, A_ = np.meshgrid(xs, a, indexing='ij'); d = R + .22 * fbm(X * .8, A_ * 2.4, 4, 3) + .13 * fbm(X * 3, A_ * 8, 3, 9); X0 = -6.2; o = raw_mesh('bore', np.zeros((X.size, 3)), grid_faces(len(xs), len(a)), M['clay'], True); hole = np.exp(-((X - X0) / 1.7)**4 - ((A_ - 1.62) / .52)**4)
        def bore(t, S): u = S['u']; k = -.45 * float(ss(0, .16, u) * ss(.30, .18, u)) + 2.4 * float(ss(.17, .5, u)); D = d + hole * k * (1 + .35 * fbm(X * 1.5, A_ * 5, 3, 41)); setco(o, np.stack([X, -np.cos(A_) * D, 1.7 + np.sin(A_) * D], -1).reshape(-1, 3))
        w.up.append(bore); g = np.linspace(0, 1, 40); G, A2 = np.meshgrid(g, a, indexing='ij'); e = np.stack([0 * a, -np.cos(a) * 4.4, 1.7 + np.sin(a) * 4.4], -1); c0 = np.array([0, 0, 2.2]); F = c0 + (e[None] - c0) * G[..., None]; F[..., 0] += .5 * fbm(F[..., 1] * .7, F[..., 2] * .7, 4, 17); raw_mesh('face', F.reshape(-1, 3), grid_faces(40, len(a)), M['clay'], True); fb = MB(); fb.box((1.0, 0, .6), (1.4, 10, 4.), M['clay']); fb.obj('toe')
        xf = np.arange(-46, 1, .2); yf = np.arange(-5, 5.1, .2); XF, YF = np.meshgrid(xf, yf); fl = .10 * fbm(XF, YF, 4, 5) - .02; hp = raw_mesh('floor', np.zeros((XF.size, 3)), grid_faces(len(yf), len(xf)), M['clay'], True); nh = fbm(XF * 1.1, YF * 1.1, 4, 71)
        def heap(x, y, u, n=0.): gr = float(ss(.20, 1., u))**.8; r = np.hypot((x - X0 + .5 * gr) / (1.2 + 3.6 * gr), y / (1.5 + 3.6 * gr)); return 3.7 * gr * np.exp(-1.5 * r**1.7) * (1 + .30 * n)
        w.up.append(lambda t, S: setco(hp, np.stack([XF, YF, fl + heap(XF, YF, S['u'], nh)], -1).reshape(-1, 3)))
        # steel ribs with timber lagging; the two under the fall buckle
        ribs = []
        for x in np.arange(-44, -1, 2.):
            m = MB(); b = np.linspace(-.35, math.pi + .35, 26); m.tube([(0, -math.cos(q) * 3.82, 1.7 + math.sin(q) * 3.82) for q in b], .085, M['girder'], 6); r_ = m.obj('rib'); r_.location.x = x; ribs.append((r_, x, base(r_)))
        l = MB(); [l.tube([(x, -math.cos(q) * 3.95, 1.7 + math.sin(q) * 3.95), (x + 2, -math.cos(q) * 3.95, 1.7 + math.sin(q) * 3.95)], .075, M['wood'], 5) for x in np.arange(-44, -8.5, 2.) for q in np.linspace(.75, math.pi - .75, 11)]; l.obj('lagging')
        def buckle(t, S):
            u = S['u']
            for r_, x, V in ribs:
                if abs(x - X0) > 2.6: continue
                k = float(ss(.12, .5, u)) * math.exp(-((x - X0) / 2.2)**2); W_ = V.copy(); top = ss(2.4, 5.2, V[:, 2]); W_[:, 2] -= 2.6 * k * top * (1 + .4 * np.sign(x + 6.1)); W_[:, 1] *= 1 + .10 * k * top; W_[:, 0] += .9 * k * top * (1 if x > X0 else -1); setco(r_, W_)
        w.up.append(buckle); q = np.random.RandomState(6); K_ = rocks(7, 3); L = []
        for k in K_: k.data.materials.clear(); k.data.materials.append(M['clay'])
        for i in range(260): r = .06 + .34 * q.rand()**3; o_ = dup(K_[i % 7]); o_.scale = (r,) * 3; L.append((o_, q.uniform(.12, .97), r, X0 + q.normal() * .9, q.normal() * .9, X0 + q.normal() * 2.6 - .8, q.normal() * 1.9, q.uniform(-1, 1, 3) * 6, q.uniform(.12, .17)))
        def clods(t, S):
            u = S['u']
            for o_, a_, r, x0, y0, x1, y1, sp, du in L:
                v = (u - a_) / du; vis(o_, v > 0)
                if v <= 0: continue
                m = min(v / .6, 1.); n_ = min(max(v - .6, 0) / .8, 1.); n_ = n_ * (2 - n_); xm, ym = lerp(x0, x1, .35 * m), lerp(y0, y1, .35 * m); x, y = lerp(xm, x1, n_), lerp(ym, np.clip(y1, -3.3, 3.3), n_); zg = float(heap(x, y, u)) + r * .35; z = lerp(6.6, zg, m * m) if m < 1 else zg + .5 * abs(math.sin(math.pi * 2 * n_)) * (1 - n_); o_.location = (x, y, z); o_.rotation_euler = tuple(sp * (m + n_))
        w.up.append(clods); men = [(An.Man(h, c), x, y, v, dl, p) for h, c, x, y, v, dl, p in (('m_yel', 'hiviz', -9.6, 1.35, 3.0, .10, 0.), ('m_white', 'm_blue', -8.6, -1.9, 3.2, .06, .3), ('m_red', 'hiviz', -10.8, 2.5, 2.8, .16, .6), ('m_yel', 'hiviz', -11.4, -2.6, 2.6, .20, .8))]
        def run(t, S):
            for o_, x, y, v, dl, p in men: tt = (S['u'] - dl) * 4.; dd = v * (tt - .3 * (1 - math.exp(-tt / .3))) if tt > 0 else 0; o_.update(dd / 1.55 + p, 'run' if tt > 0 else 'back'); o_.o.location = (x - dd, y, .06); o_.o.rotation_euler = (0, 0, lerp(.2, math.pi, float(ss(-.25, .15, tt))))
        w.up.append(run)
        def lamp(x, y, z, e, col=(1, .72, .42), r=.35): l = bpy.data.lights.new('l', 'POINT'); l.energy = e; l.color = col; l.shadow_soft_size = r; o = bpy.data.objects.new('l', l); o.location = (x, y, z); w.sc.collection.objects.link(o); return l
        mb = MB(); fk = []
        for x in np.arange(-40, -1, 4.): [mb.box((x, s_ * 3.4, 3.9), (.5, .14, .2), M['lamp']) for s_ in (-1, 1)]; l = lamp(x, 0, 4.2, 330); fk.append((l, x))
        mb.tube([(x, 3.45, 3.3 + .08 * math.sin(x * 2)) for x in np.arange(-46, -8, .7)], .035, M['m_dark'], 5); mb.tube([(x, -3.1, 4.3 + .10 * math.sin(x * 1.05)) for x in np.arange(-46, -9, 1.)], .33, M['m_yel'], 12); mb.obj('services'); key = lamp(-13.5, .8, 4.3, 620, (1, .9, .75), .3)
        w.up.append(lambda t, S: [setattr(l, 'energy', 330 * (1 if x < -9 else (1 - .85 * float(ss(.15, .3, S['u']))) * (.6 + .4 * math.sin(41 * t + x) * math.sin(27 * t)))) for l, x in fk])
    def update(w, t, S):
        for f in w.up: f(t, S)
