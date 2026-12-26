"""The eastern gopuram seen across the tank. Front faces -x (east), y sideways, z up, metres; about 35 m to the tips of the seven golden domes."""
import sys, os; D = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(D + p) for p in ('/../../kailasa/blender', '/../../village-dam/blender')]
from kit import *
import temple as TP, human as H, mesh as MS, props
rect = TP.rect; MB = MS.MB; RS = np.random.RandomState
def mats():
    materials(); f = PH
    s = N('stucco'); q = s.pos(); p = s.pos(.35); t = s.img(f'{f}/grey_plaster/Diffuse.jpg', p); g = s.n('RGBToBW', {0: t}); c = s.mix(s.ramp(g, .25, .62), (.50, .39, .25), (.80, .69, .50)); c = s.mix(s.ma('MULTIPLY', s.ramp(s.noise(s.pos((1.2, 1.2, .16)), 1., 5, .65), .50, .74), .55), c, (.20, .155, .105))
    ao = s.n('AmbientOcclusion', {'Distance': .7}, 1, samples=4); up = s.n('SeparateXYZ', {0: s.n('NewGeometry', out=1)}, 2); c = s.mix(s.ma('MULTIPLY', s.ramp(ao, .85, .25), .80), c, (.085, .058, .035)); c = s.mix(s.ma('MULTIPLY', s.ma('MULTIPLY', s.ramp(up, .55, .95), s.ramp(s.noise(q, .8, 5), .38, .62)), .55), c, (.13, .11, .085)); h = s.ma('ADD', s.img(f'{f}/grey_plaster/Displacement.jpg', p, False), s.ma('MULTIPLY', s.noise(q, 7., 5, .65), .8)); s.out(s.bsdf(c, .82, nrm=s.bump(h, .5, .03)))
    s = N('tile'); q = s.pos(); n = s.noise(q, 1.1, 5, .7); c = s.mix(n, (.36, .115, .055), (.17, .065, .040)); o = s.n('TexCoord', out=3); x = s.n('SeparateXYZ', {0: q}, None).outputs; w = s.n('TexWave', {'Vector': q, 'Scale': 1.15}, 1, bands_direction='Y', wave_profile='SIN'); w2 = s.n('TexWave', {'Vector': q, 'Scale': .9}, 1, bands_direction='Z', wave_profile='SAW'); s.out(s.bsdf(s.mix(s.ma('MULTIPLY', s.ramp(w2, .82, 1.), .6), c, (.05, .025, .018)), .85, nrm=s.bump(s.ma('ADD', w, s.ma('MULTIPLY', w2, .7)), .9, .10)))
    s = N('lime'); q = s.pos(); t = s.img(f'{f}/damaged_plaster/Diffuse.jpg', s.pos(.22)); c = s.mix(.30, (.74, .69, .60), t); c = s.mix(s.ma('MULTIPLY', s.ramp(s.noise(s.pos((1, 1, .2)), .9, 5), .52, .75), .5), c, (.22, .19, .15)); s.out(s.bsdf(c, .9))
    s = N('water'); q = s.pos((1., .45, 1.)); h = s.ma('ADD', s.noise(q, .55, 3, .5), s.ma('MULTIPLY', s.noise(q, 2.6, 3, .55), .22)); s.out(s.bsdf((.012, .030, .024), .035, nrm=s.bump(h, .10, .22), **{'IOR': 1.33}))
    s = N('paving'); p = s.pos(.35); c = s.mix(1., s.img(f'{f}/granite_wall/Diffuse.jpg', p), (.66, .58, .48), 'MULTIPLY'); s.out(s.bsdf(c, .8, nrm=s.bump(s.img(f'{f}/granite_wall/Displacement.jpg', p, False), .6, .03)))
    for n, c, r in (('palmleaf', (.055, .115, .022), .42), ('palmbark', (.20, .155, .11), .9), ('clay', (.25, .13, .04), .7), ('leafd', (.035, .080, .016), .6), ('woodd', (.10, .05, .025), .6), ('glow', (1, .6, .3), 1)): s = N(n); v = s.noise(s.pos(), 1.4, 4); s.out(s.n('Emission', {0: (1., .52, .20), 1: .22}) if n == 'glow' else s.bsdf(s.mix(v, tuple(x * .65 for x in c), tuple(x * 1.35 for x in c)), r))
    s = N('kgold'); s.out(s.bsdf((.95, .62, .20), .20, 1.))
def inst(o, at, sc=1., rz=0.): q = bpy.data.objects.new('i', o.data); q.location = at; q.scale = (sc,) * 3; q.rotation_euler = (0, 0, rz); bpy.context.scene.collection.objects.link(q); return q
def tower():
    st, gr = M['stucco'], M['carved']; figs = []
    for i in range(4): V, F = H.flat(H.deity(i)); figs.append(MS.raw_mesh(f'fig{i}', V, F, st, True)); figs[-1].location = (0, 0, -500)
    fig = lambda i, x, y, z, h, rz=math.pi: inst(figs[i % 4], (x, y, z), h / 2.05, rz)
    # granite base of two storeys with the gateway
    hb = 8.9; W0, D0 = 12.6, 7.6; mb = MB()
    TP.sweep(mb, rect(-D0, D0, -W0, -2.6), TP.BASE(0, 2.3), gr); TP.sweep(mb, rect(-D0, D0, 2.6, W0), TP.BASE(0, 2.3), gr)
    for a, b in ((-W0, -2.6), (2.6, W0)): mb.box((0, (a + b) / 2, (2.2 + hb) / 2), (2 * D0 - .5, b - a - .3, hb - 2.2), gr); TP.sweep(mb, rect(-D0 + .2, D0 - .2, a + .2, b - .2), TP.EAVE(5.15, .55), gr)
    mb.box((0, 0, 7.95), (2 * D0 - .5, 5.6, 1.9), gr); TP.sweep(mb, rect(-D0 + .1, D0 - .1, -W0 + .1, W0 - .1), TP.EAVE(hb - .75, .95), gr); mb.obj('base', bevel=.025); mb = MB()
    for sg in (-1, 1):
        for k, y in enumerate(np.linspace(3.35, W0 - .75, 6)):
            for z0, z1 in ((2.3, 5.15), (5.75, 8.15)): TP.pillar(mb, (-D0 + .18, sg * y, z0), z1 - z0, .20, gr)
        for y in np.linspace(3.35, W0 - .75, 6)[:-1] + .81:
            for z0, h in ((2.42, 2.25), (5.85, 1.9)): mb.box((-D0 + .10, sg * y, z0 + h / 2), (.30, .95, h), gr); fig(int(y * 3 + z0), -D0 - .16, sg * y, z0 + .05, h * .86)
    for y in np.linspace(-W0 + 1, W0 - 1, 13): TP.arch(mb, (-D0 - .62, y, hb - .38), (-1, 0, 0), .26, gr)
    mb.obj('basepil', bevel=.012); relief('gl', RL.lintel(5.6, .95, .008), 'carved', (-D0 + .15, 0, 6.35), (0, 1, 0), (0, 0, 1), (-1, 0, 0), .2); [relief('gj', RL.jamb(.62, 6.3, .008), 'carved', (-D0 + .12, s * 2.62, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), .4) for s in (-1, 1)]
    mb = MB(); mb.box((2.5, 0, 3.2), (.2, 5.4, 6.4), M['glow']); mb.box((-1, 0, .05), (12, 5.2, .1), gr); [mb.box((-D0 + 1.2, s * 2.35, 3.1), (2.2, .16, 6.2), M['woodd']) for s in (-1, 1)]; mb.obj('gate'); light((-2.5, 0, 4.6), 160., .3); vilakku((-5.2, -1.7, .1), 2.0, 60.); vilakku((-5.2, 1.7, .1), 2.0, 60.)
    # seven storeys
    z = hb + .35; h = 3.42; n = 7; w = 11.3; d = 6.3
    for i in range(n):
        mb = MB(); cw = 1.95 - .13 * i; P = TP.bays(-d, d, -w, w, .45, .26); TP.sweep(mb, P, [(z, .10), (z + .12 * h, .10), (z + .12 * h, .02), (z + .16 * h, .16), (z + .20 * h, .02), (z + .20 * h, 0), (z + .66 * h, 0)], st); TP.sweep(mb, P, TP.EAVE(z + .64 * h, .20 * h), st)
        xf = -d; xc = xf - .45; ow = .62 - .03 * i; mb.box((xc - .02, 0, z + .43 * h), (.10, ow * 2, .43 * h), M['dark']); TP.sweep(mb, rect(xc - .30, xc + .1, -ow - .34, ow + .34), TP.EAVE(z + .655 * h, .13 * h), st)
        for sg in (-1, 1):
            TP.pillar(mb, (xc - .12, sg * (ow + .13), z + .18 * h), .47 * h, .10, st); fig(1, xc - .22, sg * (ow + .72), z + .17 * h, .52 * h); yb = w * .26
            m = 5 - (i > 3); ys = np.linspace(yb + .35, w - .22, m + 1)
            for k, y in enumerate(ys): TP.pillar(mb, (xf - .10, sg * y, z + .19 * h), .47 * h, .095, st)
            for k in range(m): y = (ys[k] + ys[k + 1]) / 2; q = ys[k + 1] - ys[k]; mb.box((xf - .04, sg * y, z + .42 * h), (.22, q * .55, .42 * h), st); fig(k + i + (sg > 0), xf - .20, sg * y, z + .17 * h, .47 * h); TP.arch(mb, (xf - .66 - .02 * i, sg * y, z + .735 * h), (-1, 0, 0), .15, st)
            for x in np.linspace(-d + .5, d - .5, 5): TP.pillar(mb, (x, sg * (w + .10), z + .19 * h), .47 * h, .095, st)
            for x in np.linspace(-d + 1.1, d - 1.1, 4): fig(int(x * 3), x, sg * (w + .2), z + .17 * h, .47 * h, sg * math.pi / 2)
        # row of miniature shrines on the cornice
        zz = z + .845 * h; e = .30; hh = .40 * h; TP.sala(mb, (xc + .10, 0, zz), 2.5 - .12 * i, .85, hh * 1.18, 1, st)
        for sg in (-1, 1):
            Y = np.linspace(w * .26 + .75, w - .28, 4)
            for k, y in enumerate(Y): (TP.kuta(mb, (xf + e, sg * y, zz), .86, hh, st) if k % 2 else TP.sala(mb, (xf + e, sg * y, zz), 1.45, .74, hh, 1, st))
            for x in np.linspace(-d + 1.9, d - .4, 5): TP.kuta(mb, (x, sg * (w - .3), zz), .8, hh, st, False)
            for y in (Y[:-1] + Y[1:]) / 2: fig(int(y * 5) + i, xf - .05, sg * y, zz, hh * .95)
        mb.obj(f'tier{i}', bevel=.012); z += h * .925; h *= .945; w -= .80; d -= .50
    # barrel crown with seven golden domes
    mb = MB(); L = 2 * w - .3; wd = 2 * d + .2; TP.sweep(mb, rect(-d, d, -w, w), [(z, 0), (z + .9, 0)], st); TP.sweep(mb, rect(-d, d, -w, w), TP.EAVE(z + .7, .6), st); z += 1.25; t = np.linspace(-.42, math.pi + .42, 41); pr = [(math.cos(a) * wd * .52, z + 1.05 + math.sin(a) * 1.95 + .35 * max(0, math.sin(a))**8) for a in t]; ny = 90; Y = np.linspace(-L / 2, L / 2, ny); V = [(p, y, k) for y in Y for p, k in pr]; m = len(pr); mb.add(V, [(j * m + a, j * m + a + 1, (j + 1) * m + a + 1, (j + 1) * m + a) for j in range(ny - 1) for a in range(m - 1)] + [tuple(range(m)), tuple(range((ny - 1) * m, ny * m))], st, True)
    for y in np.linspace(-L / 2 + .25, L / 2 - .25, 15): mb.tube([(p * 1.015, y, z + 1.05 + (k - z - 1.05) * 1.015) for p, k in pr], .055, st, 6)
    for y, r in ((0, 1.05), (-L * .30, .62), (L * .30, .62)): TP.arch(mb, (-wd * .47, y, z + 1.0), (-1, 0, 0), r, st); fig(0, -wd * .47 - r * .55, y, z + .55, r * 1.3)
    for sg in (-1, 1): TP.arch(mb, (0, sg * L / 2, z + 1.15), (0, sg, 0), wd * .36, st); fig(2, 0, sg * (L / 2 + .5), z + .2, 1.9, sg * math.pi / 2)
    top = max(k for _, k in pr); mb.tube([(0, y, top) for y in np.linspace(-L / 2 - .1, L / 2 + .1, 30)], .10, st, 8); mb.obj('crown', bevel=.01)
    pk = [(0, 0), (.20, 0), (.22, .05), (.14, .10), (.10, .16), (.26, .26), (.34, .42), (.35, .55), (.27, .72), (.13, .80), (.11, .86), (.20, .92), (.21, .98), (.10, 1.04), (.07, 1.12), (.13, 1.20), (.12, 1.30), (.05, 1.42), (.015, 1.72), (0, 1.76)]
    for y in np.linspace(-L / 2 + .75, L / 2 - .75, 7): lathe('kalasam', pk, 'kgold', (0, y, top - .02), 32, 4)
    print('top', round(top + 1.74, 1)); return top
def tiled(mb, x0, x1, y0, y1, z, rise, over=.7):
    """hipped Kerala roof"""
    x0 -= over; x1 += over; y0 -= over; y1 += over; dx = (x1 - x0) / 2; xm = (x0 + x1) / 2; V = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (xm, y0 + dx * .8, z + rise), (xm, y1 - dx * .8, z + rise)]; mb.add(V, [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], M['tile']); mb.box((xm, (y0 + y1) / 2, z - .06), (x1 - x0, y1 - y0, .12), M['woodd']); mb.tube([V[4], V[5]], .13, M['tile'], 8); [mb.tube([V[a], V[b]], .10, M['tile'], 8) for a, b in ((0, 4), (1, 4), (2, 5), (3, 5))]
def surroundings():
    mb = MB(); X0, X1, Y1 = -88., -24., 34.
    for i in range(9): a = .55 * i; z = -.32 * i; mb.box(((X1 - a) + 20, 0, z - .16), (40, 2 * Y1 + 120, .32), M['paving']) if i == 0 else mb.box((X1 - a + .275, 0, z - .16 + .0), (.55, 2 * Y1, .32), M['paving']); [mb.box(((X0 + X1) / 2, s * (Y1 - a + .275), z - .16), (X1 - X0, .55, .32), M['paving']) for s in (-1, 1) if i]
    [mb.box((-60, s * (Y1 + 30), -.17), (130, 60, .33), M['paving']) for s in (-1, 1)]; mb.box((-55, 0, -2.6), (100, 90, .1), M['dark']); mb.obj('tank'); mb = MB(); mb.box((-57, 0, -2.36), (110, 90, .02), M['water']); mb.obj('water'); mb = MB()
    for s in (-1, 1):
        mb.box((-1.5, s * 36.8, 2.3), (7, 46, 4.6), M['lime']); tiled(mb, -5, 2, s * 36.8 - 23, s * 36.8 + 23, 4.6, 3.0, .9); mb.box((-6.7, s * 36.8, 3.35), (2.4, 46, .10), M['woodd']); mb.add([(-8.3, s * 36.8 - 23.4, 3.1), (-8.3, s * 36.8 + 23.4, 3.1), (-4.9, s * 36.8 + 23.4, 4.5), (-4.9, s * 36.8 - 23.4, 4.5)], [(0, 1, 2, 3)], M['tile'])
        for y in np.linspace(14.6, 59, 17): mb.box((-7.8, s * y, 1.55), (.26, .26, 3.1), M['lime']); 
        for y in np.linspace(16, 58, 13): mb.box((-5.02, s * y, 1.6), (.10, 1.15, 2.1), M['woodd'])
        mb.box((-3, s * 13.5, 2.6), (2, 1.8, 5.2), M['lime'])
        for x in np.linspace(-84, -28, 15): mb.box((x, s * (Y1 + .9), .45), (.4, .4, .9), M['paving'])
    mb.obj('halls', bevel=.02); Mq = {k: M[k] for k in ('palmbark', 'palmleaf', 'clay')}; P = [props.palm(f'p{i}', i + 3, Mq, h) for i, h in enumerate((13., 15.5, 11.5, 17.))]; T = [props.tree(f't{i}', i + 1, 9, 9, M['leafd'], M['palmbark'], 1700, 12, .5) for i in range(2)]; r = RS(4)
    for o in P + T: o.location = (0, 0, -600)
    for i in range(110): s = (-1)**i; x, y = r.uniform(4, 46), s * r.uniform(9, 74); inst(P[i % 4], (x, y, 0), r.uniform(.85, 1.2), r.uniform(0, 6.28))
    for s in (-1, 1): [inst(P[(k + (s > 0)) % 4], (x, s * y, 0), 1., k * 2.1) for k, (x, y) in enumerate(((-12, 20.5), (-13.5, 27), (-11.5, 34), (-30, 39.5), (-42, 38.5), (-55, 40), (-68, 39)))]
    for i in range(150): inst(T[i % 2], (r.uniform(9, 90), (-1)**i * r.uniform(0, 120), -.5), r.uniform(.8, 1.4), r.uniform(0, 6.28))
def sky(sun=(13, 24), e=5.2):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; g = t.nodes['Background']; i = t.nodes.new('ShaderNodeTexEnvironment'); i.image = bpy.data.images.load(f'{PH}/kloofendal_48d_partly_cloudy_puresky.hdr'); mp = t.nodes.new('ShaderNodeMapping'); tc = t.nodes.new('ShaderNodeTexCoord'); mp.inputs[2].default_value = (0, 0, 2.2); t.links.new(tc.outputs[0], mp.inputs[0]); t.links.new(mp.outputs[0], i.inputs[0]); m = t.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1; m.inputs[7].default_value = (1.12, .95, .84, 1); t.links.new(i.outputs[0], m.inputs[6]); t.links.new(m.outputs[2], g.inputs[0]); g.inputs[1].default_value = 1.0
    el, az = (math.radians(v) for v in sun); d = Vector((-math.cos(az) * math.cos(el), -math.sin(az) * math.cos(el), math.sin(el))); o = light((0, 0, 50), e, col=(1., .70, .42), kind='SUN', angle=.012); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
if __name__ == '__main__':
    import time; t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); mats(); tower(); surroundings(); sky(); print('built', time.time() - t, flush=True); camera((-84, 0, 1.2), (0, 0, 13.0), 45); render(sys.argv[1], int(sys.argv[2]), int(sys.argv[3])); print('done', time.time() - t)
