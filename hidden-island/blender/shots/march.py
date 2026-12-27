"""On the march: be ready | a rest that does not last | find the tall wood and leave | the sun goes down | stones, a spark, a fire. usage: as landing.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from follow import *
def blend(p, fa, fb, t, T, d=.34, live=False):      # fa until T, then fb, and in between a body on its way from one to the other; depends on t alone
    if t <= T: return fa(t)
    if t >= T+d: return fb(t)
    A = []
    for fn, u in ((fa, t if live else T), (fb, t)):
        p.pose = lambda **k: A.append(k); fn(u); del p.pose; A[-1] = (A[-1], p.root.location.copy(), p.root.rotation_euler.z)
    (a, la, ya), (b, lb, yb) = A; q = (t-T)/d; q = q*q*(3-2*q); dy = (yb-ya+math.pi) % (2*math.pi)-math.pi; k = {}
    for n in ('hl', 'hr', 'fl', 'fr', 'lean', 'head'): k[n] = tuple(V3(*a.get(n, (0, 0, 0))).lerp(V3(*b.get(n, (0, 0, 0))), q))
    k['bob'] = a.get('bob', 0)*(1-q)+b.get('bob', 0)*q; st_ = .045*math.sin(math.pi*q); w = 1 if (V3(*a['fl'])-V3(*b['fl'])).length > (V3(*a['fr'])-V3(*b['fr'])).length else 0; n = ('fr', 'fl')[w]; k[n] = (k[n][0], k[n][1], k[n][2]+st_); p.place(la.lerp(lb, q), math.degrees(ya+dy*q)); p.pose(**k)
def axe(p, side=1):      # carried on the shoulder, or in the hand: parented to the body
    q = empty('axe', (0, 0, 0), p.root); tube([(0, 0, -.30), (0, 0, .42)], .017, mat('axeh', '#a8713f', .3, .6), 7, q); ink(box((.035, .24, .11), (0, -.08, .36), mat('axei', '#9aa0a6', .2, .3, .7), .008, parent=q), .006); return q
def hold(q, h, tilt=(0, 0, 0)): q.location = h; q.rotation_euler = [R(x) for x in tilt]
def stand7(tr, P, Q, t, lift=.0): [p.place((x, y, tr.z(x, y)+lift), yw) for p, (x, y, yw) in zip(P, Q)]
def alert_():      # a fist goes up. nobody moves. back to back, eyes on the trees
    dawn(**{**FOREST, 'power': 6.6}); tr = Trail(); floor(tr, -16, 16, -9, 34); woods(tr, -3, 24, 17, clear=lambda x, y: y < .2 and abs(x) < 4., n=620); P = crew7(); Q = [(.05, -.9, 0), (-1.0, .2, -64), (.95, -.05, 58), (-.55, .95, -150), (1.5, .95, 118), (-1.75, 1.0, -96), (.45, 1.5, 172)]; ax = [(P[i], axe(P[i])) for i in (3, 4, 5)]; E = [Watcher((x, y, tr.z(x, y)+dz), yw, k, .7, i) for i, (x, y, dz, yw, k) in enumerate(((-2.75, 1.6, .5, 35, .9), (2.9, 2.2, .9, -30, .9), (-2.3, 4.2, 1.9, 18, .8), (2.1, 5.2, 2.5, -14, .8)))]; c = camera((0, -6, 1.6), (0, 0, 1.4), 27); fill = area((1.6, -5, 3.0), (0, 0, 1), 2.4, 210, '#e6e8c0'); shafts([((5-3*i, 5+3*i, 18), (-1.2+2*math.sin(i*2), 3+3*i, 0), .6) for i in range(5)])
    def f(t):
        fu = swing(t, .15, .28)*(1-sm(t, 1.55, .3)); sw = sm(t, 1.75, .35); an = math.sin(max(0, t-1.9)*1.9)
        for i, (p, (x, y, yw)) in enumerate(zip(P, Q)):
            a = .35+.10*i; k = sm(t, a, .4); g = osc(t, i, 1.9); y0 = 0 if i == 0 else (180-(10*(-1)**i) if False else yw*k+(1-k)*(8*(-1)**i)); p.place((x, y+.25*(1-k)*(i > 0), tr.z(x, y)), y0)
            if i == 0: p.pose(hl=mixv((-.30, -.08, .64), (-.46+.10*an, -.34, .92), sw), hr=mixv(mixv((.30, -.08, .64), (.30, -.10, 1.52), fu), (.52+.10*an, -.34, 1.02), sw), bob=-.03-.09*sw+.006*g, lean=(5+4*sw, 0, 6*an*sw), head=(-4, 0, 26*an*sw), fl=(-.17, .08, .055), fr=(.17, -.10, .055)); act(p, t, [(0, 'worry'), (.15, 'stern'), (1.6, 'shout'), (2.7, 'stern')], look=((0, (.4, .1)), (.7, (-.5, .1)), (1.5, (0, 0)), (2.3, (.5, .1)), (3.0, (-.5, .1))), blink=(.6, 1.5, 3.1), say=((1.6, 2.6),))
            else: p.pose(hl=mixv((-.29, -.06, .64), (-.24, -.36, .92), k), hr=mixv((.29, -.06, .64), (.20, -.38, 1.02), k), bob=-.02-.10*k+.006*g, lean=(4+5*k, 0, 3*g), head=(-3, 0, 22*osc(t, i+3, 1.3)*k), fl=(-.16, .07, .055), fr=(.16, -.09, .055)); act(p, t, [(0, 'awe'), (a, 'shock'), (1.9, ('', 'terror', 'stern', 'worry')[i])], look=((0, (.3*(-1)**i, .3)), (1.5+.1*i, (-.5*(-1)**i, .1))), blink=(1.1+.2*i, 2.9)) if i < 4 else None
        for p, q in ax: hold(q, Vector(p.hands['r'])+V3(0, 0, .02), (28, 0, 8))
        [e.at(t, sm(t, .9+.45*i, .22)*(1-sm(t, 3.0+.1*i, .15)), (-.3*(-1)**i, -.1)) for i, e in enumerate(E)]; q = ease(t, -.2, 4); fly(c, (-.9+1.4*q, -3.75+.25*q, 1.30), (.05, .1, 1.02), 26, .4*math.sin(t)); focus(c, (0, -.8, 1.2), 4.)
    return f
def restup():      # a stone, a root, the hat comes off. then the ground says something, and says it again
    dawn(**{**FOREST, 'power': 7.4}); tr = Trail(.5, .2); floor(tr, -16, 16, -9, 34); woods(tr, 1, 24, 21, clear=lambda x, y: y < 3.4 and abs(x) < 5, n=560); st = mat('rstone', '#77716a', .4, .85, scale=3, rnd=.3); P = crew7(); Q = [(.0, .15, 6), (-1.0, -.10, 24), (1.0, .0, -20), (-1.95, .55, 34), (1.95, .45, -34), (-.55, 1.25, 8), (.85, 1.35, -10)]; [ink(sphere(.30, (x, y+.05, tr.z(x, y)+.13), st, 18, (1.15+.1*math.sin(i*3), .95, .75)), .012) for i, (x, y, w) in enumerate(Q)]; c = camera((0, -6, 1.6), (0, 0, 1.4), 27); fill = area((1.6, -5, 3.0), (0, 0, 1), 2.4, 210, '#ffe9bd'); shafts([((5-3*i, 5+3*i, 18), (-1.2+2*math.sin(i*2), 3+3*i, 0), .6) for i in range(5)]); TH = (1.75, 2.75, 3.6); lf = [(ink(sphere(.035, (0, 0, 0), mat('fleaf#6b7a2c', '#6b7a2c'), 8, (1.6, 1, .2)), .003), random.Random(i)) for i in range(34)]
    def f(t):
        th = sum(math.exp(-(t-a)*6)*(t > a) for a in TH); up = [swing(t, 2.85+.07*i, .35) for i in range(7)]
        for i, (p, (x, y, yw)) in enumerate(zip(P, Q)):
            n = sm(t, 1.85+.06*i, .25); g = osc(t, i, 1.7); u = min(1, max(0, up[i])); z = tr.z(x, y); hop = .03*th
            hk = dict(hl=(-.22, -.30, .66), hr=(.22, -.30, .66))
            if i == 1: hk['hr'] = (.16, -.27, 1.34+.03*math.sin(t*5))      # wipes the forehead
            if i == 2: hk = dict(hl=(-.10, -.32, .92), hr=(.10, -.32, .96+.05*max(0, math.sin(t*2.2))))
            if i == 4: hk = dict(hl=(-.16, -.34, .56), hr=(.16, -.34, .56))
            if u < .02: seated(p, x, y, z+.34+hop, yw, lean=(16*(1-n)+1.5*g+2, 0, 2*g), head=(12*(1-n)-6*n, 0, (-34-8*g)*n+6*g*(1-n)), **{k: mixv(v, (-.32 if k == 'hl' else .32, -.24, .84), n) for k, v in hk.items()})
            else: v = u; p.place((x, y-.24*v, (z+.34+.07-.60*p.scale)*(1-v)+z*v), yw+24*v); p.pose(hl=mixv((-.32, -.24, .84), (-.38, -.22, .94), v), hr=mixv((.32, -.24, .84), (.38, -.22, .94), v), fl=mixv((-.10, -.44, .42), (-.15, .08, .055), v), fr=mixv((.10, -.44, .42), (.15, -.10, .055), v), bob=-.10*v, lean=(4+4*v, 0, 0), head=(-10-6*v, 0, -34))
            e0 = ('calm', 'worry', 'calm', 'happy')[i % 4]; act(p, t, [(0, e0), (1.8+.05*i, 'worry'), (2.8, ('shock', 'terror', 'shock', 'terror')[i % 4])], look=((0, (0, -.3)), (1.85, (.6, .2)), (2.8, (.5, .6))), blink=(.5+.2*i, 2.4), shut=(1-sm(t, 1.7, .1))*(i == 2)*.0) if i < 4 else None
        for o, r_ in lf: r_.seed(o.name); a = r_.uniform(1.75, 3.0); u = max(0, t-a); o.location = (r_.uniform(-3, 3)+.3*math.sin(u*4+a), r_.uniform(-1, 3), 4.6-1.1*u-r_.uniform(0, 2) if u > 0 else 50); o.rotation_euler = (u*3, u*2+a, u)
        q = ease(t, -.2, 4.2); fly(c, (.6-.9*q+.03*th*math.sin(t*47), -4.0+.3*q, 1.30+.03*th*math.sin(t*59)), (0, .3, .84+.12*q), 26, .4*math.sin(t)+.6*th*math.sin(t*41)); focus(c, (0, 0, .9), 4.)
    return f
def hurry():      # tall trees, straight ones. cut them and we go. now
    dawn(**{**FOREST, 'power': 7.}); tr = Trail(); floor(tr, -16, 16, -9, 34); woods(tr, -1, 24, 25, clear=lambda x, y: y < 1.5 and abs(x) < 3.6, n=560); P = crew7(); Q = [(.0, .75, 0), (-1.15, -.75, 150), (1.10, -.65, 210), (-1.9, .2, 120), (1.95, .25, 238), (-.80, -1.45, 172), (.95, -1.55, 192)]; ax = [(P[i], axe(P[i])) for i in (3, 4, 6)]; c = camera((0, -6, 1.6), (0, 0, 1.4), 27); fill = area((1.8, -3.6, 2.8), (0, .6, 1.1), 2.0, 230, '#ffe9bd'); shafts([((5-3*i, 5+3*i, 18), (-1.2+2*math.sin(i*2), 3+3*i, 0), .7) for i in range(5)]); giant(-2.6, 3.4, tr.z(-2.6, 3.4), .5, 22, 31); giant(2.9, 4.6, tr.z(2.9, 4.6), .55, 22, 47)
    def f(t):
        x, y, yw = Q[0]; b = osc(t, 1, 2.1); p1 = swing(t, .30, .28); bt = sum(bump2(t, a, .10, .16) for a in (.55, .95, 1.35)); up = swing(t, 1.65, .4)*(1-sm(t, 2.75, .3)); aw = swing(t, 2.95, .3); P[0].place((x, y, tr.z(x, y)), -4+8*up); P[0].pose(hl=mixv((-.28, -.10, .66), (-.24, -.34, .94), p1), hr=mixv(mixv(mixv((.28, -.10, .66), (.18, -.44, 1.12-.16*bt), p1), (.44, .02, 1.60), up), (.70, -.22, 1.10), aw), bob=-.02+.02*bt+.006*b, lean=(7+4*bt-9*up, 0, 8*up+8*aw), head=(-2-16*up, 0, 16*up+14*aw), fl=(-.15, .06, .055), fr=(.15, -.10, .055)); act(P[0], t, [(0, 'stern'), (.35, 'shout'), (1.6, 'shout'), (2.9, 'shout')], look=((0, (0, 0)), (1.65, (.4, .7)), (2.8, (.3, 0))), blink=(.3, 1.5, 2.7), say=((.35, 1.5), (1.7, 2.6), (2.95, 3.6)))
        for i, (p, (x, y, yw)) in enumerate(zip(P, Q)):
            if i == 0: continue
            g = osc(t, i, 1.7); lk = sm(t, 1.8+.05*i, .35)*(1-sm(t, 2.85, .3)); nd = bump2(t, 3.0+.06*i, .13, .16); p.place((x, y, tr.z(x, y)), yw); p.pose(hl=(-.28, -.06, .64), hr=(.20, -.16, .98) if i in (3, 4, 6) else mixv((.28, -.06, .64), (.12, -.28, 1.40), swing(t, 3.05, .3)*(i in (2, 5))), bob=-.02+.006*g+.02*bt*.4, lean=(3, 0, 2*g), head=(-4-22*lk+14*nd, 0, 10*g*.4+(16*(-1)**i)*lk), fl=(-.13, .04, .055), fr=(.13, -.05, .055)); act(p, t, [(0, 'worry'), (1.8, 'awe'), (3.0, 'stern')], look=((0, (0, 0)), (1.85, (0, .6)), (2.9, (0, 0))), blink=(.9+.2*i, 2.6)) if i < 4 else None
        for p, q in ax: hold(q, Vector(p.hands['r'])+V3(.0, 0, .05), (-32, 0, 0))
        q = ease(t, -.1, 3.9); fly(c, (.62-.30*q, -3.15+.35*q, 1.52-.12*q), (.0, .75, 1.12+.10*bump2(t, 1.7, .6, .8)), 27, .4*math.sin(t)); focus(c, (0, .7, 1.2), 3.6)
    return f
def sundown():      # round the shoulder of the mountain: the last light, straight in the eyes. here, then. for the night
    dawn(3.6, 176, 6.4, key='#ff9a4a', warm='#ff8a42', cool='#5f5f8a', top='#2a3f6e', strength=.62, dist=420, low=.25, hs=16, cap=.75, glow=1.8, cloud=.44); H = lambda x, y: .35*math.sin(x*.5+.6)*.5-.020*max(0, y-1.5)**2-.004*y*y+1.9*float(smooth(np.array(-x), 3.2, 10))*3.4; tr = Trail(); tr.z = H; X, Y = np.meshgrid(np.arange(-26, 27, .4), np.arange(-9, 26, .4), indexing='ij'); Z = np.vectorize(H)(X, Y)+.10*nfbm(X, Y, .8, 3, 3); n, k = X.shape; i, j = np.meshgrid(np.arange(n-1), np.arange(k-1), indexing='ij'); a = (i*k+j).ravel(); mesh('rid', np.stack([X, Y, Z-.05], -1).reshape(-1, 3), np.stack([a, a+k, a+k+1, a+1], 1), mat('ridg', '#4a5526', .5, .9, scale=.8), smooth=True); pl = RF.Plant(5); r = pl.r
    for _ in range(330):
        x, y = r.uniform(-14, 13), r.uniform(-3, 13)
        if not (abs(x) < 3.0 and y < 3.6): pl.put((x, y, H(x, y)-.05), [RF.FERN, 6, 7, 8] if r.rand() < .8 else RF.ROCK, r.uniform(.25, .7))
    for x, y, q in ((-6.5, 7, 1.1), (-8.5, 4, 1.), (6.8, 9, 1.1), (8.6, 5, .9), (5.3, 12, 1.)): pl.put((x, y, H(x, y)-.3), [0, 1, 2, 3], q)
    for _ in range(260): x, y = r.uniform(-190, 190), r.uniform(60, 300); pl.put((x, y, -24+r.uniform(-3, 3)+14*math.sin(x*.03)), RF.DOME if r.rand() < .7 else [0, 1, 2, 3], r.uniform(2, 4.2))
    pl.done(); P = crew7(); W = [(p, (.1+(.62*((q+1)//2))*(-1)**q*(q > 0), 1.6-.22*((q+1)//2)+.1*(q % 2), 1.4+.10*q)) for q, p in enumerate(P)]; mi = [Mist((x, 120, -16), 46, .4, '#ffb070', .28) for x in (-60, 10, 70)]; b = Birds(12, (0, 0, 0), (14, 34), 1.6, seed=9); fill = area((-1.8, -3.4, 2.4), (0, 1.4, 1.1), 2.2, 150, '#8fa0d8'); c = camera((0, -6, 1.6), (0, 0, 1.4), 27)
    def f(t):
        [m.at(t, i) for i, m in enumerate(mi)]; b.at(t, (6, 90, 10))
        for i, (p, (x, y, T)) in enumerate(W):      # they walk into frame, away from us, and stop one after another
            v = .95; u = min(t, T); g = osc(t, i, 1.5); walk(p, u, (x, y-v*p.scale*T), 180, v, .5, phase=.37*i % 1, ground=lambda q: 0); yy = p.root.location.y; p.root.location.z = H(x, yy)
            if t > T-.02:
                k = sm(t, T, .3); br = 1-k
                def stand(t, i=i, p=p, x=x, yy=yy, T=T, g=g, z=H(x, yy)):
                    if i == 0: sh = swing(t, 1.55, .4)*(1-sm(t, 2.45, .3)); tn = sm(t, 2.5, .6); pt = swing(t, 3.15, .35); p.place((x, yy, z), 180+158*tn); p.pose(hl=(-.30, -.06, .64), hr=mixv(mixv((.30, -.06, .64), (.12, -.32, 1.40), sh), (.46, -.36, .52), pt), bob=-.02+.006*g, lean=(2+4*pt, 0, 5*pt), head=(-4+10*pt, 0, 8*pt), fl=(-.13, .04+.06*math.sin(math.pi*tn), .055+.05*math.sin(math.pi*tn)), fr=(.13, -.04, .055))
                    else: ln = sm(t, 3.3+.08*i, .4); p.place((x, yy, z), 180); p.pose(hl=(-.28, -.05, .62-.03*ln), hr=(.28, -.05, .62-.03*ln), bob=-.02-.03*ln+.006*g, lean=(2+7*ln, 0, 2*g), head=(-3+5*ln, 0, 7*g), fl=(-.12, .03, .055), fr=(.12, -.03, .055))
                def halt(u, i=i, p=p, x=x, y=y, T=T, z=H(x, yy)): walk(p, T, (x, y-v*p.scale*T), 180, v, .5, phase=.37*i % 1, ground=lambda q: 0); p.root.location.z = z
                blend(p, halt, stand, t, T, .3)
                if i == 0: act(p, t, [(0, 'awe'), (3.0, 'stern'), (3.3, 'calm')], look=((0, (0, 0)), (3.2, (.3, -.4)), (3.8, (0, 0))), blink=(2.9, 4.0), say=((3.1, 4.1),))
        q = ease(t, -.3, 4.8); fly(c, (.55-.35*q, -3.35+.3*q, 1.05+.15*q), (.1, 6, 1.35), 25, .3*math.sin(t*.8))
    return f
def bonfire():      # a ring of stones. two flints. a spark; another; and the dark steps back
    night(1.5); tr = Trail(.55, .12, 5.2); tr.mid = lambda y: 0*np.asarray(y, float); floor(tr, -15, 15, -9, 18, .16); woods(tr, -4, 17, 9, 14, lambda x, y: math.hypot(x, y) < 5.4 or (y < 1 and abs(x) < 4.6), 640, 15); g0 = tr.z(0, 0); fi = Fire((0, 0, g0), 1.05); st = sorted([o for o in fi.root.children if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith('fstone')], key=lambda o: math.atan2(o.location.y, o.location.x)); home = [o.location.copy() for o in st]; P = crew7(); print('stones', len(st)); S1 = [ink(sphere(.055, (0, 0, 0), mat('flint', '#4a4a52', .3, .5, scale=9), 10, (1.2, .8, .8), parent=P[0].root), .005) for _ in range(2)]; sp = Droplets(90, '#ffd070', 12., 4); q_ = np.random.RandomState(3).rand(90, 6); tw = area((-1.5, -6, 5), (0, 0, 1), 4, 190, '#7d9ad0'); du = area((3, 5, 4), (0, 0, .8), 3, 110, '#ff9a5a'); c = camera((0, -6, 1.6), (0, 0, 1.4), 27); HIT = (1.55, 1.95, 2.35); TF = 2.40
    PL = [(1, 1, .15), (2, 8, .30), (3, 4, .62), (1, 2, .95), (2, 10, 1.05), (4, 6, 1.2)]      # who sets which stone, and when it touches the ground
    def f(t):
        k = .02+.98*sm(t, TF, .5)*(.35+.65*sm(t, TF+.3, 1.6)); fi.at(t, k if t > TF else .0, power=165); [vis_(o, t < TF) for o, *_ in fi.fl]; fi.em.default_value = 0 if t < TF else fi.em.default_value; warm = sm(t, TF, 1.2); du.data.energy = 110*(1-.6*warm); tw.data.energy = 190*(1-.6*warm)
        for n, o in enumerate(st):
            pr = next((q for q in PL if q[1] == n % 12), None); o.location = home[n]+(V3(0, 0, .55*(1-sm(t, pr[2]-.35, .35)))+Vector((home[n].x, home[n].y, 0))*.55*(1-sm(t, pr[2]-.35, .35)) if pr else V3(0, 0, 0))
        ht = max([math.exp(-abs(t-a)*13) for a in HIT]); wd = sum(bump2(t, a-.26, .16, .09) for a in HIT)
        A_ = [(-96, .98), (166, 1.34), (6, 1.22), (131, 1.45), (42, 1.45), (105, 1.75), (72, 1.75)]
        for i, (p, (a, d)) in enumerate(zip(P, A_)):
            x, y = d*math.cos(R(a)), d*math.sin(R(a)); yaw = math.degrees(math.atan2(-math.cos(R(a)), math.sin(R(a)))); g = osc(t, i, 1.7); u = warm; z = tr.z(x, y); p.place((x, y, z), yaw)
            if i == 0: off = .05+.16*wd; h1, h2 = V3(-off, -.50, .40+.05*wd), V3(off, -.50, .40+.02*wd); p.place((-1.02, -.34, z), 72); bk = sm(t, TF+.15, .4); h1 = lerp(h1, V3(-.30, -.40, .70), bk); h2 = lerp(h2, V3(.30, -.40, .70), bk); p.pose(hl=h1, hr=h2, bob=-.335, lean=(24-14*bk, 0, 0), head=(6-10*bk, 0, 0), fl=(-.14, -.14, .055), fr=(.14, .30, .055)); [setattr(s_, 'location', h+V3(0, -.03, .05)) for s_, h in zip(S1, (h1, h2))]; act(p, t, [(0, 'stern'), (TF+.1, 'awe'), (3.3, 'calm')], look=((0, (0, -.6)),), blink=(.7, 3.1))
            else:
                w = max([bump2(t, q[2]-.45, .40, .35) for q in PL if q[0] == i] or [0]); bw = max(w, 0); s2 = sm(t, TF+.3+.1*i, .5); p.pose(hl=mixv((-.24, -.26, .74), (-.10, -.52, .34), bw) if not s2 else mixv((-.24, -.26, .74), (-.22, -.46, .84+.02*g), s2), hr=mixv((.24, -.26, .74), (.10, -.52, .34), bw) if not s2 else mixv((.24, -.26, .74), (.22, -.46, .84-.02*g), s2), bob=-.08-.24*bw-.10*s2, lean=(8+22*bw+5*s2, 0, 2*g), head=(6-8*s2, 0, 8*g*(1-bw)), fl=(-.15, .04, .055), fr=(.15, -.10, .055)); act(p, t, [(0, 'stern'), (TF+.15, 'awe'), (3.2+.1*i, 'happy')], look=((0, (0, -.5)),), blink=(1.+.2*i, 3.4)) if i < 4 else None
        bpy.context.view_layer.update(); o_ = P[0].root.matrix_world@V3(0, -.52, .44); n = [a for a in HIT if t >= a]; u = t-n[-1] if n else 9; v = np.stack([(q_[:, 0]-.5)*2.4+.5, (q_[:, 1]-.5)*2.4+.5, .2+1.5*q_[:, 2]], 1); Ps = np.array(o_)+v*u; Ps[:, 2] -= 4.9*u*u; sp.set(Ps, (.004+.007*q_[:, 3])*(u < .22+.25*q_[:, 4]), v-np.array([0, 0, 9.8*u]), .05, 2.6)
        q = ease(t, 0, 5); fly(c, (.55-.45*q, -2.9-.75*q, .92+.55*q), (-.10, .0, g0+.56+.22*q), 27, .3*math.sin(t*.8)); focus(c, (-.2, -.4, .5), 3.6)
    return f
def vis_(o, hide): o.hide_render = hide
if __name__ == '__main__':
    what, out = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (720, 1280, 6, 2))]; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); film(shot, out, range(a, b, st), w, h, spp, th)
