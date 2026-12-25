"""How sixty metres moves. Poses are blended joint by joint, the far ends arrive late, legs carry the hips, and everything they touch answers: water, sand, stone, camera."""
from isl.giants import *; from isl.storm import Droplets; from isl.act import sm
LAG = dict(head=.10, fal=.07, far=.07, hal=.16, har=.16)
def merged(t, base, K):
    """K = [(start, seconds, {joint or scalar: value}), ...]. Moves may overlap; heavy ends trail."""
    P = dict(base)
    for a, d, D in K:
        for n, w in D.items():
            k = sm(t-LAG.get(n, 0)*d, a, d)
            if k <= 0: continue
            v = P.get(n, (0, 0, 0) if not isinstance(w, (int, float)) else 0.); P[n] = v+(w-v)*k if isinstance(w, (int, float)) else tuple(p+(q-p)*k for p, q in zip(v, w))
    return P
def Rot(rx, ry): cx, sx, cy, sy = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry); return np.array([[cy, sy*sx, sy*cx], [0, cx, -sx], [-sy, cy*sx, cy*cx]])
def reach(g, n, T, w, L2, poles=(-60, 60)):
    """Turn shoulder and elbow so the palm lands on world point T; w blends from the free pose."""
    if w <= 0: return
    u, f = g.J['ua'+n], g.J['fa'+n]; q = np.array(g.J['torso'].matrix_world.inverted()@Vector(T))-np.array(u.location); o1 = np.array(f.location); o2 = np.array([0, 0, -L2]); v0 = np.array([u.rotation_euler[0], u.rotation_euler[1], f.rotation_euler[0]]); v = v0.copy(); fk = lambda v: Rot(v[0], v[1])@(o1+Rot(v[2], 0)@o2)
    for _ in range(40):
        e = q-fk(v); Jc = np.stack([(fk(v+d)-fk(v-d))/2e-3 for d in np.eye(3)*1e-3], 1); dv = Jc.T@np.linalg.solve(Jc@Jc.T+4*np.eye(3), e)+.02*(np.array([v0[0], v0[1], v[2]])-v); v = v+np.clip(dv, -.25, .25); v[2] = min(-.12, max(-2.3, v[2])); v[1] = min(1.4, max(-1.4, v[1]))
    v = v0+(v-v0)*w; u.rotation_euler[0], u.rotation_euler[1], f.rotation_euler[0] = v; return float(np.linalg.norm(q-fk(v)))
class Mover:
    """Drives a giant: hips drop as the knees bend, breath never stops. `squat` = degrees of thigh; `step` = (phase in steps, stride degrees)."""
    def __init__(s, g, base, K, L=(9.6, 10.6), breath=1.): s.g = g; s.b = base; s.K = K; s.L = L; s.br = breath
    def at(s, t):
        P = merged(t, s.b, s.K); q = P.pop('squat', 10); ph = P.pop('step', 0); st = P.pop('stride', 0); sh = P.pop('shake', 0); b = math.sin(t*1.45)*s.br; L1, L2 = s.L; D = []
        for n, o in (('l', 0), ('r', math.pi)):
            w = math.pi*ph+o; a = q+st*math.sin(w); lift = max(0, math.cos(w))*st*.9; k = math.degrees(math.asin(max(-1, min(1, L1/L2*math.sin(R(q)))))); kn = -(q+k)-lift; P['th'+n] = (a+lift*.5, 5 if n == 'l' else -5, 0); P['sh'+n] = (kn, 0, 0); P['fo'+n if n == 'l' else 'for'] = (-(a+lift*.5+kn), 0, 0); D.append(L1+L2-L1*math.cos(R(q))-L2*math.cos(R(k)))
        tz = lambda v, a, c: (v[0]+a, v[1]+c, v[2]); tr = sh*math.sin(t*31); P['torso'] = tz(P['torso'], -1.4*b+tr*.5, st*.18*math.sin(math.pi*ph)); P['head'] = tz(P['head'], 1.2*b-tr*.4, -st*.12*math.sin(math.pi*ph))
        for n, sg in (('ual', 1), ('uar', -1)): P[n] = tz(P[n], 1.2*b+tr-sg*st*.55*math.sin(math.pi*ph), sg*1.2*b)
        s.g.pose(drop=D[0]+P.pop('drop', 0)-.25*st*.1*abs(math.cos(math.pi*ph)), **P); return P
class Splash:
    """Water thrown by something enormous. ev = [(time, x, y, half width, up speed, count)]"""
    def __init__(s, ev, seed=1, col='#eef8f8'):
        r = np.random.RandomState(seed); s.S = []
        for i, (t0, x, y, w, up, n) in enumerate(ev):
            a = r.uniform(0, 6.283, n); q = np.sqrt(r.rand(n)); o = r.uniform(.15, .75, n); v = up*r.uniform(.25, 1., n)*(1.1-.5*q); P = np.stack([x+w*q*np.cos(a), y+w*q*np.sin(a)*.8, 0*q-.5], 1); V = np.stack([np.cos(a)*v*o*.75, np.sin(a)*v*o*.75, v], 1); s.S.append((t0, P, V, .05+.42*r.rand(n)**5*(up/20), r.rand(n)*.25, Droplets(n, col, .30, seed+i)))
    def at(s, t):
        for t0, P, V, rr, dl, d in s.S: q = np.clip(t-t0-dl, 0, 30)[:, None]; Q = P+V*q+np.array([0, 0, -4.905])*q*q; on = (t > t0+dl) & (Q[:, 2] > -.6); d.set(np.where(on[:, None], Q, -900.), np.where(on, rr*np.clip(q[:, 0]*5, 0, 1), 0), V+np.array([0, 0, -9.81])*q, .11, 5.)
def wake(giants, rings=()):
    """Sea function: white water round the legs, and rings running out from every blow. giants = f(t) -> [(x, y, strength)]"""
    st = [0.]
    def g(X, Y, Z, foam):
        t = st[0]
        for x, y, k in giants(t): d = np.hypot(X-x, Y-y); Z = Z+1.1*k*np.exp(-((d-11)/5)**2); foam = np.maximum(foam, k*np.exp(-(np.maximum(0, d-10)/5)**2)*(.52+.45*np.sin(X*.9+t)*np.sin(Y*.8-t)))
        for t0, x, y, h in rings:
            u = t-t0
            if u > 0: d = np.hypot(X-x, Y-y); f = 8+13*u; e = np.exp(-((d-f)/(4+1.3*u))**2)*h/(1+.35*u); Z = Z+e; foam = np.maximum(foam, np.clip(e*.75, 0, .6)*(.55+.45*np.sin(X*.7+Y*.5+u)))
        return Z, foam
    return st, g
def quake(t, hits):
    """Camera shake: hits = [(time, metres)]. Low, heavy, dies in about a second."""
    x = z = 0.
    for i, (a, k) in enumerate(hits):
        u = t-a
        if u > 0: e = k*math.exp(-u*3.4); x += e*math.sin(u*27+i); z += e*math.sin(u*34+i*2+1.2)
    return Vector((x, x*.4, z))
class Shed:
    """Stone and earth coming off as it stands. pts = f(n, rs) local points on the torso, times from the body's own motion."""
    def __init__(s, mv, part, t0, t1, n, box_, col='#6d5444', big=.9, seed=2, floor=1.5):
        r = np.random.RandomState(seed); s.t = np.sort(r.uniform(t0, t1, n)); s.P = np.zeros((n, 3)); s.V = np.zeros((n, 3)); B = np.array(box_); s.fl = floor; T = np.linspace(t0, t1, 24); M = []
        for q in T: mv.at(q); bpy.context.view_layer.update(); M.append(np.array(mv.g.J[part].matrix_world))
        for i in range(n): k = min(22, int((s.t[i]-t0)/(t1-t0)*23)); l = np.append(B[0]+(B[1]-B[0])*r.rand(3), 1); p0, p1 = (M[k]@l)[:3], (M[k+1]@l)[:3]; s.P[i] = p0; s.V[i] = (p1-p0)/(T[1]-T[0])*.6+r.normal(0, 1.2, 3)
        s.r = .12+big*r.rand(n)**4; s.d = Droplets(n, col, .0, seed); s.d.o.visible_shadow = True
    def at(s, t): q = np.clip(t-s.t, 0, 30)[:, None]; Q = s.P+s.V*q+np.array([0, 0, -4.905])*q*q; on = (q[:, 0] > 0) & (Q[:, 2] > s.fl); s.d.set(np.where(on[:, None], Q, -900.), np.where(on, s.r, 0))
