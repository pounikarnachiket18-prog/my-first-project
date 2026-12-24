"""Building blocks for animals: ring lofts, fins, foils, eyes, limbs, skins and swimming motion. Nose +X at x=0, body runs to -X, up +Z."""
from core import *
from scipy.interpolate import PchipInterpolator as PI

def skin(name, rough=.45, sss=.0, bump=(60, .25, .004), metal=0., var=.25, coat=.0, sssc=(1, .4, .3), scale=1., emit=0., spec=.5, wart=None, speck=None, sheen=0.):
    """Skin driven by the painted vertex colour, with procedural mottling and relief in rest space."""
    m, t, out = mat(name); c = t.attr("col").outputs['Color']; p = t.scalev(t.attr("rest").outputs['Vector'], (1/scale,)*3)
    n = t.noise(p, bump[0]*.12, 5, .6); f = t.noise(p, bump[0], 4, .6); col = t.mix(1., c, t.n('CombineXYZ', dict(zip((0, 1, 2), [t.ramp(n, .25, .75, 1-var, 1+var)]*3))).outputs[0], 'MULTIPLY')
    h = t.m('ADD', f, t.m('MULTIPLY', n, .8))
    if speck: sv = t.n('TexVoronoi', {'Vector': p, 'Scale': speck}).outputs; sk = t.m('MULTIPLY', t.ramp(sv[0], .42, .22), t.ramp(t.noise(p, speck*.12, 4), .38, .62)); col = t.mix(t.m('MULTIPLY', sk, .55), col, t.mix(1., col, (.42, .22, .20), 'MULTIPLY')); wr = t.noise(t.scalev(p, (2.4, 7., 7.)), 2.2, 6, .62, 1.4); h = t.m('ADD', h, t.m('MULTIPLY', wr, 1.6)); h = t.m('ADD', h, t.m('MULTIPLY', sk, .3))
    if wart: w = t.n('TexVoronoi', {'Vector': p, 'Scale': wart}).outputs[0]; h = t.m('ADD', h, t.ramp(w, .0, .45, 1.6, 0))
    d = dict(Base_Color=col, Roughness=t.ramp(f, .3, .7, rough*.8, min(1, rough*1.2)), Metallic=metal, Normal=t.bump(h, bump[1], bump[2]*scale), Coat_Weight=coat, Coat_Roughness=.15, Specular_IOR_Level=spec)
    if sss: d.update(Subsurface_Weight=sss, Subsurface_Radius=sssc, Subsurface_Scale=.03*scale)
    if sheen: d.update(Sheen_Weight=sheen, Sheen_Roughness=.4)
    if emit: d.update(Emission_Color=col, Emission_Strength=emit)
    t.set(out.inputs[0], t.pr(**d)); return m
def finmat(name, col, rays=18, op=(.95, .55), dark=.45, rough=.35, tip=None):
    """Ray-fin membrane: opaque rays, translucent web. suv = (along base, base→tip)."""
    m, t, out = mat(name); u = t.sep(t.attr("suv").outputs['Vector']); s = t.m('ABSOLUTE', t.m('SINE', t.m('MULTIPLY', u[0], math.pi*rays))); ray = t.ramp(s, .45, .05)
    c = t.mix(ray, col, [k*dark for k in col]); c = t.mix(t.ramp(u[1], .4, 1.), c, tip or col); al = t.m('MAXIMUM', t.ramp(u[1], 0, 1, *op), t.m('MULTIPLY', ray, .9))
    d = t.n('MixShader', {0: .45, 1: t.pr(Base_Color=c, Roughness=rough), 2: t.n('BsdfTranslucent', {0: c})}); t.set(out.inputs[0], t.n('MixShader', {0: al, 1: t.n('BsdfTransparent'), 2: d})); return m
def gel(name, col, core=.06, edge=.85, emit=0., power=1.6, rough=.12, ecol=None):
    """Transparent jelly: clear seen face-on, dense at grazing angles."""
    m, t, out = mat(name); f = t.n('LayerWeight', {0: .5}).outputs['Facing']; c = t.mix(1., t.attr("col").outputs['Color'], col, 'MULTIPLY'); a = t.ramp(t.m('POWER', f, power), 0, 1, core, edge, False)
    s = t.pr(Base_Color=c, Roughness=rough, Specular_IOR_Level=.6); s = t.n('MixShader', {0: .5, 1: s, 2: t.n('BsdfTranslucent', {0: c})})
    if emit: s = t.n('AddShader', {0: s, 1: t.n('Emission', {0: t.mix(1., t.attr("col").outputs['Color'], ecol or col, 'MULTIPLY'), 1: emit})})
    t.set(out.inputs[0], t.n('MixShader', {0: a, 1: t.n('BsdfTransparent'), 2: s})); return m
def eyemat(name="Eye"):
    if name in _EYE and _EYE[name].name in bpy.data.materials: return _EYE[name]
    m, t, out = mat(name); t.set(out.inputs[0], t.pr(Base_Color=t.attr("col").outputs['Color'], Roughness=.05, Coat_Weight=1., Coat_Roughness=.02)); _EYE[name] = m; return m
_EYE = {}
def eye(b, c, d, r, iris=(.5, .4, .15), pupil=.42, sclera=(.03, .03, .03), flat=.8, m=None, glow=None):
    """Eyeball whose painted iris looks along d."""
    k, n = 16, 24; d = nrm(d); a = np.array([0, 0, 1.]) if abs(d[2]) < .9 else np.array([1., 0, 0]); u = nrm(np.cross(a, d)); v = np.cross(d, u); th = np.linspace(0, math.pi, k); ph = np.linspace(0, TAU, n, endpoint=False)
    P = np.array([[np.array(c)+r*(math.cos(x)*d*flat+math.sin(x)*(math.cos(y)*u+math.sin(y)*v)) for y in ph] for x in th]); q = th/math.pi; col = np.zeros((k, n, 3)); fl = 1+.35*np.sin(ph*11)*np.sin(ph*5+1)
    for i in range(k):
        for j in range(n): col[i, j] = (.002, .002, .003) if q[i] < pupil*.42 else (np.array(iris)*fl[j] if q[i] < .40 else sclera)
    b.grid(P, m or eyemat(), cv=True, col=col)

def rings(T, B, W, nu=80, k=None, s=None):
    """Interpolate control rings. T,B: (x,z) of top/bottom points; W: half width."""
    T, B, W = np.array(T, float), np.array(B, float), np.array(W, float); s = np.arange(len(W), dtype=float) if s is None else np.asarray(s, float); q = np.linspace(s[0], s[-1], nu)
    f = lambda a: PI(s, a, axis=0)(q); return f(T), f(B), f(W), q
def loft(b, m, T, B, W, nv=36, pw=1., col=None, cap=True, pz=1., gape=None):
    """Closed ring surface. col(u,v) with u=ring 0..1, v=-1 belly..1 back returns rgb arrays."""
    a = np.linspace(-math.pi/2, 1.5*math.pi, nv, endpoint=False); s, c = np.sin(a), np.cos(a); n = len(W); s2 = np.sign(s)*np.abs(s)**pz
    M = (T+B)/2; H = (T-B)/2; P = np.zeros((n, nv, 3)); P[..., 0] = M[:, :1]+H[:, :1]*s2; P[..., 2] = M[:, 1:]+H[:, 1:]*s2; P[..., 1] = W[:, None]*np.sign(c)*np.abs(c)**pw
    if gape: h, d = gape; k = (1-(-P[..., 0]/h).clip(0, 1))*np.abs(c)[None]**1.6*d; P[..., 0] -= k      # mouth corners pulled back to the jaw hinge
    C = None if col is None else col(np.linspace(0, 1, n)[:, None]*np.ones(nv), np.ones((n, 1))*s, P)
    sl = b.grid(P, m, cv=True, col=C); o = sl.start; km = b.mat(m)
    if cap: b.f += [tuple(o+(n-1)*nv+i for i in range(nv)), tuple(o+i for i in range(nv))[::-1]]; b.mi += [km]*2
    return P
def fin(b, m, base, tip, rows=6, bow=0., col=None, uv=1.):
    base, tip = np.array(base, float), np.array(tip, float); k = len(base); n = max(26, k); q = np.linspace(0, k-1, n); base, tip = PI(np.arange(k), base)(q), PI(np.arange(k), tip)(q); w = np.abs(np.linspace(-1, 1, n)); rows = max(rows, 6)
    tip = base+(tip-base)*(.05+.95*np.sqrt(np.clip(1-w**4.5, 0, 1)))[:, None]; r = np.linspace(0, 1, rows)[:, None, None];      # corners rounded: no fin ends in a straight cut
    P = base*(1-r)+tip*r; P[..., 1] += bow*np.linspace(0, 1, rows)[:, None]**2
    k = len(base); uu, rr = np.meshgrid(np.linspace(0, uv, k), np.linspace(0, 1, rows)); b.grid(P, m, uv=np.stack([uu, rr], -1), col=col)
def foil(b, m, le, te, th, n=14, col=None):
    """Thick aerofoil fin from leading/trailing edge polylines; th = thickness fraction of chord."""
    le, te = np.array(le, float), np.array(te, float); k = len(le); s = np.linspace(0, 1, k); q = np.linspace(0, 1, 24); L, E = PI(s, le)(q), PI(s, te)(q); rd = np.sqrt(np.clip(1-((q-.74)/.262).clip(0, 1)**2, 0, 1))[:, None]; md = L*.25+E*.75; L, E = md+(L-md)*(.06+.94*rd), md+(E-md)*(.06+.94*rd); c = L-E; sp = nrm(np.gradient(PI(s, le)(q)+PI(s, te)(q), axis=0)); nn = nrm(np.cross(nrm(c), sp)); cl = np.linalg.norm(c, axis=1)[:, None]
    a = np.linspace(0, TAU, n*2, endpoint=False); x = (1-np.cos(a))/2; t = np.sin(a)*(1-x)**.35*np.sqrt(x+1e-9)*1.4; tk = th*np.linspace(1, .55, 24)[:, None]
    P = L[:, None]-c[:, None]*x[None, :, None]+nn[:, None]*(t[None, :]*tk*cl)[..., None]; b.grid(P, m, cv=True, col=col); b.add(P[-1], [tuple(range(n*2))], m, None if col is None else (col if np.ndim(col) == 1 else col[-1]))
def tooth(b, m, p, d, l, r, bend=(0, 0, 0)):
    d = nrm(np.array(d, float)); q = np.linspace(0, 1, 5)[:, None]; b.tube(np.array(p)+d*l*q+np.array(bend)*l*q**2, r*(1-q[:, 0]*.93), m, 6)

def swim(V, t, L, f=1.2, amp=.08, lam=1.05, head=.12, phase=0., turn=0., vert=False):
    """Travelling body wave. V in metres, nose x=0."""
    s = np.clip(-V[:, 0]/L, 0, 1.6); A = L*amp*(head+(1-head)*s**1.7); k = TAU/lam; w = k*s-TAU*f*t+phase; y = A*np.sin(w)+turn*L*.4*s*s; dA = L*amp*(1-head)*1.7*np.maximum(s, 1e-4)**.7; dy = -(dA*np.sin(w)+A*k*np.cos(w)+turn*L*.8*s)/L
    j = 2 if vert else 1; q = 1/np.sqrt(1+dy**2); o = V[:, j].copy(); V[:, 0] -= o*dy*q; V[:, j] = y+o*q; return V

class Limbs:
    """Tubes that follow curves given by path(i, s, t) → (n,3). Radius r(i, s)."""
    def __init__(s, m, count, path, rad, n=26, sides=9, name="limbs", col=None, flat=1.): s.path, s.rad, s.c, s.n, s.k, s.flat = path, rad, count, n, sides, flat; s.s = np.linspace(0, 1, n); b = MB(); s.ph = np.linspace(0, TAU, sides, endpoint=False); [b.grid(s._tube(i, 0.), m, cv=True, col=None if col is None else col(i, s.s)[:, None, :]) for i in range(count)]; s.o = b.obj(name)
    def _tube(s, i, t):
        P = np.asarray(s.path(i, s.s, t), float); T = nrm(np.gradient(P, axis=0)); a = np.array([0, 0, 1.]) if abs(T[0][2]) < .85 else np.array([1., 0, 0]); U = nrm(np.cross(T[0], a)); r = np.array(s.rad(i, s.s)*np.ones(s.n)); r[-1] *= .04; r[-2] *= .72; out = []
        for j in range(s.n): U = nrm(U-T[j]*np.dot(U, T[j])); W = np.cross(T[j], U); out.append(P[j]+r[j]*(np.cos(s.ph)[:, None]*U+s.flat*np.sin(s.ph)[:, None]*W))
        return np.array(out)
    def pose(s, t):
        V = np.concatenate([s._tube(i, t).reshape(-1, 3) for i in range(s.c)]); me = s.o.data; me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.update()
class Sheet:
    """Grid surface recomputed from fn(t) → P[a,b,3]."""
    def __init__(s, m, fn, name="sheet", cv=False, cu=False, col=None, uv=None): s.fn = fn; b = MB(); b.grid(fn(0.), m, cv=cv, cu=cu, col=col, uv=uv); s.o = b.obj(name)
    def pose(s, t): me = s.o.data; me.vertices.foreach_set("co", np.asarray(s.fn(t), np.float32).ravel()); me.update()
class Animal:
    """Group of deforming parts under one root."""
    def __init__(s, parts, extra=()): s.p = parts; s.root = empty("animal"); parent([p.o for p in parts]+list(extra), s.root); s.x = list(extra)
    def pose(s, t, loc=None, fwd=None, up=(0, 0, 1), scale=1.):
        for p in s.p: p.pose(t)
        if loc is not None: place(s.root, loc, fwd if fwd is not None else (1, 0, 0), up, scale)
        return s
def mixc(a, b, t): return np.asarray(a)*(1-np.asarray(t)[..., None])+np.asarray(b)*np.asarray(t)[..., None]
