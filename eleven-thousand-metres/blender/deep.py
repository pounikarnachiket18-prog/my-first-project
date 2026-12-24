"""Twilight to hadal animals, modelled on documented species."""
from organic import *
from shallow import School, SPEC, flock
from titans import hide, iris, eyeball
wet = lambda name, scale, crease=.8, rough=.36, coat=.45, spots=.5, scars=.35: hide(name, ((.42, .38, .37), (.92, .90, .88), (1.45, 1.36, 1.28)), scale, crease, rough, coat, spots, scars)      # same hide, tinted by the painted colour

# ------------------------------------------------------------------ gelatinous
def comb_jelly(L=.09):
    """Mertensia-like ctenophore: eight comb rows that split light into moving rainbows, two branched tentacles."""
    th = np.linspace(0, math.pi, 60); ph = np.linspace(0, TAU, 160, endpoint=False); g = gel("CombGel", (.72, .86, .95), .035, .75, .015, 2.2, .06, (.4, .7, 1)); b = MB()
    R = lambda p, t: (.36+.022*np.cos(8*p))*np.sin(t)**.82*(1-.10*np.cos(t)); shape = lambda k: np.stack([np.cos(th)[:, None]*.5*np.ones_like(ph)*k, R(ph, th[:, None])*np.cos(ph)*k, R(ph, th[:, None])*np.sin(ph)*.86*k], -1)*L; b.grid(shape(1), g, cv=True)
    i = gel("CombGut", (.95, .62, .52), .16, .8, .02, 1.3, .2, (1, .5, .4)); b.lathe([(.0, .20), (.035, .16), (.05, .05), (.085, -.05), (.06, -.18), (.05, -.34), (.09, -.44)], (0, 0, 0), 'x', i, 20); b.v[-1] *= L
    for s in (-1, 1): b.tube(np.array([(-.02, s*.05, 0), (-.05, s*.13, 0), (.06, s*.20, 0), (.16, s*.21, 0)])*L, np.array([.012, .02, .035, .02])*L, i, 10)
    k, t, out = mat("CombRows"); u = t.sep(t.attr("suv").outputs['Vector']); T = t.n('Value'); T.name = "TIME"; w = t.m('ADD', t.m('MULTIPLY', u[0], 1.6), t.m('MULTIPLY', T.outputs[0], -1.1)); hue = t.m('FRACT', t.m('ADD', t.m('MULTIPLY', u[0], 2.2), t.m('ADD', t.m('MULTIPLY', T.outputs[0], -.55), t.m('MULTIPLY', u[1], .37))))
    beat = t.ramp(t.m('SINE', t.m('MULTIPLY', w, TAU*2.)), -.2, 1., .10, 1.); pl = t.ramp(t.m('SINE', t.m('MULTIPLY', u[0], TAU*46)), -.3, .5, .15, 1.); c = t.n('HueSaturation', {'Hue': .5, 'Saturation': 1., 'Value': 1., 'Color': t.n('CombineColor', {0: hue, 1: .82, 2: 1.}, mode='HSV').outputs[0]}).outputs[0]
    t.set(out.inputs[0], t.n('AddShader', {0: t.n('BsdfTransparent', {0: (.8, .85, .9)}), 1: t.n('Emission', {0: c, 1: t.m('MULTIPLY', t.m('MULTIPLY', beat, pl), 2.6)})}))
    for r in range(8):
        p = TAU*(r+.5)/8; tt = np.linspace(.42, 2.55, 70); w = np.linspace(-.055, .055, 4); P = np.array([[(math.cos(a)*.505, (R(p+d, a)+.006)*math.cos(p+d), (R(p+d, a)+.006)*math.sin(p+d)*.86) for d in w] for a in tt])*L; uu = np.stack(np.meshgrid(np.linspace(0, 1, 70), np.full(4, r/8.), indexing='ij'), -1); b.grid(P, k, uv=uu)
    tg = gel("CombTent", (.95, .75, .70), .5, .9, .10, 1., .3)
    def path(i, s, t):
        s0 = -1 if i % 2 else 1; 
        if i < 2: q = s*2.6; return np.stack([.17+.05*q-.9*q**1.15*.8, s0*(.21+.16*q+.05*np.sin(q*4-t*1.2+i)), .05*np.sin(q*3.1-t*.9+i*2)-.12*q], 1)*L
        j = (i-2)//2; a = path(1 if s0 < 0 else 0, np.array([.12+.86*j/21]), t)[0]/L; ln = .30*math.sin(math.pi*(.1+.85*j/21))+.05; return a*L+np.stack([-.25*s*ln, s0*.35*s*ln+.03*np.sin(s*5+t+j), -s*ln-.02*np.sin(s*4-t*1.4+j)], 1)*L
    lb = Limbs(tg, 46, path, lambda i, s: (.0085 if i < 2 else .0032)*L*(1-.6*s), 24, 5, "comb_tent")
    def f(V, t): V[:, 1:] *= (1+.03*np.sin(TAU*.35*t+V[:, :1]/L*3)); k.node_tree.nodes["TIME"].outputs[0].default_value = t; return V
    return Animal([Dyn(b, "comb_jelly", f), lb])

def atolla(D=.13):
    """Atolla: coronate deep-red jelly with a burglar-alarm ring of blue light. Bell faces +X."""
    g = gel("AtollaBell", (.62, .05, .035), .55, .97, .02, 1., .12, (.8, .05, .02)); core = skin("AtollaCore", .4, bump=(30, .1, .01), scale=.1, sss=.2); R = D/2; bl = gel("AtollaRim", (.75, .22, .20), .22, .8, .03, 1.2, .15); k, t, out = mat("AtollaFlash"); u = t.sep(t.attr("suv").outputs['Vector']); T = t.n('Value'); T.name = "TIME"
    w = t.m('FRACT', t.m('SUBTRACT', t.m('MULTIPLY', u[1], 3.), t.m('MULTIPLY', T.outputs[0], .9))); t.set(out.inputs[0], t.n('AddShader', {0: t.n('BsdfTransparent'), 1: t.n('Emission', {0: (.05, .32, 1.), 1: t.m('ADD', t.m('MULTIPLY', t.m('MULTIPLY', t.ramp(w, .55, 1.), t.ramp(t.m('SINE', t.m('MULTIPLY', u[1], TAU*40)), -.2, .8)), 5.), .12)})}))
    ph = np.linspace(0, TAU, 160, endpoint=False); q = np.linspace(0, 1, 50); lap = lambda r: 1+.055*np.cos(20*ph)*ss(.75, 1, r)
    prof = lambda r: .34*(1-r**2.4)**.5 if r < .62 else .34*(1-.62**2.4)**.5-.13*math.sin(math.pi*min(1, (r-.62)/.10))*(r < .72)-.62*(r-.62)
    def bell(t): c = .5+.5*math.sin(TAU*.42*t); out = []; [out.append(np.stack([(prof(r)+.10*c*r**3-.02)*np.ones_like(ph), r*lap(r)*np.cos(ph)*(1-.13*c*r**2), r*lap(r)*np.sin(ph)*(1-.13*c*r**2)], -1)*R) for r in q]; return np.array(out)
    b = Sheet(g, bell, "atolla_bell", cv=True); uu = np.stack(np.meshgrid(np.zeros(3), np.linspace(0, 1, 160), indexing='ij'), -1); fl = Sheet(k, lambda t: np.array([bell(t)[i]*np.array([1, 1.012, 1.012])+np.array([.012*R, 0, 0]) for i in (38, 40, 42)]), "atolla_flash", cv=True, uv=uu)
    cm = MB(); cm.lathe([(0, .02), (.30, .0), (.42, -.10), (.36, -.24), (.18, -.30), (0, -.28)], (0, 0, 0), 'x', core, 40); cm.v[-1] *= R; cm.c[-1][:] = (.16, .010, .010)
    def path(i, s, t):
        a = TAU*i/21; c = .5+.5*math.sin(TAU*.42*t-.9); L = 1.25 if i else 4.2; r = .90-.10*c; w = .10*np.sin(s*5-t*2.0+i*1.9)*s; o = (r+.42*np.sin(s*1.9)*(1 if i else .5))+w; return np.stack([-.10-L*s*(.85+.1*math.sin(i*2.3))+.03+.12*np.sin(s*4-t*1.6+i)*s, o*np.cos(a+.25*s*math.sin(i)), o*np.sin(a+.25*s*math.sin(i))+.1*np.sin(s*6-t*1.3+i)*s], 1)*R
    return Animal([b, fl, Dyn(cm, "atolla_core", lambda V, t: (k.node_tree.nodes["TIME"].outputs[0].__setattr__('default_value', t), V)[1]), Limbs(bl, 21, path, lambda i, s: R*(.026 if i else .034)*(1-.85*s), 30, 7, "atolla_tent", col=lambda i, s: np.ones((len(s), 3))*(.9, .55, .5))])

# ------------------------------------------------------------------ cephalopods
def giant_squid(M=1.9):
    """Architeuthis; M = mantle length. Swims mantle first (+X)."""
    m = skin("SquidSkin", .38, bump=(34, .22, .02), var=.45, coat=.35, scale=1., sss=.05, speck=60.); b = MB(); T, B, W, q = rings([(0, .004), (-.05, .035), (-.2, .078), (-.45, .105), (-.8, .110), (-1., .105), (-1.005, .080), (-1.05, .070), (-1.13, .078), (-1.22, .070), (-1.28, .055)], [(0, -.004), (-.05, -.035), (-.2, -.078), (-.45, -.105), (-.8, -.110), (-1., -.105), (-1.005, -.080), (-1.05, -.070), (-1.13, -.078), (-1.22, -.070), (-1.28, -.055)], [.004, .035, .078, .105, .110, .105, .080, .074, .088, .078, .055], 130)
    red = lambda P: mixc(np.ones(P.shape[:2]+(3,))*np.array((.42, .12, .075)), (.50, .27, .21), ss(.45, .75, fbm(P*7/M, 4, 2)))
    loft(b, m, T*M, B*M, W*M, 48, 1., lambda u, v, P: red(P)); 
    for s in (-1, 1): foil(b, m, np.array([(-.005, s*.0, .01), (-.09, s*.10, .01), (-.19, s*.165, .01)])*M, np.array([(-.36, s*.05, .01), (-.33, s*.13, .01), (-.24, s*.17, .01)])*M, .05, col=np.array((.45, .15, .10))); eye(b, np.array((-1.13, s*.070, .01))*M, (0, s, .05), .052*M, (.62, .56, .42), .80, (.40, .16, .10), .55)
    b.tube(np.array([(-1.02, 0, -.09), (-1.10, 0, -.115), (-1.17, 0, -.12)])*M, np.array([.045, .034, .028])*M, m, 14, col=np.array((.5, .2, .15)))
    def path(i, s, t):
        if i < 8: a = TAU*(i+.5)/8; L = 1.05+.1*math.sin(i*3); sp = .055+.20*np.sin(s*1.5)*(.8+.2*math.sin(t*.8+i)); w = .06*np.sin(s*5-t*1.5+i*1.3)*s; return np.stack([-1.27-L*s, (sp+w)*math.cos(a), (sp+w)*math.sin(a)-.10*s*s], 1)*M
        k = 1 if i == 8 else -1; return np.stack([-1.27-2.7*s, k*(.03+.14*np.sin(s*2.2)+.05*np.sin(s*7-t*1.1)), -.03-.22*s*s+.05*np.sin(s*6-t*1.2+k)], 1)*M
    rad = lambda i, s: M*(.036*(1-.92*s) if i < 8 else .010+.018*np.exp(-((s-.93)/.055)**2)*(s < .999))
    lm = Limbs(m, 10, path, rad, 44, 12, "squid_arms", col=lambda i, s: mixc(np.ones((len(s), 3))*np.array((.42, .12, .075)), (.60, .36, .30), .5*s))
    k = simple("SquidSucker", (.75, .60, .52), .35); n = 8*26*2; suck = MB(); [suck.lathe([(0, .3), (.7, .25), (1., 0), (.75, -.4)], (0, 0, 0), 'z', k, 8) for _ in range(n)]
    def fs(V, t):
        V = V.reshape(n, -1, 3); j = 0
        for i in range(8):
            s = np.linspace(.05, .93, 26); P = path(i, s, t); Td = nrm(np.gradient(P, axis=0)); a = TAU*(i+.5)/8; inn = -np.array([0, math.cos(a), math.sin(a)]); inn = nrm(inn-Td*(Td@inn)[:, None]); sd = np.cross(Td, inn); r = rad(i, s)
            for e in range(26):
                for g in (-1, 1): c = P[e]+inn[e]*r[e]*.86+sd[e]*g*r[e]*.45; v = V[j]*r[e]*.40; V[j] = c+v[:, :1]*Td[e]+v[:, 1:2]*sd[e]+v[:, 2:]*inn[e]; j += 1
        return V.reshape(-1, 3)
    return Animal([Dyn(b, "giant_squid", lambda V, t: V*np.array([1, 1, 1])*np.stack([np.ones(len(V)), *(1+.05*np.sin(TAU*.5*t+V[:, 0]*2)*ss(0, .3*M, -V[:, 0]) for _ in (0, 1))], 1)), lm, Dyn(suck, "suckers", fs)])

def octo(kind, S):
    """Webbed cirrate forms. kind 'vampire' (Vampyroteuthis) or 'dumbo' (Grimpoteuthis). Mantle points +X, arms trail to -X."""
    va = kind == 'vampire'; m = skin("Oct_"+kind, .5 if va else .42, bump=(28, .34, .022), var=.42, speck=52., sheen=.25, coat=.18, sss=.0 if va else .12, scale=S, sssc=(1, .45, .35)); c0, c1 = ((.17, .018, .016), (.34, .045, .030)) if va else ((.74, .40, .26), (.86, .62, .46)); b = MB()
    if va: HC = ((.085, .008, .009), (.26, .026, .020), (.46, .105, .070)); m = hide('VampHide', HC, S*1.15, .75, .40, .35, .55, .25); c0, c1 = (.70, .66, .66), (1.05, 1., 1.)
    else: m = hide('DumboHide', ((.74, .66, .62), (.95, .92, .90), (1.18, 1.12, 1.08)), S*1.3, .30, .40, .30, .12, 0.)
    if va: T, B, W, q = rings([(.0, .02), (-.03, .16), (-.18, .27), (-.42, .31), (-.62, .27), (-.80, .265), (-.97, .268)], [(.0, -.02), (-.03, -.16), (-.18, -.27), (-.42, -.31), (-.62, -.28), (-.80, -.265), (-.97, -.268)], [.02, .16, .27, .31, .28, .272, .268], 70)
    else: T, B, W, q = rings([(.0, .02), (-.03, .20), (-.16, .33), (-.40, .40), (-.62, .37), (-.80, .36), (-.97, .37)], [(.0, -.02), (-.03, -.20), (-.16, -.32), (-.40, -.36), (-.62, -.33), (-.80, -.34), (-.95, -.38)], [.02, .20, .33, .39, .36, .37, .38], 70)
    loft(b, m, T*S, B*S, W*S, 48, 1., lambda u, v, P: mixc(np.ones(P.shape[:2]+(3,))*c0, c1, .3+.7*fbm(P/S*5, 4))); r0 = .250 if va else .345
    if va: 
        em = iris('VampIris', (.055, .17, .27), (.012, .04, .085), 0., .56)
        for s in (-1, 1):       # large, sunken blue eye under a fleshy lid
            d = nrm((.10, s, .16)); e = np.array((-.66, s*.195, .05))*S; eyeball(b, em, e, d, (1, 0, 0), .128*S); u = nrm(np.cross((1., 0, 0), d)); w = np.cross(d, u); an = np.linspace(0, TAU, 40); pr = np.linspace(0, TAU, 14); P = np.array([[e+d*(.075+.030*math.sin(q)-.012*math.cos(q))*S+(math.cos(a)*u+math.sin(a)*w)*(.112+.034*math.cos(q))*S*(1+.03*math.sin(5*a+1)) for q in pr] for a in an]); b.grid(P, m, cv=True, col=np.ones(P.shape)*np.array(c1)*.85)
        ph = emis("VampLight", (.2, .65, 1.), 7.)
        for s in (-1, 1): b.ell(np.array((-.17, s*.20, .20))*S, .018*S, ph, 8, 6)
    else:
        em = iris('DumboIris', (.10, .055, .025), (.03, .015, .01), 0., .62)
        for s in (-1, 1): d = nrm((.12, s, .12)); e = np.array((-.72, s*.300, .05))*S; eyeball(b, em, e, d, (1, 0, 0), .100*S); u = nrm(np.cross((1., 0, 0), d)); w = np.cross(d, u); an = np.linspace(0, TAU, 40); pr = np.linspace(0, TAU, 14); P = np.array([[e+d*(.055+.030*math.sin(q)-.012*math.cos(q))*S+(math.cos(a)*u+math.sin(a)*w)*(.090+.032*math.cos(q))*S*(1+.03*math.sin(5*a+1)) for q in pr] for a in an]); b.grid(P, m, cv=True, col=np.ones(P.shape)*np.array(c1)*.85)
    nf = b.n; fl = (.40, .20) if va else (.60, .27)       # lateral 'ear' fins
    for s in (-1, 1): x = -.22 if va else -.42; foil(b, m, np.array([(x+.10, s*(.24 if va else .34), .12), (x+.17, s*(.24+fl[0]*.55), .15), (x+.05, s*(.24+fl[0]), .16)])*S, np.array([(x-.12, s*(.24 if va else .34), .12), (x-.16, s*(.24+fl[0]*.55), .15), (x-.09, s*(.24+fl[0]), .16)])*S, .10, col=np.array(c1))
    def body(V, t):
        q = V[nf:]; y = np.abs(q[:, 1])/S-.25; w = TAU*(.55 if va else .48)*t; q[:, 2] += S*(1.0*np.clip(y, 0, 1)**1.25*np.sin(w-1.5*y)); q[:, 0] -= S*.35*np.clip(y, 0, 1)*np.cos(w-1.2*y); return V
    L = 1.35 if va else 1.05; NA = 96; NS = 40
    def cape(a, s, t):
        """Skirt surface: a angle, s 0..1 outward. Arms are ridges, web is scalloped between them."""
        k = np.cos(4*a)**2; op = (.62+.10*math.sin(TAU*.33*t)) if va else (.78+.16*math.sin(TAU*.40*t)); ln = L*(1-(1-k**.6)*(.26 if va else .30)*s**1.5); rr = r0+(op*np.sin(s*1.75)*ln*(1+.07*k)); xx = -.93-ln*s*(1.02 if va else .80)+.20*s*s*(1.3-op)+.10*(op-.6)*s; w = .035*np.sin(3*a+s*4-t*1.8)*s
        cu = (0. if va else .10*np.sin(s*5.5-2*t+a*2)*s**3); return np.stack([(xx+cu), (rr+w)*np.cos(a), (rr+w)*np.sin(a)], -1)*S
    A = np.linspace(0, TAU, NA, endpoint=False); SS = np.linspace(0, 1, NS); web = finlike = m; kk = np.cos(4*A)**2
    cw = np.array([[mixc(np.array(c0)*(1.1 if va else 1.0), np.array(c1), np.array(.8*kk[j]**3+.1)) for j in range(NA)] for s in SS]); sh = Sheet(web, lambda t: np.array([cape(A, s, t) for s in SS]), kind+"_web", cv=True, col=cw)
    arm = lambda i, s, t: cape(np.full(len(s), TAU*i/8), s, t)*np.array([1, .972, .972])
    am = Limbs(m, 8, arm, lambda i, s: S*(.046 if va else .056)*(1-.86*s)*ss(-.10, .16, s), 40, 9, kind+"_arms", col=lambda i, s: np.ones((len(s), 3))*np.array(c1)*(.9 if va else 1.))
    cir = gel(kind+"Cirri", (.75, .30, .26) if va else (.95, .78, .68), .7, .95, .02, 1.); nc = 14
    def cp(i, s, t): a = TAU*(i//(2*nc))/8; j = i % (2*nc); g = 1 if j % 2 else -1; e = .14+.80*(j//2)/nc; p0 = cape(np.array([a]), e, t)[0]; q = cape(np.array([a+g*.22]), min(1, e+.02), t)[0]; inn = np.array([-.10*S, -math.cos(a)*S, -math.sin(a)*S]); d = (q-p0)*.25+inn*.30; return p0+d*s[:, None]*(.50*(1-e*.45))
    ci = Limbs(cir, 8*2*nc, cp, lambda i, s: S*.0085*(1-.7*s), 5, 5, kind+"_cirri"); parts = [Dyn(b, kind, body), sh, am, ci]
    if va:
        fp = lambda i, s, t: np.stack([-.95-1.9*s, (1 if i else -1)*(.22+.35*np.sin(s*2.2)+.08*np.sin(s*7-t)), .16+.25*np.sin(s*1.6)+.10*np.sin(s*5-t*.9+i)], 1)*S; parts.append(Limbs(cir, 2, fp, lambda i, s: S*.010*(1-.6*s), 40, 6, "vamp_filament"))
    return Animal(parts)

# ------------------------------------------------------------------ fishes
def anglerfish(L=.17):
    """Melanocetus johnsonii female: round scaleless body, upturned gape, long glassy depressible teeth, lit esca."""
    b = MB(); m = wet("AnglerSkin", L*.75, 1., .42, .5); T = [(-.44, .02), (-.30, .12), (-.10, .23), (.0, .315), (-.02, .345), (-.09, .37), (-.22, .385), (-.40, .345), (-.60, .26), (-.78, .14), (-.92, .085), (-1., .075)]; B = [(-.44, -.10), (-.26, -.22), (-.02, -.20), (.085, -.135), (.095, -.165), (.03, -.25), (-.12, -.36), (-.34, -.42), (-.58, -.32), (-.78, -.15), (-.92, -.075), (-1., -.065)]; W = [.05, .19, .25, .262, .285, .315, .345, .335, .23, .085, .035, .018]
    T, B, W, q = rings(T, B, W, 130); lipu = 3.6/11
    def col(u, v, P): c = mixc(np.ones(P.shape[:2]+(3,))*np.array((.050, .026, .018)), (.12, .068, .045), fbm(P/L*5, 4)); c = mixc(c, (.20, .035, .028), ss(3.1/11, 1.6/11, u)*.8); return c
    P = loft(b, m, T*L, B*L, W*L, 72, .95, col, gape=(.40*L, .075*L)); i = int(round(3.05/11*129)); R = P[i]; cen = R.mean(0); g = gel("AnglerTooth", (.82, .86, .82), .55, .95, .03, .9, .08); r = np.random.default_rng(5)
    for j in range(72):
        if j % 2: continue
        p = R[j]; up = p[2] > cen[2]; ln = L*(.05+.085*r.random()**1.4)*(1.15 if not up else .95); inw = (cen-p); inw[0] = 0; inw = nrm(inw); d = np.array([.10, 0, -.95 if up else .95])+inw*.35+np.array([-.25, 0, 0]); tooth(b, g, p-np.array([.004*L, 0, 0]), d, ln, .0095*L, (-.18, 0, 0))
    for s in (-1, 1): eye(b, np.array((-.085, s*.265, .235))*L, (.45, s, .45), .026*L, (.25, .30, .30), .7, (.03, .02, .02), .8)
    f = finmat("AnglerFin", (.10, .055, .042), 9, (.98, .75), .5); x = np.linspace(-.62, -.86, 10); zt = np.interp(-x, -T[60:, 0], T[60:, 1]); zb = np.interp(-x, -B[60:, 0], B[60:, 1]); fin(b, f, np.stack([x, 0*x, zt-.02], 1)*L, np.stack([x-.16, 0*x, zt+.13*np.linspace(1.1, .7, 10)], 1)*L, 5, uv=1.4); fin(b, f, np.stack([x[5:], 0*x[5:], zb[5:]+.02], 1)*L, np.stack([x[5:]-.15, 0*x[5:], zb[5:]-.10], 1)*L, 5, uv=.6); a = np.linspace(-1, 1, 14); fin(b, f, np.stack([0*a-.985, 0*a, a*.068], 1)*L, np.stack([-1.34+.05*a*a, 0*a, a*.22], 1)*L, 6)
    for s in (-1, 1): a = np.linspace(0, 1, 10); fin(b, f, np.stack([-.50+0*a, s*(.275-.03*a), -.02-.09*a], 1)*L, np.stack([-.64+.02*a, s*(.38-.03*a), .06-.24*a], 1)*L, 5, uv=1.2)
    org = emis("Esca", (.32, .92, 1.), 26.); gl = gel("EscaSkin", (.55, .80, .85), .22, .85, .5, 1.2, .1, (.2, .8, 1.)); nb = b.n; stalk = lambda s, t: np.stack([-.13+.62*np.sin(s*1.45)*.62, .02*np.sin(t*1.1+s*2)*s*2, .365+.40*np.sin(s*2.05)-.10*s*s+.018*np.sin(t*1.6+s*2)*s], 1)*L
    lim = Limbs(m, 1, lambda i, s, t: stalk(s, t), lambda i, s: L*(.017-.009*s), 26, 9, "illicium", col=lambda i, s: np.ones((len(s), 3))*(.09, .05, .04)); e = MB(); e.ell((0, 0, 0), .024*L, org, 16, 12); e.ell((0, 0, 0), np.array((.042, .040, .046))*L, gl, 20, 14); [e.tube(np.array([(0, .01*math.cos(a), .04), (.004, .03*math.cos(a), .065), (.01*math.sin(a), .045*math.cos(a), .085)])*L, np.array([.006, .004, .001])*L, gl, 5) for a in (0, 1.3, 2.6)]
    A = Animal([Dyn(b, "anglerfish", lambda V, t: swim(V, t, L*1.2, .45, .045, 1.5, .05)), lim, Dyn(e, "esca", lambda V, t: V+stalk(np.array([1.]), t)[0]-np.array([0, 0, .03*L]))]); lt = light('POINT', .010, (.35, .9, 1.), .004, (0, 0, 0)); lt.parent = A.root; A.lure = lt; A.org = org; base = A.pose
    def pose(t, *a, **k): lt.location = stalk(np.array([1.]), t)[0]+np.array([.035*L, 0, -.03*L]); return base(t, *a, **k)
    A.pose = pose; return A

def dragonfish(L=.38):
    """Idiacanthus-type black dragonfish: eel-like, fanged, photophore rows, luminous chin barbel."""
    b = MB(); m = skin("DragonSkin", .32, bump=(70, .2, .004), var=.3, coat=.45, scale=1.); T = [(-.055, .006), (-.03, .012), (.004, .020), (.000, .026), (-.035, .034), (-.09, .036), (-.2, .034), (-.45, .032), (-.72, .024), (-.93, .011), (-1., .008)]; B = [(-.055, -.006), (-.02, -.026), (.004, -.058), (.000, -.066), (-.035, -.060), (-.10, -.037), (-.2, -.033), (-.45, -.032), (-.72, -.024), (-.93, -.010), (-1., -.007)]; W = [.004, .010, .013, .0165, .021, .023, .021, .020, .015, .006, .003]
    T, B, W, q = rings(T, B, W, 150); P = loft(b, m, T*L, B*L, W*L, 32, 1., lambda u, v, P: mixc(np.ones(P.shape[:2]+(3,))*np.array((.018, .016, .018)), (.055, .045, .042), fbm(P/L*14, 3)), gape=(.115*L, .080*L)); R = P[int(2/10*149)]; g = gel("DragonTooth", (.85, .9, .88), .6, .95, .03, .9, .06); r = np.random.default_rng(2)
    for j in range(0, 32, 2): p = R[j]; up = p[2] > R[:, 2].mean(); tooth(b, g, p, (-.12, -p[1]*6/L, -1 if up else 1), L*(.012+.030*r.random()**1.6), .0019*L, (-.2, 0, 0))
    e1, e2, e3 = emis("PhotoBlue", (.12, .42, 1.), 11.), emis("PhotoRed", (1., .10, .04), 7.), emis("BarbelTip", (.35, .75, 1.), 20.)
    for s in (-1, 1):
        eye(b, np.array((-.045, s*.0195, .017))*L, (.3, s, .2), .0098*L, (.35, .45, .5), .75, (.05, .05, .05), .8); b.ell(np.array((-.066, s*.0225, .006))*L, np.array((.0065, .002, .0032))*L, e2, 10, 6)
        for row, (v, w0) in enumerate(((-.82, .57), (-.45, .89))):
            for k in range(44): x = .10+.85*k/44; h = np.interp(x, -B[90:, 0] if 0 else -B[60:, 0], -B[60:, 1]); w = np.interp(x, -T[60:, 0], W[60:]); b.ell(np.array((-x, s*w*w0*1.02, h*v))*L, .0021*L*(1 if k % 3 else 1.35), e1, 6, 4)
    f = finmat("DragonFin", (.10, .095, .10), 40, (.7, .35), .5); x = np.linspace(-.42, -.94, 40); fin(b, f, np.stack([x, 0*x, np.interp(-x, -T[60:, 0], T[60:, 1])-.003], 1)*L, np.stack([x-.025, 0*x, np.interp(-x, -T[60:, 0], T[60:, 1])+.032], 1)*L, 4); x = x[14:]; fin(b, f, np.stack([x, 0*x, np.interp(-x, -B[60:, 0], B[60:, 1])+.003], 1)*L, np.stack([x-.025, 0*x, np.interp(-x, -B[60:, 0], B[60:, 1])-.030], 1)*L, 4); a = np.linspace(-1, 1, 8); fin(b, f, np.stack([0*a-.99, 0*a, a*.007], 1)*L, np.stack([-1.05-.02*np.abs(a), 0*a, a*.034], 1)*L, 3)
    sw = lambda V, t: swim(V, t, L, .62, .085, .85, .10); bp = lambda s, t: np.stack([-.02-.05*s-.10*s*s, .02*np.sin(t*1.3-s*3)*s, -.040-.22*s+.02*np.sin(t*1.7-s*4)*s], 1)*L
    e = MB(); e.ell((0, 0, 0), np.array((.007, .006, .012))*L, e3, 12, 8); return Animal([Dyn(b, "dragonfish", sw), Limbs(m, 1, lambda i, s, t: bp(s, t), lambda i, s: L*(.0028-.0014*s), 24, 7, "barbel", col=lambda i, s: np.ones((len(s), 3))*(.10, .07, .06)), Dyn(e, "barbel_tip", lambda V, t: V+bp(np.array([1.]), t)[0])])

def gulper(L=.75):
    """Eurypharynx pelecanoides: enormous loose jaws, tiny forward eyes, whip tail with a light organ."""
    b = MB(); m = wet("GulperSkin", L*.22, 1., .34, .6)
    T = [(-.21, .006), (-.12, .012), (-.02, .018), (.0, .024), (-.03, .034), (-.10, .038), (-.20, .037), (-.26, .034), (-.34, .029), (-.50, .020), (-.75, .009), (-1., .0025), (-1.25, .001)]; B = [(-.21, -.020), (-.13, -.095), (-.035, -.128), (-.012, -.130), (-.03, -.142), (-.09, -.150), (-.17, -.128), (-.24, -.070), (-.33, -.033), (-.50, -.021), (-.75, -.009), (-1., -.0025), (-1.25, -.001)]; W = [.012, .042, .050, .053, .060, .068, .062, .040, .024, .014, .006, .002, .001]
    def col(u, v, P): c = mixc(np.ones(P.shape[:2]+(3,))*np.array((.024, .018, .018)), (.075, .052, .046), fbm(P/L*9, 4)); c = mixc(c, (.11, .040, .035), ss(3/12, 1.4/12, u)*.8); pl = .5+.5*np.sin(P[..., 0]/L*330+P[..., 2]/L*60); return mixc(c, (.085, .060, .055), pl*ss(.3, -.4, v)*ss(3.4/12, 4/12, u)*ss(8/12, 6.8/12, u)*.7)
    T, B, W, q = rings(T, B, W, 190); loft(b, m, T*L, B*L, W*L, 44, .9, col, gape=(.26*L, .15*L))
    for s in (-1, 1): eye(b, np.array((-.016, s*.034, .027))*L, (.5, s, .3), .0062*L, (.3, .35, .4), .7, (.04, .03, .03), .8)
    f = finmat("GulperFin", (.10, .075, .07), 60, (.6, .25), .5); x = np.linspace(-.36, -.95, 46); fin(b, f, np.stack([x, 0*x, np.interp(-x, -T[70:, 0], T[70:, 1])-.002], 1)*L, np.stack([x-.02, 0*x, np.interp(-x, -T[70:, 0], T[70:, 1])+.022], 1)*L, 3); fin(b, f, np.stack([x, 0*x, np.interp(-x, -B[70:, 0], B[70:, 1])+.002], 1)*L, np.stack([x-.02, 0*x, np.interp(-x, -B[70:, 0], B[70:, 1])-.020], 1)*L, 3); b.ell(np.array((-1.25, 0, 0))*L, np.array((.014, .004, .005))*L, emis("GulperTail", (1., .22, .30), 10.), 10, 6)
    def f2(V, t, gape=1.):
        x, z = -V[:, 0]/L, V[:, 2]/L; k = ss(.30, .12, x)*ss(.0, -.06, z); V[:, 2] += L*(1-gape)*(-z-.045).clip(0)*k*.92; V[:, 1] *= 1+(gape-.5)*.35*k; return swim(V, t, L*1.25, .42, .13, .75, .02)
    d = Dyn(b, "gulper", f2); A = Animal([d]); A.gape = 1.; d.pose = lambda t: Dyn.pose(d, t, A.gape); return A

def tripod(L=.33):
    """Bathypterois grallator standing on its elongated pelvic and caudal rays. Origin at the sediment under the snout-midpoint."""
    b = MB(); m = skin("TripodSkin", .42, bump=(60, .2, .004), var=.2, coat=.2, scale=1.); h = 1.05; T, B, W, q = rings([(.0, .008), (-.03, .024), (-.10, .046), (-.22, .058), (-.42, .058), (-.65, .044), (-.88, .028), (-1., .030)], [(.004, -.010), (-.03, -.030), (-.10, -.048), (-.22, -.060), (-.42, -.060), (-.65, -.044), (-.88, -.026), (-1., -.028)], [.008, .030, .046, .050, .044, .030, .014, .008], 90)
    loft(b, m, T*L, B*L, W*L, 36, 1., lambda u, v, P: mixc(mixc((.10, .080, .066), (.25, .215, .185), fbm(P/L*12, 4)), (.05, .04, .04), np.exp(-((-P[..., 0]/L-.20)/.012)**2)*.7)); f = finmat("TripodFin", (.38, .33, .28), 9, (.9, .5), .6)
    x = np.linspace(-.40, -.54, 9); fin(b, f, np.stack([x, 0*x, 0*x+.052], 1)*L, np.stack([x-.13, 0*x, .24-.4*(x+.40)*-1], 1)*L, 4, uv=1); a = np.linspace(-1, 1, 12); fin(b, f, np.stack([0*a-.99, 0*a, a*.028], 1)*L, np.stack([-1.20+.05*(1-a*a), 0*a, a*.15], 1)*L, 4); x = np.linspace(-.62, -.74, 7); fin(b, f, np.stack([x, 0*x, 0*x-.042], 1)*L, np.stack([x-.10, 0*x, 0*x-.13], 1)*L, 3)
    for s in (-1, 1): eye(b, np.array((-.065, s*.036, .018))*L, (.3, s, .2), .008*L, (.2, .2, .18), .6)
    b.v = [v+np.array([0, 0, h*L]) for v in b.v]; ray = simple("TripodRay", (.66, .60, .54), .45)
    def path(i, s, t):
        d = .006*math.sin(t*.7+i)
        if i < 2: g = 1 if i else -1; return np.stack([-.33+.10*s+.05*s*s, g*(.035+.30*s+.08*s*s), h-.055-(h-.055)*s**.92], 1)*L
        if i == 2: return np.stack([-.985-.455*s-.05*s*s, 0*s+d*s, h-.026-(h-.026)*s**.9], 1)*L
        g = 1 if i % 2 else -1; j = (i-3)//2; return np.stack([-.24-.05*j*.4+(.10-.10*j)*s+.03*np.sin(s*3+t*.9+j)*s, g*(.05+.36*s-.03*j*s), h+.02+(.46-.085*j)*s-.12*s*s+.03*np.sin(t*.8+j*1.1+g)*s*s], 1)*L
    return Animal([Dyn(b, "tripod", lambda V, t: V+np.stack([0*V[:, 0], .010*L*np.sin(t*.8-V[:, 0]*6/L*.3)*ss(.2, 1., -V[:, 0]/L), .004*L*np.sin(t*.7)+0*V[:, 0]], 1)), Limbs(ray, 17, path, lambda i, s: L*(.0085*(1-.55*s) if i < 3 else .0034*(1-.6*s)), 26, 7, "tripod_rays")])

def snailfish(L=.24):
    """Pseudoliparis swirei: scaleless translucent pink body, broad head, fan pectorals, single tapering fin fold."""
    b = MB(); k, t, out = mat("SnailSkin"); c = t.attr("col").outputs['Color']; p = t.attr("rest").outputs['Vector']; f = t.n('LayerWeight', {0: .45}).outputs['Facing']; n = t.noise(p, 40, 4, .6); s = t.pr(Base_Color=c, Roughness=t.ramp(n, .3, .7, .16, .30), Subsurface_Weight=.30, Subsurface_Radius=(.8, .55, .50), Subsurface_Scale=.010, Coat_Weight=.4, Normal=t.bump(n, .08, .002)); t.set(out.inputs[0], t.n('AddShader', {0: s, 1: t.n('Emission', {0: (.9, .55, .5), 1: t.m('MULTIPLY', t.m('POWER', f, 2.5), .02)})}))
    T, B, W, q = rings([(.0, .012), (-.02, .045), (-.08, .085), (-.17, .105), (-.28, .098), (-.42, .072), (-.62, .043), (-.82, .020), (-1., .006)], [(.0, -.014), (-.015, -.040), (-.06, -.072), (-.15, -.100), (-.27, -.108), (-.42, -.070), (-.62, -.036), (-.82, -.016), (-1., -.005)], [.018, .058, .092, .104, .092, .056, .026, .010, .003], 110)
    def col(u, v, P): x = -P[..., 0]/L; c = mixc(np.ones(P.shape[:2]+(3,))*np.array((.74, .56, .53)), (.80, .71, .69), ss(.35, .8, x)); c = mixc(c, (.66, .36, .33), np.exp(-((x-.235)/.07)**2-((v+.55)/.42)**2)*.65); my = .5+.5*np.sin(x*150+np.abs(v)*9); c = mixc(c, (.82, .56, .53), my*ss(.32, .45, x)*.35); return mixc(c, (.62, .30, .30), np.exp(-((x-.012+.02*v)/.010)**2)*.4)
    loft(b, k, T*L, B*L, W*L, 48, 1., col); f = finmat("SnailFin", (.95, .74, .70), 46, (.72, .30), .8, .25); x = np.linspace(-.24, -1.0, 50); h = .055*np.sin(np.linspace(.25, math.pi*.93, 50))**.6; zt, zb = np.interp(-x, -T[:, 0], T[:, 1]), np.interp(-x, -B[:, 0], B[:, 1]); fin(b, f, np.stack([x, 0*x, zt-.006], 1)*L, np.stack([x-.03, 0*x, zt+h], 1)*L, 5); y = x[8:]; fin(b, f, np.stack([y, 0*y, zb[8:]+.006], 1)*L, np.stack([y-.03, 0*y, zb[8:]-h[8:]], 1)*L, 5); a = np.linspace(-1, 1, 10); fin(b, f, np.stack([0*a-.985, 0*a, a*.005], 1)*L, np.stack([-1.10+.02*a*a, 0*a, a*.026], 1)*L, 4, uv=.3); nf = b.n; pf = finmat("SnailPec", (.86, .66, .62), 18, (.55, .12), .7, .25)
    for g in (-1, 1): a = np.linspace(0, 1, 20); w = .10*(1-.45*np.exp(-((a-.62)/.12)**2))+.10*np.exp(-((a-.95)/.12)**2); fin(b, pf, np.stack([-.17-.03*a+.09*ss(.5, 1, a), g*(.098-.04*a**2), .01-.095*a], 1)*L, np.stack([-.17-.02*a+.10*ss(.5, 1, a)-w*.95, g*(.10+w*1.05-.03*a), .055-.165*a-w*.35], 1)*L, 7)
    for g in (-1, 1): eye(b, np.array((-.062, g*.066, .040))*L, (.35, g, .35), .0115*L, (.03, .03, .035), 1.2, (.10, .06, .06), .8)
    def fn(V, t):
        q = V[nf:nf+2*7*20]; r = np.tile(np.repeat(np.linspace(0, 1, 7), 20), 2); a = np.tile(np.linspace(0, 1, 20), 14); q[:, 2] += L*.035*r*np.sin(t*4.2-a*4.5); q[:, 0] += L*.02*r*np.cos(t*4.2-a*4.5); return swim(V, t, L, .75, .105, .92, .04)
    return Animal([Dyn(b, "snailfish", fn)])

# ------------------------------------------------------------------ crustaceans, holothurians
def giant_isopod(L=.32):
    """Bathynomus: overlapping pale-lilac plates, faceted triangular eyes, seven leg pairs, spined tail fan. Walks on z=0."""
    b = MB(); m = wet("IsopodShell", L*.55, .45, .42, .30, .7, .8); ey = skin("IsopodEye", .2, bump=(300, .5, .001), var=.05, coat=.8, scale=1.); base = np.array((.40, .33, .35)); hw = lambda x: .5*(.36+.12*np.sin(np.clip(x, 0, 1)*2.4+.25)); n = 13; xs = [0, .115, .185, .255, .33, .405, .48, .55, .605, .645, .685, .725, .765, .98]
    for i in range(n):
        x0, x1 = xs[i], xs[i+1]; a = np.linspace(-1, 1, 41); q = np.linspace(0, 1, 9); P = []; C = []
        for r in q:
            x = x0+(x1-x0)*r+(.030*r if i < n-1 else 0); f = 1.; wd = hw(x if i < 12 else x0)
            if i == 0: wd *= (1-(1-r)**2.2*.75); 
            if i == 12: wd *= (1-.42*r**2)
            if 7 <= i < 12: wd *= .90
            H = (.150 if i < 7 else .135)*(1-.55*(i == 0)*(1-r)**2)*(1-.72*(i == 12)*r**1.3); lift = .010*np.sin(math.pi*min(1, r*1.2)); xx = -x-.030*(np.abs(a)**3)*(1 if 0 < i < 12 else .2)+(-.018*np.cos(a*22)*(np.abs(a) < .75)*r**4 if i == 12 else 0); th = a*1.42
            P.append(np.stack([xx, wd*np.sin(th)*1.02, .055+(H+lift)*np.cos(th)**.85-.012*(np.abs(a) > .97)], 1)); C.append(base*(1-.35*np.exp(-((r-1)/.10)**2)))
        P, C = np.array(P), np.array(C)[:, None]*np.ones((1, 41, 1)); b.grid(P*L, m, col=C); I = P*np.array([1, .93, .90]); b.grid(I*L, m, col=C*.35); b.grid(np.stack([P[-1], I[-1]])*L, m, col=base*.5)
    for s in (-1, 1): b.ell(np.array((-.066, s*.140, .124))*L, np.array((.046, .036, .020))*L, ey, 20, 12, R=np.array(Matrix.Rotation(-s*.75, 3, 'X')), col=np.array((.030, .035, .040)))
    for s in (-1, 1):
        for k in range(2): foil(b, m, np.array([(-.80-.02*k, s*(.15+.03*k), .05), (-.90, s*(.20+.04*k), .040), (-1.0, s*(.20+.045*k), .030)])*L, np.array([(-.86-.02*k, s*(.10+.03*k), .05), (-.95, s*(.14+.03*k), .040), (-1.02, s*(.17+.04*k), .030)])*L, .10, col=base*.9)
    leg = skin("IsopodLeg", .4, bump=(60, .2, .002), scale=1.)
    def path(i, s, t):
        if i < 14: j, g = i//2, 1 if i % 2 else -1; x = -.155-.074*j; ph = t*TAU*.55-j*.85+(math.pi if g > 0 else 0); st = .045*math.sin(ph); up = .035*max(0, math.cos(ph)); sp = -.10+.055*j; K = np.array([(x, g*.13, .060), (x+.2*st-.3*sp*.3, g*.215, .115+up*.6), (x+.7*st-sp*.45, g*.275, .055+up), (x+st-sp*.7, g*.315, .002+up)]); return PI([0, .34, .68, 1.], K)(s)*L
        g = 1 if i % 2 else -1
        if i < 16: return np.stack([-.005+.10*s-.38*s*s, g*(.05+.36*s**1.1), .085+.07*np.sin(s*2.6)-.07*s*s+.012*np.sin(t*2.1+s*3)*s], 1)*L
        return np.stack([.0+.075*s, g*(.03+.07*s), .07-.045*s+.01*np.sin(t*2.6)*s], 1)*L
    return Animal([Dyn(b, "giant_isopod", lambda V, t: V+np.array([0, 0, .004*L*math.sin(t*TAU*1.1)])), Limbs(leg, 18, path, lambda i, s: L*(.0135*(1-.72*s)*(1+.25*np.cos(s*18)) if i < 14 else (.0075*(1-.85*s) if i < 16 else .006*(1-.8*s))), 28, 8, "isopod_legs", col=lambda i, s: np.ones((len(s), 3))*(.55, .44, .42))])

def sea_pig(L=.11):
    """Scotoplanes: swollen translucent holothurian walking on tube feet."""
    b = MB(); k, t, out = mat("SeaPigSkin"); p = t.attr("rest").outputs['Vector']; n = t.noise(p, 60, 4); s = t.pr(Base_Color=t.attr("col").outputs['Color'], Roughness=.22, Subsurface_Weight=.35, Subsurface_Radius=(.8, .52, .46), Subsurface_Scale=.012, Coat_Weight=.35, Normal=t.bump(n, .15, .0015)); t.set(out.inputs[0], s); pk = np.array((.74, .53, .49)); T, B, W, q = rings([(.0, .15), (-.04, .27), (-.16, .37), (-.38, .43), (-.62, .42), (-.84, .33), (-.96, .22), (-1., .15)], [(.0, .11), (-.03, .07), (-.14, .07), (-.38, .08), (-.62, .08), (-.84, .09), (-.96, .11), (-1., .13)], [.02, .12, .18, .22, .215, .17, .08, .01], 60)
    loft(b, k, T*L, B*L, W*L, 36, 1., lambda u, v, P: mixc(np.ones(P.shape[:2]+(3,))*pk, (.56, .34, .32), fbm(P/L*7, 3)*.6))
    def path(i, s, t):
        if i < 12: j, g = i//2, 1 if i % 2 else -1; ph = t*TAU*.28-j*1.1+(1.6 if g > 0 else 0); st = .03*math.sin(ph); up = .03*max(0, math.cos(ph)); return np.stack([-.15-.135*j+st*s, g*(.13+.09*np.sin(s*2.2)), .13-.13*s+up*s], 1)*L
        if i < 16: g = 1 if i % 2 else -1; j = (i-12)//2; return np.stack([-.16-.40*j+(.16-.30*j)*s, g*(.09+.12*s), .36+.40*np.sin(s*1.5)+.02*np.sin(t*1.1+i)*s], 1)*L
        a = TAU*(i-16)/8; return np.stack([-.03+.07*s, (.05+.05*s)*math.cos(a), .10+.045*math.sin(a)*(1+s)-.07*s+.01*np.sin(t*2+i)*s], 1)*L
    return Animal([Dyn(b, "sea_pig", lambda V, t: V*(1+.012*np.sin(t*1.3+V[:, :1]/L*4))), Limbs(k, 24, path, lambda i, s: L*(np.array(.036)*(1-.30*s+.25*(s > .9)) if i < 12 else (.024*(1-.55*s) if i < 16 else .014*(1+.4*s))), 14, 9, "sea_pig_feet", col=lambda i, s: np.ones((len(s), 3))*pk)])

class Amphipods:
    """Swarm of lysianassoid scavengers (Hirondellea / Eurythenes type): curved, laterally flat, plated, paddling legs."""
    def __init__(s, N, path, L=.045, seed=0, col=(.52, .40, .31)):
        b = MB(); m = skin("AmphiShell"+str(seed), .28, bump=(120, .2, .002), var=.15, coat=.4, scale=1., sss=.15); s.N, s.path, s.L = N, path, L; n = 11; col = np.array(col)
        for i in range(n):
            f = i/(n-1); h = .16*(1-.65*f)*(1-.45*(i == 0)); w = .062*(1-.6*f); x0 = -i*.082; a = np.linspace(-1.9, 1.9, 13); P = [[(x0-.095*r, w*(1+.10*r)*math.sin(q)**1*1., -.02+h*(1+.06*r)*(math.cos(q))*(.55 if math.cos(q) > 0 else .95)) for q in a] for r in (0, .4, .8, 1)]; b.grid(np.array(P), m, col=col*(1-.10*(i % 2)))
        for g in (-1, 1):
            eye(b, (-.022, g*.040, .012), (.3, g, 0), .014, (.25, .03, .02), .1, (.35, .05, .03), .5)
            for k, ln in ((0, .30), (1, .20)): q = np.linspace(0, 1, 8); b.tube(np.stack([.0+ln*q*(.8-.3*k), g*(.02+.05*q), .015-.02*k+.10*q-.22*q*q*(1-.5*k)], 1), .007*(1-.8*q), m, 5, col=col)
            for j in range(7): q = np.linspace(0, 1, 6); x0 = -.10-.075*j; bk = -.02-.035*j; b.tube(np.stack([x0+bk*q+(-.05 if j > 3 else .03)*np.sin(q*3), g*(.045+.03*np.sin(q*3)), -.10-(.16 if j > 1 else .10)*q], 1), .011*(1-.75*q), m, 5, col=col*.95)
            for j in range(3): q = np.linspace(0, 1, 4); b.tube(np.stack([-.66-.075*j-.10*q, g*(.02+0*q), -.06-.07*q], 1), .010*(1-.7*q), m, 5, col=col*.95)
        s.b = b.verts(); s.nb = len(s.b); r = np.random.default_rng(seed); s.sz = r.uniform(.7, 1.25, N); s.ph = r.random(N)*TAU; s.cv = r.uniform(.6, 1.3, N); C = np.concatenate(b.c); B = MB(); B.mats = b.mats
        for i in range(N): B.v.append(s.b+[0, i, 0]); B.c.append(C*r.uniform(.8, 1.1)); B.uv.append(np.zeros((s.nb, 2))); B.f += [tuple(k+i*s.nb for k in g) for g in b.f]; B.mi += b.mi; B.n += s.nb
        s.o = B.obj("amphipods")
    def pose(s, t):
        P, D = s.path(t); D = nrm(D); l = nrm(np.cross([0, 0, 1.], D)); u = np.cross(D, l); V = np.empty((s.N*s.nb, 3), np.float32); x, z = -s.b[:, 0], s.b[:, 2]
        for i in range(s.N):
            k = s.cv[i]*(1.+.12*math.sin(t*9+s.ph[i])); a = k*x*1.25; R = 1/(k*1.25); q = np.stack([-(R+z)*np.sin(a), s.b[:, 1], (R+z)*np.cos(a)-R], 1); lg = ss(-.09, -.24, z); q[:, 0] += .05*lg*np.sin(t*15+s.ph[i]+x*9); q = q*s.L*s.sz[i]*1.1; V[i*s.nb:(i+1)*s.nb] = P[i]+q[:, :1]*D[i]+q[:, 1:2]*l[i]+q[:, 2:]*u[i]
        s.o.data.vertices.foreach_set("co", V.ravel()); s.o.data.update()

def hatchetfish(N, path, seed=0):
    SPEC['hatchet'] = dict(L=.075, top=[.03, .09, .14, .165, .13, .085, .05, .045], bot=[-.05, -.20, -.36, -.42, -.30, -.10, -.045, -.040], w=[.010, .036, .046, .042, .028, .018, .010, .006], c=((.05, .06, .075), (.62, .66, .70), (.72, .76, .80)), tail=(.22, .16, .55), tc=(.35, .36, .38), dors=.12, met=.92, eye=.052, photo=True); return School('hatchet', N, path, seed, "hatchetfish", 34, 16)
if __name__ == "__main__":
    import sys, time
    which = sys.argv[1].split(','); reset(); world((.10, .12, .15), (.03, .03, .04), .8); light('AREA', 260, (1, .97, .92), 1.5, (3.2, -4.5, 3.5), (0, 0, 0)); light('AREA', 160, (.6, .8, 1), 1.5, (-3, 3.5, 2.5), (0, 0, 0))
    D = dict(comb=(comb_jelly, .09, 1.2), atolla=(atolla, .13, 1.1), squid=(giant_squid, 4.4, 2.6), vampire=(lambda: octo('vampire', .15), .34, 1.5), dumbo=(lambda: octo('dumbo', .2), .4, 1.5), angler=(anglerfish, .19, 1.7), dragon=(dragonfish, .38, 2.2), gulper=(gulper, .9, 2.4), tripod=(tripod, .4, 1.7), snail=(snailfish, .24, 2.), isopod=(giant_isopod, .32, 1.9), pig=(sea_pig, .11, 1.4))
    for i, w in enumerate(which):
        f, L, size = D[w]; a = f(); k = size/L*.62; a.pose(.7, (-.9+(i % 2)*1.9+.35, 0, 1.75-(i//2)*1.75), (.80, -.62, .05), scale=k)
        if hasattr(a, 'lure'): a.lure.data.energy *= k*k
    q = camera(24); look(q, (0, -9.5, .25), (0, 0, .15)); cycles(1000, 1300, 100, 16); s = bpy.context.scene; s.render.image_settings.media_type = 'IMAGE'; s.render.image_settings.file_format = 'PNG'; s.render.filepath = sys.argv[2]; t = time.time(); bpy.ops.render.render(write_still=True); print("T", time.time()-t)
