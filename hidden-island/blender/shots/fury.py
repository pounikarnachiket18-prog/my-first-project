"""The storm as an action scene. The sea stands up | the funnel comes down and comes on | the wheel fights back | the cargo goes | she is hit, and climbs | the wave, slowly, from three sides | the mast | what is left, from the air.
usage: fury.py <shot> <outdir> <f0> <f1> <step> [w h spp threads]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wave import *; from isl.ruin import *; import isl.company as CO
SAME = lambda X, Y, Z, F: (Z, F)
MOUNT = [(74, 118, 5.0), (52, 66, 2.3), (28, 57, 1.5), (95, 31, .9), (5, 17, .45), (130, 9.5, .24), (50, 5.6, .12)]
def put_ship(s, sea, t, x, y, yaw, roll=None, pitch=0., wind=2., lift=0., c=None, amp=1.):
    s.sail(t, x, y, yaw, wind, 2.4); e = s.root.rotation_euler
    if roll is not None: e[0] = R(roll)
    e[1] = e[1]*amp+R(pitch); s.root.location.z += lift; s.att = (math.degrees(e[0]), math.degrees(e[1]), s.root.location.z); bpy.context.view_layer.update(); sea.at(t, c or (x, y))
def bump(t, a, up, down): return sm(t, a, up)*(1-sm(t, a+up, down))
class Spray:
    """Water thrown from a line in the world: heavy beads with a fine mist of small ones. k sets the size of the drops."""
    def __init__(s, n, a, b, v, t0, spread=(3, 3, 5), k=.35, seed=1, g=9.8, over=.35, parent=None, jit=(.5, .8, .5), col='#eef6f6'):
        r = np.random.RandomState(seed); u = r.rand(n); s.P = np.outer(1-u, a)+np.outer(u, b)+r.normal(0, 1, (n, 3))*np.array(jit); s.V = np.array(v)*(.25+.95*r.rand(n)[:, None])+r.normal(0, 1, (n, 3))*np.array(spread); s.r = .62*k*(.10+.9*r.rand(n)**7); s.t = t0+over*r.rand(n); s.g = g; s.d = Droplets(n, col, .22, seed, parent)
    def at(s, t, cut=None):
        q = np.clip(t-s.t, 0, 20)[:, None]; P = s.P+s.V*q; P[:, 2] -= .5*s.g*q[:, 0]**2; on = (t > s.t) & (P[:, 2] > (-1.5 if cut is None else cut)); s.d.set(np.where(on[:, None], P, -900.), np.where(on, s.r*np.clip(q[:, 0]*9, 0, 1), 0), s.V-np.array([0, 0, s.g])*q, .05, 2.4)
def nobody(s, *m): Company.NOMAST = m
# ---------------------------------------------------------------- the sea stands up
AMP = 1.7      # how much more than the sea asks for she throws her bow
def swell():      # from the water: hills of sea, and the ship climbs out of one
    storm_sky(.92); sea = Sea(MOUNT, (0, 0), 'storm', chop=.95); s = Evergreen(sea, (0, 0), 236); helm_station(s); s.voy = Free(1.6); furl(s); co = Company(s, 'storm', keep=lambda x, y: x > -8); ra = Rain(800, 4., op=.12); li = Lightning([1.35], (-60, 330, 200), power=6); cl = Clouds((10, 300)); c = camera((0, 0, 10), (0, 1, 10), 30); noglare(); sp = [Spray(1500, (20, -4.4, 1), (23.5, 0, 2.5), (6, -5, 8.5), a, (1.4, 1.6, 2.4), .20, i, parent=s.root, g=6.5) for i, a in enumerate((.75, 2.95))]+[Spray(1500, (20, 4.4, 1), (23.5, 0, 2.5), (6, 5, 8.5), a, (1.4, 1.6, 2.4), .20, i+5, parent=s.root, g=6.5) for i, a in enumerate((.75, 2.95))]
    cx, cy = -30, -52
    def f(t):
        x, y = 11-3.2*t, 10-5.0*t; put_ship(s, sea, t+6, x, y, 236+3*math.sin(t*.8), amp=AMP, c=(0, 0)); [q.at(t, 0) for q in sp]; co.at(t); cl.at(t); li.at(t)
        zz = np.mean([float(sea.h(cx+a, cy+b, t+6+d)) for a in (-4, 0, 4) for b in (-4, 0, 4) for d in (-.4, 0, .4)]); near = max(float(sea.h(cx+a, cy+b, t+6)) for a in (-3, 0, 3) for b in (-2, 2, 6)); fly(c, (cx+.8*t, cy, max(zz+4.2, near+2.6)), (x*.85-3, y, 9.5), 25, 2.4*math.sin(t*.9)); ra.at(t, c)
    return f
class Fall_:
    """The funnel being born: 0..1 it lets itself down from the cloud, touches, opens its foot, then walks."""
    def __init__(s, path, a, d, sea): s.sp = Spout(path(0)); s.path = path; s.a = a; s.d = d; s.sea = sea; q = s.sp.sp; f = q.set; s.k = 0.; q.set = lambda P, r, *v: f(P, np.asarray(r)*s.k, *v); sea.extra.append(SAME)
    def at(s, t):
        g = sm(t, s.a, s.d)*1.02; T = s.a+s.d*.80; to = sm(t, T, 1.1); s.k = sm(t, T+.2, 1.3); s.sp.b = s.path(t); full = g >= .98; s.sp.at(t, max(.02, g) if not full else 1., to); d = s.sp.dimple(t); k = .30*sm(t, s.a, s.d*.7)+.70*to; s.sea.extra[0] = lambda X, Y, Z, F: (lambda z, f: (Z+(z-Z)*k, F+(f-F)*k))(*d(X, Y, Z, F))
def birth():      # over the bow of the ship: the cloud turns, sags, and lets down a rope that reaches the sea
    storm_sky(1.); sea = Sea(CROSS, (0, 0), 'storm'); s = Evergreen(sea, (0, 0), 72); helm_station(s); furl(s); s.voy = Free(1.6); co = Company(s, 'panic'); cl = Clouds((0, 215), seed=2); path = lambda t: (-8+2*max(0, t-5), 205-13*max(0, t-4.7)); fu = Fall_(path, .7, 4.4, sea); ra = Rain(900, 7., op=.12); li = Lightning([.35, 3.05, 5.35], (40, 330, 215), power=7); c = camera((0, 0, 10), (0, 1, 10), 30); noglare()
    def f(t):
        x, y = 9+.6*t, 2+2.2*t; put_ship(s, sea, t+3, x, y, 74+3*math.sin(t*.7), roll=8*math.sin(t*1.15)+3*math.sin(t*2.1)); fu.at(t); sea.at(t+3, (x, y)); co.at(t); cl.at(t*1.6); li.at(t); q = ease(t, 0, 6.5); fly(c, lerp((-20, -66, 9), (-20, -56, 12), q), lerp((-4, 40, 37), (-7, 50, 27), q), 21-1.5*q, 1.3*math.sin(t*.7)); ra.at(t, c)
    return f
def advance():      # it has seen them. it fills the sky and the ship leans away from it
    path = lambda t: (-58+3.2*t, 178-20.*t); storm_sky(1.); sea = Sea(CROSS, (0, 0), 'storm'); s = Evergreen(sea, (0, 0), 100); helm_station(s); furl(s); s.voy = Free(2.); co = Company(s, 'panic'); cl = Clouds((-44, 190), seed=2); sp = Spout(path(0)); sea.extra.append(SAME); ra = Rain(900, 6., op=.14); li = Lightning([.9, 3.4], (-30, 340, 215), power=8); c = camera((0, 0, 10), (0, 1, 10), 30); noglare(); spy = Spray(2600, (-14, 7, 1), (14, 7, 1), (-3, 5, 11), 2.2, (4, 3, 4), .38, 4)
    def f(t):
        k = ease(t, .5, 5); x = 13-.6*t; put_ship(s, sea, t+10, x, 1.5*t, 84-8*k, roll=6*math.sin(t*1.2)-14*k, wind=2.6); sp.b = path(t); sea.extra[0] = sp.dimple(t); sea.at(t+10, (x, 0)); sp.at(t*1.25); co.at(t); cl.at(t*2); li.at(t); q = ease(t, 0, 5); sh = .5*k; fly(c, V3(-20+3*q+sh*math.sin(t*31), -58+7*q, 5.2+.8*q+sh*.6*math.sin(t*37)), lerp((-9, 30, 19), (-14, 34, 27), q), 21-3*q, 2.2*math.sin(t*.9)-3*k); ra.at(t, c)
    return f
# ---------------------------------------------------------------- the captain and the wheel
def fight():      # hauls; the sea takes him off his feet; one hand holds; he comes back and puts his whole back into it
    T = 1.35; roll = lambda t: 9*math.sin(t*1.5+.4)+24*bump(t, T-.05, .45, 1.5)-13*bump(t, 3.3, .8, 1.2); sea, s = ship(88, MOUNT); wet(); furl(s); dull(.4); noglare(); s.voy = RollVoy(roll); cp = crew(s, 'captain', -11.17, 0, 90, 'stern'); jo = crew(s, 'sailor_joe', -12.7, -1.9, 75, 'shock'); be = crew(s, 'sailor_ben', -13.0, 1.7, 100, 'shock'); co = Company(s, 'panic', clear=((-11.17, -.4, 1.5), (-12.7, -1.9, .7), (-13., 1.7, .7), (-9.4, -.4, 1.3)), keep=lambda x, y: x < -11.4 and x != -18.4); dc = DeckCam(s, 24, .2); ra = Rain(700, 1., op=.30); li = Lightning([T-.1, 3.55], power=3); fill = area((-8.4, -.9, D(-9)+2.0), (-11.4, -.2, D(-11)+.7), 2.4, 170, '#c6dae2'); fill.parent = s.root
    b = Burst(s, (-17, 4.5, D(-17)+.8), (-8.9, 4.8, D(-11)+.8), T-.35, 9.5, 7.5, 1000, 21); b2 = Burst(s, (-20, 4.3, D(-18)+.9), (-13, 4.7, D(-12)+.9), 3.2, 8, 4, 900, 23); w = DeckWash(s, -19, -8.8, T, 1, 2.6); hub = s.K['wheel'].location.copy(); rr = .62*.56; rim = lambda a, sd=1: Vector((-10.97, math.sin(R(a))*rr, hub.z+math.cos(R(a))*rr))
    def f(t):
        put_ship(s, sea, t, 0, 4*t, 88+5*math.sin(t), roll(t), 3*math.sin(t*1.3)); wh = 30*math.sin(min(t, T)*1.6)+(260*sm(t, T, .9))-330*sm(t, 2.75, 1.9)+5*math.sin(t*15)*(1-sm(t, 4.4, .5)); steady(s, t, 0, wh); steer(cp, s, t)
        fl_ = bump(t, T, .38, 1.35); push = sm(t, 2.8, .5)*(1-sm(t, 4.7, .5)); off = fl_
        if fl_ > 0 or push > 0:
            H = cp.limbs; base = dict(hl=H['handl'].location.copy(), hr=H['handr'].location.copy()); cp.place((-11.17-.02*push, -.66*fl_-.10*push, D(-11.17)+.03*fl_), 90-14*fl_); g = rim(-78); g2 = rim(-35); sw = math.sin(t*9)*fl_; hr = grab(cp, g); hl = grab(cp, g2); fr_ = min(1, off*2.2)
            a = dict(hl=lerp(hl, V3(-.55+.05*sw, -.12, 1.30+.12*sw), max(0, fl_*1.25-.25)), hr=hr); p1 = grab(cp, rim(62)); p2 = grab(cp, rim(-40)); ph = lerp(V3(*base['hl']), p2, push) if push > 0 else None
            if fl_ > .02 and push < .02: cp.pose(hl=lerp(base['hl'], a['hl'], fr_), hr=lerp(base['hr'], a['hr'], fr_), bob=-.05-.20*fl_, lean=(6-6*fl_, 38*fl_-roll(t)*.25, -10*fl_), head=(-6, -12*fl_, 22*fl_), fl=(-.23-.52*fl_, .07-.05*sw, .055+.20*fl_+.07*sw), fr=(.23-.62*fl_, -.02+.12*fl_, .055+.05*fl_-.05*sw))
            else: tr = .012*math.sin(t*43)*push; cp.pose(hl=lerp(base['hl'], p2, push*.9), hr=lerp(base['hr'], p1, push*.9), bob=-.10-.13*push+tr, lean=(9+15*push, -roll(t)*.55, 8*push), head=(-10-9*push, 0, 6*tr*40), fl=(-.27, .07+.30*push, .055), fr=(.25, -.10+.16*push, .055))
        act(cp, t, [(0, 'strain'), (T-.05, 'shock'), (T+.75, 'terror'), (2.7, 'strain'), (4.75, 'shout')], look=((0, (0, .2)), (T-.2, (.8, .3)), (T+.5, (.7, .4)), (2.7, (0, .2))), blink=(.6, 2.55, 4.4), say=((4.7, 5.4),), d=.13); co.at(t); b.at(t, dc.c); b2.at(t, dc.c); w.at(t); li.at(t)
        for p, sd, x_, y_, yw in ((jo, 3, -12.7, -1.9, 75), (be, 7, -13., 1.7, 100)): q = osc(t, sd, 5.); v = s.voy.slide(t)*.55; y = max(-3.3, min(3.3, y_+v)); p.place((x_, y, D(x_)), yw); p.pose(hl=(-.44, -.14, 1.18+.14*q), hr=(.44, -.10, 1.18-.14*q), bob=-.08-.03*abs(q), lean=(4+4*q, -roll(t)*.8, 8*osc(t, sd+1, 2.)), head=(-8, 0, 12*osc(t, sd+2, 2.)), fl=(-.22, .08*q, .055+.05*max(0, q)), fr=(.22, -.08*q, .055+.05*max(0, -q))); act(p, t, [(0, 'terror'), (T-.3, 'scream')], look=((0, (.3, .2)),), blink=(1.1+.1*sd,))
        k = ease(t, 0, 5.5); dc.at(lerp((-8.95, -1.35, D(-9)+1.02), (-9.35, -.95, D(-9)+.95), k), lerp((-11.4, -.10, D(-11.6)+.82), (-11.3, -.02, D(-11.6)+.86), k)+V3(0, -.42*fl_, -.05*fl_), 24+4*k, 1.+3*math.exp(-abs(t-T)*3), t, 3*fl_); ra.at(t, dc.c)
    return f
def grip():      # his face over the spokes
    roll = lambda t: 13*math.sin(t*1.7+.8); sea, s = ship(90, MOUNT); wet(); furl(s); dull(.4); noglare(); s.voy = RollVoy(roll); cp = crew(s, 'captain', -11.17, 0, 90, 'stern'); co = Company(s, 'panic', clear=((-11.17, 0, 1.0),), keep=lambda x, y: x < -11.6 and x != -18.4); dc = DeckCam(s, 40, .2); ra = Rain(500, .7, op=.30); li = Lightning([.95], power=4); fill = area((-9.6, -1.4, D(-9)+1.7), (-11.2, 0, D(-11)+.9), 1.0, 60, '#cfe0e8'); fill.parent = s.root; b = Burst(s, (-15, 4.4, D(-15)+.8), (-9, 4.8, D(-11)+.8), 1.2, 8, 7, 1200, 31)
    def f(t):
        put_ship(s, sea, t, 0, 4*t, 90, roll(t), 3*math.sin(t*1.3)); steady(s, t, 0, 46*math.sin(t*1.9)+3*math.sin(t*19)); steer(cp, s, t); act(cp, t, [(0, 'strain'), (.9, 'stern'), (1.55, 'strain')], look=((0, (-.2, .2)), (.95, (.5, .45)), (1.7, (0, .2))), blink=(.5, 1.5), d=.12); co.at(t); b.at(t, dc.c); li.at(t); dc.at((-9.75, -.42+.05*t, D(-10)+.98), (-11.2, .02, D(-11)+.86), 40, 1.3, t); ra.at(t, dc.c)
    return f
# ---------------------------------------------------------------- everything that was lashed down
LANES = ((1.75, .85), (-4.75, .85), (.55, .42), (-.25, .42), (-1.15, .42), (-5.85, .40), (-6.6, .40), (2.55, .30))
def loose_ship(roll, yaw=88):
    sea, s = ship(yaw, MOUNT); wet(); furl(s); dull(.4); noglare(); s.voy = RollVoy(roll)
    for o in s.root.children:      # these were the pieces that stood on their lashings
        if o.name.startswith('cannon') and min(abs(o.location.x-a) for a in (2.4, -5.6)) < .1: [setattr(q, 'hide_render', True) for q in [o]+list(o.children_recursive)]
    return sea, s
def cargo():      # guns, casks, flour, fruit: the whole deck runs downhill, and then downhill the other way
    roll = lambda t: 25*math.sin(2*math.pi*(t+.55)/3.9)*(.75+.25*sm(t, 0, 1.5)); sea, s = loose_ship(roll); cp = crew(s, 'captain', -11.17, 0, 90, 'stern'); lane = lambda x: any(abs(x-a) < w for a, w in LANES)
    ca = Cargo(s, [('cannon', 1.75, 1.6, -1), ('cannon', -4.75, -1.4, 1), ('barrel', .55, .9, 0), ('barrel', .5, -1.3, 0), ('barrel', -.25, 2.2, 0), ('crate', -1.15, -.6, 0), ('crate', -1.2, 1.7, 0), ('crate', 2.62, -1.9, 0), ('sack', .1, .2, 0), ('sack', -.7, -2.2, 0), ('sack', 2.55, 1.0, 0), ('cheese', .95, -.4, 0), ('cheese', 2.35, .3, 0), ('bucket', -.45, -.9, 0), ('barrel', -5.85, .4, 0), ('barrel', -6.6, -1.2, 0), ('crate', -5.9, -2.1, 0)]+[('fruit', .2+.12*(i % 21), -1.6+.23*((i*7) % 15), 0) for i in range(34)], roll, 6.5)
    co = Company(s, 'panic', clear=((-11.17, 0, .6), (4.9, -.6, 1.6)), keep=lambda x, y: (x < -2.9 or (abs(y) > 3.05 and x < 4.4)) and x != .4 and not lane(x)); dc = DeckCam(s, 22, .3); ra = Rain(650, 1.2, op=.26); w = DeckWash(s, -7, 12, 1.2, 1, 3.4); b = Burst(s, (-8, 4.9, D(-7)+.9), (.5, 5.0, D(1)+.9), 1.1, 10.5, 5.6, 1500, 5); fill = area((5.8, 0, D(5)+3.6), (0, 0, D(1)), 4, 360, '#bcd2dc'); fill.parent = s.root; li = Lightning([2.9], power=3)
    J = []
    for i, (x, y, side) in enumerate(((1.75, -.2, 1), (1.7, 1.2, -1), (-.25, .5, 1), (2.55, -.9, -1))):      # those who were standing where it all came through
        p = Mate(s, (3, 6, 0, 8)[i], ('scream', 'terror')[i % 2]); J.append((p, x, y, side, .35+.45*i, i))
    def f(t):
        put_ship(s, sea, t, 0, 4*t, 88+3*math.sin(t), roll(t), 3.5*math.sin(t*1.2)); steady(s, t, 0, 40*math.sin(t*1.5)); steer(cp, s, t); act(cp, t, [(0, 'strain')]); co.at(t); ca.at(t); w.at(t); b.at(t, dc.c); li.at(t)
        for p, x, y, sd, a, i in J:      # jump clear, land, stagger on
            u = min(1, max(0, (t-a)/.75)); h = 4*u*(1-u)*.62; g = sm(t, a, .75); q = osc(t, i+3, 5.5); sl = s.voy.slide(t)*.5; X_ = x+sd*1.05*g; Y = max(-3.4, min(3.4, y+sl)); p.root.location = (X_, Y, G(X_, Y)+h); p.root.rotation_euler = (0, 0, R(90 if sd > 0 else -90)); air = math.sin(math.pi*u); p.pose(hl=(-.46, -.20-.2*air, 1.12+.28*air+.08*q), hr=(.46, -.20-.2*air, 1.12+.28*air-.08*q), bob=-.08*(1-air)-.05, lean=(14*air+4, -roll(t)*.7*sd, 6*q), head=(-10, 0, 16*osc(t, i, 2.)), fl=(-.20, -.26*air, .055+.16*air), fr=(.20, .30*air, .055+.22*air))
        k = ease(t, 0, 5.5); dc.at(lerp((5.6, -.35, D(5)+2.45), (4.7, -.15, D(5)+2.15), k), (-.9, .05, D(0)+.0), 21, 1.2, t); ra.at(t, dc.c)
    return f
def cannonrun():      # two tons of iron on four small wheels, coming down the deck; the bulwark does not stop it
    T = 2.02; roll = lambda t: -14+42*sm(t, .25, 1.25)-9*sm(t, 2.4, 1.3)+2*math.sin(t*5); sea, s = loose_ship(roll); XC = .45; B = Before(s); bite(s, ((XC, -1, 1.15, 1.25),), 8); B.done(); g = empty('gun', (XC, 0, 0), s.root); S.cannon(S.mats(), g, (0, 0, 0), -90); yh = -(S.half(XC)*.93-.95)
    co = Company(s, 'panic', clear=((XC, 0, 1.45), (XC, -2, 1.5), (XC, 2, 1.45), (4.8, .8, 1.7), (3, -.6, 1.3)), keep=lambda x, y: -7.4 < x < 5.2 and not (x > -.9 and y > -2.4)); dc = DeckCam(s, 26, .45); ra = Rain(600, 1., op=.26); ch = Chips(s.root, (XC, -S.half(XC)*.95, S.rail(XC)-.5), (1.0, .15, .5), (-.1, -5.2, 3.4), T, 64, 3, 1.1, spread=(1.8, 1.6, 1.5)); ch2 = Chips(s.root, (XC+.2, -S.half(XC)*.90, S.rail(XC)-.4), (.9, .1, .4), (1.6, 2.2, 3.0), T, 26, 9, .7, spread=(1.2, 1.4, 1.2)); sp = Spray(2600, (XC-3, -5.4, S.rail(0)-1.6), (XC+3, -5.4, S.rail(0)-1.6), (0, 3.4, 7.), T+.12, (1.1, 1.8, 2.), .055, 3, parent=s.root, g=6.5); fill = area((4.6, 2.2, D(4)+3.0), (0, -1.5, D(0)+.5), 3, 260, '#c6dae2'); fill.parent = s.root; li = Lightning([T-.03], power=3); J = []
    for i, (x, y, sd, a, look_) in enumerate(((.5, -1.5, 1, 1.22, 7), (.2, -.2, -1, .86, 4), (.75, 1.1, 1, .52, 2))): J.append((Mate(s, look_, 'scream'), x, y, sd, a, i))
    def yg(t): u = max(0, t-.30); d = 2.9-1.95*u*u*(1 if t < T else 0) if t < T else None; return d
    k0 = 2.9-1.95*(T-.30)**2      # where it is when it strikes
    sc = (2.9-yh)/(1.95*(T-.30)**2)
    def f(t):
        put_ship(s, sea, t, 0, 4*t, 88, roll(t), 2*math.sin(t*1.2)); co.at(t); on = t > T; B.show(on); ch.at(t); ch2.at(t); sp.at(t, S.rail(0)-4.5); li.at(t)
        if t < T: y = 2.9-1.95*sc*max(0, t-.30)**2; z = 0; rx = 1.2*math.sin(t*23)*min(1, max(0, t-.3)); pit = 0
        else: u = t-T; y = yh-3.4*u; z = -.02-(4.9/BIG)*max(0, u-.28)**2*2.2; pit = 62*sm(u, .22, .9)
        g.location = (XC, y, D(XC)+z); g.rotation_euler = (R(pit+(1.5*math.sin(t*23) if t < T else 0)), 0, R(3*math.sin(t*2)))
        for p, x, y, sd, a, i in J:
            u = min(1, max(0, (t-a)/.62)); h = 4*u*(1-u)*.55; q = osc(t, i+3, 6); dn = sm(t, a+.55, .35); X_ = x+sd*1.35*sm(t, a, .62); Y = y+.25*s.voy.slide(t); air = math.sin(math.pi*u); p.root.location = (X_, max(-3.6, Y), G(X_, Y)+h-.02*dn); p.root.rotation_euler = (0, 0, R((90 if sd > 0 else -90)*sm(t, a-.35, .3)+180*(1-sm(t, a-.35, .3)))); p.pose(hl=(-.40, -.24-.25*air, 1.16+.20*air+.05*q), hr=(.40, -.24-.25*air, 1.16+.20*air-.05*q), bob=-.05-.28*dn, lean=(26*air+22*dn, -roll(t)*.5*sd, 5*q), head=(-14, 0, 10*q), fl=(-.20, .10*air, .055+.20*air), fr=(.20, .34*air, .055+.26*air))
        k = ease(t, 0, 3.8); im = math.exp(-max(0, t-T)*3)*(t > T); dc.at(lerp((5.3, .25, D(4)+1.75), (4.4, -.2, D(4)+1.45), k), lerp((.2, 1.15, D(0)+.35), (.35, -2.5, D(0)+.45), sm(t, .35, 1.6)), 25, .8+7*im, t); ra.at(t, dc.c)
    return f
# ---------------------------------------------------------------- she is hit, and she climbs
def heave_wave(X0, amp, w, st):      # one steep hill of water that runs along +y at the hull
    def g(X, Y, Z, F): y = Y-st[0]; h = amp*np.where(y > 0, np.exp(-(y/(w*.55))**2), np.exp(-(y/(w*1.3))**2))*np.exp(-((X-X0)/46.)**4); c = np.exp(-((y-.8)/2.6)**2)*np.exp(-((X-X0)/40.)**4); return Z+h, np.maximum(F, .95*c*min(1, amp/5))
    return g
def pound():      # broadside. the sea comes aboard twice, and the second time it takes part of her away
    T1, T2 = 1.05, 3.05; roll = lambda t: 5*math.sin(t*1.3)-17*bump(t, T1, .55, 1.4)-27*bump(t, T2, .6, 1.8); sea, s = ship(2, STORM); furl(s); noglare(); s.voy = RollVoy(lambda t: roll(t)); st = [-60.]; sea.extra.append(heave_wave(0, 7.0, 13., st)); B = Before(s); L = ((-1.6, -1, 2.0, 1.15), (4.4, -1, 1.2, .8), (-6.2, -1, 1.1, .8)); bite(s, L, 5); B.done(); co = Company(s, 'panic', keep=lambda x, y: not (y < -2.6 and any(abs(x-a) < w for a, _, w, _ in L)))
    hb = S.half(0); H = [Spray(6500, (-13, -hb-.1, .5), (11, -hb-.1, .5), (0, 1.2, 12.5), T1, (2.2, 1.7, 3.2), .25, 2, parent=s.root, g=6.5, over=.28), Spray(9000, (-14, -hb-.1, .8), (12, -hb-.1, .8), (0, .4, 15.5), T2, (2.8, 2.2, 3.8), .30, 6, parent=s.root, g=6.5, over=.32)]; Bu = [Burst(s, (a-5, -hb-.2, 1.2), (a+5, -hb-.2, 1.2), T, u, 2.5, 500, 40+i) for i, (a, T, u) in enumerate(((-6, T1, 13), (4, T1+.05, 12), (-7, T2, 15), (1, T2+.04, 17), (8, T2+.1, 13)))]; ch = Chips(s.root, (-1.2, -hb, S.rail(0)-.4), (3.4, .2, .7), (0, -7.5, 7.5), T2+.05, 90, 4, 1.7, 6.5, (2.6, 2., 2.2)); ra = Rain(900, 5., op=.14); li = Lightning([T2-.02], (-40, 330, 200), power=8); c = camera((0, 0, 10), (0, 1, 10), 30); fill = area((-12, -34, 16), (0, 0, 6), 9, 5200, '#c2d6de')
    def f(t):
        TS = 1.95; st[0] = -7.6-13.5*((T1 if t < TS else T2)-t); amp = .75*(1-sm(t, TS-.5, .5)) if t < TS else 1.15*sm(t, TS, .85); k = amp*math.exp(-max(0, st[0]+7.6)*.10); g0 = heave_wave(0, 7.0*k, 13., st); sea.extra[0] = g0; hit = 1.3*bump(t, T1, .5, 1.2)+2.4*bump(t, T2, .5, 1.5); put_ship(s, sea, t, -1.2*t, hit*1.2, 2, roll(t), 2*math.sin(t), lift=hit*.5, c=(0, 0)); B.show(t > T2+.04); co.at(t); [q.at(t, -1) for q in H]; [q.at(t) for q in Bu]; ch.at(t); li.at(t)
        q = ease(t, 0, 4.6); im = .9*math.exp(-max(0, t-T2)*2.6)*(t > T2)+.5*math.exp(-max(0, t-T1)*3)*(t > T1); fly(c, V3(-27+7*q, -47+5*q, 10.5-1.5*q)+V3(im*math.sin(t*47), 0, im*math.sin(t*53)), lerp((-3, 0, 10.5), (-1, 0, 8.5), q), 27, 1.6*math.sin(t*1.1)+1.5*im*math.sin(t*39)); ra.at(t, c)
    return f
def climbs():      # bow on. up the face, through the crest, and down like a hammer; and she comes up again
    T = 2.72; sea, s = ship(-62, STORM); furl(s); noglare(); hill = [0.]; co = Company(s, 'panic', keep=lambda x, y: x > -8); d = V3(math.cos(R(-62)), math.sin(R(-62)), 0)
    def ridge(X, Y, Z, F): q = X*d.x+Y*d.y-hill[0]; r = X*d.y-Y*d.x; h = 10.5*np.exp(-(q/15.)**2)*np.exp(-(r/85.)**4); c = np.exp(-((q+1.5)/3.4)**2)*np.exp(-(r/75.)**4); return Z+h, np.maximum(F, .85*c)
    sea.extra.append(ridge); H = [Spray(6000, (17, sy*3.2, 1.), (24, 0, 1.6), (3.5, sy*9, 10.5), T, (2.2, 2.2, 3.4), .30, 3+sy, parent=s.root, g=6.5, over=.40) for sy in (-1, 1)]; Bu = [Burst(s, (16, sy*3.8, 2.), (23.5, sy*.4, 2.), T+.02, 13, -7, 500, 50+sy) for sy in (-1, 1)]; H.append(Spray(3000, (19, -2.5, 3.6), (21, 2.5, 4.2), (-7, 0, 5), T+.12, (2., 2., 1.6), .22, 9, parent=s.root, g=6.5)); ra = Rain(900, 5., op=.14); li = Lightning([1.55], (-40, 330, 210), power=8); c = camera((0, 0, 10), (0, 1, 10), 30); fill = area((6, -44, 18), (0, 0, 7), 9, 5200, '#c2d6de')
    def f(t):
        hill[0] = 44-21*t; hh = lambda q: 10.5*math.exp(-((q-hill[0])/15.)**2); L = (hh(16)+hh(0)+hh(-16))/3; pt = -math.degrees(math.atan((hh(17)-hh(-17))/34))*1.12+4*bump(t, T-.1, .35, 1.); put_ship(s, sea, t+4, 0, 0, -62, 6*math.sin(t*1.7), pt, lift=L*.92-1.0*bump(t, T-.05, .35, 1.1), c=(0, 0)); co.at(t); [q.at(t, -1) for q in H]; [q.at(t) for q in Bu]; li.at(t); q = ease(t, 0, 4.4); im = .8*math.exp(-max(0, t-T)*2.8)*(t > T); base = V3(46-6*q, -52+4*q, 0); z = max(3.2, float(sea.h(base.x, base.y, t+4))+10.5*math.exp(-((base.x*d.x+base.y*d.y-hill[0])/15.)**2)*1.08+2.6); fly(c, base+V3(im*math.sin(t*47), 0, z+im*math.sin(t*53)), (0, 0, 10+L*.55), 27, -2*math.sin(t*1.2)); ra.at(t, c)
    return f
# ---------------------------------------------------------------- the wave, slowly
def tower():      # from behind the captain at the rail: it goes up until there is no sky
    sea, s = ship(181, STORM, .4); wet(); furl(s); noglare(); W = Wall(sea, W=420, nu=300); cp = crew(s, 'captain', -11.4, -1.5, 0, 'shock'); L = [(crew(s, n, x, y, 0, 'shock'), x, y, i) for i, (n, x, y) in enumerate((('sailor_ben', -12.55, -1.95, ), ('senior', -10.2, -1.9), ('sailor_joe', -13.6, -1.6), ('sailor_gus', -9.45, -2.7)))]; co = Company(s, 'panic', clear=((-11.4, .8, 3.2), (-11.4, -1.6, 2.4)), keep=lambda x, y: y < -.6 and -20 < x < -9 or x > -7); dc = DeckCam(s, 24, .55); ra = Rain(700, 1.6, op=.22); li = Lightning([.62], (-40, 330, 200), power=5); rim = area((-11.4, 2.6, D(-11)+2.3), (-11.4, -1.5, D(-11)+.8), 2, 120, '#b9d0da'); rim.parent = s.root
    def f(t):
        u = t*.42; put_ship(s, sea, u, -4*u, 0, 181, -6-5*ease(t, 0, 4), 1.); W.H = .92+.26*ease(t, -.5, 3.8); W.at(u*1.5, 66-14*u, .50+.24*sm(t, .8, 3.2)); co.at(u*1.2); li.at(t); bk = sm(t, 1.4, 1.6); b = math.sin(t*1.3)
        cp.place((-11.4, -1.5+.30*bk, D(-11.4)), 0); cp.pose(hl=lerp(V3(-.32, -.10, .64), V3(-.52, -.30, .98), bk), hr=lerp(V3(.32, -.10, .64), V3(.52, -.30, 1.02), bk), bob=-.03-.05*bk+.005*b, lean=(-3-9*bk, 0, 0), head=(-16-14*sm(t, .3, 2.4), 0, 0), fl=(-.18, .02+.14*bk, .055), fr=(.18, -.05, .055))
        for p, x, y, i in L: v = sm(t, .5+.3*i, 1.4); p.place((x, y+.22*v, D(x)), (i-1.5)*-6); p.pose(hl=lerp(V3(-.30, -.10, .66), V3(-.31, -.13, 1.38), v if i % 2 else 0), hr=lerp(V3(.30, -.10, .66), V3(.31, -.13, 1.38), v), bob=-.03-.05*v, lean=(-6*v, 0, 0), head=(-14-15*v, 0, 5*math.sin(t+i)), fl=(-.18, .10*v, .055), fr=(.18, -.04, .055))
        q = ease(t, 0, 4); dc.at(lerp((-11.1, 1.75, D(-11)+.72), (-11.2, 1.25, D(-11)+.62), q), lerp((-11.5, -3.2, D(-11)+1.75), (-11.5, -3.2, D(-11)+3.0), q), 24, .5, t*.6); ra.at(u, dc.c)
    return f
def lip():      # along the wave: the ship under the curl, and the curl closing
    sea, s = ship(182, STORM, .8); furl(s); noglare(); W = Wall(sea, W=360, nu=360, nv=170); co = Company(s, 'panic'); ra = Rain(800, 5., op=.10); c = camera((0, 0, 10), (0, 1, 10), 30); n = 5200; q_ = np.random.RandomState(5).rand(n, 7); dr = Droplets(n, '#e9f3f3', .55, 5)
    def f(t):
        u = t*.40; put_ship(s, sea, u, -3*u, 0, 182, -9-7*ease(t, 0, 4), 2.); W.H = 1.12; W.at(u*2, 47-9*u, min(1., .60+.36*sm(t, .1, 3.9))); co.at(u*1.2)
        i = (q_[:, 0]*359).astype(int); j = ((.40+.16*q_[:, 1])*169).astype(int); b = W.V[i, j]; a = (u*(.5+.4*q_[:, 2])+q_[:, 3]) % 1; v = np.stack([(q_[:, 4]-.5)*5, -5-9*q_[:, 5], 2*q_[:, 6]], 1); P = b+v*a[:, None]*1.7; P[:, 2] -= 4.9*(a*1.7)**2; dr.set(P, (.05+.36*q_[:, 5]**4)*np.sin(math.pi*a), v-np.array([0, 0, 9.8])*(a*1.7)[:, None], .05, 2.2)
        q = ease(t, 0, 4); fly(c, lerp((-88, -20, 6.5), (-76, -17, 7.5), q), lerp((0, 11, 21), (0, 8, 22), q), 23, 1.2*math.sin(t*.6)); ra.at(u, c)
    return f
def hit():      # it lands. the side of her opens
    T = 1.0; TG = 1.9; sea, s = ship(181, STORM); furl(s); noglare(); W = Wall(sea, W=300, seed=8); B = Before(s); gash(s); bite(s, ((-1.0, 1, 1.0, .7), (8.4, 1, 1.5, .85)), 5); B.done(); co = Company(s, 'panic', clear=((GX, 3.6, 2.),)); ra = Rain(700, 4., op=.10); c = camera((0, 0, 10), (0, 1, 10), 30); hb = S.half(2)
    H = [Spray(9000, (-24, -hb+1, 7), (24, -hb+1, 7), (0, 7, 5.5), T, (3.4, 3., 5.5), .42, 2, parent=s.root, g=6.5, over=.7, jit=(1, 2., 3.)), Spray(7000, (-22, 2, 5), (22, 2, 5), (0, 9, 4.), T+.35, (3., 3., 4.), .34, 3, parent=s.root, g=6.5, over=.9, jit=(1, 2, 1.5)), Spray(5000, (GX-2, hb, GZ), (GX+2, hb, GZ), (0, 11, 3.), TG, (3., 2.4, 2.8), .26, 7, parent=s.root, g=6.5, over=.5, jit=(.6, .2, .9))]; ch = Chips(s.root, (GX, hb+.1, GZ+.2), (2.3, .2, 1.4), (0, 9.5, 3.4), TG, 120, 6, 2.0, 6.5, (2.8, 2.2, 2.4)); fill = area((-10, -40, 12), (0, 0, 5), 9, 4800, '#c2d6de'); Bu = [Burst(s, (a-6, -hb+.5, 6), (a+6, -hb+.5, 6), T+.05*i, 9, 9, 600, 60+i, .1) for i, a in enumerate((-13, -3, 7, 16))]
    slow = lambda t: .95*t-.62*(t-T+.15-(1-math.exp(-max(0, t-T+.15)*3))/3)*(t > T-.15) if t > T-.15 else .95*t      # the world catches its breath as it strikes
    TR = [slow(T), slow(TG)]
    for q in H[:2]: q.t += TR[0]-T
    H[2].t += TR[1]-TG; ch.t0 = TR[1]
    for b in Bu: b.t0 += TR[0]-T
    def f(t):
        u = slow(t); hh = sm(u, TR[0], 1.0); roll = -8+27*hh; put_ship(s, sea, u, -4*u, -3.5*hh, 181, roll, 2.5*hh, lift=-2.6*hh); W.H = 1.12-.42*sm(u, TR[0]+.15, 1.6); W.at(u, 37-7*u-2*hh, min(1.04, .72+.34*sm(u, 0, .95))); B.show(t > TG); co.at(u); [q.at(u, -4) for q in H]; [b.at(u) for b in Bu]; ch.at(u); im = 1.0*math.exp(-max(0, t-T)*1.8)*(t > T)+.7*math.exp(-max(0, t-TG)*2.4)*(t > TG); q = ease(t, .2, 4.4); fly(c, V3(-15+4*q+im*math.sin(t*41), -52+10*q, 12-3*q+im*math.sin(t*49)), lerp((-3, 0, 17), (-3, 0, 6.5), sm(t, .4, 2.0)), 25+3*q, 2.4*math.sin(t*.9)+1.6*im*math.sin(t*37)); ra.at(u, c)
    return f
def snap():      # the foremast lets go
    T = .95; ang = lambda t: 4*sm(t, T-.3, .4)+(ANG-4)*min(1, max(0, (t-T)/2.35))**2.3; roll = lambda t: 10+11*sm(t, T, 2.2)+3*math.sin(t*3); sea, s = ship(181, MOUNT, 1.2); wet(); furl(s); dull(.4); noglare(); s.voy = RollVoy(roll); top = fell(s); [tatter(s, (i,), .10, 9) for i in (3, 4, 6, 7)]; litter_deck(s, 24, 5, lambda x, y: x < 7 and x > -3); Company.NOMAST = (2,)
    co = Company(s, 'panic', clear=((2.9, .7, 1.4), (4.2, .2, 1.)), keep=lambda x, y: 2.4 < x < 12.5 and y > -3.4 and not (x > 8.2 and y < 1.)); Company.NOMAST = (); dc = DeckCam(s, 22, .3); ra = Rain(700, 1.4, op=.24); li = Lightning([T-.10], (-40, 330, 160), power=8); ch = Chips(s.root, (FX, 0, ZC()), (.3, .3, .4), (-.8, -1.4, 2.6), T, 60, 4, 1.0, 6.5, (1.8, 1.8, 1.4)); T2 = T+2.10; ch2 = Chips(s.root, (FX, -S.half(FX)*.92, S.rail(FX)), (1.6, .3, .2), (-.6, 1.4, 4.2), T2, 60, 5, 1.2, 6.5, (2., 1.8, 1.4)); sp = Spray(5000, (FX-3, -8, 1), (FX+3, -10, 1), (-1, 2, 10), T2+.15, (2.4, 2.4, 3.), .22, 3, parent=s.root, g=6.5); B = Before(s); bite(s, ((FX, -1, 1.2, .95),), 4); B.done(); fill = area((3.5, 1.5, D(4)+3.4), (10, 0, D(10)+2), 4, 520, '#c6dae2'); fill.parent = s.root; W = Burst(s, (3, 4.6, D(3)+.9), (12, 3.6, D(11)+.9), .2, 9, 4, 1000, 71)
    def f(t):
        put_ship(s, sea, t, -3*t, 0, 181, roll(t), 3*math.sin(t*1.1)); a = ang(t)+2.2*math.exp(-max(0, t-T-2.35)*4)*math.sin(max(0, t-T-2.35)*17)*(-1); top.rotation_euler = (R(a), R(4*sm(t, T, 2.)), R(-7*sm(t, T, 2.))); co.at(t); ch.at(t); ch2.at(t); sp.at(t, -1); W.at(t, dc.c); B.show(t > T2); li.at(t); im = math.exp(-max(0, t-T2)*2.6)*(t > T2)+.5*math.exp(-max(0, t-T)*4)*(t > T); k = ease(t, 0, 4.4); dc.at(lerp((2.4, 1.05, D(2)+1.35), (1.7, 1.25, D(2)+1.45), k), lerp((10.5, -.3, D(10)+6.4), (10.6, -2.4, D(10)+1.8), sm(t, 1.2, 1.9)), 20, .9+5*im, t); ra.at(t, dc.c)
    return f
# ---------------------------------------------------------------- what is left
def drone():      # straight down, then out: a broken ship turning slowly in the ring the storm has left her
    Company.NOMAST = (0, 1, 2); storm_sky(.72, '#8fa3a3'); sea = Sea([(74, 80, 1.5), (40, 36, .6), (100, 19, .28), (15, 11, .15), (130, 6.2, .08)], (0, 0), 'storm'); s = Evergreen(sea, (0, 0), 180); helm_station(s); furl(s); s.voy = Free(.3); wet(.7); noglare(); top = wreck(s, deck=False); litter_deck(s, 120, 6); L = []; r = random.Random(12); st = [0.]; Company.NOMAST = ()
    cp = crew(s, 'captain', -11.45, -.12, 0, 'calm'); L.append((cp, -11.45, -.12, 6, 1, 0))
    for i in range(120):
        x = r.uniform(-20.5, 18); w = S.half(x)*.86-.55; y = r.uniform(-w, w)
        if w < .4 or -9.3 < x < -7.2 or 12.7 < x < 14.4 or hatch(x, y) > .05 or any(math.hypot(x-a[1], (y-a[2])*1.4) < .95 for a in L) or min(abs(x-g) for g in (-5.6, 2.4, 6.2)) < .5 and abs(y) > 1.7 or math.hypot(x+10.9, y) < .7: continue
        L.append((Mate(s, i % 10, 'worry'), x, y, r.uniform(0, 360), r.choice((-1, 1)), i+3))
    print('lying', len(L)); fl_ = [(ink(box((r.uniform(1., 4.2), r.uniform(.2, .45), .12), (0, 0, 0), (mat('graw', '#dcae6c'), mat('gplank', '#8a5230'))[i % 2], .02), .03), r.uniform(0, 6.28), r.uniform(14, 44), r.uniform(0, 6.3)) for i in range(46)]
    fl_ += [(o, r.uniform(0, 6.28), r.uniform(17, 36), 0) for o in [ink(lathe([(.02, -.6), (.4, -.6), (.5, 0), (.4, .6), (.02, .6)], S.mats()['spar'], 16), .02) for _ in range(6)]]
    def ring(X, Y, Z, F): d = np.hypot(X, Y); a = np.arctan2(Y, X); t = st[0]; e = np.exp(-((d-31-3*np.sin(a*3-t*.3))/5.)**2)*.62+np.exp(-((d-47-4*np.sin(a*2+t*.2))/4.)**2)*.42+.45*np.exp(-((d-20-2*np.sin(a*4-t*.5))/4)**2); arm = .5+.5*np.sin(a*3+d*.22+t*1.1); return Z-1.5*np.exp(-(d/26)**2), np.maximum(F, e*(.45+.55*arm))
    sea.extra.append(ring); ra = Rain(1100, 9., (3, -1), op=.12); c = camera((0, 0, 50), (0, 0, 0), 30); fill = area((20, -30, 50), (0, 0, 4), 22, 26000, '#c6d6dc'); fill.visible_glossy = False
    def f(t):
        st[0] = t; yaw = 176+5.5*t; put_ship(s, sea, t, 0, 0, yaw, 7+1.4*math.sin(t*.9), 2.4+.8*math.sin(t*.7), wind=.7, lift=-.7); sea.at(t, (0, 0)); top.rotation_euler[0] = R(ANG+1.2*math.sin(t*.9))
        for p, x, y, yw, sd, i in L: lying(p, x, y, yw, sd); p.pose(hl=(-.24, -.26-.05*(i % 3), .74+.10*(i % 2)), hr=(.24, -.18, .60+.12*(i % 3)), lean=(6+5*(i % 3), 0, 0), head=(6, 0, 0), fl=(-.10, -.16*(i % 3), .10), fr=(.12, .06, .06))
        act(cp, 0, [(0, 'calm')], shut=1.)
        for o, a, d, w in fl_: b = a+t*(.12*30/d); x, y = d*math.cos(b), d*math.sin(b); o.location = (x, y, float(sea.h(x, y, t))-1.5*math.exp(-(d/26)**2)+.1); o.rotation_euler = (R(6*math.sin(t+a)), R(5*math.sin(t*1.2+w)), w+b)
        q = ease(t, 0, 6.8); h = 27+44*q; az = R(-90+24*q); off = 3+22*q; H = s.w((-6*(1-q), 0, 4)); fly(c, (H.x*.9+off*math.cos(az), H.y+off*math.sin(az), h), (H.x, H.y, 3), 26, 0); ra.at(t, c)
    return f
if __name__ == '__main__':
    import time; what, out_ = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (960, 540, 4, 4))]; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); run(shot, out_, range(a, b, st), w, h, spp, th)
