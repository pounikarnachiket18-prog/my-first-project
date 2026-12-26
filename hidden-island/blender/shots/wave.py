"""The wave. They are steering north; the storm turns them west; then the sea stands up. usage: wave.py <shot> <outdir> <f0> <f1> <step> [w h spp threads]
Map rule for every shot: north is away from us (+y), west is left (-x)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proto import *; from isl.act import sm
ART = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'art', '')
class Free:      # a voyage written by hand instead of simulated: what the crew's footing feels of it
    def __init__(s, amp=1.2, sd=0.): s.a = amp; s.sd = sd
    def at(s, t): return np.zeros(8)
    def slide(s, t): return s.a*math.sin(t*1.25+s.sd)*(.7+.3*math.sin(t*.7))
class Compass:
    """A brass compass on an oak stand, beside the wheel. The card always points north, so as the ship turns the card swings under the red mark at her bow."""
    def __init__(s, ship, x=-9.9, y=.74, r=.19, h=.62, parent=None):
        z = S.deckz(x); g = s.g = empty('compass', (x, y, z+h), ship.root if parent is None else parent); s.r = r; br = mat('cbrass', '#c98f2e', .25, .28, .75); ok = mat('coak', '#7d4a28', .4, .5, scale=5, rnd=.2); dk = mat('cdark', '#1d1a1c', .1, .8)
        ink(lathe([(r*.80, -h), (r*.80, -h+.05), (r*.55, -h+.09), (r*.55, -.20), (r*.95, -.12), (r*.95, -.06)], ok, 28, g), .008)
        ink(lathe([(.001, -.09), (r*.8, -.085), (r*1.10, -.03), (r*1.16, .012), (r*1.13, .040), (r*1.02, .044), (r*1.0, .012), (r*1.0, -.02), (.001, -.02)], br, 48, g), .006); lathe([(.001, -.018), (r, -.018)], dk, 40, g)
        s.card = empty('card', (0, 0, .012), g); n = 48; V = [(0, 0, 0)]+[(r*.965*math.cos(2*math.pi*i/n), r*.965*math.sin(2*math.pi*i/n), 0) for i in range(n)]; m = image_mat('im_compass', ART+'compass.png', .7); mesh('dial', V, [(0, 1+i, 1+(i+1) % n) for i in range(n)], m, uv=[(.5+.498*v[0]/(r*.965), .5+.498*v[1]/(r*.965)) for v in V], parent=s.card)
        rd = mat('cred', '#e0261c', .1, .4, emit=.35); s.mark = mesh('lubber', [(r*1.24, -.032, .056), (r*1.24, .032, .056), (r*.93, 0, .050), (r*1.24, -.032, .046), (r*1.24, .032, .046), (r*.93, 0, .044)], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], rd, parent=g)
        s.cr = []; rs = random.Random(5); wh = mat('crackw', '#f4fbfb', .0, .3, emit=.9); hub = (r*.18, r*.22)
        for k in range(11):
            a = 2*math.pi*k/11+rs.uniform(-.2, .2); p = [hub]; q = hub
            while math.hypot(*q) < r*.97 and len(p) < 12: a += rs.uniform(-.38, .38); q = (q[0]+r*.16*math.cos(a), q[1]+r*.16*math.sin(a)); p.append(q if math.hypot(*q) < r*.97 else (q[0]*r*.97/math.hypot(*q), q[1]*r*.97/math.hypot(*q)))
            for i in range(len(p)-1): s.cr.append((tube([(*p[i], .036), (*p[i+1], .036)], .0011 if i < 3 else .0007, wh, 4, g), i*.018+.02*rs.random()))
            if k % 2 == 0 and len(p) > 3: a2 = a+1.2; s.cr.append((tube([(*p[2], .036), (p[2][0]+r*.25*math.cos(a2), p[2][1]+r*.25*math.sin(a2), .036)], .0011, wh, 4, g), .07))
        s.crack(-1)
    def crack(s, u):
        for o, a in s.cr: o.hide_render = u < a
    def turn(s, yaw): s.card.rotation_euler[2] = R(-(yaw-90)-90)      # the art has north at the top (+y); at yaw 90 north lies at the bow (+x)
class Turn:
    """Where she goes when she is dragged round: north, then swinging to west, sliding sideways as she turns."""
    def __init__(s, y0=92., y1=182., a=.6, d=3.4, v=8.5, slip=4., T=9.):
        s.dt = 1/60; s.t0 = -6; x = y = 0.; s.A = []; s.yaw = lambda t: y0+(y1-y0)*sm(t, a, d)+7*math.exp(-max(0, t-a-d)*1.1)*math.sin(max(0, t-a-d)*2.0)
        for i in range(int((T-s.t0)/s.dt)): t = s.t0+i*s.dt; h = R(s.yaw(t)); k = sm(t, a, d); u = v*(1+.35*k); sl = slip*math.sin(math.pi*min(1, max(0, (t-a)/d))); x += (u*math.cos(h)-sl)*s.dt; y += u*math.sin(h)*s.dt; s.A.append((x, y))
        s.A = np.array(s.A); s.A -= s.A[int(-s.t0/s.dt)]
    def at(s, t): i = min(len(s.A)-1, max(0, int(round((t-s.t0)/s.dt)))); return tuple(s.A[i])
    def foam(s, t):      # the track she leaves: anyone can read the turn from it
        P = np.array([s.at(t-.22*i) for i in range(2, 46)])
        def f(X, Y, Z, F):
            n = (np.abs(X-P[:, 0].mean()) < 90) & (np.abs(Y-P[:, 1].mean()) < 90); x = X[n]; y = Y[n]; b = np.zeros_like(x)
            for i, (a, c) in enumerate(P): b = np.maximum(b, np.exp(-((x-a)**2+(y-c)**2)/(3.6+.09*i)**2)*(1-i/90))
            F = F.copy(); F[n] = np.maximum(F[n], np.clip(b*1.25, 0, .82)); return Z, F
        return f
class Wall:
    """A single wave higher than the masts. Its cross-section goes from a hill to a falling lip as curl goes from 0 to 1. It travels towards -y."""
    A = [(-95, -3), (-60, 9), (-32, 27), (-12, 42), (0, 47), (5, 45), (8, 40), (10.5, 33), (14, 24), (20, 13), (28, 4), (38, -2), (54, -5), (70, -6)]
    B = [(-95, -3), (-58, 10), (-30, 29), (-10, 44), (4, 49), (17, 47), (27, 39), (31, 30), (25, 33), (14, 32), (8, 20), (13, 4), (22, -4), (52, -6)]
    def __init__(s, sea, W=330, H=1., nu=230, nv=130, seed=3):
        s.H = H; s.nu, s.nv = nu, nv; s.u = np.linspace(-1, 1, nu); s.W = W; F = [(i*nv+j, i*nv+nv+j, i*nv+nv+j+1, i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]; s.o = mesh('wall', np.zeros((nu*nv, 3)), F, mats=wallmat(), uv=[(u*W/60, j/(nv-1)) for u in s.u for j in range(nv)], smooth=True); s.o.data.attributes.new('foam', 'FLOAT', 'POINT'); s.v = MATS['wallw'].node_tree.nodes['run']; n = 5200; s.n = n; s.q = np.random.RandomState(seed).rand(n, 7); s.d = Droplets(n, '#e2eeee', .40, seed)
    def prof(s, c):
        P = np.array(s.A, float)*(1-c)+np.array(s.B, float)*c; m = len(P); t = np.linspace(0, m-1.0001, s.nv); i = t.astype(int); f = t-i; g = lambda k: P[np.clip(i+k, 0, m-1)]; p0, p1, p2, p3 = g(-1), g(0), g(1), g(2); f = f[:, None]; return .5*((2*p1)+(-p0+p2)*f+(2*p0-5*p1+4*p2-p3)*f*f+(-p0+3*p1-3*p2+p3)*f**3)
    def at(s, t, y, curl, x0=0.):
        """y = where the crest stands; the middle breaks first."""
        X = s.u*s.W/2; loc = np.clip(curl*(1.25-.55*np.abs(s.u-.05)**1.2)+.10*np.sin(X*.045+1)*min(1, curl*3)+.05*np.sin(X*.13), 0, 1.08); hh = s.H*(1-.42*np.abs(s.u)**2.2+.05*np.sin(X*.06+2))*(1-np.abs(s.u)**9); bow = 34*np.abs(s.u)**2
        N = 24; T = np.stack([s.prof(k) for k in np.linspace(0, 1.08, N)]); k = loc/1.08*(N-1.001); i = k.astype(int); f = (k-i)[:, None, None]; P = T[i]*(1-f)+T[i+1]*f; j = np.arange(s.nv)/(s.nv-1); rip = .9*np.sin(X[:, None]*.35+j*22-t*3)+.5*np.sin(X[:, None]*.9-j*40+t*5)+.35*np.sin(X[:, None]*1.7+j*61); V = np.stack([np.repeat((X+x0)[:, None], s.nv, 1)+.6*rip, y+bow[:, None]-P[..., 0]*hh[:, None]+rip*.55, P[..., 1]*hh[:, None]+rip*.30], -1)
        lip = np.exp(-((j-.50)/.10)**2)*np.clip(loc*1.4, 0, 1)[:, None]+.55*np.exp(-((j-.36)/.05)**2)[None]+.35*np.clip((j-.80)/.2, 0, 1)[None]; me = s.o.data; me.vertices.foreach_set('co', V.reshape(-1, 3).astype(np.float32).ravel()); me.attributes['foam'].data.foreach_set('value', np.clip(lip, 0, 1).astype(np.float32).ravel()); me.update(); s.v.outputs[0].default_value = t; s.V = V
        q = s.q; age = (t*(.55+.4*q[:, 0])+q[:, 1]) % 1; ui = np.clip((q[:, 2]*s.nu).astype(int), 0, s.nu-1); vi = ((.33+.25*q[:, 3])*s.nv).astype(int); b = V[ui, vi]; tt = age*1.6; vel = np.stack([(q[:, 4]-.5)*7, -6-13*q[:, 5]*loc[ui], 5*q[:, 6]-1], 1); p = b+vel*tt[:, None]; p[:, 2] -= 4.9*tt**2; s.d.set(p, (.05+.34*q[:, 5]**3)*np.sin(math.pi*np.clip(age, 0, 1))*(.25+loc[ui]), vel+np.array([0, 0, -9.8])*tt[:, None], .05)
def wallmat():
    if 'wallw' in MATS: return MATS['wallw']
    m, t = newmat('wallw'); uv = t.node('ShaderNodeTexCoord').outputs['UV']; v = t.node('ShaderNodeValue'); v.name = 'run'; sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], uv); cv = t.node('ShaderNodeCombineXYZ'); t.set(cv.inputs[0], sp.outputs[0]); t.set(cv.inputs[1], t.math('ADD', sp.outputs[1], t.math('MULTIPLY', v.outputs[0], .035))); a = t.noise(t.mapping(cv.outputs[0], (9, 3.2, 1)), 1.2, 7, 1.0, .62); b = t.noise(t.mapping(cv.outputs[0], (2.2, 9, 1)), 1., 5, 1.2, .6)      # streaks drawn up the face as the wave drinks the sea in front of it
    col = t.ramp(t.math('ADD', t.math('MULTIPLY', a, .6), t.math('ADD', t.math('MULTIPLY', b, .25), t.math('MULTIPLY', sp.outputs[1], .12))), [(.36, hx('#071a22')), (.47, hx('#0f3440')), (.56, hx('#1d5a62')), (.66, hx('#3f8b89')), (.78, hx('#9cc9bf'))]); fo = t.node('ShaderNodeAttribute', attribute_name='foam').outputs['Fac']; w = t.step(t.math('ADD', t.math('MULTIPLY', a, .75), t.math('MULTIPLY', fo, .52)), .56, .74); col = t.mix(w, col, hx('#dfeceb')); p = t.node('ShaderNodeBsdfPrincipled'); t.set(p.inputs['Base Color'], col); t.set(p.inputs['Roughness'], t.math('ADD', .16, t.math('MULTIPLY', w, .6))); u = t.node('ShaderNodeBump'); u.inputs['Strength'].default_value = .5; u.inputs['Distance'].default_value = .8; t.set(u.inputs['Height'], a); t.l.new(u.outputs[0], p.inputs['Normal']); finish(t, p.outputs[0]); MATS['wallw'] = m; return m
def ship(yaw=90, waves=CROSS, amp=1.2, k=1.):
    storm_sky(k); sea = Sea(waves, (0, 0), 'storm'); s = Evergreen(sea, (0, 0), yaw); helm_station(s); s.voy = Free(amp); s.speed = 1.2; [setattr(o, 'hide_render', True) for o in s.root.children if o.type == 'MESH' and (o.location-Vector((-9.95, .95, S.deckz(-11)))).length < .05]; return sea, s
def steady(s, t, a, whl):      # the wheel and what the captain's hands need from the ship
    s.wheel = whl; s.K['wheel'].rotation_euler = (R(whl), 0, 0)
def noglare():      # lamps light the scene but never show up as white patches in wet wood or water
    for o in bpy.context.scene.objects:
        if o.type == 'LIGHT': o.visible_glossy = False
def dull(r=.55):      # wet planks glow softly instead of mirroring the lamp
    for m in bpy.data.materials:
        for n in (m.node_tree.nodes if m.node_tree and m.name.startswith(('deck', 'plank')) else ()):
            if n.bl_idname == 'ShaderNodeBsdfPrincipled':
                for q in ('Roughness', 'Coat Roughness'): [m.node_tree.links.remove(l) for l in list(n.inputs[q].links)]; n.inputs[q].default_value = r
                n.inputs['Coat Weight'].default_value = 0; print('dull', m.name)
def compass_shot(yawf, whlf, crackt=None, spin=None, calm=False):
    if calm: sky('#3f86cc', '#bfe0ea', .55, 1., seed=3); sun(43, -52, 5.0, '#fff0cc', .6); set_haze(1150, '#a9d6e0'); sea = Sea(CALM, (0, 0), 'calm', foam=.3); s = Evergreen(sea, (0, 0), 90); helm_station(s); s.voy = Free(.1); [setattr(o, 'hide_render', True) for o in s.root.children if o.type == 'MESH' and (o.location-Vector((-9.95, .95, S.deckz(-11)))).length < .05]
    else: sea, s = ship(); wet(); furl(s)
    cmp_ = Compass(s, -10.72, .86, .20); cp = crew(s, 'captain', -11.17, 0, 90, 'calm' if calm else 'stern'); co = Company(s, 'calm' if calm else 'panic', clear=((-11.17, 0, .8), (-10.7, .86, .9), (-9.4, .3, 1.1)), keep=lambda x, y: x > -9.6); dc = DeckCam(s, 30, .15); fill = area((-11.5, 1.6, D(-11)+2.6), (-10.72, .86, D(-10.7)+.6), 1.2, 60 if calm else 110, '#fff0d8' if calm else '#cfe0e6'); fill.parent = s.root; ra = None if calm else Rain(500, .8, op=.28); li = None if calm else Lightning([.5], (-40, 330, 160), power=4)
    calm or dull()
    n = 1500; q = np.random.RandomState(4).rand(n, 6); dr = Droplets(n, '#e8f4f5', .4, 4, s.root)
    def f(t):
        y = yawf(t); s.sail(t, 0, 5*t, 90 if calm else y, 1. if calm else 1.9, 1.); sea.at(t, (0, 5*t)); steady(s, t, 0, whlf(t)); steer(cp, s, t); act(cp, t, [(0, 'calm' if calm else 'strain')]); co.at(t); cmp_.turn(y)
        if spin and t > crackt: u = t-crackt; cmp_.card.rotation_euler = (R(3.5*math.sin(u*9)*math.exp(-u*.4)+1), R(3*math.cos(u*8)*math.exp(-u*.4)), R(-(y-90)-90+spin(u)))
        else: cmp_.card.rotation_euler[0] = R((1.0 if calm else 2.6)*math.sin(t*3.1)); cmp_.card.rotation_euler[1] = R((1.0 if calm else 2.2)*math.sin(t*2.4+1))
        if crackt is not None:
            u = t-crackt; cmp_.crack(u); c0 = np.array([-10.72, .86, D(-10.72)+.68]); v = np.stack([(q[:, 0]-.35)*3.2, -1.2-3.4*q[:, 1], .4+2.6*q[:, 2]], 1); b = c0+np.stack([(q[:, 3]-.5)*.5, .30+.5*q[:, 4], (q[:, 5]-.3)*.3], 1); u2 = max(0, u+.10-0)-.12*q[:, 5]; P = b+v*u2[:, None]; P[:, 2] -= 4.9*u2**2; dr.set(P, (.002+.008*q[:, 4]**3)*((u2 > 0) & (u2 < .9)), v+np.array([0, 0, -9.8])*np.maximum(u2, 0)[:, None], .06, 3.)
        else: dr.set(np.zeros((n, 3))-50, np.zeros(n))
        sh = 0 if crackt is None else 5*math.exp(-abs(t-crackt)*5)*(t > crackt); k = ease(t, 0, 3); dc.at((-11.42+.06*k, 1.02-.03*k, D(-10.7)+1.44-.05*k), (-10.66, .66, D(-10.7)+.60), 30, (.15 if calm else .8)+sh, t)
        if ra: ra.at(t, dc.c); li.at(t)
    return f
def north():      # a fair morning, and the card says north
    return compass_shot(lambda t: 90+1.5*math.sin(t*.9), lambda t: 6*math.sin(t*.9), calm=True)
def swing_west():      # the same card in the storm: north slides away from the mark, and west comes round and stays
    return compass_shot(lambda t: 94+3*math.sin(t*4)+86*sm(t, .7, 2.0)+5*math.exp(-max(0, t-2.7)*1.6)*math.sin(max(0, t-2.7)*4), lambda t: -40*t-190*sm(t, .6, 1.7))
def crack():      # the sea comes over the rail, the glass goes, and the card no longer knows anything
    return compass_shot(lambda t: 180+4*math.sin(t*5), lambda t: 520*sm(t, .5, 2.4), crackt=.55, spin=lambda u: 1300*(1-math.exp(-u*.75))+22*math.sin(u*13)*math.exp(-u*.5))
def torn():      # the captain hauls for the north; the wheel is stronger
    sea, s = ship(94); wet(); furl(s); cp = crew(s, 'captain', -11.17, 0, 90, 'stern'); jo = crew(s, 'sailor_joe', -12.6, -1.25, 80, 'shock'); el = crew(s, 'sailor_eli', -12.8, 1.35, 100, 'shock'); co = Company(s, 'panic', clear=((-11.17, 0, .9), (-12.6, -1.25, .7), (-12.8, 1.35, .7), (-9.4, -.4, 1.2)), keep=lambda x, y: x < -11.4 and x != -18.4); dc = DeckCam(s, 24, .25); ra = Rain(650, 1., op=.30); li = Lightning([1.35], power=2.6); fill = area((-8.2, .6, D(-9)+2.2), (-11.5, 0, D(-11)+.7), 3, 180, '#bcd2dc'); fill.parent = s.root; b = Burst(s, (-17, 4.4, D(-17)+.9), (-11, 4.8, D(-11)+.9), .9, 8.5, 4.6, 900, 13); T = 1.35      # the moment it tears loose
    def f(t):
        y = 94+60*sm(t, T-.1, 2.6); s.sail(t, 0, 5*t, y, 2., 2.4); s.root.rotation_euler[0] += R(-13*sm(t, T-.2, 1.1)+4*math.sin(t*2.4)); s.att = (s.att[0]-13*sm(t, T-.2, 1.1)+4*math.sin(t*2.4), *s.att[1:]); bpy.context.view_layer.update(); sea.at(t, (0, 5*t))
        w = 34*math.sin(min(t, T)*1.25)+2.5*math.sin(t*17)*(t < T)-900*(max(0, t-T)-.55*(1-math.exp(-max(0, t-T)/.55))); steady(s, t, 0, w); g = sm(t, T-.02, .16); k = sm(t, T, .30); bk = sm(t, T+.05, .5)
        if t < T: steer(cp, s, t)
        else:
            s.wheel = 34*math.sin(T*1.25); steer(cp, s, t); fl = math.sin(t*15); cp.root.location.x -= .55*bk; cp.pose(hl=lerp(V3(-.30, -.36, .98), V3(-.52, -.10, 1.38+.06*fl), k), hr=lerp(V3(.30, -.36, .98), V3(.54, -.02, 1.30-.06*fl), k), bob=-.05-.10*bk, lean=(7-27*k+8*bk, 10*bk, 9*k), head=(-6+4*k, 0, -10*k), fl=(-.23, .07+.22*math.sin(math.pi*min(1, bk*1.0)), .055+.08*math.sin(math.pi*bk)), fr=(.23, -.06, .055))
        act(cp, t, [(0, 'strain'), (T-.02, 'shock')], look=((0, (0, .2)), (T, (.1, -.5)), (T+.7, (-.7, .3))), blink=(.6,), d=.14); co.at(t); b.at(t, dc.c); li.at(t)
        for p, sd, x_, y_ in ((jo, 3, -12.6, -1.25), (el, 7, -12.8, 1.35)): q = osc(t, sd, 5.); p.pose(hl=(-.32, -.16, 1.34), hr=(.32, -.16, 1.36), bob=-.07-.03*abs(q), lean=(4+4*q, 12*sm(t, T, .8), 8*osc(t, sd+1, 2.)), head=(-8, 0, 12*osc(t, sd+2, 2.)), fl=(-.20, .06, .055), fr=(.20, -.06, .055)); act(p, t, [(0, 'terror'), (T-.2, 'scream')], look=((0, (.3, .2)),), blink=(1.0+.1*sd,))
        k2 = ease(t, 0, 2.8); dc.at((-8.75+.1*k2, -.95, D(-9)+1.30), (-11.35, .12, D(-11.6)+.84), 24, .9+2.2*math.exp(-abs(t-T)*3), t); ra.at(t, dc.c)
    return f
def drag():      # from the air: the track runs north, bends, and runs away to the west; the tornado is behind it
    sea, s = ship(92); furl(s); T_ = Turn(); path = twister((82, 120), (58, 92), 5.); sp = Spout(path(0)); cl = Clouds((70, 190)); sea.extra += [None, None]; co = Company(s, 'panic'); ra = Rain(900, 7., op=.12); li = Lightning([1.1, 3.2], (-10, 380, 230)); c = camera((0, 0, 10), (0, 1, 10), 30)
    noglare()
    def f(t):
        y = T_.yaw(t); p = T_.at(t); s.sail(t, *p, y, 1.9, 2.4); k = math.sin(math.pi*min(1, max(0, (t-.5)/3.6))); s.root.rotation_euler[0] += R(11*k); s.att = (s.att[0]+11*k, *s.att[1:]); bpy.context.view_layer.update(); sp.b = path(t); sea.extra[0] = sp.dimple(t); sea.extra[1] = T_.foam(t); sea.at(t, p); sp.at(t); cl.at(t); co.at(t); li.at(t); q = ease(t, -.5, 5.2); fly(c, lerp((30, -92, 58), (8, -84, 47), q)+V3(.5*p[0], .5*p[1], 0), (p[0]*.75+8-6*q, p[1]*.75+16, 6), 27, .9*math.sin(t*.8)); ra.at(t, c)
    return f
def rise():      # she runs west, and behind her the horizon stands up
    sea, s = ship(181, STORM); furl(s); W = Wall(sea, W=760, nu=380); co = Company(s, 'panic'); ra = Rain(900, 6., op=.13); li = Lightning([1.2], (-70, 360, 240), power=7); c = camera((0, 0, 10), (0, 1, 10), 30); hs = 1.
    def f(t):
        x = 14-6.0*t; s.sail(t, x, 0, 181+2*math.sin(t), 1.9, 2.4); k = ease(t, 0, 4); s.root.rotation_euler[0] += R(-9*k); s.att = (s.att[0]-9*k, *s.att[1:]); bpy.context.view_layer.update(); sea.at(t, (x, 0)); W.H = .46+.68*ease(t, -.6, 3.6); W.at(t, 150-26*t-1.2*t*t, .50*sm(t, 1.4, 2.8)); co.at(t); li.at(t); fly(c, (x*.6+4, -84+4*t, 7+1.0*t), (x*.8, 20, 13+15*ease(t, .3, 3.6)), 26, 1.0*math.sin(t*.9)); ra.at(t, c)
    return f
def faces():      # what it looks like in their eyes: the light goes
    sea, s = ship(181, STORM, .6); wet(); furl(s); cp = crew(s, 'captain', -11.6, -.2, 20, 'stern'); be = crew(s, 'sailor_ben', -12.5, .65, 12, 'shock'); jo = crew(s, 'sailor_joe', -10.55, .85, -8, 'shock'); el = crew(s, 'sailor_eli', -13.4, -.25, 24, 'shock'); co = Company(s, 'panic', clear=((-11.6, -.2, .9), (-12.5, .65, .7), (-10.55, .85, .8), (-13.4, -.25, .7), (-11.6, -2.4, 1.6)), keep=lambda x, y: y > -.4 and x < -9); dc = DeckCam(s, 30, .4); ra = Rain(600, .9, op=.26); key = area((-11, -3.6, D(-11)+3.2), (-11.7, 0, D(-11)+.8), 3, 260, '#d6e6ea'); key.parent = s.root
    def f(t):
        s.sail(t, -6*t, 0, 181, 1.8, 2.); k0 = ease(t, 0, 2.4); s.root.rotation_euler[0] += R(-7*k0); s.att = (s.att[0]-7*k0, *s.att[1:]); bpy.context.view_layer.update(); sea.at(t, (-6*t, 0)); co.at(t); key.data.energy = 260*(1-.80*sm(t, .5, 1.5)); u = sm(t, .25, .55); bk = sm(t, 1.15, .7); g = osc(t, 1, 5)
        cp.pose(hl=lerp(V3(-.31, -.05, .66), V3(-.42, -.30, 1.16), bk), hr=lerp(V3(.31, -.05, .66), V3(.40, -.32, 1.22+.01*g), bk), bob=-.03-.09*bk, lean=(6-15*bk, -s.att[0]*.5, 0), head=(2-24*u, 0, 6*(1-u)), fl=(-.20, .04+.10*bk, .055), fr=(.20, -.06, .055)); act(cp, t, [(0, 'strain'), (.35, 'shock'), (1.3, 'terror')], look=((0, (.5, -.2)), (.3, (0, .55))), blink=(.22,))
        for p, sd, a in ((be, 3, .15), (jo, 5, .4), (el, 9, .3)): v = sm(t, a, .45); q = osc(t, sd, 5.4); w = sm(t, a+.7, .5); p.pose(hl=lerp(V3(-.28, -.08, .70), V3(-.30, -.13, 1.38+.02*q), w), hr=lerp(V3(.28, -.08, .70), V3(.30, -.13, 1.38-.02*q), w), bob=-.04-.06*w-.02*abs(q), lean=(5-10*w, -s.att[0]*.5+3*q*w, 0), head=(-22*v, 0, 6*osc(t, sd+1, 2.)), fl=(-.19, .05, .055), fr=(.19, -.05, .055)); act(p, t, [(0, 'worry'), (a, 'shock'), (a+.7, 'scream')], look=((0, (0, .1)), (a, (0, .55))), blink=(a-.1,))
        q = ease(t, 0, 2.6); dc.at(lerp((-11.4, -2.65, D(-11)+1.02), (-11.5, -2.15, D(-11)+.98), q), (-11.75, .3, D(-11.7)+.92), 27, .7+.8*q, t); ra.at(t, dc.c)
    return f
def smash():      # the lip comes down across her
    sea, s = ship(182, STORM); furl(s); W = Wall(sea, seed=8); co = Company(s, 'panic'); ra = Rain(700, 5., op=.12); c = camera((0, 0, 10), (0, 1, 10), 30); n = 5200; q = np.random.RandomState(12).rand(n, 7); dr = Droplets(n, '#eef6f6', .55, 12); T = 1.25; fz = [Fizz(np.array((x, y, z)), None, 60+i) for i, (x, y, z) in enumerate([(a, b, 9+3*(i % 3)) for i, (a, b) in enumerate([(x, y) for x in np.linspace(-34, 34, 9) for y in (-3, 6)])])]
    for z in fz: z.o.scale = (1, 1, 1)
    def f(t):
        s.sail(t, -4*t, 0, 182, 2., 2.4); hit = sm(t, T, .8); s.root.rotation_euler[0] += R(-8-34*hit); s.att = (s.att[0]-8-34*hit, *s.att[1:]); s.root.location.z -= 5.5*hit; s.root.location.y -= 9*hit; bpy.context.view_layer.update(); sea.at(t, (-4*t, 0)); W.H = 1.12; W.at(t, 40-13*t+max(0, t-T)*6, min(1., .42+.62*sm(t, 0, 1.25))); co.at(t); u = t-T-.18*q[:, 6]; x0 = (q[:, 0]-.5)*78-4*T; v = np.stack([(q[:, 0]-.5)*22+(q[:, 1]-.5)*14, -5-24*q[:, 2], 4+27*q[:, 3]*np.sin(math.pi*q[:, 0])**.5], 1); P = np.stack([x0, 5-10*q[:, 4], 6+10*q[:, 5]], 1)+v*np.maximum(u, 0)[:, None]; P[:, 2] -= 4.9*np.maximum(u, 0)**2; dr.set(P, (.06+.62*q[:, 4]**4)*(u > 0), v+np.array([0, 0, -9.8])*np.maximum(u, 0)[:, None], .045, 2.6)
        for i, z in enumerate(fz):
            w = t-T-.03*(i % 5); z.o.hide_render = w <= 0
            if w > 0: z.o.location = z.p+np.array([0, -13*w, 14*w-5*w*w]); r = 3+15*(1-math.exp(-2.4*w)); z.o.scale = (r*1.15, r*.9, r); z.v.default_value = .95*min(1, w*8)
        sh = math.exp(-max(0, t-T)*2)*(t > T); fly(c, (-2+sh*.8*math.sin(t*57), -62+.6*t, 8+sh*.8*math.sin(t*49)), (-3, 6, 22-9*sm(t, .5, .9)), 25, 2.2*math.sin(t*1.3)+2*sh*math.sin(t*41)); ra.at(t, c)
    return f
def lying(p, x, y, yaw, side=1, up=.17):      # on one side, face towards the reader; side 1 = head to the right
    k = p.scale; p.root.location = (x, y, S.deckz(x)+up*k); p.root.rotation_euler = Matrix.Rotation(R(yaw), 3, 'Z').to_4x4().to_euler() if 0 else (Matrix.Rotation(R(yaw), 3, 'Z')@Matrix.Rotation(R(84*side), 3, 'Y')).to_euler()
def out():      # after the noise. the captain is the last to go
    sea, s = ship(180, SWELL, .15, .9); wet(); furl(s); cp = crew(s, 'captain', -11, 0, 0, 'stern'); L = []; C_ = Compass(s, -11.98, -.72, .15, .13); C_.g.rotation_euler = (R(30), R(-7), R(-30)); C_.g.location.z += .05; C_.crack(9)
    for i, (nm, x, y, w, sd) in enumerate((('sailor_ben', -12.9, .75, 14, -1), ('sailor_joe', -9.8, 1.15, -12, 1), ('senior', -11.5, 1.75, 6, 1), ('sailor_eli', -13.6, 2.2, -8, 1), ('sailor_gus', -10.2, 2.7, 10, -1), ('sailor_mack', -12.4, 3.0, -5, -1))): p = crew(s, nm, x, y, 0, 'calm'); L.append((p, x, y, w, sd, i))
    for i in range(16): r = random.Random(i); x = -19+i*.95 if i < 9 else -8.4+(i-9)*1.1; m = Mate(s, i % 10, 'worry'); L.append((m, x if x < -8.9 or x > -8 else -9.1, r.uniform(1.4, 3.6) if i < 9 else r.uniform(-1, 3), r.uniform(-25, 25), r.choice((-1, 1)), i+6))
    dc = DeckCam(s, 30, .5); key = area((-9.6, -2.8, D(-10)+2.4), (-11.2, 0, D(-11)+.2), 1.6, 95, '#c3d8e4'); rim = area((-13.5, 3.4, D(-13)+2.2), (-11.2, 0, D(-11)+.2), 1.4, 150, '#8fb4cc'); [setattr(o, 'parent', s.root) for o in (key, rim)]; ra = Rain(420, .8, (3, -1), op=.20); w = DeckWash(s, -19, -9, -.6, 1, 4.6)
    def f(t):
        s.sail(t, -2*t, 0, 180, .8, .9); sea.at(t, (-2*t, 0)); w.at(t); b = math.sin(t*1.9); lying(cp, -11.45, -.12, 6, 1); rh = sm(t, .5, 1.2)*(1-sm(t, 2.5, .8)); cp.pose(hl=lerp(V3(-.16, -.42, .86), V3(-.10, -.62, .98), rh), hr=(.22, -.30, .72), bob=.004*b, lean=(9+1.2*b, 0, 0), head=(4-7*rh+6*sm(t, 2.7, .7), 0, 0), fl=(-.08, -.26, .16), fr=(.12, .05, .06)); d = .30+.28*math.sin(t*2.1)*(1-sm(t, 2.2, .5)); act(cp, t, [(0, 'strain'), (1.0, 'worry'), (2.9, 'calm')], look=((0, (.2, -.3)), (.8, (-.1, -.7))), shut=max(0, min(1, d*(1-sm(t, 2.6, .8))+sm(t, 2.6, .8))))
        for p, x, y, yw, sd, i in L:
            lying(p, x, y, yw, sd); r = math.sin(t*1.5+i); p.pose(hl=(-.24, -.26-.05*(i % 3), .74+.10*(i % 2)), hr=(.24, -.18, .60+.12*(i % 3)), lean=(6+5*(i % 3)+r, 0, 0), head=(6, 0, 0), fl=(-.10, -.16*(i % 3), .10), fr=(.12, .06, .06))
            if i < 6: act(p, 0, [(0, 'worry')], shut=1.)
        C_.card.rotation_euler[2] = R(40+260*(1-math.exp(-t*.55))+6*math.sin(t*3)*math.exp(-t*.5)); q = ease(t, 0, 4.4); dc.at(lerp((-11.55, -2.05, D(-11)+.50), (-11.5, -1.65, D(-11)+.44), q), (-11.18, .4, D(-11)+.20), 29, .25, t); k = 1-sm(t, 3.2, 1.1); key.data.energy = 95*k; rim.data.energy = 150*k; ra.at(t, dc.c)
    return f
if __name__ == '__main__':
    import time; what, out_ = sys.argv[1:3]; a, b, st = [int(x) for x in sys.argv[3:6]]; w, h, spp, th = [int(x) for x in (sys.argv[6:10] or (960, 540, 4, 4))]; t0 = time.time(); reset(); shot = globals()[what](); print('built', round(time.time()-t0, 1), 'inks', split_ink(), flush=True); run(shot, out_, range(a, b, st), w, h, spp, th)
