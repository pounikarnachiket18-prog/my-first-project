"""The nine shots. Each builder returns fn(t) -> dict(cam=(pos, target, vertical fov), ...) plus things to move; t runs -X/2 .. length + X/2."""
from parts import *
from timeline import LEN
LEN = {**dict(hook=6., city=8., section=8., tbm=8., rings=8., track=8., inside=7., station=8., end=9.), **LEN}
sc = bpy.context.scene
def ease(t, d): u = min(max((t + .4) / (d + .8), 0), 1); return u * .55 + .45 * u * u * (3 - 2 * u)      # never quite stops, so dissolves stay alive
def mix(a, b, u): return tuple(np.array(a, float) * (1 - u) + np.array(b, float) * u)
def world(hdr='qwantani_sunset_puresky', rot=0., k=1., tint=(1, 1, 1), flat=None):
    w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); n = t.nodes.new; L = t.links.new; bg = n('ShaderNodeBackground'); o = n('ShaderNodeOutputWorld'); L(bg.outputs[0], o.inputs[0]); bg.inputs[1].default_value = k
    if flat: bg.inputs[0].default_value = (*flat, 1); return
    # real cloud sky, graded to golden hour: amber at the horizon, dusty blue overhead
    tc = n('ShaderNodeTexCoord'); mp = n('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot)); im = n('ShaderNodeTexEnvironment'); im.image = D.images.load(f'{A}/hdr/kloofendal_48d_partly_cloudy_puresky.exr'); xyz = n('ShaderNodeSeparateXYZ'); ra = n('ShaderNodeValToRGB'); e = ra.color_ramp.elements; e[0].position = 0; e[0].color = (1.0, .50, .20, 1); e[1].position = .62; e[1].color = (.52, .50, .55, 1); q = e.new(.12); q.color = (1.0, .60, .32, 1); q = e.new(.30); q.color = (.80, .62, .50, 1)
    mu = n('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; cl = n('ShaderNodeMix'); cl.data_type = 'RGBA'; cl.blend_type = 'DARKEN'; cl.inputs[0].default_value = 1; cl.inputs[7].default_value = (1.6, 1.6, 1.6, 1)
    L(tc.outputs['Generated'], mp.inputs[0]); L(mp.outputs[0], im.inputs[0]); L(im.outputs[0], cl.inputs[6]); L(cl.outputs[2], mu.inputs[6]); L(tc.outputs['Generated'], xyz.inputs[0]); L(xyz.outputs[2], ra.inputs[0]); L(ra.outputs[0], mu.inputs[7]); L(mu.outputs[2], bg.inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 512
def sun(az, el, k=4., col=(1, .70, .42), ang=1.2):
    l = D.lights.new('sun', 'SUN'); l.energy = k; l.color = col; l.angle = math.radians(ang); o = link(D.objects.new('sun', l)); a, e = math.radians(az), math.radians(el); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
def area(p, tgt, size, k, col=(1, 1, 1), par=None):
    l = D.lights.new('a', 'AREA'); l.energy = k; l.color = col; l.shape = 'RECTANGLE'; l.size, l.size_y = size; o = link(D.objects.new('a', l)); o.location = p; o.rotation_euler = (Vector(tgt) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.visible_glossy = False; o.parent = par; return o
def quad(P, mat): return raw_mesh('q', P, [(0, 1, 2, 3)], mat, False)
def flow(t): drive('T1', .25 * t); drive('T2', -.9 * t); drive('T3', .22 * t); drive('T4', .16 * t); drive('T5', .12 * t); drive('T6', -.10 * t)
def scatter(src, P, seed=1, lo=.8, hi=1.25):
    q = np.random.RandomState(seed); P = np.asarray(P, float); k = q.randint(len(src), size=len(P))
    for i, o in enumerate(src):
        m = k == i
        if m.any(): r = np.zeros((m.sum(), 3)); r[:, 2] = q.uniform(0, 6.28, m.sum()); instancer(f'sc{seed}_{i}', o, P[m], r, q.uniform(lo, hi, m.sum()))
    hide(*src)
def banks(ys=(-900, 2600), sides=(-1, 1), clear=None, n_=14):
    """ground, river wall, ghat steps, trees and house blocks on both banks (river is |x| < 260)"""
    T = trees(); B = [house(i) for i in range(n_)]; q = np.random.RandomState(11); tp = []
    for s in sides:
        quad([(s * 272, ys[0], 6), (s * 6000, ys[0], 6), (s * 6000, 9000, 6), (s * 272, 9000, 6)][::s], M['ground']); mb = MB()
        for i in range(12): mb.box((s * (260 + i * 1.0 + 3), (ys[0] + ys[1]) / 2, i * .5 - 1.7), (7, ys[1] - ys[0], 4.), M['paving'])
        mb.box((s * 281, (ys[0] + ys[1]) / 2, 6.0), (16, ys[1] - ys[0], .24), M['paving']); mb.box((s * 298, (ys[0] + ys[1]) / 2, 6.02), (13, ys[1] - ys[0], .1), M['asphalt']); mb.obj('wall')
        for y in np.arange(ys[0], ys[1], 11.): 
            for x in (286, 309):
                if q.rand() < .8 and not (clear and clear(s * x, y)): tp.append((s * (x + q.uniform(-1.5, 1.5)), y + q.uniform(-3, 3), 6))
        x = 326.
        while x < 1500:
            dx = 23 if x < 800 else 30; y = ys[0]
            while y < ys[1]:
                y += q.uniform(17, 25); k = q.randint(len(B))
                if clear and clear(s * x, y): continue
                if q.rand() < .11: [tp.append((s * x + q.uniform(-9, 9), y + q.uniform(-9, 9), 6)) for _ in range(3)]; continue
                o = dup(B[k][0], (s * x + q.uniform(-3, 3), y, 6), q.randint(4) * math.pi / 2, min(1.15, 21. / B[k][1]) * q.uniform(.9, 1.12)); o.scale.z = o.scale.x * q.uniform(.85, 1.25)
            x += dx
    hide(*[b for b, _ in B]); scatter(T, tp, 3, .75, 1.25)
def station_house(x, y, rz=0.):
    """the red-brick river front of Howrah station, seen from far away"""
    mb = MB(); mb.box((0, 0, 9), (22, 190, 18), M['brick'])
    for k in range(-5, 6): h = 34 if k % 2 == 0 and abs(k) < 5 else 20; mb.box((-12, k * 18., h / 2), (9, 9, h), M['brick']); mb.box((-12, k * 18., h), (10, 10, 1), M['trim']); mb.cyl((-12, k * 18., h), (-12, k * 18., h + 6), 4.5, M['brick'], 4, .2)
    for y_ in np.arange(-90, 91, 6): [mb.box((-11.2, y_, z), (.5, 2.6, 3.6), M['trim']) for z in (4, 11)]
    o = mb.obj('hwh'); o.location = (x, y, 6); o.rotation_euler.z = rz
def boats(P):
    b = kit.boat(); f = ferry(); out = []
    for kind, x, y, a, s, v in P:
        o = (kit.place(b, (x, y, 0), a, 0, s)[0] if kind == 'b' else dup(f, (x, y, 0), a, s)); out.append((o, np.array((x, y, 0.)), np.array((math.cos(a) * v, math.sin(a) * v, 0)), o.rotation_euler.copy(), x + y))
    hide(f); return out
def sail(B, t): return [(o, tuple(p + v * t + np.array((0, 0, .10 * math.sin(1.1 * t + h)))), (.035 * math.sin(.9 * t + h), .02 * math.sin(1.2 * t + h), r.z)) for o, p, v, r, h in B]
def birds(n, c, sp, seed=2):
    V = []; F = []; mb = MB()
    for s in (-1, 1): mb.add([(.14, 0, 0), (-.14, 0, 0), (-.05, s * .55, .22), (.10, s * .55, .22), (-.16, s * 1.05, .10)], [(0, 1, 2, 3), (3, 2, 4)], M['m_black'])
    mb.tube([(-.35, 0, 0), (0, 0, 0), (.3, 0, .02)], [.03, .08, .03], M['m_black'], 5); b = mb.obj('bird'); q = np.random.RandomState(seed); O = [(dup(b), np.array(c) + q.normal(size=3) * sp, q.uniform(0, 6)) for _ in range(n)]; hide(b)
    return lambda t, v: [(o, tuple(p + np.array(v) * t), (.5 * math.sin(5 * t + h), 0, math.atan2(v[1], v[0]))) for o, p, h in O]
# ------------------------------------------------------------------ the river in section, cut along the tunnel (y = 0 plane, far half kept)
def long_section(zt, s, x0=-170, x1=260, fish_=True):
    """tunnel along +x at depth zt, train scale s"""
    quad([(-260, 0, 0), (260, 0, 0), (260, 3200, 0), (-260, 3200, 0)], M['river']); xs = np.linspace(-260, 260, 260); from common import fbm
    bed = -11.5 + 1.1 * fbm(xs / 30, xs * 0, 3, 5) + 9. * np.clip((np.abs(xs) - 215) / 45, 0, 1)**1.5; n = len(xs); V = np.concatenate([np.stack([xs, 0 * xs, 0 * xs], 1), np.stack([xs, 0 * xs, bed], 1)]); raw_mesh('wcut', V, [(i, i + n, i + n + 1, i + 1) for i in range(n - 1)], M['wcut'], False); drive('HORIZ', 0.)
    R = RO * s; q = np.random.RandomState(4)
    def face(top, bot, m=26):
        Z = [top + (bot - top) * i / m for i in range(m + 1)]; V = []; F = []
        for i, z in enumerate(Z): V.append(np.stack([xs, -(.55 * np.abs(fbm(xs / 3.2, z / 2.4 + 0 * xs, 4, 9)) * (0 < i < m)), z], 1) if np.ndim(z) else np.stack([xs, -(.55 * np.abs(fbm(xs / 3.2, z / 2.4 + 0 * xs, 4, 9)) * (0 < i < m)), z + 0 * xs], 1))
        raw_mesh('soil', np.concatenate(V), grid_faces(m + 1, n)[:, ::-1], M['soil'])
    face(bed, np.full(n, zt + R), 16); face(np.full(n, zt - R), np.full(n, -95.), 40); tunnel(x0 / s, x1 / s, True, (0, 0, zt), s)
    mb = MB()
    for i in range(240): x = q.uniform(-200, 200); r = q.uniform(.12, .55); z = np.interp(x, xs, bed); mb.lathe((x, -.05, z - r * .3), (x + q.uniform(-.1, .1), -.05, z + r), [(0, .02), (r * .3, r * .9), (r * .7, r), (r * 1.2, r * .5), (r * 1.3, .02)], M[['slabc', 'roofc', 'truss'][q.randint(3)]], 8)
    mb.obj('stones'); return lambda x: float(np.interp(x, xs, bed))
def fishes(n, x0, x1, seed=6, k=1.):
    mb = MB(); L = np.linspace(0, 1, 9); mb.tube([(.55 - 1.1 * u, 0, 0) for u in L], [max(.02, .17 * math.sin(math.pi * u**.75)) for u in L], M['m_fish'], 8); mb.add([(-.5, 0, 0), (-.85, 0, .22), (-.72, 0, 0), (-.85, 0, -.22)], [(0, 1, 2, 3)], M['m_fish']); mb.add([(.1, 0, .14), (-.2, 0, .14), (-.15, 0, .30)], [(0, 1, 2)], M['m_fish']); o = mb.obj('fish'); q = np.random.RandomState(seed); out = []
    for i in range(n): d = q.choice([-1, 1]); c = dup(o, (0, 0, 0), 0, k * q.uniform(.6, 1.25)); out.append((c, q.uniform(x0, x1), q.uniform(-9.5, -2.5), d * q.uniform(.5, 1.1), q.uniform(0, 6)))
    hide(o); return lambda t: [(c, (x + v * t, -.55, z + .15 * math.sin(.8 * t + h)), (0, 0, (0 if v > 0 else math.pi) + .18 * math.sin(6 * t + h))) for c, x, z, v, h in out]
def hook():
    world(rot=160, k=.85); sun(62, 13, 5.); sun(-75, 35, 2.6, (1, .9, .78)); s = 1.9; zt = -24.; long_section(zt, s); banks((250, 2400), n_=8); b = bridge(); b.location = (0, 760, 0); tr = Train(4, s); rz = zt - 1.74 * s; B = boats([('b', -9, 9, .25, 1.35, .5), ('b', 13, 42, 2.9, 1.2, .4), ('f', -38, 150, .15, 1.2, 1.2), ('f', 60, 330, 3.0, 1.2, 1.), ('b', 26, 95, .5, 1.2, .3)]); F = fishes(14, -40, 40); G = birds(9, (-20, 240, 46), (26, 30, 7)); hz = (900, 5200, (.86, .50, .27), .62)
    for x in range(-45, 46, 15): area((x, 1.1 * s, zt + 2.3 * s), (x, .3, zt - 3), (13, .5), 260, (.16, .46, 1.))
    def f(t):
        u = ease(t, LEN['hook']); flow(t); return dict(cam=((-5 + 6 * u, -88 + 15 * u, 13 - 3 * u), (1 * u, 0, -12.5 - 1.5 * u), 54), move=[(tr.e, (6 + 3.0 * t, 0, rz), (0, 0, 0))] + sail(B, t) + F(t) + G(t, (2.2, -1, .1)), anchors={})
    return f, hz, .6
def track():
    world(rot=160, k=.6); sun(-60, 42, 2.8, (1, .88, .72)); sun(62, 11, 2.4); s = 1.3; zt = -20.; bed = long_section(zt, s, -200, 260); tr = Train(5, s); rz = zt - 1.74 * s; F = fishes(40, -60, 110, 8, 1.2); rig = link(D.objects.new('rig', None))
    B = boats([('f', 20, 16, .05, 1.0, 1.5), ('b', -25, 10, .3, 1.3, .4), ('b', 62, 9, 3., 1.3, .4)])
    for x in range(-36, 25, 12): area((x, 1.2 * s, 2.3 * s), (x, .2, -3), (10, .5), 260, (.14, .44, 1.), rig)
    area((8, -9, 2), (-6, 0, 0), (8, 4), 420, (1., .86, .68), rig)
    def f(t):
        u = ease(t, LEN['track']); v = 11.; x = -44 + v * t; flow(t); cx = x + 9 - 12 * u
        return dict(cam=((cx - 2, -28 - 2. * u, zt + 1 + 3 * u), (cx - 9 + 2 * u, 0, zt + 4.4), 60), move=[(tr.e, (x, 0, rz), (0, 0, 0)), (rig, (x - 4, 0, zt), (0, 0, 0))] + F(t) + sail(B, t))
    return f, (900, 5200, (.86, .50, .27), .62), .7
def city():
    world(rot=150, k=.9); sun(222, 17, 5.2); ex, ey = 330., 470.; quad([(-262, -1500, 0), (262, -1500, 0), (262, 9000, 0), (-262, 9000, 0)], M['river']); banks((-250, 2600), clear=lambda x, y: x > 0 and ((x < 372 and 405 < y < 530) or (x < 420 and 690 < y < 830)) or (x < 0 and abs(x) < 400 and 640 < y < 880)); b = bridge(); b.location = (0, 760, 0); station_house(-345, 800 - 130)
    B = boats([('f', -60, 600, 1.3, 1.1, 1.5), ('f', 130, 430, 1.8, 1.1, 1.5), ('b', 190, 520, 1.2, 1.3, .5), ('b', 215, 460, 2., 1.3, .4), ('f', 20, 1000, .6, 1.1, 1.), ('b', 60, 330, 1., 1.3, .4), ('b', 170, 620, 2.4, 1.3, .4)]); G = birds(16, (190, 560, 60), (40, 50, 12)); z = 6.15; mb = MB()
    # metro entrance: glass canopy over the stair, blue portal
    mb.box((ex, ey, z), (64, 110, .3), M['tile'])
    for sx in (-1, 1): mb.box((ex + sx * 4.6, ey + 3, z + 1.0), (.35, 16, 1.7), M['granite']); mb.box((ex + sx * 4.6, ey + 3, z + 2.9), (.06, 15.6, 2.1), M['mglass']); [mb.box((ex + sx * 4.6, ey - 5 + i * 3.2, z + 2.5), (.22, .22, 4.8), M['m_white']) for i in range(6)]
    for i in range(18): a0, a1 = [math.pi * (k / 18) for k in (i, i + 1)]; mb.add([(ex - 5.2 * math.cos(a0), y, z + 4.9 + 1.5 * math.sin(a0)) for y in (ey - 6.5, ey + 11.5)] + [(ex - 5.2 * math.cos(a1), y, z + 4.9 + 1.5 * math.sin(a1)) for y in (ey + 11.5, ey - 6.5)], [(0, 1, 2, 3)], M['m_white' if i % 6 == 0 else 'mglass'], True)
    mb.box((ex, ey - 6.3, z + 5.0), (10.4, .5, 1.5), M['m_blue']); mb.box((ex, ey + 2, z + .06), (8.4, 15, .2), M['m_black']); [mb.box((ex, ey - 5.5 + i * .55, z + .35 - i * .14), (8.2, .55, .1), M['granite']) for i in range(6)]; [mb.box((ex, ey - 4 + i * 3, z + 4.75), (8, .15, .08), M['m_led']) for i in range(5)]
    mb.box((ex - 7.6, ey - 7, z + 3.6), (.3, .3, 7), M['m_white']); mb.box((ex - 7.6, ey - 7, z + 7.2), (2.9, .5, 2.9), M['m_blue']); mb.obj('entrance'); sign(['मेट्रो  METRO'], (ex, ey - 6.57, z + 5.0), (1, 0, 0), 9.6, 1.25, glow=1.); sign(['M'], (ex - 7.6, ey - 7.27, z + 7.2), (1, 0, 0), 2.7, 2.7, glow=1.2, size=800)
    q = np.random.RandomState(7); V = riders(12); cr = []
    for i in range(34): x, y = ex + q.uniform(-22, 20), ey + q.uniform(-34, -4); d = q.choice([1.3, -1.8]) + q.uniform(-.3, .3); o = dup(V[i % 12][0], (x, y, z + .15), d); cr.append((o, np.array((x, y, z + .15)), np.array((math.cos(d), math.sin(d), 0)) * .8, d, q.uniform(0, 6)))
    tx = taxi(); tax = [dup(tx, (298 + (3 if i % 2 else -3), 300 + 24 * i, 6.1), math.pi / 2 if i % 2 else -math.pi / 2) for i in range(16)]; hide(tx); T = trees(); scatter(T, [(ex + sx * 27, ey + y, 6.2) for sx in (-1, 1) for y in range(-50, 50, 13)] + [(ex + x, ey + 42, 6.2) for x in range(-20, 22, 9)], 8, .55, .8)
    def f(t):
        u = ease(t, LEN['city']); flow(t); w = u * u * (3 - 2 * u); p = mix((238, 90, 128), (ex - 8.5, ey - 34, 9.6), w**.9); p = (p[0], p[1], 9.6 + 120 * (1 - w)**1.5); tg = mix((150, 760, 30), (ex - 1.6, ey + 12, 14.), w**1.1)
        return dict(cam=(p, tg, 54), move=sail(B, t) + G(t, (-3, 2, .2)) + [(o, tuple(p_ + v * t + np.array((0, 0, .03 * abs(math.sin(5 * t + h))))), (0, 0, d)) for o, p_, v, d, h in cr] + [(o, (o.location.x, 300 + 24 * i + (3.5 if i % 2 else -3.5) * t, 6.1), (0, 0, o.rotation_euler.z)) for i, o in enumerate(tax)])
    return f, (300, 1700, (1., .56, .27), .50), .6
def section():
    """cut across the tunnels (x = 0 plane, far side kept); twin bores stick out of the soil towards us"""
    world(rot=70, k=.9); sun(25, 13, 5.); sun(205, 42, 3.4, (1, .9, .78)); zt = -28.; s = 1.5; W = 420.; quad([(0, -900, 0), (520, -900, 0), (520, 900, 0), (0, 900, 0)], M['river']); drive('HORIZ', 1.); from common import fbm
    ys = np.linspace(-W, W, 420); n = len(ys); bed = -11.5 + 1.3 * fbm(ys / 26, ys * 0, 3, 5); raw_mesh('wcut', np.concatenate([np.stack([0 * ys, ys, 0 * ys], 1), np.stack([0 * ys, ys, bed], 1)]), [(i, i + 1, i + n + 1, i + n) for i in range(n - 1)], M['wcut'], False); C = (-8.4, 8.4); R = RO * s + .05
    V = []; m = 150; Z = np.linspace(0, 1, m + 1)**1.25
    for i, k in enumerate(Z): z = bed * (1 - k) - 130 * k; V.append(np.stack([-(.8 * np.abs(fbm(ys / 3.4, z / 2.6, 4, 9))) * (i > 0), ys, z], 1))
    V = np.concatenate(V)
    F = grid_faces(m + 1, n); cen = V[F].mean(1); keep = np.ones(len(F), bool)
    for c in C: keep &= np.hypot(cen[:, 1] - c, cen[:, 2] - zt) > R - 1.2
    raw_mesh('soil', V, F[keep][:, ::-1], M['soil'])
    for c in C: tunnel(-16 if c < 0 else -9.5, 90, False, (0, c, zt), s, led='tun_led')
    far = [house(i) for i in range(9)]; q = np.random.RandomState(5); quad([(520, -900, 5), (1900, -900, 5), (1900, 900, 5), (520, 900, 5)][::1], M['ground']); mb = MB(); [mb.box((523 + i, 0, i * .5 - 1.7), (7, 1800, 4), M['paving']) for i in range(12)]; mb.obj('wall')
    for r in range(9):
        for y in np.arange(-620, 620, 23): b, w = far[q.randint(9)]; o = dup(b, (560 + r * 27, y + q.uniform(-4, 4), 5), q.randint(4) * math.pi / 2, q.uniform(.9, 1.3)); o.scale.z = o.scale.x * q.uniform(.9, 1.5)
    hide(*[b for b, _ in far]); scatter(trees(), [(541 + q.uniform(-3, 3), y, 5) for y in range(-620, 620, 10)], 4)
    tr = Train(3, s); tr.e.rotation_euler.z = math.pi; B = boats([('b', 22, -10, .4, 1.35, .4), ('f', 120, 26, 1.7, 1.2, 1.), ('b', 60, 20, 2., 1.3, .3), ('f', 300, -60, 1.5, 1.2, 1.)]); mb = MB()
    for x in np.arange(6, 516, 12): mb.box((x, 0, .35), (7, 1.0 + x / 260, .25), M['yellow_l'])
    yl = 19.5; mb.box((-1.6, yl, zt / 2), (.22, .30, -zt), M['yellow_l']); [mb.box((-1.6, yl, z), (.22, 3, .30), M['yellow_l']) for z in (-.15, zt)]
    for z, g in ((-.3, -1), (zt + .1, 1)): mb.add([(-1.6, yl - .9, z + g * 1.9), (-1.6, yl + .9, z + g * 1.9), (-1.6, yl, z)], [(0, 1, 2)], M['yellow_l'])
    mb.obj('dims')
    fs = fishes(12, -30, 30, 9, 1.3)
    for c in C: [area((x, c, zt + 2.3 * s), (x, c, zt - 3), (1.2, 2.5), 500, (.14, .44, 1.)) for x in (-6 if c > 0 else -12, 2, 14, 30)]; area((-26, c * .6, zt + 9), (-6, c, zt), (5, 5), 900, (1., .85, .65))
    def f(t):
        u = ease(t, LEN['section']); flow(t); a = math.radians(-17 + 30 * u); r = 92 - 7 * u; return dict(cam=((-r * math.cos(a), r * math.sin(a), 5 - 4 * u), (0, 1.5, -15.5), 53), move=[(tr.e, (4 - 3.5 * t, -8.4, zt - 1.74 * s), (0, 0, math.pi))] + sail(B, t) + [(o, (-.55, p[0], p[2]), (0, 0, r_[2] + math.pi / 2)) for o, p, r_ in fs(t)], anchors=dict(len=(330, 0, 3), dep=(-1.6, yl, zt / 2)))
    return f, (1100, 5200, (.86, .50, .27), .62), .6
# ------------------------------------------------------------------ boring machines breaking through
def cave(w=46, h=34, d=60):
    from common import fbm; n, m = 220, 150
    def g(P, nrm, amp, seed):
        a, b = P; k = fbm(a / 5, b / 5, 5, seed) * amp + fbm(a / 1.3, b / 1.3, 3, seed + 3) * amp * .22; return k
    y, z = np.meshgrid(np.linspace(-w, w, n), np.linspace(-1, h, m)); raw_mesh('wall', np.stack([.6 - 1.6 * g((y, z), 0, 1., 3) + .0 * y, y, z], -1).reshape(-1, 3), grid_faces(m, n)[:, ::-1], M['cavem']); x, y = np.meshgrid(np.linspace(-d, 4, n), np.linspace(-w, w, m)); raw_mesh('floor', np.stack([x, y, .35 * g((x, y), 0, 1., 8)], -1).reshape(-1, 3), grid_faces(m, n), M['cavem']); raw_mesh('roof', np.stack([x, y, h - 9 + 2 * g((x, y), 0, 1., 12)], -1).reshape(-1, 3), grid_faces(m, n)[:, ::-1], M['cavem'])
def sparks(c, R, n=150, seed=1):
    """short glowing streaks thrown off the rim; positions are a function of time only"""
    mb = MB(); mb.tube([(-.5, 0, 0), (0, 0, 0), (.5, 0, 0)], [.004, .016, .004], M['spark'], 4); o = mb.obj('spark'); q = np.random.RandomState(seed); S = [(dup(o), q.uniform(0, 6.28), q.uniform(.5, 1.1), q.rand(), q.normal(size=3), q.uniform(3.5, 7)) for _ in range(n)]; hide(o)
    def f(t, pos):
        out = []
        for o_, a, life, ph, d, sp in S:
            k = math.floor(t / life + ph); age = (t / life + ph - k) * life; a2 = -2.35 + .5 * math.sin(k * 12.9 + a * 7) if (k + int(a * 10)) % 3 else -.8 + .5 * math.sin(k * 3.1 + a); p0 = np.array(pos) + [-.15, R * math.cos(a2), R * math.sin(a2)]; tan = np.array([0, -math.sin(a2), math.cos(a2)]); v = tan * -sp + np.array([-2.6, 0, 1.6]) + d * 1.1; p = p0 + v * age + np.array([0, 0, -4.9]) * age**2; vv = v + np.array([0, 0, -9.8]) * age; s = .30 * max(0., 1 - age / life)**.5
            if p[2] < .05: s = 0.
            out.append((o_, tuple(p), tuple(Vector(vv).to_track_quat('X', 'Z').to_euler()), (max(s, 1e-4),) * 3))
        return out
    return f
def dusts(P):
    for p, sz in P: V = np.array([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], float) * sz / 2; o = raw_mesh('dust', V, [(0, 1, 2, 3)], M['dust'], False); o.location = p; o.rotation_euler.z = math.radians(-90); o.visible_shadow = False; o.visible_diffuse = o.visible_glossy = False
def tbm_():
    world(flat=(.010, .012, .018), k=1.); cave(); mA, mB_ = tbm('tbm_a'), tbm('tbm_b'); R = 3.45; q = np.random.RandomState(6); PA, PB = np.array((-3.2, 2.4, 3.55)), np.array((-.6, -5.3, 3.55)); boul = []
    for o in mA + mB_: pass
    mb = MB()
    for i in range(420):
        c = PA if q.rand() < .6 else PB; x, y = c[0] - abs(q.normal()) * 3.4 + .4, c[1] + q.normal() * 4.2; r = abs(q.normal()) * .17 + .05; mb.lathe((x, y, -.05), (x + q.uniform(-.3, .3) * r, y, r * 2), [(0, .02), (r * .4, r), (r * 1.1, r * .9), (r * 1.6, .02)], M['cavem'], 6, smooth=False)
    mb.obj('rubble'); S1, S2 = sparks(PA, 3.4, 170, 1), sparks(PB, 3.4, 110, 2); sA = sign(['प्रेरणा  PRERNA'], (-1.6, 2.4, 8.35), (0, -1, 0), 4.6, .95, (160, 42, 6), glow=1.5); sB = sign(['रचना  RACHNA'], (-1.6, -5.3, 8.35), (0, -1, 0), 4.6, .95, (8, 52, 130), glow=1.5)
    mb = MB(); [mb.tube([(-1.8, y, 10.4 + .1 * math.sin(y)) for y in np.linspace(-22, 22, 30)], .04, M['cable'], 5)]; [mb.lathe((-1.8, y, 10.0), (-1.8, y, 10.4), [(0, .05), (.1, .16), (.25, .16), (.38, .05)], M['m_led'], 10) for y in np.arange(-20, 21, 4)]
    for y in (-13, 9.5): mb.box((-9, y, 2.0), (.12, .12, 4), M['cab_y']); mb.box((-9, y, 4.1), (.35, 1.4, .7), M['m_led'])
    mb.obj('lamps'); W = [kit.worker(i, a)[0] for i, a in enumerate((.3, 1., 0.))]; [dup(W[i], p, a) for i, p, a in ((0, (-9.5, -4.6, .05), .2), (1, (-9.9, -5.5, .05), .5), (2, (-6.2, 6.6, .05), -.4))]; area((-16, 9, 8), (-3, 2, 3.5), (3, 2), 3000, (1., .74, .46)); area((-16, -12, 9), (0, -5, 4), (3, 2), 2800, (1., .80, .55)); area((-13, -2.3, 15), (-2, -2, 3), (6, 10), 1100, (.45, .68, 1.)); area((-10, 0, .5), (-3, 1, 3), (2, 6), 260, (1, .5, .2))
    dusts([((-5.2, 1, 3.2), 17), ((-3.6, -7, 3.6), 16), ((-13, -2, 1.9), 22)])
    def f(t):
        u = ease(t, LEN['tbm']); drive('D1', .25 * t); drive('D2', -.35 * t); drive('D3', -.28 * t); a = PA + [-.10 * t, 0, 0]; b = PB + [-.09 * t, 0, 0]
        return dict(cam=((-25.5 + 3.6 * u, 3.4 - 3.6 * u, 1.15 + .25 * u), (-1.5, -1.45, 5.0), 56), move=[(mA[0], tuple(a), (.62 * t, 0, 0)), (mA[1], tuple(a), (0, 0, 0)), (mB_[0], tuple(b), (-.55 * t, 0, 0)), (mB_[1], tuple(b), (0, 0, 0))] + S1(t, a) + S2(t, b))
    return f, None, .55
# ------------------------------------------------------------------ concrete rings closing behind the machine
def rings():
    world(flat=(.012, .016, .024), k=1.); tunnel(-60, 0, False, (0, 0, 0)); n = 5; segs = []; W_ = 1.5; mb = MB()
    for r in range(n):
        for k in range(6):
            mb = MB(); a0 = k * math.pi / 3 + (r % 2) * math.pi / 6 + .012; a1 = a0 + math.pi / 3 - .024; A_ = np.linspace(a0, a1, 14); V = []
            for x in (.012, W_ - .012):
                for rr in (RI, RO): V += [(x, rr * math.sin(a), rr * math.cos(a)) for a in A_]
            m = 14; F1 = [(j, j + 1, 2 * m + j + 1, 2 * m + j) for j in range(m - 1)]; F2 = [(m + j + 1, m + j, 3 * m + j, 3 * m + j + 1) for j in range(m - 1)]; E = [(j + 1, j, m + j, m + j + 1) for j in range(m - 1)] + [(2 * m + j, 2 * m + j + 1, 3 * m + j + 1, 3 * m + j) for j in range(m - 1)] + [(0, 2 * m, 3 * m, m), (m - 1, 2 * m - 1, 4 * m - 1, 3 * m - 1)]
            mb.add(V, F1, M['lining'], True); mb.add(V, F2, M['lincut'], True); mb.add(V, E, M['lincut']); am = (a0 + a1) / 2
            g = [(W_ * .5 + .68, (RI + .14) * math.sin(a), (RI + .14) * math.cos(a)) for a in A_]; mb.tube(g, .025, M['m_black'], 5); o = mb.obj('seg'); segs.append((o, r, k, am))
    # the back of the machine with its erector arm, glowing ahead
    mb = MB(); X = n * W_ + 2.2; mb.lathe((n * W_ - 7.2, 0, 0), (100, 0, 0), [(0, RO + .10), (22, RO + .10)], M['tbm'], 64, False); mb.lathe((X, 0, 0), (X + 1, 0, 0), [(0, .9), (0, RO + .1)], M['tbm_a'], 64, False); mb.cyl((X + .6, 0, 0), (X + .7, 0, 0), 1, M['m_under'], 32)
    for k in range(18): a = k * math.pi / 9; y, z = 2.94 * math.sin(a), 2.94 * math.cos(a); mb.cyl((X - .9, y, z), (X + .2, y, z), .11, M['chrome'], 12); mb.cyl((X - .25, y, z), (X + .3, y, z), .17, M['tbm_a'], 12); mb.box((X - .95, y, z), (.12, .36, .36), M['tbm'])
    for k in range(12): a = (k + .5) * math.pi / 6; mb.box((X - .06, 2.1 * math.sin(a), 2.1 * math.cos(a)), (.1, .35, .12), M['m_led'])
    mb.box((X - 1.5, 0, -1.9), (3., 2.6, .2), M['stepy']); mb.obj('machine'); mb = MB(); mb.cyl((-1.1, 0, 0), (.2, 0, 0), .34, M['tbm_a'], 24); mb.box((-.7, 0, 1.15), (.42, .5, 2.0), M['tbm_a']); mb.box((-.7, 0, 2.3), (.8, 1.1, .25), M['tbm']); er = mb.obj('erector'); W = [kit.worker(i, a)[0] for i, a in enumerate((.9, .2))]; dup(W[0], (-.6, 1.25, -1.84), .5); rg = area((-5, 0, 2.2), (-2, 0, -1), (3, 1.5), 60, (.3, .6, 1.)); area((X - 1.2, 0, 1.6), (0, 0, -.2), (2.5, 2.5), 380, (1., .80, .55)); area((-16, 0, 2.2), (-14, 0, -1), (6, 1.5), 90, (.16, .46, 1.)); area((-10, 0, 0), (0, 0, 0), (2, 2), 45, (.4, .66, 1.))
    L = LEN['rings'] + .4
    def f(t):
        u = ease(t, LEN['rings']); mv = []; ang = 0.; P = (t + .4) / (L + .4) * 30 * .97
        for i, (o, r, k, am) in enumerate(segs):
            j = r * 6 + k; w = np.clip((P - j + .35) / 2.1, 0, 1); e = 1 - (1 - w)**3; d = (1 - e); rd = -1.25 * d; mv.append((o, (r * W_ + 1.9 * d, rd * math.sin(am), rd * math.cos(am)), (.0, 0, 0), (1, 1, 1) if w > 0 else (1e-4,) * 3))
        k = int(np.clip(P, 0, 29)); g = lambda i: segs[min(max(i, 0), 29)][3] + 2 * math.pi * (min(max(i, 0), 29) // 6); q = P - k; q = q * q * (3 - 2 * q); ang = g(k) * (1 - q) + g(k + 1) * q; mv.append((er, (min(P / 6, 4.6) * W_ * .92 + 2.6, 0, 0), (-ang, 0, 0)))
        return dict(cam=((-10.8 + 4.2 * u, -.95 + .9 * u, -.72 + .30 * u), (6, .15, .25), 66), move=mv)
    return f, None, .75
# ------------------------------------------------------------------ riding inside
def inside():
    """from the driving cab: dark frame and desk in front, blue-lit tunnel running towards us"""
    world(flat=(.004, .008, .016), k=1.); tunnel(-30, 330, False, (0, 0, 1.74)); tl = D.objects['tunnel']; mb = MB(); q = np.random.RandomState(3)
    fr = [(-1.42, .9), (-1.40, 2.6), (-1.15, 3.18), (1.15, 3.18), (1.40, 2.6), (1.42, .9)]; mb.tube([(1.5, y, z) for y, z in fr], .13, M['m_cab'], 8); mb.box((1.3, 0, 3.5), (1.2, 3.4, .75), M['m_cab'])
    kit.prism(mb, [(.15, 1.48), (1.55, 1.72), (1.55, .8), (.15, .8)], -1.45, 1.45, M['m_cab']); mb.obj('cab')
    def scr(c, w, h, rows, col): sign(rows, c, (0, -1, 0), w, h, (3, 8, 16), col, 1.6, up=(.82, 0, .57))
    scr((.80, .36, 1.665), .32, .30, ['SPEED', '80'], (120, 220, 255)); scr((.80, 0, 1.665), .32, .30, ['HOOGHLY', 'NADI'], (255, 205, 40)); scr((.80, -.36, 1.665), .32, .30, ['NEXT', 'HOWRAH'], (130, 255, 170)); mb = MB()
    for i in range(16): y = -1.2 + .16 * i; mb.cyl((.42, y, 1.53), (.415, y, 1.555), .022, M[['m_led', 'tun_led', 'm_tail', 'yellow_l'][i * 7 % 4]], 10)
    for x in np.arange(-21, 330, 6.): [mb.box((x, s * 2.38, 1.74 + 1.25), (2.6, .07, .07), M['tun_led']) for s in (-1, 1)]
    lp = mb.obj('glow'); lp2 = None; area((2.2, 0, 2.9), (12, 0, .5), (1.6, .5), 90, (1., .94, .82)); L_ = [area((x, 0, 3.9), (x, 0, 0), (7, 2.), 190, (.06, .36, 1.)) for x in range(6, 120, 14)]; area((-.6, 0, 3.1), (1, 0, 1.5), (.4, 1.5), 1.6, (.5, .75, 1.))
    def f(t):
        u = ease(t, LEN['inside']); sw = .010 * math.sin(2.1 * t); return dict(cam=((-.72 + .30 * u, .02 * math.sin(.7 * t), 2.28 + .008 * math.sin(3.1 * t)), (12, .2 * math.sin(.35 * t) + sw, 2.15), 68), move=[(tl, (-13. * (t + .4), 0, 1.74), (0, 0, 0))])
    return f, None, .75
# ------------------------------------------------------------------ Howrah station, cut open: street at z 0, rail level at -33
def station():
    world(rot=150, k=.8); sun(-70, 24, 3.2); mb = MB(); W = 15.; Dp = 24.; lv = (-8., -16., -24., -32.); from common import fbm
    for s in (-1, 1): mb.box((s * (W + .8), Dp / 2, -17.5), (1.6, Dp, 35), M['slabc']); mb.box((s * W * .995, Dp / 2, -17.5), (.1, Dp, 34.5), M['wallw'])
    mb.box((0, Dp + .5, -17.5), (2 * W + 3, 1, 35), M['wallw']); mb.box((0, Dp / 2, -33.9), (2 * W + 3, Dp, 1.6), M['slabc']); mb.box((0, Dp / 2, -33.05), (2 * W, Dp, .1), M['tile'])
    for z in lv[:3]:       # mezzanines leave a tall void in front
        mb.box((0, Dp - 4., z - .35), (2 * W, 8, .7), M['slabc']); mb.box((0, Dp - 4., z + .02), (2 * W, 8, .06), M['tile']); mb.box((0, Dp - 8.02, z - .35), (2 * W, .1, .7), M['m_blue']); mb.box((0, Dp - 8, z + .6), (2 * W, .04, 1.05), M['mglass']); mb.box((0, Dp - 8, z + 1.14), (2 * W, .08, .06), M['chrome']); [mb.box((x, Dp - 4, z - .72), (1.4, 6, .05), M['ceil_l']) for x in np.arange(-12, 13, 4)]
    for z in (0, -8, -16, -24): mb.box((0, Dp - .06, z - 4), (2 * W, .1, 1.3), M['wallb']); mb.box((0, Dp - .1, z - 3.2), (2 * W, .1, .1), M['ceil_b'])
    for x in (-10.5, 10.5): mb.cyl((x, Dp - 7, -33), (x, Dp - 7, 0), .55, M['m_white'], 28); [mb.cyl((x, Dp - 7, z), (x, Dp - 7, z + .5), .62, M['chrome'], 28) for z in (-33, -24, -16, -8)]
    mb.box((0, 20.2, -.33), (2 * W + 3, 7.6, .6), M['slabc']); mb.box((0, 20.2, .0), (2 * W, 7.6, .06), M['tile'])
    def esc(x0, z0, x1, z1, y):
        a = math.atan2(z1 - z0, x1 - x0); L = math.hypot(x1 - x0, z1 - z0); m = Matrix.Translation(((x0 + x1) / 2, y, (z0 + z1) / 2)) @ Matrix.Rotation(-a, 4, 'Y')
        mb.box((0, 0, -.45), (L + 1.5, 1.5, .8), M['esc'], M=m); mb.box((0, 0, -.88), (L, .25, .05), M['ceil_b'], M=m)
        for s in (-1, 1): mb.box((0, s * .68, .45), (L, .05, .95), M['mglass'], M=m); mb.box((0, s * .68, .95), (L + .6, .12, .09), M['escr'], M=m); mb.box((0, s * .68, .02), (L, .14, .12), M['chrome'], M=m)
    ER = []
    for i, (z0, z1) in enumerate(((0, -8), (-8, -16), (-16, -24), (-24, -33))):
        d = 1 if i % 2 == 0 else -1
        for y in (10.2, 12.2, 14.): esc(-d * 7.6, z0, d * 7.6, z1, y); ER.append((-d * 7.6, z0, d * 7.6, z1, y))
        mb.box((d * 11.4, 12.1, z1 - .3), (7., 6.4, .6), M['slabc']) if i < 3 else None; mb.box((d * 11.4, 12.1, z1 + .02), (7., 6.4, .05), M['tile']) if i < 3 else None; mb.box((d * 11.4, 8.95, z1 + .55), (7, .05, 1.), M['mglass']) if i < 3 else None; mb.box((d * 11.4, 8.9, z1 - .3), (7, .06, .6), M['m_blue']) if i < 3 else None
    mb.box((0, 7.2, -32.95), (2 * W, .5, .12), M['stepy']); mb.box((0, 3.4, -34.2), (2 * W + 60, 6.9, .6), M['slabc']); [mb.box((0, 3.4 + g * .72, -33.85), (2 * W, .07, .15), M['rail']) for g in (-1, 1)]
    for x in np.arange(-12, 13, 6): mb.box((x, 6.9, -31.7), (.16, .12, 2.5), M['chrome'])
    mb.box((0, 6.9, -30.4), (2 * W, .4, .5), M['m_blue']); mb.box((0, 6.9, -31.9), (2 * W, .03, 2.1), M['mglass']); mb.box((0, 6.6, -30.1), (2 * W, .3, .08), M['m_led']); mb.obj('station')
    xs = np.linspace(-90, 90, 240); n = len(xs)
    for lo, hi in ((-90, -W - 1.55), (W + 1.55, 90)):
        x = np.linspace(lo, hi, 120); Z = np.linspace(-.4, -75, 90); X_, Z_ = np.meshgrid(x, Z); raw_mesh('soil', np.stack([X_, -.5 * np.abs(fbm(X_ / 3.2, Z_ / 2.4, 4, 9)), Z_], -1).reshape(-1, 3), grid_faces(90, 120)[:, ::-1], M['soil'])
    x = np.linspace(-W - 1.6, W + 1.6, 60); Z = np.linspace(-34.6, -75, 50); X_, Z_ = np.meshgrid(x, Z); raw_mesh('soil', np.stack([X_, -.5 * np.abs(fbm(X_ / 3.2, Z_ / 2.4, 4, 9)), Z_], -1).reshape(-1, 3), grid_faces(50, 60)[:, ::-1], M['soil'])
    mb = MB(); mb.box((0, 60 + Dp, -.3), (400, 120, .6), M['paving']); [mb.box((s * (W + 46), Dp / 2, -.3), (90, Dp, .6), M['paving']) for s in (-1, 1)]; mb.box((0, 48, .05), (400, 12, .12), M['asphalt']); mb.box((0, Dp - 5, 5.2), (22, 9, .35), M['m_white']); [mb.box((x, Dp - 5, 2.6), (.4, .4, 5.2), M['m_white']) for x in (-10, 10)]; mb.box((0, Dp - 9.3, 4.6), (22, .4, 1.5), M['m_blue']); mb.obj('street'); sign(['हावड़ा  HOWRAH METRO'], (0, Dp - 9.52, 4.6), (1, 0, 0), 17, 1.25, glow=1.); sign(['हावड़ा  HOWRAH'], (0, Dp - .15, -28.2), (1, 0, 0), 9, 1.3, glow=1.); B = [house(i) for i in range(6)]; q = np.random.RandomState(8)
    for x in range(-110, 111, 21): dup(B[q.randint(6)][0], (x, 76 + q.uniform(-3, 3), 0), q.randint(4) * math.pi / 2, 1.05)
    hide(*[b for b, _ in B]); scatter(trees(), [(x, 36 + q.uniform(-2, 2), 0) for x in range(-90, 91, 12) if abs(x) > 14], 6, .6, .9); tx = taxi(); TX = [dup(tx, (-60 + 17 * i, 46 if i % 2 else 50, .1), 0 if i % 2 else math.pi) for i in range(8)]; hide(tx); V = riders(14); R_ = []; C = []
    for i in range(84): e = ER[q.randint(len(ER))]; R_.append((dup(V[i % 14][0]), e, q.rand(), q.choice([-1, 1]) if 0 else (1 if e[4] < 12.5 else -1)))
    for z in (0., -7.94, -15.94, -23.94, -32.98):
        for i in range(20 if z > -30 else 46): x, y, a = q.uniform(-13, 13), q.uniform(17, 23) if z > -30 else q.uniform(7.8, 20), q.uniform(0, 6.28); C.append(dup(V[q.randint(14)][0], (x, y, z), a))
    tr = Train(3, 1., sign_='SALT LAKE')
    for z in lv: area((0, 8, z + 7.2), (0, 14, z), (24, 4), 900 if z > -30 else 1500, (1., .93, .82))
    area((0, -14, -30), (0, 10, -31), (20, 6), 1100, (.9, .95, 1.))
    def f(t):
        u = ease(t, LEN['station']); w = u * u * (3 - 2 * u); z = 7 - 35.5 * w; mv = [(tr.e, (9.5 + 40 * (1 - min(max(t / 6.2, 0), 1))**2.2 * -1, 3.4, -33.77), (0, 0, 0))]
        for o, (x0, z0, x1, z1, y), ph, d in R_: k = (ph + .055 * t * d) % 1; mv.append((o, (x0 + (x1 - x0) * k, y, z0 + (z1 - z0) * k + .05), (0, 0, (0 if (x1 - x0) * d > 0 else math.pi))))
        mv += [(o, (o.location.x, o.location.y, o.location.z), (0, .0, o.rotation_euler.z)) for o in []]; mv += [(o, (-60 + 17 * i + (4 if i % 2 else -4) * t, o.location.y, .1), (0, 0, o.rotation_euler.z)) for i, o in enumerate(TX)]
        return dict(cam=((-5 + 7 * w, -31 + 6 * w, z), (0, 11, z - 5.5 + 3.6 * w), 56), move=mv, anchors=dict(dep=(0, 0, -17)))
    return f, (500, 2900, (.88, .54, .31), .66), .35
# ------------------------------------------------------------------ out into the golden evening
def end():
    world(rot=150, k=.95); sun(14, 21, 5.6); mb = MB(); L = 230.; gz = 0.
    for s in (-1, 1): mb.box((L / 2 - 1, s * 5.3, -2.9), (L, .7, 2.), M['bigcon']); mb.box((L / 2, s * 5.3, --2.0), (L, 1., .2), M['trim']); mb.box((L / 2, s * 5.3, -.9), (L, .05, .06), M['chrome']); [mb.box((x, s * 5.3, -1.35), (.06, .06, 1.), M['chrome']) for x in np.arange(1, L, 2.4)]
    mb.box((L / 2, 0, -3.9), (L, 10.6, .6), M['slabc']); [mb.box((L / 2, c + g * .72, -3.45), (L, .07, .15), M['rail']) for c in (-2.25, 2.25) for g in (-1, 1)]; [mb.box((x, c, -3.55), (.28, 2.3, .14), M['lincut']) for x in np.arange(0, L, .75) for c in (-2.25, 2.25)]
    mb.box((-4, 0, 4.2), (8, 14, 2.6), M['bigcon']); [mb.box((-4, s * 6.2, -.4), (8, 2.6, 6.6), M['bigcon']) for s in (-1, 1)]; mb.box((.12, 0, 3.15), (.1, 9.8, .18), M['m_led']); mb.box((-34, 0, 2.95), (60, 14, .5), M['bigcon']); [mb.box((-34, s * 5.3, -.4), (60, .5, 6.6), M['bigcon']) for s in (-1, 1)]; mb.box((-34, 0, -3.9), (60, 11, .6), M['slabc']); [mb.box((-34, s * 4.9, 1.4), (60, .1, .12), M['tun_led']) for s in (-1, 1)]; [mb.box((x, s * 9.5, 1.0), (.25, .25, 6), M['m_white']) for x in np.arange(8, L, 22) for s in (-1, 1)]; mb.box((-64, 0, -.4), (.5, 11, 6.6), M['m_under']); mb.obj('portal')
    sign(['मेट्रो  METRO'], (.18, 0, 4.4), (0, 1, 0), 6.5, 1.3, glow=.9)
    for s in (-1, 1): quad([(-600, s * 5.6, -2.0), (700, s * 5.6, -2.0), (700, s * 700, -2.0), (-600, s * 700, -2.0)][::s], M['ground']); quad([(-600, s * 17, -1.94), (700, s * 17, -1.94), (700, s * 26, -1.94), (-600, s * 26, -1.94)][::s], M['asphalt'])
    quad([(-600, -7, 5.5), (-8, -7, 5.5), (-8, 7, 5.5), (-600, 7, 5.5)], M['ground']); B = [house(i) for i in range(12)]; q = np.random.RandomState(12); tp = []
    for s in (-1, 1):
        for r in range(7):
            for x in np.arange(-420, 260, 22): 
                if q.rand() < .10: tp.append((x, s * (40 + r * 25), -2.0)); continue
                o = dup(B[q.randint(12)][0], (x + q.uniform(-2, 2), s * (42 + r * 25), -2.0), q.randint(4) * math.pi / 2, q.uniform(.85, 1.05)); o.scale.z = o.scale.x * q.uniform(.8, 1.2)
        tp += [(x + q.uniform(-2, 2), s * q.choice([15., 30]), -2.0) for x in np.arange(-260, 240, 7)]
    for r in range(8):
        for y in np.arange(-34, 35, 21): dup(B[q.randint(12)][0], (-95 - r * 26, y, 0), q.randint(4) * math.pi / 2, .95)
    hide(*[b for b, _ in B]); scatter(trees(), tp, 5, .6, 1.); tx = taxi(); TX = [(dup(tx, (0, 0, 0), 0), s, x0) for s in (-1, 1) for x0 in range(-70, 150, 26)]; hide(tx); tr = Train(4, 1.); G = birds(12, (-20, 10, 42), (26, 30, 7)); area((-20, 0, 2.4), (-20, 0, -3), (34, 6), 1500, (.45, .74, 1.))
    def f(t):
        u = ease(t, LEN['end']); x = -12 + 7.2 * t; w = u * u * (3 - 2 * u)
        return dict(cam=((20 + 74 * u, 2.2 - 2.4 * w, -1.7 + 13.5 * w), (x * .6 - 4, -.8, .6 + 6.5 * w), 50), move=[(tr.e, (x, -2.25, -3.37), (0, 0, 0))] + [(o, (x0 + 5 * s * t, s * 21.5, -1.9), (0, 0, 0 if s > 0 else math.pi)) for o, s, x0 in TX] + G(t, (1.5, 2, .1)))
    return f, (220, 1500, (.88, .54, .31), .66), .45
ALL = dict(hook=hook, city=city, section=section, tbm=tbm_, rings=rings, track=track, inside=inside, station=station, end=end)
