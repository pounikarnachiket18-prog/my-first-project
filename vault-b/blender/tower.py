"""The eastern gopuram and the street in front of it. Front faces -x (east), y sideways, z up from the terrace, metres; about 35 m to the tips of the seven golden domes."""
import sys, os; D = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(D + p) for p in ('/../../kailasa/blender', '/../../village-dam/blender')]
from kit import *
import temple as TP, human as H, mesh as MS, props
rect = TP.rect; MB = MS.MB; RS = np.random.RandomState
def mats():
    materials(); f = PH
    s = N('stucco'); q = s.pos(); p = s.pos(.35); t = s.img(f'{f}/grey_plaster/Diffuse.jpg', p); g = s.n('RGBToBW', {0: t}); c = s.mix(s.ramp(g, .25, .62), (.52, .26, .040), (.74, .43, .085)); c = s.mix(s.ma('MULTIPLY', s.ramp(s.noise(s.pos((1.2, 1.2, .16)), 1., 5, .65), .50, .74), .55), c, (.40, .19, .04))
    ao = s.n('AmbientOcclusion', {'Distance': 1.1}, 1, samples=4); up = s.n('SeparateXYZ', {0: s.n('NewGeometry', out=1)}, 2); c = s.mix(s.ma('MULTIPLY', s.ramp(ao, .92, .30), .92), c, (.20, .065, .010)); c = s.mix(s.ma('MULTIPLY', s.ma('MULTIPLY', s.ramp(up, .55, .95), s.ramp(s.noise(q, .8, 5), .38, .62)), .55), c, (.78, .55, .22)); h = s.ma('ADD', s.img(f'{f}/grey_plaster/Displacement.jpg', p, False), s.ma('MULTIPLY', s.noise(q, 7., 5, .65), .8)); s.out(s.bsdf(c, .82, nrm=s.bump(h, .5, .03)))
    s = N('orange'); q = s.pos(); p = s.pos(.35); t = s.img(f'{f}/grey_plaster/Diffuse.jpg', p); g = s.n('RGBToBW', {0: t}); c = s.mix(s.ramp(g, .25, .62), (.66, .27, .04), (.84, .42, .09)); c = s.mix(s.ma('MULTIPLY', s.ramp(s.noise(s.pos((1.2, 1.2, .16)), 1., 5, .65), .50, .74), .55), c, (.40, .19, .04))
    ao = s.n('AmbientOcclusion', {'Distance': 1.1}, 1, samples=4); up = s.n('SeparateXYZ', {0: s.n('NewGeometry', out=1)}, 2); c = s.mix(s.ma('MULTIPLY', s.ramp(ao, .92, .30), .92), c, (.20, .065, .010)); c = s.mix(s.ma('MULTIPLY', s.ma('MULTIPLY', s.ramp(up, .55, .95), s.ramp(s.noise(q, .8, 5), .38, .62)), .55), c, (.84, .52, .18)); h = s.ma('ADD', s.img(f'{f}/grey_plaster/Displacement.jpg', p, False), s.ma('MULTIPLY', s.noise(q, 7., 5, .65), .8)); s.out(s.bsdf(c, .82, nrm=s.bump(h, .5, .03)))
    s = N('tiles'); q = s.pos(); w = s.attr('w'); c = s.mix(s.ramp(w, -.75, .75), (.24, .075, .034), (.40, .150, .066)); c = s.mix(s.ma('MULTIPLY', s.ramp(s.noise(q, .55, 6, .7), .46, .68), .75), c, (.075, .050, .036)); c = s.mix(s.ma('MULTIPLY', s.ramp(s.noise(q, 3., 5, .7), .56, .74), .5), c, (.27, .22, .15)); c = s.mix(s.ma('MULTIPLY', s.ma('LESS_THAN', w, -.95), .72), c, (.022, .013, .009)); s.out(s.bsdf(c, .86, nrm=s.bump(s.noise(q, 26., 5, .7), .35, .012)))
    s = N('road'); q = s.pos(); p = s.pos(.16); f2 = PH + '/road_damaged_clean/'; t = s.img(f2 + 'Diffuse.jpg', p); w = s.attr('w'); c = s.mix(1., s.mix(.6, t, s.n('RGBToBW', {0: t})), (1.25, 1.12, .98), 'MULTIPLY'); g = s.mix(s.noise(q, 1.6, 6, .7), (.34, .23, .14), (.50, .37, .24)); c = s.mix(s.ma('MULTIPLY', s.ramp(w, -.6, .8), .9), c, g); c = s.mix(s.ma('MULTIPLY', s.ramp(s.noise(s.pos((.22, 1.3, 1.)), 1.1, 6, .7), .50, .75), .28), c, (.40, .31, .22)); c = s.mix(s.ma('MULTIPLY', s.ramp(s.noise(q, 1.3, 7, .75), .52, .72), .35), c, (.13, .10, .08)); s.out(s.bsdf(c, .9, nrm=s.bump(s.ma('ADD', s.img(f2 + 'Displacement.jpg', p, False), s.ma('MULTIPLY', s.noise(q, 14., 5, .7), .5)), .55, .025)))
    for n, c, r, m in (('ridge', (.30, .115, .055), .85, 0), ('canopy', (.80, .66, .36), .8, 0), ('pole', (.42, .38, .30), .6, .2), ('saffron', (.85, .20, .015), .7, 0), ('door0', (.055, .12, .13), .6, 0), ('door1', (.17, .075, .03), .6, 0), ('archst', (.60, .50, .40), .85, 0)): s = N(n); q = s.pos(); v = s.noise(q, 2.2, 5, .7); s.out(s.bsdf(s.mix(v, tuple(x * .60 for x in c), tuple(min(1, x * 1.25) for x in c)), r, m, s.bump(s.noise(q, 18., 5, .7), .3, .01)))
    s = N('pstone'); q = s.pos(); p = s.pos(.4); t = s.img(f'{f}/worn_rock_natural_01/Diffuse.jpg', p); ao = s.n('AmbientOcclusion', {'Distance': .6}, 1, samples=4); c = s.mix(1., s.mix(.5, t, s.n('RGBToBW', {0: t})), (1.15, .82, .56), 'MULTIPLY'); c = s.mix(s.ma('MULTIPLY', s.ramp(s.noise(s.pos((1, 1, .2)), 1.3, 6, .7), .46, .7), .6), c, (.10, .07, .045)); c = s.mix(s.ma('MULTIPLY', s.ramp(ao, .9, .3), .8), c, (.03, .018, .010)); s.out(s.bsdf(c, .88, nrm=s.bump(s.ma('ADD', s.img(f'{f}/worn_rock_natural_01/Displacement.jpg', p, False), s.noise(q, 6., 6, .7)), .6, .04)))
    s = N('steps'); p = s.pos(.4); q = s.pos(); up = s.n('SeparateXYZ', {0: s.n('NewGeometry', out=1)}, 2); c = s.mix(1., s.img(f'{f}/granite_wall/Diffuse.jpg', p), (.95, .66, .48), 'MULTIPLY'); c = s.mix(s.ramp(up, .4, .9), s.mix(.45, c, (.16, .075, .045)), s.mix(.4, c, (.55, .44, .34))); s.out(s.bsdf(c, .85, nrm=s.bump(s.img(f'{f}/granite_wall/Displacement.jpg', p, False), .5, .02)))
    s = N('lime'); q = s.pos(); t = s.img(f'{f}/damaged_plaster/Diffuse.jpg', s.pos(.22)); c = s.mix(.30, (.74, .69, .60), t); c = s.mix(s.ma('MULTIPLY', s.ramp(s.noise(s.pos((1, 1, .2)), .9, 5), .52, .75), .5), c, (.22, .19, .15)); s.out(s.bsdf(c, .9))
    s = N('water'); q = s.pos((1., .45, 1.)); h = s.ma('ADD', s.noise(q, .55, 3, .5), s.ma('MULTIPLY', s.noise(q, 2.6, 3, .55), .22)); s.out(s.bsdf((.012, .030, .024), .035, nrm=s.bump(h, .10, .22), **{'IOR': 1.33}))
    s = N('paving'); p = s.pos(.35); c = s.mix(1., s.img(f'{f}/granite_wall/Diffuse.jpg', p), (.66, .58, .48), 'MULTIPLY'); s.out(s.bsdf(c, .8, nrm=s.bump(s.img(f'{f}/granite_wall/Displacement.jpg', p, False), .6, .03)))
    for n, c, r in (('palmleaf', (.055, .115, .022), .42), ('palmbark', (.20, .155, .11), .9), ('clay', (.25, .13, .04), .7), ('leafd', (.035, .080, .016), .6), ('woodd', (.10, .05, .025), .6), ('glow', (1, .6, .3), 1)): s = N(n); v = s.noise(s.pos(), 1.4, 4); s.out(s.n('Emission', {0: (1., .52, .20), 1: .22}) if n == 'glow' else s.bsdf(s.mix(v, tuple(x * .65 for x in c), tuple(x * 1.35 for x in c)), r))
    s = N('kgold'); s.out(s.bsdf((.62, .33, .07), .28, 1.))
def inst(o, at, sc=1., rz=0.): q = bpy.data.objects.new('i', o.data); q.location = at; q.scale = (sc,) * 3; q.rotation_euler = (0, 0, rz); bpy.context.scene.collection.objects.link(q); return q
def tower():
    """measured from a photograph taken in the eastern street: about 38 m wide at the first cornice, 31 m at the roof"""
    st, gr = M['stucco'], M['pstone']; figs = []; r = RS(3); FR = (-1, 0, 0); Y_, Z_ = (0, 1, 0), (0, 0, 1)
    for i in range(4): V, F = H.flat(H.deity(i)); figs.append(MS.raw_mesh(f'fig{i}', V, F, st, True)); figs[-1].location = (0, 0, -500)
    fig = lambda i, x, y, z, h, rz=math.pi: inst(figs[int(i) % 4], (x, y, z), h / 2.05, rz + r.uniform(-.7, .7))
    N = {k: RL.nasi(w, h, s, d) for k, w, h, s, d in (('big', 3.0, 4.1, .022, .9), ('mid', 2.4, 2.9, .022, .7), ('sm', 1.05, 1.55, .018, .4), ('ti', .62, .80, .018, .25))}; P0 = {k: relief('n' + k, R, 'stucco', (0, 0, 0), Y_, Z_, FR, .0, True) for k, R in N.items()}
    for o in P0.values(): o.location = (0, 0, -600)
    nas = lambda k, x, y, z, s=1.: inst(P0[k], (x, y, z), s)
    # stone storey
    zb = 11.4; mb = MB(); W0, D0 = 19.3, 10.; TP.sweep(mb, rect(-D0, D0, -W0, W0), TP.BASE(0, 2.6), gr); mb.box((0, 0, 6.9), (2 * D0 - .6, 2 * W0 - .6, 9), gr); TP.sweep(mb, rect(-D0 + .2, D0, -W0 + .2, W0 - .2), TP.EAVE(6.1, .7), gr); TP.sweep(mb, rect(-D0 + .1, D0, -W0 + .1, W0 - .1), TP.EAVE(zb - 1.0, 1.0), st)
    for sg in (-1, 1):
        for y in np.linspace(6.8, W0 - .7, 9):
            for z0, z1 in ((2.6, 6.1), (6.9, 10.4)): TP.pillar(mb, (-D0 + .15, sg * y, z0), z1 - z0, .22, gr)
        for y in np.linspace(6.8, W0 - .7, 9)[:-1] + .74: [mb.box((-D0 + .1, sg * y, z0 + 1.35), (.35, .85, 2.6), gr) for z0 in (2.7, 7.0)]; [fig(y * 3 + z0, -D0 - .16, sg * y, z0, 2.3) for z0 in (2.75, 7.0)]
    mb.obj('base', bevel=.02)
    # five carved storeys
    z = zb; HT = [3.62, 3.72, 3.48, 3.24, 3.05]; WD = [19.6, 18.2, 17.0, 16.1, 15.5]; DP = [9.8, 9.35, 8.95, 8.6, 8.3]
    for i, (h, w, d) in enumerate(zip(HT, WD, DP)):
        mb = MB(); top = i == 4; xf = -d; ST = TP.EAVE(z + .86 * h, .13 * h); TP.sweep(mb, rect(-d + .5, d - .5, -w + .5, w - .5), [(z - .2, 0), (z + .9 * h, 0)], st)
        TP.sweep(mb, rect(-d, d, -w, w), [(z, .0), (z + .05 * h, .06), (z + .10 * h, .02), (z + .10 * h, -.2)], st); TP.sweep(mb, rect(-d + .22, d - .22, -w + .22, w - .22), [(a_, o_ * .80) for a_, o_ in ST], st)
        lo = .52 if not top else .80; TP.sweep(mb, rect(-d + .22, d - .22, -w + .22, w - .22), TP.EAVE(z + lo * h, .055 * h), st); wn = .60
        # projecting centre bay with its window
        for q in (2.05, 4.15): TP.sweep(mb, rect(xf - (.75 if q < 3 else .35), 0, -q, q), [(z, .08), (z + .08 * h, .10), (z + .10 * h, 0), (z + .80 * h, 0)] + [(a_, o_ * .8) for a_, o_ in TP.EAVE(z + .80 * h, .16 * h)], st)
        xc = xf - .75; mb.box((xc - .01, 0, z + .46 * h), (.06, 2 * wn, .54 * h), M['dark']); [mb.box((xc - .06, s * (wn + .06), z + .46 * h), (.22, .12, .58 * h), st) for s in (-1, 1)]; TP.sweep(mb, rect(xc - .25, xc + .2, -wn - .5, wn + .5), TP.EAVE(z + .74 * h, .06 * h), st); mb.box((xc - .22, 0, z + .13 * h), (.4, 2.9, .10), st); mb.box((xc - .01, 0, z + .40 * h), (.10, .035, .4 * h), M['woodd'])
        for y in np.linspace(-1.4, 1.4, 11): mb.lathe((xc - .33, y, z + .15 * h), (xc - .33, y, z + .3 * h), [(0, .05), (.1, .09), (.2, .03)], st, 7, False)
        for s in (-1, 1):
            fig(i + 1, xc - .28, s * 1.12, z + .16 * h, .56 * h); [TP.pillar(mb, (xc - .1, s * y, z + .10 * h), .70 * h, .10, st) for y in (.86, 1.45, 1.92)]; [TP.pillar(mb, (xf - .45, s * y, z + .10 * h), .42 * h, .085, st) for y in np.linspace(2.25, 4.0, 6)]; [fig(k_ + i, xf - .52, s * y, z + .11 * h, .37 * h) for k_, y in enumerate(np.linspace(2.42, 3.85, 5))]
            if not top: TP.sala(mb, (xf - .30, s * 3.1, z + .54 * h), 1.95, 1.0, .40 * h, 1, st)
            else: [fig(k_, xf - .6, s * y, z + .53 * h, .36 * h) for k_, y in enumerate((2.5, 3.1, 3.7))]
            # wing: dense wall below, shrine roofs above
            ys = np.arange(4.45, w - .1, .52); lowh = (.40 if not top else .66) * h
            for k_, y in enumerate(ys): dp = .16 * (((y - 4.4) % 3.1) < 1.6); TP.pillar(mb, (xf - .05 - dp, s * y, z + .10 * h), lowh, .075, st); (k_ % 2 == 0 or not top) and fig(k_ * 3 + i + (s > 0) + (y * 7) % 3, xf - .20 - dp, s * (y + .26), z + .11 * h, lowh * (.82 if not top else .9) * r.uniform(.85, 1.02))
            if not top:
                sh = w * .60; zz = z + .57 * h; e = xf - .02; TP.sala(mb, (e, s * sh, zz), 2.7, 1.15, .40 * h, 1, st); nas('ti', e - .62, s * sh, zz + .10 * h, 1.05)
                for f_ in (.315, .40, .475, .75, .83, .905): y = f_ * w; TP.kuta(mb, (e + .05, s * y, zz), .92, .36 * h, st, False); nas('ti', e - .50, s * y, zz + .10 * h, 1.25)
                for y in np.arange(4.6, w - .5, .62): fig(y * 5 + i, e - .30, s * y, zz - .02, .30 * h * r.uniform(.8, 1.05))
                TP.kuta(mb, (e + .15, s * (w - .50), zz), 1.25, .50 * h, st); fig(2 + s, xf - .1, s * (w - .15), z + .02, .55 * h, math.pi / 2 * (1 + (s < 0))); TP.kuta(mb, (-(WD[i + 1] - w) * 0 - d + .9, s * (WD[i + 1] + .45), z + .98 * h), .9, .30 * h, st, False)
            else: fig(2, xf - .9, s * (w - 1.9), z + .10 * h, 2.9); [nas('sm', xf - .3, s * y, z + .12 * h, 1.1) for y in (w * .60, w * .60)]
            for x in np.arange(-d + .5, d, 1.1): TP.pillar(mb, (x, s * (w + .02), z + .1 * h), .42 * h, .09, st); fig(x * 3 + 50, x + .5, s * (w + .12), z + .1 * h, .38 * h, s * math.pi / 2); (not top) and TP.kuta(mb, (x + .3, s * (w - .1), z + .57 * h), .9, .36 * h, st, False)
        for y in np.arange(-w + .4, w - .2, .74): abs(y) > 2.2 and nas('ti', xf - .02 - .36 * (abs(y) < 4.2), y, z + .875 * h, .50)
        mb.obj(f'tier{i}', bevel=.010); z += h
    # barrel roof: straight in the middle, its ridge sweeping up into horns
    L = 15.3; wd = 7.7; H0 = 3.9; mb = MB(); n = 45; Y = np.r_[np.linspace(-L, -9.5, 26), np.linspace(-9, 9, 40), np.linspace(9.5, L, 26)]; t = np.linspace(-.25, math.pi + .25, n); up = lambda y: 1.75 * np.clip((np.abs(y) - 9.4) / (L - 9.4), 0, 1)**2.1; P = np.zeros((len(Y), n, 3))
    for j, y in enumerate(Y): s_ = np.sin(t); P[j, :, 0] = np.sign(np.cos(t)) * np.abs(np.cos(t))**.62 * wd * .94 * (1 + .03 * np.sin(np.clip((abs(y) - 13.8) / 1.5, 0, 1) * math.pi)); P[j, :, 2] = z + .55 + np.sign(s_) * np.abs(s_)**.92 * H0 + np.clip(s_, 0, 1)**5 * up(y); P[j, :, 1] = y * (1 + .035 * np.clip(s_, 0, 1) * (abs(y) / L)**6)
    grid('barrel', P, np.zeros(P.shape[:2]), 'stucco'); TP.sweep(mb, rect(-8.2, 8.2, -L - .1, L + .1), TP.EAVE(z - .35, .9), st)
    for s in (-1, 1): E_ = P[0 if s < 0 else -1]; mb.add([tuple(v) for v in E_] + [(0, s * L, z)], [(a_, a_ + 1, n) for a_ in range(n - 1)], st); mb.tube(E_, .34, st, 10); [mb.tube([v + np.array([0, s * .06, 0]) + .30 * np.array([math.cos(t[a_]) * math.cos(a_ * 1.9 + f), s * math.sin(a_ * 1.9 + f) , math.sin(t[a_]) * math.cos(a_ * 1.9 + f)]) for a_, v in enumerate(E_)], .11, st, 6) for f in (0, 2.1, 4.2)]
    rz = lambda y: z + .55 + H0 + up(y); R_ = np.linspace(-L - .2, L + .2, 70)
    for dz, rr in ((-.62, .13), (.02, .16), (.16, .10)): [mb.tube([(s * (.55 if dz < 0 else .28) - (0 if dz > -.5 else s * -.9), y, rz(y) + dz) for y in R_], rr, st, 8) for s in (-1, 1)]
    for y in np.arange(-13, 13.1, .50): nas('ti', -1.9, y, rz(y) - .80, .85)
    for s in (-1, 1):                                                  # horns with their curling crest
        B = np.array([0, s * (L + .25), rz(L)]); mb.tube([B + (0, -s * 1.2, -.75), B + (0, -s * .3, -.1), B + (0, s * .25, .55), B + (0, s * .15, 1.15), B + (0, -s * .25, 1.45)], [.55, .60, .52, .40, .30], st, 12); mb.box(B + (0, -s * .15, 1.5), (.7, 1.1, .22), st); [mb.tube([B + (x, s * .2, -.3 - k_ * .55), B + (x * 1.3, s * .65, -.1 - k_ * .55), B + (x * 1.2, s * .7, .25 - k_ * .55)], [.2, .14, .04], st, 7) for x in (-.6, .6) for k_ in range(3)]; mb.tube([B + (0, 0, 1.5), B + (0, 0, 2.3)], .025, M['strap'], 5)
    for y in np.arange(-14.6, 14.7, .85): mb.tube([p * (1.006, 1, 1) + (0, y, 0) for p in np.stack([np.sign(np.cos(t)) * np.abs(np.cos(t))**.62 * wd * .945, 0 * t, z + .57 + np.sign(np.sin(t)) * np.abs(np.sin(t))**.92 * H0 * 1.003], 1)[26:42]], .035, st, 5)
    nas('big', -7.0, 0, z - .25, 1.); fig(0, -7.75, 0, z + .15, 1.7)
    for s in (-1, 1): nas('mid', -7.2, s * 9.4, z - .10); fig(1, -7.8, s * 9.4, z + .15, 1.1); [nas('sm', -7.2, s * y, z - .05, 1.05) for y in (12.1, 6.6, 4.7)]; fig(3, -7.9, s * 13.9, z, 1.9); [fig(k_, -7.8, s * y, z, .9) for k_, y in enumerate((2.3, 3.1, 5.6, 7.6, 11.0, 12.9))]
    mb.obj('roof', bevel=.01); pk = [(0, 0), (.34, 0), (.36, .08), (.20, .18), (.15, .30), (.30, .42), (.46, .58), (.48, .72), (.36, .88), (.16, .98), (.14, 1.05), (.33, 1.12), (.36, 1.20), (.20, 1.30), (.12, 1.42), (.20, 1.52), (.20, 1.60), (.09, 1.70), (.05, 1.95), (.012, 2.30), (0, 2.34)]
    for y in np.linspace(-9.2, 9.2, 7): lathe('kalasam', [(a_ * 1.35, b_ * 1.18) for a_, b_ in pk], 'kgold', (0, y, rz(0) + .1), 32, 4)
    print('tip', round(rz(0) + 2.4, 1)); porch(fig, nas)
def porch(fig, nas):
    gr, st = M['pstone'], M['stucco']; X, Z = (0, 1, 0), (0, 0, 1); F = (-1, 0, 0); mb = MB()
    for s in (-1, 1):
        for x in (-17.2, -13.6): TP.pillar(mb, (x, s * 3.0, 0), 9.6, .42, gr); TP.pillar(mb, (x, s * 5.7, 0), 7.4, .34, gr)
        q = fig(1 + s, -17.75, s * 3.0, 1.3, 2.2); q.material_slots[0].link = 'OBJECT'; q.material_slots[0].material = gr; mb.box((-15.4, s * 4.9, 7.75), (5.2, 3.6, .7), gr); TP.sweep(mb, rect(-18, -11, *sorted((s * 3.5, s * 6.7))), TP.EAVE(8.0, .7), gr)
        mb.box((-12.2, s * 10.4, 4.0), (3.4, 8.4, 8.0), M['lime']); [mb.box((-13.92, s * y, 5.2), (.08, 1.9, 1.5), M['dark']) or mb.box((-13.95, s * y, 5.2), (.10, .07, 1.5), M['woodd']) or mb.box((-13.98, s * y, 4.38), (.25, 2.1, .12), M['lime']) for y in (8.4, 11.6)]; mb.box((-13.93, s * 9.2, 1.25), (.08, 1.3, 2.5), M['woodd'])
        V = [(-15.1, s * 6.2, 9.9), (-15.1, s * 15.2, 8.1), (-9.6, s * 15.2, 9.9), (-9.6, s * 6.2, 11.1)]; mb.add([tuple(v) for v in V] + [(a, b, c - .35) for a, b, c in V], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], M['canopy'])
        lathe('deepam', [(.0, 0), (.42, 0), (.42, .2), (.16, .3)] + [q for k in range(9) for q in ((.05, .4 + k * .36), (.36 - .025 * k, .56 + k * .36), (.36 - .025 * k, .60 + k * .36), (.05, .62 + k * .36))] + [(.09, 3.8), (0, 4.1)], 'strap', (-18.6, s * 7.4, 0), 24, 3)
    mb.box((-15.0, 0, 10.0), (6.0, 8.0, .85), gr); TP.sweep(mb, rect(-18.1, -10, -4.1, 4.1), TP.EAVE(10.3, .9), gr); [mb.box((x, 0, 9.35), (.5, 7.4, .5), gr) for x in (-17.2, -13.6)]
    # inner wall with the round arch, voussoirs, deep lamp-lit passage
    R0, R1, zc = 2.05, 2.95, 4.3; a = np.linspace(0, math.pi, 30); x0 = -12.6; inn = [(-R0, 0)] + [(-R0 * math.cos(q), zc + R0 * math.sin(q)) for q in a] + [(R0, 0)]; out = [(-R1, 0)] + [(-R1 * math.cos(q), zc + R1 * math.sin(q)) for q in a] + [(R1, 0)]; n = len(inn)
    big = [(-3.4 if y < 0 else 3.4, 0) if k in (0, n - 1) else (max(-3.4, min(3.4, y * 1.45)), min(9.6, zc + (z_ - zc) * 1.8)) for k, (y, z_) in enumerate(out)]; mb.add([(x0, y, z_) for y, z_ in out + big], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], gr); mb.box((x0 + .3, 0, 8.8), (.4, 7, 1.6), gr)
    mb.add([(x0 - .28, y, z_) for y, z_ in inn + out], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], M['archst']); mb.add([(x0 - .28, y, z_) for y, z_ in out] + [(x0 + .1, y, z_) for y, z_ in out], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], M['archst']); mb.add([(x0 - .28, y, z_) for y, z_ in inn] + [(x0 + 14, y, z_) for y, z_ in inn], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], gr); mb.box((x0 + 14, 0, 3.4), (.1, 5, 7), M['dark']); mb.box((x0 + 13.8, 0, 1.7), (.1, 1.5, 3.2), M['glow'])
    for k in range(1, 15): q = math.pi * k / 15; c, s = math.cos(q), math.sin(q); mb.tube([(x0 - .29, -R0 * c, zc + R0 * s), (x0 - .29, -R1 * c, zc + R1 * s)], .018, M['dark'], 4)
    for y in np.arange(-1.9, 1.95, .20): mb.cyl((x0 + 2.6, y, 0), (x0 + 2.6, y, zc + math.sqrt(max(0, R0**2 - y * y))), .022, M['strap'], 6)
    [mb.box((x0 + 2.6, 0, z_), (.06, 4, .08), M['strap']) for z_ in (1.0, 2.6, 4.2)]
    # orange-gold stucco crown over the porch
    TP.sweep(mb, rect(-16.6, -9, -3.7, 3.7), [(11.2, .1), (11.5, .2), (11.6, 0), (13.2, 0)], M['orange']); TP.sweep(mb, rect(-16.6, -9, -3.7, 3.7), TP.EAVE(13.0, .6), M['orange']); mb.obj('porch', bevel=.015); C = RL.nasi(6.6, 6.0, .03, 1.3); relief('crown', C, 'orange', (-15.6, 0, 13.4), X, Z, F, 0, True); relief('crown2', C, 'orange', (-15.0, 0, 13.4), X, Z, (1, 0, 0), 0, True)
    for y in np.linspace(-3.2, 3.2, 8): q = fig(y * 2 + 9, -16.95, y, 11.6, 1.45); 
    for s in (-1, 1): [fig(k, -16.4, s * y, 13.7, h) for k, (y, h) in enumerate(((3.1, 1.7), (2.1, 1.3), (1.1, 1.3)))]; nas('mid', -15.5, s * 4.2, 11.5, .8)
    fig(0, -16.7, 0, 14.0, 2.1); [light((x0 + x, y, 3.4), 190., .10) for x, y in ((1., 0), (6., 0), (11., 0))]; light((-15.4, 0, 8.6), 60., .3)
    vilakku((-14.6, -2.0, 0), 1.9, 60.); vilakku((-14.6, 2.0, 0), 1.9, 60.)
def tiles(o, ux, uv, L, W, name='roof', st=.045, seed=0):
    """pitched roof of interlocking clay tiles as real geometry: o eave corner, ux along the eave, uv up the slope"""
    ux, uv = np.array(ux, float), np.array(uv, float); uv /= np.linalg.norm(uv); un = np.cross(ux, uv); un = un if un[2] > 0 else -un; r = RS(seed); X, Y = np.meshgrid(np.linspace(0, L, int(L / st) + 1), np.linspace(0, W, int(W / st) + 1)); tw, tl = .235, .34; j = (Y / tl).astype(int); u = X / tw + .5 * (j % 2); i = u.astype(int); f = u % 1; g = (Y / tl) % 1; T = r.uniform(-1, 1, (j.max() + 2, i.max() + 2)); t = T[j, i]; t2 = T[(j + 1) % len(T), i]
    H_ = .030 * (np.cos(f * 2 * math.pi)) + .040 * (1 - g) + .010 * t + .012 * t2 * (f - .5) - .05 * np.exp(-((f - .02) / .07)**2) + .04 * np.sin(X * .35 + seed) * np.sin(Y / W * math.pi); P = np.array(o, float) + X[..., None] * ux + Y[..., None] * uv + H_[..., None] * un; ed = (1 - g < .14) | (f < .09); return grid(name, P, np.where(ed, -1, t * .8), 'tiles')
def gable(mb, x0, x1, y0, y1, z, rise, ax, seed=0, front=None):
    """two tiled slopes; the ridge runs along axis ax ('x' or 'y')"""
    w = M['woodd']; o = .55
    if ax == 'x': ym = (y0 + y1) / 2; hb = (y1 - y0) / 2; L = x1 - x0; S_ = math.hypot(hb, rise); tiles((x0, y0, z), (1, 0, 0), (0, hb, rise), L, S_, seed=seed); tiles((x0, y1, z), (1, 0, 0), (0, -hb, rise), L, S_, seed=seed + 1); mb.tube([(x0, ym, z + rise + .05), (x1, ym, z + rise + .05)], .13, M['ridge'], 8); [mb.add([(x, y0 + .3, z - .02), (x, y1 - .3, z - .02), (x, ym, z + rise - .12)], [(0, 1, 2)], w) for x in (x0 + o, x1 - o)]; [mb.tube([(x, y0, z + .02), (x, ym, z + rise + .02), (x, y1, z + .02)], .07, M['ridge'], 6) for x in (x0, x1)]
    else: xm = (x0 + x1) / 2; hb = (x1 - x0) / 2; L = y1 - y0; S_ = math.hypot(hb, rise); tiles((x0, y0, z), (0, 1, 0), (hb, 0, rise), L, S_, seed=seed); tiles((x1, y0, z), (0, 1, 0), (-hb, 0, rise), L, S_, seed=seed + 1); mb.tube([(xm, y0, z + rise + .05), (xm, y1, z + rise + .05)], .13, M['ridge'], 8); [mb.add([(x0 + .3, y, z - .02), (x1 - .3, y, z - .02), (xm, y, z + rise - .12)], [(0, 1, 2)], w) for y in (y0 + o, y1 - o)]; [mb.tube([(x0, y, z + .02), (xm, y, z + rise + .02), (x1, y, z + .02)], .07, M['ridge'], 6) for y in (y0, y1)]
G = -2.2
def street():
    mb = MB(); pv, lm, wd = M['paving'], M['lime'], M['woodd']; mb.box((0, 0, -.2), (46, 60, .4), pv)
    for k in range(13): mb.box((-23.2 - .36 * k, -1.5, -.17 * (k + 1) - .4), (.36, 24, .8), M['steps'])
    for y in (-1.6, 1.6): [mb.cyl((-23 - .36 * k, y, -.17 * k - .1), (-23 - .36 * k, y, -.17 * k + .95), .025, M['strap'], 7) for k in range(0, 14, 3)]; mb.tube([(-22.6, y, .97), (-23, y, .95), (-27.4, y, -1.25), (-27.7, y, -1.3)], .03, M['strap'], 7)
    mb2 = MB(); mb2.box((60, 0, G - .35), (700, 900, .4), M['leafd']); mb2.obj('far'); x = np.linspace(-150, -27, 460); y = np.linspace(-26, 24, 240); X, Y = np.meshgrid(x, y, indexing='ij'); r = RS(5); Q = RL.gf(r.normal(size=X.shape), 9) * 1.2 + RL.gf(r.normal(size=X.shape), 2) * .05; grid('ground', np.stack([X, Y, G + .03 * Q + .05 * np.exp(-((np.abs(Y + 1.5) - 8) / 1.5)**2) - .0], -1), np.clip((np.abs(Y + 1.5 + Q * 3) - 6.6) / 1.2, -1, 1), 'road')
    # left: long timbered hall with a lean-to in front, two gabled porches
    yl = 9.6; mb.box((-62, yl + 4.6, G + 1.7), (78, 8, 3.4), lm); gable(mb, -101, -23, yl - .9, yl + 11, G + 6.9, 5.2, 'x', 2); mb.box((-62, yl + 4.9, G + 5.2), (77, 8.4, 3.5), wd)
    for k in range(5): mb.box((-62, yl + .6 - .11 * k, G + 4.0 + .62 * k), (77.4, .14, .10), wd)
    for x_ in np.arange(-100, -24, .34): mb.box((x_, yl + .45, G + 5.3), (.07, .10, 2.9), wd)
    tiles((-101, yl - 3.2, G + 2.75), (1, 0, 0), (0, 3.6, 1.45), 77, 3.9, seed=9); mb.box((-62, yl - 3.1, G + 2.68), (77, .10, .16), wd)
    for k, x_ in enumerate(np.arange(-99, -24, 3.1)): mb.box((x_, yl - 2.5, G + 1.35), (.24, .24, 2.7), lm if k % 2 else wd); mb.box((x_ + 1.5, yl + .55, G + 1.35), (1.2 if k % 3 else 1.9, .12, 2.3), wd); mb.box((x_ + 1.5, yl + .50, G + 1.3), (.9 if k % 3 else 1.6, .12, 2.1), M['dark'] if k % 3 == 0 else M['door%d' % (k % 2)])
    mb.box((-62, yl - .9, G + .18), (77, 3.4, .36), pv)
    for k, x_ in enumerate((-31, -40.5, -58, -73)): gable(mb, x_ - 2.6, x_ + 2.6, yl - 4.3, yl + 1.5, G + 2.95, 1.9, 'y', 20 + 3 * k); [mb.box((x_ + s * 2.1, yl - 3.6, G + 1.5), (.28, .28, 3.), lm) for s in (-1, 1)]; mb.box((x_, yl - 3.6, G + 2.9), (4.6, .2, .22), wd)
    gable(mb, -26.5, -15.5, yl + .4, yl + 12, G + 6.2, 4.2, 'y', 41); mb.box((-21, yl + 6.5, G + 3.1), (9.4, 10.4, 6.2), wd)
    # right: small shops among trees
    yr = -13.8
    for k, (x0, x1, h) in enumerate(((-47, -38, 3.3), (-62, -50, 3.8), (-79, -65, 3.4), (-97, -82, 4.0))): mb.box(((x0 + x1) / 2, yr - 3.2, G + h / 2), (x1 - x0 - 1, 5.4, h), lm); gable(mb, x0, x1, yr - 7, yr + .7, G + h, 2.5, 'x', 60 + 3 * k); tiles((x0 + .2, yr + 1.9, G + h - .95), (1, 0, 0), (0, -2.3, .85), x1 - x0 - .4, 2.45, seed=80 + k); [mb.box((x_, yr + 1.6, G + (h - 1) / 2), (.12, .12, h - 1), wd) for x_ in np.linspace(x0 + .5, x1 - .5, 5)]; [mb.box((x_, yr - .48, G + 1.2), (1.7, .12, 2.2), M['door%d' % (i % 2)] if i % 2 else M['dark']) for i, x_ in enumerate(np.linspace(x0 + 1.9, x1 - 1.9, 4))]; mb.box(((x0 + x1) / 2, yr + .5, G + .15), (x1 - x0, 2.6, .3), pv)
    for x_, y_ in ((-34, -9.6), (-58, -9.4), (-82, -9.4)): mb.cyl((x_, y_, G), (x_, y_, G + 8.2), .10, M['pole'], 10, .07); mb.tube([(x_, y_, G + 8.0), (x_, y_ + .7, G + 8.5), (x_, y_ + 2.3, G + 8.8)], .04, M['pole'], 7); mb.box((x_, y_ + 2.6, G + 8.78), (.28, .8, .14), M['pole'])
    mb.cyl((-19.8, -6.6, 0), (-19.8, -6.6, 5.4), .035, M['pole'], 8); mb.obj('street', bevel=.012); u, v = np.meshgrid(np.linspace(0, 1, 30), np.linspace(0, 1, 40)); grid('flag', np.stack([-19.8 - .25 * np.sin(v * 7 + u * 5) * u, -6.62 - .95 * u * (1 - .35 * v), 5.3 - 2.5 * v * (1 - .25 * u) - .5 * u], -1), 0 * u, 'saffron')
    # planting
    Mq = {k: M[k] for k in ('palmbark', 'palmleaf', 'clay')}; Pm = [props.palm(f'p{i}', i + 3, Mq, h) for i, h in enumerate((13., 15.5, 11.5, 17.))]; r = RS(4)
    for o in Pm: o.location = (0, 0, -600)
    for x_, y_, i in ((-30, 21.5, 3), (-24.5, 22.5, 1), (-37, 23.5, 3), (-50, 22, 1), (-20, 28, 3), (-14, 26.5, 0), (-34, 30, 2), (-46, 28, 1), (4, 29, 3), (-6, -26, 1), (4, -29, 3), (-14, -29, 0), (-60, 31, 3), (-44, -26, 1), (-66, -25, 3)): inst(Pm[i], (x_, y_, G), 1., x_)
    for i in range(70): s = (-1)**i; inst(Pm[i % 4], (r.uniform(14, 70), s * r.uniform(24, 75), G), r.uniform(.8, 1.1), r.uniform(0, 6))
    tr = proto('jacaranda_tree'); sm = proto('tree_small_02')
    for x_, y_, h, z_ in ((-20.5, -17.5, 9.5, 0), (-29.5, -15.0, 8.5, G), (-36, -19, 10, G), (-49, -21.5, 10, G), (-64, -22, 11, G), (-81, -21, 10, G), (-24, -23, 12, G), (-12, 25, 9, G), (-52, 26, 10, G), (6, -27, 13, G), (6, 27, 13, G)): put(tr, (x_, y_, z_), h, x_ * 2)
    for x_, y_, h, z_ in ((-22.0, -11.8, 4.2, 0), (-31, -11.4, 4.0, G), (-35.5, 7.8, 2.6, G)): put(sm, (x_, y_, z_), h, x_)
def proto(name):
    e = model(name, (0, 0, -700)); bpy.context.view_layer.update(); O = [o for o in e.children_recursive if o.type == 'MESH']; pts = np.array([o.matrix_world @ Vector(c) for o in O for c in o.bound_box]); return O, [e.matrix_world.inverted() @ o.matrix_world for o in O], pts[:, 2].max() + 700
def put(p, at, h, rz):
    for o, m in zip(p[0], p[1]): q = bpy.data.objects.new('t', o.data); q.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(h / p[2], 4) @ m; bpy.context.scene.collection.objects.link(q)
def crowd():
    """worshippers in white mundus walking to the steps, a few women in saris"""
    import people as PP; keep = dict(M); from materials import M as M2; M2['gold'] = keep['gold']; PP.mats(); pal = [(.80, .77, .70), (.78, .70, .52), (.72, .72, .74)]
    for i in range(3): m = M2.get(f'cloth{i}'); [setattr(n.inputs['Base Color'], 'default_value', (*pal[i], 1)) or [M2[f'cloth{i}'].node_tree.links.remove(l) for l in list(n.inputs['Base Color'].links)] for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
    for i in range(4):
        m = M2.get(f'skin{i}')
        for n in (m.node_tree.nodes if m else ()):
            if n.type == 'BSDF_PRINCIPLED': n.inputs['Subsurface Weight'].default_value = 0; l = n.inputs['Base Color'].links[0].from_socket; g = m.node_tree.nodes.new('ShaderNodeMix'); g.data_type = 'RGBA'; g.blend_type = 'MULTIPLY'; g.inputs[0].default_value = 1; g.inputs[7].default_value = (.62, .50, .40, 1); m.node_tree.links.new(l, g.inputs[6]); m.node_tree.links.new(g.outputs[2], n.inputs['Base Color'])
    NW = H.NW; r = RS(8)
    def pose(i, l):
        a = 2 * math.pi * i / NW; p = H.carrier_p(i, False); z = p['hip'][2]; c = math.cos(a); p.update(hr=(-.20 * c + .05, -.215, z - .055 + .05 * abs(c)), hl=(.20 * c + .05, .215, z - .055 + .05 * abs(c)), er=(-1., -.25, 0), el=(-1., .25, 0), curl=(.45, .45)); s = H.man(l); C, F = H.carrier_cloth(l); s.pose(**p); return [q for q in H.dress(s, l, .016, (C[i], F)) if not q[0].startswith('turban')]
    me = [[PP.mesh(f'man{l}_{i}', pose(i, l)) for i in range(NW)] for l in range(3)]; qm = PP.mesh('lady', H.queen(0)); W = []
    def at(m, x, y, z, rz, s=1.): o = bpy.data.objects.new('per', m); o.location = (x, y, z); o.rotation_euler = (0, 0, rz); o.scale = (s,) * 3; bpy.context.scene.collection.objects.link(o); return o
    for k, (x, y, rz) in enumerate(((-66, 2.6, .02), (-65.2, 3.6, -.02), (-58, -5.2, .04), (-52, .6, 0), (-51.2, 1.6, .03), (-46, -4.4, .05), (-47, 3.8, -.04), (-44, -2.6, .0), (-39.5, 1.2, .02), (-41, -7.2, 3.1), (-54, 5.4, 3.16), (-88, 2.3, .02), (-86.8, 3.3, -.02), (-82, -5.0, .02), (-73, -5.9, 3.12), (-76, 5.2, .0))): sc = r.uniform(.96, 1.03); W.append((at(me[k % 3][0], x, y, G, rz, sc), k % 3, x, y, rz, sc, r.randint(NW), r.uniform(1.10, 1.25)))
    for x, y, rz in ((-59, -7.0, .5), (-37.2, 6.0, -.9), (-45, -8.0, .9), (-52.5, 6.4, 2.4), (-79.2, -7.2, .7)): at(qm, x, y, G, rz)
    M.update(keep)
    def walk(t):
        for o, l, x, y, rz, sc, p0, cy in W: ph = t / cy * NW + p0; i = int(ph) % NW; d = 1.36 * sc * t / cy; o.data = me[l][i]; o.location = (x + d * math.cos(rz), y + d * math.sin(rz), G)
    return walk
def board():
    """the channel's street board, like the lodge boards in the photograph"""
    import branding as BR, materials as MT; m = N('sd'); m.out(m.bsdf((.05, .05, .055), .5, .6)); M['steel_dark'] = M['sd']; m = N('br'); m.out(m.bsdf((.5, .5, .5), .3, 1.)); M['bright'] = M['br']; n0 = set(bpy.data.objects); BR.sign('jk', (0, 0, 0), 1.9, M, posts=2.6); e = bpy.data.objects.new('bd', None); bpy.context.scene.collection.objects.link(e)
    for o in set(bpy.data.objects) - n0 - {e}: o.parent = e; o.color = (0, 0, 0, 1)
    e.location = (-64, 5.9, G + 3.3); e.rotation_euler = (0, 0, -math.pi / 2 - .12)
def sky(sun=(13, 24), e=5.2):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; g = t.nodes['Background']; i = t.nodes.new('ShaderNodeTexEnvironment'); i.image = bpy.data.images.load(f'{PH}/kloofendal_48d_partly_cloudy_puresky.hdr'); mp = t.nodes.new('ShaderNodeMapping'); tc = t.nodes.new('ShaderNodeTexCoord'); mp.inputs[2].default_value = (0, 0, 2.2); t.links.new(tc.outputs[0], mp.inputs[0]); t.links.new(mp.outputs[0], i.inputs[0]); m = t.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1; m.inputs[7].default_value = (1.12, .95, .84, 1); t.links.new(i.outputs[0], m.inputs[6]); t.links.new(m.outputs[2], g.inputs[0]); g.inputs[1].default_value = 1.0
    el, az = (math.radians(v) for v in sun); d = Vector((-math.cos(az) * math.cos(el), -math.sin(az) * math.cos(el), math.sin(el))); o = light((0, 0, 50), e, col=(1., .70, .42), kind='SUN', angle=.012); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
CAM = dict(P=(-118, -1.6, -.35), T=(0, -.6, 14.6), fov=39.5)
def build(people=True):
    mats(); tower(); street(); board(); people and crowd(); sky((30, 47), 6.0)
if __name__ == '__main__':
    import time; t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); build(len(sys.argv) < 5); print('built', time.time() - t, flush=True); camera(**CAM); render(sys.argv[1], int(sys.argv[2]), int(sys.argv[3])); print('done', time.time() - t)
