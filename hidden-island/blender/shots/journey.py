"""Between the beach and the hut: into the forest, the walkers in the valley, the camp, what listens to the camp, days, and the hut in the fog. usage as landing.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from landing import *; from isl.jungle import *; from isl.storm import Rain
def crew7(): return [cast('captain'), cast('sailor_ben'), cast('senior'), cast('sailor_joe'), mate(6), mate(4, 'worry'), mate(0, 'worry')]
FOREST = dict(el=52, az=28, power=8.0, key='#ffe2a6', warm='#d9c878', cool='#7fa08a', top='#6f9a86', strength=.75, dist=70, glow=.4, low=1., hs=80, cap=.90, soft=1.2)
def trail():      # single file under the giant trees; something on the trunk is not a stone
    dawn(**FOREST); tr = Trail(); floor(tr, -16, 16, -9, 34); T = woods(tr, -3, 32, 4, clear=lambda x, y: y < -.8 and abs(x) < 4.2); W = []; ink(tube([(-4.2, -3.0, .30), (-2.0, -2.75, .40), (-.50, -2.55, .33), (-.12, -2.48, .30), (-.06, -2.47, .30), (-.02, -2.47, .30), (0, -2.47, .30)], [.36, .34, .30, .27, .235, .15, .01], barkmat(), 20), .014)
    for i, p in enumerate(crew7()): a0 = -1.9-1.1*i; W.append((p, Gait(p, tr, (lambda i: lambda d: (d, float(tr.mid(-d))+.62+.22*math.sin(i*2.1)))(i), (lambda a0: lambda t: a0+.80*t)(a0), .50, .37*i % 1, .02)))
    w = Watcher((-.60, -2.62, .63), -6, .92, .25, 3); w2 = Watcher((3.1, 2.2, tr.z(3.1, 2.2)+.05), -20, .9, .25, 5); c = camera((0, -6, 1.6), (0, 0, 1.4), 27); fill = area((1.6, -6, 3.2), (0, 2, 1), 2.6, 260, '#e6e8c0'); shafts([((6-3*i, 6+4*i, 19), (-1.5+2.2*math.sin(i*2), 3+4.2*i, 0), .5+.15*(i % 3)) for i in range(6)]); mi = [Mist((x, y, 1.), 5, .30, '#cfd8a8') for x, y in ((-5, 14), (5, 20), (0, 27))]
    def f(t):
        for i, (p, g) in enumerate(W): g.at(t, look=24*math.sin(t*.9+i*1.9), **({} if i else {}))
        act(W[0][0], t, [(0, 'stern')], look=((0, (0, .1)), (1.4, (.4, .3))), blink=(1.2,)); act(W[1][0], t, [(0, 'awe')], look=((0, (.4, .5)), (1.8, (-.4, .3))), blink=(.7, 2.6)); act(W[2][0], t, [(0, 'stern')], blink=(1.7,)); act(W[3][0], t, [(0, 'worry')], blink=(2.1,))
        w.at(t, sm(t, 1.6, .5), (.3, -.1)); w2.at(t, sm(t, 2.4, .6), (-.2, .3)); [m.at(t, i) for i, m in enumerate(mi)]; k = t/6; fly(c, (.35-.3*k, -5.2+.35*k, 1.35), (-.15, 0, 1.38), 26, .4*math.sin(t)); focus(c, (0, -2.2, 1.4), 4.)
    return f
def valley():      # the island is far bigger than they thought, and somebody else walks here
    dawn(24, 205, 5.2, key='#ffd08a', warm='#f2c890', cool='#a9c0bd', top='#6d9cae', strength=.8, dist=300, low=.55, hs=22, cap=.95, glow=.9, cloud=.46); tr = Trail(0, .3); X, Y = np.meshgrid(np.arange(-330, 331, 6.), np.arange(18, 640, 6.), indexing='ij'); hz = lambda x, y: -25+7*nfbm(x, y, 1/60, 3, 4)+64*smooth(np.abs(x-16*np.sin(y/70)), 60, 190)+92*smooth(y, 330, 560)*(.7+.5*np.abs(nfbm(x, y, 1/75, 8, 3))); H = hz(X, Y); n, k = X.shape; i, j = np.meshgrid(np.arange(n-1), np.arange(k-1), indexing='ij'); a = (i*k+j).ravel(); mesh('val', np.stack([X, Y, H], -1).reshape(-1, 3), np.stack([a, a+k, a+k+1, a+1], 1), mat('valg', '#55652c', .5, .9, scale=.12)); r = np.random.RandomState(5); p = RF.Plant(8); q = r.rand(5200, 3)
    for u, v, m in q: x = (u-.5)*620; y = 30+v**1.25*560; near = y < 150; p.put((x, y, float(hz(np.array([[x]]), np.array([[y]]))[0, 0])-.3), RF.DOME if m < .55 else ([RF.BLOB, 6, 7] if m < .8 else [0, 1, 2, 3, 4, 5]), (r.uniform(1.4, 2.6) if near else r.uniform(2.4, 5.2)))
    floor(tr, -14, 14, -10, 6.5, .2); [p.put((x, y, tr.z(x, y)), [RF.FERN, 6, 7, 8], s_) for x, y, s_ in [(-4.6, 4.4, .8), (4.9, 4.6, .9), (-3.2, 5.6, .5), (3.4, 5.5, .5), (-6.3, 2.2, 1.1), (6.4, 2.4, 1.1)]]; [p.put((x, 6.6, -1.2), RF.ROCK, 1.9) for x in np.arange(-12, 13, 2.1)]; p.done(); giant(-5.6, 3.4, 0, .75, 18, 5)
    K = [Walker(-17, 100, -25, 58, 2.1, 2, 6.4, 3.0), Walker(-62, 190, -25, 76, 2.4, 7, 7.0, 3.2), Walker(62, 270, -22, -64, 2.8, 5, 7.2, 3.2)]; mi = [Mist((x, y, z), r_, o, '#f3e3c4', .30) for x, y, z, r_, o in ((-30, 80, -23, 40, .45), (36, 120, -23, 46, .5), (-50, 200, -20, 70, .5), (40, 250, -18, 80, .5), (0, 360, -8, 110, .5))]; b = Birds(16, (0, 0, 0), (18, 46), 1.8, seed=4); c = camera((0, -8, 2), (0, 10, 1), 30); P = crew7(); fill = area((-3, -5, 4), (0, 2, 1), 3, 90, '#ffd9a8')
    def f(t):
        [w.at(t) for w in K]; [m.at(t*.6, i) for i, m in enumerate(mi)]; b.at(t, (0, 110, 16))
        for i, (p_, x, y, yw) in enumerate(zip(P, (.15, -.95, 1.35, -1.75, 2.1, -.42, .78), (3.6, 3.75, 3.5, 3.3, 3.2, 2.75, 2.7), (180, 172, 190, 168, 194, 176, 184))): b_ = math.sin(t*1.7+i); pt = i == 1; p_.place((x, y, tr.z(x, y)+.02), yw); p_.pose(hr=(.30, -.42, 1.02+.02*b_) if pt else (.31, -.02, .66), bob=-.02+.004*b_, lean=(2, 0, b_), head=(-7, 0, 9*math.sin(t*.7+i*2)))
        k = ease(t, -.5, 7); fly(c, (.5-.4*k, -3.2+.7*k, 1.75+.35*k), (0, 30, 5.6+1.4*k), 25, .3*math.sin(t*.8)); focus(c, (0, 3.6, 1.3), 6)
    return f
RING = [(106, 1.86), (147, 1.72), (62, 1.76), (181, 1.66), (18, 1.66), (214, 1.62), (-27, 1.62)]      # where each one sits: angle round the fire, distance
def night(k=1.3): A = dawn(38, 150, k, key='#9fc0ee', warm='#26384a', cool='#152230', top='#0b1420', strength=.75, dist=34, glow=.05, low=1., hs=60, cap=.93, soft=1.5, cloud=.6); SUN[0] = Vector((0, -1, 0)); return A      # no rays from the moon: the grade would smear the fire
def campset():
    night(); tr = Trail(.55, .12, 5.2); tr.mid = lambda y: 0*np.asarray(y, float); floor(tr, -15, 15, -9, 18, .16); woods(tr, -4, 17, 9, 14, lambda x, y: math.hypot(x, y) < 5.4 or (y < 1 and abs(x) < 4.6), 640, 15); fi = Fire((0, 0, tr.z(0, 0)), 1.05); g0 = tr.z(0, 0); bk = barkmat(); st = barkmat()
    for a in (0, 120, 240): tube([(.62*math.cos(R(a+20)), .62*math.sin(R(a+20)), g0-.05), (0, 0, g0+1.42), (-.06*math.cos(R(a+20)), -.06*math.sin(R(a+20)), g0+1.56)], [.026, .022, .016], bk, 7)
    pt = pot((0, 0, g0+.66), 1.); tube([(0, 0, g0+1.42), (0, 0, g0+1.10)], .008, mat('iron', '#2a2a2e', .3, .5, .7, scale=5), 5); F_ = [fish(None, (.52*math.cos(R(a)), .52*math.sin(R(a)), g0+.50), (0, 18, a), 1.) for a in (-35, -10, 150, 205)]
    for a, d, l in ((112, 1.80, 2.3), (32, 1.74, 2.2), (190, 1.66, 2.1), (-22, 1.62, 1.1)): u = V3(math.cos(R(a)), math.sin(R(a)), 0); v = V3(-u.y, u.x, 0); ink(tube([u*d+v*l*(k-.5)*(1 if a != -95 else 0)+V3(0, 0, tr.z(u.x*d, u.y*d)+.20) for k in ((0, .33, .66, 1) if a != -95 else (0, .0001, .0002, .0003))] if a != -95 else [u*(d+.0)+v*(-.98)+V3(0, 0, -3), u*d+v*(-.97)+V3(0, 0, -3)], .20, bk, 14), .012)
    return tr, fi, g0, pt, F_
def sit(P, tr, t, look=None, lean=None, hands=None):
    for i, (p, (a, d)) in enumerate(zip(P, RING)):
        x, y = d*math.cos(R(a)), d*math.sin(R(a)); yaw = math.degrees(math.atan2(-math.cos(R(a)), math.sin(R(a)))); s_ = osc(t, i+1, 1.3); k = dict(lean=(9+1.6*s_+(lean[i] if lean else 0), 0, 2*s_), head=(-4+2*osc(t, i+5, .8), 0, (look[i] if look else 14*osc(t, i+3, .55)))); k.update((hands or {}).get(i, {})); seated(p, x, y, tr.z(x, y)+.36, yaw, **k)
def camp():      # supper; for a moment it is almost a holiday
    tr, fi, g0, pt, F_ = campset(); P = crew7(); c = camera((0, -5, 2), (0, 0, 1), 30); mi = [Mist((0, 0, g0+1.3), .34, .12, '#b09070')]; ld = tube([(0, 0, 0), (0, 0, .62)], .012, mat('spoon', '#7a5636', .3, .7), 7); bowl = mat('bowl', '#8a5f38', .4, .7, scale=8); B = [lathe([(.001, 0), (.05, .004), (.085, .05), (.078, .05), (.045, .012), (.001, .012)], bowl, 20) for _ in range(3)]; tw = area((0, -7, 5), (0, 0, 1), 4, 26, '#6f94c4')
    def f(t):
        fi.at(t, 1., (.05*math.sin(t*.8), 0)); st = 2*math.pi*t/1.7; tip = V3(.09*math.cos(st), .09*math.sin(st), g0+.88); sit(P, tr, t, None, None, {3: dict(hr=(.05+.05*math.cos(st), -.62+.05*math.sin(st), 1.02)), 1: dict(hl=(-.10, -.36, .88), hr=(.10, -.36, .88+.10*max(0, math.sin(t*1.5)))), 5: dict(hl=(-.10, -.36, .88), hr=(.10, -.36, .88)), 2: dict(hl=(-.10, -.36, .86), hr=(.10, -.36, .86))}); bpy.context.view_layer.update(); h = P[3].root.matrix_world@Vector(P[3].hands['r']); ld.matrix_world = Matrix.Translation(tip)@(h+V3(0, 0, .06)-tip).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        for b, i in zip(B, (1, 5, 2)): m = P[i].root.matrix_world; b.location = (m@Vector(P[i].hands['l'])+m@Vector(P[i].hands['r']))/2+V3(0, 0, -.01)
        for i, e in enumerate((('calm', 'happy'), ('happy', 'awe'), ('calm', 'smirk'), ('happy', 'happy'))): act(P[i], t, [(0, e[0]), (1.6+.4*i, e[1])], look=((0, (0, -.2)), (1.2+.5*i, (.4*(-1)**i, 0))), blink=(.9+.4*i, 3.1+.3*i))
        mi[0].at(t); mi[0].o.location.z += .12*math.sin(t); k = t/7; fly(c, (.75-.7*k, -4.25+.35*k, 1.85-.1*k), (.0, .5, g0+1.02), 25, .3*math.sin(t*.7)); focus(c, (0, 0, .9), 3.6)
    return f
def eyes():      # the sound. every head turns. the fire sinks, and the forest looks back
    tr, fi, g0, pt, F_ = campset(); P = crew7(); c = camera((0, -5, 2), (0, 0, 1), 30); tw = area((0, -7, 5), (0, 0, 1), 4, 18, '#6f94c4'); r = random.Random(12); E = []; S_ = [(-3.0, 3.6, 1.25), (-1.9, 4.6, 2.15), (-.7, 5.2, 1.55), (.55, 4.9, 2.6), (1.7, 4.5, 1.45), (2.9, 3.9, 2.3), (-3.5, 4.4, 3.2), (3.5, 4.9, 3.5), (-1.3, 5.9, 3.6), (1.4, 6.0, 3.9), (.2, 6.4, 5.0), (-2.6, 6.2, 4.7), (2.7, 6.3, 5.2), (-.4, 7.6, 2.9), (3.9, 6.8, 1.9), (-4.4, 6.4, 2.0)]
    for i, (x, y, z) in enumerate(S_): E.append((Watcher((x, y, z+g0-.3), math.degrees(math.atan2(-x, y+3))*1.0, r.uniform(.95, 1.45), 1.5, i, arms=False), 2.6+.13*i+r.uniform(0, .12)))
    def f(t):
        k = 1-.80*sm(t, 1.7, .9); fi.at(t, k, (.5*sm(t, 1.4, .3)*(1-sm(t, 2.4, .8)), .25*sm(t, 1.4, .3)*(1-sm(t, 2.4, .8)))); n = sm(t, 1.0, .35); sit(P, tr, t, [n*q for q in (24*math.sin(t*1.1), -34, 38, 30, -40, 25, -20)], [-7*n]*7, {1: dict(hl=(-.24, -.26, 1.20*n+.86*(1-n)), hr=(.24, -.26, 1.20*n+.86*(1-n)))} if n > 0 else None)
        for i, e in enumerate(('stern', 'terror', 'worry', 'shock')): act(P[i], t, [(0, 'calm'), (1.0+.08*i, 'shock'), (2.4, e)], look=((0, (0, 0)), (1.1, (.4*(-1)**i, .3))), blink=(.6,))
        for w, a in E: w.at(t, sm(t, a, .16), (0, -.35))
        q = ease(t, .8, 5.5); fly(c, (.35-.3*q, -4.2+.5*q, 1.75), (.0, .9, g0+1.35+.75*q), 25-1*q, 0); focus(c, (0, 1.2, .9), 4.5)
    return f
def ridge():      # days: small people, a long back of land, a low sun
    dawn(7, 176, 6.0, key='#ffb060', warm='#ff9d4e', cool='#6d6f94', top='#33517f', strength=.62, dist=420, low=.25, hs=16, cap=.75, glow=1.5, cloud=.44); H = lambda x, y: 1.5*math.sin(x*.11+.6)+.5*math.sin(x*.31)-.035*(y)**2
    class R_:
        def w(s, a, b, z=0.): return Vector((a, b, z))
        def g(s, a, b): return H(a, b)
        def yaw(s, da, db): return math.degrees(math.atan2(da, -db))
    X, Y = np.meshgrid(np.arange(-44, 45, .7), np.arange(-15, 16, .7), indexing='ij'); Z = np.vectorize(H)(X, Y)+.12*nfbm(X, Y, .7, 3, 3); n, k = X.shape; i, j = np.meshgrid(np.arange(n-1), np.arange(k-1), indexing='ij'); a = (i*k+j).ravel(); mesh('rid', np.stack([X, Y, Z-.05], -1).reshape(-1, 3), np.stack([a, a+k, a+k+1, a+1], 1), mat('ridg', '#4a5526', .5, .9, scale=.8), smooth=True); p = RF.Plant(3); r = p.r
    for _ in range(260):
        x, y = r.uniform(-34, 34), r.uniform(-11, 9)
        if abs(y) > 1.1: p.put((x, y, H(x, y)-.05), [RF.FERN, 6, 7, 8], r.uniform(.25, .7))
    for x, y, q in ((-13, 5, 1.0), (-15.5, 3, .8), (12.5, 5, 1.1), (15, 2.4, .8), (18, 4, 1.)): p.put((x, y, H(x, y)-.3), [0, 1, 2, 3], q)
    for _ in range(240): x, y = r.uniform(-190, 190), r.uniform(60, 300); p.put((x, y, -24+r.uniform(-3, 3)+14*math.sin(x*.03)), RF.DOME if r.rand() < .7 else [0, 1, 2, 3], r.uniform(2, 4.2))
    p.done(); sh = R_(); W = [(q, Gait(q, sh, lambda d: (d, 0.), (lambda a0: lambda t: a0+.95*t)(-1.2-1.35*i), .50, .37*i % 1, .02)) for i, q in enumerate(crew7())]; b = Birds(14, (0, 0, 0), (14, 34), 1.8, seed=9); mi = [Mist((x, 120, -16), 46, .4, '#ffc793', .28) for x in (-60, 10, 70)]; c = camera((0, -16, 1), (0, 0, 3), 30)
    def f(t):
        for i, (q, g) in enumerate(W): g.at(t, look=16*math.sin(t*.8+i*1.7), tired=.6, lean=5)
        b.at(t, (4, 60, 16)); [m.at(t, i) for i, m in enumerate(mi)]; k = t/5; fly(c, (-3.6+2.4*k, -15, .2), (-3.6+2.6*k, 0, 4.2), 30, 0)
    return f
def nightwalk():      # nights: one lantern, and what steps back out of its light
    night(1.1); tr = Trail(); floor(tr, -14, 14, -9, 26); woods(tr, -3, 24, 4, clear=lambda x, y: y < -.8 and abs(x) < 4.2); W = []; lp = lathe([(.001, 0), (.075, .005), (.075, .03), (.055, .035), (.055, .16), (.075, .165), (.03, .22), (.001, .225)], mat('lampm', '#3a3028', .3, .5, .5), 20); gm, t_ = newmat('lampg'); e = t_.node('ShaderNodeEmission'); e.inputs[0].default_value = hx('#ffb347'); e.inputs[1].default_value = 7; o = t_.node('ShaderNodeOutputMaterial'); t_.l.new(e.outputs[0], o.inputs[0]); gl = lathe([(.001, .04), (.060, .045), (.066, .10), (.060, .155), (.001, .158)], gm, 20, lp); gl.visible_shadow = False; lp.visible_shadow = False; L = link(bpy.data.objects.new('lampl', bpy.data.lights.new('lampl', 'POINT'))); L.data.color = hx('#ffa84f')[:3]; L.data.shadow_soft_size = .10
    for i, p in enumerate(crew7()): W.append((p, Gait(p, tr, (lambda i: lambda d: (d, float(tr.mid(-d))+.1+.24*math.sin(i*2.1)))(i), (lambda a0: lambda t: a0+.62*t)(-2.2-1.0*i), .46, .37*i % 1, .02)))
    r = random.Random(4); E = [(Watcher((x, y, z), math.degrees(math.atan2(-x, y+5)), s_, 1.5, 20+i, arms=False), 1.+.35*i) for i, (x, y, z, s_) in enumerate(((-1.95, .3, .9, .8), (2.3, 1.6, 1.3, .9), (-2.6, 3.4, 2.0, 1.), (2.9, 4.6, 2.5, 1.), (-1.9, 6.6, 3.0, 1.), (1.3, 8.5, 3.4, 1.1), (3.3, 2.6, 3.3, .9), (-3.2, 4.9, 3.7, .9)))]; c = camera((0, -6, 1.6), (0, 0, 1.4), 27); rim = area((0, 7, 6), (0, 0, 1), 3, 130, '#6f9ad8')
    def f(t):
        for i, (p, g) in enumerate(W): g.at(t, look=26*math.sin(t*1.0+i*1.9), **(dict(hr=(.34, -.42, 1.16+.02*math.sin(t*3))) if i == 0 else {}))
        for i, e_ in enumerate((((0, 'stern'),), ((0, 'worry'), (2.2, 'shock')), ((0, 'stern'),), ((0, 'worry'),))): act(W[i][0], t, list(e_), look=((0, (.4, 0)), (1.6, (-.4, .2))), blink=(1.1+.3*i, 3.))
        bpy.context.view_layer.update(); h = W[0][0].root.matrix_world@Vector(W[0][0].hands['r']); lp.location = h+V3(.015*math.sin(t*4), 0, -.24); L.location = h+V3(0, -.05, -.14); L.data.energy = 62*(.93+.05*math.sin(t*11)+.03*math.sin(t*17)); [w.at(t, sm(t, a, .2), (0, 0)) for w, a in E]; k = t/5; fly(c, (.5-.3*k, -5.0+.3*k, 1.4), (.05, 0, 1.75), 26, .4*math.sin(t)); focus(c, (0, -1.4, 1.4), 4.)
    return f
def river(tr, x0, x1, y0, y1, z, step=.09):      # brown flood water, running from left to right
    X, Y = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step), indexing='ij'); n, k = X.shape; i, j = np.meshgrid(np.arange(n-1), np.arange(k-1), indexing='ij'); a = (i*k+j).ravel(); m, t = newmat('flood'); h = t.node('ShaderNodeAttribute', attribute_name='foam').outputs['Fac']; b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], t.ramp(h, [(.0, hx('#2f3a30')), (.45, hx('#5d6450')), (.75, hx('#aeb7a6')), (1., hx('#e6ebe2'))])); b.inputs['Roughness'].default_value = .16; o_ = t.node('ShaderNodeOutputMaterial'); t.l.new(b.outputs[0], o_.inputs[0]); V = np.stack([X, Y, 0*X+z], -1).reshape(-1, 3); o = mesh('flood', V, np.stack([a, a+k, a+k+1, a+1], 1), m, smooth=True); at = o.data.attributes.new('foam', 'FLOAT', 'POINT')
    def f(t, P):
        u = X-3.4*t; Z = .10*nfbm(u, Y*1.6, .55, 3, 3)+.05*np.sin(u*2.1+1.3*np.sin(Y*1.1+t))+.035*nfbm(u-1.2*t, Y*2.2, 1.7, 8, 2); F = np.clip(1.5*nfbm(u*.55, Y*2.4, 1.1, 12, 4)+.12, 0, 1)*.7
        for x, y in P: d = np.hypot(X-x, (Y-y)*1.1); w = (X > x)*np.exp(-((Y-y)/(.20+.13*np.maximum(0, X-x)))**2)*np.exp(-np.maximum(0, X-x)/1.1); Z += .13*np.exp(-((X-x+.22)**2+(Y-y)**2)/.05)-.07*w; F += .85*np.exp(-(d/.36)**4)+.65*w*(.6+.8*nfbm(u, Y*3, 2.2, 5, 2))
        q = V.copy(); q[:, 2] += Z.ravel(); o.data.vertices.foreach_set('co', q.astype(np.float32).ravel()); at.data.foreach_set('value', np.clip(F, 0, 1).astype(np.float32).ravel()); o.data.update()
    return f
WET = dict(el=48, az=150, power=3.4, key='#cfdde2', warm='#a9bab8', cool='#7f959c', top='#6a7f8a', strength=.95, dist=48, glow=.1, low=1., hs=60, cap=.95, soft=8, cloud=.9)
class Flash:      # lightning: two beats, and the forest is a drawing for an instant
    def __init__(s, L, p=(4, 9, 13)): s.T = L; s.l = area(p, (0, 0, 1), 5, 0, '#d8e8ff')
    def at(s, t): s.l.data.energy = 5200*sum(max(0, 1-abs(t-a-.03)/.05)+.7*max(0, 1-abs(t-a-.17)/.09) for a in s.T)
def blown(n=90, col='#7f8f36', seed=2):      # leaves torn off and carried through the picture
    d = Droplets(n, col, 0., seed); q = np.random.RandomState(seed).rand(n, 6)
    def f(t, c=(0, -1, 1.6), v=7.): u = (q[:, 0]*16-v*t*(.7+.6*q[:, 1])) % 16; d.set(np.stack([8-u+c[0], c[1]+(q[:, 2]-.12)*7+.4*np.sin(t*5+q[:, 3]*6), c[2]+(q[:, 4]-.45)*4+.35*np.sin(t*6.5+q[:, 5]*6)], 1), .018+.025*q[:, 5], np.stack([-0*u-v, 1.5*np.sin(t*7+q[:, 3]*6), 2*np.cos(t*8+q[:, 5]*6)], 1), .16, 1.6)
    return f
def gale():      # the storm finds them again on land: bent double, and then the forest falls across the path
    dawn(**WET); SUN[0] = Vector((0, -1, 0)); tr = Trail(seed=2); floor(tr, -14, 14, -9, 26); woods(tr, -3, 24, 21, clear=lambda x, y: y < .5 and abs(x) < 5); W = []; rn = Rain(900, 1., (-9, -2)); lv = blown(); fl = Flash((.55, 2.75)); c = camera((0, -6, 1.6), (0, 0, 1.4), 27); fill = area((1.5, -6, 3.5), (0, 0, 1), 2.5, 230, '#cfe0e6'); fb = fallbark(); hv = empty('fallen', (5.4, -1.95, .30)); tk = ink(tube([(0, 0, z) for z in np.linspace(0, 13, 14)], [.52-.022*i for i in range(14)], fb, 24, hv), .016); [ink(tube([(.25, b_*.3, z), (.62, b_*.5, z+.10), (.62+l_*.6, b_*.8, z+.30), (.62+l_, b_*.9, z+.62)], [.12, .085, .06, .022], fb, 10, hv), .010) for z, b_, l_ in ((4.35, .5, -.45), (5.55, -.6, .30), (6.45, .7, .75))]; p = RF.Plant(6); [p.put((.36, b_, z), [RF.FERN, 6, 7, 8][i % 4], .31, (1.3, b_*2, .5*math.sin(i*2.)))  for i, (z, b_) in enumerate(((4.15, .2), (4.75, -.25), (5.95, .2), (6.75, -.2), (7.1, .2)))]; [p.put((.3*math.cos(i*2.1), .3*math.sin(i*2.1), 7.6+i*.42), [RF.FERN, 6, 7, 8], .75, (1.4*math.cos(i), 1.4*math.sin(i), i)) for i in range(12)]; p.done(parent=hv); mud = Droplets(110, '#4d4030', 0., 5); q = np.random.RandomState(7).rand(110, 5)
    d = lambda a0: lambda t: a0+.62*min(t, 2.9)-.30*sm(t, 2.95, .5)
    for i, p_ in enumerate(crew7()): W.append((p_, Gait(p_, tr, (lambda i: lambda s: (s, float(tr.mid(-s))+.5*math.sin(i*2.4)))(i), d(-.75-.95*i), .46, .37*i % 1, .02)))
    TF = 3.5
    def f(t):
        u = max(0, min(1, (t-2.65)/(TF-2.65))); an = 88*u**2.4-(2.2*math.sin(math.pi*min(1, max(0, (t-TF)/.35))) if t > TF else 0); hv.rotation_euler = (0, R(-2-an), R(4)); sh_ = math.exp(-(t-TF)*5)*.09 if t > TF else 0
        for i, (p_, g) in enumerate(W): gu = .6+.4*math.sin(t*2.3+i); k = sm(t, 2.95+.05*i, .3); g.at(t, look=-16+10*math.sin(t*1.3+i), lean=(17+5*gu)*(1-k)-14*k, **(dict(hr=(.16+.1*k, -.40, 1.22+.12*k+.02*gu), hl=(-.42, -.05-.2*k, .80+.35*k)) if i % 2 == 0 else dict(hl=(-.14-.2*k, -.40, 1.20+.1*k), hr=(.40, -.1-.2*k, .72+.4*k))))
        for i, (p_, _) in enumerate(W[:4]): act(p_, t, [(0, 'strain'), (2.75+.06*i, 'shock'), (3.3, ('shock', 'scream', 'shock', 'scream')[i])], look=((0, (0, -.2)), (2.75, (.6, .5))), blink=(.5+.3*i, 1.7))
        fl.at(t); lv(t); s_ = t-TF
        if s_ > 0: v = np.stack([(q[:, 0]-.5)*1.5, (q[:, 1]-.6)*3.5, 1.2+3.4*q[:, 2]], 1); P = np.stack([(q[:, 3]-.5)*6, -1.95+0*q[:, 0], .15+0*q[:, 0]], 1)+v*s_+np.array([0, 0, -4.9])*s_*s_; mud.set(P, (.015+.035*q[:, 4])*(P[:, 2] > 0), v+np.array([0, 0, -9.8])*s_, .04)
        else: mud.set(np.zeros((110, 3))-50, np.zeros(110))
        k = t/6; fly(c, (.3+sh_*math.sin(t*61), -5.7-.35*sm(t, 3., .5), 1.6+sh_*math.sin(t*47)), (0, 0, 1.45), 27, 1.4*math.sin(t*1.7)); focus(c, (0, -.6-.5*sm(t, 3.3, .4), 1.4), 6.5); rn.at(t, c)
    return f
def flood():      # no way but through: a rope, seven people, and the river wants the youngest
    dawn(**{**WET, 'dist': 26}); SUN[0] = Vector((0, -1, 0)); tr = Trail(.8, .1, 5.2, 3); tr.mid = lambda y: 1.5+0*np.asarray(y, float); woods(tr, 3.4, 20, 23, 16, lambda x, y: y < 4.2, 620, 16); floor(tr, -16, 16, 2.6, 24); wt = river(tr, -9, 9, -6.5, 5.2, .62); P = crew7(); X = (1.55, .55, -.45, -1.40, 2.55, -2.35, 3.5); rn = Rain(1000, 1., (9, -2), seed=4); lv = blown(60, '#6f7f30', 5); fl = Flash((.3, 3.4), (-4, 9, 12)); fill = area((-1.5, -6, 4), (0, 0, 1), 3, 210, '#c3d6dc'); c = camera((0, -6, 2), (0, 0, 1), 30); ro = mat('ropew', '#a58c60', .3, .9, scale=20); spr = Droplets(160, '#dfe9e8', .1, 7); q = np.random.RandomState(9).rand(160, 5); RP = tube([(x, 0, 0) for x in np.linspace(-9, 9, 73)], .028, ro, 7); v0 = np.empty(len(RP.data.vertices)*3, np.float32); RP.data.vertices.foreach_get('co', v0); v0 = v0.reshape(-1, 3)
    def f(t):
        sl = sm(t, 2.0, .55); gr = sm(t, 3.05, .35); bk = sm(t, 4.4, 1.0); lost = sl*(1-.72*bk); rz = lambda x: 1.33+.05*np.sin(x*1.3+t*3.2)+.03*np.sin(x*3+t*7)-.16*lost*np.exp(-((x-.75)/.9)**2); ry = lambda x: -.30-.10*np.sin(x*.7+t*1.7)-.12*lost*np.exp(-((x-.75)/.9)**2); V = v0.copy(); V[:, 1] += ry(v0[:, 0]); V[:, 2] += rz(v0[:, 0]); RP.data.vertices.foreach_set('co', V.ravel()); RP.data.update(); B = []
        for i, (p, x) in enumerate(zip(P, X)):
            b_ = math.sin(t*2.4+i*1.7); x_ = x+.10*t+.03*b_; y_ = .06*math.sin(i*2.); z_ = .02+.03*math.sin(t*3.1+i); s_ = p.scale; hz = lambda xx: ((rz(xx)-z_)/s_)
            if i == 1:      # Ben loses the bed of the river
                x_ += .55*lost; y_ -= .30*lost; z_ -= .34*lost; p.place((x_, y_, z_), 18*math.sin(t*2)*lost+10); p.pose(hl=lerp(V3(-.2, -.40, hz(x_)), V3(-.36, -.30, 1.42+.10*math.sin(t*9)*(1-gr)), lost), hr=lerp(V3(.2, -.40, hz(x_)), V3(.52, -.10, 1.50+.12*math.sin(t*8+1)*(1-gr)), lost), lean=(4+9*lost, 0, -14*lost+5*b_*lost), head=(-14*lost, 0, 18*lost))
            else:
                cap = i == 0; p.place((x_, y_, z_), 14*b_*.3-8); g_ = gr*(1-.0*bk) if cap else 0; bt = V3(-.28, -.62, .92); p.pose(hl=lerp(V3(-.2, -.40, hz(x_)), bt, g_), hr=(.2, -.40, hz(x_+.15)), lean=(6+3*b_+7*g_, 0, -7+2*b_-7*g_), head=(-2, 0, (-34 if i in (0, 4, 6) else 34)*sl+6*b_))
            B.append((x_, y_))
        act(P[0], t, [(0, 'strain'), (2.1, 'shock'), (3.0, 'scream')], look=((0, (.2, 0)), (2.1, (-.6, -.2))), blink=(1.1,)); act(P[1], t, [(0, 'worry'), (1.95, 'scream'), (4.6, 'terror')], look=((0, (0, 0)), (2.2, (.5, .5))), blink=(.8,)); act(P[2], t, [(0, 'strain'), (2.2, 'scream')], blink=(1.5,)); act(P[3], t, [(0, 'strain'), (2.3, 'scream')], blink=(1.2,))
        wt(t, B); fl.at(t); lv(t, (0, -.5, 2.2), -7.); m = len(B); w = (np.arange(160) % m); a = (t*(1.3+q[:, 0])+q[:, 1]) % 1; T_ = a*.55; bp_ = np.array(B)[w]; v = np.stack([.4+1.6*q[:, 2], (q[:, 3]-.5)*1.6, 1.0+1.5*q[:, 4]], 1); S_ = np.stack([bp_[:, 0]-.18, bp_[:, 1]-.05+(q[:, 1]-.5)*.3, np.full(160, .74)], 1)+v*T_[:, None]; S_[:, 2] -= 4.9*T_**2; spr.set(S_, (.006+.014*q[:, 4])*(1-a), v, .05)
        k = t/6; fly(c, (.75, -5.5+.4*k, 1.85+.05*math.sin(t*1.9)), (.80, 0, 1.22), 28, 1.6*math.sin(t*1.5)); focus(c, (.6, 0, 1.2), 4.5); rn.at(t, c)
    return f
def escape():      # they run. behind them the eyes go out, one after another, as something passes in front
    night(3.2); tr = Trail(seed=5); floor(tr, -14, 14, -10, 34); T_ = woods(tr, -3, 32, 31, clear=lambda x, y: y < -.5 and abs(x) < 4.2); rn = Rain(700, 1., (-5, 3), seed=6); fl = Flash((.9, 3.1), (1, 15, 11)); lv = blown(50, '#5d6a30', 8); rim = area((0, 9, 6), (0, 0, 1), 4, 900, '#86a9e0'); fill = area((1, -7, 3), (0, -1, 1), 2.5, 260, '#a9c0d8'); c = camera((0, -6, 1.6), (0, 0, 1.4), 27); W = []; r = random.Random(3); E = [(Watcher((r.uniform(1.9, 4.2)*(-1)**i, 3+1.5*i, r.uniform(.7, 3.6)), 0, r.uniform(.9, 1.3), 1.6, 40+i, arms=False), 4.6-.32*i) for i in range(12)]
    for i, p in enumerate(crew7()): W.append((p, Gait(p, tr, (lambda i: lambda d: (d, float(tr.mid(-d))+.62*math.sin(i*2.6+.4)))(i), (lambda a0: lambda t: a0+2.7*t)(-11.6-.95*((3, 0, 4, 1, 2, 5, 6)[i])), .82, .37*i % 1, .02)))
    def f(t):
        for i, (p, g) in enumerate(W): u = g.d(t)/(2*g.st)+g.ph; s_ = math.sin(2*math.pi*u); bk = max(0, math.sin(t*1.4+i*2.1))**6; g.at(t, look=70*bk*(-1)**i, lean=13, hl=(-.30, -.12+.30*s_, .84+.10*s_), hr=(.30, -.12-.30*s_, .84-.10*s_)); act(p, t, [(0, ('strain', 'scream', 'strain', 'terror', 'scream', 'terror', 'terror')[i])], look=((0, (.2*(-1)**i, 0)),), blink=(.7+.2*i,)) if i < 4 else None
        [w.at(t, 1-sm(t, a, .12), (0, 0)) for w, a in E]; fl.at(t); lv(t); k = t/5; a = min(1.4, max(g.d(t) for _, g in W)); fly(c, (.35+.05*math.sin(t*9), -3.6-1.5*k, 1.35+.04*math.sin(t*11)), (0, 3-2.*k, 1.45), 26, 1.8*math.sin(t*3.1)); focus(c, (0, max(-2.2, 10.6-2.7*t), 1.3), 4.5); rn.at(t, c)
    return f
def again():      # out of the trees, on to sand, and it is this sand. the sign had three marks
    A, sea, h, sh, E = coast(el=24, power=2.6, key='#dfe4e2', warm='#c4cbc8', cool='#8fa3a8', top='#7d929c', strength=.85, soft=5, cloud=.8, dist=240); sa = Sand(sh, 0, 13, -4, 9, .05); litter(sh, 3, 10, -2, 7, 130, keep=lambda a, b: math.hypot(a-8.1, b-2.2) < .5); bpy.context.view_layer.update(); M = h.sg.matrix_world.copy(); X = (M.to_3x3()@V3(1, 0, 0)).normalized(); n = (M.to_3x3()@V3(0, -1, 0)).normalized(); s0 = M.translation; q0 = s0-sh.e; sa_, sb_ = q0.dot(sh.u), q0.dot(sh.v); na, nb = n.dot(sh.u), n.dot(sh.v); L_ = math.hypot(na, nb); na /= L_; nb /= L_; ta, tb = -nb, na; fr = mat('freshcut', '#f0cd8e', .3, .8, scale=14); dk = MATS['carve']
    box((.098, .010, .192), (.345, -.068, .62), fr, .008, (0, R(-10), 0), h.sg); box((.064, .012, .160), (.342, -.071, .622), dk, .003, (0, R(-10), 0), h.sg); [box((.012, .008, .05), (.345+dx, -.069, .62+dz), fr, .002, (0, R(a_), 0), h.sg) for dx, dz, a_ in ((.058, .07, 35), (-.056, -.08, -40), (.05, -.10, 20))]; C = crew7(); W = []; c = camera((0, 0, 3), (0, 1, 3), 34); sd = Droplets(26, '#f3d9a4', .1, 3); q = np.random.RandomState(4).rand(26, 4); fill = area(s0+n*2.8-X*1.6+V3(0, 0, 2.3), M@V3(0, 0, 1), 2, 70, '#dce6e8')
    for i, (p, o, b0) in enumerate(zip(C, (.86, -.98, 1.75, -1.75, 2.6, -2.6, 3.4), (.95, .85, .7, .55, .4, .3, .2))): W.append((p, Gait(p, sh, (lambda o, b0: lambda d: (sa_-na*(b0+2.6-d)+ta*o, sb_-nb*(b0+2.6-d)+tb*o))(o, b0), (lambda i: lambda t: 2.6*ease(t, .1*i-.6, 2.1+.12*i))(i), .50, .37*i % 1, .045)))
    def f(t):
        world(t, sea, h, E, (-56, 316)); sa.at(t)
        for i, (p, g) in enumerate(W): b_ = math.sin(t*5.2+i*1.3); dn = sm(t, 2.1+.15*i, .6); g.at(t, lean=8+3*b_*.5+7*dn, tired=.8, head=(5*dn, 0, (-16 if o_[i] > 0 else 16)*dn), hl=(-.27, -.22, .56+.02*b_), hr=(.27, -.22, .56+.02*b_))
        for i, e in enumerate((('strain', 'shock'), ('strain', 'terror'), ('strain', 'shock'), ('strain', 'scream'))): act(C[i], t, [(0, e[0]), (2.6+.35*i, e[1])], look=((0, (0, 0)), (2.3, (-.4 if o_[i] > 0 else .4, -.5))), blink=(1.0+.2*i, 2.2))
        a = (t*.45+q[:, 0]) % 1; D = np.stack([.35+(q[:, 1]-.5)*.06+.05*a*(q[:, 2]-.5), -.11-.05*q[:, 3], .54-.55*a-.3*a*a], 1); sd.set(np.array([M@Vector(v) for v in D]), .0035+.004*q[:, 2]); k = ease(t, 2.4, 4.8); fly(c, M@lerp(V3(-.25, -4.3, 1.75), V3(.30, -2.35, 1.12), k), M@lerp(V3(.1, 0, 1.22), V3(.20, 0, 1.03), k), 30, .3*math.sin(t*.7)); focus(c, M@V3(0, lerp(V3(.5, 0, 0), V3(-.07, 0, 0), k).x, 1), 2.8)
    return f
o_ = (.86, -.98, 1.75, -1.75, 2.6, -2.6, 3.4)
def hutout(tr, x, y, yaw=0, glow=True):
    r = random.Random(7); z = tr.z(x, y); g = empty('hutx', (x, y, z)); g.rotation_euler = (0, 0, R(yaw)); W = mat('hutw', '#7a6148', .45, .9, scale=2.6, rnd=.4); D = mat('hutd', '#4c3a2b', .45, .92, scale=2.6, rnd=.35); th = mat('hutth', '#6f5f3b', .5, .95, scale=2.4, rnd=.3); mo = mat('hutmoss', '#6b8236', .5, .95, scale=6, rnd=.3)
    for i in range(20):
        a = -2.95+i*.312; top_ = 4.15-1.5*abs(a)/3
        if abs(a) > .72: ink(box((.295, .08, top_+.2), (a, -4., (top_-.2)/2+r.uniform(-.05, .05)), r.choice((W, W, D)), .014, (0, r.uniform(-.016, .016), 0), g), .010)
        else: ink(box((.295, .08, top_-2.35), (a, -4., 2.35+(top_-2.35)/2), W, .014, (0, r.uniform(-.01, .01), 0), g), .010)
    for sd in (-1, 1):
        for i in range(25): ink(box((.08, .295, 2.75+r.uniform(-.1, .1)), (sd*3., -3.85+i*.312, 1.3), r.choice((W, W, D)), .012, (0, 0, 0), g), .008)
        ink(tube([(sd*.80, -4.06, -.2), (sd*.78, -4.06, 2.45)], .085, D, 9, g), .012); ink(tube([(sd*3., -4.08, -.3), (sd*3., -4.08, 2.9)], .13, D, 9, g), .012); n, m = 18, 9; V = [(sd*3.75*(j/(m-1)), -4.75+9.*i/(n-1), 4.75-2.35*(j/(m-1))**.92+r.uniform(-.06, .06)-.18*math.sin(math.pi*i/(n-1))) for i in range(n) for j in range(m)]; o = mesh('hroof', V, [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(n-1) for j in range(m-1)], th, parent=g); q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = .22; ink(o, .014)
        for i in range(150): u = r.random(); a = -4.75+9.*r.random(); tube([(sd*3.75*u, a, 4.80-2.35*u**.92), (sd*(3.75*u+.28), a+r.uniform(-.05, .05), 4.80-2.35*(u+.10)**.92-.12)], [.030, .008], th, 4, g)
        for i in range(60): u = r.random()**.6; sphere(r.uniform(.07, .20), (sd*3.75*u, -4.6+8.6*r.random(), 4.80-2.35*u**.92), mo, 9, (1.3, 1.3, .4), g)
    ink(tube([(-.95, -4.08, 2.42), (.95, -4.08, 2.45)], .10, D, 9, g), .012); box((1.45, .05, 2.6), (0, -3.7, 1.15), mat('hvoid2', '#050505', .1, 1), 0, (0, 0, 0), g); dr = empty('door', (-.70, -4.0, 0), g); [ink(box((.225, .06, 2.32), (.13+.232*i, 0, 1.16), D, .012, (0, 0, 0), dr), .009) for i in range(6)]; [ink(box((1.34, .05, .13), (.70, -.05, z_), W, .01, (0, 0, 0), dr), .008) for z_ in (.45, 1.85)]; dr.rotation_euler = (0, 0, R(-26))
    ey = empty('emk', (0, -4.10, 3.10), g); ey.scale = [.80]*3; eyemark_(ey, mat('scorch', '#17100d', .2, 1), .062); [tube([(sd*x_, -4.12, 2.9+.05*k), (sd*(x_+.03), -4.16, 2.3-.1*k), (sd*x_, -4.14, 1.9-.2*k)], .014, mat('jvine', '#4d5a26', .4, .7, scale=4, rnd=.2), 5, g) for sd in (-1, 1) for k, x_ in enumerate((1.2, 1.6, 2.1, 2.6))]
    if glow: l = area(g.matrix_world@V3(.45, -3.75, 1.2) if 0 else V3(x+.62, y-3.8, z+1.2), V3(x+1.2, y-9, z), .25, 160, '#ffab4a')
    return g, dr
def board(par, w, h_, m, n=1, d=.05, seed=1): r = random.Random(seed); [ink(box((w*r.uniform(.96, 1.), d, h_/n*.96), (r.uniform(-.02, .02), 0, h_*((i+.5)/n-.5)), m, .012, (0, R(r.uniform(-1, 1)), 0), par), .008) for i in range(n)]
def hutboard(g):      # somebody has named it
    b = empty('nb', (0, -4.98, 3.42), g); b.rotation_euler = (R(-7), R(-2.5), 0); W_ = mat('nbw', '#a88a62', .45, .9, scale=2.6, rnd=.35); bl = mat('nbk', '#100a06', .1, 1); board(b, 5.3, .92, W_, 1, .07, 5); text('YOU HAVE BEEN THERE', .40, (0, -.058, -.01), (R(90), 0, 0), bl, .006, b).data.offset = .012; rp = mat('nbr', '#6b5230', .3, .9, scale=20); [tube([(sd*1.55, 0, .44), (sd*1.45, .10, 1.0)], .022, rp, 6, b) for sd in (-1, 1)]
def eyemark_(par, m, w):
    st = lambda P, r=w: tube([(x, 0, z) for x, z in P], r, m, 6, par); th = np.linspace(-.05, math.pi+.05, 22); st([(-.62*math.cos(a), .30*math.sin(a)) for a in th]); st([(-.62*math.cos(a), -.26*math.sin(a)) for a in th]); st([(.16*math.cos(a), .16*math.sin(a)) for a in np.linspace(0, 6.4, 24)]); sphere(.05, (0, 0, 0), m, 10, parent=par); [st([(x, -.42), (x+.03, -.70)]) for x in (-.24, 0, .24)]
def hut():      # the last morning: fog, no birds, and a door that is not quite shut
    dawn(24, 188, 3.4, key='#dfe6da', warm='#b9c4b4', cool='#8fa39c', top='#7d9690', strength=.95, dist=44, glow=.25, low=1., hs=60, cap=.95, soft=6, cloud=.8); tr = Trail(.8, .16, 2.6); floor(tr, -15, 15, -9, 26); hutboard(hutout(tr, .5, 13.4, 0)[0]); woods(tr, -2, 25, 14, 14, lambda x, y: (abs(x-.6) < 4.6 and 6.5 < y < 20) or (y < 3 and abs(x) < 3.4), 620, 16); W = []; c = camera((0, -4, 2), (0, 10, 2), 30); mi = [Mist((x, y, z), r_, o, '#cfd8d0', .5) for x, y, z, r_, o in ((-4, 8, .6, 3.6, .42), (4.6, 7, .5, 3.2, .42), (-5, 13, 3, 4, .4), (6, 14, 3.5, 4, .4))]
    P = crew7(); X = (.35, -.75, 1.45, -1.75, 2.45, -2.7, 3.3); Y = (4.4, 3.7, 3.7, 3.0, 2.9, 2.3, 2.2); wt = Watcher((-3.0, 4.3, tr.z(-3.0, 4.3)+.02), 150, 1., .3, 4); G = []
    for i, (p, x, y) in enumerate(zip(P, X, Y)): g = Gait(p, tr, (lambda x, y, i: lambda d: (-(y-1.9+d), x+.10*math.sin(d*1.3+i)))(x, y, i), None, .46, .37*i % 1, .02); D_ = g.rest(1.9); g.d = (lambda D_, i: lambda t: D_*ease(t, -1.2, 3.1+.16*((i*3) % 5)))(D_, i); G.append(g)
    def f(t):
        [m.at(t*.7, i) for i, m in enumerate(mi)]
        for i, (p, x, y) in enumerate(zip(P, X, Y)): b_ = math.sin(t*1.6+i*1.3); k = sm(t, 3.5+.2*(i % 3), .8); u = 9*sm(t, 2.6+.3*i, .7)*math.sin(i*2.6+1)+7*math.sin(t*.6+i*2); G[i].at(t, look=u, lean=2-(5 if i % 2 else 3)*k, **(dict(hr=lerp(V3(.31, -.03, .66), V3(.36, -.44, 1.02+.01*b_), k)) if i == 0 and k > 0 else {}))
        wt.at(t, .9, (0, 0)); k = ease(t, -.5, 7); fly(c, (.45-.1*k, -3.4+1.0*k, 2.9-.1*k), (.45, 9, 1.95), 30, .2*math.sin(t*.6)); focus(c, (0, 5.5, 1.5), 7)
    return f

if __name__ == '__main__':
    what, out = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (720, 1280, 6, 2))]; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); film(shot, out, range(a, b, st), w, h, spp, th)
