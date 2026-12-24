"""The giants on screen: shark against squid (f1-f4), the kraken reveal (k1) and the final canyon reveal (s08g). Fictional by design."""
from titans import *; from env import cliff, rockmat, seabed, mud; from capsule import Capsule
e01 = lambda x: float(ss(0, 1, x))
def sw(t, f, a=1., p=0.): return a*math.sin(TAU*f*t+p)
def hand(t, a=.01): return np.array([sw(t, .23, a)+sw(t, .61, a*.35, 1), sw(t, .19, a, 2)+sw(t, .53, a*.35), sw(t, .27, a, 4)+sw(t, .71, a*.3, 3)])
def frame(fwd, up=(0, 0, 1)): f = nrm(fwd); l = nrm(np.cross(up, f)); return np.stack([f, l, np.cross(f, l)], 1)      # columns: local axes in the world
def rig(key=6., col=(.45, .80, 1.), rim=3., amb=.05): world((amb*.5, amb*1.3, amb*2.), (amb*.04, amb*.10, amb*.2), 1., True); light('SUN', key, col, 6, (10, -30, 80), (0, 0, 0)); light('SUN', rim, (.35, .70, 1.), 12, (-40, 60, 50), (0, 0, 0))
def puffs(t, t0, c, n, seed, r, spread, rise, a=.6, life=6.):
    """Billowing cloud for the compositor: (x, y, z, radius, opacity)."""
    if t < t0: return []
    g = np.random.default_rng(seed); q = t-t0; k = 1-math.exp(-1.6*q); d = nrm(g.normal(size=(n, 3))); u = g.random((n, 3)); P = np.array(c)+d*(spread*(.25+.75*u[:, :1]))*k+np.array([0, 0, rise])*q*(.4+u[:, 1:2]); return [(*p, r*(.35+.65*k)*(.55+.8*x), a*(.4+.6*y)*min(1, q*3)*max(0, 1-q/life)) for p, x, y in zip(P, u[:, 2], u[:, 1])]

class Duel:
    """Squid holding a shark. Arms leave the squid's mouth and wind round the living, bending body of the shark."""
    def __init__(s, L=14., M=8.5, jaw=lambda t: .3, wind=lambda i, t: 1., thick=1.15, amp=.10, f=.8, lid=lambda t: 1.):
        s.st = [.30, .40, .50, .60, .36, .68, .46, .56]; s.S = Shark(L, jaw, amp, f); s.M, s.wind, s.c = M, wind, {}; s.sl, s.sR, s.kl, s.kR = np.zeros(3), frame((1, 0, 0)), np.array((3., 9., 4.)), frame((0, 1, .5)); s.K = Kraken(M, s._arm, s._face, lid, thick=thick); s.c = {}
    def set(s, t, sl, sf, su, kl, kf, ku): s.sl, s.sR, s.kl, s.kR = np.array(sl, float), frame(sf, su), np.array(kl, float), frame(kf, ku); s.c = {}; s.S.pose(t, sl, sf, su); s.K.pose(t, kl, kf, ku); return s
    def _curve(s, i, t):
        if i in s.c: return s.c[i]
        if not hasattr(s, 'K'): g = np.linspace(0, 1, 160); return g, np.stack([-1.3-g, 0*g+.05*i, 0*g], 1), np.ones((160, 1))*np.array((0, 0, 1.))      # mesh is being built
        M = s.M; b0 = np.array([-1.30, .055*math.cos(i*TAU/8), .055*math.sin(i*TAU/8)])*M; o = s.kl+s.kR@b0; out = s.kR@nrm(np.array([-1., .9*math.cos(i*TAU/8), .9*math.sin(i*TAU/8)])); x0 = s.st[i]; dirn = 1 if i % 2 else -1; n = 40; a = np.linspace(0, 1, n); xs = np.clip(x0+(.14 if i < 4 else -.13)*a, .22, .80); A, ry, rz = s.S.axis(xs, t); T = nrm(np.gradient(A, axis=0))*(1 if i < 4 else -1); ar = s.K.rad(i, .3+.7*a)*M*.62
        q = s.sR.T@(o-s.sl); q = q-A[0]; th0 = math.atan2(q[2], q[1]); th = th0+dirn*(TAU*1.35)*a; W = A+np.stack([0*a, (ry+ar)*np.cos(th), (rz+ar)*np.sin(th)], 1); N = np.stack([0*a, np.cos(th), np.sin(th)], 1); W = s.sl+W@s.sR.T; N = N@s.sR.T
        tan = nrm(W[1]-W[0]); D = np.linalg.norm(W[0]-o); e = np.linspace(0, 1, 26)[:, None]; p1, p2 = o+out*D*.42, W[0]-tan*D*.38; B = (1-e)**3*o+3*(1-e)**2*e*p1+3*(1-e)*e**2*p2+e**3*W[0]; P = np.concatenate([B[:-1], W]); Nn = np.concatenate([np.repeat(N[:1], 25, 0), N]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; l /= l[-1]; g = np.linspace(0, 1, 160)
        P = np.stack([np.interp(g, l, P[:, k]) for k in range(3)], 1); Nn = np.stack([np.interp(g, l, Nn[:, k]) for k in range(3)], 1); k = float(s.wind(i, t))
        if k < 1:      # still reaching: open curl beside the grip
            F = turtle((0, 0, 0), l_ := 1.45*M, .5*math.sin(i*2.1), out, nrm(np.cross(out, (0, 0, 1.))), np.cross(out, nrm(np.cross(out, (0, 0, 1.)))), 1.2*dirn, 2.0*dirn, q=g, t=t, ph=i*1.3)+o; P = F*(1-k)+P*k
        P = (P-s.kl)@s.kR/M; s.c[i] = (g, P, -Nn@s.kR); return s.c[i]
    def _arm(s, i, q, t): g, P, _ = s._curve(i, t); return np.stack([np.interp(q, g, P[:, k]) for k in range(3)], 1)
    def _face(s, i, q, t): g, _, N = s._curve(i, t); return np.stack([np.interp(q, g, N[:, k]) for k in range(3)], 1)
def blue(t, **k): d = dict(zone='duel', surf=34., sun=(.18, .30, -1.), shaftfar=60., shafttile=40., focus=16., coc=3., snowbox=((4., 420, .0026), (14., 1500, .006), (38., 1900, .014)), grade=dict(exposure=1.25, contrast=1.12, vig=.40)); d.update(k); return d

def f1():
    """The shark fills the frame and slides past; far behind it, arms are already opening."""
    rig(7.5, rim=4.); D = Duel(14., 9., lambda t: .22+.16*e01(t/1.6), lambda i, t: 0., amp=.075, f=.55); c = camera(23)
    def f(t): D.set(t, (-.4+4.2*t, 0, .2), (1, -.10, .02), (0, 0, 1), (-7.+.8*t, 26., 9.5-.8*t), (.2, .25, 1.), (1, 0, 0)); p = np.array([6.2+.7*t, -6.6, -1.3])+hand(t, .03); look(c, p, (.6+1.8*t, 0, .3)); return blue(t, focus=9.)
    return f
def f2():
    """Contact: the arms close round the body and both animals roll."""
    rig(10., rim=4.5); D = Duel(13.5, 8., lambda t: .45+.35*math.sin(t*5.2), lambda i, t: e01((t-.04*i+.55)/.75), amp=.13, f=.95); c = camera(24)
    def f(t): r = -.5+.75*t; fw = nrm((.50, -.42+.10*math.sin(t*2), .72)); u = nrm(np.array((math.sin(r)*.8, -.6, math.cos(r)*.5))); q = e01(t/2.2); kf = nrm((-.62, .30, .62-.10*t)); m = np.array([-1.7, 1.9, -.4]); D.set(t, np.array([3.4, -2.0, 5.2])+np.array([.25, 0, .3])*math.sin(t*3), fw, u, m+kf*1.32*8., kf, (.35, -1, .2)); look(c, np.array([1.2-1.6*t, -24+1.8*t, -2.0+.5*t])+hand(t, .10), (-.4, 0, 1.3), .05*math.sin(t*1.4)); return blue(t, focus=24., silt=puffs(t, .0, (0, 0, 0), 26, 3, 1.5, 6., .5, .22), siltgain=1.6)
    return f
def f3():
    """The jaws close on an arm."""
    rig(9., rim=5.); jw = lambda t: 1.-.60*float(ss(.30, .46, t))+.05*math.sin(t*22)*float(ss(.42, .5, t)); S = Shark(14., jw, .02, .8); kz = lambda t: -.045*14+.10*math.sin(t*9)*float(ss(.4, .5, t))
    def arm(i, q, t):
        if i == 0: u = (q-.70)*14.; v = np.maximum(u-.25, 0); R_ = 1.35; return np.stack([-1.30+R_*(1-np.cos(v/R_))-.03*np.minimum(u, 0)**2*.6, np.where(u < .25, -u, -.25-R_*np.sin(v/R_)), kz(t)-.16*v+.16*np.sin(u*1.1+t*6)*np.minimum(1, np.abs(u)*.5)], 1)/9.
        return turtle((-.55-.16*i, .9+.12*i, -1.45), 2.1, .3*i, np.array((.3, -1., .1)), np.array((.2, .1, 1.)), np.array((1., .2, 0)), .8*(-1)**i, 1.5*(-1)**i, q=q, t=t*2, ph=i*1.7)
    K = Kraken(9., arm, lambda i, q, t: np.ones((len(q), 1))*np.array((.55, -.2, -.8)), nsuck=40, thick=1.35); K.eo.hide_render = K.b.o.hide_render = K.ld.o.hide_render = True; light('AREA', 260, (.45, .75, 1.), 5, (3, -8, -5), (-1.4, 0, -.4)); c = camera(24)
    def f(t): h = .16*math.sin(t*34)*math.exp(-abs(t-.45)*7)*(t > .40); S.pose(t, (0, .10*math.sin(t*13)*float(ss(.42, .5, t)), 0), (1, .02, .04)); K.pose(t, (0, 0, 0), (1, 0, 0)); look(c, np.array([3.3-.3*t, -4.3, -1.1])+hand(t, .03)+np.array([0, 0, h*.3]), (-1.05, 0, -.42), h*.10); return blue(t, focus=5.5, coc=2.5, silt=puffs(t, .42, (-.6, -.4, -.7), 34, 5, .42, 2.0, .5, .34), siltgain=1.6)
    return f
def f4():
    """The capsule watches both giants sink, locked together, into ink and darkness."""
    rig(6.5); D = Duel(13.5, 8., lambda t: .7, lambda i, t: 1., amp=.12, f=.8); cap = Capsule(); cap.lamp_power(1., 5200); c = camera(24)
    def f(t): z = 3.2-3.4*t-1.0*t*t; r = .9+.8*t; fw = nrm((.30, -.25, -.90)); kf = nrm((-.30, .35, .80)); D.set(t, (1.6, 16.5, z-3.5), fw, nrm((math.sin(r), -math.cos(r), .1)), np.array([-.2, 18.6, z+2.3])+kf*1.32*8., kf, (.5, -1, .3)); cap.pose((2.0, 3.6, -5.6+.05*math.sin(t*1.7)), 1.75, .10, .03*math.sin(t*1.3)); look(c, np.array([-.5, -13.5-.3*t, -1.2])+hand(t, .04), (.3, 10, -.6)); return blue(t, beams=cap.beams(), beam=.8, beamfar=30., focus=14., silt=puffs(t, .15, (.4, 15.5, -4.), 60, 8, 3.0, 9., 1.2, .62), siltgain=1.3, grade=dict(exposure=1.2, contrast=1.14, vig=.44))
    return f

def k1():
    """The kraken: one arm slides past the lens, then the body and a single open eye come out of the dark behind the capsule."""
    M = 21.; dn, rt, tw = np.array((-1., 0, 0)), np.array((0, 0, 1.)), np.array((0, 1., 0)); A = [(-1.25, -.9, -3.4, .9), (-.80, .9, 3.6, .5), (-.30, -1.1, -2.6, 2.6), (.10, .9, -3.2, .8), (.50, -.9, 3.4, .5), (.95, .8, 3.0, .9), (1.30, 1.3, 2.6, .5), (.0, 1.2, 3.1, -.3)]
    arm = lambda i, q, t: turtle((-1.31, .05*math.cos(i*2.4)+.03, .10*A[i][0]), 1.65, A[i][0], dn, rt, tw, A[i][1]+.10*math.sin(t*.9+i), A[i][2]*(1+.10*math.sin(t*.7+i*2)), (.16, 1.1, 1.), A[i][3]*.45, q, t, i*1.7); face = lambda i, q, t: np.ones((len(q), 1))*(tw*1.+rt*(.75 if i % 2 else -.75))
    K = Kraken(M, arm, face, lambda t: e01((t-1.75)/.42)*(1-.9*math.exp(-((t-3.7)/.07)**2)), thick=1.30); cap = Capsule(); cap.lamp_power(1., 7000); world((.014, .040, .075), (.0005, .002, .004), 1., True); key = light('SUN', 6., (.88, .94, 1.), 5, (-26, -40, 44), (0, 0, 0)); light('SUN', 1.5, (.25, .60, 1.), 60, (40, 34, 50), (0, 0, 0)); fl = light('AREA', 900, (.60, .85, 1.), 4., (-5., -1.5, -6.), (-1, 11, 3)); c = camera(24)
    def f(t):
        q = e01(t/4.2); y = 15.+62.*(1-e01(t/3.0))**1.25; K.pose(t, (-1.4+.6*q, y, 29.5+.25*math.sin(t*.8)), (-.12, .10, 1), (1., .0, .1)); cap.pose((1.6, -1.5, -7.4+.05*math.sin(t*1.3)), math.pi+.42, .22, .02*math.sin(t)); fl.data.energy = 2600*e01((t-1.2)/1.2); p = np.array([.2, -33.+2.2*q, -2.4+.8*q])+hand(t, .05); look(c, p, (0, 0, 1.0+1.6*q)); return dict(zone='krak', surf=60., shaftfar=50., beams=cap.beams(), beam=1.4, beamfar=40., fog=.72, focus=32., coc=3.5, snow=1.1, snowbox=((4., 420, .0028), (14., 1500, .007), (40., 2000, .015)), grade=dict(exposure=1.35, contrast=1.14, vig=.42))
    return f

def s08g():
    """The ending. A hunter closes on the capsule and stops; something far larger comes out of the haze behind it. Only the head is ever seen."""
    cap = Capsule(); m = rockmat("GateRock"); W = [cliff(420, 230, 20, 1, 3, 10., m, z0=-120, y0=120, lean=.07), cliff(420, 230, -21, -1, 8, 10., m, z0=-120, y0=120, lean=.08)]; [setattr(o, 'visible_shadow', False) for o in W]
    R = Reptile(8.2, True, lambda t: .10+.95*float(ss(.7, 1.6, t))*(1-float(ss(2.25, 2.75, t)))+.75*float(ss(5.7, 6.0, t))*(1-float(ss(6.6, 7.2, t)))); G = Reptile(66., False, lambda t: .0+.09*float(ss(8.3, 9.9, t)), 2.6, 1.25, tall=1.45, eyecol=(.42, 1.0, .85), res=1.25)
    GO = [G.d.o, G.jd.o, G.eo]; world((.05, .15, .20), (.0008, .004, .008), 1., True); light('SUN', 7.5, (.60, .92, 1.), 4, (14, -26, 90), (0, 0, 0)); light('SUN', 2.0, (.30, .70, 1.), 16, (-30, 60, 60), (0, 0, 0)); c = camera(24)
    def f(t):
        g = e01(t/2.3); fl = float(ss(5.9, 7.9, t)); a = 1.9*float(ss(5.85, 6.9, t)); y = 120*(1-g)**1.5+13.; fw = nrm((math.sin(a)+.10*(1-g), -math.cos(a), -.12+.10*math.sin(t*1.3)*g-.25*fl)); pv = np.array([-1.6-3*(1-g)+75*fl**1.7, y+8.2*2.2+14*fl, -9*(1-g)+3.4*g+.25*math.sin(t*1.2)-12*fl]); R.arch = .9*g*(1-fl); R.pose(t*(1+.5*fl)+0, pv+fw*8.2*2.2, fw, nrm((-.55*math.sin(a), 0, 1.)))
        k = e01((t-2.6)/6.6); gy = 58+150*(1-k)+190*(1-float(ss(2.6, 5.4, t))); [setattr(o, 'hide_render', gy > 375) for o in GO]; G.pose(t, (.5+1.2*math.sin(t*.35), gy, 30.-8.*k), nrm((.03*math.sin(t*.5), -1, -.10)))
        tr = float(ss(5.0, 7.4, t)); on = 1.-.55*(9.05 < t < 9.13)-.9*(9.30 < t < 9.40)-float(t > 9.62); cap.lamp_power(max(on, 0), 12000); cap.cabin_power(.42*max(on, .1)); cap.pose((1.4+.12*math.sin(t*.7), 0, -4.4+.08*math.sin(t*1.1)), .10+1.30*tr, .16-.60*tr, .03*math.sin(t*.9)); pb = float(ss(6.2, 9.8, t)); p = np.array([0, -29.-15.*pb, -.6-2.2*pb])+hand(t, .05); look(c, p, (0, 0, -.3+3.2*pb)); return dict(zone='gate', surf=78., sun=(.10, .16, -1.), shaftfar=190., shafttile=70., shaft=.24, beams=cap.beams(), beam=2.2*max(on, .02), beamfar=60., focus=32., coc=3., fall=.10, snow=1., snowgain=1.3, snowbox=((6., 420, .004), (24., 1500, .010), (70., 1900, .022)), grade=dict(exposure=1.45, contrast=1.22, vig=.46))
    return f
