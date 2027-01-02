"""Character performance: every limb is a track of keyed targets, solved with IK per frame, so feet stay planted and hands stay on things."""
import math, bpy, numpy as np
from mathutils import Vector, Matrix, Quaternion
from lib.act import Actor
from lib import anim as an
def ss(x): x = min(1, max(0, x)); return x*x*(3-2*x)
def lerp(a, b, k): return a+(b-a)*k
def H(p, pt, bk, el, c=14, w=0, sw=0, thumb=None): return dict(p=p, pt=pt, bk=bk, el=el, c=c, w=w, sw=sw)
# hand shapes for the LEFT hand in body space (+X = own left, -Y = forward); mirrored for the right
REST = H((.265, -.07, .875), (.02, -.22, -1), (1, -.15, 0), (.35, 1, 0), 22, sw=1)
OUT = H((.66, -.05, 1.33), (1, -.05, .02), (0, .1, 1), (.1, .8, -.7), 8)
HALF = H((.50, -.18, 1.08), (.8, -.5, -.3), (.3, 0, 1), (.3, 1, -.4), 12)
UP = H((.38, -.10, 1.755), (.22, -.08, 1), (.1, 1, 0), (1, .3, -.1), 6)
HEAD = H((.20, -.10, 1.62), (-.85, .25, .30), (.25, -.2, 1), (1, -.25, .1), 18)
PUSH = H((.25, -.13, 1.80), (.25, .35, .75), (0, -.95, .3), (1, -.1, 0), 24)
HIPS = H((.235, -.05, .985), (-.55, -.55, -.45), (.5, -.8, .2), (1, .55, 0), 26)
GROPE = H((.20, -.50, 1.22), (-.05, -1, .22), (0, .2, 1), (.6, .4, -1), 6)
PALM = H((.34, -.34, 1.12), (.25, -1, .05), (.1, 0, -1), (.5, .6, -1), 12)
FOLD_L = H((-.085, -.265, 1.115), (-1, .12, .06), (-.05, -1, .25), (1, -.3, -.9), 22)
FOLD_R = H((-.085, -.215, 1.06), (-1, .10, .02), (0, -1, .1), (1, -.2, -.9), 30)
THUMBS = H((.24, -.36, 1.12), (-.1, -1, .25), (1, 0, .1), (.5, .4, -1), 72)
def V(a): return Vector(a)
class Perf:
    def __init__(s, name, scale=1., seed=0):
        s.A = Actor(name); s.P = s.A.P; s.sc = scale; s.seed = seed; s.T = {}; s.feet = {'L': [], 'R': []}; s.rig = s.A.rig; s.vis = []; r = s.P.rest; s.hipz = r['upperleg01.L'].to_translation().z; a = r['foot.L'].to_translation(); s.ank = (a.y, a.z); s.ball = r['toe2-1.L'].to_translation().y; s.leg = (r['lowerleg01.L'].to_translation()-r['upperleg01.L'].to_translation()).length+(a-r['lowerleg01.L'].to_translation()).length; s.hs = r['upperarm01.L'].to_translation().z/1.34; s.attach = None
    def k(s, track, *kv):
        for t, v in kv: s.T.setdefault(track, []).append((t, v))
        s.T[track].sort(key=lambda q: q[0]); return s
    def hands(s, t, L, R=None): s.k('HL', (t, L)); s.k('HR', (t, R or L))
    def find(s, track, t):
        K = s.T.get(track)
        if not K: return None
        if t <= K[0][0]: return K[0][1], K[0][1], 0
        for (a, x), (b, y) in zip(K, K[1:]):
            if a <= t < b: return x, y, (t-a)/(b-a)
        return K[-1][1], K[-1][1], 0
    def num(s, track, t, d=0., lin=False):
        q = s.find(track, t)
        if q is None: return d
        x, y, k = q; k = k if lin else ss(k)
        return tuple(lerp(a, b, k) for a, b in zip(x, y)) if isinstance(x, (tuple, list)) else lerp(x, y, k)
    # ---- feet
    def plant(s, S, t0, t1, p, yaw, pitch=0, lift=.07): s.feet[S].append((t0, t1, V(p), yaw, pitch, lift)); s.feet[S].sort(key=lambda q: q[1])
    def stance(s, t, p, rz, w=.10, dt=.18, stag=0., yaw=12, lift=.05, pitch=0, order='LR'):
        """put both feet down around point p, one after the other"""
        a = math.radians(rz); R = Matrix.Rotation(a, 3, 'Z')
        for i, S in enumerate(order): sg = 1 if S == 'L' else -1; q = V(p)+R@V((sg*w, -stag*sg, 0)); s.plant(S, t+i*dt*.8, t+i*dt*.8+dt, q, rz+sg*yaw, pitch, lift)
    def foot(s, S, t):
        F = s.feet[S]; cur = F[0]; prev = None
        for a, b in zip(F, F[1:]):
            if t >= b[0]: cur, prev = b, a
        if prev is None or t >= cur[1]: return cur[2].copy(), cur[3], cur[4], 0
        u = (t-cur[0])/max(1e-6, cur[1]-cur[0]); e = ss(u); p = prev[2].lerp(cur[2], e); p.z += cur[5]*math.sin(math.pi*u); d = (cur[2]-prev[2]); d.z = 0; roll = (26*math.sin(math.pi*min(1, u*1.6)) if u < .62 else -12*math.sin(math.pi*(u-.62)/.38)) if d.length > .18 else 8*math.sin(math.pi*u); yaw = prev[3]+((cur[3]-prev[3]+180) % 360-180)*e
        return p, yaw, lerp(prev[4], cur[4], e)+roll, u
    def walk(s, t0, t1, pts, n, rz0=None, rz1=None, w=.055, lift=.06, turn=.25, first='L', acc=.22):
        """planted steps along a polyline; body speed eases in and out"""
        P = [V(p) for p in pts]; D = [0]
        for a, b in zip(P, P[1:]): D.append(D[-1]+(b-a).length)
        def along(d):
            d = min(max(d, 0), D[-1])
            for i in range(len(P)-1):
                if d <= D[i+1]: return P[i].lerp(P[i+1], (d-D[i])/max(1e-6, D[i+1]-D[i]))
            return P[-1].copy()
        def prog(t):
            u = min(1, max(0, (t-t0)/(t1-t0))); v = 1/(1-acc); return v*u*u/(2*acc) if u < acc else 1-v*(1-u)**2/(2*acc) if u > 1-acc else v*(u-acc/2)
        def head(d):
            q = along(d+.25)-along(d-.25); return math.degrees(math.atan2(q.x, -q.y))
        m = int((t1-t0)*30)+1; last = None
        for i in range(m+1):
            t = t0+(t1-t0)*i/m; u = (t-t0)/(t1-t0); d = prog(t)*D[-1]; h = head(d); r = h
            if rz0 is not None: r = r0w(rz0, r, ss(u/turn))
            if rz1 is not None: r = r0w(r, rz1, ss((u-1+turn)/turn))
            if last is not None: r = last+((r-last+180) % 360-180)
            last = r; s.k('loc', (t, tuple(along(d)))); s.k('rz', (t, r))
        dt = (t1-t0)/(n+.35); S = first
        for i in range(n+1):
            a = t0+i*dt-(.12*dt if i else 0); b = a+dt*(.92 if i < n else .8); tm = b+.5*dt; end = i >= n-1; d = D[-1] if end else prog(tm)*D[-1]; q = along(d); yaw = (rz1 if rz1 is not None and end else head(d)); ar = math.radians(yaw); sg = 1 if S == 'L' else -1; s.plant(S, a, b, q+V((math.cos(ar), math.sin(ar), 0))*sg*w, yaw+sg*6, 0, lift); S = 'R' if S == 'L' else 'L'
    # ---- solve one frame
    def solve(s, t):
        A, P = s.A, s.P; loc = V(s.num('loc', t, lin=True)); rz = s.num('rz', t, lin=True); M = Matrix.Translation(loc)@Matrix.Rotation(math.radians(rz), 4, 'Z')
        if s.attach:
            X = s.attach(t)
            if X is not None: M = X
        A.T = M@Matrix.Scale(s.sc, 4); A.I = A.T.inverted(); I = A.I; P.reset(); s.cur = M
        hip = V(s.num('hip', t, (0, 0, 0))); pel = s.num('pel', t, (0, 0, 0)); lean, side, tw = s.num('lean', t, 2.), s.num('side', t, 0.), s.num('twist', t, 0.); wob = s.num('wob', t, 0.)
        side += wob*(5*math.sin(t*5.3+s.seed)+3*math.sin(t*8.9)); lean += wob*3*math.sin(t*4.1+1); breath = math.sin(t*1.9+s.seed)
        F = {S: s.foot(S, t) for S in 'LR'}; tgt = {}
        for S in 'LR':
            p, yaw, pitch, _ = F[S]; y = math.radians(yaw-rz) if not s.attach or s.attach(t) is None else 0; R = Matrix.Rotation(y, 3, 'Z')@Matrix.Rotation(math.radians(pitch), 3, 'X'); a0 = V((0, s.ank[0], s.ank[1])); piv = V((0, s.ball, .015)) if pitch > 0 else V((0, s.ank[0]+.05, 0)); Ry = Matrix.Rotation(y, 3, 'Z'); q = I@p if s.attach is None or s.attach(t) is None else p; tgt[S] = (q+Ry@(piv+Matrix.Rotation(math.radians(pitch), 3, 'X')@(a0-piv)), y, pitch)
        # pelvis may not rise above what the planted legs can reach
        lim = 9.
        for S in 'LR': sg = 1 if S == 'L' else -1; q = tgt[S][0]; d2 = (q.x-sg*.10-hip.x)**2+(q.y-hip.y)**2; L = s.leg*.992; lim = min(lim, q.z+math.sqrt(max(.01, L*L-d2))-s.hipz)
        hip.z = min(hip.z-.006, lim) if s.num('free', t, 0.) < .5 else hip.z
        P.move('root', hip); P.rot('root', x=pel[0], y=pel[1], z=pel[2])
        for n, w in (('spine05', .14), ('spine04', .24), ('spine03', .24), ('spine02', .22), ('spine01', .16)): P.rot(n, x=lean*w+.5*breath*w, y=side*w, z=tw*w)
        for S in 'LR':
            sg = 1 if S == 'L' else -1; q, y, pitch = tgt[S]; kn = s.num('knee', t, .12); pole = Matrix.Rotation(y*.7, 3, 'Z')@V((sg*kn, -1, .15)); P.ik('upperleg01.'+S, 'lowerleg01.'+S, 'foot.'+S, q, pole); P.orient('foot.'+S, (Matrix.Rotation(y, 3, 'Z')@Matrix.Rotation(math.radians(pitch), 3, 'X')).to_quaternion())
            if pitch > 4:
                for k in range(1, 6): P.rot(f'toe{k}-1.{S}', x=-min(pitch, 36)*.8)
        C = P.M('spine01')@P.rest['spine01'].inverted(); R3 = C.to_3x3(); T3 = A.T.to_3x3().normalized()
        for S in 'LR':
            sg = 1 if S == 'L' else -1; x, y_, k = s.find('H'+S, t) or (REST, REST, 0); k = ss(k)
            def res(h):
                f = h(t) if callable(h) else h; m = lambda v: V((v[0]*sg, v[1], v[2]))
                if f['w']: return V(f['p']), V(f['pt']).normalized(), V(f['bk']).normalized(), T3@m(f['el']), f['c']
                p = m(f['p'])*s.hs; p = V((p.x, p.y, p.z))
                if f['sw']: O = 'R' if S == 'L' else 'L'; p.y += max(-.28, min(.28, .55*(tgt[O][0].y-s.ank[0])))*f['sw']; p.z += .25*abs(p.y+.05)
                return A.T@(C@p), T3@(R3@m(f['pt'])).normalized(), T3@(R3@m(f['bk'])).normalized(), T3@m(f['el']), f['c']
            a, b = res(x), res(y_); m = [u.lerp(v, k) for u, v in zip(a[:4], b[:4])]; P.rot('clavicle.'+S, y=-sg*max(0, min(1, ((I@m[0]).z/s.hs-1.35)/.4))*16)
            d = m[1] if m[1].length > .05 else a[1]; A.hand(S, m[0], d, m[2] if m[2].length > .05 else a[2], lerp(a[4], b[4], k), elbow=m[3])
        lk = s.find('look', t); g = None
        if lk:
            f = lambda v: A.T@V((0, -4, 1.5+v)) if isinstance(v, (int, float)) else V(v); g = f(lk[0]).lerp(f(lk[1]), ss(lk[2])); hd = s.num('hd', t, .75); A.look(g, head=hd, roll=s.num('tilt', t, 0.))
        e = s.find('ex', t) or ({'soft': 1}, {'soft': 1}, 0); k = ss(e[2]); E = {}
        for n, w in e[0].items(): E[n] = E.get(n, 0)+w*(1-k)
        for n, w in e[1].items(): E[n] = E.get(n, 0)+w*k
        ph = (t*.37+s.seed*.31) % 1; b = max(0, 1-abs(ph-.5)/.022); ph2 = (t*.23+.4+s.seed*.17) % 1; b = max(b, 1-abs(ph2-.5)/.014, s.num('shut', t, 0.)); talk = s.num('open', t, 0.); A.mix(E, {}, blink=min(1, max(0, b)), extra={'mouth-open': talk} if talk else None); return M
def r0w(a, b, k): return a+((b-a+180) % 360-180)*k
