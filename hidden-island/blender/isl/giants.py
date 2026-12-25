"""Three giants. All sculpted as distance fields, cut into rigid stone segments that turn about real joints. Units are metres at true size; every giant faces -y."""
from isl.island import *
from scipy.ndimage import map_coordinates; from mathutils import Euler
_T = np.random.RandomState(11).rand(48, 48, 48).astype(np.float32)
def n3(P, f=1., s=0.):   # smooth value noise, -1..1
    q = P*f+s*7.31+100; i = np.floor(q); r = q-i; r = r*r*(3-2*r); return map_coordinates(_T, (i+r).T % 48, order=1, mode='grid-wrap')*2-1
def fb(P, f, o=3, s=0.): return sum(n3(P, f*2**k, s+k)*.5**k for k in range(o))
def ell(P, c, r): q = (P-np.array(c))/np.array(r); k = np.linalg.norm(q, axis=1); return (k-1)*min(r)*(.55+.45*np.minimum(1, k))
def cap(P, a, b, r0, r1): a = np.array(a, float); d = np.array(b, float)-a; t = np.clip(((P-a)@d)/(d@d), 0, 1); return np.linalg.norm(P-a-t[:, None]*d, axis=1)-(r0+(r1-r0)*t)
def rbox(P, c, h, r, rot=(0, 0, 0)):
    q = P-np.array(c)
    if any(rot): q = q@np.array(Euler([R(x) for x in rot]).to_matrix())
    q = np.abs(q)-np.array(h)+r; return np.linalg.norm(np.maximum(q, 0), axis=1)+np.minimum(q.max(1), 0)-r
def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b+(a-b)*h-k*h*(1-h)
def sm_(k, *D):
    d = D[0]
    for e in D[1:]: d = smin(d, e, k)
    return d
def cut(a, b, k): return -smin(-a, b, k)      # a without b
def vor(P, f, sd):   # distance to the border between blocks, and a random number per block
    q = P*f+sd*3.7; i = np.floor(q); A = np.full(len(P), 9., np.float32); B = A.copy(); I = np.zeros(len(P), np.float32)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                c = i+np.array([x, y, z]); k = c.astype(np.int64) % 48; j = np.stack([_T[k[:, 0], k[:, 1], k[:, 2]], _T[k[:, 1], k[:, 2], k[:, 0]], _T[k[:, 2], (k[:, 0]+17) % 48, k[:, 1]]], 1); d = np.linalg.norm(c+.12+.76*j-q, axis=1); m = d < A; B = np.where(m, A, np.minimum(B, d)); I = np.where(m, _T[k[:, 0], (k[:, 2]+5) % 48, k[:, 1]], I); A = np.where(m, d, A)
    return (B-A)/f, I
def rocky(P, d, seed, big=.9, ledge=.38, crack=.45, cell=5.):
    """Weathering: fitted blocks that sit proud of one another with deep joints, bedding ledges, and grain."""
    near = np.abs(d) < 3.; Q = P[near]; e = d[near]
    if not len(Q): return d
    w = Q+cell*.16*np.stack([n3(Q, .9/cell, seed+j) for j in (3, 4, 5)], 1); w2 = w*np.array([1, 1, 1.35]); g, i = vor(w2, 1/cell, seed); e = e-big*.55*fb(Q, .13, 2, seed)-big*.9*(i-.5)-.16*fb(Q, .7, 3, seed+9); z = w[:, 2]*2.1/cell+.5*n3(Q, .1, seed+6); f = z-np.floor(z); e = e-ledge*(np.minimum(f/.72, (1-f)/.28)-.5)+crack*1.5*np.clip(1-g/(cell*.085), 0, 1)**1.3; o = d.copy(); o[near] = e; return o
def nets(fn, lo, hi, res):   # surface nets: one vertex per cell the surface passes through
    ax = [np.arange(a, b+res, res) for a, b in zip(lo, hi)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1); sh = G.shape[:3]; P = G.reshape(-1, 3).astype(np.float32); D = np.concatenate([fn(q) for q in np.array_split(P, max(1, len(P)//400000))]).reshape(sh); I = D < 0; O = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; sl = lambda o: tuple(slice(x, n-1+x) for x, n in zip(o, sh)); n = sum(I[sl(o)].astype(np.int8) for o in O); C = np.argwhere((n > 0) & (n < 8)); acc = np.zeros((len(C), 3)); cnt = np.zeros(len(C)); at = lambda o: D[tuple((C+np.array(o)).T)]
    for o in O:
        for a in range(3):
            if o[a]: continue
            q = list(o); q[a] = 1; u, v = at(o), at(q); m = (u < 0) != (v < 0); t = np.where(m, u/np.where(m, u-v, 1), 0); p = np.tile(np.array(o, float), (len(C), 1)); p[:, a] += t; acc[m] += p[m]; cnt[m] += 1
    V = np.array(lo)+(C+acc/cnt[:, None])*res; ix = -np.ones([x-1 for x in sh], np.int64); ix[tuple(C.T)] = np.arange(len(C)); F = []
    for a in range(3):
        b, c = (a+1) % 3, (a+2) % 3; s0 = [slice(1, x-1) for x in sh]; s1 = list(s0); s0[a] = slice(0, sh[a]-1); s1[a] = slice(1, sh[a]); A, B = I[tuple(s0)], I[tuple(s1)]; E = np.argwhere(A != B); of = np.ones(3, int); of[a] = 0; E = E+of; fl = I[tuple(E.T)]; eb = np.eye(3, dtype=int)[b]; ec = np.eye(3, dtype=int)[c]; g = lambda q: ix[tuple(q.T)]; Q = np.stack([g(E-eb-ec), g(E-ec), g(E), g(E-eb)], 1); Q[~fl] = Q[~fl][:, ::-1]; F.append(Q)
    return V, np.concatenate(F)
def stonemat(name='gstone', cols=('#2c2827', '#544c46', '#7a6f63', '#a09280', '#cdbfa4'), moss=1., wet=0.):
    """The cliff's own rock, but fixed to the body so it travels with it; moss lies on whatever faces the sky."""
    if name in MATS: return MATS[name]
    m, t = newmat(name); p = t.node('ShaderNodeTexCoord').outputs['Object']; g = t.node('ShaderNodeNewGeometry'); z = t.node('ShaderNodeSeparateXYZ'); t.set(z.inputs[0], g.outputs['Normal']); b1 = t.noise(t.mapping(p, (.22, .22, .06)), 1, 6, .7, .6); b2 = t.noise(t.mapping(p, (.05, .05, .42)), 1, 4, .9); b3 = t.noise(p, .75, 5, .6); k = t.math('ADD', t.math('ADD', t.math('MULTIPLY', b1, .45), t.math('MULTIPLY', b2, .30)), t.math('MULTIPLY', b3, .25)); c = t.ramp(k, [(q, hx(h)) for q, h in zip((.36, .46, .54, .63, .74), cols)])
    pt = t.step(g.outputs['Pointiness'], .44, .52); c = t.mix(1., c, t.mix(pt, hx('#6d6468'), hx('#ffffff')), 'MULTIPLY'); mc = t.ramp(t.noise(p, .9, 4, .4), [(.35, hx('#2f4a1c')), (.5, hx('#4f7426')), (.66, hx('#86a03a'))]); up = t.math('ADD', z.outputs[2], t.math('MULTIPLY', t.math('SUBTRACT', t.noise(p, .35, 5, .6), .5), 1.5)); ms = t.math('MULTIPLY', t.step(up, .34, .58), moss); c = t.mix(ms, c, mc)
    b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], c); b.inputs['Roughness'].default_value = .9-.65*wet; u = t.node('ShaderNodeBump'); u.inputs['Strength'].default_value = .7; u.inputs['Distance'].default_value = .25; t.set(u.inputs['Height'], t.math('ADD', b3, t.math('MULTIPLY', t.noise(p, 3.2, 4, .3), .4))); t.l.new(u.outputs[0], b.inputs['Normal']); cr = t.node('ShaderNodeAttribute', attribute_name='crack').outputs['Fac']; vv = t.node('ShaderNodeValue'); vv.name = 'vein'; b.inputs['Emission Color'].default_value = hx('#ff9a24'); t.set(b.inputs['Emission Strength'], t.math('MULTIPLY', t.math('MULTIPLY', t.math('POWER', cr, 1.6), t.step(t.noise(p, .10, 2, .2), .50, .62)), t.math('MULTIPLY', vv.outputs[0], 3.2))); finish(t, b.outputs[0]); MATS[name] = m; return m
CACHE = os.environ.get('GCACHE', '/tmp/claude-0/s/022058910237/scratchpad/gcache')
def seg(name, fn, lo, hi, res, m, parent, loc=(0, 0, 0)):
    """A stone segment about its joint: an empty at the joint carrying the sculpted mesh. The sculpt is kept on disk."""
    import hashlib, inspect, pickle
    os.makedirs(CACHE, exist_ok=True); key = hashlib.md5((name+str((lo, hi, res))+VERSION).encode()).hexdigest()[:12]; p = f'{CACHE}/{name}_{key}.npz'
    if os.path.exists(p): d = np.load(p); V, F = d['V'], d['F']
    else: V, F = nets(fn, lo, hi, res); np.savez(p, V=V, F=F)
    e = empty(name, loc, parent); o = mesh(name, V, F, m, smooth=True, parent=e); e['mesh'] = o.name
    if name in PL: g, _ = joints(V.astype(np.float32), *PL[name]); o.data.attributes.new('crack', 'FLOAT', 'POINT').data.foreach_set('value', (np.clip(1.1-g/(PL[name][1]*.030), 0, 1)*(0. if name in ('a_head', 'a_jaw') else 1.)).astype(np.float32))
    return e
_s = open(os.path.abspath(__file__)).read(); VERSION = _s[_s.index('def n3('):_s.index('def stonemat(')]+_s[_s.index('def a_head('):_s.index('\nclass Joint')]
# ---- sculpt of the guardian
PL = dict(a_head=(31, 5.5), a_jaw=(32, 5.), a_torso=(33, 9.), a_pelvis=(34, 7.), a_uarm=(35, 7.), a_farm=(36, 7.5), a_palm=(37, 5.), a_thigh=(38, 7.), a_shin=(39, 7.), a_foot=(40, 6.))
def joints(P, sd, cell): w = P+cell*.10*np.stack([n3(P, 1.1/cell, sd+j) for j in (3, 4, 5)], 1); return vor(w*np.array([1, 1, 1.25]), 1/cell, sd)
def slabs(P, d, name, step=.5, deep=.8):
    """Great dressed stones: flat faces, narrow clean joints, each block set a little proud of its neighbour, chipped along its edges."""
    sd, cell = PL[name]; near = np.abs(d) < 3; Q = P[near]; o = d.copy()
    if len(Q): g, i = joints(Q, sd, cell); e = d[near]-step*(i-.5)*1.6+deep*np.clip(1-g/(cell*.055), 0, 1)**1.5-.07*fb(Q, .55, 3, sd)-.10*fb(Q, .16, 2, sd+7); e = e+.45*np.clip(n3(Q, .8, sd+5)-.35, 0, 1)*np.clip(1-g/(cell*.16), 0, 1); o[near] = e
    return o
def mir(P): X = P.copy(); X[:, 0] = np.abs(X[:, 0]); return X
def a_head(P):      # a face cut by people who loved it: long, level, patient
    X = mir(P); T = X.copy(); T[:, 0] = X[:, 0]/(1.03-.018*(P[:, 2]-2)); d = rbox(T, (0, .6, 3.0), (4.9, 5.0, 6.4), 1.5); d = smin(d, rbox(X, (3.5, -3.7, -1.9), (1.5, 1.2, 2.3), .7, (0, 0, -24)), .5)
    d = cut(d, rbox(X, (2.75, -5.9, .75), (1.95, 2.5, 1.35), .45, (0, 7, 0)), .25); W = X.copy(); W[:, 2] -= .16*X[:, 0]; brow = rbox(W, (0, -4.6, 3.05), (5.5, 1.7, .95), .4); d = smin(d, brow, .15)
    h = np.clip((2.8-P[:, 2])/5.2, 0, 1); N = P.copy(); N[:, 0] /= .75+.75*h; N[:, 1] = P[:, 1]+5.2+1.5*h; nose = rbox(N, (0, 0, .2), (1., 1.15, 2.6), .28); d = smin(d, nose*.8, .15); d = smin(d, rbox(X, (0, -4.9, -3.35), (2.7, .95, .42), .3), .2)
    d = smin(d, rbox(X, (5.6, 1.0, .8), (.75, 1.35, 4.2), .45), .15); d = cut(d, rbox(X, (6.4, .8, .8), (.5, .7, 2.9), .3), .1)
    for z in (5.4, 6.7): d = cut(d, rbox(X, (0, -5.0, z), (3.4-.35*(z-5.4), .9, .20), .1), .08)
    d = slabs(P, d, 'a_head', .16, .28); return sm_(.12, d, rbox(P, (0, .7, 9.9), (5.7, 5.5, .8), .35), rbox(P, (0, .8, 11.9), (4.5, 4.4, 1.4), .5), rbox(P, (0, .9, 14.0), (3.0, 3.0, 1.1), .5))
def a_jaw(P): X = mir(P); d = smin(rbox(X, (0, -2.6, -2.6), (4.7, 3.0, 2.0), .9), rbox(X, (0, -4.9, -3.0), (2.5, 1.3, 1.5), .6), .6); return smin(slabs(P, d, 'a_jaw', .14, .25), rbox(X, (0, -4.9, -.75), (2.4, .95, .42), .3), .15)
def a_torso(P):
    X = mir(P); T = X.copy(); T[:, 0] = X[:, 0]/(.70+.026*np.clip(P[:, 2], 0, 24)); d = smin(rbox(T, (0, .6, 15.5), (12.6, 7.0, 9.0), 2.4), rbox(P, (0, .2, 4), (8.2, 5.8, 6.5), 1.8), 1.2); d = smin(d, rbox(P, (0, 4.0, 23), (9.5, 5.5, 4.5), 2.), 1.5); d = smin(d, rbox(P, (0, -1.0, 24.5), (4.6, 4.4, 4.5), 1.2), .8); d = smin(d, rbox(X, (6.2, -6.5, 17.0), (5.4, 1.7, 4.4), .7, (0, 6, 10)), .35)
    for k in range(3): d = smin(d, rbox(X, (3.0, -5.6, 9.4-3.3*k), (2.6-.25*k, 1.0, 1.35), .4), .25)
    d = slabs(P, d, 'a_torso', .55, .95); r_ = np.hypot(P[:, 0], P[:, 2]-16.4); d = cut(d, np.maximum(r_-2.9, P[:, 1]+7.2), .15); d = smin(d, np.maximum(np.abs(r_-3.7)-.75, np.abs(P[:, 1]+7.9)-.95), .15)
    for c, h, a in (((17.6, .8, 23.4), (7.4, 7.6, 3.6), 13), ((16.0, 1.2, 28.2), (5.6, 6.1, 1.9), 13)): d = smin(d, slabs(P, rbox(X, c, h, 1.1, (0, a, 0)), 'a_torso', .35, .8), .15)
    return d
def a_pelvis(P): X = mir(P); return slabs(P, smin(rbox(P, (0, 0, .2), (8.8, 6.2, 4.2), 1.6), rbox(P, (0, -5.6, -4.0), (3.3, 1.2, 5.0), .5), .3), 'a_pelvis', .4, .7)
def a_uarm(P): return slabs(P, smin(cap(P, (0, 0, 0), (0, 0, -14.8), 4.0, 3.2), rbox(P, (0, -.2, -6.6), (4.3, 4.2, 4.6), 1.1), .5), 'a_uarm', .4, .7)
def a_farm(P): T = P.copy(); k = .80+.022*np.clip(-P[:, 2], 0, 16); T[:, 0] /= k; T[:, 1] /= k; return slabs(P, sm_(.4, cap(P, (0, 0, 0), (0, 0, -15.5), 3.2, 3.4), rbox(T, (0, .2, -8.6), (5.2, 4.9, 5.9), 1.1), rbox(P, (0, .2, -15.4), (4.9, 4.6, .9), .4)), 'a_farm', .45, .8)
def a_palm(P): return slabs(P, rbox(P, (0, 0, -3.9), (4.5, 2.1, 3.9), .9), 'a_palm', .2, .35)
def a_f1(P): return smin(rbox(P, (0, .1, -1.9), (1.06, 1.15, 1.75), .4), cap(P, (0, 0, 0), (0, 0, -3.8), .95, .9), .2)
def a_f2(P): return smin(rbox(P, (0, .1, -1.8), (.98, 1.05, 1.65), .4), cap(P, (0, 0, 0), (0, 0, -2.5), .9, .8), .2)
def a_thigh(P): return slabs(P, smin(cap(P, (0, 0, 1), (0, -.8, -10), 4.2, 3.4), rbox(P, (0, -.4, -4.6), (4.6, 4.4, 4.0), 1.2), .5), 'a_thigh', .4, .7)
def a_shin(P): return slabs(P, sm_(.4, cap(P, (0, 0, 0), (0, .3, -8.6), 3.4, 3.6), rbox(P, (0, .2, -5.4), (4.3, 4.3, 3.6), 1.1), rbox(P, (0, -3.4, .2), (2.7, 1.3, 2.3), .6)), 'a_shin', .4, .7)
def a_foot(P): return slabs(P, sm_(.3, rbox(P, (0, -1.6, -1.0), (4.4, 5.8, 2.0), .9), *[rbox(P, (x, -8.0, -1.6), (1.3, 1.6, 1.3), .5) for x in (-2.9, 0, 2.9)]), 'a_foot', .3, .5)
# ---- the drowned one
def skin(P, d, seed, k=1.):   # stretched wet hide: folds, and scattered barnacle bumps
    near = np.abs(d) < 2.5; Q = P[near]; e = d[near]
    if not len(Q): return d
    g, i = vor(Q, .9, seed+40); e = e-.35*k*fb(Q, .22, 3, seed)-.10*k*np.sin(Q[:, 2]*2.4+2.5*n3(Q, .25, seed+3))-.30*k*np.clip(.45-g, 0, 1)*0-.32*k*np.where(i > .86, np.clip(g*2.2, 0, 1)**.6, 0); o = d.copy(); o[near] = e; return o
def b_head(P):
    X = mir(P); d = sm_(1.6, ell(P, (0, 2.6, 2.9), (4.9, 7.4, 4.5)), ell(P, (0, -2.6, 2.6), (4.6, 4.2, 3.2)), cap(P, (0, 3, 4), (0, 12.5, 7.6), 2.7, .5)); d = smin(d, cap(X, (4.3, 1.8, -.4), (3.4, -4.8, .3), 1.0, .8), .8); d = smin(d, cap(X, (3.4, -4.8, .3), (0, -6.9, .6), .62, .6), .6)
    d = cut(d, ell(P, (0, -2.0, -1.4), (4.0, 5.2, 2.5)), .5); d = cut(d, ell(X, (3.9, -4.0, 3.0), (1.75, 2.2, 1.25)), .3); d = smin(d, cap(X, (.9, -5.7, 3.7), (5.2, -1.6, 5.3), .75, 1.15), .7)
    for j in range(5): d = cut(d, cap(X, (4.9, 3.2+1.15*j, 2.4), (4.3, 4.6+1.15*j, -2.0), .30, .16), .2)
    return skin(P, d, 1, .45)
def b_jaw(P): X = mir(P); d = smin(cap(X, (4.5, 1.4, .3), (4.0, -5.0, -2.6), 1.0, .62), cap(X, (4.0, -5.0, -2.6), (0, -8.6, -2.6), .62, .8), .7); d = smin(d, ell(P, (0, -3.0, -3.0), (3.6, 5.2, .6)), .7); return skin(P, d, 2, .4)
def b_torso(P):      # starved: a cage of ribs on a rope of spine
    X = mir(P); d = sm_(1.8, cap(P, (0, 1.6, 0), (0, 2.6, 11), 2.9, 3.1), ell(P, (0, 1.8, 15.0), (7.0, 5.4, 7.6)), cap(X, (1, 2.4, 20.6), (10.6, 1.2, 20.0), 3.0, 2.5), cap(P, (0, 2.4, 20), (0, -5.0, 27), 3.0, 2.1)); d = cut(d, ell(P, (0, -4.6, 9.0), (4.2, 4.0, 4.6)), 1.6)
    for j in range(7): z = 9.4+1.75*j; r = 5.4+.62*j-.085*j*j; d = smin(d, sm_(.3, cap(X, (.6, -3.5-.12*j, z-1.7), (r*.82, -2.4, z-.5), .42, .46), cap(X, (r*.82, -2.4, z-.5), (r+.9, 1.8, z+1.0), .46, .40)), .35)
    for j in range(9): d = smin(d, cap(P, (0, 4.4+.42*j-.04*j*j, 1+2.5*j), (0, 7.6+.5*j-.07*j*j, 2.6+2.7*j), .95, .18), .6)
    return skin(P, d, 3, .5)
def b_pelvis(P): return skin(P, ell(P, (0, 0, 0), (5.6, 4.2, 4.2)), 4)
def b_uarm(P): return skin(P, sm_(.9, cap(P, (0, 0, 0), (0, 0, -21), 2.0, 1.25), ell(P, (0, -.2, -5), (1.9, 2.0, 5.5)), ell(P, (0, 0, -21), (1.7, 1.8, 1.7))), 5, .4)
def b_farm(P): return skin(P, sm_(.9, cap(P, (0, 0, 0), (0, 0, -23), 1.5, 1.05), ell(P, (0, .2, -6), (1.9, 1.9, 6)), cap(P, (0, 1, 0), (0, 5.4, 3.6), .9, .12)), 6, .4)
def b_palm(P): return skin(P, sm_(.6, rbox(P, (0, 0, -2.6), (2.6, .8, 2.6), .7), *[cap(P, (x*.4, -.3, 0), (x, -.5, -5), .5, .55) for x in (-2.1, -.7, .7, 2.1)]), 7, .25)
def b_f1(P): return skin(P, sm_(.3, cap(P, (0, 0, 0), (0, 0, -5.9), .62, .46), ell(P, (0, 0, 0), (.82, .82, .82)), ell(P, (0, 0, -5.9), (.68, .68, .68))), 8, .15)
def b_f2(P): return sm_(.25, cap(P, (0, 0, 0), (0, .15, -3.6), .54, .40), cap(P, (0, .15, -3.4), (0, -1.6, -8.0), .42, .03))
def b_thigh(P): return skin(P, sm_(1., cap(P, (0, 0, 0), (0, 0, -12.5), 2.7, 1.6), ell(P, (0, -.6, -4), (2.6, 2.6, 5))), 10, .4)
def b_shin(P): return skin(P, sm_(1., cap(P, (0, 0, 0), (0, 0, -12.2), 1.8, 1.2), ell(P, (0, .8, -4), (1.9, 2.1, 4))), 11, .4)
def b_foot(P): return skin(P, sm_(.7, rbox(P, (0, -1.6, -.6), (2.2, 3.2, 1.0), .9), *[cap(P, (x*.5, -3, -.8), (x, -9.6, -1.1), 1.0, .25) for x in (-3, 0, 3)]), 12, .3)
# ---- end
def hidemat():
    if 'hide' in MATS: return MATS['hide']
    m, t = newmat('hide'); p = t.node('ShaderNodeTexCoord').outputs['Object']; g = t.node('ShaderNodeNewGeometry'); n = t.noise(p, .22, 5, .6); c = t.ramp(n, [(.32, hx('#0b0e13')), (.46, hx('#141d24')), (.58, hx('#22323a')), (.74, hx('#47605f'))]); v = t.node('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = .9; t.set(v.inputs['Vector'], p); ln = t.noise(t.mapping(p, (.30, .30, .13)), 1, 2, .9, .3); sp = t.math('SUBTRACT', 1, t.step(t.math('ABSOLUTE', t.math('SUBTRACT', ln, .5)), .001, .007), True); r = t.step(t.noise(p, .085, 2, 0), .55, .66); c = t.mix(1., c, t.mix(t.step(g.outputs['Pointiness'], .42, .53), hx('#3c4650'), hx('#ffffff')), 'MULTIPLY')
    b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], c); t.set(b.inputs['Roughness'], t.math('ADD', .30, t.math('MULTIPLY', t.noise(p, 1.4, 3, .3), .35))); b.inputs['Emission Color'].default_value = hx('#58ffe0'); t.set(b.inputs['Emission Strength'], t.math('MULTIPLY', t.math('MULTIPLY', sp, r), 1.5)); u = t.node('ShaderNodeBump'); u.inputs['Strength'].default_value = .6; u.inputs['Distance'].default_value = .12; t.set(u.inputs['Height'], t.math('ADD', t.noise(p, 1.6, 5, .3), t.math('MULTIPLY', v.outputs['Distance'], .5))); t.l.new(u.outputs[0], b.inputs['Normal']); mo = t.node('ShaderNodeAttribute', attribute_name='mouth').outputs['Fac']; t.set(b.inputs['Base Color'], t.mix(mo, c, hx('#4a1220'))); lk = b.inputs['Emission Strength'].links[0]; o_ = lk.from_socket; t.set(b.inputs['Emission Strength'], t.math('MULTIPLY', o_, t.math('SUBTRACT', 1, mo))); finish(t, b.outputs[0]); MATS['hide'] = m; return m
class Joint:
    def __init__(s, e): s.e = e; s.p = e.location.copy()
class Guardian:
    """A. Sixty metres of cliff that was only ever sitting down."""
    H = 60.
    def __init__(s, loc=(0, 0, 0), yaw=0, dens=1.):
        s.root = g = empty('guardian', loc); g.rotation_euler = (0, 0, R(yaw)); m = stonemat(); J = s.J = {}; q = .42
        def add(n, fn, lo, hi, par, at, res=q): J[n] = seg('a_'+n, fn, lo, hi, res, m, J[par] if par else g, at); return J[n]
        add('pelvis', a_pelvis, (-13, -11, -11), (13, 11, 9), None, (0, 0, 21.5), .55); add('torso', a_torso, (-28, -14, -6), (28, 17, 37), 'pelvis', (0, 0, 2.5), .55); add('head', a_head, (-12, -11, -9), (12, 11, 15), 'torso', (0, -5.2, 29.0), .26); add('jaw', a_jaw, (-8, -10, -7), (8, 4, 4), 'head', (0, -.4, -3.0), .26)
        for sd, n in ((-1, 'l'), (1, 'r')):
            add('ua'+n, a_uarm, (-8, -8, -21), (8, 8, 7), 'torso', (sd*17.2, .4, 20.5)); add('fa'+n, a_farm, (-9, -9, -23), (9, 10, 6), 'ua'+n, (0, 0, -15.0)); add('ha'+n, a_palm, (-7, -5, -10), (7, 5, 3), 'fa'+n, (0, 0, -17.6), .3)
            for i, x in enumerate((-3.3, -1.1, 1.1, 3.3)): add(f'f{n}{i}', a_f1, (-2.4, -2.4, -6), (2.4, 2.6, 2.4), 'ha'+n, (x, -.1, -7.4+.35*abs(i-1.4)), .22); add(f'g{n}{i}', a_f2, (-2.2, -2.2, -5), (2.2, 2.4, 2.2), f'f{n}{i}', (0, 0, -3.9), .22)
            add(f'f{n}4', a_f1, (-2.4, -2.4, -6), (2.4, 2.6, 2.4), 'ha'+n, (-sd*4.4, -.8, -2.6), .22); add(f'g{n}4', a_f2, (-2.2, -2.2, -5), (2.2, 2.4, 2.2), f'f{n}4', (0, 0, -3.9), .22)
            add('th'+n, a_thigh, (-8, -8, -16), (8, 8, 8), 'pelvis', (sd*6.4, 0, -1.5)); add('sh'+n, a_shin, (-7, -7, -15), (7, 7, 6), 'th'+n, (0, -.8, -9.6)); add('fo'+n, a_foot, (-6.5, -12, -4.5), (6.5, 6, 3.5), 'sh'+n, (0, .2, -8.6), .36)
        # eyes: gold, deep in the sockets
        s.gold, t = newmat('ggold'); e = t.node('ShaderNodeEmission'); f = t.node('ShaderNodeLayerWeight'); f.inputs[0].default_value = .5; t.set(e.inputs[0], t.ramp(f.outputs['Facing'], [(.0, hx('#ffe08a')), (.22, hx('#ffb02e')), (.5, hx('#e0700c')), (.9, hx('#7a2c04'))])); s.glow = e.inputs[1]; s.glow.default_value = 1.6; o = t.node('ShaderNodeOutputMaterial'); t.l.new(e.outputs[0], o.inputs[0]); s.eyes = []
        for sd in (-1, 1): y = sphere(1.0, (sd*2.65, -3.75, .85), s.gold, 20, (1.35, .8, .72), parent=J['head']); s.eyes.append(y); l = link(bpy.data.objects.new('eyel', bpy.data.lights.new('eyel', 'POINT')), J['head']); l.location = (sd*2.7, -5.6, .6); l.data.energy = 260; l.data.color = hx('#ffb648')[:3]; l.data.shadow_soft_size = .8; s.eyes.append(l)
        # fire behind the teeth: only seen when it opens its mouth
        fm, t = newmat('gmaw'); e = t.node('ShaderNodeEmission'); q = t.node('ShaderNodeTexCoord').outputs['Object']; t.set(e.inputs[0], t.ramp(t.noise(q, .5, 3, .6), [(.35, hx('#c23c08')), (.55, hx('#ff8a1e')), (.75, hx('#ffe39a'))])); s.maw = e.inputs[1]; s.maw.default_value = 0; o = t.node('ShaderNodeOutputMaterial'); t.l.new(e.outputs[0], o.inputs[0]); sphere(1, (0, -1.4, -4.2), fm, 20, (3.3, 1.7, 2.2), parent=J['head']); ml = link(bpy.data.objects.new('mawl', bpy.data.lights.new('mawl', 'POINT')), J['head']); ml.location = (0, -5.4, -4.6); ml.data.color = hx('#ff8a2a')[:3]; ml.data.shadow_soft_size = 1.2; ml.data.energy = 0; s.mawl = ml
        # the sun in its chest
        vm, t = newmat('gvein'); e = t.node('ShaderNodeEmission'); q = t.node('ShaderNodeTexCoord').outputs['Object']; ln = t.node('ShaderNodeVectorMath', operation='LENGTH'); t.set(ln.inputs[0], q); t.set(e.inputs[0], t.ramp(t.math('DIVIDE', ln.outputs['Value'], 2.9), [(.0, hx('#fff0b8')), (.35, hx('#ffc04a')), (.75, hx('#f07a14')), (1., hx('#7a2a06'))])); o = t.node('ShaderNodeOutputMaterial'); t.l.new(e.outputs[0], o.inputs[0]); dk = lathe([(.001, 0), (1.5, -.35), (2.9, -.1)], vm, 40, J['torso']); dk.rotation_euler = (R(90), 0, 0); dk.location = (0, -8.05, 16.4); sl = link(bpy.data.objects.new('sunl', bpy.data.lights.new('sunl', 'POINT')), J['torso']); sl.location = (0, -10.5, 16.4); sl.data.color = hx('#ffa63c')[:3]; sl.data.shadow_soft_size = 2
        V_ = m.node_tree.nodes['vein'].outputs[0]; E_ = e.inputs[1]
        class Vein:
            @property
            def default_value(q_): return V_.default_value
            @default_value.setter
            def default_value(q_, x): V_.default_value = x; E_.default_value = 1.1*x+.05; sl.data.energy = 900*x
        s.vein = Vein()
        s.grow(dens); s.zero()
    def grow(s, dens):   # the forest it has been wearing
        RK = RF; r = np.random.RandomState(8)
        for part, n, mn, ks, sc in (('torso', 210, .42, [6, 7, 8, RK.FERN, RK.BLOB, RK.BLOB, 0, 2], (1.1, 2.4)), ('head', 12, .62, [RK.FERN], (.35, .7)), ('ual', 26, .30, [7, RK.FERN, RK.BLOB], (.7, 1.3)), ('uar', 26, .30, [7, RK.FERN, RK.BLOB], (.7, 1.3)), ('fal', 24, .35, [7, RK.FERN], (.6, 1.1)), ('far', 24, .35, [7, RK.FERN], (.6, 1.1)), ('shl', 10, .4, [RK.FERN], (.6, 1.)), ('shr', 10, .4, [RK.FERN], (.6, 1.)), ('fol', 14, .7, [RK.FERN], (.5, .9)), ('for', 14, .7, [RK.FERN], (.5, .9))):
            me = bpy.data.objects[s.J[part]['mesh']].data; k = len(me.vertices); co = np.empty(k*3, np.float32); no = co.copy(); me.vertices.foreach_get('co', co); me.vertices.foreach_get('normal', no); co = co.reshape(-1, 3); no = no.reshape(-1, 3); ok = no[:, 2] > mn
            if part == 'torso': ok &= (co[:, 2] > 17) & (co[:, 1] > 2.5)
            if part == 'head': ok &= (co[:, 1] > .5) & (co[:, 2] > 9)
            i = np.where(ok)[0]; p = RK.Plant(60+len(part)+n)
            for j in r.permutation(i)[:int(n*dens)]: p.put(co[j]-no[j]*.25, ks, r.uniform(*sc), tilt=.3)
            p.done(parent=s.J[part])
        vn = mat('gvine', '#4a5f26', .6, .85, scale=.5, rnd=.6); vl = mat('gvine2', '#7b9438', .6, .85, scale=.6, rnd=.6); T = []      # moss hanging from the jaw, the brow, the arms
        def hang(part, pts, L, w):      # each strand is a bundle: a twisting rope of moss with loose tufts, never a straight line
            for x, y, z in pts:
                l = L*r.uniform(.30, 1.15); a = r.uniform(0, 6.28); b = r.uniform(.10, .30); N = 9; ax = lambda k_: (x*(1-.22*k_/N*(part == 'jaw'))+b*math.sin(a+k_*1.1)*(k_/N+.2)*1.6, y+b*math.cos(a+k_*.9)*(k_/N+.2)*1.6, z-l*k_/(N-1)); T.append(tube([ax(k_) for k_ in range(N)], [w*(.55+.6*abs(math.sin(k_*1.9+a)))*(1-(k_/(N-1))**2*.93) for k_ in range(N)], vn if r.rand() < .6 else vl, 5, s.J[part]))
                for _ in range(int(l*1.1)): k_ = r.uniform(.5, N-1.6); c0 = Vector(ax(k_)); d = Vector((r.uniform(-1, 1), r.uniform(-1, .3), r.uniform(-1.6, -.4))).normalized()*r.uniform(.5, 1.0); e = d.cross(Vector((0, 1, .3))).normalized()*.20; T.append(mesh('tuft', [c0, c0+d*.5+e, c0+d, c0+d*.5-e], [(0, 1, 2, 3)], vl, parent=s.J[part]))
        for n in 'lr': hang('ua'+n, [(r.uniform(-4, 4), r.uniform(-4, 4), -8) for _ in range(9)], 8, .3); hang('fa'+n, [(r.uniform(-5, 5), r.uniform(-4, 5), -10) for _ in range(12)], 9, .32)
        hang('torso', [(sd_*r.uniform(11, 23), -6.6+r.uniform(-.4, .4), 21-r.uniform(0, 1.5)) for sd_ in (-1, 1) for _ in range(13)], 9, .26)
        done = {}
        for o in T: done.setdefault(o.parent, []).append(o)
        for q_, L in done.items(): [setattr(o, 'parent', None) for o in L]; bpy.context.view_layer.update(); j_ = join(L, 'moss'); j_.parent = q_; j_.matrix_parent_inverse = Matrix.Identity(4); j_.matrix_basis = Matrix.Identity(4)
    def zero(s): s.pose()
    def pose(s, eye=1., jaw=0., glow=1.6, vein=1., drop=0, curl=.35, **k):
        """k: joint name -> (rx, ry, rz) degrees about that joint; +rx on a hanging limb swings it forward (towards -y)."""
        D = dict(torso=(8, 0, 0), head=(-6, 0, 0), ual=(6, 9, 0), uar=(6, -9, 0), fal=(16, 0, 0), far=(16, 0, 0), hal=(4, 0, 0), har=(4, 0, 0), thl=(10, 4, 0), thr=(10, -4, 0), shl=(-16, 0, 0), shr=(-16, 0, 0), fol=(6, 0, 0), **{'for': (6, 0, 0)}); D.update(k)
        for n, e in s.J.items():
            if n in D: a = D[n]; e.rotation_euler = (R(-a[0]) if n not in ('torso', 'head', 'pelvis') else R(a[0]), R(a[1]), R(a[2]))
        for n, sd in (('l', -1), ('r', 1)):
            c = curl[n] if isinstance(curl, dict) else curl
            for i in range(4): s.J[f'f{n}{i}'].rotation_euler = (R(-c*62), R((i-1.5)*-6*(1-c)), 0); s.J[f'g{n}{i}'].rotation_euler = (R(-c*75), 0, 0)
            s.J[f'f{n}4'].rotation_euler = (R(-18-c*30), R(sd*38), 0); s.J[f'g{n}4'].rotation_euler = (R(-c*50), R(-sd*14), 0)
        s.maw.default_value = 1.5*min(1, max(0, jaw-3)/14); s.mawl.data.energy = 90*max(0, jaw-3); s.J['jaw'].rotation_euler = (R(jaw), 0, 0); s.J['pelvis'].location.z = 21.5-drop; s.glow.default_value = glow; s.vein.default_value = vein
        for i, y in enumerate(s.eyes):
            if i % 2 == 0: y.scale = (1.35, .8, .72*max(.02, eye))
            else: y.data.energy = 260*eye*glow/1.6
class Drowned:
    """B. Whatever the storm lets up from the deep: all reach, and wearing the ships it has taken."""
    H = 58.
    def __init__(s, loc=(0, 0, 0), yaw=0):
        s.root = g = empty('drowned', loc); g.rotation_euler = (0, 0, R(yaw)); m = hidemat(); J = s.J = {}
        def add(n, fn, lo, hi, par, at, res=.34): J[n] = seg('b_'+n, fn, lo, hi, res, m, J[par] if par else g, at); return J[n]
        s.hz = 26.3; add('pelvis', b_pelvis, (-8, -7, -7), (8, 7, 7), None, (0, 0, s.hz)); add('torso', b_torso, (-15, -12, -5), (15, 16, 32), 'pelvis', (0, 0, 1.6)); add('head', b_head, (-8, -10, -5), (8, 15, 10), 'torso', (0, -5.6, 27.2), .22); add('jaw', b_jaw, (-7, -11, -6), (7, 5, 3), 'head', (0, 1.6, -1.2), .2)
        for n, fn_ in (('head', lambda c: (np.abs(c[:, 0]) < 3.9)*(c[:, 1] > -6.4)*(c[:, 1] < 3)*np.clip((-.1-c[:, 2])/.4, 0, 1)*(c[:, 1] > -5.6)), ('jaw', lambda c: (np.abs(c[:, 0]) < 3.8)*(c[:, 1] > -7.2)*np.clip((c[:, 2]+3.0)/.5, 0, 1))):
            for o in [o for o in J[n].children if o.type == 'MESH']: c_ = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', c_); o.data.attributes.new('mouth', 'FLOAT', 'POINT').data.foreach_set('value', fn_(c_.reshape(-1, 3)).astype(np.float32))
        for sd, n in ((-1, 'l'), (1, 'r')):
            add('ua'+n, b_uarm, (-5, -5, -25), (5, 5, 5), 'torso', (sd*11.0, 1.2, 20.), .3); add('fa'+n, b_farm, (-4.5, -5, -26), (4.5, 7, 5.5), 'ua'+n, (0, 0, -21), .3); add('ha'+n, b_palm, (-5, -3, -7), (5, 3, 2), 'fa'+n, (0, 0, -23.2), .22)
            for i, x in enumerate((-2.1, -.7, .7, 2.1)): add(f'f{n}{i}', b_f1, (-1.8, -1.8, -7.5), (1.8, 1.8, 1.8), 'ha'+n, (x, 0, -4.9), .16); add(f'g{n}{i}', b_f2, (-1.6, -2.6, -9), (1.6, 1.8, 1.6), f'f{n}{i}', (0, 0, -5.9), .16)
            add(f'f{n}4', b_f1, (-1.8, -1.8, -7.5), (1.8, 1.8, 1.8), 'ha'+n, (-sd*2.6, -.3, -1.6), .16); add(f'g{n}4', b_f2, (-1.6, -2.6, -9), (1.6, 1.8, 1.6), f'f{n}4', (0, 0, -5.9), .16)
            add('th'+n, b_thigh, (-6, -6, -16), (6, 6, 5), 'pelvis', (sd*3.6, 0, -1.2)); add('sh'+n, b_shin, (-5, -5, -15.5), (5, 5, 4), 'th'+n, (0, 0, -12.4), .3); add('fo'+n, b_foot, (-5.5, -11, -3.5), (5.5, 4, 3), 'sh'+n, (0, 0, -12.1), .24)
        em, t = newmat('beye'); e = t.node('ShaderNodeEmission'); q = t.node('ShaderNodeTexCoord').outputs['Object']; sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], q); f = t.node('ShaderNodeLayerWeight'); f.inputs[0].default_value = .5; t.set(e.inputs[0], t.ramp(f.outputs['Facing'], [(.0, hx('#f3f6e6')), (.35, hx('#d5e8dc')), (.7, hx('#7fb3ae')), (.95, hx('#1c3d42'))])); s.glow = e.inputs[1]; s.glow.default_value = 1.; o = t.node('ShaderNodeOutputMaterial'); t.l.new(e.outputs[0], o.inputs[0]); s.eyes = []; s.lids = []; sk0 = hidemat(); pu = mat('bpup', '#04090b', .05, .2)
        for sd in (-1, 1): y = empty('eye', (sd*3.25, -3.55, 2.95), J['head']); sphere(1.05, (0, 0, 0), em, 24, (1.1, 1, .8), parent=y); l = link(bpy.data.objects.new('beyel', bpy.data.lights.new('beyel', 'POINT')), J['head']); l.location = (sd*6.0, -5.6, 3.4); l.data.energy = 160; l.data.color = hx('#c9fff0')[:3]; l.data.shadow_soft_size = .8; s.eyes += [y, l]
        r = np.random.RandomState(3); tm = mat('btooth', '#d9d6b8', .3, .35, scale=2, rnd=.2); T = []
        for par, n, up in (('head', 17, -1), ('jaw', 19, 1)):      # needles, far too long for the mouth
            for i in range(n):
                u = (i/(n-1)*2-1)*1.30; W_, D_ = (3.7, 5.6) if up < 0 else (4.2, 7.0); x = W_*math.sin(u); y = (-1.2 if up < 0 else -1.4)-D_*math.cos(u)+.3; z = .3 if up < 0 else -1.8; l = r.uniform(2.6, 4.4)*(1. if up < 0 else 1.3)*(1.25 if i % 3 == 0 else .8); ox = math.sin(u)*.35; oy = -math.cos(u)*.55; T.append((par, tube([(x, y, z), (x+ox*.9, y+oy*.9, z+up*l*.45), (x+ox*.7, y+oy*.5, z+up*l*.8), (x+ox*.2, y, z+up*l)], [.34, .19, .09, .01], tm, 6)))
        for par in ('head', 'jaw'): o = join([q for p_, q in T if p_ == par], 'teeth'); o.parent = J[par]
        # fins: thin webs between spines, light comes through them
        wm, t = newmat('bfin'); q = t.node('ShaderNodeTexCoord').outputs['Object']; c = t.ramp(t.noise(q, .5, 4, .4), [(.35, hx('#17424a')), (.65, hx('#3f8f80'))]); d1 = t.node('ShaderNodeBsdfDiffuse'); t.set(d1.inputs[0], c); d2 = t.node('ShaderNodeBsdfTranslucent'); t.set(d2.inputs[0], t.mix(.5, c, hx('#8fe3bc'))); mx = t.node('ShaderNodeMixShader'); mx.inputs[0].default_value = .5; t.l.new(d1.outputs[0], mx.inputs[1]); t.l.new(d2.outputs[0], mx.inputs[2]); finish(t, mx.outputs[0]); sk = hidemat()
        def fin(par, root, tips): 
            k = 5; V = []; F = []
            for i in range(len(root)):
                a, b = Vector(root[i]), Vector(tips[i]); tube([a, a.lerp(b, .5)+Vector((0, .15, .1)), b], [.24, .15, .04], sk, 5, J[par])
                for j in range(k): V.append(a.lerp(b, j/(k-1)*.94))
                if i < len(root)-1:
                    a2, b2 = Vector(root[i+1]), Vector(tips[i+1])
                    for j in range(k): p_ = a.lerp(b, j/(k-1)*.94).lerp(a2.lerp(b2, j/(k-1)*.94), .5); p_ -= (b-a).normalized()*(j/(k-1))**2*(b-a).length*.22; V.append(p_)
            n = len(V)//k; F = [(i*k+j, (i+1)*k+j, (i+1)*k+j+1, i*k+j+1) for i in range(n-1) for j in range(k-1)]; mesh('fin', V, F, wm, smooth=True, parent=J[par])
        fin('torso', [(0, 5.4+.55*j-.11*j*j, 2.5+2.7*j) for j in range(9)], [(r.uniform(-.4, .4), 10.0+1.2*j-.17*j*j, 5.5+3.3*j) for j in range(9)]); fin('head', [(0, -1+2.4*j, 6.6+.25*j) for j in range(6)], [(0, 2.5+3.1*j, 11.5+.8*j-.25*j*j) for j in range(6)])
        for sd, n in ((-1, 'l'), (1, 'r')): fin('fa'+n, [(0, 1.0, -1.5-3.0*j) for j in range(7)], [(sd*r.uniform(-.5, 1.), 8.4-.95*j+r.uniform(-.8, .8), 1.0-3.2*j) for j in range(7)]); fin('ua'+n, [(0, 1.2, -4-3.0*j) for j in range(5)], [(sd*.4, 5.0+.7*j+r.uniform(-.6, .6), -6-2.6*j) for j in range(5)]); fin('head', [(sd*4.4, 4.6, 3.6-1.6*j) for j in range(4)], [(sd*(8.4-.6*j), 12.5-1.2*j, 6.4-3.4*j) for j in range(4)]); fin('sh'+n, [(0, 1.8, -1-2.4*j) for j in range(4)], [(0, 5.2-.7*j, .8-2.4*j) for j in range(4)])
        # the wreck across its shoulders: a mast, a yard, what is left of a sail, and rope
        wd = mat('bwreck', '#5a4632', .5, .8, scale=1.4, rnd=.4); cl, t = newmat('bsail'); q = t.node('ShaderNodeTexCoord').outputs['Object']; n1 = t.noise(q, .5, 5, .5); c = t.ramp(n1, [(.35, hx('#4f553f')), (.6, hx('#9a9672'))]); d1 = t.node('ShaderNodeBsdfDiffuse'); t.set(d1.inputs[0], c); d2 = t.node('ShaderNodeBsdfTranslucent'); t.set(d2.inputs[0], c); mx = t.node('ShaderNodeMixShader'); mx.inputs[0].default_value = .4; t.l.new(d1.outputs[0], mx.inputs[1]); t.l.new(d2.outputs[0], mx.inputs[2]); tr = t.node('ShaderNodeBsdfTransparent'); mh = t.node('ShaderNodeMixShader'); t.set(mh.inputs[0], t.step(t.noise(q, .32, 4, .7), .36, .39)); t.l.new(tr.outputs[0], mh.inputs[1]); t.l.new(mx.outputs[0], mh.inputs[2]); finish(t, mh.outputs[0])
        tube([(-4.5, 9.5, 9), (6.6, 5.5, 27), (10.5, 4.6, 36.5)], [.75, .62, .30], wd, 9, J['torso']); tube([(-3.5, 6.2, 28.5), (15.5, 5.2, 27.2)], [.40, .32], wd, 7, J['torso']); nx, nz = 16, 14; V = []; V = [(-2.6+17.0*i/(nx-1), 5.8+.9*math.sin(i*.9+j*.35)+.11*j, 27.9-1.1*i/(nx-1)-13.5*(j/(nz-1))*(.62+.38*abs(math.sin(i*1.7+1)))) for j in range(nz) for i in range(nx)]; mesh('rag', V, [(j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i) for j in range(nz-1) for i in range(nx-1)], cl, smooth=True, parent=J['torso'])
        # kelp
        kp = mat('kelp', '#1d2a22', .55, .35, scale=.8, rnd=.5); K = []
        def hang(part, pts, L, w):
            for x, y, z in pts:
                l = L*r.uniform(.35, 1.2); a = r.uniform(0, 6.28); N = 8; W = [(x+.5*math.sin(a+k_*.9)*k_/N, y+.5*math.cos(a+k_*.8)*k_/N, z-l*k_/(N-1)) for k_ in range(N)]; V = []
                for k_, q_ in enumerate(W): h_ = w*(1-.8*(k_/(N-1))**2)*(1+.25*math.sin(k_*2+a)); V += [(q_[0]-h_*math.cos(a+k_*.4), q_[1]-h_*math.sin(a+k_*.4), q_[2]), (q_[0]+h_*math.cos(a+k_*.4), q_[1]+h_*math.sin(a+k_*.4), q_[2])]
                o = mesh('kelp', V, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(N-1)], kp, smooth=True); K.append((part, o))
        hang('torso', [(sg_*r.uniform(3, 12), r.uniform(.5, 5), r.uniform(20, 22)) for sg_ in (-1, 1) for _ in range(44)], 25, .40); hang('head', [(r.uniform(-4.2, 4.2), r.uniform(3, 9), r.uniform(1, 5)) for _ in range(70)], 24, .30); [hang('fa'+n, [(r.uniform(-1.8, 1.8), r.uniform(-1.5, 1.5), r.uniform(-12, -2)) for _ in range(12)], 8, .32) for n in 'lr']; [hang('ua'+n, [(r.uniform(-2, 2), r.uniform(-2, 2), r.uniform(-12, 0)) for _ in range(10)], 8, .34) for n in 'lr']; hang('jaw', [(2.5*math.sin(u), -8.6+3*(1-math.cos(u)), -2.2) for u in np.linspace(-1.2, 1.2, 12)], 6, .22); hang('pelvis', [(5*math.sin(u), -3.6*math.cos(u), 0) for u in np.linspace(0, 6.2, 26)], 12, .5)
        for par in {p_ for p_, _ in K}: o = join([q for p_, q in K if p_ == par], 'kelp'); o.parent = J[par]
        s.pose()
    def pose(s, eye=1., jaw=6., glow=1., drop=0, curl=.25, **k):
        D = dict(torso=(26, 0, 0), head=(-24, 0, 0), ual=(34, 14, 0), uar=(34, -14, 0), fal=(38, 0, 0), far=(38, 0, 0), hal=(-14, 0, 0), har=(-14, 0, 0), thl=(24, 7, 0), thr=(24, -7, 0), shl=(-44, 0, 0), shr=(-44, 0, 0), fol=(20, 0, 0), **{'for': (20, 0, 0)}); D.update(k)
        for n, e in s.J.items():
            if n in D: a = D[n]; e.rotation_euler = (R(-a[0]) if n not in ('torso', 'head', 'pelvis') else R(a[0]), R(a[1]), R(a[2]))
        for n, sd in (('l', -1), ('r', 1)):
            c = curl[n] if isinstance(curl, dict) else curl
            for i in range(4): s.J[f'f{n}{i}'].rotation_euler = (R(-c*60), R((i-1.5)*-9*(1-c*.6)), 0); s.J[f'g{n}{i}'].rotation_euler = (R(-c*80), 0, 0)
            s.J[f'f{n}4'].rotation_euler = (R(-15-c*30), R(sd*44), 0); s.J[f'g{n}4'].rotation_euler = (R(-c*50), R(-sd*16), 0)
        s.J['jaw'].rotation_euler = (R(jaw), 0, 0); s.J['pelvis'].location.z = s.hz-drop; s.glow.default_value = glow
        for i, y in enumerate(s.eyes):
            if i % 2 == 0: y.scale = (1, 1, max(.02, eye))
            else: y.data.energy = 160*eye*glow
