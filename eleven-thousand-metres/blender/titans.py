"""The giants: colossal squid, giant shark, their fight, and the eye in the dark. Deliberately fictional in scale."""
from organic import *

def hide(name, cols, scale=1., crease=1., rough=.34, coat=.55, spots=.5, scars=.5):
    """Wet, creased, mottled hide. cols = (deep, mid, pale). Multiplied by the painted vertex colour."""
    m, t, out = mat(name); p = t.scalev(t.attr("rest").outputs['Vector'], (1/scale,)*3); c = t.attr("col").outputs['Color']
    a, b, f = t.noise(p, 2.6, 8, .62, .6), t.noise(p, 7.5, 8, .68, .9 if crease > .5 else .1), t.noise(p, 38, 5, .65); col = t.mix(t.ramp(a, .38, .62), cols[0], cols[1]); col = t.mix(t.m('MULTIPLY', t.ramp(b, .54, .64), .75), col, cols[2])
    ridge = lambda sc, k, w: t.ramp(t.m('ABSOLUTE', t.m('SUBTRACT', t.noise(t.scalev(p, k), sc, 7, .60, 1.6), .5)), w, 0.)
    r1, r2 = ridge(3.2, (1, 1.5, 1.5), .022), ridge(9., (1.6, 1, 1), .030); sv = t.n('TexVoronoi', {'Vector': p, 'Scale': 46.}).outputs[0]; dots = t.m('MULTIPLY', t.ramp(sv, .42, .22), t.ramp(t.noise(p, 6, 3), .40, .62))
    col = t.mix(t.m('MULTIPLY', dots, spots), col, tuple(k*.30 for k in cols[0])); cr = t.m('MAXIMUM', r1, t.m('MULTIPLY', r2, .6)); col = t.mix(t.m('MULTIPLY', cr, .55*crease), col, tuple(k*.25 for k in cols[0]))
    sc = t.m('MULTIPLY', ridge(1.3, (.35, 1.8, 1.8), .0045), t.ramp(t.noise(p, 1.7, 2), .52, .60)); col = t.mix(t.m('MULTIPLY', sc, scars), col, tuple(min(1, k*1.5+.05) for k in cols[2])); col = t.mix(1., col, c, 'MULTIPLY')
    h = t.m('ADD', t.m('ADD', t.m('MULTIPLY', b, .8), t.m('MULTIPLY', f, .22)), t.m('ADD', t.m('MULTIPLY', cr, -.55*crease), t.m('MULTIPLY', sc, .25)))
    t.set(out.inputs[0], t.pr(Base_Color=col, Roughness=t.ramp(f, .3, .7, rough*.75, rough*1.4), Coat_Weight=coat, Coat_Roughness=.18, Normal=t.bump(h, .75, .035*scale))); return m
def iris(name, inner=(.55, .36, .10), outer=(.10, .055, .02), slit=0., pupil=.36, glow=0.):
    """Eye shader: 'suv' holds disc coordinates (-1..1). slit > 0 narrows the pupil to a vertical blade."""
    m, t, out = mat(name); q = t.sep(t.attr("suv").outputs['Vector']); x, y = q[0], q[1]; r = t.m('SQRT', t.m('ADD', t.m('MULTIPLY', x, x), t.m('MULTIPLY', y, y))); an = t.m('ARCTAN2', y, x); v = t.n('CombineXYZ', {0: t.m('MULTIPLY', t.m('SINE', an), 5.), 1: t.m('MULTIPLY', t.m('COSINE', an), 5.), 2: t.m('MULTIPLY', r, 1.3)}).outputs[0]
    fb = t.noise(v, 3.6, 7, .72, .4); k = t.ramp(t.m('ADD', r, t.m('MULTIPLY', t.m('SUBTRACT', fb, .5), .35)), pupil*.9, .72); c = t.mix(k, inner, outer); c = t.mix(t.ramp(fb, .42, .68), c, tuple(z*2.0 for z in inner)); c = t.mix(t.ramp(fb, .46, .30), c, tuple(z*.12 for z in outer))
    pr = t.m('SQRT', t.m('ADD', t.m('POWER', t.m('DIVIDE', x, max(1e-3, 1-slit)), 2.), t.m('POWER', y, 2.))) if slit else r; ph = t.ramp(pr, pupil*1.04, pupil*.94); limb = t.ramp(r, .74, .84); c = t.mix(t.m('MAXIMUM', ph, limb), c, (.0015, .0015, .002)); d = dict(Base_Color=c, Roughness=.10, Coat_Weight=1., Coat_Roughness=.015, Specular_IOR_Level=.6)
    if glow: d.update(Emission_Color=c, Emission_Strength=glow)
    t.set(out.inputs[0], t.pr(**d)); return m
def eyeball(b, m, c, d, up, R, n=40, k=26, bulge=1.):
    """Sphere with disc coordinates centred on direction d; the iris spans the front half."""
    d, up = nrm(d), nrm(up); u = nrm(np.cross(up, d)); w = np.cross(d, u); th = np.linspace(0, math.pi*.62, k)[:, None]; ph = np.linspace(0, TAU, n, endpoint=False)[None]; P = np.array(c)+R*(np.cos(th)[..., None]*d*bulge+(np.sin(th)*np.cos(ph))[..., None]*u+(np.sin(th)*np.sin(ph))[..., None]*w); q = np.sin(np.minimum(th, math.pi/2))/.86; b.grid(P, m, cv=True, uv=np.stack([q*np.cos(ph), q*np.sin(ph)], -1))

SQ = ((.115, .022, .020), (.30, .075, .055), (.50, .34, .29))
class Kraken:
    """Colossal squid. Local frame in units of mantle length M: +X mantle tip, head at x=-1.05..-1.32, eyes on +-Y, arms run to -X.
    arms(i, s, t) -> (n,3) in units of M, face(i, s, t) -> direction the suckers look (n,3). lid(t): 0 closed .. 1 open."""
    def __init__(s, M, arms, face, lid=lambda t: 1., narm=8, nsuck=27, thick=1.):
        s.M, s.arms, s.face, s.lid = M, arms, face, lid; m = s.m = hide("KrakenHide", SQ, M*.42); b = MB(); s.g = 1.
        X = [0, -.05, -.18, -.40, -.66, -.88, -.975, -1.0, -1.004, -1.03, -1.09, -1.17, -1.25, -1.31, -1.36]; Hh = [.006, .045, .105, .158, .180, .176, .160, .148, .118, .108, .122, .140, .128, .105, .070]; Ww = [.006, .045, .110, .168, .192, .186, .168, .156, .124, .116, .136, .160, .142, .112, .072]
        T, B, W, q = rings([(x, h) for x, h in zip(X, Hh)], [(x, -h) for x, h in zip(X, Hh)], Ww, 420); P = loft(b, m, T*M, B*M, W*M, 220, 1., lambda u, v, P: np.ones(P.shape)*(.80+.45*fbm(P/M*3.2, 4, 7))[..., None]); V = b.v[-1]; C = np.array([1, 0, 0])*V; n = nrm(V-C)
        lum = fbm(V/M*np.array([3., 9., 9.])+40, 5, 3)-.5; fold = np.abs(fbm(V/M*np.array([5., 7., 7.])+40, 4, 9)-.5); x = V[:, 0]/M; V += n*M*(.016*lum-.008*np.exp(-(fold/.030)**2))[:, None]*ss(0, -.12, x)[:, None]; col = b.c[-1]; col *= (1-.6*np.exp(-((x+1.003)/.012)**2))[:, None]     # mantle collar shadow
        c1 = np.array((.80, .70, .68))
        for g in (-1, 1): foil(b, m, np.array([(.04, 0, .0), (.0, .0, g*.14), (-.10, .0, g*.27), (-.22, .02, g*.345)])*M, np.array([(-.52, 0, g*.12), (-.49, 0, g*.24), (-.42, .0, g*.31), (-.30, .02, g*.352)])*M, .035, col=c1)
        b.tube(np.array([(-.99, 0, -.105), (-1.07, 0, -.135), (-1.16, 0, -.150), (-1.19, 0, -.152)])*M, np.array([.060, .050, .040, .012])*M, m, 22, col=c1*.8)
        s.eb = MB(); im = iris("KrakenIris", (.24, .15, .050), (.050, .030, .012), pupil=.40); ER = s.ER = .088; s.ec = []
        for g in (-1, 1):
            d = nrm((-.05, g, .06)); c = np.array((-1.165, g*.105, .012)); s.ec.append((c, d)); eyeball(s.eb, im, c*M, d, (1, 0, 0), ER*M)
            u = nrm(np.cross((1, 0, 0), d)); w = np.cross(d, u); ph = np.linspace(0, TAU, 64, endpoint=False); k = np.linspace(0, TAU, 14, endpoint=False)      # brow ring and folds round the socket
            for rr, th_, off, cc in ((1.02, .20, .20, .75), (1.30, .16, .02, .95), (1.55, .13, -.18, 1.)): rad = rr*ER*(1+.05*np.sin(ph*3+rr*9)); th2 = th_*ER*(1+.35*np.sin(ph*2+rr*5)); Q = c[None, None]+(rad[:, None]+th2[:, None]*np.cos(k)[None])[..., None]*(np.cos(ph)[:, None, None]*u+np.sin(ph)[:, None, None]*w)+((off*ER)+th2[:, None]*np.sin(k)[None])[..., None]*d; b.grid(Q*M, m, cu=True, cv=True, col=c1*cc)
        s.eo = s.eb.obj("kraken_eyes", recalc=False); s.na = narm; rad = s.rad = lambda i, q: thick*(.070*(1-.90*q**.85)+.012*(1-q)**6)
        s.b = Dyn(b, "kraken", lambda V, t: V*np.stack([np.ones(len(V)), *(1+.035*np.sin(TAU*.32*t+V[:, 0]/M*2)*ss(-1., -.5, V[:, 0]/M)*ss(.02, -.2, V[:, 0]/M) for _ in (0, 1))], 1))
        s.l = Limbs(m, narm, lambda i, q, t: np.asarray(s.arms(i, q, t))*M, lambda i, q: rad(i, q)*M, 120, 26, "kraken_arms", col=lambda i, q: mixc(np.ones((len(q), 3)), (1.35, 1.0, .95), .5*q)*(.72+.5*fbm(np.stack([q*9, 0*q+i*3.3, 0*q], -1), 4, 5))[:, None]); s.l._tube = s._tube
        # suckers: two rows of stalked cups with a pale rim and a dark throat
        k, t, out = mat("KrakenSucker"); cc = t.attr("col").outputs['Color']; t.set(out.inputs[0], t.pr(Base_Color=cc, Roughness=.30, Coat_Weight=.6, Coat_Roughness=.15, Normal=t.bump(t.noise(t.attr("rest").outputs['Vector'], 5, 4), .25, .05))); prof = [(0, -.18), (.30, -.16), (.46, .05), (.60, .30), (.80, .42), (.98, .30), (1., .08), (.84, -.18), (.62, -.45), (.55, -.9)]; pc = [(.09, .03, .03), (.13, .045, .04), (.28, .12, .10), (.34, .19, .16), (.46, .31, .27), (.40, .25, .21), (.36, .20, .17), (.45, .22, .18), (.36, .13, .10), (.30, .09, .07)]
        s.ns = nsuck; N = s.N = narm*nsuck*2; sb = MB()
        for _ in range(N): sb.lathe(prof, (0, 0, 0), 'z', k, 16); sb.c[-1] = np.repeat(np.array(pc), 16, 0)
        s.sk = Dyn(sb, "kraken_suckers", s._suck); lb = MB(); s.lr = []
        for (c, d) in s.ec:      # eyelids: two shells that slide off the eyeball
            u = nrm(np.cross((1, 0, 0), d)); w = np.cross(d, u)
            for g in (1, -1): a = np.linspace(-1.75, 1.75, 40)[:, None]; e = np.linspace(0, 1.55, 16)[None]; Q = np.cos(e)[..., None]*(np.cos(a)[..., None]*d+np.sin(a)[..., None]*u)+g*(np.sin(e)*np.ones_like(a))[..., None]*w; lb.grid(Q*ER*1.045*M, m, col=c1*.85); s.lr.append((u, g, c, len(lb.v[-1])))
        s.ld = Dyn(lb, "kraken_lids", s._lids); s.a = Animal([s.b, s.l, s.sk, s.ld], [s.eo]); s.root = s.a.root
    def _tube(s, i, t):
        """Arm cross-section flattened on the sucker side, with a slight keel."""
        q = s.l.s; P = np.asarray(s.arms(i, q, t), float); T = nrm(np.gradient(P, axis=0)); f = np.asarray(s.face(i, q, t), float); f = nrm(f-T*(f*T).sum(1)[:, None]); w = np.cross(T, f); r = s.rad(i, q)*np.ones(len(q)); r[-1] *= .05; r[-2] *= .6; a = s.l.ph; C, S = np.cos(a), np.sin(a); hh = np.where(C > 0, C*.62, C*1.12); bump = 1+.05*np.sin(q*90+i)[:, None]*(S[None]**2); return ((P[:, None]+(r[:, None]*hh[None]*bump)[..., None]*f[:, None]+(r[:, None]*S[None]*bump)[..., None]*w[:, None])*s.M)
    def _suck(s, V, t):
        V = V.reshape(s.N, -1, 3); out = np.empty_like(V); j = 0; q = 1-(1-np.linspace(.10, .985, s.ns))**.82
        for i in range(s.na):
            P = np.asarray(s.arms(i, q, t), float); e = 1e-3; T = nrm(np.asarray(s.arms(i, np.minimum(q+e, 1), t))-np.asarray(s.arms(i, q-e, t))); f = np.asarray(s.face(i, q, t), float); f = nrm(f-T*(f*T).sum(1)[:, None]); w = np.cross(T, f); r = s.rad(i, q)
            for g in (-1, 1):
                sh = (.5*g)*r[:, None]*.0; c = P+f*(r*.60)[:, None]+w*(g*r*.50)[:, None]+T*(g*r*.22)[:, None]; z = nrm(f+w*g*.35); x = nrm(T-z*(T*z).sum(1)[:, None]); y = np.cross(z, x); R = np.stack([x, y, z], -1); k = r*.36*(1+.12*np.sin(np.arange(s.ns)*2.3+i)); blk = np.einsum('eab,evb->eva', R, V[j:j+s.ns])*k[:, None, None]+c[:, None]; out[j:j+s.ns] = blk; j += s.ns
        return (out*s.M).reshape(-1, 3)
    def _lids(s, V, t):
        o = 0; k = float(s.lid(t))
        for u, g, c, n in s.lr: R = np.array(Matrix.Rotation(-g*k*1.30, 3, Vector(u))); V[o:o+n] = V[o:o+n]@R.T+c*s.M; o += n
        return V
    def pose(s, t, loc, fwd, up=(0, 0, 1)): s.a.pose(t, loc, fwd, up); return s
def turtle(b0, L, n0, down, right, toward, bend, curl, wave=(.12, 1.2, 1.), lift=0., q=None, t=0., ph=0., tw=0.):
    """Arm centreline by integrating a heading in the (down, right) plane: natural curls with no kinks."""
    S = np.linspace(0, 1, 160); th = n0+bend*S+curl*S**3+wave[0]*np.sin(S*5-t*wave[1]+ph)*S; d = np.cos(th)[:, None]*down+np.sin(th)[:, None]*right+(lift*np.cos(S*2.2)+tw*np.sin(S*3+ph))[:, None]*toward; d = nrm(d); C = np.concatenate([[np.zeros(3)], np.cumsum((d[1:]+d[:-1])/2, 0)])*L/159; return np.array(b0)+np.stack([np.interp(q, S, C[:, k]) for k in range(3)], 1)

class Shark:
    """Giant macropredatory shark, length L, nose at the origin looking +X. jaw(t): 0 shut .. 1 wide."""
    def __init__(s, L=12., jaw=lambda t: .25, amp=.055, f=.55):
        s.L, s.jaw, s.amp, s.f = L, jaw, amp, f; b = MB(); m = hide("SharkHide", ((.36, .42, .46), (.50, .56, .60), (.66, .70, .72)), L*.20, .30, .46, .22, .10, 1.); s.bend = lambda t: 0.
        T = [(-.150, -.012), (-.100, -.006), (-.060, -.006), (-.040, -.013), (-.028, -.014), (.0, .008), (-.018, .026), (-.055, .046), (-.12, .066), (-.21, .085), (-.33, .100), (-.45, .092), (-.60, .062), (-.74, .034), (-.85, .018), (-.90, .015)]
        B = [(-.150, -.030), (-.115, -.043), (-.085, -.049), (-.066, -.050), (-.058, -.052), (-.066, -.060), (-.085, -.066), (-.115, -.073), (-.165, -.082), (-.23, -.092), (-.33, -.096), (-.45, -.082), (-.60, -.052), (-.74, -.027), (-.85, -.014), (-.90, -.012)]
        W = [.030, .043, .046, .045, .043, .040, .052, .064, .076, .086, .092, .084, .055, .028, .016, .008]; T, B, W, q = rings(T, B, W, 420); s.T, s.B, s.W = T, B, W; NV = 190
        def col(u, v, P):
            x = -P[..., 0]/L; z = P[..., 2]/L; n = fbm(P/L*np.array([9., 1., 1.]), 5, 2)-.5; bl = ss(-.24, .02, v+n*.42-.12*np.exp(-((x-.09)/.05)**2)); c = mixc((.92, .95, .95), (.20, .27, .33), bl); c = mixc(c, (.13, .18, .23), ss(.45, 1., v)*.8); ins = ss(.290, .264, u); c = mixc(c, (.34, .075, .070), ins); c = mixc(c, (.05, .012, .012), ss(.12, .0, u)); return c*(.88+.30*fbm(P/L*34, 4, 5))[..., None]
        P = loft(b, m, T*L, B*L, W*L, NV, .90, col, gape=(.17*L, .055*L)); V = b.v[-1]; x = -V[:, 0]/L; z = V[:, 2]/L; ring = np.repeat(np.arange(420), NV); body = ring > 150
        for k in range(5):      # gill slits: real grooves
            xc = .205+.021*k+.10*(z+.02)**2*20; g = np.exp(-((x-xc)/.0036)**2)*ss(.050-.004*k, .028, np.abs(z+.012))*body; V[:, 1] *= 1-.105*g; b.c[-1] *= (1-.90*g)[:, None]; l = np.exp(-((x-xc+.0075)/.0045)**2)*ss(.050, .028, np.abs(z+.012))*body; V[:, 1] *= 1+.022*l
        d = nrm(V*np.array([0, 1, 1.])); V += d*(L*.0022*(fbm(V/L*np.array([22., 30., 30.]), 4, 6)-.5)*2*body)[:, None]; s.rest = None
        tm = simple("SharkTooth", (.80, .76, .66), .22, 0., None, Coat_Weight=.5); s.nb = b.n; lipU, lipL = 4*419//15, 3*419//15+6; s.tj = []; R = P.reshape(420, NV, 3)
        for ring_, sgn, N, H0 in ((lipU+2, -1, 30, .0155), (lipL+2, 1, 28, .0125)):
            a = np.linspace(-math.pi/2, 1.5*math.pi, NV, endpoint=False); half = [j for j in range(NV) if (math.sin(a[j]) > -.12 if sgn < 0 else math.sin(a[j]) < .12)]; half = sorted(half, key=lambda j: R[ring_, j, 1]); E = R[ring_, half]; ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]
            for row in (0, 1):
                for i in range(N):
                    u = (i+.5+.5*row)/N*ln[-1]; c = np.array([np.interp(u, ln, E[:, k]) for k in range(3)]); u2 = min(u+ln[-1]*.004, ln[-1]); tg = nrm(np.array([np.interp(u2, ln, E[:, k]) for k in range(3)])-np.array([np.interp(u2-ln[-1]*.008, ln, E[:, k]) for k in range(3)])); e = abs(2*(u/ln[-1])-1); h = H0*L*(1-.62*e**1.6)*(.75 if row else 1)*(1+.14*math.sin(i*7.3)); up_ = np.array([-.10-.25*row, -.10*np.sign(c[1])*e, sgn*1.]); up_ = nrm(up_); w = h*.44; nn = nrm(np.cross(tg, up_)); c = c-up_*h*.18+np.array([-.004*L*(1+1.6*row), -np.sign(c[1])*.003*L*(1+row), 0]); prof = np.array([(0, 1), (.16, .72), (.40, .36), (.86, .06), (1., -.15)]); ring8 = []
                    for (ww, hh) in prof[::-1]: ring8.append([c+up_*h*hh+tg*w*max(ww, .02)*math.cos(y)+nn*w*.36*max(ww, .02)*math.sin(y)-np.array([1., 0, 0])*h*.22*hh*hh for y in np.linspace(0, TAU, 8, endpoint=False)])
                    b.grid(np.array(ring8), tm, cv=True); s.tj.append((b.n-40, b.n, sgn > 0))
        fc = np.array((.22, .29, .35)); f_ = lambda le, te, th=.09: foil(b, m, np.array(le)*L, np.array(te)*L, th, col=fc)
        f_([(-.345, 0, .094), (-.405, 0, .160), (-.455, 0, .212)], [(-.455, 0, .086), (-.470, 0, .135), (-.488, 0, .205)]); f_([(-.735, 0, .034), (-.755, 0, .050), (-.768, 0, .058)], [(-.768, 0, .028), (-.774, 0, .042), (-.780, 0, .056)]); f_([(-.745, 0, -.024), (-.768, 0, -.042), (-.782, 0, -.050)], [(-.778, 0, -.018), (-.784, 0, -.036), (-.792, 0, -.049)])
        f_([(-.868, 0, .012), (-.945, 0, .110), (-1.02, 0, .185)], [(-.925, 0, .0), (-.975, 0, .085), (-1.034, 0, .180)]); f_([(-.862, 0, -.008), (-.925, 0, -.080), (-.985, 0, -.142)], [(-.925, 0, .004), (-.952, 0, -.060), (-.998, 0, -.138)])
        for g in (-1, 1): f_([(-.275, g*.070, -.058), (-.340, g*.155, -.092), (-.425, g*.232, -.130)], [(-.360, g*.064, -.062), (-.395, g*.140, -.094), (-.440, g*.226, -.130)], .10); f_([(-.585, g*.036, -.044), (-.615, g*.066, -.066), (-.640, g*.080, -.076)], [(-.635, g*.026, -.040), (-.645, g*.052, -.062), (-.655, g*.076, -.076)])
        em = simple("SharkEye", (.004, .004, .005), .04, 0., None, Coat_Weight=1.)
        for g in (-1, 1):
            j = np.argmin(np.abs(x[:s.nb]-.074)+np.abs(z[:s.nb]-.018)+(np.sign(V[:, 1]) != g)*9+(~body)*9); p0 = V[j]; b.ell(p0*[1, .925, 1], (.0072*L, .0050*L, .0072*L), em, 24, 16); ph = np.linspace(0, TAU, 30, endpoint=False); k = np.linspace(0, TAU, 10, endpoint=False); Q = p0*[1, .90, 1]+np.stack([(.0082*L+.0022*L*np.cos(k)[None])*np.cos(ph)[:, None], g*(-.0022*L+.0022*L*np.sin(k)[None]*np.ones((30, 1))), (.0074*L+.0022*L*np.cos(k)[None])*np.sin(ph)[:, None]], -1); b.grid(Q, m, cu=True, cv=True, col=(.10, .13, .16)); jn = np.argmin(np.abs(x[:s.nb]-.026)+np.abs(z[:s.nb]-.0)+(np.sign(V[:, 1]) != g)*9+(~body)*9); b.ell(V[jn]*[1, .97, 1], (.0040*L, .0012*L, .0016*L), em, 12, 8)
        s.low = np.zeros(b.n, bool); ang = np.tile(np.sin(np.linspace(-math.pi/2, 1.5*math.pi, NV, endpoint=False)), 420); s.lw = np.zeros(b.n); s.lw[:s.nb] = ss(.18, -.30, ang)*ss(.185, .135, x[:s.nb])
        for a, e, lo_ in s.tj: s.lw[a:e] = 1. if lo_ else 0.
        s.d = Dyn(b, "shark", s._pose); s.a = Animal([s.d]); s.root = s.a.root
    def _pose(s, V, t):
        L = s.L; h = np.array([-.150, 0, -.018])*L; a = (.10-.52*float(s.jaw(t)))*-1*s.lw; q = V-h; c, sn = np.cos(a), np.sin(a); V = np.stack([q[:, 0]*c-q[:, 2]*-sn*1., q[:, 1], -q[:, 0]*sn+q[:, 2]*c], 1)+h; V[:, 0] -= 0; return swim(V, t, L, s.f, s.amp, 1.05, .10, turn=float(s.bend(t)))
    def axis(s, x, t):
        """World-free centreline: points and mean radius at body stations x (0 nose .. 1 tail)."""
        P = np.stack([-x*s.L, 0*x, np.interp(-x, (s.T[150:, 0]+s.B[150:, 0])[::-1]/2, (s.T[150:, 1]+s.B[150:, 1])[::-1]/2)*s.L], 1); r = np.interp(-x, s.T[150:, 0][::-1], s.W[150:][::-1])*s.L; rz = np.interp(-x, s.T[150:, 0][::-1], ((s.T-s.B)[150:, 1]/2)[::-1])*s.L; return swim(P.copy(), t, s.L, s.f, s.amp, 1.05, .10, turn=float(s.bend(t))), r, rz
    def pose(s, t, loc, fwd, up=(0, 0, 1)): s.a.pose(t, loc, fwd, up); return s
def cells(a, b, seed=0):
    """Worley cells on numpy arrays: (F1, F2-F1, cell id 0..1)."""
    ia, ib = np.floor(a), np.floor(b); f1 = np.full(a.shape, 9.); f2 = f1.copy(); d_ = np.zeros(a.shape); H = lambda p, q, k: np.modf(np.abs(np.sin(p*127.1+q*311.7+seed*17.3+k*74.7)*43758.5453))[0]
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): p, q = ia+i, ib+j; d = np.hypot(p+.15+.7*H(p, q, 0)-a, q+.15+.7*H(p, q, 1)-b); n = d < f1; f2 = np.where(n, f1, np.minimum(f2, d)); d_ = np.where(n, H(p, q, 2), d_); f1 = np.where(n, d, f1)
    return f1, f2-f1, d_
def spike(b, m, p, d, l, r, col, bend=(0, 0, 0), n=14):
    d = nrm(d); q = np.linspace(-.15, 1, 12)[:, None]; b.tube(np.array(p)+d*l*q+np.array(bend)*l*q.clip(0)**2, r*(1-q[:, 0].clip(0)**1.2*.95)*(1+.06*np.sin(q[:, 0]*40)), m, n, col=np.array(col))
class Reptile:
    """Armoured marine reptile. Unit = skull length H; nose at the origin looking +X. body=False builds only the head and neck (the colossus)."""
    def __init__(s, H, body=True, jaw=lambda t: .1, glow=0., spikes=1., tall=1., cols=((.040, .052, .050), (.105, .120, .110), (.30, .32, .28)), res=1., wide=1., eyecol=(.80, .62, .16)):
        s.H, s.jaw, s.body, s.tall = H, jaw, body, tall; m = s.m = hide("ReptileHide%d" % body, cols, H*.55, 1., .42, .35, .25, .5); b = MB(); W_ = wide
        X = np.array([.0, -.012, -.05, -.12, -.25, -.40, -.52, -.62, -.74, -.88, -1.02, -1.2]); Tz = [.030, .070, .105, .128, .135, .165, .232, .262, .268, .262, .262, .27]; Bz = [-.004, -.022, -.032, -.034, -.034, -.036, -.040, -.050, -.075, -.12, -.17, -.22]; Ww = np.array([.030, .080, .125, .150, .160, .195, .262, .315, .345, .345, .325, .32])*W_
        nu, nv = int(520*res), int(300*res); T, B, W, q = rings(list(zip(X, Tz)), list(zip(X, Bz)), Ww, nu, s=-X*1.); ang = np.linspace(-math.pi/2, 1.5*math.pi, nv, endpoint=False); sn = np.sin(ang)
        def paint(P, x, v, low=False):
            f1, e, cid = s._plates(x, v if not low else v*.7, P); g = .62+.55*cid; crack = ss(.02, .16, e); c = np.ones(P.shape)*(g*(.35+.65*crack))[..., None]; up_ = ss(-.15, .6, v)[..., None]; c = c*(np.array((.70, .72, .72))*(1-up_)+np.array((1.05, 1.05, 1.0))*up_); return c
        P = loft(b, m, T*H, B*H, W*H, nv, .86, lambda u, v, P: np.ones(P.shape), pz=.9); V = b.v[-1]; x = -P[..., 0]/H; v = np.ones((nu, 1))*sn[None]; y = P[..., 1]/H; z = P[..., 2]/H; f1, e, cid = s._plates(x, v, P)
        n = np.stack([np.zeros_like(y), y/np.maximum(np.interp(x[:, 0], -X, Ww)[:, None]**2, 1e-4), (z-.09)/.03], -1); n = nrm(n); n[..., 0] = .9*ss(.10, 0, x); n = nrm(n); top = ss(-.05, .35, v); dsp = np.zeros_like(x)
        dsp += top*(.011+.010*cid)*ss(0, .22, e)*ss(0, .05, x)                                                          # plates
        ay = np.abs(y)/np.maximum(np.interp(x[:, 0], -X, Ww)[:, None], 1e-4); dsp += .060*np.exp(-((x-.545+.10*(ay-.7))/.075)**2)*np.exp(-((ay-.74)/.17)**2)*(v > 0)      # brow
        dsp += .022*np.exp(-((ay-.50+.25*x)/.13)**2)*ss(.08, .16, x)*ss(.52, .40, x)*(v > .1)                              # paired snout keels
        dsp -= .070*np.exp(-((x-.505)/.055)**2)*np.exp(-((v-.30)/.24)**2)                                                 # orbit
        dsp += .030*np.exp(-((x-.80)/.13)**2)*np.exp(-((v-.05)/.35)**2)+.028*np.exp(-((x-.075)/.045)**2)*np.exp(-((ay-.50)/.22)**2)*(v > .2)      # jaw muscle, nostril bosses
        dsp += (fbm(P/H*np.array([16., 16., 16.]), 5, 3)-.5)*.013+(fbm(P/H*5., 4, 8)-.5)*.020*ss(.05, .2, x)
        V += (n*dsp[..., None]*H).reshape(-1, 3); C = paint(P, x, v); C *= (1-.88*(np.exp(-((x-.505)/.045)**2)*np.exp(-((v-.30)/.20)**2)))[..., None]; pal = ss(-.72, -.92, v)[..., None]*ss(1.05, .9, x)[..., None]; C = C*(1-pal)+np.array((1.7, .42, .36))*pal; b.c[-1] = C.reshape(b.c[-1].shape); Vg = V.reshape(nu, nv, 3); s.Vg = Vg
        dk = simple("ReptileDark", (.004, .004, .004), .5); near = lambda xx, yy: Vg[(np.abs(x-xx)+np.abs(y-yy)+(v < .15)*9).reshape(nu, nv).argmin()//nv, (np.abs(x-xx)+np.abs(y-yy)+(v < .15)*9).reshape(nu, nv).argmin() % nv]
        for g in (-1, 1): p0 = near(.045, g*.062*W_); b.ell(p0+np.array([.004, 0, -.006])*H, (.020*H, .015*H, .013*H), dk, 20, 12); s._ring(b, m, p0+np.array([.0, 0, .000])*H, nrm((.62, g*.32, .70)), .023*H, .0085*H, (.55, .58, .56))
        s.eb = MB(); im = iris("ReptileIris%d" % body, eyecol, tuple(k*.35 for k in eyecol), .74, .74, glow); s.ec = []
        for g in (-1, 1):
            c = np.array((-.500, g*.232*W_, .150))*H; d = nrm((.80, g*.62, .06)); eyeball(s.eb, im, c-d*.012*H, d, (0, 0, 1), .044*H); hd = np.array([(-.405, .165, .165), (-.445, .222, .192), (-.500, .262, .212), (-.570, .290, .212), (-.65, .300, .19)])*H; hd[:, 1] *= g*W_; b.tube(PI(np.arange(5.), hd)(np.linspace(0, 4, 40)), np.interp(np.linspace(0, 1, 40), [0, .3, .6, 1], [.010, .032, .036, .012])*H*(1+.12*np.sin(np.arange(40)*1.3)), m, 20, col=np.array((.85, .87, .85))); s._ring(b, m, c+d*.018*H, d, .050*H, .013*H, (.50, .52, .50)); s._ring(b, m, c+d*.004*H, d, .066*H, .016*H, (.7, .72, .7))
        sp = (1.0, .98, .88); R = np.random.default_rng(4)
        for g in (-1, 1):      # brow horns, temple frill, crown
            for xx, yy, zz, dd, l, r in ((-.60, .235, .275, (-.55, .55, .75), .10, .030), (-.70, .300, .255, (-.60, .85, .45), .12, .032), (-.80, .335, .190, (-.60, 1., .15), .11, .030), (-.88, .335, .110, (-.6, 1., -.1), .09, .026), (-.72, .180, .285, (-.6, .25, .9), .10, .028), (-.86, .230, .275, (-.7, .45, .8), .13, .032), (-.98, .120, .285, (-.6, .18, 1.), .14, .034), (-.52, .170, .245, (-.3, .3, .9), .045, .022), (-.66, .100, .275, (-.5, .1, 1.), .06, .022)): spike(b, m, np.array((xx, g*yy*W_, zz))*H, np.array((dd[0], g*dd[1], dd[2])), l*H*spikes, r*H, sp, (-.25, 0, .05))
        for i in range(5): spike(b, m, np.array((-.62-.11*i, 0, .283))*H, (-.6, 0, 1.), (.07+.018*i)*H*spikes, .026*H, sp, (-.2, 0, 0))
        tm = simple("ReptileTooth%d" % body, (.62, .56, .42) if body else (.27, .25, .19), .28, 0., None, Coat_Weight=.4); s.nt = []
        def teeth(b, sgn, N, xs, wf, zf, H0):
            for g in (-1, 1):
                for i in range(N): xx = xs[0]+(xs[1]-xs[0])*(i/(N-1))**1.1; l = H0*(.55+.65*abs(math.sin(i*2.1+.6)))*(1.15 if i < 3 else 1)*H; tooth(b, tm, np.array((-xx, g*wf(xx), zf(xx)))*H, (.18, g*.14, sgn), l, l*.24, (-.18, 0, 0))
        [tooth(b, tm, np.array((-.004-.35*abs(yy), yy*W_, .010-.2*abs(yy)))*H, (.12, 0, -1), l*H, l*H*.25, (-.15, 0, 0)) for yy, l in ((-.070, .040), (-.030, .052), (.030, .052), (.070, .040))]; teeth(b, -1, 17, (.02, .66), lambda q: np.interp(q, -X, Ww)*.86, lambda q: np.interp(q, -X, Bz)+.006, .062 if body else .046); s.up = b.n
        # lower jaw: its own shell, hinged behind the eye
        j = MB(); Xj = np.array([-.012, -.03, -.09, -.20, -.36, -.52, -.68, -.82, -.92]); Tj = [-.046, -.040, -.038, -.040, -.044, -.050, -.062, -.085, -.10]; Bj = [-.060, -.088, -.108, -.118, -.130, -.155, -.190, -.215, -.20]; Wj = np.array([.030, .085, .125, .143, .172, .225, .285, .305, .27])*W_
        Tj, Bj, Wj2, _ = rings(list(zip(Xj, Tj)), list(zip(Xj, Bj)), Wj, int(300*res), s=-Xj); Pj = loft(j, m, Tj*H, Bj*H, Wj2*H, int(220*res), .86, lambda u, v, P: np.ones(P.shape), pz=.9); vj = np.ones((Pj.shape[0], 1))*np.sin(np.linspace(-math.pi/2, 1.5*math.pi, Pj.shape[1], endpoint=False))[None]; xj = -Pj[..., 0]/H; f1, e, cid = s._plates(xj, vj*.7, Pj); nj = nrm(np.stack([0*xj, Pj[..., 1]/H/.05, (Pj[..., 2]/H+.1)/.03], -1)); low = ss(.35, -.05, vj); j.v[-1] += (nj*(low*(.008+.009*cid)*ss(0, .2, e)+(fbm(Pj/H*14., 5, 6)-.5)*.014)[..., None]*H).reshape(-1, 3); inn = ss(.72, .92, vj)[..., None]; Cj = np.ones(Pj.shape)*((.45+.4*cid)*(.4+.6*ss(.02, .16, e)))[..., None]; j.c[-1] = (Cj*(1-inn)+np.array((1.6, .40, .35))*inn).reshape(j.c[-1].shape); [tooth(j, tm, np.array((-.018-.3*abs(yy), yy*W_, -.052))*H, (.12, 0, 1), .034*H, .009*H, (-.1, 0, 0)) for yy in (-.052, -.012, .024, .060)]; teeth(j, 1, 15, (.04, .60), lambda q: np.interp(q, -Xj, Wj)*.84, lambda q: np.interp(q, -Xj, [-.046, -.040, -.038, -.040, -.044, -.050, -.062, -.085, -.10])-.004, .050); s.jd = Dyn(j, "rept_jaw", s._jaw)
        s.wing = []; s.neck = b.n
        if body:
            Xb = np.array([-.72, -.9, -1.15, -1.5, -2.0, -2.6, -3.2, -3.9, -4.7, -5.5, -6.1, -6.4]); Tb = np.array([.20, .24, .25, .28, .32, .32, .34, .26, .18, .12, .07, .05]); Bb = -np.array([.12, .20, .25, .30, .36, .36, .37, .26, .17, .10, .06, .04]); Wb = np.array([.22, .27, .28, .31, .36, .35, .37, .24, .14, .08, .045, .03]); T, B, W, q = rings(list(zip(Xb, Tb)), list(zip(Xb, Bb)), Wb, 420, s=-Xb); Pb = loft(b, m, T*H, B*H, W*H, 200, .95, lambda u, v, P: np.ones(P.shape)); xb = -Pb[..., 0]/H; vb = np.ones((420, 1))*np.sin(np.linspace(-math.pi/2, 1.5*math.pi, 200, endpoint=False))[None]; f1, e, cid = cells(xb*8, np.arcsin(vb.clip(-1, 1))*5+.5*(np.floor(xb*8) % 2), 3); nb = nrm(np.stack([0*xb, Pb[..., 1], Pb[..., 2]], -1)); tp = ss(0, .6, vb); b.v[-1] += (nb*(tp*.014*ss(0, .2, e)+(fbm(Pb/H*6., 5, 2)-.5)*.03)[..., None]*H).reshape(-1, 3); b.c[-1] = (np.ones(Pb.shape)*((1.05-.45*ss(-.1, -.7, vb))[...]*.0+(.75+.35*ss(.1, -.7, vb))*(.5+.5*ss(0, .2, e)))[..., None]).reshape(b.c[-1].shape)
            for i in range(22): xx = 1.15+.18*i; spike(b, m, np.array((-xx, 0, np.interp(xx, -Xb, Tb)-.01))*H, (-.7, 0, 1.), (.12-.0028*i)*H, .038*H, sp, (-.2, 0, 0))
            f_ = lambda le, te, th: foil(b, m, np.array(le)*H, np.array(te)*H, th, col=np.array((.85, .9, .88)))
            f_([(-5.75, 0, .05), (-6.25, 0, .30), (-6.75, 0, .52)], [(-6.35, 0, .02), (-6.55, 0, .26), (-6.85, 0, .50)], .07); f_([(-5.6, 0, -.05), (-6.2, 0, -.52), (-6.95, 0, -.95)], [(-6.35, 0, -.02), (-6.70, 0, -.46), (-7.1, 0, -.92)], .07)
            for x0, y0, sp_, ch in ((-1.62, .27, 1.95, .74), (-3.25, .28, 1.15, .38)):
                for g in (-1, 1): a0 = b.n; f_([(x0, g*y0, -.20), (x0-.10*sp_, g*(y0+.40*sp_), -.26), (x0-.42*sp_, g*(y0+.80*sp_), -.30), (x0-.72*sp_, g*(y0+1.0*sp_), -.32)], [(x0-ch, g*y0, -.20), (x0-ch-.16*sp_, g*(y0+.36*sp_), -.26), (x0-ch*.7-.44*sp_, g*(y0+.76*sp_), -.30), (x0-.80*sp_, g*(y0+.99*sp_), -.32)], .10); s.wing.append((a0, b.n, np.array((x0-ch/2, g*y0, -.20))*H, g, sp_*H, 0. if x0 > -2 else 1.6))
        s.flap = lambda t: (.45*math.sin(t*2.4)-.15, .3); s.d = Dyn(b, "reptile", s._pose); [v.__setitem__((slice(None), 2), v[:, 2]*tall) for v in s.eb.v]; s.eo = s.eb.obj("rept_eyes", recalc=False); s.a = Animal([s.d, s.jd], [s.eo]); s.root = s.a.root
    def _plates(s, x, v, P): th = np.arcsin(np.clip(v, -1, 1)); k = 1+.7*ss(.45, .1, x); return cells(x*13*k+.0, np.sign(P[..., 1])*(math.pi/2-th)*3.2*k+.5*np.sign(P[..., 1]), 5)
    def _ring(s, b, m, c, d, R, r, col):
        d = nrm(d); u = nrm(np.cross((0, 0, 1.), d)); w = np.cross(d, u); ph = np.linspace(0, TAU, 40, endpoint=False); k = np.linspace(0, TAU, 12, endpoint=False); rr = r*(1+.35*np.sin(ph*2+1)+.15*np.sin(ph*7)); Q = c+((R+rr[:, None]*np.cos(k)[None])[..., None]*(np.cos(ph)[:, None, None]*u+np.sin(ph)[:, None, None]*w*.86))+(rr[:, None]*np.sin(k)[None])[..., None]*d; b.grid(Q, m, cu=True, cv=True, col=np.array(col))
    def _jaw(s, V, t): h = np.array([-.84, 0, -.09])*s.H; a = .62*float(s.jaw(t)); q = V-h; c, n = math.cos(a), math.sin(a); P = np.stack([q[:, 0]*c+q[:, 2]*n, q[:, 1], -q[:, 0]*n+q[:, 2]*c], 1)+h; P[:, 2] *= s.tall; return P
    def _pose(s, V, t):
        V[:, 2] *= s.tall
        if not s.body: return V
        H = s.H
        for a, e, c, g, L, ph in s.wing: q = V[a:e]-c; r = np.abs(q[:, 1])/L; fl, tw = s.flap(t-ph*.35); an = fl*(1+.8*r); cs, sn = np.cos(an), np.sin(an); y, z = np.abs(q[:, 1]), q[:, 2]; q[:, 1], q[:, 2] = g*(y*cs-z*0), y*sn+z; V[a:e] = q+c
        x = np.clip(-V[:, 0]/H-1.3, 0, 6); k = 1.05; A = .035*x**1.55*H*.55; w = k*x-t*2.6; dy = A*np.sin(w); V[:, 1] += dy; V[:, 2] += -.030*x**2*H*float(getattr(s, 'arch', 0.)); return V
    def pose(s, t, loc, fwd, up=(0, 0, 1)): s.a.pose(t, loc, fwd, up); return s
if __name__ == "__main__":
    import sys, time; what, out = sys.argv[1:3]; reset(); world((.10, .16, .22), (.02, .03, .05), 1.); c = camera(35)
    if what == 'k':
        dn, rt, tw = np.array((-1., 0, 0)), np.array((0, 0, 1.)), np.array((0, 1., 0)); A = [(-1.0, -.5, -2.6), (-.55, .2, 2.2), (-.15, -.5, 1.8), (.2, .6, -1.5), (.55, .3, 2.6), (1.0, .5, 2.4), (-.3, .5, -2.), (.35, -.6, -2.2)]
        path = lambda i, q, t: turtle((-1.30, .05*math.cos(i*2.4), .10*A[i][0]), 1.55, A[i][0], dn, rt, tw, A[i][1], A[i][2], q=q, t=t, ph=i*1.7, lift=.25*math.cos(i*2.1)); face = lambda i, q, t: np.ones((len(q), 1))*(tw*1.+rt*(.7 if i % 2 else -.7)); K = Kraken(10., path, face); K.pose(.4, (0, 0, 8), (-.2, .05, 1), (1, 0, .2)); light('AREA', 9000, (.85, .95, 1), 8, (-14, -20, 10), (0, 0, -3)); light('AREA', 6000, (.4, .65, 1), 10, (16, 10, 14), (0, 0, 0)); look(c, (0, -36, -2), (0, 0, -4))
    elif what in 'rc':
        S = Reptile(10., what == 'r', lambda t: .55 if what == 'r' else .06, 0. if what == 'r' else 2., 1. if what == 'r' else 1.2, tall=1. if what == 'r' else 1.4); S.pose(.4, (0, 0, 0), (.25, -1, -.12) if what == 'c' else (.35, -1, .0)); light('AREA', 14000, (.8, .95, 1), 14, (6, -16, 26), (0, 6, 0)); light('AREA', 5000, (.4, .65, 1), 14, (-22, -14, -2), (0, 6, 0)); look(c, *(((0, -34, 1), (0, 5, 0)) if what == 'r' else ((0, -19, .5), (0, 4, .4))))
    else:
        S = Shark(12., lambda t: .75); S.pose(.3, (0, 0, 0), (1, 0, 0)); light('AREA', 4000, (.9, .97, 1), 8, (4, -10, 12), (-3, 0, 0)); light('AREA', 1200, (.4, .65, 1), 10, (4, -14, -6), (-2, 0, 0)); look(c, *(((5., -7., -1.0), (-1.4, 0, 0)) if what == 'h' else ((-2, -22, 1), (-6, 0, 0))))
    cycles(900, 1100 if what in 'krc' else 700, 100, 16, 1, 6, 3); sc = bpy.context.scene; sc.render.image_settings.media_type = 'IMAGE'; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
