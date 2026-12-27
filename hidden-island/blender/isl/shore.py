"""Everything between the ship and the trees: the longboat and its oarsmen, sand that remembers a foot, and walking on ground that is not flat."""
from isl.island import *
from isl.storm import Droplets
from isl.company import Mate, osc
from isl.act import sm, act
from lib.stage import ease
C_ = C
def shelf(h):   # smooth height of the beach at any points, vectorised
    from scipy.interpolate import LinearNDInterpolator
    i = np.where((h.a > R(176)) & (h.a < R(222)))[0]; X, Y, Z = [q[:14][:, i].ravel() for q in (h.X, h.Y, h.H)]; f = LinearNDInterpolator(np.stack([X, Y], 1), Z); return lambda x, y: f(np.asarray(x, float), np.asarray(y, float))
class Shore:
    """Local frame on the sand: a metres inland, b metres along the beach, from the point where the boat comes in."""
    def __init__(s, h, deg=193.2):
        s.h = h; s.e = Vector((*bp(deg, .10), 0)); q = Vector((*bp(deg, .5), 0)); s.u = (q-s.e).normalized(); s.v = Vector((-s.u.y, s.u.x, 0)); s.z = shelf(h); s.P = []
    def w(s, a, b, z=0.): p = s.e+s.u*a+s.v*b; return Vector((p.x, p.y, z))
    def g(s, a, b): p = s.w(a, b); return float(s.z(p.x, p.y))+s.soft(a, b)
    def soft(s, a, b): return .065+.035*np.sin(a*.9+1.3*np.sin(b*.5))*np.sin(b*.7+1)+.02*np.sin(a*2.1+b*1.3)
    def yaw(s, da, db): d = s.u*da+s.v*db; return math.degrees(math.atan2(d.x, -d.y))      # character yaw for walking in (da, db)
SHOE = [(0, .038, .050, .056, 1.), (0, -.050, .043, .048, 1.), (0, -.006, .036, .050, .85)]
BARE = [(.004, .062, .050, .046, 1.), (.022, -.005, .022, .070, .60), (.002, -.100, .038, .044, 1.05)]+[(x, y, r, r*1.12, 1.) for x, y, r in ((-.034, .142, .0205), (.000, .150, .0140), (.026, .141, .0125), (.047, .125, .0115), (.063, .104, .0105))]
class Sand:
    """A fine sheet of sand over the shelf. Prints are pressed in at the moment a foot lands, with a raised rim."""
    def __init__(s, sh, a0, a1, b0, b1, step=.06, lift=.05, hole=None, fine=None):
        s.sh = sh; a = np.arange(a0, a1+1e-6, step); b = np.arange(b0, b1+1e-6, step)
        if fine: f0, f1, f2, f3, fs = fine; cut = lambda x, lo, hi: np.concatenate([x[x < lo-step*.5], np.arange(lo, hi, fs), x[x > hi+step*.3]]); a = cut(a, f0, f1); b = cut(b, f2, f3)      # one sheet, close-meshed where the prints are: no edge to see
        A, B = np.meshgrid(a, b, indexing='ij'); s.A, s.B = A, B; na, nb = A.shape; X = sh.e.x+sh.u.x*A+sh.v.x*B; Y = sh.e.y+sh.u.y*A+sh.v.y*B
        Z = sh.z(X, Y); Z = np.where(np.isnan(Z), -3, Z); rs = np.random.RandomState(4); n1 = nfbm(A*1., B*1., 1/1.1, 5, 4); n2 = nfbm(A*1., B*1., 1/.28, 9, 3); dry = np.clip((Z-.25)/.5, 0, 1); ed = np.minimum(np.minimum(A-a0, a1-A), np.minimum(B-b0, b1-B)); m = min(1.2, (a1-a0)*.12); k = np.clip(ed/m, 0, 1); k = k*k*(3-2*k)
        s.Z = Z+sh.soft(A, B)*1+(.035*n1+.012*n2)*(.25+.75*dry)+lift*k-(1-k)*.18
        if hole: h0, h1, h2, h3 = hole; q = np.minimum(np.minimum(A-h0, h1-A), np.minimum(B-h2, h3-B)); s.Z -= .09*np.clip(q/.25, 0, 1)
        i, j = np.meshgrid(np.arange(na-1), np.arange(nb-1), indexing='ij'); q = (i*nb+j).ravel(); F = np.stack([q, q+nb, q+nb+1, q+1], 1); s.XY = np.stack([X.ravel(), Y.ravel()], 1); V = np.concatenate([s.XY, s.Z.reshape(-1, 1)], 1); s.o = mesh('sandsheet', V, F, sandmat(), smooth=True); s.lift = lift; s.pr = []; s.n = -1
        nz = (Matrix.Identity(3)@Vector((0, 0, 1))); s.o.data.update()
        if s.o.data.polygons[len(F)//2].normal.z < 0: s.o.data.flip_normals()
    def prints(s, P): s.pr = sorted(P, key=lambda p: p[0]); s.n = -1      # (time, a, b, heading da, db, side, size, depth, kind)
    def at(s, t):
        n = sum(p[0] <= t for p in s.pr)
        if n == s.n: return
        s.n = n; Z = s.Z.copy()
        for t0, a, b, da, db, sd, k, dp, kind in s.pr[:n]:
            L = math.hypot(da, db); da /= L; db /= L; q = np.where((np.abs(s.A-a) < .30*k+.1) & (np.abs(s.B-b) < .30*k+.1)); x = s.A[q]-a; y = s.B[q]-b; f = x*da+y*db; l = (x*db-y*da)*sd; W = np.zeros_like(f); rim = np.zeros_like(f)
            m = np.full_like(f, 9.); W = np.zeros_like(f)
            for cx, cy, rx, ry, w in kind: d = (np.hypot((l-cx*k)/(rx*k), (f-cy*k)/(ry*k))-1)*min(rx, ry)*k; m = np.minimum(m, d); e = np.clip((.006*k-d)/(.017*k), 0, 1); W = np.maximum(W, w*e*e*(3-2*e))
            if kind is SHOE: W = W*(1-.38*(np.sin(f*2*math.pi/(.062*k)) > .1)*np.clip(-m/(.012*k), 0, 1))      # the tread of a sea boot
            rim = np.exp(-((m-.016*k)/.011/k)**2)
            Z[q] += -dp*W+dp*.30*rim*(1-W)
        s.o.data.vertices.foreach_set('co', np.concatenate([s.XY, Z.reshape(-1, 1)], 1).astype(np.float32).ravel()); s.o.data.update()
def sandmat():
    if 'sandfine' in MATS: return MATS['sandfine']
    m, t = newmat('sandfine'); g = t.node('ShaderNodeNewGeometry'); p = g.outputs['Position']; z = t.node('ShaderNodeSeparateXYZ'); t.set(z.inputs[0], p); n = t.noise(p, .35, 5, .5); n2 = t.noise(p, 9, 3, .2); n3 = t.noise(p, 130, 2, 0)
    c = t.ramp(t.math('ADD', t.math('ADD', t.math('MULTIPLY', n, .55), t.math('MULTIPLY', n2, .20)), t.math('MULTIPLY', n3, .25)), [(.34, hx('#a88e66')), (.48, hx('#cdb68a')), (.56, hx('#dfcba0')), (.68, hx('#f0e3c4'))]); w = t.step(t.math('ADD', z.outputs[2], t.math('MULTIPLY', t.math('SUBTRACT', n, .5), .30)), .16, .40); c = t.mix(w, t.mix(1., c, hx('#8f7660'), 'MULTIPLY'), c)
    b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], c); t.set(b.inputs['Roughness'], t.math('ADD', .22, t.math('MULTIPLY', w, .68))); u = t.node('ShaderNodeBump'); u.inputs['Strength'].default_value = .55; u.inputs['Distance'].default_value = .014; rp = t.math('SINE', t.math('ADD', t.math('MULTIPLY', t.math('ADD', z.outputs[0], t.math('MULTIPLY', z.outputs[1], .35)), 42), t.math('MULTIPLY', t.noise(p, .9, 3, .4), 26))); t.set(u.inputs['Height'], t.math('ADD', t.math('ADD', t.math('MULTIPLY', n2, .7), t.math('MULTIPLY', n3, .35)), t.math('MULTIPLY', t.math('MULTIPLY', rp, w), .45))); t.l.new(u.outputs[0], b.inputs['Normal']); finish(t, b.outputs[0]); MATS['sandfine'] = m; return m
# ---------------------------------------------------------------- walking
class Gait:
    """Steps driven by distance, not by time: a planted foot cannot slide, at any speed. path(d) -> (a, b); dist(t) -> metres; prints() lists where and when each foot lands."""
    def __init__(s, p, sh, path, dist, stride=.50, phase=0., extra=0.): s.p = p; s.sh = sh; s.path = path; s.d = dist; s.st = stride*p.scale; s.ph = phase; s.x = extra
    def dirn(s, d): a, b = s.path(d-.12); c, e = s.path(d+.12); L = math.hypot(c-a, e-b); return (c-a)/L, (e-b)/L
    def foot(s, n, k):      # world spot of the n-th plant of foot k (0 left, 1 right)
        d = (n-s.ph+k*.5)*2*s.st; a, b = s.path(d); da, db = s.dirn(d); sd = (1, -1)[k]*.095*s.p.scale; return a+db*sd*1, b-da*sd*1, da, db, d
    def at(s, t, look=0, lean=0, tired=0, **k):
        p = s.p; d = s.d(t); v = (s.d(t+.03)-s.d(t-.03))/.06; mv = min(1, max(0, v/.7)); a, b = s.path(d); da, db = s.dirn(d); z0 = s.sh.g(a, b)+s.x; yaw = s.sh.yaw(da, db); p.place(s.sh.w(a, b, z0), yaw); bpy_m = Matrix.LocRotScale(p.root.location, p.root.rotation_euler, Vector([p.scale]*3)).inverted(); u = d/(2*s.st)+s.ph; F = []
        for f in (0, 1):
            q = u-f*.5+(-.0); n = math.floor(q+.25); r = q+.25-n      # r 0-.5 planted, .5-1 swinging to the next
            A = s.foot(n, f); P0 = s.sh.w(A[0], A[1], s.sh.g(A[0], A[1])+s.x)
            if r <= .5: P = P0
            else:
                w = (r-.5)/.5; w2 = w*w*(3-2*w); B = s.foot(n+1, f); P1 = s.sh.w(B[0], B[1], s.sh.g(B[0], B[1])+s.x); P = P0.lerp(P1, w2); P.z += .12*math.sin(math.pi*w)
            q_ = bpy_m@P; F.append((q_.x, q_.y, q_.z+.055))
        sw = math.sin(2*math.pi*u)*mv; b_ = math.sin(t*1.9+p.scale*40); o = dict(hl=(-.31, -.03+.17*sw, .66+.03*abs(sw)), hr=(.31, -.03-.17*sw, .66+.03*abs(sw)), bob=-.040+.020*abs(math.cos(2*math.pi*u))*mv+.005*b_-.03*tired, lean=(4*mv+lean+.8*b_*(1-mv), 0, 3*sw), head=(-2, 0, look-3*sw)); o.update(k); p.pose(fl=F[0], fr=F[1], **o); s.now = (a, b, da, db)
    def rest(s, d): return (round((d/(2*s.st)+s.ph+.25)*2)/2-.25-s.ph)*2*s.st      # nearest distance at which both feet are on the ground
    def prints(s, t0, t1, size=1., dp=.030, kind=SHOE):
        T = np.arange(t0, t1, 1/60); D = np.array([s.d(t) for t in T]); out = []
        for f in (0, 1):
            U = D/(2*s.st)+s.ph-f*.5+.25
            for n in range(math.floor(U.min()), math.floor(U.max())+1):
                i = np.where(U >= n)[0]
                if len(i): a, b, da, db, _ = s.foot(n, f); out.append((T[i[0]] if i[0] else t0-9, a, b, da, db, (1, -1)[f], size, dp, kind))
        return out
# ---------------------------------------------------------------- the longboat
class Longboat:
    """Eight metres, six oars, clinker planked. Bow is +x, waterline z = 0 (she draws .28 m)."""
    L = 4.1; ROWS = (.95, -1.15)      # two pairs of oars: with the captain, Ben and the first mate that makes seven, the captain and six
    def __init__(s, sea, hand=True):
        s.sea = sea; s.root = g = empty('longboat'); L = s.L; hb = s.hb = lambda x: 1.12*max(.002, 1-abs((x+.25)/(L+.25 if x > -.25 else L+.65))**(2.5 if x > -.25 else 4.2))**.62; kz = lambda x: -.28+.10*(x/L)**2+.42*max(0, (x-2.4)/1.7)**2.2; gz = s.gz = lambda x: .52+.10*(x/L)**2+.30*max(0, x/L)**3; s.kz = kz; white = mat('lbwhite', '#e9e2cf', .25, .5, scale=3, rnd=.12); navy = mat('lbnavy', '#22365f', .25, .45, scale=3, rnd=.1); oak = mat('lboak', '#a8713f', .4, .55, scale=4, rnd=.2); dark = mat('lbdark', '#6b4426', .4, .6, scale=4, rnd=.2)
        n = 34; X = np.linspace(-L, L, n); R_ = 7
        def prof(x, v): return hb(x)*math.sin(v*1.42+.03)/math.sin(1.45), kz(x)+(gz(x)-kz(x))*(1-math.cos(v*1.5))/(1-math.cos(1.5))
        for sd in (-1, 1):
            for r in range(R_):
                V = [(x, sd*(prof(x, q/R_)[0]+(.022 if q == r else 0)), prof(x, q/R_)[1]) for x in X for q in (r, r+1.02)]; F = [(2*i, 2*i+2, 2*i+3, 2*i+1)[::sd] for i in range(n-1)]; o = mesh('strake', V, F, navy if r == R_-1 else white, smooth=True, parent=g); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .035; m.offset = -1
            ink(tube([(x, sd*(hb(x)+.012), gz(x)+.015) for x in X], .042, oak, 7, g), .012)
        ink(tube([(L-.62, 0, -.22), (L-.18, 0, .10), (L+.04, 0, .55), (L+.10, 0, 1.12)], [.05, .065, .065, .05], dark, 8, g), .012); 
        T_ = [prof(-L, v) for v in np.linspace(0, 1, 9)]; ring_ = [(y, z) for y, z in T_[::-1]]+[(-y, z) for y, z in T_]; m_ = len(ring_); ink(mesh('transom', [(-L-.03, y, z) for y, z in ring_]+[(-L+.05, y, z) for y, z in ring_], [tuple(range(m_)), tuple(range(m_, 2*m_))[::-1]]+[(i, i+m_, (i+1) % m_+m_, (i+1) % m_) for i in range(m_)], navy, smooth=False, parent=g), .012); tube([(-L-.01, y, z+.02) for y, z in ((-T_[-1][0], T_[-1][1]), (0, T_[-1][1]+.05), (T_[-1][0], T_[-1][1]))], .04, oak, 7, g); tube([(x, 0, kz(x)-.02) for x in X], .05, dark, 6, g)
        for x in np.linspace(-3.4, 3.2, 14): tube([(x, sd*prof(x, v)[0]*.965, prof(x, v)[1]+.03) for sd, v in [(-1, .98), (-1, .7), (-1, .4), (-1, .15), (1, .15), (1, .4), (1, .7), (1, .98)]], .024, oak, 5, g)
        for x in np.arange(-3.0, 2.7, .5): box((.46, 2*prof(x, .30)[0]*.96, .03), (x, 0, -.06), oak, .006, parent=g)
        s.seat = .30
        for x in s.ROWS+(2.55, -2.95): ink(box((.30, 2*hb(x)*.95, .05), (x, 0, s.seat-.03), oak, .012, parent=g), .010)
        s.til = empty('tiller', (-L-.02, 0, .62), g); ink(tube([(-.02, 0, 0), (.55, 0, .10), (1.05, 0, .12)], [.03, .026, .022], oak, 7, s.til), .008); ink(box((.34, .05, .95), (-.20, 0, -.35), navy, .015, parent=s.til), .01)
        s.O = []; s.crew = []; k = 0; ord_ = (1, 6, 0, 7, 3, 4)
        for x in s.ROWS:
            for sd in (-1, 1):
                pv = Vector((x-.40, sd*(hb(x-.40)+.02), gz(x-.4)+.09)); o = empty('oar', pv, g); ink(tube([(-.86, 0, 0), (-.5, 0, 0), (2.0, 0, 0)], [.022, .030, .026], oak, 8, o), .007); ink(box((.80, .035, .17), (2.36, 0, 0), white, .015, parent=o), .007); tube([(pv.x-.05, pv.y, pv.z-.10), (pv.x-.05, pv.y, pv.z+.06)], .014, dark, 5, g); tube([(pv.x+.05, pv.y, pv.z-.10), (pv.x+.05, pv.y, pv.z+.06)], .014, dark, 5, g)
                m = Mate(s, ord_[k], 'calm'); m.scale = 1.; m.root.scale = [1]*3; s.O.append((o, sd, k, pv)); s.crew.append((m, x, sd, k)); k += 1
        s.dr = Droplets(120, '#eef8f8', .30, 5); rs = np.random.RandomState(3); s.r = rs.rand(120, 5); sea.extra.append(s.water); s.T = 2.3; s.go = lambda t: 1.; s.pos = None; s.hist = None
    def stroke(s, t, k):      # (fore-aft angle, blade height): the drive is a pull, the recovery a glide
        u = (t/s.T+.012*math.sin(k*7)) % 1; dr = .42
        if u < dr: w = u/dr; w = w*w*(3-2*w); ph = -27+39*w; dip = 1.
        else: w = (u-dr)/(1-dr); ph = 12-39*w*w*(3-2*w); dip = 1-sm(w, 0, .16)*(1-sm(w, .84, .16))*1.
        return ph, dip, u
    def at(s, t, pos, yaw, pitch=0, roll=0, lift=0, row=1.):
        """pos(t) -> (x, y); row 0 rests the oars, blades clear of the water."""
        x, y = pos(t); s.pos = pos; s.t = t; s.yw = yaw; c, si = math.cos(R(yaw)), math.sin(R(yaw)); H = [bay(s.sea, x+c*q, y+si*q, t) for q in (-3, 0, 3)]; Hs = [bay(s.sea, x-si*q, y+c*q, t) for q in (-1, 1)]; s.root.location = (x, y, sum(H)/3+lift+.012*math.sin(t*2.7)); s.root.rotation_euler = (math.atan2(Hs[1]-Hs[0], 2)*.8+R(roll+.8*math.sin(t*1.7)), -math.atan2(H[2]-H[0], 6)*.9-R(pitch), R(yaw)); s.til.rotation_euler = (0, 0, .10*math.sin(t*.9)); s.row = row
        for (o, sd, k, pv), (m, sx, _, _) in zip(s.O, s.crew):
            ph, dip, u = s.stroke(t, k); ph = ph*row+2*(1-row); el = (12.5*dip-7*(1-dip))*row-9*(1-row); a = R(ph); d = Vector((math.sin(a)*1., sd*math.cos(a), 0)); e = R(el); dv = Vector((-d.x*math.cos(e), d.y*math.cos(e), -math.sin(e))); o.rotation_euler = dv.to_track_quat('X', 'Z').to_euler(); h = pv-dv*.80; h2 = pv-dv*.56
            z0 = s.seat+.07-.60; ln = (9-ph*.75)*row+2*(1-row); m.root.location = (sx, sd*.44, z0); m.root.rotation_euler = (0, 0, R(-90)); inv = Matrix.LocRotScale(m.root.location, m.root.rotation_euler, None).inverted(); a1, a2 = inv@h, inv@h2; l, r = (a1, a2) if a1.x < a2.x else (a2, a1)
            m.pose(hl=l[:], hr=r[:], fl=(-.10, -.46, .42), fr=(.10, -.46, .42), bob=0, lean=(ln, 0, 0), head=(-ln*.55, 0, 5*osc(t, k, .7)))
        bpy.context.view_layer.update(); M = s.root.matrix_world; P = []; V = []; Rr = []      # drops running off the blades as they come out
        for i, q in enumerate(s.r):
            o, sd, k, pv = s.O[i % len(s.O)]; T0 = s.T; u0 = .42+.30*q[0]**1.5; n = math.floor(t/T0+.012*math.sin(k*7)-u0); t0 = (n+u0-.012*math.sin(k*7))*T0; dt = t-t0; ph = s.stroke(t0, k)[0]; a = R(ph); b = M@Vector((pv.x-math.sin(a)*(2.0+.75*q[1]), pv.y+sd*math.cos(a)*(2.0+.75*q[1]), .25)); vz = .9*(1-q[0])+.2*q[2]; z = b.z+vz*dt-4.9*dt*dt; P.append((b.x+(q[3]-.5)*dt*.8, b.y+(q[4]-.5)*dt*.8, z)); V.append((0, 0, vz-9.8*dt)); Rr.append((.012+.016*q[2])*(row > .5)*(z > -.1))
        s.dr.set(np.array(P), np.array(Rr), np.array(V), .05, 1.6)
    def water(s, X, Y, Z, foam):
        if s.pos is None: return Z, foam
        x, y = s.pos(s.t); c, si = math.cos(R(s.yw)), math.sin(R(s.yw)); n = (np.abs(X-x) < 45) & (np.abs(Y-y) < 45); lx = (X[n]-x)*c+(Y[n]-y)*si; ly = -(X[n]-x)*si+(Y[n]-y)*c; Z = Z.copy(); foam = foam.copy(); z = Z[n]; f = foam[n]; v = math.hypot(*(np.array(s.pos(s.t+.05))-np.array(s.pos(s.t-.05)))) / .1
        w = 1.12*np.clip(1-np.abs((lx+.25)/4.2)**3, 0, 1)**.7; z = z-.60*np.clip((w-.10-np.abs(ly))/.22, 0, 1); k = min(1, v/1.6); beh = np.clip(4.2-lx, 0, 60); arm = .33*beh; d = np.abs(np.abs(ly)-arm); fade = np.exp(-beh/15)*(beh > 0); z = z+k*.075*np.exp(-(d/.55)**2)*fade*np.cos(beh*1.1-0*s.t); f = np.maximum(f, k*(.75*np.exp(-(d/.40)**2)*np.exp(-beh/7)*(beh > .05)+.55*np.exp(-(ly/.7)**2)*np.clip((-3.6-lx)/1., 0, 1)*np.exp((lx+3.6)/9)))
        for o, sd, q, pv in s.O:      # each catch leaves a swirl that widens and is left behind
            ph0 = .012*math.sin(q*7); m0 = math.floor(s.t/s.T+ph0)
            for m_ in range(3):
                t0 = (m0-m_-ph0+.16)*s.T; dt = s.t-t0
                if dt < 0 or s.row < .5: continue
                bx, by = s.pos(t0); px = bx+c*pv.x-si*sd*3.2; py = by+si*pv.x+c*sd*3.2; e = np.hypot(X[n]-px, Y[n]-py); f = np.maximum(f, .85*math.exp(-dt/1.5)*np.exp(-(e/(.45+.25*dt))**2)); z = z+.05*math.exp(-dt/1.3)*np.sin(np.clip(e-1.1*dt, -3, 3)*4)*np.exp(-((e-1.1*dt)/.6)**2)
        Z[n] = z; foam[n] = f; return Z, foam
    def w(s, p): return s.root.matrix_world@Vector(p)
def bay(sea, x, y, t): r = math.hypot(x-C_[0], y-C_[1]); return float(sea.h(x, y, t))*(1-.8*min(1, max(0, (130-r)/60)))
def swash(sh, amp=.10, T=3.6):
    """The sheet of water that runs up the sand and slides back."""
    def f(t):
        def g(X, Y, Z, foam):
            a = (X-sh.e.x)*sh.u.x+(Y-sh.e.y)*sh.u.y; b = (X-sh.e.x)*sh.v.x+(Y-sh.e.y)*sh.v.y; k = np.exp(-(np.minimum(0, a+1)/7)**2)*(np.abs(b) < 40); return Z+amp*k*np.sin(2*math.pi*t/T+a*.30+.5*np.sin(b*.35)), foam
        return g
    st = [0.]; s2 = lambda X, Y, Z, F: f(st[0])(X, Y, Z, F); return st, s2
def aboard(p, boat, x, y, z, yaw):   # a member of the main cast in the boat; z is the floor under the feet
    p.root.parent = boat.root; p.place((x, y, z), yaw); return p
def seated(p, x, y, seat, yaw, **k):
    p.place((x, y, seat+.07-.60*p.scale), yaw); q = dict(hl=(-.20, -.30, .74), hr=(.20, -.30, .74), fl=(-.10, -.44, .42), fr=(.10, -.44, .42)); q.update(k); p.pose(**q)
def litter(sh, a0, a1, b0, b1, n=170, seed=2, keep=lambda a, b: False):
    """What the tide leaves: pebbles, shells, a few leaves, weed along the high-water line."""
    r = random.Random(seed); peb = [mat('peb'+c, c, .3, .7, scale=8, rnd=.25) for c in ('#8d7a6a', '#6d6560', '#b59a80')]; shl = [mat('shl'+c, c, .2, .4, scale=20, rnd=.1) for c in ('#fbeee0', '#f3b9a0', '#f0d9b8')]; wd = mat('weed', '#5c6a2e', .4, .6, scale=9, rnd=.3); lf = mat('fallen', '#a8762c', .4, .6, scale=9, rnd=.3); obs = []
    for i in range(n):
        a, b = r.uniform(a0, a1), r.uniform(b0, b1); k = r.random()
        if k > .80: a = 1.7+r.gauss(0, .22)+.25*math.sin(b*1.1)
        if keep(a, b): continue
        z = sh.g(a, b)+.045; p = sh.w(a, b, z); an = r.uniform(0, 6.28)
        if k < .42: q = r.uniform(.012, .038); o = sphere(1, p, r.choice(peb), 8, (q*1.3, q, q*.7)); o.rotation_euler = (0, 0, an); obs.append(o)
        elif k < .66:      # scallop: a ribbed fan, cupped
            q = r.uniform(.025, .05); V = [(0, 0, .1)]; F = []
            for j in range(13): c = -1.15+2.3*j/12; e = 1+.05*(j % 2); V += [(.55*math.sin(c)*e, .55*math.cos(c)*e, .42+.03*(j % 2)), (math.sin(c)*e, math.cos(c)*e, .10+.05*(j % 2))]
            for j in range(12): F += [(0, 1+2*j, 3+2*j), (1+2*j, 2+2*j, 4+2*j, 3+2*j)]
            o = mesh('shell', [tuple(x*q for x in v) for v in V], F, r.choice(shl), smooth=False); o.location = p; o.rotation_euler = (r.uniform(-.2, .2), r.uniform(-.2, .2), an); obs.append(o)
        elif k < .80:
            q = r.uniform(.05, .10); o = mesh('leaf', [(0, 0, 0), (.32*q, .5*q, .10*q), (0, 1.1*q, .02*q), (-.32*q, .5*q, .10*q), (0, .5*q, 0)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], lf); o.location = p+Vector((0, 0, .008)); o.rotation_euler = (0, 0, an); obs.append(o)
        else: pts = [(j*.04*math.cos(an)+r.gauss(0, .014), j*.04*math.sin(an)+r.gauss(0, .014), r.uniform(0, .016)) for j in range(r.randint(3, 7))]; o = tube(pts, .006, wd, 4); o.location = p; obs.append(o)
    bpy.context.view_layer.update(); return join(obs, 'litter')
