"""Scene 3: the landing. Eight metres of boat, a beach nobody has mapped, and somebody else's feet. usage: landing.py <shot> <outdir> <f0> <f1> <step> [w h spp threads]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dawn import *; from isl.shore import *; from isl.gash import gash
from lib.people import cast
Hidden.CLEAR = Hidden.CLEAR+[(*bp(193.2, .1), 9), (*bp(194, .3), 7)]
class Free: root = None
def mate(i, expr='calm'): m = Mate(Free, i, expr); m.scale = 1.; m.root.scale = [1]*3; return m
def coast(ship=None, amp=.07, ph=0., **k):
    A, sea, h = isle(-50, 312, **{**dict(el=30, az=40, power=6.4, key='#ffd9a6', warm='#ffd9a0', dist=520), **k}); sh = Shore(h); st, fn = swash(sh, amp); sea.extra.append(fn); sea.sw = st; sea.ph = ph; E = None
    if ship: E = Evergreen(sea, ship[:2], ship[2]); E.wk = 0; E.speed = 0; furl(E); E.co = Company(E, 'calm'); E.ps = ship
    return A, sea, h, sh, E
def world(t, sea, h, E, c): sea.sw[0] = t+sea.ph; (E.sail(t, *E.ps, .2, .3), E.co.at(t)) if E else None; sea.at(t, c); h.at(t); h.fall.at(t)
HEAD = lambda sh: math.degrees(math.atan2(sh.u.y, sh.u.x))
def rowing():   # the captain in the bow, six oars, and the ship they are leaving
    A, sea, h, sh, E = coast((34, 212, 97)); gash(E); L = Longboat(sea); P0 = V3(-6, 250, 0); d = V3(-.66, .75, 0).normalized(); yw = math.degrees(math.atan2(d.y, d.x)); pos = lambda t: tuple((P0+d*(1.75*t-.10*math.sin(2*math.pi*(t/L.T-.12))))[:2]); X = V3(d.y, -d.x, 0)
    cp = aboard(cast('captain'), L, 2.95, 0, .02, 90); be = aboard(cast('sailor_ben'), L, 2.0, .30, 0, 90); sn = aboard(cast('senior'), L, -3.0, 0, 0, 90); c = camera((0, 0, 3), (0, 1, 3), 30); b = Birds(5, (0, 0, 0), (12, 30), 1.4, seed=5); fill = area((0, 0, 0), (1, 0, 0), 2.4, 150, '#cfe3e8')
    def f(t):
        world(t, sea, h, E, (-10, 256)); L.at(t, pos, yw); b.at(t, (20, 235, 24)); g = osc(t, 1, 1.7); k = sm(t, 1.7, .7)*(1-sm(t, 3.9, .6)); surge = math.sin(2*math.pi*(t/L.T-.2))
        cp.pose(hl=(-.27, -.12, .64+.006*g), hr=mixv((.30, -.22, .72), (.40, -.40, .98), k), fl=(-.13, .10, .055), fr=(.13, -.20, .20), bob=-.03+.006*g, lean=(3+1.6*surge, 1.2*osc(t, 3, .9), 3*osc(t, 2, .5)), head=(-3-1.6*surge, 0, 5*osc(t, 4, .6)-7*k)); act(cp, t, [(0, 'stern'), (2.1, 'calm'), (3.4, 'stern')], look=((0, (0, .1)), (1.7, (-.35, .15)), (3.4, (.2, .05))), blink=(1.1, 3.3))
        seated(be, 2.0, .36, .30, 90, lean=(6+1.5*surge, 0, 4*g), head=(-6, 0, -20+38*sm(t, 1.0, 1.1)-26*sm(t, 3.0, .8))); act(be, t, [(0, 'awe'), (2.2, 'happy'), (3.4, 'awe')], look=((0, (-.3, .3)), (1.0, (.4, .3)), (3.0, (-.1, .3))), blink=(.8, 2.9))
        seated(sn, -3.0, 0, .30, 90, hr=(.10, .30, .82), lean=(3, 0, 0), head=(-3, 0, 7*osc(t, 5, .6))); act(sn, t, [(0, 'stern')], blink=(1.9,))
        q = ease(t, -.8, 6); B = Vector((*pos(t), 0)); w = B+d*lerp((7.7, 0, 0), (7.0, 0, 0), q).x+X*(1.9-1.5*q)+V3(0, 0, 1.28+.35*q); tg = B+d*1.6+V3(0, 0, 1.28+.14*q); fly(c, w, tg, 27, .5*math.sin(t*.8)); focus(c, L.w((2.9, 0, 1.2)), 2.2); fill.location = w+V3(0, 0, 1.4)+X*1.2; aim(fill, fill.location, L.w((2.6, 0, 1.2)))
    return f
def glide():   # up from the wake: huts, a tower, and not one light in any of them
    A, sea, h, sh, E = coast(); L = Longboat(sea); yw = HEAD(sh)+5; pos = lambda t: tuple(sh.w(-33+1.9*t-.10*math.sin(2*math.pi*(t/L.T-.12)), .9)[:2]); cp = aboard(cast('captain'), L, 2.95, 0, .02, 90); be = aboard(cast('sailor_ben'), L, 2.0, .30, 0, 90); sn = aboard(cast('senior'), L, -3.0, 0, 0, 90); c = camera((0, 0, 3), (0, 1, 3), 30); pr = Parrots(5, lambda t: (-52+3*t, 326-6.0*t, 15+1.2*math.sin(t*1.2)), 1.5, 9, (5, 4, 2.6))
    def f(t):
        world(t, sea, h, E, (-32, 318)); L.at(t, pos, yw); pr.at(t); g = osc(t, 1, 1.7); surge = math.sin(2*math.pi*(t/L.T-.2)); cp.pose(hl=(-.27, -.10, .64), hr=(.30, -.20, .72), fl=(-.13, .10, .055), fr=(.13, -.20, .20), bob=-.03, lean=(3+1.6*surge, 0, 2*g), head=(-3, 0, 12*osc(t, 2, .6))); act(cp, 0, [(0, 'stern')])
        seated(be, 2.0, .36, .30, 90, lean=(6+surge, 0, 0), head=(-6, 0, 25*osc(t, 3, .8))); act(be, 0, [(0, 'awe')]); seated(sn, -3.0, 0, .30, 90, hr=(.10, .30, .82), lean=(3+surge, 0, 0), head=(-3, 0, 6*g)); act(sn, 0, [(0, 'stern')])
        q = ease(t, -.3, 5.2); B = Vector((*pos(t), 0)); w = B-sh.u*(9.8-.9*q)-sh.v*(1.2+1.6*q)+V3(0, 0, 1.9+5.6*q); fly(c, w, lerp(B+V3(0, 0, 2.2)+sh.u*6, sh.w(12, 6.0, 5.0), .22+.22*q), 27, .4*math.sin(t*.7)); focus(c, L.w((0, 0, .8)), 4.0)
    return f
def beached(sh, L, a1, t0=0., v=2.0, T=2.6):   # coasts in, touches, climbs, stops
    tc = T*.72; D = lambda t: (v*(t-t0) if t-t0 < tc-.0 else v*tc+v*.62*(1-math.exp(-(t-t0-tc)/.62))); tot = v*tc+v*.62; pos = lambda t: tuple(sh.w(a1-tot+D(t), 0)[:2]); return pos, t0+tc
def beachfoam(L):   # nothing: kept with the boat
    return None
def prow():   # she comes straight at the lens, touches, and climbs the sand
    A, sea, h, sh, E = coast((66, 268, 170)); sn_ = Sand(sh, -6, 9, -9, 9, .06); litter(sh, .6, 8, -5, 5, 190, keep=lambda a, b: a < 2.0 and abs(b) < .9); L = Longboat(sea); yw = HEAD(sh); pos, tc = beached(sh, L, -2.9); cp = aboard(cast('captain'), L, 2.95, 0, .02, 90); be = aboard(cast('sailor_ben'), L, 2.0, .30, 0, 90); sn = aboard(cast('senior'), L, -3.0, 0, 0, 90); c = camera((0, 0, 3), (0, 1, 3), 30)
    n = 260; r = np.random.RandomState(3).rand(n, 6); dr = Droplets(n, '#eef8f8', .30, 7); ja = area((0, 0, 0), (1, 0, 0), 2.2, 110, '#cfe3e8')
    def f(t):
        k = sm(t, tc-.05, .75); jolt = math.exp(-max(0, t-tc)*3.2)*math.sin(max(0, t-tc)*9)*(t > tc); world(t, sea, h, E, (-56, 316)); sn_.at(t); L.at(t, pos, yw, pitch=2.6*k+.8*jolt, roll=2.2*k, lift=.17*k, row=1-sm(t, tc-1.3, .6)); g = osc(t, 1, 1.7)
        cp.pose(hl=(-.27, -.12, .64), hr=(.30, -.24-.05*jolt, .74), fl=(-.13, .12, .055), fr=(.13, -.22, .20), bob=-.03-.05*abs(jolt), lean=(4+13*jolt, 0, 2*g), head=(-4-6*jolt, 0, 6*g)); act(cp, t, [(0, 'stern'), (tc, 'strain'), (tc+.7, 'stern')], look=((0, (0, 0)), (tc+.5, (-.4, .15)), (tc+1.3, (.35, .15))), blink=(.6, tc+.05))
        seated(be, 2.0, .36, .30, 90, lean=(6+16*jolt, 0, 0), head=(-6-8*jolt, 0, -14+22*sm(t, 1.0, .8))); act(be, t, [(0, 'awe'), (tc, 'shock'), (tc+.9, 'happy')], look=((0, (.2, .2)),), blink=(.9, tc+.2)); seated(sn, -3.0, 0, .30, 90, hr=(.10, .30, .82), lean=(3+12*jolt, 0, 0), head=(-3, 0, 4*g)); act(sn, 0, [(0, 'stern')])
        M = L.root.matrix_world; sd = np.where(r[:, 0] < .5, -1, 1); t0 = tc-.75+1.15*r[:, 1]; dt = t-t0; P = []; V = []
        for i in range(n):
            b = Vector((*Vector(pos(t0[i])), 0))+sh.u*(3.75-.6*r[i, 2])+sh.v*(sd[i]*(.12+.35*r[i, 2])); vv = sh.v*(sd[i]*(.5+1.6*r[i, 3]))+sh.u*(.5+1.0*r[i, 4])+V3(0, 0, .8+1.9*r[i, 5]); q = max(0, dt[i]); P.append((b+vv*q+V3(0, 0, .05-4.9*q*q))[:]); V.append((vv-V3(0, 0, 9.8*q))[:])
        P = np.array(P); dr.set(P, (.008+.020*r[:, 4]**2)*(dt > 0)*(P[:, 2] > -.05), np.array(V), .05, 1.6)
        w = sh.w(5.0-.25*ease(t, 0, 3.6), 1.55, sh.g(5.0, 1.55)+.62+.10*ease(t, 1, 3.6)); fly(c, w, lerp(L.w((3.0, 0, 1.0)), sh.w(.2, .1, 1.25), .8), 27, .6*jolt); focus(c, L.w((2.9, 0, 1.1)), 2.4); ja.location = w+V3(0, 0, 1.6); aim(ja, ja.location, L.w((2.6, 0, 1.2)))
    return f
def gait_to(p, sh, path, T0, T1, D, **k):   # eases off, walks, and stops with both feet down
    g = Gait(p, sh, path, lambda t: 0, **k); D = g.rest(D); D0 = g.rest(0); r = .45; tt = T1-T0; v = (D-D0)/(tt-r)
    def d(t):
        u = min(tt, max(0, t-T0)); s = 0; 
        if u < r: s = v*r*(lambda q: q**3-q**4/2)(u/r)
        elif u < tt-r: s = v*(r/2+u-r)
        else: q = (tt-u)/r; s = v*(tt-r)-v*r*(q**3-q**4/2)
        return D0+s
    g.d = d; return g
def boot():   # the first step anyone from the ship has taken here
    A, sea, h, sh, E = coast(amp=.03, ph=1.2); co = Sand(sh, -5, 9, -8, 8, .07, hole=(1.5, 3.7, -1.2, 1.2)); litter(sh, 1.0, 7, -6, 1.5, 230, keep=lambda a, b: abs(b-.1) < .28); fi = Sand(sh, 1.3, 3.9, -1.4, 1.4, .011, .055); L = Longboat(sea); yw = HEAD(sh); pos = lambda t: tuple(sh.w(-2.9, 0)[:2]); cp = cast('captain'); g = gait_to(cp, sh, lambda d: (1.08+d, .10), -.55, 5.0, 4.2, extra=.045); fi.prints(g.prints(-.6, 5, 1.16, .080)); c = camera((0, 0, 3), (0, 1, 3), 45); n = 90; r = np.random.RandomState(8).rand(n, 5); dr = Droplets(n, '#c9a873', .0, 9); PP_ = [p for p in fi.pr if p[0] > 0][:3]; fill = area(sh.w(2.4, 2.4, 1.6), sh.w(1.6, 0, .4), 1.6, 14, '#cfe3e8')
    print('steps', [(round(p[0], 2), round(p[1], 2), round(p[2], 2)) for p in fi.pr], flush=True)
    def f(t):
        world(t, sea, h, E, (-56, 316)); co.at(t); fi.at(t); L.at(t, pos, yw, pitch=2.6, roll=2.2, lift=.17, row=0); g.at(t, look=8*osc(t, 2, .7)); act(cp, 0, [(0, 'stern')]); P = []; V = []; Rr = []
        for i in range(n): p = PP_[i % len(PP_)]; q = t-p[0]; an = 6.28*r[i, 0]; vv = V3(math.cos(an)*(.25+.5*r[i, 1]), math.sin(an)*(.25+.5*r[i, 1]), .35+.75*r[i, 2]); q0 = max(0, q); b = sh.w(p[1], p[2], sh.g(p[1], p[2])+.06)+V3(math.cos(an)*.07, math.sin(an)*.08, 0); P.append((b+vv*q0-V3(0, 0, 4.9*q0*q0))[:]); V.append((0, 0, 0)); Rr.append((.0022+.0035*r[i, 3])*(0 < q < .28+.1*r[i, 4]))
        dr.set(np.array(P), np.array(Rr), np.array(V)); q = ease(t, .1, 2.1); z = sh.g(2.2, 1.0); zc = sh.g(3.9, .85); fly(c, sh.w(3.95-.10*q, .90-.10*q, zc+.34+.08*q), sh.w(1.7+.75*q, .10, z+.44-.14*q), 32); focus(c, sh.w(1.7+.9*q, .10, z+.1), 2.6)
    return f
def ashore():   # up the sand together, every head turning a different way
    A, sea, h, sh, E = coast((66, 268, 170)); sa = Sand(sh, -5, 13, -9, 9, .055); litter(sh, 1.2, 9, -5, 5, 210); L = Longboat(sea); yw = HEAD(sh); pos = lambda t: tuple(sh.w(-2.9, 0)[:2]); c = camera((0, 0, 3), (0, 1, 3), 30); W = []; Pn = []
    for p, a, b, v, st, ph in ((cast('captain'), 2.0, .15, .82, .50, 0), (cast('sailor_ben'), 1.2, -1.0, .86, .50, .35), (cast('senior'), .75, 1.25, .84, .52, .6), (cast('sailor_joe'), -.2, .45, .86, .50, .2), (mate(6), -.5, -1.75, .84, .48, .7), (mate(4, 'worry'), -.9, 1.9, .86, .50, .45), (mate(0, 'worry'), -1.3, -.55, .84, .48, .1)):
        g = Gait(p, sh, (lambda a, b: lambda d: (a+d, b+.10*math.sin(d*.7+a*3)))(a, b), (lambda v: lambda t: v*(t+3.0)-v*3)(v), st, ph, .045); W.append((p, g, a)); Pn += g.prints(-4, 6, 1.1, .024)
    sa.prints(Pn); lan = []; fill = area((0, 0, 0), (1, 0, 0), 2.6, 170, '#cfe3e8'); b_ = Birds(5, (0, 0, 0), (12, 30), 1.4, seed=5)
    for p, g, a in W[4:6]:
        q = empty('lan', (0, 0, 0)); ink(lathe([(.05, -.30), (.085, -.27), (.085, -.10), (.05, -.05), (.012, 0)], mat('lanbr', '#8a6a2c', .2, .35, metal=.6), 14, q), .006); ink(sphere(.062, (0, 0, -.18), mat('lanfl', '#ffd68a', flat=True, emit=2.2), 12, parent=q), .004); lan.append((q, p))
    be = W[1][0]; cp = W[0][0]; sr = W[2][0]; jo = W[3][0]
    def f(t):
        world(t, sea, h, E, (-56, 316)); sa.at(t); L.at(t, pos, yw, pitch=2.6, roll=2.2, lift=.17, row=0); b_.at(t, (10, 290, 20)); lk = [10*sm(t, .6, .6)-26*sm(t, 2.2, .8), 34*sm(t, .3, .6)-62*sm(t, 1.9, .8)+20*sm(t, 3.4, .6), -26*sm(t, 1.1, .7)+34*sm(t, 3.0, .7), 28*sm(t, 1.5, .7)-20*sm(t, 3.3, .6), -28*sm(t, .8, .7), 30*sm(t, 1.8, .8), -20*sm(t, 2.4, .7)]
        for i, (p, g, a) in enumerate(W):
            k = {}; u = 2*math.pi*(g.d(t)/(2*g.st)+g.ph)
            if i in (4, 5): k = dict(hr=(.34, -.26, .92+.02*math.sin(u*2)))
            if i == 1: k = dict(head=(-8, 0, lk[1]))
            g.at(t, look=lk[i], **k)
        for q, p in lan: bpy.context.view_layer.update(); hnd = p.root.matrix_world@Vector(p.hands['r']); q.location = hnd+V3(0, 0, -.02); q.rotation_euler = (.10*math.sin(t*4.1), .10*math.sin(t*3.6+1), 0)
        act(cp, t, [(0, 'stern'), (2.6, 'worry')], look=((0, (0, .1)), (.6, (.4, .2)), (2.2, (-.5, .15))), blink=(.5, 2.2, 3.9)); act(be, t, [(0, 'awe'), (2.0, 'worry')], look=((0, (.4, .4)), (1.9, (-.5, .3)), (3.4, (.1, .2))), blink=(.9, 1.9, 3.5)); act(sr, t, [(0, 'stern'), (3.1, 'worry')], look=((0, (0, 0)), (1.1, (-.4, .1)), (3.0, (.4, .2))), blink=(1.1, 3.0)); act(jo, t, [(0, 'calm'), (1.7, 'awe')], look=((0, (0, 0)), (1.5, (.4, .3))), blink=(1.5, 3.4))
        a = 2.0+.82*t; q = ease(t, -.5, 5); w = sh.w(a+4.5-.25*q, -1.0+1.5*q, sh.g(a+4.3, 0)+1.05+.15*q); fly(c, w, sh.w(a+.1, .05, sh.g(a, 0)+1.02), 27, .5*math.sin(t*1.1)); focus(c, sh.w(a, .15, w.z), 2.6); fill.location = w+V3(0, 0, 1.7); aim(fill, fill.location, sh.w(a, 0, sh.g(a, 0)+1.))
    return f
TRACK = lambda s: (4.4+.30*s, -2.6+.95*s)      # barefoot, long stride, out of the sea and into the trees
def tracks():   # Ben stops. These are not ours.
    A, sea, h, sh, E = coast(); K = (4.6, 7.6, -1.35, 1.35); co = Sand(sh, -5, 13, -9, 9, .06, hole=(K[0]+.15, K[1]-.15, K[2]+.15, K[3]-.15)); fi = Sand(sh, *K, .014, .055); litter(sh, 1.2, 9, -5, 5, 200, keep=lambda a, b: abs(a-5.35) < .5 and abs(b) < 1.4); be = cast('sailor_ben'); jo = cast('sailor_joe'); c = camera((0, 0, 3), (0, 1, 3), 30); M = []
    for i in range(-3, 9): s = i*.62; a = 5.35+.10*s; b = 1.0-.93*s; sd = 1 if i % 2 else -1; da, db = .107, -.994; M.append((-9, a+db*sd*.13, b-da*sd*.13, da, db, sd, 1.75, .085, BARE))
    g = gait_to(be, sh, lambda d: (3.1+d*.97, .30-.05*d), -1.2, 1.7, 1.75, extra=.045); g2 = gait_to(jo, sh, lambda d: (.9+d*.97, -.75), -1.2, 3.0, 2.3, extra=.045); Pn = g.prints(-1.3, 5, 1.08, .026)+g2.prints(-1.3, 5, 1.1, .026); co.prints(Pn+M); fi.prints(Pn+M); fill = area(sh.w(7.6, 1.6, 2.7), sh.w(4.8, .2, 1.2), 1.8, 110, '#cfe3e8')
    def f(t):
        world(t, sea, h, E, (-56, 316)); co.at(t); fi.at(t); dn = sm(t, 1.35, .5); cr = sm(t, 2.15, .75); up = sm(t, 3.5, .5); lk = 24*osc(t, 3, .9)*(1-dn); hd = (-4+24*dn+4*cr-34*up, 0, lk+18*up)
        g.at(t, lean=12*cr*(1-.5*up), head=hd, **(dict(bob=-.05-.20*cr, hl=mixv((-.30, -.05, .62), (-.20, -.34, .50), cr), hr=mixv((.30, -.05, .62), (.16, -.42, .34), cr)) if t > 1.7 else {})); act(be, t, [(0, 'calm'), (1.5, 'worry'), (2.3, 'shock'), (3.6, 'worry')], look=((0, (.3, .2)), (1.3, (0, -.7)), (3.5, (-.5, .2))), blink=(.6, 1.35, 3.4)); g2.at(t, look=-10+14*sm(t, 2.4, .6)); act(jo, t, [(0, 'calm'), (2.9, 'worry')], look=((0, (0, 0)), (2.6, (.1, -.6))), blink=(1.2, 2.9))
        q = ease(t, .3, 2.6); z = sh.g(6.6, 0); w = lerp(sh.w(6.75, -.55, z+1.75), sh.w(7.45, 0, z+1.02), ease(t, 1.0, 3.0)); fly(c, w, lerp(sh.w(5.15, .05, z+.05), sh.w(4.75, .20, z+.50), ease(t, 1.0, 3.0)), 27, .4*math.sin(t*.9)); focus(c, lerp(sh.w(5.6, 0, z), sh.w(4.8, .2, z+1.1), sm(t, 1.3, .8)), 2.8)
    return f
def carved():   # an eye inside a falling wave; three strokes underneath, like a count
    A, sea, h, sh, E = coast(); sa = Sand(sh, 0, 13, -4, 9, .05); litter(sh, 3, 10, -2, 7, 130, keep=lambda a, b: math.hypot(a-8.1, b-2.2) < .5); cp = cast('captain'); c = camera((0, 0, 3), (0, 1, 3), 34); bpy.context.view_layer.update(); M = h.sg.matrix_world.copy(); n = (M.to_3x3()@V3(0, -1, 0)).normalized(); s0 = M.translation; q0 = s0-sh.e; sa_, sb_ = q0.dot(sh.u), q0.dot(sh.v); na, nb = n.dot(sh.u), n.dot(sh.v); L_ = math.hypot(na, nb); na /= L_; nb /= L_; ta, tb = -nb, na
    g = gait_to(cp, sh, lambda d: (sa_+na*(3.35-d)+ta*.74, sb_+nb*(3.35-d)+tb*.74), -.6, 2.0, 2.35, extra=.045); sa.prints(g.prints(-.7, 6, 1.12, .024)); X = (M.to_3x3()@V3(1, 0, 0)).normalized(); fill = area(s0+n*2.6-X*2.4+V3(0, 0, 2.2), M@V3(0, 0, 1), 1.6, 34, '#cfe3e8'); rk = area(s0+n*.55+X*2.3+V3(0, 0, 2.0), M@V3(0, 0, .95), .35, 75, '#ffc98a'); print('sign at', sa_, sb_, 'normal', na, nb, flush=True)
    def f(t):
        world(t, sea, h, E, (-56, 316)); sa.at(t); rc = sm(t, 2.25, .9); dr_ = .04*math.sin((t-3.0)*3)*sm(t, 3., .4); g.at(t, lean=5*rc, head=(-2+5*rc, 0, 8*rc), **(dict(hr=mixv((.31, -.05, .64), (-.02+dr_, -.47, 1.10+.03*dr_), rc)) if t > 2.0 else {})); act(cp, t, [(0, 'worry'), (2.2, 'shock')], look=((0, (0, 0)),))
        q = ease(t, .4, 4.6); fly(c, M@lerp(V3(-1.0, -5.5, 1.60), V3(-.30, -2.45, 1.18), q), M@lerp(V3(.26, 0, .92), V3(.10, 0, 1.0), q), 32, .3*math.sin(t*.7)); focus(c, M@V3(0, -.07, 1), 2.4)
    return f
if __name__ == '__main__':
    what, out = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (720, 1280, 6, 2))]; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); film(shot, out, range(a, b, st), w, h, spp, th)
