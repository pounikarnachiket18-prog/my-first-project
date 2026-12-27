"""Scene 2: the fog, and what stands behind it. usage: dawn.py <shot> <outdir> <f0> <f1> <step> [w h spp threads]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from isl.storm import *; from isl.island import *; from isl.company import *; from isl.physics import *; from isl.speed import split_ink; from isl.cinema import *; from isl.life import *; from isl.ruin import wreck
V3 = lambda *a: Vector(a)
GLASS = [(70, 48, .34), (40, 27, .17), (105, 13, .08), (20, 7.5, .05), (135, 4.6, .03)]      # the sea after a storm: long, slow, tired
def breathe(p, t, sd=0, tired=0., **k):   # nobody stands still: weight shifts, chest rises, the head drifts
    b = osc(t, sd, 1.7); c = osc(t, sd+2, .8); q = dict(hl=(-.27, -.07+.01*b, .62-.05*tired), hr=(.27, -.05-.01*b, .62-.05*tired), bob=-.012-.03*tired+.008*b, lean=(1.4*b+7*tired, 1.5*c, 2.5*c), head=(2*b+9*tired, 1.5*c, 6*c)); q.update(k); p.pose(**q)
def fallfix(h):   # the sheet hangs clear of the rock, and its sides fray into spray instead of being cut by the cliff
    for o in bpy.data.objects:
        if o.name.startswith('hfall'):
            me = o.data; n = len(me.vertices); co = np.empty(n*3, np.float32); me.vertices.foreach_get('co', co); V = co.reshape(-1, 3); nx = 27; k = np.repeat(np.arange(46)/45, nx); u = np.tile(2*np.arange(nx)/(nx-1)-1, 46); V[:, 1] -= 5.5*np.clip((k-.05)*5, 0, 1); V[:, 0] *= .92; me.vertices.foreach_set('co', V.ravel()); me.update()
            veil = (k > .74) & (np.abs(u) < .55); a = me.attributes['edge'].data; e = np.empty(n, np.float32); a.foreach_get('value', e); e = np.where(veil, np.maximum(e, .80), e); a.foreach_set('value', (e*np.clip((1-np.abs(u)*(1+.10*np.sin(k*23+u*3)+.05*np.sin(k*61)))/.22, 0, 1)).astype(np.float32))
def lip(h):   # green over the bare notch the river comes out of
    p = RF.Plant(91); X, Y, H = h.X.ravel(), h.Y.ravel(), h.H.ravel(); q = np.where((np.abs(X) < 34) & (Y > h.yl+4) & (Y < h.yl+75) & (H > FALL_Z+1.5))[0]; r = np.random.RandomState(5)
    for i in r.permutation(q)[:420]: p.put((X[i], Y[i], H[i]), [6, 7, 8, RF.FERN, RF.BLOB], r.uniform(1.3, 2.6))
    p.done(); return len(q)
def bow():   # nothing, then a lantern, then sixty metres of ship without a sound
    A = dawn(20, 178, 1.3, key='#dfe9ea', warm='#c3d3d6', cool='#93abb5', top='#7f9cab', dist=34, low=.8, hs=60, cap=.995, glow=.10, cloud=.9, soft=8, strength=.72); sea = Sea(GLASS, (0, 20), 'grey', foam=.15); s = Evergreen(sea, (0, 0), 90); wet(.7); furl(s); wreck(s, False, False); s.wk = .25; Company.NOMAST = (2,); co = Company(s, 'alert', keep=lambda x, y: x > -8); c = camera((0, 0, 10), (0, 1, 10), 30); fg = FogBank([(4, 22, 7, 120, 26, .55), (-14, 16.5, 11, 130, 36, .6), (10, 34, 3.5, 90, 11, .5), (0, -4, 14, 140, 44, .5)], '#a9bcc3', 4, 3.2); L = []
    for x, y, z, e in ((21.4, 0, S.rail(20)+.9, 900), (16, 2.4, D(16)+1.9, 420), (16, -2.4, D(16)+1.9, 420), (10.2, 1.2, D(10)+2.4, 420)):
        l = link(bpy.data.objects.new('lamp', bpy.data.lights.new('lamp', 'POINT')), s.root); l.location = (x, y, z); l.data.energy = e; l.data.color = hx('#ffb45e')[:3]; l.data.shadow_soft_size = .3; m, n = newmat(f'halo{len(MATS)}'); lw = n.node('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; f = n.math('MULTIPLY', n.math('POWER', n.math('SUBTRACT', 1, lw.outputs['Facing']), 5.5), .85); em = n.node('ShaderNodeEmission'); em.inputs[0].default_value = hx('#ffbf72'); em.inputs[1].default_value = 1.5; tr = n.node('ShaderNodeBsdfTransparent'); mx = n.node('ShaderNodeMixShader'); n.set(mx.inputs[0], f); n.l.new(tr.outputs[0], mx.inputs[1]); n.l.new(em.outputs[0], mx.inputs[2]); o = n.node('ShaderNodeOutputMaterial'); n.l.new(mx.outputs[0], o.inputs[0])
        h = sphere(2.2 if e > 800 else 1.3, (x, y, z), m, 24, parent=s.root); h.visible_shadow = h.visible_diffuse = h.visible_glossy = False; sphere(.16, (x, y, z), mat('flame', '#ffe2a6', flat=True, emit=1), 12, parent=s.root); L.append((l, e, h))
    def f(t):
        s.sail(t, 0, -49+6.6*t, 90, .15, .3); sea.at(t, (4, 20)); co.at(t); fg.at(t, 1, 0)
        for i, (l, e, h) in enumerate(L): k = 1+.10*osc(t, i, 9)+.06*osc(t, i+3, 17); l.data.energy = e*k; h.scale = [k]*3
        fly(c, (8.5+.12*t, 28.5, 2.1+.12*math.sin(t*.9)), (1.6-.2*t, 0, 13.2), 25, .5*math.sin(t*.6)); focus(c, (0, -12+6.6*t, 8), 2.0)
    return f
def deckset(y, t0, mood, clear, keep, island=False, fog=95, broken=True, **k):
    A = dawn(**{**dict(el=16, az=146, power=5., dist=fog, low=.55, hs=40, cap=.96), **k}); sea = Sea(GLASS, (0, y+60), 'bay' if island else 'grey', foam=.2); h = None
    if island: h = Hidden(); fallfix(h); lip(h); bloom_mesh(h); h.fall = Fall(h); sea.extra.append(h.foamfn)
    s = Evergreen(sea, (0, y), 90); wet(.75); helm_station(s); furl(s); s.wk = .3; (wreck(s, False, True, keep) if broken else None); Company.NOMAST = (2,); co = Company(s, mood, clear=clear, keep=keep); Company.NOMAST = (); return A, sea, h, s, co
def hush():   # the captain at the wheel, spent; then warmth crosses the face, and the eyes come up
    A, sea, h, s, co = deckset(-60, 0, 'alert', ((-11.17, 0, 1.0), (-9.6, .6, 1.2), (-12.9, -1.2, .7)), lambda x, y: x < -11.9, fog=52, power=.2, top='#93adb6', cloud=.8, cool='#a3bac1'); cp = crew(s, 'captain', -11.17, 0, 90, 'stern'); sn = crew(s, 'senior', -12.7, -1.25, 80, 'worry'); mk = crew(s, 'sailor_mack', -12.6, 1.35, 105, 'worry'); dc = DeckCam(s, 32, .8)
    key = area((-6.6, -3.6, D(-9)+2.6), (-11.2, 0, D(-11)+.9), 1.2, 0, '#ffb765'); fill = area((-8, 2.8, D(-9)+2.4), (-11.2, 0, D(-11)+.8), 3, 105, '#9fc0d0'); rim = area((-14.2, 2.2, D(-14)+2.9), (-11.2, 0, D(-11)+1.), .8, 150, '#cfe4ee')
    for o in (key, fill, rim): o.parent = s.root
    def f(t):
        s.sail(t, 0, -60+1.6*t, 90, .15, .3); sea.at(t, (0, 0)); co.at(t); k = sm(t, 1.3, 1.9); A['sun'].data.energy = .2+3.6*k; key.data.energy = 25+520*k; A['glow'].default_value if 0 else None; u = sm(t, 1.75, .9); b = osc(t, 1, 1.5); s.K['wheel'].rotation_euler = (R(22.5+4*math.sin(t*.7)), 0, 0)
        cp.pose(hl=(-.33, -.27, .93+.006*b), hr=(.33, -.27, .90+.006*b), bob=-.055*(1-u)-.008+.008*b, lean=(8*(1-u)+1.2*b, 1.2*osc(t, 2, .8), 2*osc(t, 3, .6)-6*u), head=(8*(1-u)-4*u, 2*osc(t, 4, .7), -9*u)); act(cp, t, [(0, 'stern'), (1.9, 'calm'), (2.7, 'awe')], look=((0, (0, -.7)), (1.8, (-.35, .25)), (3.1, (-.5, .35))), blink=(.55, 1.72, 3.55))
        breathe(sn, t, 5, .7*(1-sm(t, 2.6, 1.))); act(sn, t, [(0, 'worry'), (3., 'shock')], look=((0, (.2, -.5)), (2.7, (-.4, .3))), blink=(1.1, 2.6)); breathe(mk, t, 8, .8*(1-sm(t, 3., 1.))); act(mk, t, [(0, 'worry'), (3.2, 'awe')], look=((0, (-.3, -.6)), (2.9, (-.2, .4))), blink=(.8, 2.9))
        q = ease(t, -.5, 5); dc.at(lerp((-9.0, .95, D(-9)+1.72), (-9.45, .78, D(-9)+1.66), q), lerp((-11.3, .02, D(-11.2)+.86), (-11.3, .02, D(-11.2)+.95), q), 33, .25, t); focus(dc.c, s.w((-11.05, 0, D(-11)+.95)), 1.6)
    return f
def land():   # Ben in the eyes of the ship: rubs his face, leans, freezes, points
    A, sea, h, s, co = deckset(-20, 0, 'alert', ((17.3, 1.05, 1.0), (18.6, 1.2, 1.2), (16.0, .15, .55), (15.7, 1.75, .5)), lambda x, y: 9 < x < 17.6, fog=60, power=2.4, top='#8fb0bb', cloud=.62, cool='#a5bcc2'); be = crew(s, 'sailor_ben', 17.3, 1.05, 90, 'worry'); gu = crew(s, 'sailor_gus', 16.0, .15, 85, 'worry'); el = crew(s, 'sailor_eli', 15.7, 1.75, 95, 'worry'); dc = DeckCam(s, 32, .8)
    key = area((22.5, -3.4, D(18)+2.7), (17.3, 1.05, D(17)+.9), 1.2, 60, '#ffb765'); fill = area((20.5, 3.2, D(18)+2.3), (17.3, 1.05, D(17)+.8), 3, 110, '#9fc0d0'); rim = area((14.6, 2.4, D(15)+3.2), (17.3, 1.05, D(17)+1.), .8, 150, '#ffe3bd')
    for o in (key, fill, rim): o.parent = s.root
    def f(t):
        s.sail(t, 0, -20+1.8*t, 90, .15, .3); sea.at(t, (0, 40)); co.at(t); k = sm(t, .3, 1.8); A['sun'].data.energy = 1.5+3*k; key.data.energy = 60+420*k; b = osc(t, 1, 1.8); rub = sm(t, -.4, .5)*(1-sm(t, .75, .4)); ln = sm(t, .85, .55); pt = swing(t, 1.55, .5); wv = sm(t, 2.2, .3)*math.sin((t-2.2)*11)*.035
        be.pose(hl=mixv((-.30, -.20, .72), (-.33, -.24, .86), ln), hr=mixv(mixv((.29, -.08, .64), (.13, -.30, 1.40+.02*math.sin(t*14)), rub), (.50, -.34, 1.50+wv), pt), bob=-.02+.007*b-.03*ln*(1-pt)+.05*pt, lean=(4+11*ln-5*pt, 0, 4*b*.3+8*pt), head=(7*rub-4*ln-5*pt, 0, 3*osc(t, 4, .9)-6*pt), fl=(-.13, .05, .055), fr=(.13, -.10*ln, .055))
        act(be, t, [(0, 'worry'), (.95, 'shock'), (1.65, 'awe'), (2.7, 'happy')], look=((0, (0, -.3)), (.8, (.1, .3)), (1.6, (.25, .35))), blink=(.35, .8), say=((1.75, 3.4),))
        for p, sd, a in ((gu, 5, 1.95), (el, 9, 2.2)): u = sm(t, a, .7); breathe(p, t, sd, .6*(1-u)); act(p, t, [(0, 'worry'), (a+.15, 'shock'), (a+.9, 'awe')], look=((0, (.2, -.5)), (a, (-.2, .35))), blink=(sd*.13+.2, a-.1))
        q = ease(t, -.4, 4); dc.at(lerp((19.25, 1.75, D(18)+1.42), (19.05, 1.66, D(18)+1.36), q), lerp((17.0, .92, D(17)+.84), (17.0, .92, D(17)+.90), q), 29, .3, t); focus(dc.c, s.w((17.35, 1.05, D(17)+.95)), 1.8)
    return f
def island():   # the fog lets go of it a layer at a time
    A = dawn(31, 118, 7.5, dist=520, low=.30, hs=26, cap=.90, warm='#ffd08e', cool='#9dbfc4', top='#4f8fb4', cloud=.47); sea = Sea(GLASS, (0, 120), 'bay', foam=.4); h = Hidden(); fallfix(h); lip(h); bloom_mesh(h); h.fall = Fall(h); sea.extra.append(h.foamfn); s = Evergreen(sea, (-8, 92), 86); furl(s); wreck(s, True, False); s.wk = .4; Company.NOMAST = (2,); co = Company(s, 'alert'); c = camera((0, 0, 10), (0, 1, 10), 30); b = Birds(9, (0, 0, 0), (12, 40), 1.6, seed=5); pr = Parrots(6, lambda t: (26-11.5*t, 74+7*t+2*math.sin(t*.8), 24+1.6*math.sin(t*1.1)+1.0*t), 2.1, 4, (7.5, 6, 4.0))
    fg = FogBank([(-60, 205, 16, 260, 46, .9), (90, 190, 14, 240, 40, .9), (0, 160, 7, 300, 22, .85), (-10, 250, 30, 280, 70, .85), (-120, 300, 60, 260, 70, .8), (130, 330, 72, 260, 70, .8), (0, 140, 40, 300, 120, .9), (0, 176, 60, 320, 140, .75)], '#e6dcc6')
    def f(t):
        s.sail(t, -37+.25*t, 114+3.2*t, 82, .5, .6); sea.at(t, (0, 140)); h.at(t); h.fall.at(t); co.at(t); b.at(t, (-22, 150, 36)); pr.at(t-2.6); q = ease(t, -1, 7); o = ease(t, .3, 4.8); A['dist'].default_value = 70+640*o**1.5; A['sun'].data.energy = 1.6+7.*ease(t, .9, 4.2); fg.at(t, (1-.62*o), 70*o*o+4*t); fly(c, lerp((-40, 8, 6), (-24, 22, 25), q), lerp((-18, 262, 36), (-13, 262, 46), q), 31, .4*math.sin(t*.5))
    return f
def wonder():   # from behind them: every head on the forecastle turned one way
    A, sea, h, s, co = deckset(118, 0, 'alert', ((16.2, -.5, .75), (16.9, .75, .6), (15.7, -1.55, .5), (14, 0, 1.6)), lambda x, y: x > 14.2, island=True, fog=480, low=.3, hs=26, cap=.88, power=7.5, el=31, az=118, warm='#ffd08e', cool='#9dbfc4', top='#4f8fb4', cloud=.47); cp = crew(s, 'captain', 16.2, -.5, 90, 'shock'); be = crew(s, 'sailor_ben', 16.9, .75, 90, 'shock'); sn = crew(s, 'senior', 15.8, -1.55, 90, 'shock'); el = crew(s, 'sailor_eli', 15.6, 1.65, 90, 'shock'); dc = DeckCam(s, 26, .85); b = Birds(7, (0, 0, 0), (16, 40), 1.5, seed=8); pr = Parrots(5, lambda t: (44-10.5*t, 176+3*t, 25+1.2*math.sin(t*1.2)), 1.7, 9, (6.5, 4, 3.2))
    rim = area((19, -4.5, D(18)+3.4), (16.2, 0, D(16)+1.), 1.5, 900, '#ffbd74'); fill = area((12, 1.5, D(14)+3.2), (16.2, 0, D(16)+.6), 3, 190, '#9fc0d0')
    for o in (rim, fill): o.parent = s.root
    def f(t):
        s.sail(t, 24, 118+2.2*t, 90, .3, .4); sea.at(t, (0, 200)); h.at(t); h.fall.at(t); co.at(t); b.at(t, (6, 235, 42)); pr.at(t-.6); u = sm(t, 1.0, .9); cap = swing(t, 1.9, .8)
        breathe(cp, t, 1, 0, head=(-7, 0, 5*osc(t, 2, .6)+4), hl=(-.30, -.10, .66), hr=(.29, -.10, .66)); g = sm(t, 2.7, .55)*(1-sm(t, 4.0, .5)); breathe(be, t, 4, 0, head=(-9+3*g, 0, -46*g+3*osc(t, 5, .8)), lean=(4, 0, -12*g)); act(be, t, [(0, 'awe'), (2.9, 'happy')], look=((0, (0, .4)), (2.7, (.5, .1)), (4.0, (0, .4))), blink=(1.2, 3.4))
        breathe(sn, t, 7, 0, hr=mixv((.27, -.05, .62), (.12, -.34, 1.43), u), head=(-6, 0, 4*osc(t, 7, .7))); breathe(el, t, 10, 0, hl=mixv((-.27, -.07, .62), (-.10, -.24, .98), cap), hr=mixv((.27, -.05, .62), (.08, -.24, .98), cap), head=(-10+4*cap, 0, 5*osc(t, 9, .6)))
        q = ease(t, -.5, 5.6); dc.at(lerp((13.3, .35, D(14)+1.62), (14.1, .22, D(14)+1.60), q), lerp((20, -.1, D(16)+2.0), (20, -.1, D(16)+2.35), q), 27, .2, t); focus(dc.c, s.w((16.6, 0, D(16)+1)), 3.2 if 1 else 0)
    return f
def isle(cx, cy, **k):
    A = dawn(**{**dict(el=44, az=52, key='#ffe6c4', power=5.6, dist=560, low=.3, hs=26, cap=.86, warm='#ffd08e', cool='#9dbfc4', top='#4f8fb4', cloud=.47), **k}); sea = Sea(CALM, (cx, cy), 'bay', foam=0); h = Hidden(); fallfix(h); lip(h); bloom_mesh(h); h.fall = Fall(h); sea.extra.append(h.foamfn); t = NT(MATS['hfall'].node_tree)      # in full sun the sheet keeps its blue threads instead of burning out
    for n in t.n:
        if n.type == 'EMISSION' and n.inputs[0].links: n.inputs[1].default_value = .16
        if n.type == 'VALTORGB' and len(n.color_ramp.elements) == 4 and n.outputs[0].links and n.outputs[0].links[0].to_node.type in ('BSDF_DIFFUSE', 'EMISSION'):
            for e, c in zip(n.color_ramp.elements, ('#2f7f9e', '#6fb2c6', '#b4d8de', '#e2f0f0')): e.color = hx(c)
    return A, sea, h
NOTES = dict(a=[(.55, .13), (.74, .13), (.93, .26), (2.55, .13), (2.72, .13), (2.89, .13), (3.08, .32)], b=[(1.45, .12), (1.62, .12), (1.80, .30), (3.62, .14), (3.82, .38)])
def birds():   # two of the owners of the place, singing to each other
    A, sea, h = isle(-20, 330); c = camera((-30, 262, 13.5), (0, h.yf, 33), 45); d = (Vector((0, h.yf, 33))-c.location).normalized(); rg = empty('rig', c.location+d*1.62+Vector((0, 0, -.045))); rg.rotation_euler = (0, 0, math.atan2(-d.x, d.y)); X = Vector((d.y, -d.x, 0)).normalized()
    br = Spray_([(-.75, .10, -.20), (-.42, .03, -.135), (-.10, 0, -.115), (.22, .0, -.10), (.52, .06, -.02), (.80, .14, .12)], rg, 3, 30, 5); up = Spray_([(.62, .30, .72), (.36, .20, .60), (.14, .16, .52), (-.02, .15, .40)], rg, 8, 20, 3, 'plu', .20); fg = Spray_([(-.62, -.55, -.52), (-.36, -.50, -.40), (-.14, -.50, -.36), (.03, -.52, -.40)], rg, 5, 14, 3, leafL=.20)
    b1 = Songbird(rg, (-.145, 0, -.092), 26, NOTES['a'], seed=2); b2 = Songbird(rg, (.165, 0, -.078), -34, NOTES['b'], ('#1fa884', '#ffd23c', '#1c5fc4'), .93, 5); bf = [Butterfly(lambda t: rg.matrix_world@V3(-.36+.13*t+.05*math.sin(t*2.7), -.12+.05*math.sin(t*1.7), .27+.06*math.sin(t*3.3)+.02*t), '#ff9a2e', 0, .042), Butterfly(lambda t: rg.matrix_world@V3(.36-.08*t+.04*math.sin(t*2.2+1), .30, .02+.07*math.sin(t*2.9+2)), '#6fc3ff', 2, .040)]; pr = Parrots(4, lambda t: (30-9*t, 330+2*t, 40+1.5*math.sin(t)), 2.0, 12, (3, 3, 2)); key = area(c.location+X*1.5+V3(0, 0, 1.1)+d*.9, rg.location, .5, 34, '#ffd9a8'); fill = area(c.location-X*1.3+V3(0, 0, .2), rg.location, 1.2, 26, '#bfe0e6'); bpy.context.view_layer.update()
    def f(t):
        sea.at(t, (-20, 330)); h.at(t); h.fall.at(t); pr.at(t-.4); sw = .008*math.sin(t*1.25); rg.rotation_euler[1] = sw; [q.at(t) for q in (br, up, fg)]; b1.at(t); b2.at(t); [q.at(t) for q in bf]; q = ease(t, -.6, 5.6); fly(c, V3(-30, 262, 13.5)-X*(.10-.20*q)+d*.12*q, rg.location+V3(0, 0, .085)+X*.01, 45); focus(c, rg.matrix_world@V3(0, -.03, 0), 1.3)
    return f
def falls():   # down the whole height of it: eighty-four metres of water, letting go
    A, sea, h = isle(0, 345); c = camera((0, 0, 10), (0, 1, 10), 30); base = V3(-19, 306, 9.5); rg = empty('rig', base+V3(.75, 4.9, .35)); fr = [Spray_([(-1.9, .1, -.75), (-1.35, 0, -.35), (-.95, 0, -.10), (-.62, .05, -.02)], rg, 4, 22, 5, leafL=.30), Spray_([(-1.7, .3, -1.1), (-.9, .2, -.95), (-.2, .15, -.98), (.35, .2, -1.10)], rg, 6, 24, 5, leafL=.30), Spray_([(2.0, .4, 1.9), (1.6, .35, 1.72), (1.30, .3, 1.50), (1.12, .3, 1.22)], rg, 9, 18, 3, 'plu', .26)]; pr = Parrots(6, lambda t: (-27+6.6*t, 340+3.0*t, 30-1.5*t+1.8*math.sin(t*1.3)), 2.7, 7, (6.5, 4, 4.2)); bf = Butterfly(lambda t: rg.location+V3(-.55+.22*t, -.2+.1*math.sin(t*2), -.15+.10*math.sin(t*3)), '#ffd23c', 1, .075); fill = area(base+V3(-1.5, .5, 1.5), rg.location, 1.6, 60, '#d9ecec')
    def f(t): sea.at(t, (0, 345)); h.at(t); h.fall.at(t); [q.at(t) for q in fr]; pr.at(t); bf.at(t); q = ease(t, .1, 5.2); p = base+V3(.75*q, 1.5*q, -.5+1.0*q); fly(c, p, lerp((3, h.yf, 62), (0, h.yf, 21), q), 27, .3*math.sin(t*.6)); focus(c, (0, h.yf, 20) if q >= 0 else p, 1.4)
    return f
if __name__ == '__main__':
    what, out = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (720, 1280, 6, 2))]; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); film(shot, out, range(a, b, st), w, h, spp, th)
