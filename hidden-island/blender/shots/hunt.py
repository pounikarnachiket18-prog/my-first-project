"""The night watch and the hunt: something is out there | sleep, two hours each | the watch goes round | morning | a tree that is not a tree | it stands up | run | the ground gives way | it goes over them | leave this island | rain. usage: as landing.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from march import *
from isl.snake import Anaconda
def ground_spine(tr, path, r=.36, lift=None):      # path(d) -> x, y arrays; the belly lies on the ground
    def f(d): x, y = path(d); z = tr.h(x, y)+r; return np.stack([x, y, z+(lift(d) if lift else 0*d)], 1)
    return f
RAINY = {**dict(el=48, az=150, power=4.0, key='#cfdde2', warm='#a9bab8', cool='#7f959c', top='#6a7f8a', strength=.95, dist=60, glow=.1, low=1., hs=60, cap=.95, soft=8, cloud=.9)}
def lie(p, x, y, z, yaw, sd=1, i=0, t=0.):      # asleep on one side, breathing
    p.root.location = (x, y, z+.19*p.scale); p.root.rotation_euler = (Matrix.Rotation(R(yaw), 3, 'Z')@Matrix.Rotation(R(82*sd), 3, 'Y')).to_euler(); q = math.sin(t*1.5+i); p.pose(hl=(-.14, -.32, .92), hr=(.20, -.28, .86), bob=.004*q, lean=(8+1.3*q, 0, 0), head=(8, 0, 0), fl=(-.08, -.20, .12), fr=(.10, .04, .08))
def turnsnake():      # look at the animal
    dawn(**HUNT); tr = Trail(); tr.mid = lambda y: 0*np.asarray(y, float); floor(tr, -10, 10, -9, 14); an = Anaconda(15, .46); area((-2, -4, 4), (0, 0, 1), 2.4, 330, '#ffe9bd'); c = camera((0, -6, 1.6), (0, 0, 1.4), 27)
    def f(t):
        n = int(t+1e-6); hp = V3(.2, -1.6, 1.25)
        def sp(d): q = np.clip(d/2.8, 0, 1); a = np.maximum(0, d-2.4); return np.stack([.2+.4*np.sin(d*.9)*q+a*.55*np.cos(d*.55), -1.6+d*.42+np.sin(d*.8)*.8*q, tr.h(0*d, 0*d)+.42+.95*np.cos(q*np.pi/2)**2], 1)
        an.at(t, sp, (0, .0, .9, .0)[n % 4], fwd=((.75, -.65, -.1), (-1, -.1, -.05), (.35, -1, -.05), (.1, -.5, -.9))[n % 4]); z = hp.z+float(tr.h(np.zeros(1), np.zeros(1))[0])*0; k = [((.5, -4.4, 1.7), (.3, -1.3, 1.1)), ((-.5, -3.4, 1.7), (-.35, -1.6, 1.3)), ((.9, -4.4, 1.4), (.3, -2., 1.25)), ((.1, -7.5, 3.8), (.2, .4, .5))][n % 4]; fly(c, V3(*k[0]), V3(*k[1]), 30)
    return f
# ---------------------------------------------------------------- the feeling
def uneasy():      # low, so that only they hear it. and behind them the ferns lie down, one after another, along something very long
    dawn(**{**FOREST, 'el': 26, 'power': 6.2, 'key': '#ffc98a'}); tr = Trail(); floor(tr, -16, 16, -9, 34); woods(tr, -2, 26, 29, clear=lambda x, y: y < 3.6 and abs(x) < 4.6, n=560); P = crew7(); Q = [(.0, .10, 0), (-.85, -.55, 128), (.88, -.50, 228), (-1.45, .15, 84), (1.50, .20, 262), (-1.0, .95, 40), (1.05, 1.0, -42)]; an = Anaconda(15, .40); pl = RF.Plant(8); [pl.put((x, 2.35+.25*math.sin(x*3), tr.z(x, 2.35)-.05), [RF.FERN, 6, 7, 8][i % 4], .40+.10*math.sin(i*2)) for i, x in enumerate(np.linspace(-5, 5, 15))]; pl.done(); fill = area((1.6, -4.4, 2.6), (0, 0, 1.1), 2.0, 170, '#ffdcae'); shafts([((5-3*i, 5+3*i, 16), (-1.2+2*math.sin(i*2), 3+3*i, 0), .7) for i in range(4)]); c = camera((0, -6, 1.6), (0, 0, 1.4), 27)
    def f(t):
        an.at(t, ground_spine(tr, lambda d: (-3.4+3.2*t-d, 3.15+.34*np.sin((-3.4+3.2*t-d)*1.2)), .34), 0.); tn = sm(t, 2.75, .55)
        for i, (p, (x, y, yw)) in enumerate(zip(P, Q)):
            g = osc(t, i, 1.7); fz = sm(t, 2.6+.05*i, .3); p.place((x, y, tr.z(x, y)), yw+(150*tn if i == 0 else 0))
            if i == 0: b1 = bump2(t, .35, .3, .5); b2_ = bump2(t, 1.5, .3, .6); p.pose(hl=mixv((-.26, -.20, .74), (-.36, -.38, 1.0), b1), hr=mixv(mixv((.26, -.20, .74), (.30, -.40, 1.04), max(b1*.6, b2_)), (.42, -.24, .92), fz), bob=-.05-.03*b1+.006*g, lean=(13+3*b1-8*fz, 0, 4*g), head=(-4-6*fz, 0, 22*bump2(t, .6, .4, .4)-26*bump2(t, 1.5, .4, .4)-34*fz*(1-tn)), fl=(-.14, .05+.08*math.sin(math.pi*tn), .055+.06*math.sin(math.pi*tn)), fr=(.14, -.05, .055)); act(p, t, [(0, 'worry'), (1.4, 'stern'), (2.6, 'shock')], look=((0, (-.4, 0)), (1.4, (.4, 0)), (2.55, (.75, .1))), blink=(.5, 1.45), say=((.15, 1.25), (1.45, 2.45)))
            else: p.pose(hl=(-.27, -.10, .66), hr=(.27, -.10, .66), bob=-.04+.006*g, lean=(9-4*fz, 0, 2*g), head=(-3-3*fz, 0, 6*g+(14*(-1)**i)*fz), fl=(-.13, .04, .055), fr=(.13, -.05, .055)); act(p, t, [(0, 'worry'), (2.7, 'shock')], look=((0, (.2*(-1)**i, .1)), (2.7, (.6*(-1)**i, .1))), blink=(.8+.3*i,)) if i < 4 else None
        q = ease(t, 0, 4.6); fly(c, (.42-.50*q, -3.05+.40*q, 1.34), (.02, .2, 1.10), 27, .3*math.sin(t)); focus(c, (0, .1+2.*sm(t, 3., .8), 1.1), 2.6)
    return f
# ---------------------------------------------------------------- the night
def watch_order():      # we sleep. one of us does not. two hours, then the next. you: first
    tr, fi, g0, pt, F_ = campset(); P = crew7(); c = camera((0, -5, 2), (0, 0, 1), 30); tw = area((0, -7, 5), (0, 0, 1), 4, 60, '#6f94c4'); cx, cy = -.15, 1.30; fl_ = area((0, -2.2, 2.2), (0, 1.3, 1.1), 1.6, 45, '#ffb46a')
    def f(t):
        fi.at(t, .9, (.05*math.sin(t*.8), 0)); lk = lambda i: 10*osc(t, i+3, .55); sit(P, tr, t, [lk(i) for i in range(7)], [2+5*sm(t, 3.1, .8)]*7, {3: dict(hr=mixv((.20, -.30, .74), (.13, -.28, 1.40), swing(t, 2.75, .35)))}); p = P[0]; z = tr.z(cx, cy); p1 = swing(t, .30, .35)*(1-sm(t, 1.15, .3)); cnt = [bump2(t, a, .12, .13) for a in (1.45, 1.80)]; two = sm(t, 1.25, .25)*(1-sm(t, 2.1, .25)); pt_ = swing(t, 2.3, .35); g = osc(t, 1, 1.8); p.place((cx, cy, z), 4+16*pt_); p.pose(hl=mixv((-.28, -.10, .66), (-.46, -.34, .86), p1), hr=mixv(mixv(mixv((.28, -.10, .66), (.46, -.34, .86), p1), (.30, -.24, 1.46+.10*(cnt[0]+cnt[1])), two), (.48, -.46, 1.06), pt_), bob=-.01+.006*g, lean=(5, 0, 4*g), head=(4, 0, 18*math.sin(t*1.6)*(1-pt_)+16*pt_), fl=(-.14, .05, .055), fr=(.14, -.05, .055))
        act(p, t, [(0, 'stern'), (2.2, 'calm')], look=((0, (-.3, -.3)), (.9, (.3, -.3)), (2.25, (.5, -.2))), blink=(.8, 2.2, 3.6), say=((.3, 1.2), (1.3, 2.1), (2.35, 3.2))); [act(P[i], t, [(0, 'calm'), (2.6, ('', 'worry', 'calm', 'stern')[i])], look=((0, (0, .3)), (2.4, (.3*(-1)**i, .1))), blink=(.7+.4*i, 2.9), shut=0) for i in (1, 2, 3)]
        q = ease(t, 0, 4.5); fly(c, (.65-.6*q, -4.0+.45*q, 1.62), (-.05, .7, g0+1.0), 26, .3*math.sin(t*.7)); focus(c, (0, 1.2, 1.2), 3.)
    return f
BED = [(-1.62, .55, 100, 1), (-1.35, -.55, 145, -1), (1.45, -.35, 40, 1), (.35, 1.75, 5, -1), (1.62, .80, 80, -1), (-.55, 1.72, 175, 1), (-.95, 1.25, 150, -1)]
def guard():      # ten o'clock, midnight, two: the fire sinks, the moon walks, and there is always one pair of eyes open. two pairs
    tr, fi, g0, pt, F_ = campset(); P = crew7(); ax = [axe(p) for p in P]; c = camera((0, -5, 2), (0, 0, 1), 30); W_ = [3, 1, 0]; tw = area((0, -7, 5), (0, 0, 1), 4, 60, '#6f94c4'); G = [((1.0, -1.25), -24), ((-1.15, -1.30), 28), ((.30, -1.45), 6)]; CAM = [((-.9, -4.0, 1.45), (.2, .2, g0+.70)), ((1.0, -3.9, 1.30), (-.35, .2, g0+.72)), ((-.15, -4.3, 1.75), (.0, .3, g0+.92))]; E = [Watcher((x, y, z+g0), 0, 1.2, 1.5, i, arms=False) for i, (x, y, z) in enumerate(((-2.1, 4.7, 1.5), (1.9, 4.6, 1.9), (.5, 5.4, 3.0)))]
    def f(t):
        n = min(2, int(t/2+1e-6)); u = t-2*n; fi.at(t, (.75, .42, .20)[n], (.05*math.sin(t*.8), 0), power=(150, 170, 260)[n]); tw.location = ((-6, -5, 5), (0, -7, 6), (6, -5, 5))[n]; aim(tw, tw.location, V3(0, 0, .8)); tw.data.energy = (230, 260, 330)[n]; w = W_[n]
        for i, p in enumerate(P):
            for ch_ in [ax[i], *ax[i].children_recursive]: ch_.hide_render = i != w
            if i == w:
                (x, y), yw = G[n]; g = osc(t, i, 1.4); al = sm(u, .95, .2); nod = bump2(u, .15, .5, .25)*(n == 1); p.place((x, y, tr.z(x, y)+.01), yw+22*math.sin(u*1.3+n)); hr = V3(.20, -.40, .84); p.pose(hl=(-.14, -.40, .66), hr=hr, bob=-.03+.006*g-.02*nod, lean=(6+6*nod-5*al, 0, 2*g), head=(-2+18*nod-4*al, 0, (30*math.sin(u*1.8+n))), fl=(-.15, .05, .055), fr=(.15, -.05, .055)); hold(ax[i], hr+V3(0, 0, .05), (12, 0, -14)); act(p, t, [(0, 'stern'), (4.9, 'shock')], look=((0, (.4, .1)), (2.9, (-.4, .1)), (4.9, (.3, .3))), blink=(1.3, 2.2, 2.5, 4.6), shut=.75*nod)
            else: x, y, yw, sd = BED[i]; lie(p, x, y, tr.z(x, y), yw, sd, i, t); act(p, t, [(0, 'calm')], shut=1.) if i < 4 else None
        [e.at(t, sm(t, 4.7+.18*i, .2), (0, -.3)) for i, e in enumerate(E)]; a, b = CAM[n]; q = u/2; fly(c, V3(*a)+V3(.18*q, .25*q, 0), V3(*b), 27, 0); focus(c, (*G[n][0], 1.0), 3.2)
    return f
def wakeup():      # smoke, birds, stiff backs. up; on
    dawn(**{**FOREST, 'el': 24, 'az': 35, 'power': 7.4, 'key': '#ffd9a0'}); tr = Trail(.55, .12, 5.2); tr.mid = lambda y: 0*np.asarray(y, float); floor(tr, -15, 15, -9, 18, .16); woods(tr, -4, 17, 9, 14, lambda x, y: math.hypot(x, y) < 5.4 or (y < 1 and abs(x) < 4.6), 640, 15); fi = Fire((0, 0, tr.z(0, 0)), 1.05); g0 = tr.z(0, 0); [setattr(o, 'hide_render', True) for o, *_ in fi.fl]; mi = [Mist((.05*i, 0, g0+.5+.45*i), .22+.10*i, .20, '#d8d4c8') for i in range(4)]; bk = barkmat()
    for a, d, l in ((112, 2.35, 2.3), (32, 2.45, 2.2)): u = V3(math.cos(R(a)), math.sin(R(a)), 0); v = V3(-u.y, u.x, 0); ink(tube([u*d+v*l*(k-.5)+V3(0, 0, tr.z(u.x*d, u.y*d)+.20) for k in (0, .33, .66, 1)], .20, bk, 14), .012)
    P = crew7(); B = [(.0, 1.05, 8, 'up'), (-.95, .85, 24, 'yawn'), (.95, .95, -20, 'rub'), (-1.75, .30, 44, 'up'), (1.80, .35, -46, 'yawn'), (-1.35, 1.75, 20, 'rub'), (1.35, 1.8, -20, 'up')]; pr = Parrots(5, lambda t: (-6+4.5*t, 5+.2*t, 4.2+.4*t), .9, 4, (2.2, 1.5, .8)); fill = area((1.6, -4.8, 3.0), (0, .6, .9), 2.6, 210, '#ffe9c4'); shafts([((5-3*i, 5+3*i, 18), (-1.2+2*math.sin(i*2), 2+3*i, 0), .9) for i in range(5)]); c = camera((0, -5, 2), (0, 0, 1), 30)
    def f(t):
        fi.at(t, .02, power=6); fi.em.default_value = .5; pr.at(t)
        for i, m in enumerate(mi): m.at(t, i); m.o.location.z += .10*math.sin(t+i)
        for i, (p, (x, y, yw, k)) in enumerate(zip(P, B)):
            u = sm(t, .15+.17*i, .75); u2 = max(0, min(1, u)); z = tr.z(x, y); s_ = math.sin(math.pi*min(1, max(0, (t-.7-.17*i)/1.2))); g = osc(t, i, 1.6); go = sm(t, 3.25, .4); p.place((x, y, z), yw*(1-go)-60*go*0); hl, hr = V3(-.27, -.07, .64), V3(.27, -.07, .64)
            if k == 'yawn': hl, hr = mixv(hl, (-.36, -.02, 1.70), s_), mixv(hr, (.36, -.02, 1.70), s_)
            if k == 'rub': hr = mixv(hr, (.12, -.29, 1.34+.02*math.sin(t*13)), s_)
            if i == 0: pt_ = swing(t, 2.15, .4); hr = mixv(hr, (.40, -.46, 1.10), pt_); hl = mixv(hl, (-.34, -.16, .78), pt_)
            p.pose(hl=mixv((-.26, -.38, .20), hl, u2), hr=mixv((.26, -.38, .20), hr, u2), bob=-.40*(1-u2)-.01+.006*g, lean=(30*(1-u2)+3-8*s_*(k == 'yawn'), 0, 2*g), head=(16*(1-u2)-2-14*s_*(k == 'yawn'), 0, 8*g), fl=(-.14, -.12*(1-u2)+.04, .055), fr=(.14, .26*(1-u2)-.04, .055)); act(p, t, [(0, 'calm'), (2.0, ('stern', 'awe', 'calm', 'happy')[i])], look=((0, (0, -.4)), (1.3, (.3*(-1)**i, .1)), (2.3, (.2, 0))), blink=(.9+.15*i, 1.3+.15*i, 2.8), shut=1-sm(t, .25+.17*i, .4), say=((2.1, 3.2),) if i == 0 else ()) if i < 4 else None
        q = ease(t, 0, 4); fly(c, (-.6+.7*q, -3.7+.35*q, 1.05+.35*q), (0, .7, g0+.66+.26*q), 26, .3*math.sin(t)); focus(c, (0, .9, 1.), 3.4)
    return f
# ---------------------------------------------------------------- the hunt
HUNT = {**FOREST, 'power': 6.6}
def fallen():      # a mossy trunk across the path. a hand on it to climb over. it is warm; it breathes; it moves
    dawn(**HUNT); tr = Trail(); floor(tr, -16, 16, -9, 34); woods(tr, 1.2, 28, 33, clear=lambda x, y: y < 2.2 and abs(x) < 3.4, n=560); y0 = -.62; an = Anaconda(17, .46); P = crew7(); W = [(p, gait_on(p, tr, -1.75-.62*i-.25*(i > 2), .82, (-.05, -.85, .85, -.40, .50, -1.0, 1.05)[i], ph=.37*i % 1, stop=1.32+(.0, .02, .05, .10, .12, .2, .2)[i])) for i, p in enumerate(P)]; fill = area((1.8, -4.8, 2.6), (0, .4, .9), 2.0, 180, '#ffe9bd'); shafts([((5-3*i, 5+3*i, 18), (-1.2+2*math.sin(i*2), 3+3*i, 0), .6) for i in range(5)]); c = camera((0, -6, 1.6), (0, 0, 1.4), 27); pl = RF.Plant(12); [pl.put((x, y0+.75*sd+.1*math.sin(x*5), tr.z(x, y0)-.04), [RF.FERN, 6, 7, 8][i % 4], .24) for i, (x, sd) in enumerate((x, sd) for x in (-2.7, -2.1, 2.2, 2.9) for sd in (-1, 1))]; pl.done()
    def f(t):
        mv = 3.0*max(0, t-2.35)**1.6/1.9; br = .025*math.sin(t*2.2)*sm(t, 1.4, .5); an.at(t, lambda d: np.stack([7.6-d+mv, y0+.22*np.sin((7.6-d+mv)*.8), tr.h(7.6-d+mv, y0+0*d)+.40+br+.05*np.sin(d*1.1+t*4)*min(1, mv)], 1)); jump = sm(t, 2.6, .25)
        for i, (p, g) in enumerate(W):
            k = {}
            if i == 0: rch = swing(t, 1.45, .4)*(1-jump); k = dict(hr=mixv((.30, -.05, .66), (.22, -.52, .80+br), rch), hl=mixv((-.30, -.05, .66), (-.42, -.26, 1.0), jump))
            elif jump > 0: k = dict(hl=mixv((-.30, -.05, .66), (-.40, -.28, 1.05+.05*i % .2), jump), hr=mixv((.30, -.05, .66), (.38, -.28, 1.05), jump))
            g.at(t, look=8*osc(t, i, 1.)*(1-jump), lean=5+7*(i == 0)*sm(t, 1.4, .3)*(1-jump)-16*jump, **k)
        for i in range(4): act(P[i], t, [(0, ('stern', 'calm', 'calm', 'happy')[i]), (1.95+.12*i, 'worry'), (2.6+.05*i, ('shock', 'scream', 'terror', 'scream')[i])], look=((0, (0, -.2)), (1.5, (0, -.75)), (2.65, (-.55, -.4))), blink=(.8+.2*i, 1.9))
        q = ease(t, 0, 4.3); sh_ = .012*min(1, mv); fly(c, (.55-.4*q+sh_*math.sin(t*51), -3.75+.2*q, 1.05+.1*q), (.0, .3, .92), 27, .4*math.sin(t)); focus(c, (0, -.2, .9), 3.8)
    return f
def rear_spine(tr, y, H, sw, coil=1.05, rr=.40):      # the coils on the ground, the neck standing up out of them; H = height of the head
    def f(d):
        n = H*1.18; u = np.clip(d/n, 0, 1); cx, cy = sw; zz = tr.z(cx, y)+rr+(H-rr)*np.cos(u*np.pi/2)**.85; lean = np.sin(u*np.pi)*.55; X = cx*(1-u)+.0*u+.25*np.sin(u*np.pi*1.6); Y = y+cy*(1-u)**1.5+lean; e = np.maximum(0, d-n); a = -np.pi/2+e/coil/(1+e*.018); r_ = coil*(1+e*.028); X = np.where(d > n, r_*np.cos(a)*1.25, X+0*(1-u)); Y = np.where(d > n, y+coil+r_*np.sin(a), Y); X = X; zz = np.where(d > n, tr.z(0, y)+rr+.30*np.minimum(1, e/6)*np.sin(e*.5)**2, zz); return np.stack([X, Y, zz], 1)
    return f
def rears():      # up, and up, higher than any of them; and the mouth opens
    dawn(**HUNT); tr = Trail(.6, .2); tr.mid = lambda y: 0*np.asarray(y, float); floor(tr, -16, 16, -9, 34); woods(tr, 3.5, 28, 37, clear=lambda x, y: y < 7 and abs(x) < 4.6, n=520); an = Anaconda(15, .46); P = crew7(); Q = [(-.80, -.60, 170), (-1.60, -.95, 164), (.85, -.70, 190), (-2.45, -1.0, 156), (1.65, -1.0, 198), (2.45, -.9, 206), (-1.25, .10, 160)]; rim = area((-2.2, 5.6, 4.6), (0, 2.2, 2.2), 2.4, 520, '#ffe3a0'); fill = area((1.8, -3.8, 3.4), (0, 2, 1.8), 2.6, 380, '#d8e6c0'); c = camera((0, -6, 1.6), (0, 0, 1.4), 27)
    def f(t):
        k = sm(t, .05, 1.9); H = .75+2.35*k+.06*math.sin(t*2.1); sw = (.28*math.sin(t*1.15)*k, -.55*k-.45*sm(t, 2.5, .45)); op = sm(t, 2.15, .30); hd = V3(*[float(v) for v in rear_spine(tr, 2.0, H, sw)(np.array([0.]))[0]]); an.at(t, rear_spine(tr, 2.0, H, sw), op, fwd=(V3(0, -1.6, 1.25-.2*op)-hd))
        for i, (p, (x, y, yw)) in enumerate(zip(P, Q)): j = sm(t, .25+.05*i, .3); s2 = sm(t, 2.25+.03*i, .2); g = osc(t, i, 5.5 if t > 2.2 else 2.5); p.place((x, y-.30*s2, tr.z(x, y)), yw); p.pose(hl=mixv((-.30, -.05, .66), (-.40-.06*s2, -.26, .98+.42*s2+.05*g), j), hr=mixv((.30, -.05, .66), (.40+.06*s2, -.26, .98+.42*s2-.05*g), j), bob=-.05*j-.06*s2+.008*g, lean=(2-9*j-7*s2, 0, 2*g), head=(-6-22*k, 0, 0), fl=(-.15, .05, .055), fr=(.15, -.08, .055))
        q = ease(t, 0, 3.8); im = .035*op*math.exp(-max(0, t-2.3)*1.2); fly(c, (.15-.2*q+im*math.sin(t*57), -4.6+.5*q, 1.30+im*math.sin(t*49)), (0, 1.5, 1.15+.55*k), 25, 1.0*math.sin(t*.9)+20*im*math.sin(t*43)); focus(c, (0, 1.6, 2.), 4.)
    return f
def strike():      # their faces; the head comes down between them like a falling tree; run
    dawn(**HUNT); tr = Trail(.6, .2); tr.mid = lambda y: 0*np.asarray(y, float); floor(tr, -16, 16, -9, 34); woods(tr, 2.5, 28, 41, clear=lambda x, y: y < 4.5 and abs(x) < 4.6, n=540); an = Anaconda(15, .46); P = crew7(); Q = [(-.05, .55, 0), (-.95, .75, 6), (.95, .70, -6), (-1.85, 1.0, 12), (1.85, 1.05, -12), (-.50, 1.6, 0), (.60, 1.65, 0)]; T = 1.45; sp = Droplets(140, '#5a4326', 0., 5); lf = Droplets(90, '#7a8a2e', 0., 6); qn = np.random.RandomState(4).rand(140, 6); fill = area((1.6, -4.2, 2.4), (0, .6, 1), 1.8, 210, '#ffe9bd'); c = camera((0, -6, 1.6), (0, 0, 1.4), 27)
    def f(t):
        u = max(0, min(1, (t-T+.30)/.30)); u = u**2.2; hp = lerp(V3(5.4, -.7, 3.5), V3(.25, -.55, tr.z(0, -.6)+.42), u); back = sm(t, T+.55, .8); hp = hp+V3(1.1, .1, .9)*back
        def sp_(d): q = np.minimum(d/6.0, 1); a = np.array(hp); b = np.array((8.2, 1.6, .6)); m = np.array((3.9, -.5, 3.6-.5*u)); p1 = a*((1-q)**2)[:, None]+2*m*(q*(1-q))[:, None]+b*(q**2)[:, None]; e = np.maximum(0, d-6)[:, None]; return p1+e*np.array((.8, .6, -.02))
        an.at(t, sp_, 1.-.75*sm(t, T-.02, .08)+.5*back, fwd=V3(-.86, -.22, -.42+.45*back))
        for i, (p, (x, y, yw)) in enumerate(zip(P, Q)):
            j = min(1, max(0, (t-T+.12)/.42)); sd = -1 if x < -.02 else 1; dv = (1.15 if i < 3 else .55)*j; hop = 4*j*(1-j)*.34; run = max(0, t-T-.42); g = osc(t, i, 7.); z = tr.z(x, y); x2 = x+sd*dv+sd*.5*run; y2 = y+.25*j+2.6*run*(i > 2 or i == 0)*.4; p.place((x2, y2, tr.z(x2, y2)+hop), yw+sd*(-70*j)*(1 if i < 3 else .7)); air = math.sin(math.pi*j); st = math.sin(run*15+i)*min(1, run*4); p.pose(hl=(-.42, -.26-.1*air, 1.16+.10*g*(1-j)+.24*air+.12*st), hr=(.42, -.26-.1*air, 1.16-.10*g*(1-j)+.24*air-.12*st), bob=-.05-.08*air, lean=(-4+22*j, 0, 3*g*(1-j)), head=(-14*(1-j)-4, 0, sd*30*j*(1-min(1, run*3))), fl=(-.16, .05-.24*air+.22*st, .055+.12*air+.08*max(0, st)), fr=(.16, -.06+.26*air-.22*st, .055+.18*air+.08*max(0, -st)))
            act(p, t, [(0, ('shock', 'scream', 'terror', 'scream')[i]), (.7, ('terror', 'scream', 'scream', 'scream')[i])], look=((0, (0, .7)), (T, (-.3*sd, 0))), blink=(.5+.1*i,)) if i < 4 else None
        s_ = t-T
        if s_ > 0: v = np.stack([(qn[:, 0]-.5)*5, (qn[:, 1]-.35)*3.5, 1.2+3.8*qn[:, 2]], 1); X = np.array((0, -.2, .1))+np.stack([(qn[:, 3]-.5)*.9, (qn[:, 4]-.5)*.6, 0*qn[:, 0]], 1)+v*s_+np.array((0, 0, -4.9))*s_*s_; sp.set(X, (.014+.04*qn[:, 5])*(X[:, 2] > 0), v, .04); w = v[:90]*.8; Y = np.array((0, -.2, .15))+w*(1-math.exp(-1.6*s_))/1.6+np.array((0, 0, -.8))*s_*s_; lf.set(Y, .02+.02*qn[:90, 5], w, .10)
        else: sp.set(np.zeros((140, 3))-50, np.zeros(140)); lf.set(np.zeros((90, 3))-50, np.zeros(90))
        im = .10*math.exp(-max(0, t-T)*4.5)*(t > T); q = ease(t, 0, 2.6); fly(c, (-.75+.5*q+im*math.sin(t*61), -3.35+.25*q-.35*sm(t, T, .3), 1.35+im*math.sin(t*47)), (0, .5, .98-.10*sm(t, T, .2)), 27, 1.5*math.sin(t*1.4)+30*im*math.sin(t*39)); focus(c, (0, .3, 1.), 4.)
    return f
def chase():      # seven people and one mouth, all in the same direction
    dawn(**HUNT); tr = Trail(.8, .22, 2.0); tr.mid = lambda y: .75*np.sin(np.asarray(y, float)*.20); floor(tr, -10, 10, -24, 20, .22); woods(tr, -23, 19, 45, 9.5, clear=lambda x, y: abs(x-float(tr.mid(y))) < 1.85, n=900, trees=22); an = Anaconda(15, .62); V_ = 3.7; P = crew7(); OF = [(.10, -.50), (-.35, -1.20), (-.15, .62), (-1.20, -.95), (-1.05, 1.20), (-1.75, .95), (.25, 1.35)]
    dist = lambda t: V_*t+.10*math.sin(t*5); W = [(p, Gait(p, tr, (lambda b: lambda d: (d, float(tr.mid(-d))+b))(b), (lambda a: lambda t: a+dist(t))(a), .92, .37*i % 1, .02)) for i, (p, (a, b)) in enumerate(zip(P, OF))]; ld = area((0, -4, 2.6), (0, 0, 1), 2.0, 150, '#ffe9bd'); sl = area((0, 0, 4), (0, 0, 2), 1.4, 330, '#e9f0c4'); c = camera((0, -6, 1.6), (0, 0, 1.4), 27); lf = blown(70, '#7f8f36')
    def f(t):
        for i, (p, g) in enumerate(W): u = math.sin(t*11+i*1.7); up = i in (1, 3, 5); bk = bump2(t, .8+.45*i, .25, .3); g.at(t, lean=15, look=(-150 if i % 2 else 150)*bk*.45, bob=-.03+.05*abs(u), **(dict(hl=(-.40, -.30+.08*u, 1.42+.10*u), hr=(.40, -.30-.08*u, 1.42-.10*u)) if up else dict(hl=(-.34, -.16+.30*u, .84+.10*u), hr=(.34, -.16-.30*u, .84-.10*u)))); act(p, t, [(0, ('scream', 'scream', 'terror', 'scream')[i])], look=((0, (.3*(-1)**i, .1)),), blink=(1.2+.3*i, 3.), say=((.3*i, 4.4),) if i in (1, 3) else ()) if i < 4 else None
        aH = -3.75+dist(t)+1.15*sm(t, .5, 3.); lift = 2.30+.20*math.sin(t*3.1); lng = bump2(t, 2.9, .28, .4); aH += .9*lng
        def sp_(d): a = aH-d; y = -a; fa = np.clip(d/2.2, 0, 1); x = tr.mid(y)+.80*np.sin(a*1.25)*fa+.35*math.sin(t*2.6)*(1-fa); return np.stack([x, y, tr.h(x, y)+.38+(lift*(1-lng*.22))*np.cos(np.clip(d/3.0, 0, 1)*np.pi/2)**2], 1)
        an.at(t, sp_, .30+.65*lng+.15*math.sin(t*4), fwd=V3(float(tr.mid(-aH-1.5)-tr.mid(-aH))*.4, -1, -.30)); hx_ = V3(float(tr.mid(-aH)), -aH, tr.g(aH, 0)+lift+.3); sl.location = hx_+V3(1.7, -1.5, 1.5); aim(sl, sl.location, hx_); ca = dist(t)+3.0+.25*math.sin(t*.8); m = float(tr.mid(-ca)); z = tr.g(ca, m); bn = .028*math.sin(t*22); ld.location = V3(m+1.2, -ca-.3, z+2.6); aim(ld, ld.location, V3(float(tr.mid(-dist(t))), -dist(t), 1.)); lf(t, (m, -ca+2.5, 1.6), 5.)
        fly(c, V3(m+.05+.35*math.sin(t*.9), -ca, z+2.25+bn), V3(float(tr.mid(-dist(t)+.8)), -dist(t)+1.4, tr.g(dist(t)-1, 0)*.5+1.12+.5*bn), 25, 2.0*math.sin(t*2.3)); focus(c, V3(float(tr.mid(-dist(t))), -dist(t)+.3, 1.), 5.6)
    return f
class PitTrail(Trail):      # a hole with a lid of leaves
    def __init__(s, r=1.75, deep=2.6, c=(0., 0.)): super().__init__(.6, .10); s.r_ = r; s.dp = deep; s.c = c; s.mid = lambda y: 0*np.asarray(y, float)
    def h0(s, x, y): return Trail.h(s, x, y)
    def h(s, x, y): d = np.hypot(np.asarray(x, float)-s.c[0], np.asarray(y, float)-s.c[1]); d = d+.10*np.sin(3*np.arctan2(np.asarray(y, float), np.asarray(x, float)+1e-9)); return s.h0(x, y)-s.dp*smooth(-d, -s.r_-.06, -s.r_+.20)
def pitfloor(tr, x0, x1, y0, y1): floor(tr, x0, x1, y0, y1, .24); o = bpy.data.objects['jfloor'].data; V = np.empty(len(o.vertices)*3, np.float32); o.vertices.foreach_get('co', V); V = V.reshape(-1, 3); w = np.maximum(np.abs(V[:, 0]-tr.c[0]), np.abs(V[:, 1]-tr.c[1])) < 2.45; V[w, 2] -= 6; o.vertices.foreach_set('co', V.ravel()); o.update(); m = o.materials[0]; r = np.concatenate([np.linspace(0, tr.r_-.3, 9), np.linspace(tr.r_-.26, tr.r_+.14, 26), np.linspace(tr.r_+.2, 4.0, 16)]); n = 120; a = np.linspace(0, 2*np.pi, n, endpoint=False); Rr, A = np.meshgrid(r, a, indexing='ij'); X = tr.c[0]+Rr*np.cos(A); Y = tr.c[1]+Rr*np.sin(A); Z = tr.h(X, Y); wl = np.exp(-((Rr-tr.r_)/.16)**2); Z += .05*wl*nfbm(X*3, Y*3, 1.2, 4, 3); i, j = np.meshgrid(np.arange(len(r)-1), np.arange(n), indexing='ij'); q = (i*n+j).ravel(); q2 = (i*n+(j+1) % n).ravel(); mesh('pit', np.stack([X, Y, Z+.012], -1).reshape(-1, 3), np.stack([q, q+n, q2+n, q2], 1), m, smooth=True); rt = random.Random(3); bk = barkmat(); [tube([(tr.c[0]+(tr.r_+dr)*math.cos(b+w_*k), tr.c[1]+(tr.r_+dr)*math.sin(b+w_*k), tr.z(tr.c[0]+2.4*math.cos(b), tr.c[1]+2.4*math.sin(b))-dz) for k, dr, dz in ((0, .3, -.02), (.4, .0, .10), (.7, -.12, .6), (1., -.10, 1.1+rt.random()*.6))], [.05, .045, .03, .008], bk, 7) for b, w_ in ((rt.uniform(0, 6.3), rt.uniform(-.25, .25)) for _ in range(16))]
class Lid:      # leaves and rotten sticks over the hole; when the first foot goes through, all of it goes
    def __init__(s, tr, n=520, seed=2):
        s.q = q = np.random.RandomState(seed).rand(n, 8); r = tr.r_*1.12*np.sqrt(q[:, 0]); a = q[:, 1]*6.283; s.P = np.stack([tr.c[0]+r*np.cos(a), tr.c[1]+r*np.sin(a), np.array([float(tr.h0(np.array([[x]]), np.array([[y]]))[0, 0]) for x, y in zip(tr.c[0]+r*np.cos(a), tr.c[1]+r*np.sin(a))])+.03+.03*q[:, 2]], 1); s.k = .10+.16*q[:, 3]; s.n = n; s.o = mesh('lid', np.zeros((n*4, 3)), np.arange(n*4).reshape(-1, 4), [mat('fleaf'+c, c, .4, .7, scale=9, rnd=.3) for c in ('#6b7a2c', '#8a6a2a', '#4c5e22')], [i % 3 for i in range(n)])
    def at(s, t, T):
        q = s.q; u = np.maximum(0, t-T-.10*q[:, 4]-.35*q[:, 0]); P = s.P.copy(); P[:, 2] -= 2.2*np.minimum(u, 3)**1.25; b = (q[:, 5] > .72); P[:, 2] += b*np.where(u > 0, 3.6*u*np.exp(-1.6*u), 0); P[:, 0] += .30*np.sin(u*5+q[:, 6]*6)*np.minimum(1, u); y = q[:, 6]*6.283+u*3; p = (q[:, 7]-.5)*.5+u*(3+4*q[:, 5]); e1 = np.stack([np.cos(y), np.sin(y), 0*y], 1)*s.k[:, None]; e2 = np.stack([-np.sin(y)*np.cos(p), np.cos(y)*np.cos(p), np.sin(p)], 1)*(s.k*.5)[:, None]; s.o.data.vertices.foreach_set('co', np.stack([P-e1, P-e2, P+e1, P+e2], 1).astype(np.float32).ravel()); s.o.data.update()
def pitfall():      # the path is not a path
    dawn(**HUNT); tr = PitTrail(1.75, 2.8); pitfloor(tr, -12, 12, -9, 24); woods(tr, 2.6, 24, 49, 11, clear=lambda x, y: abs(x) < 1.7, n=560, trees=14); pl = RF.Plant(4); [pl.put((2.35*math.cos(a), 2.35*math.sin(a), tr.z(2.35*math.cos(a), 2.35*math.sin(a))-.05), [RF.FERN, 6, 7, 8][i % 4], .30) for i, a in enumerate((-.35, .25, 2.9, 3.5, -.9, 4.0))]; pl.done(); T = .80; ld = Lid(tr); P = crew7(); V_ = 3.7; IN = [(0, .0, .9), (.16, -.72, .75), (.24, .74, .75), (.46, .1, .72), (.55, -.8, .66), (.78, .7, .58), (.92, -.25, .52)]; an = Anaconda(15, .46); fill = area((1.6, -4.6, 3.6), (0, 0, .8), 2.4, 260, '#ffe9bd'); c = camera((0, -6, 1.6), (0, 0, 1.4), 27); yE = 2.12
    W = [(p, Gait(p, tr, (lambda b: lambda d: (d, b))(b), (lambda a: lambda t: a+V_*t)(-yE-V_*(T+dt)), .92, .37*i % 1, .02), T+dt, b, k) for i, (p, (dt, b, k)) in enumerate(zip(P, IN))]
    def f(t):
        ld.at(t, T)
        for i, (p, g, t0, b, k) in enumerate(W):
            u = math.sin(t*11+i*1.7)
            run = lambda t, g=g, u=u: g.at(t, lean=15, bob=-.03+.05*abs(u), hl=(-.40, -.30+.08*u, 1.38+.10*u), hr=(.40, -.30-.08*u, 1.38-.10*u))
            def drop(t, i=i, p=p, t0=t0, b=b, k=k):
                s_ = t-t0; y = yE-V_*k*(1-math.exp(-1.1*s_))/1.1; z = tr.z(b, 2.2)-4.9*s_*s_+.9*s_; zb = tr.z(0, 0)+.02; p.place((b*(1-.2*min(1, s_)), max(-1.1, y), max(zb, z)), 12*math.sin(i*2)*min(1, s_*3)); w = math.sin(t*17+i); p.pose(hl=(-.42, -.12, 1.52+.08*w), hr=(.42, -.12, 1.52-.08*w), lean=(12-30*min(1, s_*2), 0, 10*math.sin(i*3)*min(1, s_*2)), head=(-14, 0, 0), fl=(-.20, -.10+.22*w, .12), fr=(.20, -.10-.22*w, .12))
            blend(p, run, drop, t, t0, .16, True)
            act(p, t, [(0, ('strain', 'scream', 'shock', 'scream')[i]), (t0+.02, ('shock', 'scream', 'scream', 'scream')[i])], look=((0, (0, .1)), (t0, (0, -.6))), blink=(.4+.1*i,)) if i < 4 else None
        aH = -13.2+4.3*t-3.4*max(0, t-2.3)**1.5/2.2; an.at(t, lambda d: (lambda a: np.stack([.75*np.sin(a*1.25)*np.clip(d/2, 0, 1), -a, tr.h0(0*a, -a)+.38+.6*np.cos(np.clip(d/2.4, 0, 1)*np.pi/2)**2], 1))(aH-d), .35, fwd=V3(.1*math.sin(t*3), -1, -.15)); im = .05*math.exp(-max(0, t-T-.6)*3)*(t > T+.6); q = ease(t, 0, 3.4); fly(c, (.9-.5*q+im*math.sin(t*51), -4.35+.35*q, 2.15+.55*q), (0, .55-.25*q, .55-.45*sm(t, T, 1.)), 26, 1.2*math.sin(t*1.7)); focus(c, (0, .6, .8), 5.6)
    return f
def passes():      # from the bottom: a ring of light, and the length of it going by, going by, going by
    dawn(**{**HUNT, 'power': 9., 'strength': 1.0}); tr = PitTrail(1.75, 2.8); pitfloor(tr, -9, 9, -9, 9); woods(tr, -9, 9, 53, 9, clear=lambda x, y: math.hypot(x, y) < 3.0, n=420, trees=9); an = Anaconda(15, .46); zt = tr.z(2.4, 0); zb = tr.z(0, 0); P = crew7(); Q = [(-.10, .62, 0), (-.72, .52, 20), (.62, .60, -20), (-1.15, .05, 60), (1.12, .10, -60), (-.42, 1.05, 8), (.35, 1.08, -8)]; fl = area((0, -.9, zt+.9), (0, .6, zb+1.), 1.5, 70, '#cfe0b8'); c = camera((0, -1.3, zb+.6), (0, 0, zt), 24); dr = Droplets(60, '#6a5230', 0., 5); qn = np.random.RandomState(4).rand(60, 5)
    def f(t):
        pe = bump2(t, .55, .5, .8); s_ = 4.6*max(0, t-2.15)-.55*max(0, t-2.15)*0; hx_ = -1.7+1.7*sm(t, .15, .9)+s_
        def sp_(d): x = hx_-d; dip = pe*np.exp(-(d/1.0)**2); y = .42+.30*np.sin((x)*1.1)*np.clip(d/1.6, 0, 1); return np.stack([x, y-.10*dip, zt+.42-.42*dip+.0*x], 1)
        an.at(t, sp_, .10+.25*pe*max(0, math.sin(t*3)), fwd=lerp(V3(1, 0, 0), V3(.25, -.35, -1), pe*.85), tongue=1.2)
        for i, (p, (x, y, yw)) in enumerate(zip(P, Q)): g = osc(t, i, 6.); q = .012*g*(t < 4); rl = sm(t, 4.0, .4); p.place((x, y, zb+.02), yw); p.pose(hl=(-.18+q, -.30, 1.02) if i % 2 else (-.40, .02, .82), hr=(.10+q, -.30, 1.30) if i % 2 else (.40, .02, .82), bob=-.14+.03*rl+q*.5, lean=(-4+4*rl, 0, 2*g*.4), head=(-26+10*rl, 0, 8*math.sin(t*1.3+i)), fl=(-.14, .04, .055), fr=(.14, -.06, .055)); act(p, t, [(0, ('shock', 'terror', 'shock', 'terror')[i]), (4.0, 'worry')], look=((0, (0, .8)), (2.4, (.5, .8)), (4.1, (.2, .3))), blink=(1.0+.2*i, 3.9), shut=0) if i < 4 else None
        u = (t*.55+qn[:, 0]) % 1; X = np.stack([(qn[:, 1]-.5)*2.6, .2+(qn[:, 2]-.3)*1.6, zt-.1-3.2*u*u], 1); dr.set(X, (.006+.012*qn[:, 3])*(t > .3), None); q = ease(t, 0, 4.6); fly(c, (.10-.2*q, -1.42, zb+.62), (.0, .32, zb+1.62-.32*sm(t, 3.9, .7)), 17, 1.2*math.sin(t*.8)); focus(c, (0, .6, zb+1.2), 5.)
    return f
class Down:      # rain that begins
    def __init__(s, k=1.): s.r = Rain(900, k, (-3, -1)); s.sp = Droplets(150, '#dfe9ec', .3, 7); s.q = np.random.RandomState(6).rand(150, 5)
    def at(s, t, c, T, g, box=(0, 0, 3.)):
        k = sm(t, T, .9); s.r.o.hide_render = k <= 0; s.r.at(t, c); q = s.q; m = s.r.n
        if k < 1: V = np.empty(m*12, np.float32); s.r.o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 12); V[int(m*k):] = -90; s.r.o.data.vertices.foreach_set('co', V.ravel()); s.r.o.data.update()
        u = (t*(2.6+q[:, 0])+q[:, 1]) % 1; n = np.floor(t*(2.6+q[:, 0])+q[:, 1]); x = box[0]+(np.sin(n*12.9+q[:, 2]*78) % 1-.5)*2*box[2]; y = box[1]+(np.sin(n*7.3+q[:, 3]*51) % 1-.5)*2*box[2]; s.sp.set(np.stack([x, y, g(x, y)+.03+.35*u*(1-u)], 1), (.012+.012*q[:, 4])*(1-u)*(q[:, 0] < k*1.2), None)
def pitorder():      # we leave this island. today. and the sky answers
    dawn(**{**RAINY, 'power': 5.2}); tr = PitTrail(2.35, 2.8); pitfloor(tr, -9, 9, -9, 9); woods(tr, -9, 9, 57, 9, clear=lambda x, y: math.hypot(x, y) < 3.3, n=420, trees=9); zb = tr.z(0, 0); P = crew7(); Q = [(.0, .55, 0), (-.88, .20, 44), (.90, .15, -44), (-1.35, .95, 38), (1.40, .95, -38), (-.62, 1.35, 12), (.62, 1.40, -12)]; key = area((-1.4, -1.6, zb+2.6), (0, .6, zb+1.), 1.6, 135, '#ffe2bc'); fill = area((1.6, -1.6, zb+2.0), (0, .6, zb+.9), 1.8, 70, '#bcd4e2'); fl = Flash((2.55, 3.95), (0, -1, zb+7)); rn = Down(.9); c = camera((0, -1.9, zb+1.1), (0, .5, zb+1.), 27); TR = 2.75
    def f(t):
        up_ = sm(t, 2.62, .35)
        for i, (p, (x, y, yw)) in enumerate(zip(P, Q)):
            r_ = sm(t, .0+.12*i, .7) if i else sm(t, -.4, .6); g = osc(t, i, 1.8); p.place((x, y, zb+.02), yw)
            if i == 0: b = bump2(t, .45, .14, .2)+bump2(t, .95, .14, .2)+bump2(t, 1.45, .14, .2); aw = swing(t, 1.95, .35); p.pose(hl=mixv((-.28, -.12, .68), (-.40, -.36, .98), sm(t, .3, .3)), hr=mixv((.22, -.42, 1.12-.18*b), (.34, -.16, 1.62), aw), bob=-.03+.02*b, lean=(9+4*b-8*aw, 0, 3*g), head=(-3-12*aw-12*up_, 0, 12*math.sin(t*1.7)*(1-up_)), fl=(-.15, .06, .055), fr=(.15, -.08, .055)); act(p, t, [(0, 'stern'), (.4, 'shout'), (2.7, 'shock'), (3.5, 'stern')], look=((0, (0, 0)), (.9, (-.4, 0)), (1.4, (.4, 0)), (1.95, (0, .1)), (2.65, (.1, .8)), (3.6, (0, 0))), blink=(.35, 1.8, 3.3), say=((.4, 1.7), (1.85, 2.6), (3.7, 4.6)))
            else: w = up_; nod = bump2(t, 1.9+.05*i, .14, .2); p.pose(hl=mixv((-.26, -.10, .64), (-.30, -.22, .86), 1-r_), hr=mixv(mixv((.26, -.10, .64), (.30, -.22, .86), 1-r_), (.14, -.32, 1.56) if i % 2 else (.30, -.16, .74), w), bob=-.30*(1-r_)-.02+.006*g, lean=(18*(1-r_)+4, 0, 2*g), head=(8*(1-r_)-3+12*nod-20*w, 0, 6*g), fl=(-.13, .04, .055), fr=(.13, -.05, .055)); act(p, t, [(0, 'worry'), (1.9, 'stern'), (2.7, 'shock')], look=((0, (.3*(-1)**i, .1)), (2.65, (0, .8))), blink=(.8+.2*i, 2.2, 3.4)) if i < 4 else None
        fl.at(t); q = ease(t, 0, 4.7); fly(c, (.42-.40*q, -1.98+.10*q, zb+1.22), (0, .6, zb+1.02+.10*up_), 21, .4*math.sin(t)); focus(c, (0, .6, zb+1.1), 4.); rn.at(t, c, TR, lambda x, y: zb+0*x, (0, .2, 1.6))
    return f
def climbout():      # one pulls the next; and they are already walking
    dawn(**RAINY); tr = PitTrail(1.75, 2.8, (0., .35)); pitfloor(tr, -12, 12, -9, 24); woods(tr, 3.0, 24, 61, 11, clear=lambda x, y: abs(x) < 1.9, n=560, trees=14); P = crew7(); rn = Down(1.); fl = Flash((.75, 2.9)); lv = blown(60); key = area((1.6, -5.2, 3.4), (0, -.4, .9), 2.4, 240, '#dbe6ea'); c = camera((0, -6, 1.6), (0, 0, 1.4), 27); ye = -1.52; W = [(P[i], gait_on(P[i], tr, a, .55, b, ph=.37*i % 1)) for i, a, b in ((2, .95, -1.35), (5, 1.45, 1.15), (3, .75, 1.75), (6, .55, -2.1))]
    def f(t):
        z = tr.z(0, ye-.3); u = sm(t, .55, 1.35); lg = sm(t, 1.95, .4); cp, be, gu = P[0], P[1], P[4]; g = osc(t, 2, 6.)*(1-u)*u*2; bx, by, bz = .12, ye+.38-.62*sm(t, 1.15, .75), z-1.02+1.02*u; be.place((bx, by, bz), 0); cp.place((-.52, ye-.42+.12*(1-u), tr.z(-.5, ye-.4)), 134-90*lg); m = lambda p: Matrix.Translation(p.root.location)@p.root.rotation_euler.to_matrix().to_4x4()@Matrix.Scale(p.scale, 4)
        G_ = m(be)@V3(-.18, -.34, 1.28-.25*u); hc = m(cp).inverted()@G_; hb = V3(-.18, -.34, 1.28-.25*u); cp.pose(hl=lerp(hc+V3(-.05, 0, 0), V3(-.30, -.10, .68), lg), hr=lerp(hc+V3(.05, 0, 0), V3(.30, -.10, .68), lg), bob=-.12*(1-u)-.02, lean=(20-26*math.sin(math.pi*u)*1.0*(1-lg)-10*lg+2*g, 0, 0), head=(4, 0, 0), fl=(-.18, -.14, .055), fr=(.18, .22, .055)); be.pose(hl=lerp(hb, V3(-.28, -.08, .66), lg), hr=lerp(V3(.30, -.40, .95-.3*u), V3(.28, -.08, .66), lg), bob=-.05, lean=(16-10*lg, 0, 0), head=(-14+10*lg, 0, 0), fl=(-.12, .02+.10*math.sin(t*6)*(1-u), .10-.045*u), fr=(.12, -.18*u*(1-lg), .10-.045*u+.10*u*(1-u)*4)); gu.place((.98, .55, tr.z(0, .35)+.02+1.0*sm(t, 2.2, 1.)), 20); gu.pose(hl=(-.36, -.30, 1.50), hr=(.36, -.30, 1.50), head=(-20, 0, 0))
        act(cp, t, [(0, 'strain'), (2.0, 'stern'), (2.6, 'shout')], look=((0, (0, -.5)), (2.1, (0, .1))), blink=(1.1, 2.5), say=((2.6, 3.5),)); act(be, t, [(0, 'strain'), (2.0, 'worry')], look=((0, (-.2, .5)), (2.0, (0, 0))), blink=(.8, 2.2))
        for i, (p, q) in enumerate(W): q.at(t, look=-12+8*math.sin(t+i), lean=14, hr=(.16, -.40, 1.24), hl=(-.38, -.05, .74)); act(p, t, [(0, 'strain')], blink=(1.+.3*i, 2.6)) if p in P[:4] else None
        fl.at(t); lv(t); q = ease(t, 0, 3.7); fly(c, (-.35+.45*q, -5.05-.25*q, 1.05+.15*q), (.05, -1.2, .72), 26, .8*math.sin(t*1.5)); focus(c, (0, ye, .9), 4.6); rn.at(t+3, c, 0, lambda x, y: tr.h(x, y), (0, -2.6, 2.6))
    return f
if __name__ == '__main__':
    what, out = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (720, 1280, 6, 2))]; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); film(shot, out, range(a, b, st), w, h, spp, th)
