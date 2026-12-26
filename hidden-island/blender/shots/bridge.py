"""The links of the story: awake | the hole | the boat goes down | a boot that fits | no ship | the lantern that was lost. usage: as landing.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import *; from isl.gash import *; import wave as WV
def wake():      # grey light. one eye, then the other
    A, sea, h, s, co = deckset(-60, 0, 'alert', (), lambda x, y: False, fog=48, power=1.2, top='#93adb6', cloud=.8, cool='#a3bac1'); cp = crew(s, 'captain', -11, 0, 0, 'stern'); L = []; cm = WV.Compass(s, -11.98, -.72, .15, .13); cm.g.rotation_euler = (R(30), R(-7), R(-30)); cm.g.location.z += .05; cm.crack(9)
    for i, (nm, x, y, w, sd) in enumerate((('sailor_ben', -12.9, .75, 14, -1), ('sailor_joe', -9.8, 1.15, -12, 1), ('senior', -11.5, 1.75, 6, 1), ('sailor_eli', -13.6, 2.2, -8, 1), ('sailor_gus', -10.2, 2.7, 10, -1), ('sailor_mack', -12.4, 3.0, -5, -1))): L.append((crew(s, nm, x, y, 0, 'calm'), x, y, w, sd, i))
    for i in range(14): r = random.Random(i); m = Mate(s, i % 10, 'worry'); L.append((m, -19+i*.70, r.uniform(1.6, 3.8), r.uniform(-25, 25), r.choice((-1, 1)), i+6))
    dc = DeckCam(s, 30, .8); key = area((-9.4, -2.6, D(-10)+2.2), (-11.2, 0, D(-11)+.2), 1.4, 60, '#ffcf96'); fill = area((-13, -2.4, D(-13)+2.), (-11.2, 0, D(-11)+.2), 2.4, 70, '#a9c6d6'); [setattr(o, 'parent', s.root) for o in (key, fill)]
    def f(t):
        s.sail(t, 0, -60+1.2*t, 90, .15, .3); sea.at(t, (0, 0)); b = math.sin(t*1.7); u = sm(t, 2.3, 1.3); k = cp.scale
        cp.root.location = (-11.45, -.12, D(-11.45)+.17*k+.02*u); cp.root.rotation_euler = (Matrix.Rotation(R(6), 3, 'Z')@Matrix.Rotation(R(84-21*u), 3, 'Y')).to_euler(); cp.pose(hl=lerp(V3(-.10, -.52, .92), V3(-.16, -.42, 1.02), u), hr=lerp(V3(.22, -.30, .72), V3(.34, -.22, .62), u), bob=.004*b, lean=(9-4*u+1.2*b, 0, 0), head=(6-10*u, -14*u, 8*sm(t, 3.4, .5)), fl=(-.08, -.26, .16), fr=(.12, .05, .06))
        o = .25*sm(t, .55, .3)*(1-sm(t, .95, .2))+.55*sm(t, 1.25, .35)*(1-sm(t, 1.75, .12))+sm(t, 1.95, .25); act(cp, t, [(0, 'calm'), (1.2, 'worry'), (3.0, 'shock')], look=((0, (0, -.6)), (2.0, (.4, .1)), (2.8, (-.5, -.4))), blink=(3.3,), shut=1-min(1, o))
        for p, x, y, yw, sd, i in L:
            v = sm(t, 1.9+.27*(i % 7), 1.0); WV.lying(p, x, y, yw, sd); q = math.sin(t*1.5+i); p.root.rotation_euler = (Matrix.Rotation(R(yw), 3, 'Z')@Matrix.Rotation(R((84-26*v*(i % 3 != 1))*sd), 3, 'Y')).to_euler(); p.pose(hl=(-.24, -.26-.05*(i % 3), .74+.10*(i % 2)+.2*v), hr=(.24, -.18, .60+.12*(i % 3)), lean=(6+5*(i % 3)+q, 0, 0), head=(6-10*v, 0, 10*v*q), fl=(-.10, -.16*(i % 3), .10), fr=(.12, .06, .06))
            if i < 6: act(p, 0, [(0, 'worry')], shut=1-sm(t, 2.1+.25*i, .3))
        cm.card.rotation_euler[2] = R(300+70*t+20*math.sin(t*2)); q = ease(t, 0, 4.6); dc.at(lerp((-11.52, -1.70, D(-11)+.42), (-11.55, -2.05, D(-11)+.62), q), lerp((-11.18, .4, D(-11)+.20), (-11.25, .4, D(-11)+.34), q), 29, .2, t); focus(dc.c, s.w((-11.1, -.2, D(-11)+.3)), 3.2)
    return f
SHIP = (34, 212, 97)
def hole():      # from the faces at the rail, down, to what they are looking at
    A, sea, h, sh, E = coast(SHIP); E.co = Company(E, 'calm', clear=((GX, 3.4, 3.2),), keep=lambda x, y: abs(x-GX) > 3.2); gash(E); yb = S.half(GX)-.80; C = [(crew(E, nm, GX+dx, yb, 180, ex), dx, i) for i, (nm, dx, ex) in enumerate((('captain', .1, 'stern'), ('sailor_ben', -.75, 'worry'), ('senior', .95, 'worry'), ('sailor_joe', -1.6, 'worry'), ('sailor_gus', 1.8, 'worry'), ('sailor_mack', 2.6, 'worry'), ('sailor_eli', -2.4, 'worry')))]; c = camera((0, 0, 3), (0, 1, 3), 30); E.sail(0, *SHIP, .2, .3); w0 = E.w((GX, 0, 0)); d = (E.w((GX, 1, 0))-w0).normalized(); X = Vector((d.y, -d.x, 0)); hb = S.half(GX)*BIG; fill = area(w0+d*(hb+13)+X*6+V3(0, 0, 8), w0+d*hb+V3(0, 0, 4), 6, 2600, '#ffe2bd'); chip = [ink(box((r.uniform(.5, 1.5), .24, .07), (0, 0, 0), mat('graw', '#dcae6c'), .01), .012) for r in [random.Random(3)] for _ in range(7)]
    def f(t):
        world(t, sea, h, E, (24, 214))
        for p, dx, i in C: g = osc(t, i, 1.4); p.place((GX+dx, yb, D(GX)+.26), 180); p.pose(hl=(-.24, -.36, .86), hr=(.24, -.36, .86) if i != 1 else mixv((.24, -.36, .86), (.20, -.62, .92), sm(t, .5, .4)), bob=-.02+.01*g, lean=(20+2*g, 0, 2*g), head=(20+3*g, 0, 5*osc(t, i+2, .9))); act(p, t, [(0, 'worry'), (.25+.1*i, 'shock')], look=((0, (0, -.6)),), blink=(.9+.23*i, 2.4))
        for i, o in enumerate(chip): p = w0+d*(hb+1.4+1.1*(i % 4)+.1*t)+X*((i-3)*1.5+.2*math.sin(t+i)); o.location = (p.x, p.y, .06+bay(sea, p.x, p.y, t)); o.rotation_euler = (R(5*math.sin(t*1.7+i)), R(4*math.sin(t*1.3+i*2)), i*1.3+.1*t)
        k = ease(t, 1.0, 3.3); z1 = (D(GX)+.6)*BIG; fly(c, w0+d*(hb+lerp((6.6, 0, 0), (15.0, 0, 0), k).x)+X*(1.5-5.5*k)+V3(0, 0, lerp((z1-.3, 0, 0), (2.4, 0, 0), k).x), w0+d*hb+X*(.2-.4*k)+V3(0, 0, lerp((z1+.25, 0, 0), (3.1, 0, 0), k).x), 29, .4*math.sin(t*.8)); focus(c, w0+d*hb+V3(0, 0, 4), 5.6)
    return f
def lower():      # there is wood on that island. the small boat goes down the side of the big ship
    A, sea, h, sh, E = coast(SHIP); E.co = Company(E, 'alert'); gash(E); L = Longboat(sea); E.sail(0, *SHIP, .2, .3); bx = -6.6; w0 = E.w((bx, 0, 0)); d = (E.w((bx, 1, 0))-w0).normalized(); X = Vector((d.y, -d.x, 0)); hb = S.half(bx)*BIG; B = w0+d*(hb+2.0); pos = lambda t: (B.x, B.y); cp = aboard(cast('captain'), L, 2.95, 0, .02, 90); be = aboard(cast('sailor_ben'), L, 2.0, .30, 0, 90); sn = aboard(cast('senior'), L, -3.0, 0, 0, 90); T = 3.5; rm = mat('fallrope', '#8a6a42', .3, .9, scale=30); od = mat('davit', '#6b4426', .4, .6, scale=4, rnd=.2); ax = mat('axeh', '#a8713f', .3, .6); ir = mat('axei', '#9aa0a6', .2, .3, .7); fill = area(B+d*9+X*6+V3(0, 0, 7), B+V3(0, 0, 3), 5, 1500, '#ffe2bd'); fz = (D(bx)+.8)*BIG+2.6
    ropes = []; [ink(tube([w0+d*(hb-1.2)+X*x+V3(0, 0, fz-2.6), w0+d*(hb-.6)+X*x+V3(0, 0, fz-.3), w0+d*(hb+2.0)+X*x+V3(0, 0, fz)], .13, od, 9), .014) for x in (-3.4, 3.4)]
    for sd in (-1, 1): ropes += [(tube([(0, 0, 0), (0, 0, 1)], .030, rm, 6), sd, k) for k in (-.10, .10)]
    for x, y in ((.6, .16), (-.7, -.15)): q = empty('axe', (x, y, .10), L.root); q.rotation_euler = (0, 0, R(20)); tube([(-.5, 0, 0), (.45, 0, 0)], .022, ax, 7, q); ink(box((.10, .30, .035), (.42, .10, 0), ir, .008, parent=q), .006)
    n = 360; q_ = np.random.RandomState(5).rand(n, 6); dr = Droplets(n, '#eef8f8', .3, 5); c = camera((0, 0, 3), (0, 1, 3), 30)
    def f(t):
        world(t, sea, h, E, (24, 214)); z = 5.4*(1-min(1, (max(0, t+.6))/(T+.6)))**1.0; dn = t-T; bob_ = -.16*math.exp(-max(0, dn)*1.6)*math.sin(max(0, dn)*5) if dn > 0 else 0; sw = (1.6*math.sin(t*1.9)*(z > 0)*min(1, z)); L.at(t, pos, SHIP[2], pitch=1.4*math.sin(t*1.3)*min(1, z), roll=sw, lift=z+bob_, row=0)
        if z > .25: L.pos = None
        sea.at(t, (24, 214)); g = osc(t, 1, 1.7); cp.pose(hl=(-.27, -.12, .64), hr=(.33, -.24, .92+.01*g), fl=(-.13, .10, .055), fr=(.13, -.16, .12), bob=-.03+.03*bob_, lean=(3, 0, -8), head=(-2, 0, 20*sm(t, 1.2, .8)-14*sm(t, 3., .7))); act(cp, t, [(0, 'stern')], look=((0, (.4, .2)), (3., (0, .1))), blink=(.9, 2.7)); seated(be, 2.0, .36, .30, 90, lean=(8, 0, 0), head=(6, 0, 30*osc(t, 3, .8))); act(be, t, [(0, 'worry')], look=((0, (.3, -.4)),), blink=(1.4,)); seated(sn, -3.0, 0, .30, 90, hr=(.10, .30, .82), head=(-3, 0, 8*g)); act(sn, t, [(0, 'stern')], blink=(2.,)); bpy.context.view_layer.update()
        for o, sd, k in ropes: a = L.w((sd*3.2, k, .55)); b = w0+d*(hb+2.0)+X*(-sd*3.4)+V3(0, 0, fz); a2 = L.w((-sd*3.2, k, .55)); a = min((a, a2), key=lambda p: (p-b).length); v = b-a; o.location = a; o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); o.scale = (1, 1, v.length)
        u = np.maximum(0, dn-.12*q_[:, 0]); sd = np.where(q_[:, 1] < .5, -1, 1); x = (q_[:, 2]-.5)*7; Pn = np.array([(B+X*a+d*(b*1.05))[:] for a, b in zip(x, sd)]); vv = np.outer(sd*(.8+2.2*q_[:, 3]), np.array(d))+np.stack([0*x, 0*x, 1.2+2.6*q_[:, 4]], 1); P = Pn+vv*u[:, None]; P[:, 2] += .1-4.9*u**2; dr.set(P, (.012+.04*q_[:, 5]**3)*(u > 0)*(P[:, 2] > -.1), vv+np.array([0, 0, -9.8])*u[:, None], .05, 1.8)
        k = ease(t, 0, 4.6); fly(c, B+d*(12.5-1.2*k)+X*(5.2-1.5*k)+V3(0, 0, 3.2-1.3*k), B+X*(2.6-.6*k)-d*.6+V3(0, 0, 4.1-1.9*k), 28, .5*math.sin(t*.7)); focus(c, L.w((2, 0, 1)), 5.6)
    return f
def prints():      # behind the sign: boots went this way, long ago. the captain's boot lies in them as in its own box
    A, sea, h, sh, E = coast(el=17, power=5.2); a0, b0 = 8.7, 3.1; path = lambda d: (a0+d*.96, b0+.10*d+.05*math.sin(d*1.4)); co = Sand(sh, 0, 14, -3, 9, .05, hole=(a0-1.1, a0+4.5, b0-1.7, b0+2.7)); fi = Sand(sh, a0-1.6, a0+5, b0-2.2, b0+3.2, .019, .055); litter(sh, 3, 13, -2, 8, 120, keep=lambda a, b: a0-.6 < a < a0+4.2 and abs(b-b0-.2) < 1.); cp = cast('captain'); g = gait_to(cp, sh, path, -.7, 3.0, 2.25, extra=.02); gh = Gait(cp, sh, path, lambda t: t*1.0-2, g.st/cp.scale, g.ph); old = [(-9, *p[1:7], .105, p[8]) for p in gh.prints(0, 9, 1.34, .105)]; co.prints(old); fi.prints(old); c = camera((0, 0, 3), (0, 1, 3), 34); lo = area(sh.w(a0+1.4, b0-2.6, sh.g(a0+1, b0)+.62), sh.w(a0+1.4, b0, sh.g(a0+1, b0)), .5, 0, '#ffd19a'); fill = area(sh.w(a0-1.5, b0+2.2, 3.2), sh.w(a0+1.8, b0, 1.4), 1.8, 22, '#cfe3e8')
    def f(t):
        world(t, sea, h, E, (-56, 316)); co.at(t); fi.at(t); dn = sm(t, .6, .5); st = sm(t, 3.0, .5); tn = sm(t, 3.55, .6); g.at(t, lean=7*dn-3*tn, head=(20*dn-24*tn, 0, 62*tn)); act(cp, t, [(0, 'stern'), (3.1, 'shock')], look=((0, (0, -.5)), (3.5, (.4, .1))), blink=(1.1, 3.35))
        k = ease(t, .2, 3.4); u = ease(t, 2.9, 4.2); z = sh.g(a0+1, b0); fly(c, lerp(sh.w(a0+.75, b0+1.25, z+1.25), sh.w(a0+.35, b0+1.9, z+1.30), k), lerp(sh.w(a0+1.75, b0+.05, z+.0), sh.w(a0+2.3, b0+.2, z+.22), k)+V3(0, 0, .72*u), 30, .3*math.sin(t*.8)); focus(c, lerp(sh.w(a0+.8, b0, z), sh.w(a0+2.2, b0, z+.7), k), 3.2)
    return f
def gone():      # they came back for the ship. there is a bay, and there is nothing in it
    A, sea, h, sh, E = coast(el=24, power=2.6, key='#dfe4e2', warm='#c4cbc8', cool='#8fa3a8', top='#7d929c', strength=.85, soft=5, cloud=.8, dist=300); sa = Sand(sh, -5, 13, -9, 9, .055); litter(sh, 1.2, 9, -6, 6, 190); C = crew7(); X = (0., -.95, .95, -1.85, 1.9, -2.8, 2.85); Y = (2.6, 2.2, 2.9, 2.7, 2.3, 3.2, 3.1); c = camera((0, 0, 3), (0, 1, 3), 30); W = []; aim_ = Vector((66, 268, 0)); f0 = (aim_-sh.w(3, 0)); f0.z = 0; f0.normalize(); r0 = Vector((f0.y, -f0.x, 0)); base = sh.w(6.2, 0); fill = area(base-f0*3+V3(0, 0, 4), base+f0*4+V3(0, 0, 1), 3, 160, '#dce6e8')
    ab = lambda p: ((p-sh.e).dot(sh.u), (p-sh.e).dot(sh.v))
    for i, (p, x, y) in enumerate(zip(C, X, Y)):
        s_ = base+f0*(y-1.4)+r0*x; e_ = base+f0*y+r0*x; (a1, b1), (a2, b2) = ab(s_), ab(e_); L_ = math.hypot(a2-a1, b2-b1); W.append((p, gait_to(p, sh, (lambda a1, b1, a2, b2, L_: lambda d: (a1+(a2-a1)*d/L_, b1+(b2-b1)*d/L_))(a1, b1, a2, b2, L_), -.8+.1*(i % 3), 1.2+.15*(i % 4), L_, extra=.045), i))
    def f(t):
        world(t, sea, h, E, (-20, 300)); sa.at(t); pt = swing(t, 1.0, .5)
        for p, g, i in W:
            b_ = math.sin(t*3.2+i*1.3); tn = sm(t, 2.7, .7) if i == 0 else sm(t, 2.9+.1*i, .6)*(i in (2, 3)); k = dict(tired=.5, look=9*math.sin(t*.9+i*2)*(1-tn)); k['head'] = (-3+2*b_*.4, 0, (-1 if i != 3 else 1)*66*tn+7*math.sin(t*.9+i*2)*(1-tn))
            if i == 1: k.update(hl=mixv((-.31, -.05, .66), (-.62, -.30, 1.30+.01*b_), pt))
            if i == 2: k.update(hr=mixv((.31, -.05, .66), (.31, .02, 1.40), sm(t, 1.7, .6)), hl=mixv((-.31, -.05, .66), (-.31, .02, 1.40), sm(t, 1.7, .6)))
            g.at(t, lean=2-4*sm(t, 1.2, .6), **k)
            if i < 4: act(p, t, [(0, 'strain'), (1.0+.15*i, 'shock')], look=((0, (0, .1)), (2.8, (-.4, 0))), blink=(.8+.2*i, 2.7))
        q = ease(t, -.3, 5); z = sh.g(4, 0); fly(c, base-f0*(2.6-.9*q)+r0*.5+V3(0, 0, z+1.75+.35*q), base+f0*12+r0*.2+V3(0, 0, z+1.05), 28, .3*math.sin(t*.7)); focus(c, base+f0*3+V3(0, 0, 1.2), 5.6)
    return f
def lamp(x, y, z):      # the captain's own lantern, on a hook of branch
    e0 = empty('lampx', (x, y, z)); e0.scale = [1.4]*3; lathe([(.001, 0), (.075, .005), (.075, .03), (.055, .035), (.055, .16), (.075, .165), (.03, .22), (.001, .225)], mat('lampm', '#3a3028', .3, .5, .5), 20, e0).visible_shadow = False
    m, t_ = newmat(f'lampg{len(MATS)}'); e = t_.node('ShaderNodeEmission'); e.inputs[0].default_value = hx('#ffb347'); e.inputs[1].default_value = 7; o = t_.node('ShaderNodeOutputMaterial'); t_.l.new(e.outputs[0], o.inputs[0]); gl = lathe([(.001, .04), (.060, .045), (.066, .10), (.060, .155), (.001, .158)], m, 20, e0); gl.visible_shadow = False; tube([(0, 0, .22), (.05, 0, .30), (0, 0, .36), (-.05, 0, .30), (0, 0, .22)], .006, mat('lampm', '#3a3028'), 5, e0); L = link(bpy.data.objects.new('lampl', bpy.data.lights.new('lampl', 'POINT')), e0); L.location = (0, -.02, .10); L.data.color = hx('#ffa84f')[:3]; L.data.shadow_soft_size = .10; L.data.energy = 0; return e0, e.inputs[1], L
def lights():      # the river took this lantern. it hangs here, lit; and then another, further in
    night(1.25); tr = Trail(.7, .12, 2.2, 4); floor(tr, -14, 14, -9, 30); woods(tr, -2, 28, 9, clear=lambda x, y: (y < 1.2 and abs(x) < 3.2)); c = camera((0, -6, 1.6), (0, 0, 1.4), 30); bk = MATS.get('jvine') or mat('lbr', '#4a3a28', .4, .8); br = mat('lbr', '#4a3a28', .45, .9, scale=5, rnd=.3); LP = []; z0 = tr.z(.85, .6)
    for i, (dx, y, hz) in enumerate(((.62, -.75, 1.72), (-1.0, 4.0, 1.9), (1.05, 7.4, 2.0), (-.85, 11.2, 2.1), (.9, 15.2, 2.3), (-.6, 19.5, 2.5))):
        x = float(tr.mid(y))+dx if i else dx; z = tr.z(x, y)+hz; sd = 1 if dx > 0 else -1; ink(tube([(x+sd*2.6, y+.3, z+1.0), (x+sd*1.4, y+.15, z+.74), (x+sd*.5, y+.05, z+.50), (x, y, z+.38), (x-sd*.10, y, z+.46)], [.11, .08, .05, .03, .015], br, 9), .010); LP.append((*lamp(x, y, z), i, (x, y, z)))
    P = crew7(); X = (-.12, -1.05, 1.75, -1.85, 2.65, -2.7, -3.4); Y = (-.95, -.6, -.4, -.9, -1.0, -.5, -1.2); G = []; rim = area((0, 6, 6), (0, -1, 1), 3, 170, '#7ea6de'); fill = area((-2, -6, 3), (0, -1, 1), 3, 40, '#8fb0d8')
    for i, (p, x, y) in enumerate(zip(P, X, Y)): G.append(gait_to(p, tr, (lambda x, y: lambda d: (-(y-1.5+d), x))(x, y), -.9+.1*(i % 3), 1.1+.16*(i % 4), 1.5, extra=.02))
    r = random.Random(8); E = [(Watcher((sx*r.uniform(2.6, 4.4), 3+2.1*i, r.uniform(1.6, 4.0)), 0, r.uniform(.9, 1.2), 1.6, 60+i, arms=False), 3.3+.16*i) for i, sx in enumerate((-1, 1, -1, 1, -1, 1, -1))]
    def f(t):
        rc = sm(t, 1.35, .8)
        for i, (p, g) in enumerate(zip(P, G)): b_ = math.sin(t*1.7+i*1.3); g.at(t, look=(-8 if i != 0 else 0)+6*b_, lean=2, **(dict(hr=mixv((.31, -.05, .66), (.46, -.30, 1.22+.01*b_), rc)) if i == 0 else {}))
        for e0, em, L, i, (x, y, z) in LP: a = -1 if i == 0 else 2.2+.36*(i-1); k = sm(t, a, .22); fl = .9+.07*math.sin(t*11+i*2)+.04*math.sin(t*17+i); em.default_value = .02+(8 if i else 7)*k*fl; L.data.energy = (110 if i == 0 else 260)*k*fl; e0.rotation_euler = (R(4*math.sin(t*1.4+i)), R(5*math.sin(t*1.1+i*2)), 0)
        [w.at(t, sm(t, a, .15), (0, 0)) for w, a in E]; q = ease(t, -.3, 5); fly(c, (-.25+.35*q, -5.4+.75*q, 2.25), (.25-.10*q, 3, 1.62+.1*q), 27, .25*math.sin(t*.8)); focus(c, (.6, lerp(V3(.4, 0, 0), V3(3.5, 0, 0), ease(t, 1.8, 2.8)).x, 1.6), 4.)
    return f
if __name__ == '__main__':
    what, out = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (720, 1280, 6, 2))]; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); film(shot, out, range(a, b, st), w, h, spp, th)
