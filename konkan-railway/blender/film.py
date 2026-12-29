"""Shot list and per-shot staging. Times in seconds; camera keys are (u, position, target, vertical fov)."""
from konkan import *
import machines as K
from scipy.interpolate import PchipInterpolator as Pch
OF = 24
SH = {
 'A': (3.4, [(0, (-345, -205, 150), (40, 10, 55), 60), (1, (-120, -150, 178), (330, 25, 112), 60)]),
 'B': (2.6, [(0, (452, -178, 196), (474, -20, 60), 62), (1, (474, -84, 150), (471, 60, 6), 64)]),
 'C': (2.6, []),
 'D': (2.8, []),
 'E': (4.6, [(0, (-262, -215, 118), (-8, 0, 34), 60), (1, (-150, -262, 104), (-22, 0, 46), 58)]),
 'F': (7.0, []),
 'G': (2.8, [(0, (225.5, -7.6, 65.6), (262, 1.5, 69), 56), (1, (219, -11, 70), (266, 2, 77), 60)]),
 'H': (2.6, [(0, (-374, -10, 96), (-424, 1.5, 68), 56), (1, (-384, -12, 92), (-430, 1.5, 68.5), 54)]),
 'I': (2.6, [(0, (-9.4, -2.75, 2.5), (-.6, .9, 2.4), 74), (1, (-7.4, -2.8, 2.1), (-.4, .7, 2.5), 72)]),
 'J': (3.2, [(0, (466, -152, 158), (471, 4, 64), 50), (.5, (568, -158, 176), (576, 4, 72), 50), (1, (672, -156, 160), (679, 4, 64), 50)]),
 'P': (2.4, [(0, (402, 0, TZ + 3.3), (440, 0, TZ + 2.6), 66), (1, (478, 0, TZ + 3.3), (532, 0, TZ + 3.0), 66)]),
 'K': (4.0, [(0, (-96, -118, 46), (14, 0, 44), 56), (1, (-40, -132, 86), (26, 0, 50), 56)]),
 'L': (5.8, [(0, (-56, -46, 14), (-14, 2, 38), 60), (.45, (-72, -62, 56), (0, 0, 56), 60), (1, (-120, -118, 112), (20, 0, 56), 60)]),
 'Q': (4.2, [(0, (239.4, -.2, FZ + 2.3), (253, .1, FZ + 1.6), 56), (1, (241.4, .1, FZ + 1.3), (250, -.35, FZ + 1.0), 50)]),
 'W': (4.2, [(0, (-234.5, -11.5, FZ + 4.4), (-241.5, 5, FZ + 1.9), 54), (1, (-238, -10., FZ + 2.0), (-245.2, 3, FZ + 1.9), 52)]),
 'R': (3.8, [(0, (-51.5, -28.5, 11.5), (-14, -2, 9.), 56), (1, (-46.5, -26., 8.6), (-12, -2, 9.2), 54)]),
 'U': (3.8, [(0, (-15.6, -.5, 2.0), (-4, .3, 2.5), 66), (1, (-18.6, -.2, 1.7), (-6, .1, 2.1), 66)]),
 'M': (5.4, [(0, (-364, -3.2, 70.5), (-392, 3.8, 72.5), 60), (1, (-368.5, -3.6, 68.6), (-393, 2.8, 69.8), 58)]),
 'N': (6.0, [(0, (-640, -4.6, 66.9), (-690, -.6, 66.8), 52), (.5, (-643, -5.4, 69.6), (-690, -.6, 66.4), 52), (1, (-638, -5.6, 71.6), (-684, .3, 67.2), 54)]),
 'O': (6.4, [(0, (-86, 24, 72), (-124, 0, 65.5), 50), (.35, (-128, 92, 96), (-70, -10, 56), 54), (1, (-262, 232, 176), (10, -70, 42), 58)]),
 'V': (3.2, [(0, (108, -78, 84), (30, 0, 73), 58), (1, (118, -56, 77), (44, 0, 73), 58)]),      # opening of the 50 s reel: the train crosses the viaduct towards us
}
T0 = {}; _t = 0.
for k, v in SH.items(): T0[k] = _t; _t += v[0]
DUR = _t; RAIN = 'MR'
rx = lambda y: (lambda xs: xs[np.argmin(np.convolve(height(xs, y), np.ones(9) / 9, 'same')[8:-8]) + 8])(np.arange(-140, 141, 2.))       # river centre
def build(s):
    if s == 'F': from mapset import Map; return Map()
    if s == 'I': from heading import Heading; return Heading()
    if s == 'U': from heading import Soft; return Soft()
    w = Konkan(1, pre=s in 'ABCDG', rail=True, catenary=s == 'O', keep=lambda x, y, z: keep(s, x, y, z)); globals()['set_' + s](w); return w       # no wind turbines: this is the 1990s
def cam(s, u):
    k = SH[s][1]
    if s == 'C':
        y = lerp(-345, -235, u); f = lambda y: np.interp(y, *_riv()); return np.array([f(y) + 2, y, lerp(13., 21., u)]), np.array([lerp(f(y + 90), f(y + 160), .5), y + 130, 14.]), 58
    if s == 'D':
        y = lerp(120, 235, u); x = lerp(330, 380, u); return np.array([x, y, _dz()(u)]), np.array([x + 60, y + 150, _dz()(u) + lerp(-42, 14, ss(.2, 1, u))]), 60
    if s == 'F':
        from mapset import U; K_ = [(0, (-10.5, 14., 20.), (-8.6, 35., 1.), 54), (.36, (-6.5, -9., 20), (-3.6, 11.5, 1), 54), (.70, (4., -44., 22), (6.2, -22., 1), 54), (.84, (4., -58., 44), (5., -25, 1), 55), (1, (1.5, -66., 98.), (1.5, -3., 0), 53)]; k = K_
    x = [a[0] for a in k]; f = lambda i: Pch(x, np.array([np.atleast_1d(a[i]) for a in k], float), extrapolate=True)(u); P, T, F = f(1), f(2), f(3)[0]
    if s in 'ABEJKLO': P = P + np.array([.5 * math.sin(3.1 * u + 1), .4 * math.sin(2.3 * u), .4 * math.sin(2.7 * u + 2)])
    return P, T, F
def keep(s, x, y, z):
    """no tree in the lens: open up a pocket round the camera path, plus the work sites"""
    ok = np.ones(len(x), bool)
    for u in np.linspace(-.05, 1.05, 24):
        P, T, F = cam(s, u); d = np.hypot(x - P[0], y - P[1]); ok &= ~((d < 11) & (z + 15 > P[2] - 5))
        for k in np.linspace(.04, .45 if s in 'GHLMNKRWV' else .10, 9): Q = P + (np.asarray(T, float) - P) * k; ok &= ~((np.hypot(x - Q[0], y - Q[1]) < 6 + 9 * k) & (z + 13 > Q[2] - 3 - 6 * k))
    if s == 'G': ok &= ~((np.abs(y) < 19) & (x > 200) & (x < 262))
    if s == 'W': ok &= ~((x > -272) & (x < -226) & (y > -14) & (y < 15 + .8 * (x + 250) * (x < -250)))
    if s == 'H': ok &= ~((y < 0) & (y > -34) & (x > -450) & (x < -350))
    if s == 'K': ok &= ~((np.abs(y) < 22) & (x > 60) & (x < 200))
    if s == 'L': ok &= ~((np.hypot(x + 40, y + 24) < 16))
    return ok
_m = {}
def _riv():
    if 'r' not in _m: from scipy.ndimage import gaussian_filter1d as g; y = np.arange(-420, 200, 10.); _m['r'] = (y, g(np.array([rx(v) for v in y]), 3))
    return _m['r']
def _dz():
    if 'd' not in _m: u = np.linspace(-.2, 1.2, 30); from scipy.ndimage import gaussian_filter1d as g; h = np.array([float(np.max(height(lerp(330, 380, v) + np.linspace(-15, 40, 8), lerp(120, 235, v) + np.linspace(0, 60, 8)))) for v in u]); _m['d'] = Pch(u, g(h, 4) + 24)
    return _m['d']
def state(s, u, t):
    if s == 'F': return dict(p=float(np.interp(u, [0, .05, .80, 1], [.0, .01, 1, 1])), km=float(ss(.83, .90, u)), tt=float(ss(.76, .97, u)), ps=float(lerp(1, 2.7, ss(.78, .97, u))))
    return dict(u=u)
# ------------------------------------------------------------------ helpers
def survey(w, x0, x1):
    """glowing dashed survey line laid over the country"""
    xs = np.arange(x0, x1, 2.); z = np.array([height(x, np.array([-3., 0, 3.]), 0.).max() for x in xs]); z = np.convolve(np.pad(z, 2, 'edge'), np.ones(5) / 5, 'valid') + 15.; mb = MB(); w.sx = []
    V = []; F = []
    for i in range(0, len(xs) - 4, 6):
        a, b = np.array([xs[i], 0, z[i]]), np.array([xs[i + 4], 0, z[i + 4]]); n = np.cross(b - a, [0, 1, 0]); n /= np.linalg.norm(n); k = len(V)
        for p in (a, b): V += [p + np.array([0, y, 0]) * 1.1 + n * e * .3 for y, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        F += [(k + j, k + (j + 1) % 4, k + 4 + (j + 1) % 4, k + 4 + j) for j in range(4)]; w.sx += [xs[i]] * 8
    V = np.array(V); o = raw_mesh('survey', V, F, M['survey'], False); o.visible_shadow = False; sx = np.array(w.sx)
    def lay(x): W_ = V.copy(); W_[sx > x, 2] = -900; setco(o, W_)
    return lay
def crew(w, L):
    W_ = {}
    for i, (p, h, x, y, z, a) in enumerate(L):
        if (p, h) not in W_: W_[p, h] = K.worker(p, h); W_[p, h].location = (0, 0, -900)
        o = dup(W_[p, h], (x, y, z), a); w.up.append(lambda t, S, o=o, a=a, i=i: setattr(o, 'rotation_euler', (0, .05 * math.sin(2.2 * t + i), a + .14 * math.sin(.9 * t + 1.7 * i))))
def train(w, f, n=11, kind='diesel', garland=False): from train import Train; T = Train(n, kind, garland); w.up.append(lambda t, S: T.at(f(S['u']))); return T
# ------------------------------------------------------------------ shots
def set_A(w): l = survey(w, -330, 300); w.up.append(lambda t, S: l(lerp(-250, 292, ss(.02, .86, S['u']))))
def set_B(w): pass
def set_C(w):
    import fisher
    for k, (y, d, dy) in enumerate(((-255, -5, 2.2), (-190, 7, -1.8))):
        mb = MB(); fisher.hull(mb, M); P = np.array
        fisher.person(mb, M, (.6, 0, .95), (1, 0, 0), .1, .15, (.95, -.35, 1.35), (.9, .2, 1.0), ((.55, -.14, .2), (.75, .14, .2)), 'plaster_white', 'rang_y'); fisher.person(mb, M, (-1.75, 0, .58), (1, 0, 0), 0, .1, (-1.3, -.45, .8), (-1.3, .45, .8), ((-1.2, -.2, .2), (-1.2, .2, .2)), 'plaster_blue', 'rang_r', True); mb.cyl((1.1, -.55, 2.5), (.95, -.7, -.6), .022, M['wood'], 6); o = mb.obj('boat')
        w.up.append(lambda t, S, o=o, y=y, d=d, dy=dy: (setattr(o, 'location', (float(np.interp(y + dy * t, *_riv())) + d, y + dy * t, -1.0 + .04 * math.sin(2 * t))), setattr(o, 'rotation_euler', (.03 * math.sin(1.7 * t), .02 * math.sin(2.1 * t), 1.5 if dy > 0 else -1.6))))
def set_D(w): pass
def set_E(w):
    T = train(w, lambda u: lerp(-300, -58, max(u - .56, 0) / .44) if u > .56 else -2000, 8)
    def f(t, S): u = S['u']; w.build_viaduct(min(max((u - .01) / .58, 0), 1)); w.clip_track(lerp(-VX - 6, 1185, ss(.44, .62, u)) if u < .62 else 1185)
    w.up.append(f)
def set_G(w):
    z = lambda x, y: float(height(x, y, 0.))
    crew(w, [(p, h, x, y, z(x, y), a) for p, h, x, y, a in ((0, 'm_white', 231.6, -2.2, .1), (1, 'm_white', 233.2, -5.2, .15), (3, 'm_yel', 236.5, 1.0, .2), (0, 'm_yel', 240., -6.5, .5), (2, 'm_yel', 247, -3.2, .2), (0, 'm_red', 249, 2.5, -.2), (2, 'm_yel', 244, 4.5, .1))])
    mb = MB(); x, y = 234.05, -5.2; h = z(x, y)
    for a in (0, 2.09, 4.19): mb.cyl((x + .5 * math.cos(a), y + .5 * math.sin(a), h), (x, y, h + 1.12), .02, M['m_yel'], 6)
    mb.box((x, y, h + 1.2), (.17, .16, .2), M['m_yel']); mb.cyl((x - .14, y, h + 1.24), (x + .18, y, h + 1.27), .045, M['m_dark'], 10)
    for x, y in ((242, -1.2), (251, .8)):
        h = z(x, y); mb.cyl((x, y, h), (x, y, h + 2.6), .025, M['paint_red'], 6); [mb.cyl((x, y, h + .3 + .6 * i), (x, y, h + .6 + .6 * i), .027, M['white'], 6) for i in range(4)]; mb.add([(x, y, h + 2.6), (x, y, h + 2.2), (x, y - .6, h + 2.4)], [(0, 1, 2)], M['rang_r'])
    mb.obj('theodolite')
def set_H(w):
    xs = np.arange(-470, -318, .7); ys = np.arange(-17.5, 17.6, .5); X, Y = np.meshgrid(xs, ys); Z1 = height(X, Y, 1.); Z0 = height(X, Y, 0.); n = 2.2 * fbm(X / 5, Y / 5, 3, 71); o = raw_mesh('hump', np.stack([X, Y, Z1], -1).reshape(-1, 3), grid_faces(len(ys), len(xs)), M['hill'], True, {'lat': (np.ones(X.size), 'FLOAT'), 'gcol': (np.ones((X.size, 3)) * .8, 'FLOAT_COLOR'), 'rcol': (np.ones((X.size, 3)), 'FLOAT_COLOR')})
    def hump(t, S):
        fr = -431 - 5 * S['u']; k = ss(fr + 1.5, fr - 3.5, X + n + 5 * ss(1, 6, np.abs(Y))) ; b = ss(fr - 12, fr - 15.5, X + n); top = np.minimum(Z0, FZ + 8.2 + .5 * n) ; Z = lerp(Z1, lerp(np.maximum(top, Z1), np.maximum(Z0, Z1), b), k) - .03 - .5 * (np.abs(Y) > 17); setco(o, np.stack([X, Y, Z], -1).reshape(-1, 3))
    w.up.append(hump); w.clip_track(-1000); ex = []
    for x, y, z, ph in ((-421.5, -2.4, FZ, 0.), (-448, 2.6, FZ + 8.2, .45)): E = K.excavator(); E['base'].location = (x, y, z + .05); E['base'].rotation_euler = (0, 0, math.pi - .1); ex.append((E, ph))
    w.up.append(lambda t, S: [K.dig(E, .27 * t + p) for E, p in ex]); T = K.tipper(); T.location = (-411.5, 3.0, FZ + .02); T2 = dup(T); w.up.append(lambda t, S: setattr(T2, 'location', (lerp(-398, -384, S['u']), 2.6, FZ + .02)))
    crew(w, [(3, 'm_white', -413, -4.2, FZ, 2.8), (0, 'm_yel', -407, -3., FZ, 2.6), (2, 'm_yel', -402, -4.6, FZ, 3.), (1, 'm_yel', -425.5, 4.4, FZ, 3.1), (0, 'm_red', -443, -3.4, FZ + 8.3, .4), (2, 'm_yel', -396, 5., FZ, .1)])
def set_J(w): train(w, lambda u: lerp(600, 790, u), 13)
def set_P(w):
    # rubble apron from the lip of each cave mouth down to the slope, either side of the track
    for n, (x, s) in enumerate(w.logo_at):
        for y in (-1, 1):
            U, V = np.meshgrid(np.linspace(0, 1, 40), np.linspace(0, 1, 22)); Y = y * (3.5 + 13.5 * U); X = x + s * (1.6 - 8.5 * V); top = TZ + 1.6 - 7.6 * U; low = np.minimum(height(X, Y) - .6, top)
            Z = lerp(top, low, V**.8) + 1.0 * fbm(X / 2.2 + n, Y / 2.2, 4, 71) * ss(0, .2, V) * ss(0, .06, U); Z = np.where(np.abs(Y) < 5, np.minimum(Z, TZ - .7), Z)
            raw_mesh('apron', np.stack([X, Y, Z], -1).reshape(-1, 3), grid_faces(22, 40), M['caverock'], False)
def set_K(w):
    w.clip_track(-1000); pr = [1, 1, 1, 1, 1, 1, .80, .52, .26]; ring = []
    f = MB(); f.box((0, 0, -1.4), (1.12, 1.08, 3.4), M['ply']); [f.box((0, 0, z), (1.75, 1.42, .16), M['m_dark']) for z in (.3, -3.2)]; [f.box((s * .87, 0, z + h), (.02, 1.42, .06), M['m_yel']) for s in (-1, 1) for z in (.3, -3.2) for h in (.6, 1.1)]; [f.box((0, s * .71, z + h), (1.75, .02, .06), M['m_yel']) for s in (-1, 1) for z in (.3, -3.2) for h in (.6, 1.1)]; f = f.obj('form'); f.location = (0, 0, -900)
    for i in (6, 7, 8): ring.append((dup(f), i))
    for i, (o, a, b) in enumerate(w.spans): vis(o, i < 6)
    def g(t, S):
        for o, i in ring:
            q, V, z0 = w.piers[i]; k = pr[i] + .05 * S['u']; z = z0 + (TZ - 5 - z0) * k; W_ = V.copy(); W_[:, 2] = np.minimum(W_[:, 2], z); setco(q, W_); d = TZ - z; o.location = (PIERS[i], 0, z + .2); o.scale = (np.interp(d, [4, 64], [2.7, 4.6]), np.interp(d, [4, 64], [4.4, 8.4]), 1)
        x = lerp(PIERS[4] + 6, PIERS[5], ss(.05, .95, S['u'])); w.spans[6][0].location = (x - PIERS[5], 0, 1.6); vis(w.spans[6][0], 1); hk.location = (x, 0, 0)
    # launching gantry: twin trusses riding on piers 4..6
    mb = MB(); Y = M['m_yel']; a, b = PIERS[4] - 16, PIERS[6] + 5
    for s in (-1, 1):
        y = s * 4.1
        for z in (3.4, 6.6): mb.box(((a + b) / 2, y, TZ + z), (b - a, .35, .35), Y)
        xs = np.arange(a, b - 3, 3.4); [mb.cyl((x, y, TZ + (3.4 if i % 2 else 6.6)), (x + 3.4, y, TZ + (6.6 if i % 2 else 3.4)), .11, Y, 6) for i, x in enumerate(xs)]
        for x in (PIERS[4], PIERS[5], PIERS[6]): mb.box((x, y, TZ + (0 if x < PIERS[6] else -1.) + .8), (.7, .6, 5.), M['m_dark'])
    for x in (PIERS[4], PIERS[5], PIERS[6]): mb.box((x, 0, TZ - 1.6 if x < PIERS[6] else TZ - 3.1), (1., 9.4, .6), M['m_dark'])
    mb.obj('gantry'); h = MB(); L = 43
    for x in (6, 37): h.box((x, 0, TZ + 7.3), (2.2, 9., 1.), M['m_or']); [h.cyl((x, s * 1.6, TZ + 7), (x, s * 1.6, TZ + 1.), .06, M['m_dark'], 5) for s in (-1, 1)]
    hk = h.obj('winch'); w.up.append(g)
    for i, (x, y) in enumerate(((PIERS[6] + 6, 13), (PIERS[8] + 4, -13))):
        z0 = float(height(x, y)) - 1; z1 = TZ + 24 - 10 * i; c = MB(); C = M['m_yel']; n = int((z1 - z0) / 2.4); hh = (z1 - z0) / n; c.box((x, y, z0 + 1), (5, 5, 2), M['pcon'])
        for p in (-.9, .9): [c.box((x + p, y + q, (z0 + z1) / 2), (.2, .2, z1 - z0), C) for q in (-.9, .9)]
        for j in range(n): k = 1 if j % 2 else -1; z = z0 + j * hh; [(c.cyl((x - .9 * k, y + q, z), (x + .9 * k, y + q, z + hh), .06, C, 4, caps=False), c.cyl((x + q, y - .9 * k, z), (x + q, y + .9 * k, z + hh), .06, C, 4, caps=False)) for q in (-.9, .9)]
        c.obj('mast'); j = MB()
        for q in (-.7, .7): j.box((14, q, 1), (50, .18, .18), C)
        j.box((19, 0, 2.4), (40, .18, .18), C); [(j.cyl((2. * k, -.7, 1), (2. * k + 1, 0, 2.4), .06, C, 4, caps=False), j.cyl((2. * k + 1, 0, 2.4), (2. * k + 2, .7, 1), .06, C, 4, caps=False)) for k in range(19)]; j.box((-10, 0, -.4), (3, 1.8, 2.6), M['pcon']); j.box((1.4, -1.6, -.2), (1.7, 1.5, 2.), M['white']); j.cyl((0, 0, 0), (0, 0, 7.5), .22, C, 6); j.cyl((0, 0, 7.5), (30, 0, 2.4), .05, M['m_dark'], 4); j.cyl((0, 0, 7.5), (-10, 0, 1), .05, M['m_dark'], 4); j.cyl((24, 0, 1), (24, 0, -14), .05, M['m_dark'], 4); j.lathe((24, 0, -16.2), (24, 0, 0), [(0, .4), (.6, .95), (2., .95)], M['m_or'], 12); j = j.obj('jib'); j.location = (x, y, z1); w.up.append(lambda t, S, j=j, i=i: setattr(j, 'rotation_euler', (0, 0, (2.4 if i else -2.6) + .22 * t * (1 - 2 * i))))
    crew(w, [(p, 'm_yel' if (i % 4) else 'm_white', x, y, TZ - .55, a) for i, (p, x, y, a) in enumerate(((3, 34, 1.9, 3.), (0, 30, -2., .2), (2, 22, .4, .1), (1, 38, -1.6, .3), (0, 12, 1.8, .1), (2, 2, -1.5, 0), (0, -14, .8, .3)))] + [(0, 'm_yel', PIERS[i] + a, b, 0, c) for i, a, b, c in ()])
    q = np.random.RandomState(3); E = K.excavator(); E['base'].location = (62, -26, float(height(62, -26))); E['base'].rotation_euler = (0, 0, 1.); w.up.append(lambda t, S: K.dig(E, .25 * t))
def set_L(w):
    train(w, lambda u: lerp(-165, 150, u), 12); x, y = -38.5, -21; z = float(height(x, y)); mb = MB(); n = np.array([-.55, -.83, 0]); r = np.array([.83, -.55, 0]); c = np.array([x, y, z + 6.8]); [mb.cyl(np.r_[(c + r * s)[:2], z - 1], np.r_[(c + r * s)[:2], z + 8.5], .12, M['steel'], 8) for s in (-3, 3)]; mb.obj('posts'); picture(c + n * .2, r, (0, 0, 1), 8.2, 'viaduct', .2)
def set_V(w): train(w, lambda u: lerp(22, 80, u), 12)
def set_M(w):
    w.monsoon(); w.clip_track(1185); X0 = -389.; q = np.random.RandomState(8)
    ys = np.linspace(17., -4.4, 90); xs = np.arange(X0 - 9, X0 + 9.1, .22); X, Y = np.meshgrid(xs, ys); B = height(X, Y, 1.); s = np.r_[0, np.cumsum(np.hypot(np.diff(ys), np.diff(height(X0, ys))))] ; s = s / s[-1]; Sg = s[:, None]; n = fbm(X / 1.6, Y / 1.6, 4, 81); wd = np.exp(-(np.abs(X - X0 + .9 * fbm(Y / 3, X * 0, 2, 5)) / (3.6 + 3.2 * Sg))**4); pile = ss(8.6, 3., Y) * ss(-4.4, -.5, Y); o = raw_mesh('mud', np.stack([X, Y, B], -1).reshape(-1, 3), grid_faces(len(ys), len(xs)), M['hill'], True, {'lat': (np.ones(X.size), 'FLOAT'), 'gcol': (np.ones((X.size, 3)), 'FLOAT_COLOR'), 'rcol': (np.ones((X.size, 3)), 'FLOAT_COLOR')})
    def mud(t, S):
        u = S['u']; fr = lerp(-.15, 1.15, ss(.10, .55, u)); k = ss(fr + .06, fr - .10, Sg + .10 * n); th = .55 * (1 + .9 * n) * (1 - .35 * ss(.6, 1, u)) + pile * 2.3 * ss(.30, .85, u) * (1 + .5 * n); fl = .18 * np.sin(9 * Sg * 3 - 14 * t + 5 * n) * (1 - ss(.6, .9, u)); setco(o, np.stack([X, Y, B - .25 + (np.maximum(th + fl, 0) + .25) * wd * k], -1).reshape(-1, 3))
    w.up.append(mud); R = rocks(9, 4); L = []
    for i in range(130):
        a = q.uniform(.05, .72)**1. ; r = .16 + .75 * q.rand()**3.5; o_ = dup(R[i % 9]); o_.scale = (r,) * 3; L.append((o_, a, r, X0 + q.uniform(-6.5, 6.5), q.uniform(-4.6, 6.), q.uniform(-1, 1, 3) * 7, q.uniform(.24, .34), q.uniform(0, .6)))
    def fall(t, S):
        u = S['u']
        for o_, a, r, x, y1, sp, du, h in L:
            v = (u - a) / du; vis(o_, v > 0)
            if v <= 0: continue
            v = min(v, 1.); e = v * v * (1.6 - .6 * v); y = lerp(16.5, y1, e); g = float(height(x, y, 1.)); rest = 1.9 * float(ss(.30, .85, u)) * float(np.interp(y1, [-4.4, -1, 4, 6], [0, .6, 1, 1])) * math.exp(-((x - X0) / 5)**4); b = abs(math.sin(v * math.pi * (3 + 2 * h))) * (1 - v) * (1.2 + 2 * h); o_.location = (x + .8 * h * v, y, g + r * .55 + b + rest * v); o_.rotation_euler = tuple(sp * (1 - (1 - v)**2) * .9)
    w.up.append(fall)
    # railway men with a red flag and lamp warn the line; catch-water flows down the wall
    crew(w, [(3, 'm_yel', -378., -4.6, FZ, 2.9), (2, 'm_white', -375.5, 4.6, FZ, .2)])
def beast_walk(b, path, sc, look=lambda u: 0., nod=lambda u: 0., z=lambda x, y: FZ):
    """b walks path(u) -> (x, y); gait phase follows the distance covered so the paws stay planted"""
    U = np.linspace(-.1, 1.1, 241); P = np.array([path(u) for u in U]); D = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; b.o.scale = (sc,) * 3
    def f(t, S):
        u = S['u']; x, y = [np.interp(u, U, P[:, i]) for i in (0, 1)]; a = np.interp(u + .03, U, P[:, 0]) - np.interp(u - .03, U, P[:, 0]), np.interp(u + .03, U, P[:, 1]) - np.interp(u - .03, U, P[:, 1]); b.pose(np.interp(u, U, D) / (b.c['stride'] * sc), 1., look(u), nod(u), t); b.o.location = (x, y, z(x, y)); b.o.rotation_euler = (0, 0, math.atan2(a[1], a[0]))
    return f
def set_Q(w):
    """wild animals on the jungle worksite: a leopard comes out of the trees, two gaur cross behind, the crew backs off"""
    import animals as An; w.clip_track(-1000); g = lambda x, y: float(height(x, y, 1.)) + .02
    L = An.Beast('leopard'); w.up.append(beast_walk(L, lambda u: (255.2 - 6.6 * u, .8 - 1.0 * u + .4 * math.sin(3 * u)), 1.3, lambda u: .30 * math.sin(4.2 * u + .4), lambda u: .10 + .06 * math.sin(3 * u), g))
    G = An.Beast('gaur'); w.up.append(beast_walk(G, lambda u: (253.6 - .3 * u, -6.9 + 4.7 * u), 1., lambda u: .5 * float(ss(.2, .7, u)), lambda u: .05, g)); G2 = dup(G.o); G2.scale = (.84,) * 3
    w.up.append(lambda t, S: (setattr(G2, 'location', (G.o.location.x + 1.7, G.o.location.y - 2.9, g(G.o.location.x + 1.7, G.o.location.y - 2.9))), setattr(G2, 'rotation_euler', G.o.rotation_euler)))
    m = [(An.Man('m_yel'), 246.2, 1.25, -.12, 1.3, 0.), (An.Man('m_white', 'c_blue' if 'c_blue' in M else 'm_blue'), 247.4, -1.55, .12, 1.7, .4), (An.Man('m_red'), 249.6, 2.75, -.25, 2.0, .7)]
    def men(t, S):
        for i, (o, x, y, a, v, p) in enumerate(m): d = v * S['u']; o.update(d / .355 + p, 'back'); X = x - math.cos(a) * d; Y = y - math.sin(a) * d; o.o.location = (X, Y, g(X, Y)); o.o.rotation_euler = (0, 0, a + .05 * math.sin(2 * t + i))
    w.up.append(men); q = np.random.RandomState(5); mb = MB()
    for i, (x, y, r, l) in enumerate(((250.5, 5.3, .34, 6.), (250.9, 6.1, .30, 6.4), (250.7, 5.75, .28, 5.8))): z = g(x, y) + r + (.5 if i == 2 else 0); mb.cyl((x - l / 2, y - .5, z), (x + l / 2, y + .5, z), r, M['bark'], 12); [mb.cyl((x + s * l / 2, y + s * .5, z), (x + s * (l / 2 + .01), y + s * .501, z), r * .93, M['wood'], 12) for s in (-1, 1)]
    for x, y, a in ((248.6, .2, .9), (247.5, -2.7, 2.2)): z = g(x, y); c, s = math.cos(a), math.sin(a); mb.cyl((x, y, z + .05), (x + 1.1 * c, y + 1.1 * s, z + .06), .02, M['wood'], 6); mb.box((x + 1.25 * c, y + 1.25 * s, z + .05), (.32, .26, .03), M['steel_dark'], a)
    for x, y in ((253, 4.2), (248.5, -3.6)): z = g(x, y); mb.cyl((x, y, z), (x, y, z + 2.3), .03, M['white'], 6); mb.add([(x, y, z + 2.3), (x, y, z + 1.85), (x, y - .6, z + 2.1)], [(0, 1, 2)], M['rang_r'])
    mb.box((340, 0, FZ - .12), (172, 9.6, .3), M['laterite']); mb.obj('site'); R = rocks(6, 9)
    for i in range(70): x, y = q.uniform(240, 257), q.uniform(-7.5, 7.5); o = dup(R[i % 6], (x, y, g(x, y)), q.uniform(0, 6)); o.scale = (q.uniform(.04, .17),) * 3
def set_W(w):
    """the herd: gaur with calves and a few chital cross the unfinished line, work stands still"""
    import animals as An, machines as K; w.clip_track(-1000); g = lambda x, y: float(height(x, y, 1.)) + .02; q = np.random.RandomState(11); hd = -2.22; c, s = math.cos(hd), math.sin(hd); H = []
    B = [An.Beast('gaur', i) for i in range(3)]; D = [An.Beast('chital', i) for i in range(2)]
    # (along the march, across, scale, kind): bulls lead, calves keep beside the cows, chital trot on the near flank
    G = [(0, 0, 1.06, 0), (-1.3, 2.4, .98, 1), (-3.4, -1.0, 1., 2), (-4.3, 1.5, .55, 0), (-5.2, 3.3, .96, 0), (-6.6, -.6, 1.03, 1), (-7.6, 1.7, .97, 2), (-8.2, 4.4, 1., 1), (-9.4, .3, .5, 2), (-10.4, -1.7, .98, 0), (-11.2, 2.7, 1.02, 1), (-13.2, .6, 1., 2), (-13.8, 4.0, .95, 0), (-15.6, -1.0, 1., 1), (-16.4, 2.4, .97, 2)]
    A = [(2.0, 5.6, .98, 0), (.3, 7.0, .92, 1), (-1.9, 6.2, .95, 1), (-3.6, 7.8, .9, 0), (-6.0, 7.0, .97, 1), (1.2, -3.3, .97, 0), (-.9, -4.3, .9, 1), (-3.4, -3.6, 1., 1), (-5.0, -4.6, .62, 0)]
    for kind, L, P in ((0, G, B), (1, A, D)):
        for a, b, k, j in L: o = dup(P[j].o); o.scale = (k,) * 3; H.append((o, a, b, kind))
    for b in B + D: b.o.location = (0, 0, -900)
    X0, Y0 = -243.4, 4.2; vg, vd = 1.45, 1.45
    def f(t, S):
        tt = S['u'] * SH['W'][0]
        for i, b in enumerate(B): b.pose(vg * tt / b.c['stride'] + .31 * i, 1., .16 * math.sin(.9 * t + 2 * i), .12 + .07 * math.sin(1.1 * t + i), t + 2 * i)
        for i, b in enumerate(D): b.pose(vd * tt / b.c['stride'] + .4 * i, 1., .35 * math.sin(1.3 * t + 2.4 * i), .05 * math.sin(1.7 * t), 2 * t + i)
        for o, a, b, kind in H: d = a + vg * tt; b_ = b + .25 * math.sin(.35 * d + b); x = X0 + c * d + s * b_; y = Y0 + s * d - c * b_; o.location = (x, y, max(g(x, y), g(x + c * .5, y + s * .5) - .12)); o.rotation_euler = (0, 0, hd + .08 * math.sin(.35 * d + b))
    w.up.append(f); E = K.excavator(); E['base'].location = (-254.5, 7.2, g(-254.5, 7.2)); E['base'].rotation_euler = (0, 0, -.5); K.dig(E, .12); T = K.tipper(); T.location = (-266, 3.2, g(-266, 3.2)); T.rotation_euler = (0, 0, .1)
    m = [(An.Man('m_yel'), -250.6, 2.6, .25, 0.), (An.Man('m_white', 'm_blue'), -251.8, .8, .3, .4), (An.Man('m_red'), -251.5, 4.4, .1, .7)]
    def men(t, S):
        for i, (o, x, y, a, p) in enumerate(m): d = .6 * S['u'] * 2; o.update(d / .355 + p, 'back'); X = x - math.cos(a) * d; Y = y - math.sin(a) * d; o.o.location = (X, Y, g(X, Y)); o.o.rotation_euler = (0, 0, a)
    w.up.append(men)
    # red dust at the hooves
    s_ = Sh('dust'); lw = s_.n('ShaderNodeLayerWeight', {0: .35}).outputs[1]; al = s_.math('MULTIPLY', s_.math('POWER', s_.math('SUBTRACT', 1., lw), 2.2), .13); M['dust'] = s_.out(s_.n('ShaderNodeMixShader', {0: al, 1: s_.n('ShaderNodeBsdfTransparent').outputs[0], 2: s_.bsdf((.62, .36, .22), 1.)}).outputs[0]); mb = MB(); An.ell(mb, (0, 0, 0), (1, 1), M['dust'], (0, 0, 1), 16); pf = mb.obj('puff'); pf.location = (0, 0, -900); pf.visible_shadow = False; PF = [(dup(pf), i % len(H), q.rand(), q.uniform(-.6, .6)) for i in range(30)]
    for p in PF: p[0].visible_shadow = False
    def dust(t, S):
        tt = S['u'] * SH['W'][0]
        for o, i, p, r in PF: v = (tt / 1.6 + p) % 1; a, b = H[i][1:3]; d = a + vg * (tt - v * 1.6) - .4; x = X0 + c * d + s * (b + r); y = Y0 + s * d - c * (b + r); k = (.25 + .75 * v) * float(ss(0, .15, v) * ss(1, .6, v)) + .001; o.location = (x, y, g(x, y) + .15 + .5 * v); o.scale = (k, k, k * .7)
    w.up.append(dust)
def set_R(w):
    """climate: the river comes up in the monsoon and tears through the pier works"""
    import animals as An; w.monsoon(); w.clip_track(-1000); FL = 1.7; [vis(o, 0) for o, a, b in w.spans]; q = np.random.RandomState(4); tops = [44, 44, 40, 30, 15.5, 24, 34, 40, 44]
    for (o, V, z0), h in zip(w.piers, tops): W_ = V.copy(); W_[:, 2] = np.minimum(W_[:, 2], h); setco(o, W_)
    rb = MB()
    for i in (3, 4, 5): x = PIERS[i]; d = TZ - tops[i]; sx, sy = np.interp(d, [4, 64], [2.7, 4.6]) / 2 - .25, np.interp(d, [4, 64], [4.4, 8.4]) / 2 - .25; [rb.cyl((x + a * sx, y, tops[i] - .3), (x + a * sx, y, tops[i] + 2.2), .035, M['girder'], 4, caps=False) for a in (-1, 1) for y in np.linspace(-sy, sy, 12)]; [rb.box((x + a * (sx + .55), 0, tops[i] - 1.7), (.12, 2 * sy + 1.4, 3.), M['ply']) for a in (-1, 1)]; [rb.box((x, a * (sy + .55), tops[i] - 1.7), (2 * sx + 1.2, .12, 3.), M['ply']) for a in (-1, 1)]
    rb.obj('rebar')
    s = Sh('flood'); A_ = s.attr('adv', 'Vector'); n = s.noise(s.scale(A_, (.22, .10, 1)), 1., 6, .66, dist=.8); n2 = s.noise(s.scale(A_, (.9, .5, 1)), 1., 5, .7); f = s.smooth(s.math('ADD', n, s.math('MULTIPLY', s.attr('foam'), .20)), .57, .74); c = s.mix(n2, (.135, .070, .030), (.26, .150, .072)); c = s.mix(s.math('MULTIPLY', f, .6), c, (.50, .39, .27)); M['flood'] = s.out(s.bsdf(c, .24, nrm=s.bump(n2, .8, .5), spec=.5))
    xs = np.arange(-60, 74, .9); ys = np.arange(-190, 260, 1.5); X, Y = np.meshgrid(xs, ys); o = raw_mesh('flood', np.stack([X, Y, 0 * X + FL], -1).reshape(-1, 3), grid_faces(len(ys), len(xs)), M['flood'], True, {'adv': (np.zeros((X.size, 3)), 'FLOAT_VECTOR'), 'foam': (np.zeros(X.size), 'FLOAT')}); v = 7.5
    dp = lambda x, y: ss(5.2, 2., np.hypot((x - 0) / 1., (y - 5.5) / 1.4))                     # bow wave on the upstream face of the pier
    wake = np.clip(np.exp(-(X / (3.2 + .10 * np.maximum(-Y, 0)))**2) * ss(4, -2, Y) * ss(-70, -8, Y) + dp(X, Y), 0, 1)
    def surf(x, y, t): return FL + .85 * fbm(x / 11, (y + v * t) / 15, 3, 3) + .38 * fbm(x / 3.6, (y + v * 1.1 * t) / 4.6, 3, 13) + 1.5 * dp(x, y)
    def flow(t, S): Z = surf(X, Y, t) + wake * .35 * fbm(X / 1.6, (Y + 5 * t) / 2.2, 3, 23); setco(o, np.stack([X, Y, Z], -1).reshape(-1, 3)); at = o.data.attributes; at['adv'].data.foreach_set('vector', np.stack([X, Y + v * t, 0 * X], -1).astype(np.float32).ravel()); at['foam'].data.foreach_set('value', np.clip(wake + ss(.25, .7, (Z - FL)) * .7, 0, 1).astype(np.float32).ravel())
    w.up.append(flow); D = []                                         # logs, drums, a torn-out tree
    lg = MB(); lg.cyl((-3, 0, 0), (3, 0, 0), .32, M['bark'], 10, r1=.24); lg = lg.obj('log'); dr = MB(); dr.cyl((-.45, 0, 0), (.45, 0, 0), .30, M['m_or'], 14); dr = dr.obj('drum'); pl = MB(); [pl.box((0, .3 * i, 0), (3.2, .26, .06), M['ply']) for i in range(-3, 4)]; pl = pl.obj('pallet'); [setattr(a, 'location', (0, 0, -900)) for a in (lg, dr, pl)]
    for i in range(30): D.append((dup([lg, dr, pl][i % 3]), q.uniform(-22, 24), q.uniform(-60, 78), q.uniform(0, 6), q.uniform(-.5, .5)))
    D.append((dup(w.T[1]), -13., 34., 1.2, .12)); D[-1][0].scale = (.9,) * 3; D.append((dup(w.T[3]), 13., 52., 2.2, -.1))
    def drift(t, S):
        tt = S['u'] * SH['R'][0]
        for i, (a, x, y, r, dr_) in enumerate(D):
            y1 = y - v * .82 * tt; x1 = x + 1.1 * math.sin(.5 * tt + i); x1 = x1 + np.sign(x1 + .01) * 4.6 * float(ss(12, 3, abs(y1 - 1)) * ss(5.5, 0, abs(x1))); a.location = (x1, y1, float(surf(np.array([x1]), np.array([y1]), t)[0]) - (.05 if i < 30 else 1.)); a.rotation_euler = (.12 * math.sin(3 * t + i), .10 * math.sin(2.3 * t + 2 * i) + (0 if i < 30 else 1.42), r + dr_ * tt)
    w.up.append(drift); tw = MB(); H = 15.                               # staging beside the pier gives way
    for x in (-1.3, 1.3):
        for y in (-1.3, 1.3): tw.cyl((x, y, 0), (x, y, H), .10, M['steel'], 6)
    for i in range(7):
        z = i * 2.1; [tw.cyl(a, b, .065, M['steel'], 5) for a, b in (((-1.3, -1.3, z), (1.3, -1.3, z + 2.1)), ((1.3, 1.3, z), (-1.3, 1.3, z + 2.1)), ((-1.3, 1.3, z), (-1.3, -1.3, z + 2.1)), ((1.3, -1.3, z), (1.3, 1.3, z + 2.1)))]; [tw.cyl(a, b, .065, M['steel'], 5) for a, b in (((-1.3, -1.3, z), (1.3, -1.3, z)), ((-1.3, 1.3, z), (1.3, 1.3, z)), ((-1.3, -1.3, z), (-1.3, 1.3, z)), ((1.3, -1.3, z), (1.3, 1.3, z)))]
        if i % 2: tw.box((0, 0, z), (2.9, 2.9, .07), M['ply'])
    tw = tw.obj('staging')
    def fall(t, S): e = float(np.clip((S['u'] - .22) / .56, 0, 1))**2.2; tw.location = (-5.4, -1.5 - 5 * e, FL - 2.2 - 1.6 * e); tw.rotation_euler = (1.50 * e + .012 * math.sin(9 * t) * (1 - e), -.10 * e, .15 * e)
    w.up.append(fall); g = lambda x, y: float(height(x, y, 1.)); T_ = [(An.Man(h, c), x, y) for h, c, x, y in (('m_yel', 'rang_y', -34.6, -13.0), ('m_white', 'rang_y', -36.2, -13.8), ('m_yel', 'hiviz', -37.8, -14.6), ('m_red', 'rang_y', -39.4, -15.4))]; a = .47
    def men(t, S):
        for i, (o_, x, y) in enumerate(T_): d = .7 * S['u'] + .06 * math.sin(3 * t + i); o_.update(.8 * t + .2 * i, 'pull'); X_, Y_ = x - d * math.cos(a), y - d * math.sin(a); o_.o.location = (X_, Y_, g(X_, Y_)); o_.o.rotation_euler = (0, 0, a - .15)
    w.up.append(men); rp = MB(); rp.tube([(i, 0, 0) for i in range(14)], .045, M['rang_w'], 6); rp = rp.obj('rope'); br = MB(); br.box((0, 0, .2), (7., 3.4, .9), M['girder']); br.box((0, 0, .70), (7.2, 3.6, .12), M['ply']); br.box((-1.5, .4, 1.4), (1.6, 1.4, 1.3), M['m_yel']); [br.cyl((x, y, .7), (x, y, 1.7), .04, M['steel'], 5) for x in (-3.3, 0, 3.3) for y in (-1.6, 1.6)]; br = br.obj('pontoon')
    def rope(t, S):
        bx, by = -19 + .5 * math.sin(1.3 * t), -5.5 - 3. * S['u']; bz = float(surf(np.array([bx]), np.array([by]), t)[0]); br.location = (bx, by, bz); br.rotation_euler = (.09 * math.sin(2.1 * t), .07 * math.sin(1.7 * t + 1), 1.0 + .12 * math.sin(t)); e = T_[-1][0].o.location; h0 = np.array([e.x - .3, e.y - .3, e.z + .95]); f = T_[0][0].o.location; h1 = np.array([f.x + .25, f.y + .2, f.z + 1.0]); h2 = np.array([bx - 1.6, by - 2.4, bz + .75]); u = np.linspace(0, 1, 14); P = np.array([lerp(h0, h1, k / .3) if k < .3 else lerp(h1, h2, (k - .3) / .7) - np.array([0, 0, .5 * 4 * ((k - .3) / .7) * (1 - (k - .3) / .7)]) for k in u]); m = MB(); m.tube(P, .045, M['rang_w'], 6); setco(rp, np.vstack(m.v))
    w.up.append(rope)
def set_N(w):
    import people; people.paints(); x0, x1 = -760., -622.; PT = TZ + .78; mb = MB(); L = x1 - x0; xm = (x0 + x1) / 2
    mb.box((xm, -6.2, PT - 1.1), (L, 8.8, 2.2), M['platform']); mb.box((xm, -1.92, PT - .02), (L, .4, .08), M['rang_y']); mb.box((xm, -1.78, PT - .5), (L, .1, 1.), M['laterite'])
    # canopy on steel posts
    for x in np.arange(-738, -656, 7.): mb.cyl((x, -8.2, PT), (x, -8.2, PT + 4.1), .1, M['paint_red'], 8); mb.cyl((x, -8.2, PT + 3.), (x, -5., PT + 4.05), .06, M['paint_red'], 6)
    V = [(-742, -11, PT + 3.7), (-652, -11, PT + 3.7), (-652, -4.2, PT + 4.5), (-742, -4.2, PT + 4.5)]; mb.add(V + [(a, b, c + .12) for a, b, c in V], [(3, 2, 1, 0), (4, 5, 6, 7), (2, 3, 7, 6), (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)], M['roof']); mb.box((-697, -4.2, PT + 4.36), (90, .1, .4), M['rang_y'])
    mb.obj('platform'); h = props.house('stn', M, 'plaster_ochre', 22., 7., 3.4, 1, 3)
    for o in h: o.location = (-690, -15.8, FZ + .3); o.rotation_euler.z = math.pi
    for x, d in ((-718, 1), (-662, 2)):
        for o in props.house(f'h{d}', M, ['plaster_white', 'plaster_blue', 'plaster_pink'][d], 9., 6., 2.9, 1, d): o.location = (x, -17.5, FZ + .2); o.rotation_euler.z = math.pi
    for i, (x, y) in enumerate(((-735, 27), (-712, 31), (-684, 28), (-655, 33), (-770, 30))):
        for o in props.house(f'v{i}', M, ['plaster_white', 'plaster_pink', 'plaster_ochre', 'plaster_blue'][i % 4], 8., 5.6, 2.8, 1 + i % 2, i): o.location = (x, y, FZ + .1); o.rotation_euler.z = .2 * (-1)**i
    q = np.random.RandomState(12)
    for i in range(46): x, y = q.uniform(-800, -640), q.choice([-1, 1]) * q.uniform(20, 46); y = y if y > 0 else y - 4; o = dup(w.PL[i % 2], (x, y, FZ - .2), q.uniform(0, 6)); o.scale = (q.uniform(.8, 1.1),) * 3
    b = MB(); [b.cyl((-670.1, -7.4 + s * 1.9, PT), (-670.1, -7.4 + s * 1.9, PT + 6.4), .08, M['steel'], 8) for s in (-1, 1)]; b.box((-670.15, -7.4, PT + 5.5), (.08, 4.2, 1.72), M['steel_dark']); b.obj('nb'); picture((-670.08, -7.4, PT + 5.5), (0, 1, 0), (0, 0, 1), 4.05, 'station', .15)
    # welcome arch over the line
    a = MB(); xa = -668.; [a.cyl((xa, y, FZ), (xa, y, TZ + 9.6), .13, M['paint_red'], 10) for y in (-2.9, 4.2)]; a.box((xa, .65, TZ + 9.5), (.3, 7.4, .22), M['paint_red']); a.box((xa - .03, .65, TZ + 8.35), (.08, 5.9, 2.2), M['rang_y'])
    for y in (-2.9, 4.2): props.garland(a, [(xa + .17 * math.cos(9 * u), y + .17 * math.sin(9 * u), TZ + 9.4 - 8.4 * u) for u in np.linspace(0, 1, 60)], M, .085, .13)
    a.obj('arch'); picture((xa + .06, .65, TZ + 8.35), (0, 1, 0), (0, 0, 1), 5.75, 'banner', .2); g = MB(); [props.garland(g, [(xa + .2, lerp(-2.9, 4.2, (i + v) / 6), TZ + 9.6 - .7 * 4 * v * (1 - v) * .5) for v in np.linspace(0, 1, 9)], M, .075, .12) for i in range(6)]
    for i, x in enumerate(np.arange(-738, -656, 7.)): props.garland(g, [(x + 7 * v, -4.1, PT + 4.2 - .8 * 4 * v * (1 - v) * .6) for v in np.linspace(0, 1, 14)], M, .07, .14)
    g.obj('gar'); Pl = []
    for i in range(230): x = -742 + 94 * q.rand()**.8; y = -2.75 - 4.8 * q.rand()**1.5; Pl.append((x, y, PT, .9 + .5 * q.rand() if x < -660 else 2.6))
    for i in range(330): x = -742 + 100 * q.rand()**.8; y = 4.9 + 6.5 * q.rand()**1.7; Pl.append((x, y, float(FZ) + .03, -1.1 - .5 * q.rand()))
    keep = []
    for p in Pl:
        if all((p[0] - k[0])**2 + (p[1] - k[1])**2 > .40 for k in keep) and not (p[1] < 0 and any(abs(p[0] - x) < .3 and abs(p[1] + 8.2) < .3 for x in np.arange(-738, -656, 7.))) and p[0] < -645: keep.append(p)
    C = people.Crowd(keep); w.up.append(lambda t, S: C.up(t)); fl = [people.Cloth((x, y, z), 1.5, h) for x, y, z, h in ((-655., 5.4, FZ, 6.2), (-676, 5.2, FZ, 6.4), (-694, 5.2, FZ, 6.2), (-658, -9.6, PT, 5.2))]; w.up.append(lambda t, S: [f.up(t) for f in fl])
    # petals thrown over the engine
    P_ = q.rand(420, 6); pt = raw_mesh('petal', np.zeros((1680, 3)), np.arange(1680).reshape(-1, 4), M['marigold_o'], False)
    def pet(t, S):
        a = (P_[:, 0] + t * (.16 + .10 * P_[:, 1])) % 1; x = -690 + 44 * P_[:, 2]; y = -4.5 + 10.5 * P_[:, 3] + .3 * np.sin(3 * t + 9 * P_[:, 4]); z = TZ + 8.5 - 8.2 * a; c = np.stack([x, y, z], 1); r = 5 * t + 20 * P_[:, 5]; e1 = np.stack([np.cos(r), np.sin(r), .4 * np.sin(2 * r)], 1) * .055; e2 = np.stack([-np.sin(r) * .4, np.cos(r) * .4, np.cos(1.7 * r)], 1) * .055; setco(pt, np.stack([c - e1 - e2, c + e1 - e2, c + e1 + e2, c - e1 + e2], 1).reshape(-1, 3))
    w.up.append(pet); train(w, lambda u: -752 + 78 * (1 - (1 - min(u, 1.) * .86)**2) + (0 if u <= 1 else 3 * (u - 1)), 8, garland=True)
def set_O(w):
    w.light(30, 118, (1., .84, .64), 6.2, 1.6); w.bg.inputs[1].default_value = .8; set_haze(300, 4200, (.68, .65, .67), .66); train(w, lambda u: lerp(-108, 175, u), 13, 'electric')
