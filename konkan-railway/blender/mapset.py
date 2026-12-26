"""Relief map of the Konkan coast: 1 degree = 14 units, north = +y. Coast and stations from approximate latitudes and longitudes."""
from konkan import *
from scipy.interpolate import PchipInterpolator as Pch, CubicSpline
COAST = [(20.2, 72.72), (19.4, 72.77), (18.95, 72.82), (18.64, 72.87), (18.05, 73.01), (17.77, 73.10), (17.48, 73.19), (16.99, 73.28), (16.56, 73.33), (16.06, 73.46), (15.86, 73.63), (15.48, 73.80), (15.09, 73.92), (14.8, 74.11), (14.54, 74.31), (14.28, 74.44), (13.97, 74.53), (13.63, 74.67), (13.35, 74.70), (12.87, 74.84), (12.5, 74.98), (11.6, 75.4)]
ROUTE = [(18.44, 73.12), (18.08, 73.42), (17.72, 73.40), (17.53, 73.52), (17.19, 73.56), (16.99, 73.37), (16.65, 73.52), (16.27, 73.71), (15.90, 73.80), (15.59, 73.90), (15.27, 73.97), (15.02, 74.04), (14.80, 74.15), (14.43, 74.42), (13.98, 74.57), (13.64, 74.70), (13.34, 74.76), (12.96, 74.82)]
STA = [('roha', 18.44, 73.12), ('ratnagiri', 16.99, 73.37), ('madgaon', 15.27, 73.97), ('karwar', 14.80, 74.15), ('thokur', 12.96, 74.82)]
U = lambda la, lo: ((np.asarray(lo) - 73.9) * 13.5, (np.asarray(la) - 15.7) * 14.)
_c = np.array(COAST)[::-1]; _cf = Pch(_c[:, 0], _c[:, 1])
def coastx(y): return U(0, _cf(np.asarray(y) / 14. + 15.7))[0] + .9 * fbm(np.asarray(y) / 2.2, 0 * np.asarray(y), 4, 3) 
def mh(x, y):
    d = x - coastx(y); inl = 8.6 + 1.6 * fbm(y / 9, 0 * y + 3, 3, 7) + .8 * fbm(x / 3, y / 3, 3, 9); r = 1.9 + fbm(x / 1.1, y / 1.1, 4, 21)
    low = .22 + .55 * ss(1, 8, d) + .55 * np.maximum(fbm(x / 2.4, y / 2.4, 4, 11), 0) * ss(.4, 3, d); g = ss(-3.2, .4, d - inl); crest = np.exp(-((d - inl - .6) / 1.7)**2) * r * .62
    return np.where(d < 0, -.6 * ss(0, -1.2, d) - .05, low + g * (1.25 + .35 * fbm(x / 5, y / 5, 3, 13) + .55 * np.maximum(fbm(x / 1.6, y / 1.6, 4, 33) + .1, 0)) + crest)
class Map:
    def __init__(w):
        bpy.ops.wm.read_factory_settings(use_empty=True); w.sc = bpy.context.scene; w.up = []; w.pre = True; Konkan.setup(w); set_haze(125, 110, (.62, .78, .96), 1.0); import train; train.paints(); w.amb.inputs[1].default_value = 1.5
        xs = np.arange(-34, 46, .13); ys = np.arange(-75, 95, .16); X, Y = np.meshgrid(xs, ys); Z = mh(X, Y); gy, gx = np.gradient(Z, ys, xs); sl = np.hypot(gx, gy)
        s = Sh('mapland'); p = s.pos(); n = s.noise(p, 1.4, 5, .6); g = s.mix(n, (.030, .115, .018), (.16, .25, .045)); g = s.mix(s.math('MULTIPLY', s.attr('dry'), .85), g, s.mix(n, (.20, .20, .06), (.13, .17, .045))); g = s.mix(s.smooth(s.attr('rock'), .3, .8), g, s.mix(n, (.17, .11, .08), (.40, .31, .24))); g = s.mix(s.attr('sand'), g, (.72, .58, .38)); M['mapland'] = s.out(s.bsdf(g, .9, nrm=s.bump(s.noise(p, 5, 4, .65), .7, .06), spec=.2))
        dry = ss(9, 15, X - coastx(Y)); sand = ((X - coastx(Y)) < .28).astype(float); w.land = raw_mesh('map', np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1), grid_faces(len(ys), len(xs)), M['mapland'], True, {'dry': (dry.ravel(), 'FLOAT'), 'sand': (sand.ravel(), 'FLOAT'), 'rock': (ss(.8, 2.2, sl).ravel(), 'FLOAT')})
        s = Sh('mapsea'); p = s.pos(); c = s.mix(s.smooth(s.attr('d'), 0, 5.), (.02, .34, .36), (.003, .070, .17)); fo = s.math('MULTIPLY', s.smooth(s.attr('d'), .55, .05), s.smooth(s.noise(p, 3., 4, .6), .42, .6)); M['mapsea'] = s.out(s.bsdf(s.mix(fo, c, (.85, .92, .92)), .22, nrm=s.bump(s.noise(p, 3.2, 4, .6), .35, .08), spec=.5)); xs = np.arange(-120, 40, .4); ys = np.arange(-120, 130, .5); X, Y = np.meshgrid(xs, ys); raw_mesh('sea', np.stack([X.ravel(), Y.ravel(), 0 * X.ravel()], 1), grid_faces(len(ys), len(xs)), M['mapsea'], False, {'d': (np.clip(coastx(Y) - X, 0, 30).ravel(), 'FLOAT')})
        # route
        r = np.array([U(a, b) for a, b in ROUTE]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(r, axis=0).T))]; f = CubicSpline(L, r); l = np.linspace(0, L[-1], 700); q = f(l); q[:, 0] = np.maximum(q[:, 0], coastx(q[:, 1]) + .45); z = np.max([mh(q[:, 0] + a, q[:, 1] + b) for a in (-.35, 0, .35) for b in (-.35, 0, .35)], 0); z = np.convolve(np.pad(z, 9, 'edge'), np.ones(19) / 19, 'valid') + .22; w.P = np.c_[q, z]; w.l = l / l[-1]
        s = Sh('route'); M['route'] = s.out(s.bsdf((.85, .02, .01), .5, emit=(1., .05, .008), es=.9), haze=False); s = Sh('casing'); M['casing'] = s.out(s.bsdf((.95, .93, .88), .6, emit=(1, 1, 1), es=.05), haze=False)
        def strip(wd, dz, m): t = np.gradient(w.P[:, :2], axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; V = np.stack([np.c_[w.P[:, :2] + n * a * wd, w.P[:, 2] + dz] for a in (-1, 1)], 1).reshape(-1, 3); o = raw_mesh('strip', V, grid_faces(700, 2), M[m], False); return o, V
        w.st = [strip(.42, 0, 'casing'), strip(.28, .03, 'route')]
        import train; w.loco = train.diesel(); w.loco.scale = (.115,) * 3
        w.pins = []
        for k, la, lo in STA:
            i = int(np.argmin(np.hypot(*(w.P[:, :2] - np.array(U(la, lo))).T))); x, y, z = w.P[i]; mb = MB(); mb.cyl((0, 0, -.3), (0, 0, 2.6), .06, M['steel'], 8); mb.lathe((0, 0, 0), (0, 0, 1), [(0, .42), (.10, .42), (.12, .3)], M['paint_red'], 20); o = mb.obj('pin'); b = picture((0, -.04, 3.2), (1, 0, 0), (0, 0, 1), 4.3, 'm_' + k, .08); b.parent = o; o.location = (x, y, z); w.pins.append((o, w.l[i]))
        b = picture((0, 0, 0), (1, 0, 0), (0, 0, 1), 12., 'm_741', .12); w.km = b
        for k, x, y, wd, a in (('mh', 15.5, 21., 20, 0), ('goa', 12.5, -4.0, 11, 0), ('ka', 20., -21., 18, 0), ('sea', -16., -4., 19, 0)): g = picture((x, y, 6. if k != 'sea' else .12), (1, 0, 0), (0, .95, .30) if k != 'sea' else (0, 1, 0), wd, 'g_' + k, .2, True)
        T = [props.tree(f'mt{i}', i + 1, 8., 7., M['leaf' if i else 'leaf2'], M['bark'], 260, 7, 1.2) for i in range(2)]; R_ = np.random.RandomState(3); m = 90000; x = R_.uniform(-14, 30, m); y = R_.uniform(-50, 52, m); d = x - coastx(y); ok = (d > .5) & (d < 13) & (fbm(x / 2, y / 2, 3, 5) + .55 > R_.rand(m)); dr = np.hypot(x[:, None] - w.P[::6, 0], y[:, None] - w.P[::6, 1]).min(1); ok &= dr > .55; i = np.flatnonzero(ok)
        for j, o in enumerate(T): o.location = (0, 0, -900); a = i[j::2]; instancer(f'mf{j}', o, np.stack([x[a], y[a], mh(x[a], y[a]) - .02], 1), np.stack([0 * a, 0 * a, R_.uniform(0, 6.28, len(a))], 1), R_.uniform(.045, .085, len(a)))
    def update(w, t, S):
        k = S['p']; i = np.interp(k, w.l, np.arange(700)); n = int(i); H = np.array([np.interp(k, w.l, w.P[:, j]) for j in range(3)])
        for o, V in w.st: W_ = V.copy(); W_[2 * n + 2:] = np.repeat(W_[2 * n:2 * n + 2][None], (len(W_) - 2 * n - 2) // 2, 0).reshape(-1, 3) if 2 * n + 2 < len(W_) else W_[2 * n + 2:]; setco(o, W_)
        a, b = (np.array([np.interp(min(max(k + e, 0), 1), w.l, w.P[:, j]) for j in range(3)]) for e in (-.012, .012)); w.loco.location = H + [0, 0, .02]; w.loco.rotation_euler = Vector(b - a).to_track_quat('X', 'Z').to_euler()
        for o, l in w.pins: e = S.get('tt', 0) ; u = (k - l + .015) / .045; u = min(max(u, 0), 1); s = (1 - (1 - u)**3) * (1 + .25 * math.sin(math.pi * u)); o.scale = (max(s, .001) * S.get('ps', 1.),) * 3; o.rotation_euler = (-.95 * S.get('tt', 0), 0, 0)
        s = S.get('km', 0); w.km.location = (-13.2, -30, 5.); w.km.scale = (max(s, .001),) * 3; w.km.rotation_euler = (-1.1, 0, 0)
