"""The prints: every face | the captain's order | off the sand, into the green | something wades past | on the track | where it ends | left, right. usage: as landing.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from journey import *; from isl.shore import sandmat
class Bed:      # the forest path seen by the sand sheet: same ground, other co-ordinates
    e = V3(0, 0, 0); u = V3(0, -1, 0); v = V3(1, 0, 0)
    def __init__(s, tr): s.t = tr
    def z(s, X, Y): return s.t.h(X, Y)
    def soft(s, A, B): return 0*A
def mudmat():
    m, t = newmat('mud'); p = t.node('ShaderNodeNewGeometry').outputs['Position']; b = t.node('ShaderNodeBsdfPrincipled'); q = t.math('ADD', t.math('MULTIPLY', t.noise(p, 1.6, 5, .6), .7), t.math('MULTIPLY', t.noise(p, 22, 4, .6), .3)); t.set(b.inputs['Base Color'], t.ramp(q, [(.32, hx('#2a1d12')), (.48, hx('#4d391f')), (.60, hx('#5c4c26')), (.74, hx('#6b5a30'))])); b.inputs['Roughness'].default_value = .42; u = t.node('ShaderNodeBump'); u.inputs['Strength'].default_value = .45; u.inputs['Distance'].default_value = .02; t.set(u.inputs['Height'], t.noise(p, 34, 4, .6)); t.l.new(u.outputs[0], b.inputs['Normal']); x = t.node('ShaderNodeSeparateXYZ'); t.l.new(p, x.inputs[0]); w = t.math('ADD', t.math('ABSOLUTE', x.outputs[0]), t.math('MULTIPLY', t.math('SUBTRACT', t.noise(p, 2.4, 4, .6), .5), .9)); mx = t.node('ShaderNodeMixShader'); tr_ = t.node('ShaderNodeBsdfTransparent'); t.set(mx.inputs[0], t.step(w, .82, 1.12)); t.l.new(b.outputs[0], mx.inputs[1]); t.l.new(tr_.outputs[0], mx.inputs[2]); finish(t, mx.outputs[0]); return m      # the mud runs out into the forest floor, no edge
def giants(tr, s0, n, off=.0, step=.62, deep=.075, bank=None):      # the bare foot from the beach, one after another along the path: (when, a, b, heading, side, size, depth, kind)
    P = []
    for i in range(n): a = s0+i*step; b = float(tr.mid(-a))+off; b2 = float(tr.mid(-a-.2))+off; da, db = .2, b2-b; L = math.hypot(da, db); da /= L; db /= L; sd = 1 if i % 2 else -1; P.append((-9, a+db*sd*.14, b-da*sd*.14, da, db, sd, 1.75, deep, BARE))
    return P
def path_bed(tr, a0, a1, P, w=1.35, fine=.022, seed=2):
    fl = bpy.data.objects['jfloor'].data; V = np.empty(len(fl.vertices)*3, np.float32); fl.vertices.foreach_get('co', V); V = V.reshape(-1, 3); a_ = -V[:, 1]; V[:, 2] -= .13*smooth(-np.abs(V[:, 0]), -(w-.10), -(w-.40))*smooth(a_, a0, a0+.5)*smooth(-a_, -a1, -a1+.5); fl.vertices.foreach_set('co', V.ravel()); fl.update()      # the floor steps down where the mud lies
    bd = Bed(tr); sa = Sand(bd, a0, a1, -w, w, .06, .012, None, (a0+.3, a1-.3, -.75, .75, fine)); sa.o.data.materials[0] = mudmat(); sa.prints(P); sa.at(0.); r = random.Random(seed); lf = [mat('fleaf'+c, c, .4, .7, scale=9, rnd=.3) for c in ('#6b7a2c', '#8a6a2a', '#4c5e22')]
    for i in range(int((a1-a0)*16)):
        a, b = r.uniform(a0, a1), r.uniform(-w, w)
        if any(math.hypot(a-q[1], b-q[2]) < .30 for q in P) : continue
        k = r.uniform(.06, .14); y = r.uniform(0, 6.3); z = tr.g(a, b)+.075; mesh('leaf', [(b+k*u*math.cos(y)-k*v*.4*math.sin(y), -a+k*u*math.sin(y)+k*v*.4*math.cos(y), z+.012*abs(v)+.01*abs(u)) for u, v in ((-1, 0), (0, -1), (1, 0), (0, 1))], [(0, 1, 2, 3)], lf[i % 3])
    return sa
def gait_on(p, tr, d0, v, off=0., st=.52, ph=0., stop=None):
    path = lambda d: (d, float(tr.mid(-d))+off)
    return Gait(p, tr, path, (lambda t: d0+v*t) if stop is None else (lambda t: d0+v*(t if t < stop else stop+.25*(1-math.exp(-(t-stop)/.25)))), st, ph, .05)
# ---------------------------------------------------------------- on the sand
def gasp():      # what the print sees: seven faces against the sky, and nobody breathing
    A, sea, h, sh, E = coast((66, 268, 170)); M = []; fi = Sand(sh, -2, 11, -6, 6, .06, fine=(4.2, 6.6, -1.8, 1.8, .018)); litter(sh, 1.2, 9, -5, 5, 160, keep=lambda a, b: abs(a-5.35) < .6 and abs(b) < 1.4)
    for i in range(-3, 9): s = i*.62; a = 5.35+.10*s; b = 1.0-.93*s; sd = 1 if i % 2 else -1; da, db = .107, -.994; M.append((-9, a+db*sd*.13, b-da*sd*.13, da, db, sd, 1.75, .085, BARE))
    fi.prints(M); P = crew7(); Q = [(4.15, 0, 0, .55), (4.35, -.75, 14, .35), (4.0, .80, -14, .75), (3.75, -1.45, 22, .9), (3.8, 1.5, -22, .65), (3.15, -.45, 4, 1.05), (3.2, .55, -6, 1.2)]; c = camera((0, 0, 3), (0, 1, 3), 26); y0 = sh.yaw(1, 0); fill = area(sh.w(6.8, .8, 2.3), sh.w(4.2, 0, 1.3), 2.0, 170, '#ffe6c8')
    def f(t):
        world(t, sea, h, E, (-56, 316)); fi.at(0.)
        for i, (p, (a, b, tw, a0)) in enumerate(zip(P, Q)):
            u = swing(t, a0, .30); g = osc(t, i, 1.6); k = sm(t, 1.75+.06*i, .4); hd = (24, 3) if i % 3 != 1 else (20, 5); p.place(sh.w(a-.16*u, b, sh.g(a, b)+.05), y0+tw); up = i in (1, 4, 6); p.pose(hl=mixv((-.30, -.06, .64), (-.20, -.28, 1.18) if up else (-.40, -.14, .84), u), hr=mixv((.30, -.06, .64), (.12, -.29, 1.30) if up else (.40, -.14, .84), u), bob=-.02+.03*u*math.exp(-max(0, t-a0)*2)+.006*g, lean=(13-15*u+1.5*g, 0, 2*g), head=(20-6*u-10*k, 0, (12*(-1)**i)*k+3*g), fl=(-.13, .04+.12*u, .055), fr=(.13, -.04, .055))
            act(p, t, [(0, 'worry'), (a0, 'shock'), (a0+1.2, ('stern', 'terror', 'shock', 'worry', 'awe', 'shock', 'awe')[i])], look=((0, (0, -.75)), (1.8+.06*i, (.5*(-1)**i, -.1))), blink=(a0+.75, 2.6)) if i < 4 else None
        q = ease(t, 0, 2.7); z = sh.g(6, 0); fly(c, sh.w(6.95-.3*q, .55-.3*q, z+.46+.10*q), sh.w(4.1, 0, z+1.02), 24, .4*math.sin(t*.9)); focus(c, sh.w(4.3, 0, z+1.1), 5.)
    return f
def command():      # stay together. on the land, all of you. that way
    A, sea, h, sh, E = coast(); sa = Sand(sh, -2, 13, -7, 7, .06); litter(sh, 2, 10, -5, 5, 160); P = crew7(); cp = P[0]; c = camera((0, 0, 3), (0, 1, 3), 28); y0 = sh.yaw(1, 0); B = [(4.0, -1.15, 6), (4.15, 1.15, -8), (4.5, -2.0, 18), (3.3, 1.55, -14), (3.2, -1.25, 12), (4.5, 2.1, -20)]; fill = area(sh.w(3.0, -2.2, 2.7), sh.w(6.2, 0, 1.2), 2.0, 190, '#ffe6c8'); ST = 3.0
    def f(t):
        world(t, sea, h, E, (-56, 316)); sa.at(t); b = osc(t, 1, 1.9); p1 = swing(t, .4, .4)*(1-sm(t, 1.55, .3)); p2 = swing(t, 1.75, .4); tn = sm(t, 2.75, .7); st = math.sin(math.pi*min(1, max(0, (t-2.75)/.35)))+0; s2 = math.sin(math.pi*min(1, max(0, (t-3.1)/.35)))
        cp.place(sh.w(6.2, .1, sh.g(6.2, .1)+.05), y0+180-165*tn); w = .10*math.sin(t*9)*p1; cp.pose(hl=mixv((-.28, -.08, .64), (-.44, -.42, .96+w), p1), hr=mixv(mixv((.28, -.08, .64), (.44, -.42, .96+w), p1), (.58, .22, 1.34), p2*(1-tn*.9)), bob=-.01+.01*b+.03*p1, lean=(5-4*p2, 0, -14*p2*(1-tn)), head=(-2, 0, -22*p2*(1-tn)+4*b), fl=(-.14, .04-.10*s2, .055+.09*st), fr=(.14, -.04, .055+.09*s2)); act(cp, t, [(0, 'stern'), (.4, 'shout'), (1.7, 'shout'), (2.8, 'stern')], look=((0, (0, 0)), (1.75, (-.45, .1)), (2.4, (0, 0))), blink=(.3, 1.6, 2.7), say=((.4, 1.5), (1.8, 2.7)))
        for i, (p, (a, d, tw)) in enumerate(zip(P[1:], B)): nod = bump2(t, 2.35+.05*i, .16, .2); g = osc(t, i+2, 1.4); p.place(sh.w(a, d, sh.g(a, d)+.05), y0+tw+10*sm(t, 2.0, .5)); p.pose(hl=(-.28, -.05, .63+.01*g), hr=mixv((.28, -.05, .63), (.12, -.28, 1.40), swing(t, 2.45, .35) if i in (1, 2) else 0), bob=-.02+.006*g, lean=(2+g, 0, 2*g), head=(-3+13*nod, 0, 9*osc(t, i+4, .8)*(1-sm(t, 1.9, .4))), fl=(-.12, .03, .055), fr=(.12, -.04, .055))
        q = ease(t, 0, 3.8); z = sh.g(5, 0); fly(c, sh.w(2.35+.45*q, .28-.12*q, z+1.98-.1*q), sh.w(6.2, .1, z+1.00+.10*q), 27, .4*math.sin(t*.8)); focus(c, sh.w(6.1, .1, z+1.1), 4.)
    return f
def bump2(t, a, u, d): return sm(t, a, u)*(1-sm(t, a+u, d))
# ---------------------------------------------------------------- in the green
def enter():      # from inside: the bright beach is a hole in the leaves, and seven people come through it
    dawn(**{**FOREST, 'power': 9., 'dist': 60, 'glow': .8}); tr = Trail(); floor(tr, -16, 16, -9, 34); woods(tr, -3, 13, 7, clear=lambda x, y: (y < -.8 and abs(x) < 3.0) or (y > 9 and abs(x) < 7), n=760, bush=1.); bd = Bed(tr); sd = Sand(bd, -26, -6.5, -7, 7, .16); PR = giants(tr, -7.5, 18, .28); bed = path_bed(tr, -7.0, 4.6, PR); W = []; [W.append((p, gait_on(p, tr, -5.0-.95*i, 1.12, -.30+.30*(i % 2)*(i > 0), ph=.37*i % 1))) for i, p in enumerate(crew7())]; c = camera((0, -6, 1.6), (0, 0, 1.4), 27); pl = RF.Plant(3); [pl.put((x, y, tr.z(x, y)-.05), [RF.FERN, 6, 7, 8], k) for x, y, k in ((-1.75, -3.0, .62), (1.95, -3.4, .70), (-2.5, -1.4, .9), (2.6, -.9, .9), (-1.9, 3.4, .6), (2.1, 4.4, .6))]; pl.done()
    glow = area((0, 20, 6), (0, 8, 1), 9, 5200, '#ffe9bd'); fill = area((1.4, -6, 3.2), (0, 2, 1), 2.6, 230, '#dfe6c0'); shafts([((5-3*i, 8+3*i, 18), (-1.2+2*math.sin(i*2), 5+3*i, 0), .7) for i in range(5)]); mi = [Mist((x, y, 1.2), 5, .34, '#ffe6b0') for x, y in ((0, 14), (-4, 11), (4, 12))]; pr = Parrots(4, lambda t: (-7+5.5*t, 6-.3*t, 4.6+.5*t+.3*math.sin(t*2)), .8, 4, (2.2, 1.5, .8))
    def f(t):
        for i, (p, g) in enumerate(W): g.at(t, look=26*math.sin(t*1.0+i*1.9))
        act(W[0][0], t, [(0, 'stern'), (2.2, 'worry')], look=((0, (0, -.4)), (1.4, (.5, .3)), (2.6, (-.4, .2))), blink=(.9, 2.5)); act(W[1][0], t, [(0, 'awe')], look=((0, (.4, .5)), (1.8, (-.4, .3))), blink=(1.7, 3.)); act(W[2][0], t, [(0, 'stern')], blink=(1.2,)); act(W[3][0], t, [(0, 'worry')], blink=(2.1,)); pr.at(t); [m.at(t, i) for i, m in enumerate(mi)]
        k = ease(t, -.3, 4.4); fly(c, (.55-.5*k, -5.3+.7*k, .85+.45*k), (.0, 2.0-1.2*k, 1.05), 27, .5*math.sin(t)); focus(c, (0, 1.6, 1.2), 3.6)
    return f
def creatures():      # they look at the parrots and the butterflies. what looks at them opens its eyes one after another, behind their backs
    dawn(**{**FOREST, 'power': 7.4}); tr = Trail(.42, .2); floor(tr, -16, 16, -9, 34); woods(tr, -3, 28, 11, clear=lambda x, y: y < -.6 and abs(x) < 4.4, n=620); W = [(p, gait_on(p, tr, -1.7-1.0*i, .85, .30+.22*(i % 2), ph=.37*i % 1)) for i, p in enumerate(crew7())]; E = [Watcher((x, y, tr.z(x, y)+dz), yw, k, .55, i) for i, (x, y, dz, yw, k) in enumerate(((-1.35, -.5, .05, 14, .80), (2.35, .3, .55, -24, .86), (-2.3, 1.7, 1.35, 26, .80), (1.9, 3.0, 1.7, -14, .85), (-1.5, 4.6, 2.5, 10, .9)))]; pr = Parrots(7, lambda t: (-6.5+3.6*t, 1.4+.5*t, 2.75+.22*t+.15*math.sin(t*2)), .75, 6, (3.8, 1.8, .9)); bf = [Butterfly((lambda i: lambda t: V3(-1.6+.75*i+.55*t+.22*math.sin(t*2.1+i), -2.6+.5*math.sin(i*2.3+t*.7), 1.0+.30*math.sin(t*1.7+i*1.3)+.12*i))(i), ('#ff9a2e', '#4fb4ff', '#ffe04a')[i % 3], i, .09) for i in range(5)]; fill = area((1.6, -5.4, 3.2), (0, 2, 1), 2.6, 240, '#e6e8c0'); c = camera((0, -6, 1.6), (0, 0, 1.4), 27); mi = [Mist((x, y, 1.2), 5, .30, '#cfd8a8') for x, y in ((-5, 14), (5, 18), (0, 24))]; shafts([((5-3*i, 5+3*i, 18), (-1.2+2*math.sin(i*2), 3+3*i, 0), .7) for i in range(5)])
    def f(t):
        for i, (p, g) in enumerate(W): g.at(t, look=-30*math.sin(min(1, max(0, t*.45))*3.1+i*.3)*(1 if i % 3 else .7))
        act(W[0][0], t, [(0, 'stern'), (1.2, 'awe')], look=((0, (0, 0)), (.9, (-.5, .5)), (2.4, (.4, .5))), blink=(.8, 2.9)); act(W[1][0], t, [(0, 'happy')], look=((0, (-.4, .5)), (1.9, (.4, .5))), blink=(1.5, 3.2)); act(W[2][0], t, [(0, 'awe')], look=((0, (-.3, .5)),), blink=(1.9,)); act(W[3][0], t, [(0, 'happy')], blink=(2.3,))
        pr.at(t); [b.at(t) for b in bf]; [m.at(t, i) for i, m in enumerate(mi)]; [e.at(t, sm(t, 1.0+.48*i, .22), (.2*(-1)**i, -.1)) for i, e in enumerate(E)]; q = ease(t, -.3, 4.4); fly(c, (.35-.55*q, -5.0+.45*q, 1.20+.12*q), (-.05+.1*q, 0, 1.32), 26, .4*math.sin(t)); focus(c, (0, -.8, 1.2), 4.4)
    return f
def follow():      # his boots, and beside them the other feet, twice as long
    dawn(**FOREST); tr = Trail(); floor(tr, -16, 16, -9, 34); woods(tr, -8, 22, 9, clear=lambda x, y: False, n=620); PR = giants(tr, -14.5, 34, .22); bed = path_bed(tr, -13, 6.5, PR); W = [(p, gait_on(p, tr, -5.6-1.2*i, 1.05, -.34+.20*(i % 2)*(i > 0), ph=.37*i % 1)) for i, p in enumerate(crew7())]; c = camera((0, -6, 1.6), (0, 0, 1.4), 27); fill = area((1.4, 0, 2.4), (0, 2, .6), .8, 170, '#ffe9bd'); shafts([((5-3*i, 4+3*i, 18), (-1.2+2*math.sin(i*2), 1+3*i, 0), .6) for i in range(5)])
    def f(t):
        for i, (p, g) in enumerate(W): g.at(t, look=16*math.sin(t*1.1+i*1.9), lean=5)
        act(W[0][0], t, [(0, 'stern')], look=((0, (0, -.7)), (1.6, (.3, 0)), (2.2, (0, -.7))), blink=(1.1, 2.4)); d = -5.6+1.05*t; A_ = d+3.25-.1*t; m = float(tr.mid(-A_)); q = ease(t, 0, 3); z = tr.g(A_, m); w = V3(m+.60-.15*q, -A_, z+1.02-.12*q); fly(c, w, V3(float(tr.mid(-d))+.05, -d-.75, z+.52+.22*q), 25, .8*math.sin(t*1.3)); fill.location = V3(m-1.7, -d-1.7, z+1.0); aim(fill, fill.location, V3(float(tr.mid(-d))+.2, -d-1.0, z+.15)); focus(c, V3(float(tr.mid(-d)), -d-.3, .5), 3.6)
    return f
AE = 1.05      # where the last print is
def lastset():
    dawn(**{**FOREST, 'power': 6.6}); tr = Trail(); floor(tr, -16, 16, -9, 34); woods(tr, -8, 22, 13, clear=lambda x, y: -4.6 < y < 2 and abs(x) < 2.3, n=640); n = 14; PR = giants(tr, AE-(n-1)*.62, n, .22, deep=.085); bed = path_bed(tr, -7.5, 5.6, PR); shafts([((5-3*i, 4+3*i, 18), (-1.2+2*math.sin(i*2), 1+3*i, 0), .6) for i in range(5)]); return tr, PR
def stops():      # one more, one more, and then clean mud
    tr, PR = lastset(); W = [(p, gait_on(p, tr, -2.55-1.25*i, .95, -.34+.20*(i % 2)*(i > 0), ph=.37*i % 1, stop=2.55-.06*i)) for i, p in enumerate(crew7())]; c = camera((0, -6, 1.6), (0, 0, 1.4), 27); m0 = float(tr.mid(-AE)); fill = area((m0-1.4, -AE-1.8, 2.2), (m0, -AE+.4, .2), 1.4, 80, '#ffe9bd')
    def f(t):
        for i, (p, g) in enumerate(W): g.at(t, look=6*osc(t, i, 1.), lean=6+6*sm(t, 2.6, .5)*(i == 0))
        act(W[0][0], t, [(0, 'stern'), (2.75, 'shock')], look=((0, (0, -.75)),), blink=(1.2,)); q = ease(t, .1, 3.0); u = ease(t, 2.7, 3.9); z = tr.g(AE, m0); fly(c, lerp(V3(m0+.95, -AE+.35, z+.62), V3(m0+.80, -AE-1.75-.45*u, z+.95+.15*u), q), lerp(lerp(V3(m0+.05, -AE+1.2, z), V3(m0, -AE-.05, z+.05), q), V3(m0-.12, -AE+.65, z+1.02), u*.92), 26, .4*math.sin(t)); focus(c, V3(m0, -AE, z+.1+.8*u), 3.2)
    return f
def lookround():      # it did not turn back. it did not turn aside. then where?   he looks left; he looks right; he looks up
    tr, PR = lastset(); m0 = float(tr.mid(-AE)); P = crew7(); A0 = AE-.55; Q = [(A0, -.30, 0), (A0-.95, .45, -8), (A0-1.1, -.95, 10), (A0-1.9, -.10, 0), (A0-2.0, .95, -12), (A0-2.7, -.75, 6), (A0-3.0, .40, -4)]; c = camera((0, -6, 1.6), (0, 0, 1.4), 27); fill = area((m0+1.4, -AE-2.2, 2.4), (m0, -A0, 1.2), 1.5, 120, '#ffe2b0'); rim = area((m0-1.8, -A0+1.6, 2.8), (m0, -A0, 1.3), 1., 130, '#cfe0a8'); wt = Watcher((m0+1.75, 2.6, tr.z(m0+1.7, 2.6)+1.25), -25, .8, .8, 3)
    def f(t):
        for i, (p, (a, off, tw)) in enumerate(zip(P, Q)):
            x = float(tr.mid(-a))+off; g = osc(t, i, 1.6)
            if i == 0:
                sh_ = swing(t, .15, .3); th = sm(t, .95, .4)*(1-sm(t, 2.15, .35)); L_ = sm(t, 2.2, .45)*(1-sm(t, 3.15, .5)); R_ = sm(t, 3.2, .5)*(1-sm(t, 4.35, .5)); U = sm(t, 4.6, .6); p.place((x, -a, tr.g(a, x)+.05), -14*R_+14*L_); p.pose(hl=mixv((-.30, -.08, .66), (-.38, -.20, .84), sh_*(1-th)), hr=mixv(mixv((.30, -.08, .66), (.38, -.20, .84), sh_*(1-th)), (.05, -.27, 1.13+.012*math.sin(t*7)), th), bob=-.02+.02*sh_*math.exp(-t)+.006*g, lean=(10-9*sh_+4*th-4*U, 0, 9*L_-9*R_), head=(16*(1-th*.6)*(1-max(L_, R_, U))-3-16*U, 0, 48*L_-50*R_), fl=(-.13, .04, .055), fr=(.13, -.04, .055)); act(p, t, [(0, 'worry'), (.15, 'shock'), (1.0, 'stern'), (2.2, 'worry'), (3.25, 'shock'), (4.6, 'awe')], look=((0, (0, -.75)), (.95, (.2, -.2)), (1.6, (-.15, .1)), (2.15, (.6, 0)), (3.15, (-.6, 0)), (4.55, (0, .7))), blink=(.8, 2.1, 3.15, 4.5))
            else: k = sm(t, 2.4+.2*i, .5); p.place((x, -a, tr.g(a, x)+.04), tw); p.pose(hl=(-.29, -.06, .64), hr=(.29, -.06, .64), bob=-.02+.006*g, lean=(4+g, 0, 2*g), head=(10-14*k, 0, (30*math.sin(t*1.2+i*2.2))*k+5*g), fl=(-.12, .04, .055), fr=(.12, -.03, .055)); act(p, t, [(0, 'worry'), (2.5, 'shock')], look=((0, (0, -.6)), (2.5, (.4*(-1)**i, .1))), blink=(1.+.3*i,)) if i < 4 else None
        wt.at(t, sm(t, 3.9, .35), (-.5, -.1)); q = ease(t, -.2, 5.8); an = R(-16+34*q); r_ = 2.55-.25*q; ct = V3(float(tr.mid(-A0))-.28, -A0, tr.g(A0, 0)); fly(c, ct+V3(r_*math.sin(an), -r_*math.cos(an), 1.18+.05*q), ct+V3(0, 0, 1.13), 29, .4*math.sin(t*.8)); focus(c, ct+V3(0, 0, 1.2), 3.2)
    return f
if __name__ == '__main__':
    what, out = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (720, 1280, 6, 2))]; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); film(shot, out, range(a, b, st), w, h, spp, th)
