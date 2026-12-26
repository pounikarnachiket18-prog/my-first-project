"""Between the beach and the hut: into the forest, the walkers in the valley, the camp, what listens to the camp, days, and the hut in the fog. usage as landing.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from landing import *; from isl.jungle import *
def crew7(): return [cast('captain'), cast('sailor_ben'), cast('senior'), cast('sailor_joe'), mate(6), mate(4, 'worry'), mate(0, 'worry')]
FOREST = dict(el=52, az=28, power=8.0, key='#ffe2a6', warm='#d9c878', cool='#7fa08a', top='#6f9a86', strength=.75, dist=70, glow=.4, low=1., hs=80, cap=.90, soft=1.2)
def trail():      # single file under the giant trees; something on the trunk is not a stone
    dawn(**FOREST); tr = Trail(); floor(tr, -16, 16, -9, 34); T = woods(tr, -3, 32, 4, clear=lambda x, y: y < -.8 and abs(x) < 4.2); W = []; ink(tube([(-4.2, -3.0, .30), (-2.0, -2.75, .40), (-.50, -2.55, .33), (-.12, -2.48, .30)], [.36, .34, .30, .27], barkmat(), 20), .014)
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
def eyemark_(par, m, w):
    st = lambda P, r=w: tube([(x, 0, z) for x, z in P], r, m, 6, par); th = np.linspace(-.05, math.pi+.05, 22); st([(-.62*math.cos(a), .30*math.sin(a)) for a in th]); st([(-.62*math.cos(a), -.26*math.sin(a)) for a in th]); st([(.16*math.cos(a), .16*math.sin(a)) for a in np.linspace(0, 6.4, 24)]); sphere(.05, (0, 0, 0), m, 10, parent=par); [st([(x, -.42), (x+.03, -.70)]) for x in (-.24, 0, .24)]
def hut():      # the last morning: fog, no birds, and a door that is not quite shut
    dawn(24, 188, 3.4, key='#dfe6da', warm='#b9c4b4', cool='#8fa39c', top='#7d9690', strength=.95, dist=44, glow=.25, low=1., hs=60, cap=.95, soft=6, cloud=.8); tr = Trail(.8, .16, 2.6); floor(tr, -15, 15, -9, 26); hutout(tr, .5, 13.4, 0); woods(tr, -2, 25, 14, 14, lambda x, y: (abs(x-.6) < 4.6 and 6.5 < y < 20) or (y < 3 and abs(x) < 3.4), 620, 16); W = []; c = camera((0, -4, 2), (0, 10, 2), 30); mi = [Mist((x, y, z), r_, o, '#cfd8d0', .5) for x, y, z, r_, o in ((-4, 8, .6, 3.6, .42), (4.6, 7, .5, 3.2, .42), (-5, 13, 3, 4, .4), (6, 14, 3.5, 4, .4))]
    P = crew7(); X = (.35, -.75, 1.45, -1.75, 2.45, -2.7, 3.3); Y = (4.4, 3.7, 3.7, 3.0, 2.9, 2.3, 2.2); wt = Watcher((-3.0, 4.3, tr.z(-3.0, 4.3)+.02), 150, 1., .3, 4)
    def f(t):
        [m.at(t*.7, i) for i, m in enumerate(mi)]
        for i, (p, x, y) in enumerate(zip(P, X, Y)): b_ = math.sin(t*1.6+i*1.3); p.place((x, y, tr.z(x, y)+.02), 180+6*math.sin(i*2.3)); p.pose(hr=(.33, -.30, .92+.01*b_) if i == 0 else (.31, -.03, .66), hl=(-.31, -.03, .66), bob=-.02+.004*b_, lean=(2+b_*.6, 0, b_), head=(-5, 0, 7*math.sin(t*.6+i*2)))
        wt.at(t, .9, (0, 0)); k = ease(t, -.5, 7); fly(c, (.45-.1*k, -3.4+1.0*k, 2.9-.1*k), (.45, 9, 1.95), 30, .2*math.sin(t*.6)); focus(c, (0, 5.5, 1.5), 7)
    return f

if __name__ == '__main__':
    what, out = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (720, 1280, 6, 2))]; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); film(shot, out, range(a, b, st), w, h, spp, th)
