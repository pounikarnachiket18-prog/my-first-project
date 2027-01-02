"""The nine impossible shots: river splitting, floating Kolkata, sunken tower, TBM bursting out, flying rings, train rush, glass tunnel, lifted river, river closing."""
import scenes as S
from scenes import *
from common import fbm
def empty(n='rig'): return link(D.objects.new(n, None))
def sst(a, b, x): x = min(max((x - a) / (b - a), 0), 1); return x * x * (3 - 2 * x)
def extra_mats():
    for n, c, k, sc_, st in (('fall', (.86, .95, .97), .85, (.55, .55, .055), 1.15), ('mist', (.80, .88, .92), .30, None, .9)):
        s = Sh(n); p = s.pos(); T = s.n('ShaderNodeCombineXYZ', {0: 0., 1: 0., 2: s.val('FALL')}).outputs[0]
        if n == 'fall':
            q = s.n('ShaderNodeVectorMath', {0: p, 1: T}, operation='ADD').outputs[0]; u = s.n('ShaderNodeTexCoord').outputs['UV']; v = s.n('ShaderNodeSeparateXYZ', {0: s.n('ShaderNodeUVMap', uv_map='uv').outputs[0]}).outputs[1]
            a = s.smooth(s.noise(s.scale(q, sc_), 1., 5, .68), .50, .66); b = s.smooth(s.noise(s.scale(p, (.09, .09, 0.)), 1., 3, .6), .46, .62); edge = s.math('MAXIMUM', s.smooth(v, .93, 1.), s.math('MULTIPLY', s.smooth(v, .10, 0.), .8)); al = s.math('MULTIPLY', s.math('MAXIMUM', s.math('MULTIPLY', a, b), s.math('MULTIPLY', a, edge)), k)
        else:
            uv = s.n('ShaderNodeTexCoord').outputs['Generated']; r = s.n('ShaderNodeVectorMath', {0: uv, 1: (.5, .5, .5)}, operation='DISTANCE').outputs['Value']; al = s.math('MULTIPLY', s.math('MULTIPLY', s.smooth(s.noise(s.n('ShaderNodeVectorMath', {0: p, 1: s.n('ShaderNodeCombineXYZ', {0: s.val('D1'), 1: 0., 2: s.val('D1')}).outputs[0]}, operation='ADD').outputs[0], .13, 5, .6), .36, .7), s.smooth(r, .5, .12)), k)
        M[n] = s.out(s.n('ShaderNodeMixShader', {0: al, 1: s.n('ShaderNodeBsdfTransparent').outputs[0], 2: s.n('ShaderNodeEmission', {0: (*c, 1), 1: st}).outputs[0]}).outputs[0], haze=False)
    s = Sh('chunk'); p = s.objco(); raw = s.img('worn_rock_natural_01', s.scale(p, .33), box=True); M['chunk'] = s.out(s.bsdf(s.tint(raw, (1.1, .74, .5), .85), .88, nrm=s.bump(s.math('ADD', s.n('ShaderNodeRGBToBW', {0: raw}).outputs[0], s.noise(p, 2.2, 5)), .8, .12), spec=.3), haze=False)
    s = Sh('bed'); p = s.pos(); t = s.mix(.5, s.img('brown_mud_rocks_01', s.scale(p, .09), box=True), s.img('brown_mud_dry', s.scale(p, .22), box=True)); M['bed'] = s.out(s.bsdf(s.tint(t, (1.0, .74, .5), .8), s.math('ADD', .25, s.math('MULTIPLY', s.smooth(s.noise(p, .12, 4), .4, .6), .5)), nrm=s.bump(s.n('ShaderNodeRGBToBW', {0: t}).outputs[0], .9, .3), spec=.5))
    # water surface seen from below: bright window with moving caustic net; and soft sun shafts
    s = Sh('under'); p = s.pos(); q = s.n('ShaderNodeVectorMath', {0: p, 1: s.n('ShaderNodeCombineXYZ', {0: s.val('T1'), 1: s.val('T2'), 2: 0.}).outputs[0]}, operation='ADD').outputs[0]; w = s.noise(q, .16, 4, .6, dist=1.2); net = s.smooth(s.math('ABSOLUTE', s.math('SUBTRACT', w, .5)), .055, .0); d = s.n('ShaderNodeVectorMath', {0: p, 1: (26., 6., 0.)}, operation='DISTANCE').outputs['Value']; g = s.smooth(d, 75., 4.)
    c = s.mix(g, (.012, .17, .25), (.20, .66, .68)); c = s.mix(s.math('MULTIPLY', net, s.math('ADD', .06, s.math('MULTIPLY', g, .45))), c, (1., 1., .92)); M['under'] = s.out(s.n('ShaderNodeEmission', {0: c, 1: 1.}).outputs[0])
    s = Sh('shaft'); v = s.n('ShaderNodeSeparateXYZ', {0: s.n('ShaderNodeUVMap', uv_map='uv').outputs[0]}).outputs; r = s.noise(s.n('ShaderNodeCombineXYZ', {0: s.math('MULTIPLY', v[0], 9.), 1: s.val('T4'), 2: 0.}).outputs[0], 1., 3, .6); al = s.math('MULTIPLY', s.math('MULTIPLY', s.smooth(r, .48, .75), s.math('MULTIPLY', s.smooth(v[1], 0., .9), s.math('MULTIPLY', s.smooth(v[0], 0., .2), s.smooth(v[0], 1., .8)))), .34); M['shaft'] = s.out(s.n('ShaderNodeMixShader', {0: al, 1: s.n('ShaderNodeBsdfTransparent').outputs[0], 2: s.n('ShaderNodeEmission', {0: (.45, .95, .92, 1), 1: 1.}).outputs[0]}).outputs[0], haze=False)
def uvq(P, mat, par=None):
    o = raw_mesh('uvq', P, [(0, 1, 2, 3)], M[mat], False); o.data.uv_layers.new(name='uv').data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); o.visible_shadow = False; o.visible_diffuse = o.visible_glossy = False; o.parent = par; return o
def card(p, sz, tgt, mat='mist', par=None):
    v = (Vector(tgt) - Vector(p)).normalized(); r = v.cross(Vector((0, 0, 1))).normalized() * sz / 2; u = r.cross(v).normalized() * sz / 2; o = raw_mesh('card', [tuple(-r - u), tuple(r - u), tuple(r + u), tuple(-r + u)], [(0, 1, 2, 3)], M[mat], False); o.location = p; o.visible_shadow = False; o.visible_diffuse = o.visible_glossy = False; o.parent = par; return o
def skyline(R0, a0, a1, rows=7, n=12, z=5, step=24, c=(0, 0)):
    """blocks of houses on an arc of bank around the origin"""
    B = [house(i) for i in range(n)]; q = np.random.RandomState(9); tp = []; A_ = np.linspace(a0, a1, 90)
    V = [(c[0] + r * math.cos(a), c[1] + r * math.sin(a), h) for r, h in ((R0 - 4, -2.), (R0, z), (7000, z)) for a in A_]; raw_mesh('bank', V, [(k * 90 + i, k * 90 + i + 1, (k + 1) * 90 + i + 1, (k + 1) * 90 + i)[::-1] for k in range(2) for i in range(89)], M['ground'], False)
    for r in range(rows):
        rr = R0 + 30 + r * 27
        for a in np.arange(a0, a1, step / rr):
            b, w = B[q.randint(n)]; o = dup(b, (c[0] + rr * math.cos(a) + q.uniform(-4, 4), c[1] + rr * math.sin(a), z), a + q.randint(4) * math.pi / 2, q.uniform(.85, 1.25)); o.scale.z = o.scale.x * q.uniform(.9, 1.7)
    tp = [(c[0] + (R0 + 10 + q.uniform(-3, 3)) * math.cos(a), c[1] + (R0 + 10) * math.sin(a), z) for a in np.arange(a0, a1, 10 / R0)]; hide(*[b for b, _ in B]); scatter(trees(), tp, 3, .8, 1.3)
GOLD = (700, 3000, (.90, .52, .27), .62)
# ------------------------------------------------------------------ the river opens (and, at the end, closes)
def parted(mode):
    extra_mats(); op = mode == 'split'; world(rot=150 if op else 100, k=.95); sun(20 if op else 72, 13, 5.5); sun(-150 if op else -120, 42, 2.2, (1, .9, .8)); drive('HORIZ', 0.); DEP = 24.; s = 2.1; zt = -DEP + 1.5; x0, x1 = -260, 620
    halves = {}
    for g in (-1, 1):
        e = empty(f'half{g}'); halves[g] = e; y1 = g * 1500; P = [(x0, 0, 0), (x1, 0, 0), (x1, y1, 0), (x0, y1, 0)]; o = quad(P if g > 0 else P[::-1], M['river']); o.parent = e
        X_ = np.linspace(x0, x1, 500); Z_ = np.linspace(0, -DEP - 1, 26); gx, gz = np.meshgrid(X_, Z_); by = g * .9 * (fbm(gx / 9, gz / 7, 4, 7 + g)) * np.clip(-gz / 3, 0, 1); o = raw_mesh('wallw', np.stack([gx, by, gz], -1).reshape(-1, 3), grid_faces(26, 500), M['wcut']); o.parent = e
        for a in range(x0, x1, 40): uvq([(a, -g * 1.3, -DEP), (a + 40, -g * 1.3, -DEP), (a + 40, -g * .25, .5), (a, -g * .25, .5)], 'fall', e)
        q = np.random.RandomState(3 + g)
        for i in range(26): card((-60 + 16 * i, -g * 1.5, -DEP + 2 + q.uniform(0, 2)), q.uniform(13, 20), (-95, -75, 40), par=e)
    gx, gy = np.meshgrid(np.linspace(x0, x1, 500), np.linspace(-46, 46, 70)); gz = -DEP + .9 * fbm(gx / 7, gy / 7, 5, 3) + .05 * np.abs(gy); raw_mesh('bed', np.stack([gx, gy, gz], -1).reshape(-1, 3), grid_faces(70, 500), M['bed'])
    q = np.random.RandomState(4); mb = MB()
    for i in range(260): x, y = q.uniform(-110, 200), q.choice([-1, 1]) * q.uniform(8, 20); r = abs(q.normal()) * .7 + .2; mb.lathe((x, y, -DEP - .3), (x + .2, y, -DEP + r), [(0, .02), (r * .3, r), (r * .8, r * .95), (r * 1.3, .02)], M['cavem'], 7, smooth=False)
    mb.obj('stones'); tunnel(x0 / s, x1 / s, False, (0, 0, zt), s, arc=.62); b = bridge(); b.location = (470, 60, 0) if op else (420, 560, 0); b.rotation_euler.z = math.pi / 2 if op else -.5; skyline(900, -1.3 if op else -.35, 1.3 if op else 2.2, 6)
    tr = Train(5, s); rz = zt - 1.74 * s; F = fishes(40, -50, 170, 8, 2.2); B = boats([('b', 2, 30, .4, 2., .4), ('b', 66, 58, 2.9, 2., .3), ('f', 120, 150, .5, 1.6, 1.), ('b', -34, -34, .2, 2., .3)]); G = birds(12, (60, 120, 46), (40, 40, 8))
    for x in range(-60, 180, 24): area((x, 0, zt + 9), (x, 0, zt), (20, 3), 1400, (.16, .46, 1.))
    L = LEN[mode]
    def f(t):
        u = ease(t, L); flow(t); drive('FALL', 7. * t); drive('D1', .8 * t)
        if mode == 'split': g = 3.2 + 14.3 * sst(-.6, 3.6, t); x = 34 - 9. * t; cam = ((-88 + 16 * u, -11 + 7 * u, 31 - 15 * u), (20, 1 - 1 * u, -9 + 1 * u), 58)
        else: g = .02 + 17.5 * (1 - sst(2.6, 6.2, t)); x = 20 + 15. * t; cam = ((-84 - 22 * u, -24 - 34 * u, 24 + 42 * u), (30 + 50 * u, 14 + 50 * u, -14 + 26 * u), 54)
        mv = [(halves[-1], (0, -g, 0), (0, 0, 0)), (halves[1], (0, g, 0), (0, 0, 0)), (tr.e, (x, 0, rz), (0, 0, math.pi if op else 0))] + [(o, (p[0], g - .8, p[2] * 1.9), r) for o, p, r in F(t)]
        mv += [(o, (p[0], p[1] + (g if p[1] > 0 else -g), p[2]), r) for o, p, r in sail(B, t)] + G(t, (3, -1.5, .1))
        return dict(cam=cam, move=mv)
    return f, GOLD, .55
def split(): return parted('split')
def close(): return parted('close')
# ------------------------------------------------------------------ a piece of Kolkata floating in the clouds
def island():
    extra_mats(); world(rot=150, k=1.0); sun(-38, 20, 5.2); sun(-150, 35, 2.2, (1, .86, .72)); drive('HORIZ', .5); W = 62.; rv = 34.; n = 260; ax = np.linspace(-W, W, n); bedz = lambda x: -11.5 + 15. * np.clip((np.abs(x) - rv + 9) / 9, 0, 1)**1.4 + .8 * fbm(np.asarray(x) / 9, 0 * np.asarray(x), 3, 5); root = empty('root'); s = 1.15; zt = -25.; R = RO * s
    def add(o): o.parent = root; return o
    P = [(-rv - .2, -W, 0), (rv + .2, -W, 0), (rv + .2, W, 0), (-rv - .2, W, 0)]; add(quad(P, M['river']))
    for sy in (-1, 1):
        xs = ax[np.abs(ax) <= rv + .3]; m = len(xs); V = np.concatenate([np.stack([xs, 0 * xs + sy * W, 0 * xs], 1), np.stack([xs, 0 * xs + sy * W, np.minimum(bedz(xs), 0)], 1)]); add(raw_mesh('wc', V, [(i, i + m, i + m + 1, i + 1)[::-sy] for i in range(m - 1)], M['wcut'], False))
    def wall(xy, top, bot, m, nrm):
        V = []
        for i in range(m + 1):
            k = i / m; z = top + (bot - top) * k; r = .6 * np.abs(fbm(ax / 3.2, z / 2.4 + 0 * ax, 4, 9)) * (0 < i < m); V.append(np.stack([xy[0] - nrm[0] * r, xy[1] - nrm[1] * r, z + 0 * ax], 1))
        add(raw_mesh('soil', np.concatenate(V), grid_faces(m + 1, n), M['soil']))
    top = np.minimum(bedz(ax), 3.4); wall((ax, 0 * ax - W), top, np.full(n, zt + R), 20, (0, 1)); wall((ax, 0 * ax - W), np.full(n, zt - R), np.full(n, -44.), 14, (0, 1)); wall((ax, 0 * ax + W), top, np.full(n, -44.), 30, (0, -1))
    for sx in (-1, 1): wall((0 * ax + sx * W, ax), np.full(n, 3.4), np.full(n, -44.), 30, (-sx, 0))
    gx, gy = np.meshgrid(np.linspace(-1, 1, 150), np.linspace(-1, 1, 150)); d = np.maximum(abs(gx), abs(gy)); z = -44 - 66 * (1 - d)**.8 * (.75 + .5 * fbm(gx * 4, gy * 4, 4, 3)) - 7 * np.abs(fbm(gx * 11, gy * 11, 4, 5)) * (d < .985); add(raw_mesh('root', np.stack([gx * W, gy * W, z], -1).reshape(-1, 3), grid_faces(150, 150), M['soil']))
    for sx in (-1, 1): x0, x1 = sorted((sx * (rv + .0), sx * W)); add(quad([(x0, -W, 3.4), (x1, -W, 3.4), (x1, W, 3.4), (x0, W, 3.4)], M['ground'])); mb = MB(); [mb.box((sx * (rv + .2 + i * .55), 0, i * .5 - .6), (1.4, 2 * W, 1.4), M['paving']) for i in range(8)]; mb.box((sx * (rv + 7.4), 0, 3.5), (4.4, 2 * W, .1), M['asphalt']); add(mb.obj('ghat'))
    add(tunnel(-W / s, W / s, True, (0, -W, zt), s)); tr = Train(3, s * .98); tr.e.parent = root; b = bridge(); b.scale = (.150,) * 3; b.location = (0, 16, 1.6); b.parent = root; B = [house(i) for i in range(12)]; q = np.random.RandomState(5); tp = []; tx = taxi(); cars = []
    for sx in (-1, 1):
        for y in np.arange(-W + 5, W - 3, 7.6):
            for x in (rv + 14., rv + 22.5):
                if 9 < y < 23 and x < rv + 16: continue
                k = q.randint(12); o = dup(B[k][0], (sx * x, y, 3.4), q.randint(4) * math.pi / 2, 6.9 / B[k][1]); o.scale.z = o.scale.x * q.uniform(.9, 1.9); o.parent = root
            tp += [(sx * (rv + 4.4), y + q.uniform(-2, 2), 3.4), (sx * (rv + 10.3), y + 3 + q.uniform(-1, 1), 3.4)]
        for i in range(9): cars.append((dup(tx, (0, 0, 0), 0, .8), sx, -W + 12 * i + 5))
    hide(*[b_ for b_, _ in B], tx); T = trees(); [add(dup(T[q.randint(len(T))], p, q.uniform(0, 6), q.uniform(.26, .42))) for p in tp]; hide(*T); [setattr(c[0], 'parent', root) for c in cars]
    Bo = boats([('b', -10, -46, .5, .8, .5), ('b', 13, -28, 2.6, .8, .4), ('f', 2, -8, 1.3, .55, .8), ('f', -15, 42, 1.8, .55, .8)]); [setattr(x[0], 'parent', root) for x in Bo]; F = fishes(10, -24, 24, 6, .8); fl = F(0); [setattr(x[0], 'parent', root) for x in fl]
    for sy in (-1, 1): [uvq([(a, sy * (W + .3), -26 - abs(a) * .2), (a + 7, sy * (W + .3), -26 - abs(a) * .2), (a + 7, sy * (W + .1), .2), (a, sy * (W + .1), .2)], 'fall', root) for a in np.arange(-rv + 2, rv - 8, 14)]
    for x in range(-50, 51, 14): add(area((x, -W + 1.1 * s, zt + 2.3 * s), (x, -W, zt - 3), (11, .5), 210, (.16, .46, 1.)))
    G = birds(14, (0, -40, 30), (34, 20, 9)); qq = np.random.RandomState(8); [card((qq.uniform(-150, 150), qq.uniform(60, 240), qq.uniform(-95, -45)), qq.uniform(90, 170), (0, -230, 20)) for _ in range(16)]; [card((qq.uniform(-80, 80), qq.uniform(-95, -75), qq.uniform(-92, -74)), qq.uniform(50, 80), (0, -230, 20)) for _ in range(9)]
    def f(t):
        u = ease(t, LEN['island']); flow(t); drive('FALL', 6. * t); drive('D1', .9 * t); a = math.radians(-44 + 34 * u); bob = 1.2 * math.sin(.7 * t)
        return dict(cam=((0, -372 + 34 * u, 74 - 34 * u), (0, 0, -24), 46), move=[(root, (0, 0, bob), (0, 0, a)), (tr.e, (18 + 4.5 * t, -W, zt - 1.74 * s), (0, 0, 0))] + sail(Bo, t) + [(o, (p[0], -W - .5, p[2]), r) for o, p, r in F(t)] + [(o, (sx * (rv + 7.4 + .9), (y0 + 5 * sx * t + W) % (2 * W - 4) - W + 2, 3.6), (0, 0, sx * math.pi / 2)) for o, sx, y0 in cars] + G(t, (3, -1, .1)))
    return f, (2000, 6000, (.90, .55, .30), .4), .55
# ------------------------------------------------------------------ a ten-storey block sinks beside the tunnel
def drop():
    extra_mats(); world(rot=160, k=.9); sun(62, 13, 5.); sun(-70, 38, 3., (1, .9, .78)); s = 1.35; zt = -30 + 1.74 * s; long_section(zt, s); skyline(700, .5, 2.6, 6); br = bridge(); br.location = (-120, 620, 0); br.rotation_euler.z = .2; tr = Train(4, s); rz = zt - 1.74 * s; F = fishes(16, -40, 40)
    H_, w = house(60); hz_ = max(v.co.z for v in H_.data.vertices); k = 30. / hz_; H_.scale = (k * .85, k * .85, k); e = empty(); H_.parent = e; B = boats([('b', -14, 9, .25, 1.35, .5), ('f', -30, 120, .15, 1.2, 1.2), ('b', 22, 60, .5, 1.3, .3)]); YB = -11.5
    for x in range(-45, 46, 15): area((x, 1.1 * s, zt + 2.3 * s), (x, .3, zt - 3), (13, .5), 260, (.16, .46, 1.))
    mb = MB(); xl = -11.; mb.box((xl, YB, -15), (.28, .28, 30), M['yellow_l']); [mb.box((xl + (.9 if i % 5 else 1.5) / 2 - .2, YB, -i), (.9 if i % 5 else 1.9, .22, .16), M['yellow_l']) for i in range(0, 31)]; mb.box((7, YB, 0.), (36, .10, .10), M['yellow_l']); mb.obj('scale')
    spl = [card((4 + 3.4 * i, YB - 5.5, 1.2), 13, (0, -90, 0)) for i in range(-2, 3)]
    def f(t):
        u = ease(t, LEN['drop']); flow(t); drive('FALL', 5 * t); drive('D1', 1.2 * t); z = 24 - 54 * sst(.2, 5.6, t); on = sst(.9, 1.6, t) * (1 - sst(5.2, 6.6, t)); tx = -70 + 13. * t
        return dict(cam=((-3 + 3 * u, -96 + 12 * u, 3 - 9 * u), (1, 0, -9.5 - 4 * u), 52), move=[(e, (6.5, YB, z), (0, 0, .35)), (tr.e, (tx, 0, rz), (0, 0, 0))] + sail(B, t) + F(t) + [(o, tuple(o.location), tuple(o.rotation_euler), (max(on, .001),) * 3) for o in spl], anchors=dict(dep=(xl, YB, -15)))
    return f, GOLD, .6
# ------------------------------------------------------------------ the machine bursts through the wall at us
def burst():
    extra_mats(); world(flat=(.010, .013, .020), k=1.); R = 3.9; C = np.array((0., 0., 3.75)); q = np.random.RandomState(6); n = 240
    y, z = np.meshgrid(np.linspace(-34, 34, n), np.linspace(-1, 30, n)); x = .5 - 1.7 * fbm(y / 5, z / 5, 5, 3) - .4 * fbm(y / 1.3, z / 1.3, 3, 6); r = np.hypot(y - C[1], z - C[2]); V = np.stack([x, y, z], -1).reshape(-1, 3); Fq = grid_faces(n, n); rim = R * (1.03 + .10 * fbm(np.arctan2(y, z - C[2]) * 2.2, 0 * y, 3, 4)); keep = (r > rim).reshape(-1)[Fq].any(1); raw_mesh('wall', V, Fq[keep][:, ::-1], M['cavem']); V2 = V.copy(); V2[:, 0] -= .12; plug = raw_mesh('plug', V2, Fq[~keep][:, ::-1], M['cavem'])
    gx, gy = np.meshgrid(np.linspace(-60, 4, n), np.linspace(-34, 34, n)); raw_mesh('floor', np.stack([gx, gy, .35 * fbm(gx / 5, gy / 5, 5, 8)], -1).reshape(-1, 3), grid_faces(n, n), M['cavem']); raw_mesh('roof', np.stack([gx, gy, 23 + 2 * fbm(gx / 5, gy / 5, 5, 12)], -1).reshape(-1, 3), grid_faces(n, n)[:, ::-1], M['cavem'])
    ch = []      # the plug of rock in front of the wheel, already cracked into pieces
    for i in range(12):
        r0, r1 = i * R * 1.1 / 12, (i + 1) * R * 1.1 / 12; m = max(3, int(5.2 * (i + .7)))
        for j in range(m):
            a0, a1 = [2 * math.pi * (j + g) / m + i * .7 for g in (0, 1)]; cy, cz = [(r0 + r1) / 2 * f_((a0 + a1) / 2) for f_ in (math.sin, math.cos)]; pts = [(r0, a0), (r1, a0), (r1, (a0 + a1) / 2), (r1, a1), (r0, a1)]; d = q.uniform(.22, .7); P = []
            for xx in (-d * .8, .5): kk = q.uniform(.45, .8) if xx < 0 else 1.; P += [(xx + q.uniform(-.22, .22), (rr * math.sin(a) - cy) * kk * q.uniform(.75, 1.1), (rr * math.cos(a) - cz) * kk * q.uniform(.75, 1.1)) for rr, a in pts]
            mb = MB(); mb.add(P, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(k_, k_ + 5, (k_ + 1) % 5 + 5, (k_ + 1) % 5) for k_ in range(5)], M['chunk']); o = mb.obj('chunk'); rr = (r0 + r1) / 2 / R; ch.append((o, np.array((0., cy, cz)) + C, np.array((-q.uniform(3.5, 9.) * (1.25 - .6 * rr), cy * q.uniform(.5, 1.5) + q.normal() * .6, cz * .8 + q.uniform(.5, 4.))), q.normal(size=3) * 1.7, 1.12 + .28 * rr + q.uniform(-.04, .12), d))
    T = tbm('tbm_a'); [setattr(o_, 'name', 'tbm') for o_ in T]; S1 = sparks(C, 3.4, 240, 1); sA = sign(['प्रेरणा  PRERNA'], (-.9, 0, 9.0), (0, -1, 0), 5.4, 1.1, (160, 42, 6), glow=1.6); mb = MB()
    mb.tube([(-1.5, y_, 11.2 + .15 * math.sin(y_ * .7)) for y_ in np.linspace(-20, 20, 40)], .04, M['cable'], 5); [mb.lathe((-1.5, y_, 10.8), (-1.5, y_, 11.2), [(0, .05), (.1, .16), (.25, .16), (.38, .05)], M['m_led'], 10) for y_ in np.arange(-18, 19, 3.)]; mb.obj('lamps')
    area((3.6, 0, 3.7), (-10, 0, 2), (6.5, 6.5), 2600, (1., .55, .22)); area((-15, 9, 9), (0, 0, 3.5), (3, 2), 3400, (1., .76, .5)); area((-14, -10, 8), (0, 0, 4), (3, 2), 2300, (.5, .7, 1.)); area((-8, 0, 17), (-3, 0, 3), (8, 10), 900, (.5, .7, 1.)); W_ = [kit.worker(i, a)[0] for i, a in enumerate((1., .9))]; dup(W_[0], (-10.5, 4.3, .05), -.45); dup(W_[1], (-11.5, -4.2, .05), .5)
    dc = [card((-3 - 2.1 * i, q.uniform(-4, 4), q.uniform(1.5, 5.5)), q.uniform(9, 14), (-24, 0, 1), 'dust') for i in range(6)]
    def f(t):
        u = ease(t, LEN['burst']); drive('D1', .6 * t); drive('D2', -.35 * t); drive('D3', -.4 * t); x = 2.2 - 4.9 * sst(-.5, 7.6, t); a = np.array((x, 0, C[2])); mv = [(T[0], tuple(a), (.75 * t, 0, 0)), (T[1], tuple(a), (0, 0, 0))]; on = sst(1.0, 2.0, t); pk = .03 * sst(0, 1.1, t); mv.append((plug, (-.25 * sst(.3, 1.15, t) + pk * math.sin(43 * t), pk * math.sin(51 * t), 0) if t < 1.15 else (0, 0, -3000), (0, 0, 0)))
        for o, p0, v, w, td, d in ch:
            g = max(0., (t - td) * .62); sh = .05 * math.sin(40 * t + p0[1] * 9) * (t < td) * sst(.0, 1.1, t); p = p0 + [sh, 0, 0] + v * g + np.array((0, 0, -4.9)) * g * g; zf = .32 * d + .1
            if p[2] < zf and g > 0: tg = (v[2] + math.sqrt(max(v[2]**2 + 19.6 * (p0[2] - zf), 0))) / 9.8; p = p0 + v * min(g, tg + .22 * (1 - math.exp(-max(g - tg, 0) * 3))) ; p[2] = zf; g = min(g, tg)
            mv.append((o, tuple(p), tuple(w * g * 2.2), (1. if t > 1.0 else 1e-4,) * 3))
        mv += [(o, tuple(p), r, tuple(k_ * (1. if on > .5 else .0001) for k_ in s_)) for o, p, r, s_ in S1(t, a)] + [(o, (o.location.x, o.location.y, o.location.z), tuple(o.rotation_euler), (max(.02, on),) * 3) for o in dc]
        k = .05 * math.exp(-max(t - 1.2, 0) * 1.3) * (t > 1.1); return dict(cam=((-21 + 2.6 * u, 3.6 - 4.2 * u + k * math.sin(31 * t), 1.15 + .5 * u + k * math.sin(37 * t)), (-.5, 0, 4.6), 52), move=mv)
    return f, None, .55
# ------------------------------------------------------------------ rings fly in out of the dark and close round a running train
def build():
    extra_mats(); world(flat=(.004, .018, .045), k=1.); W_ = 1.5; N = 46; protos = []; q = np.random.RandomState(7); segs = []
    for k in range(6):
        a0 = -math.pi / 6 + .012; a1 = math.pi / 6 - .012; A_ = np.linspace(a0, a1, 14); V = []; m = 14; mb = MB()
        for x in (.02, W_ - .02):
            for rr in (RI, RO): V += [(x, rr * math.sin(a), rr * math.cos(a)) for a in A_]
        F1 = [(j, j + 1, 2 * m + j + 1, 2 * m + j) for j in range(m - 1)]; F2 = [(m + j + 1, m + j, 3 * m + j, 3 * m + j + 1) for j in range(m - 1)]; E_ = [(j + 1, j, m + j, m + j + 1) for j in range(m - 1)] + [(2 * m + j, 2 * m + j + 1, 3 * m + j + 1, 3 * m + j) for j in range(m - 1)] + [(0, 2 * m, 3 * m, m), (m - 1, 2 * m - 1, 4 * m - 1, 3 * m - 1)]
        mb.add(V, F1, M['lining'], True); mb.add(V, F2, M['lincut'], True); mb.add(V, E_, M['lincut']); [mb.cyl((x, RO * math.sin(a) * .97, RO * math.cos(a) * .97), (x, RO * math.sin(a) * 1.012, RO * math.cos(a) * 1.012), .07, M['m_under'], 10) for x in (.4, 1.1) for a in (-.3, 0, .3)]; protos.append(mb.obj('seg')); break
    for r in range(N):
        for k in range(6): segs.append((dup(protos[0]), r, k, (k + .5 * (r % 2)) * math.pi / 3, q.normal(size=3), q.uniform(0, 1)))
    hide(*protos); mb = MB(); mb.box((20, 0, -2.16), (190, 3.8, .62), M['slabc']); [mb.box((20, g * .72, -1.80), (190, .07, .15), M['rail']) for g in (-1, 1)]; [mb.box((20, g * 1.95, -1.84), (190, .08, .08), M['tun_led']) for g in (-1, 1)]; mb.obj('track'); tr = Train(4, .98); rg = empty(); area((-9, -13, 8), (0, 0, 0), (8, 6), 3200, (1., .62, .32), rg); area((6, 14, 6), (4, 0, 0), (10, 8), 3600, (.14, .42, 1.), rg); area((-14, 2, 13), (0, 0, 0), (10, 8), 1700, (.55, .75, 1.), rg); area((12, 0, -7), (2, 0, 0), (12, 5), 900, (.1, .4, 1.), rg)
    def f(t):
        u = ease(t, LEN['build']); drive('D1', .5 * t); v = 5.2; fr = 2 + v * t; mv = []
        for o, r, k, am, d, ph in segs:
            up = .5 + .5 * math.cos(am); xr = -24 + r * W_; go = (xr + 9 + up * 9 + ph * 1.5 - fr - 6) / -11.; w = min(max(go, 0), 1); e = 1 - (1 - w)**3; i = 1 - e; fl = 1. - sst(0., 1., w)
            rad = 13 * i + 3.5 * i * abs(d[0]); bob = .5 * fl * math.sin(1.3 * t + ph * 9); mv.append((o, (xr + 10 * i + d[1] * 3 * i, rad * math.sin(am + 1.1 * i), rad * math.cos(am + 1.1 * i) + bob), (-am - 1.4 * i * d[2], 1.5 * i * d[0], 1.2 * i * d[1])))
        x = fr - 3.5; return dict(cam=((fr + 27 - 5 * u, -25 + 5 * u, 11 - 6 * u), (fr - 5, 0, .2), 54), move=mv + [(tr.e, (x, 0, -1.72), (0, 0, 0)), (rg, (fr, 0, 0), (0, 0, 0))])
    return f, None, .8
# ------------------------------------------------------------------ the train charges down the blue tunnel at the lens
def rush():
    extra_mats(); world(flat=(.003, .007, .016), k=1.); tunnel(-260, 60, False, (0, 0, 0)); tr = Train(4, 1.); mb = MB(); [mb.tube([(x, 2.62 * math.cos(a), 2.62 * math.sin(a)) for a in np.linspace(-.62, math.pi + .62, 40)], .045, M['tun_led'], 6) for x in np.arange(-255, 60, 9.)]; mb.obj('hoops'); [area((x, 0, 2.35), (x, 0, -2), (8, 1.6), 95, (.04, .28, 1.)) for x in range(-180, 50, 14)]; rg = empty(); [area((.25, g * .68, 1.5), (14, g * .9, .1), (.3, .2), 45, (1., .9, .75), rg) for g in (-1, 1)]; mb = MB(); [mb.lathe((.0, g * .66, 1.42), (1, g * .66, 1.42), [(0, .17), (.10, .17), (.16, .02)], M['m_head'], 20) for g in (-1, 1)]; hl = mb.obj('lamps'); hl.parent = rg; area((7, 0, 3.6), (0, 0, 1.8), (2, 2), 70, (.6, .8, 1.), rg)
    def f(t):
        k = sst(-.3, 8.2, t); x = -150 + 16.5 * (t + .4); gap = 46 - 40.5 * k; cx = x + gap; sh = .012 * (1 + 2 * k)
        return dict(cam=((cx, -.95 + .5 * k + sh * math.sin(23 * t), -1.05 + .1 * k + sh * math.sin(29 * t)), (cx - 10, .1 - .2 * k, -.45 + 1.1 * k), 70), move=[(tr.e, (x, 0, -1.72), (0, 0, 0)), (rg, (x, 0, -1.72), (0, 0, 0))])
    return f, None, .25
# ------------------------------------------------------------------ what if the tunnel were glass
def glass():
    extra_mats(); world(flat=(.010, .12, .19), k=.9); sun(70, 62, 2.6, (.62, .95, 1.)); s = 1.; quad([(-400, 400, 0), (400, 400, 0), (400, -400, 0), (-400, -400, 0)], M['under']).visible_shadow = False; zt = -13.; gx, gy = np.meshgrid(np.linspace(-130, 170, 320), np.linspace(-60, 160, 260)); gz = -17.2 + 1.3 * fbm(gx / 12, gy / 12, 5, 3) + .05 * np.abs(gy); raw_mesh('bed', np.stack([gx, gy, gz], -1).reshape(-1, 3), grid_faces(260, 320), M['bed']); q = np.random.RandomState(3); mb = MB(); n = 48; A_ = np.linspace(0, 2 * math.pi, n)
    V = [(x, RO * math.cos(a), RO * math.sin(a)) for x in (-130, 170) for a in A_]; mb.add(V, [(j, j + 1, n + j + 1, n + j) for j in range(n - 1)], M['mglass'], True); mb.obj('tube').location = (0, 0, zt); mb = MB()
    for x in np.arange(-129, 170, 4.5): mb.tube([(x, 3.12 * math.cos(a), 3.12 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 49)], .10, M['chrome'], 6)
    for x in np.arange(-129, 170, 4.5): mb.tube([(x, 2.98 * math.cos(a), 2.98 * math.sin(a)) for a in np.linspace(-.3, math.pi + .3, 30)], .035, M['tun_led'], 5)
    mb.box((20, 0, -2.16), (300, 3.8, .5), M['slabc']); [mb.box((20, g * .72, -1.80), (300, .07, .15), M['rail']) for g in (-1, 1)]; [mb.box((20, g * 2.0, -1.84), (300, .08, .08), M['tun_led']) for g in (-1, 1)]; [mb.box((x, 0, -3.5), (1.2, 4.4, 2.2), M['bigcon']) for x in np.arange(-126, 170, 18)]; mb.obj('deck').location = (0, 0, zt); mb = MB()
    for i in range(300): x, y = q.uniform(-40, 110), q.uniform(-22, 60); r = abs(q.normal()) * .6 + .15; mb.lathe((x, y, -17.6), (x + .2, y, -17.4 + r), [(0, .02), (r * .4, r), (r, r * .9), (r * 1.5, .02)], M['cavem'], 8)
    mb.obj('stones'); tr = Train(4, 1.); rg = empty(); area((-6, -5.5, 2.5), (-9, 0, 2), (14, 3), 900, (.8, .95, 1.), rg); [area((x, 0, 2.6), (x, 0, -2), (10, 1.5), 160, (.3, .7, 1.)) for x in range(-20, 100, 16)]
    f0 = fishes(70, -30, 90, 12, 1.15)(0); f1 = fishes(70, -30, 90, 12, 1.15); D_ = [(q.uniform(-16, -4.6), q.uniform(-2, 1)) if i % 3 else (q.uniform(5, 26), q.uniform(-5, 2)) for i in range(70)]; [hide(o[0]) for o in f0]; B = boats([('b', 24, 10, .6, 2., .6), ('f', 52, 34, 2.4, 1.6, 1.), ('b', 6, -2, 2.2, 1.8, .5)])
    for i in range(9): x = -10 + 13 * i; y = (i % 3) * 9 - 4; uvq([(x - 16, y + 3, -19), (x + 2, y + 3, -19), (x + 14, y, -.1), (x + 2, y, -.1)], 'shaft')
    def f(t):
        u = ease(t, LEN['glass']); drive('T1', .5 * t); drive('T2', .35 * t); drive('T4', .10 * t); x = 6 + 7.5 * t
        mv = [(tr.e, (x, 0, zt - 1.72), (0, 0, 0)), (rg, (x, 0, zt - 1.72), (0, 0, 0))] + sail(B, t) + [(o, (p[0], D_[i][0], p[2] * 1.15 + D_[i][1] * .6 - 1.5), r) for i, (o, p, r) in enumerate(f1(t))]
        return dict(cam=((x + 13 - 9 * u, -15.5 + 3.5 * u, -15.2 + 1.6 * u), (x - 2.5 - 2 * u, .5, -10.2), 64), move=mv)
    return f, (9, 62, (.015, .20, .28), .96), .75
# ------------------------------------------------------------------ the whole river hangs in the air (river stays at z 0, the land sinks)
def lift():
    extra_mats(); world(rot=100, k=.95); sun(40, 14, 5.2); sun(-105, 26, 4.6, (1, .88, .74)); drive('HORIZ', .5); W = 40.; DEP = 12.; xs = np.linspace(-130, 130, 420); n = len(xs); quad([(-130, -W, 0), (130, -W, 0), (130, W, 0), (-130, W, 0)], M['river']); under = lambda x, y: -DEP - 1.6 * fbm(x / 9, y / 9, 4, 5)
    for sy in (-1, 1): z = under(xs, 0 * xs + sy * W); raw_mesh('wc', np.concatenate([np.stack([xs, 0 * xs + sy * W, 0 * xs], 1), np.stack([xs, 0 * xs + sy * W, z], 1)]), [(i, i + n, i + n + 1, i + 1)[::-sy] for i in range(n - 1)], M['wcut'], False)
    ys = np.linspace(-W, W, 130)
    for sx in (-1, 1): z = under(0 * ys + sx * 130, ys); raw_mesh('wc', np.concatenate([np.stack([0 * ys + sx * 130, ys, 0 * ys], 1), np.stack([0 * ys + sx * 130, ys, z], 1)]), [(i, i + 130, i + 131, i + 1)[::sx] for i in range(129)], M['wcut'], False)
    gx, gy = np.meshgrid(xs, ys); raw_mesh('belly', np.stack([gx, gy, under(gx, gy)], -1).reshape(-1, 3), grid_faces(130, n)[:, ::-1], M['wcut']); land = empty('land'); q = np.random.RandomState(4)
    def L_(o): o.parent = land; return o
    gx, gy = np.meshgrid(np.linspace(-420, 420, 420), np.linspace(-62, 900, 420)); d = np.abs(gy); gz = -DEP - 3 + .9 * fbm(gx / 7, gy / 7, 5, 3) + 17. * np.clip((gy - W - 4) / 14, 0, 1)**1.5; L_(raw_mesh('bed', np.stack([gx, gy, gz], -1).reshape(-1, 3), grid_faces(420, 420), M['bed'])); s = 2.5; zt = -DEP + .6; L_(tunnel(-420 / s, 420 / s, False, (0, 0, zt), s, arc=.62, mat='mglass')); tr = Train(5, s); tr.e.parent = land; mb = MB()
    for i in range(220): x, y = q.uniform(-60, 60), q.choice([-1, 1]) * q.uniform(7, 30); r = abs(q.normal()) * .7 + .2; mb.lathe((x, y, -DEP - 3.5), (x + .2, y, -DEP - 3 + r), [(0, .02), (r * .3, r), (r * .8, r * .95), (r * 1.3, .02)], M['cavem'], 7, smooth=False)
    L_(mb.obj('stones')); B_ = [house(i) for i in range(12)]
    for r in range(8):
        for x in np.arange(-300, 300, 23.): o = dup(B_[q.randint(12)][0], (x + q.uniform(-3, 3), 78 + r * 27, 2), q.randint(4) * math.pi / 2, q.uniform(.9, 1.2)); o.scale.z = o.scale.x * q.uniform(.9, 1.7); o.parent = land
    hide(*[b for b, _ in B_]); T = trees(); [L_(dup(T[q.randint(len(T))], (x, 62 + q.uniform(-2, 2), 2), q.uniform(0, 6), q.uniform(.8, 1.2))) for x in np.arange(-200, 200, 9.)]; hide(*T); pu = []
    for sy in (-1, 1): 
        for a in np.arange(-130, 130, 52): pu.append(uvq([(a, sy * (W + .4), -1.), (a + 26, sy * (W + .4), -1.), (a + 26, sy * (W + .2), 0.), (a, sy * (W + .2), 0.)], 'fall'))
    ms = [card((q.uniform(-60, 60), q.uniform(-W - 3, -W + 6), 0), q.uniform(14, 24), (0, -150, 20)) for i in range(14)]; my = [(o.location.x, o.location.y) for o in ms]; B = boats([('b', -12, -24, .3, 1.6, .5), ('f', 16, 2, .2, 1.3, .8), ('b', 24, -30, 2.8, 1.6, .4)]); F = fishes(22, -45, 45, 6, 1.5); G = birds(12, (10, -30, 8), (30, 14, 6)); [L_(area((x, 0, zt + 8), (x, 0, zt), (18, 4), 1900, (.16, .46, 1.))) for x in range(-60, 61, 20)]; L_(area((0, -50, 20), (0, 20, -14), (150, 30), 60000, (1., .80, .58)))
    def f(t):
        u = ease(t, LEN['lift']); flow(t); drive('FALL', 8. * t); drive('D1', .9 * t); h = 5 + 31 * sst(-.6, 5.2, t); zl = -h; fl = zl - DEP - 2.5
        mv = [(land, (0, 0, zl), (0, 0, 0)), (tr.e, (-22 + 9 * t, 0, zt - 1.74 * s), (0, 0, 0))] + sail(B, t) + [(o, (p[0], -W - .5, p[2]), r) for o, p, r in F(t)] + [(o, (0, 0, 0), (0, 0, 0), (1, 1, -fl)) for o in pu] + [(o, (x, y, fl + 2), tuple(o.rotation_euler)) for o, (x, y) in zip(ms, my)] + G(t, (3, .5, .1))
        return dict(cam=((-34 + 26 * u, -142 - 4 * u, 26 - 12 * u), (0, 0, -6 - .50 * h), 52), move=mv)
    return f, GOLD, .6
ALL = dict(split=split, island=island, drop=drop, burst=burst, build=build, rush=rush, glass=glass, lift=lift, close=close)
