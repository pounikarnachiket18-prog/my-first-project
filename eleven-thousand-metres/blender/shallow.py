"""Sunlight-zone animals: whale shark, reef manta, green turtle, spinner-type dolphin, schooling fish."""
from organic import *

def whale_shark(L=9.):
    b = MB(); m = skin("WhaleSharkSkin", .5, bump=(26, .12, .02), var=.12, scale=L/3)
    T = np.array([(-.012, .006), (0, .014), (-.02, .028), (-.08, .046), (-.17, .068), (-.30, .092), (-.42, .094), (-.56, .078), (-.72, .048), (-.86, .026), (-.93, .021)]); B = np.array([(-.012, -.010), (-.004, -.018), (-.02, -.032), (-.07, -.052), (-.17, -.074), (-.30, -.092), (-.42, -.086), (-.56, -.062), (-.72, -.034), (-.86, -.016), (-.93, -.013)])
    W = [.074, .084, .096, .104, .106, .104, .096, .076, .046, .022, .012]; T, B, W, q = rings(T, B, W, 340); r = np.random.default_rng(3)
    def col(u, v, P):
        x = -P[..., 0]; y = np.abs(v)*0+v; c = mixc((.60, .64, .64), (.055, .105, .150), ss(-.48, -.08, y)); c = mixc(c, (.035, .070, .105), ss(.3, 1, y)); vis = ss(-.42, -.12, y)
        n = 34; X = x*n; i = np.floor(X); bar = np.exp(-(((X-i)-.5)/.10)**2)*(x > .20)*(x < .93)*.55; k = np.clip(8.5, 0, 9); Yv = np.arcsin(np.clip(y, -1, 1))*k/1.57+(i % 2)*.5; j = np.floor(Yv); jit = np.sin(i*12.9+j*78.2)*.16
        d = np.hypot((X-i-.02+jit*.6)*.9, (Yv-j-.5+jit)*.9); d2 = np.hypot((X-i-1.02+jit*.6)*.9, (Yv-j-.5-jit)*.9); spot = np.maximum(ss(.21, .13, d), ss(.21, .13, d2))*(x > .16)
        X2 = x*62; i2 = np.floor(X2); Y2 = y*13; j2 = np.floor(Y2); jx = np.sin(i2*91+j2*47)*.2; jy = np.sin(i2*31+j2*17)*.2; sm = ss(.24, .14, np.hypot(X2-i2-.5+jx, Y2-j2-.5+jy))*(x <= .20)
        c = mixc(c, (.62, .70, .70), np.clip(np.maximum(np.maximum(spot, sm), bar), 0, 1)*vis*.85); g = sum(np.exp(-((x-.175-.016*k)/.0022)**2) for k in range(5))*(np.abs(y) < .55); c = mixc(c, (.02, .03, .04), g*.85); return mixc(c, (.02, .02, .025), (u < .012).astype(float))
    P = loft(b, m, T*L, B*L, np.array(W)*L, 150, .86, col); V = b.v[-1]; x = -V[:, 0]/L
    for z0, x0, x1 in ((.052, .16, .80), (.030, .20, .78)):   # long body ridges
        zz = V[:, 2]/L; k = np.exp(-((zz-z0*(1-.5*x))/.0045)**2)*ss(x0, x0+.08, x)*ss(x1, x1-.2, x); V[:, 1] *= 1+.05*k
    cb, cw = (.05, .10, .145), (.5, .54, .54); f = lambda le, te, th=.07: foil(b, m, np.array(le)*L, np.array(te)*L, th, col=np.array(cb))
    f([(-.42, 0, .085), (-.475, 0, .140), (-.525, 0, .178)], [(-.515, 0, .075), (-.525, 0, .118), (-.545, 0, .172)]); f([(-.655, 0, .058), (-.685, 0, .078), (-.705, 0, .090)], [(-.695, 0, .048), (-.705, 0, .066), (-.715, 0, .086)])
    f([(-.90, 0, .018), (-.975, 0, .115), (-1.045, 0, .205)], [(-.955, 0, .0), (-1.005, 0, .085), (-1.062, 0, .195)]); f([(-.89, 0, -.010), (-.94, 0, -.060), (-.985, 0, -.105)], [(-.955, 0, .006), (-.965, 0, -.045), (-.995, 0, -.098)])
    for s in (-1, 1):
        f([(-.215, s*.085, -.045), (-.285, s*.175, -.072), (-.385, s*.255, -.105)], [(-.315, s*.078, -.052), (-.350, s*.150, -.074), (-.400, s*.245, -.106)], .09); f([(-.56, s*.045, -.048), (-.585, s*.075, -.068), (-.615, s*.09, -.08)], [(-.605, s*.03, -.045), (-.615, s*.06, -.064), (-.625, s*.085, -.08)])
        eye(b, np.array((-.045, s*.0965, -.004))*L, (0.1, s, 0), .0062*L, (.10, .09, .07), .5, (.03, .05, .07))
    return Animal([Dyn(b, "whale_shark", lambda V, t: swim(V, t, L, .26, .085, 1.15, .06))])

def manta(S=4.6):
    """Reef manta, S = wing span."""
    b = MB(); m = skin("MantaSkin", .42, bump=(40, .1, .01), var=.18, scale=S/2); H = S/2; s = np.sin(np.linspace(-math.pi/2, math.pi/2, 121)); a = np.abs(s); c = np.linspace(0, 1, 34)
    le = .46-.60*a**1.75+.05*np.exp(-(a/.16)**4); te = -.56+.42*(1-np.exp(-(a/.30)**1.5))-.05*a-.27*a**6; th = (.135*np.exp(-(a/.23)**2)+.045)*(1-a**2.2)+.001; X = le[:, None]+(te-le)[:, None]*c; pr = np.sqrt(c)*(1-c)**.8*2.05
    zt, zb = th[:, None]*pr, -th[:, None]*pr*.62; Y = s[:, None]*np.ones_like(c); sh = np.exp(-(((np.abs(Y)-.21)/.13)**2+((X-.20)/.13)**2)); top = mixc((.018, .022, .030), (.42, .46, .48), sh*.85*fbm(np.stack([X, Y, 0*X], -1)*6)); g = 0
    for k in range(5): g = g+np.exp(-((X-(.17-.058*k)-.10*(np.abs(Y)-.13))/.008)**2)*(np.abs(Y) > .065)*(np.abs(Y) < .19)
    n = fbm(np.stack([X, Y, X*0], -1)*9, 3, 5); bot = mixc((.66, .69, .69), (.05, .055, .06), np.clip(ss(.72, 1., np.abs(Y))+ss(.62, .70, n)*(X < -.05)*(np.abs(Y) < .4), 0, 1)); bot = mixc(bot, (.03, .03, .035), np.clip(g, 0, 1))
    b.grid(np.stack([X, Y, zt], -1)*H, m, col=top); b.grid(np.stack([X, Y, zb], -1)*H, m, col=bot)
    mo = MB(); 
    for q in (-1, 1):       # cephalic lobes, tail, eyes
        foil(b, m, np.array([(.44, q*.145, .0), (.56, q*.165, -.010), (.70, q*.150, -.045), (.77, q*.118, -.085)])*H, np.array([(.40, q*.205, -.02), (.53, q*.215, -.055), (.66, q*.19, -.10), (.75, q*.135, -.115)])*H, .22, col=np.array((.03, .035, .045))); eye(b, np.array((.37, q*.218, .022))*H, (.2, q, .1), .020*H, (.06, .05, .04), .5)
    b.tube(np.array([(-.52, 0, .01), (-.75, 0, .012), (-1.05, 0, .01), (-1.45, 0, 0)])*H, np.array([.020, .012, .007, .002])*H, m, 8, col=np.array((.02, .024, .03))); foil(b, m, np.array([(-.44, 0, .03), (-.50, 0, .075)])*H, np.array([(-.54, 0, .015), (-.55, 0, .065)])*H, .1, col=np.array((.02, .024, .03)))
    b.grid(np.array([[(.452-.02*abs(y)/.14+dx, y, z) for y in np.linspace(-.14, .14, 12)] for dx, z in ((0, .03), (.012, .0), (0, -.03))])*H, m, col=np.array((.01, .01, .012)))
    def flap(V, t):
        y = V[:, 1]/H; a = np.abs(y); w = TAU*.30*t-1.35*a+.55*(.4-V[:, 0]/H)*a; amp = H*.40*a**1.75; dz = amp*np.sin(w)+.05*H*a**2; sl = H*.40*1.75*a**.75*np.sin(w)/H*np.sign(y); V[:, 1] = V[:, 1]-V[:, 2]*sl*.8-np.sign(y)*H*.10*a**2*np.abs(np.sin(w)); V[:, 2] += dz-.05*H*np.sin(TAU*.30*t-.6); return V
    return Animal([Dyn(b, "manta", flap)])

def turtle(L=1.05):
    b = MB(); sh = MB(); m = skin("TurtleSkin", .55, bump=(60, .2, .01), var=.2, wart=16., scale=.6)
    k, t, out = mat("TurtleShell"); p = t.attr("rest").outputs['Vector']; v = t.n('TexVoronoi', {'Vector': t.scalev(p, (4.1/L, 4.6/L, 0)), 'Scale': 1., 'Randomness': .35}, feature='DISTANCE_TO_EDGE').outputs[0]; v1 = t.n('TexVoronoi', {'Vector': t.scalev(p, (4.1/L, 4.6/L, 0)), 'Scale': 1., 'Randomness': .35}); d = v1.outputs['Distance']
    ray = t.noise(t.scalev(p, (30, 30, 30)), 1., 4, .6, 1.5); c = t.mix(t.ramp(t.m('ADD', d, t.m('MULTIPLY', ray, .5)), .3, .75), (.13, .070, .022), (.030, .018, .008)); c = t.mix(t.ramp(ray, .58, .72), c, (.32, .20, .07)); c = t.mix(t.ramp(v, .045, .015), c, (.30, .25, .15)); c = t.mix(1., c, t.attr("col").outputs['Color'], 'MULTIPLY')
    t.set(out.inputs[0], t.pr(Base_Color=c, Roughness=.38, Coat_Weight=.3, Normal=t.bump(t.ramp(v, 0, .06), .5, .012)))
    x = np.linspace(-1, 1, 44); f = np.sin(np.linspace(0, math.pi, 44)); w = .36*L*np.clip(1-np.abs(x)**2.3, 0, 1)**.55*(1+.13*x); P = []; Q = []
    for i in range(44): y = np.linspace(-1, 1, 30); z = .195*L*np.clip(1-np.abs(x[i])**2.2, 0, 1)**.62*(1-np.abs(y)**2.3); P.append(np.stack([0*y+x[i]*.46*L, y*w[i], z], -1)); Q.append(np.stack([0*y+x[i]*.445*L, y*w[i]*.97, -.075*L*np.clip(1-np.abs(x[i])**3, 0, 1)*(1-np.abs(y)**4)], -1))
    sh.grid(P, k); sh.grid(Q, m, col=np.array((.52, .46, .26)))
    skc = lambda u, v, P: mixc(np.ones(3)*np.array((.46, .42, .27)), (.050, .048, .028), np.clip(ss(-.5, .1, v)*ss(.30, .5, noise3(P*70/L, 4)), 0, 1))
    T, B, W, _ = rings([(.78, .045), (.77, .075), (.70, .115), (.60, .115), (.50, .085), (.38, .07)], [(.78, .02), (.765, .005), (.70, -.012), (.60, -.02), (.50, -.03), (.38, -.04)], [.012, .040, .070, .078, .062, .085], 40); loft(b, m, T*L, B*L, W*L, 28, 1., skc)
    for s in (-1, 1): eye(b, np.array((.715, s*.064, .066))*L, (.35, s, .15), .019*L, (.05, .04, .03), .5, (.05, .05, .03))
    fc = (.085, .075, .040); nfr = [b.n]
    for s in (-1, 1): foil(b, m, np.array([(.34, s*.23, 0), (.42, s*.42, .0), (.36, s*.62, 0), (.14, s*.80, 0)])*L, np.array([(.12, s*.26, 0), (.20, s*.42, 0), (.16, s*.58, 0), (.09, s*.79, 0)])*L, .14, col=np.array(fc)); nfr.append(b.n)
    for s in (-1, 1): foil(b, m, np.array([(-.30, s*.20, -.01), (-.40, s*.33, -.01), (-.54, s*.39, -.01)])*L, np.array([(-.42, s*.11, -.01), (-.55, s*.22, -.01), (-.60, s*.34, -.01)])*L, .12, col=np.array(fc)); nfr.append(b.n)
    def stroke(V, t):
        w = TAU*.42*t
        for i, s in ((0, -1), (1, 1)):
            q = slice(nfr[i], nfr[i+1]); p = V[q]; piv = np.array([.24, s*.24, 0])*L; p = p-piv; r = np.abs(p[:, 1])/(.56*L); a = (.62*np.sin(w-.7*r)+.08)*s; tw = .55*np.cos(w)*r; z = p[:, 2]-p[:, 0]*np.sin(tw); y = p[:, 1]; p = np.stack([p[:, 0]*np.cos(tw)-.18*L*r*np.sin(w+.6), y*np.cos(a)-z*np.sin(a), y*np.sin(a)+z*np.cos(a)], -1); V[q] = p+piv
        for i, s in ((2, -1), (3, 1)): q = slice(nfr[i], nfr[i+1]); V[q, 2] += .18*np.sin(w*.5+s)*(np.abs(V[q, 1])-.15*L)
        h = slice(0, nfr[0]); V[h, 2] += .02*L*np.sin(w-.8)*ss(.36*L, .7*L, V[h, 0]); return V
    return Animal([Dyn(b, "turtle", stroke), Dyn(sh, "turtle_shell", lambda V, t: V)])

def dolphin(L=2.3):
    b = MB(); m = skin("DolphinSkin", .25, bump=(8, .03, .01), var=.06, coat=.3, scale=1.)
    T, B, W, _ = rings([(0, .004), (-.02, .012), (-.075, .017), (-.095, .038), (-.14, .070), (-.24, .092), (-.40, .102), (-.56, .082), (-.74, .046), (-.90, .018), (-.95, .012)], [(0, -.006), (-.02, -.014), (-.075, -.024), (-.10, -.036), (-.15, -.060), (-.24, -.084), (-.40, -.096), (-.56, -.074), (-.74, -.040), (-.90, -.016), (-.95, -.010)], [.006, .015, .021, .040, .068, .088, .096, .072, .034, .012, .008], 130)
    def col(u, v, P): x = -P[..., 0]/L; e = v-.10-.35*np.exp(-((x-.40)/.13)**2)+.25*ss(.5, .7, x); c = mixc((.62, .63, .63), (.20, .225, .25), ss(-.32, -.12, e)); return mixc(c, (.045, .055, .068), ss(.05, .30, e))
    loft(b, m, T*L, B*L, W*L, 56, 1., col); d = np.array((.045, .055, .068)); f = lambda a, c, th=.10: foil(b, m, np.array(a)*L, np.array(c)*L, th, col=d)
    f([(-.40, 0, .096), (-.475, 0, .150), (-.555, 0, .185)], [(-.545, 0, .080), (-.545, 0, .125), (-.572, 0, .182)])
    for s in (-1, 1): f([(-.20, s*.066, -.045), (-.27, s*.125, -.085), (-.36, s*.165, -.115)], [(-.275, s*.060, -.055), (-.325, s*.108, -.085), (-.375, s*.16, -.115)]); f([(-.90, s*.002, 0), (-.945, s*.075, 0), (-1.01, s*.135, 0)], [(-.975, s*.0, 0), (-.975, s*.065, 0), (-1.018, s*.13, 0)], .09); eye(b, np.array((-.125, s*.060, .004))*L, (.2, s, 0), .008*L, (.05, .04, .03), .6)
    return Animal([Dyn(b, "dolphin", lambda V, t: swim(V, t, L, 1.0, .085, 1.5, .10, vert=True))])

SPEC = dict(  # top, bottom, half-width on u stations; back/side/belly colours; dorsal/anal heights; tail (len, half height, fork)
 fusilier=dict(L=.26, top=[.004, .045, .082, .105, .108, .078, .030, .026], bot=[-.008, -.045, -.080, -.100, -.100, -.070, -.028, -.024], w=[.004, .034, .052, .060, .058, .040, .014, .008], c=((.80, .62, .03), (.03, .22, .62), (.60, .70, .78)), tail=(.22, .15, .62), tc=(.85, .62, .04), dors=.05, met=.35),
 anthias=dict(L=.11, top=[.006, .070, .125, .155, .150, .105, .050, .046], bot=[-.012, -.065, -.115, -.140, -.135, -.095, -.046, -.042], w=[.004, .042, .064, .070, .064, .044, .016, .008], c=((.85, .22, .06), (.90, .30, .12), (.85, .45, .35)), tail=(.28, .17, .7), tc=(.9, .35, .12), dors=.10, met=.0),
 butterfly=dict(L=.16, top=[.0, .06, .16, .27, .30, .22, .06, .045], bot=[-.02, -.06, -.15, -.25, -.28, -.20, -.055, -.040], w=[.003, .022, .044, .052, .050, .036, .012, .006], c=((.88, .62, .02), (.90, .70, .06), (.88, .84, .60)), tail=(.16, .10, .05), tc=(.85, .75, .3), dors=.08, met=0., bar=True),
 lantern=dict(L=.085, top=[.010, .062, .100, .112, .105, .070, .036, .032], bot=[-.016, -.062, -.095, -.105, -.095, -.062, -.034, -.030], w=[.006, .040, .055, .056, .050, .032, .012, .008], c=((.035, .045, .06), (.22, .25, .28), (.30, .33, .36)), tail=(.19, .13, .55), tc=(.10, .11, .12), dors=.10, met=.7, eye=.034, photo=True))
class School:
    """N fish in one mesh. path(i, t) → loc (N,3), fwd (N,3) in world space; every fish keeps its own size and tail phase."""
    def __init__(s, sp, N, path, seed=0, name=None, nu=26, nv=12):
        q = SPEC[sp]; s.q = q; s.N = N; s.path = path; L = q['L']; b = MB(); m = skin("Sk_"+sp, .32, bump=(90, .15, .002), metal=q['met'], var=.12, coat=.3, scale=L); f = finmat("Fi_"+sp, q['tc'], 12); us = np.array([0, .06, .16, .32, .50, .70, .92, 1.]); Z = np.zeros(8)
        T, B, W, _ = rings(np.stack([-us, q['top']], 1), np.stack([-us, q['bot']], 1), q['w'], nu, s=us)
        def col(u, v, P):
            x = -P[..., 0]/L; c = mixc(q['c'][2], q['c'][1], ss(-.65, -.15, v)); c = mixc(c, q['c'][0], ss(.25, .60, v)); c = mixc(c, np.array(q['c'][1])*.25, np.exp(-((x-.20)/.012)**2)*.6)
            if q.get('bar'): c = mixc(c, (.01, .01, .012), np.exp(-((x-.09)/.03)**4)); c = mixc(c, (.01, .01, .012), np.exp(-((x-.95)/.03)**4))
            return c
        loft(b, m, T*L, B*L, W*L, nv, 1., col); a = np.linspace(-1, 1, 11); tl, th, fk = q['tail']; fin(b, f, np.stack([0*a-.97, 0*a, a*.03], 1)*L, np.stack([-.99-tl*(1-fk*(1-np.abs(a)**1.3)), 0*a, a*th], 1)*L, 3)
        x = np.linspace(.26, .80, 9); zt, zb = np.interp(x, us, q['top']), np.interp(x, us, q['bot']); h = q['dors']*np.sin(np.linspace(.35, 2.9, 9))**.6; fin(b, f, np.stack([-x, 0*x, zt-.01], 1)*L, np.stack([-x-.06, 0*x, zt+h], 1)*L, 3); fin(b, f, np.stack([-x[4:], 0*x[4:], zb[4:]+.01], 1)*L, np.stack([-x[4:]-.05, 0*x[4:], zb[4:]-h[4:]*.9], 1)*L, 3)
        for g in (-1, 1):
            wy = np.interp(.24, us, q['w']); r = np.linspace(0, 1, 5); fin(b, f, np.stack([-.24+0*r, g*(wy+0*r), -.01-.03*r], 1)*L, np.stack([-.36+.05*r, g*(wy+.09-.02*r), -.02-.10*r], 1)*L, 3); eye(b, np.array((-.085, g*np.interp(.085, us, q['w'])*.82, .012))*L, (.1, g, .1), q.get('eye', .026)*L, (.5, .45, .3), .55)
            if q.get('photo'):
                e = emis("LanternOrgan", (.25, .75, 1.), 9.)
                for xx, zz in [(.14, -.8), (.2, -.9), (.27, -.92), (.34, -.93), (.42, -.92), (.5, -.9), (.58, -.88), (.67, -.85), (.76, -.8), (.3, -.35), (.45, -.3), (.62, -.3)]: ww = np.interp(xx, us, q['w'])*math.sqrt(1-min(.95, zz*zz)); b.ell(np.array((-xx, g*(ww+.001), np.interp(xx, us, q['bot'])*abs(zz)))*L, .0075*L, e, 6, 4)
        s.base = b.verts(); s.nb = len(s.base); r = np.random.default_rng(seed); s.sz = r.uniform(.8, 1.2, N); s.ph = r.random(N)*TAU; s.fr = r.uniform(.9, 1.15, N); B2 = MB(); B2.mats = b.mats; C = np.concatenate(b.c); U = np.concatenate(b.uv); F = b.f
        for i in range(N): B2.v.append(s.base+[0, i*L, 0]); B2.c.append(C*r.uniform(.85, 1.12)); B2.uv.append(U); B2.f += [tuple(k+i*s.nb for k in g) for g in F]; B2.mi += b.mi; B2.n += s.nb
        s.o = B2.obj(name or sp); s.L = L
    def pose(s, t, hz=2.6):
        P, D = s.path(t); D = nrm(D); l = nrm(np.cross([0, 0, 1.], D)); u = np.cross(D, l); V = np.empty((s.N*s.nb, 3), np.float32)
        for i in range(s.N): v = swim(s.base.copy(), t*s.fr[i], s.L, hz, .10, 1.0, .1, s.ph[i])*s.sz[i]; V[i*s.nb:(i+1)*s.nb] = P[i]+v[:, :1]*D[i]+v[:, 1:2]*l[i]+v[:, 2:]*u[i]
        me = s.o.data; me.vertices.foreach_set("co", V.ravel()); me.update()
def flock(N, c0, vel, box, seed=0, swirl=.4, wob=.5):
    """Loose school: shared velocity, individual wander, coherent turns."""
    r = np.random.default_rng(seed); o = r.normal(0, .42, (N, 3))*np.array(box); p = r.random((N, 3))*TAU; c0, vel = np.array(c0, float), np.array(vel, float)
    def f(t):
        def pos(t): return c0+vel*t+o+swirl*np.stack([.3*np.sin(.5*t+o[:, 0]), np.sin(.7*t+o[:, 0]*.8), .5*np.sin(.6*t+o[:, 1])], 1)+wob*.12*np.sin(t*1.3+p)
        P = pos(t); return P, pos(t+.05)-P
    return f
if __name__ == "__main__":
    import sys, time
    reset(); world((.55, .62, .70), (.18, .19, .2), .9); light('SUN', 3, (1, .96, .9), 3, (4, -5, 7), (0, 0, 0)); a = whale_shark(); a.pose(.6, (4, 0, 6.0), (.92, -.38, 0)); c = manta(); c.pose(.7, (1.6, 0, 2.4), (.6, -.75, -.25), (.1, -.5, 1)); d = turtle(); d.pose(.3, (-2.2, -2, .4), (.7, -.6, .1), (.2, -.45, 1), 1.6); e = dolphin(); e.pose(.2, (2.2, -1, -1.2), (.9, -.5, .1), (0, -.1, 1), 1.4)
    for k, (sp, z, sc) in enumerate((("fusilier", -3., 1), ("anthias", -3.9, 1), ("butterfly", -4.8, 1), ("lantern", -5.5, 1))):
        L = SPEC[sp]['L']; n = 3; S = School(sp, n, lambda t, z=z, L=L: (np.array([[-1.6+i*2.0, -4, z] for i in range(n)]), np.array([[1, -.35, 0.]]*n))); S.base *= 1.4/L; S.L = 1.4; S.pose(.3)
    q = camera(24); look(q, (0, -19, .8), (0, 0, .4)); cycles(900, 1400, 100, 12); s = bpy.context.scene; s.render.image_settings.media_type = 'IMAGE'; s.render.image_settings.file_format = 'PNG'; s.render.filepath = sys.argv[1]; t = time.time(); bpy.ops.render.render(write_still=True); print("T", time.time()-t)
