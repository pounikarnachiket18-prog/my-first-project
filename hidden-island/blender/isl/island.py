"""The uncharted island: a horseshoe of cliffs round a still bay, a great waterfall with something dark behind it, and what other people left on the beach.
Bay opens towards -Y. World metres; the Evergreen is 43 m long and about 29 m to the truck, the falls drop 84 m."""
from .world import *
from .storm import alpha_mat
from lib import refisland as RF
from lib.realisland import nfbm, smooth
C = (0., 330.); FALL_Z = 84.; OPEN = 40.   # bay centre, lip of the falls, half-angle of the mouth in degrees
def arc(): return np.linspace(R(-90+OPEN), R(270-OPEN), 560)
def rw(a): return 92+15*np.sin(2*a+.6)+9*np.sin(5*a+1.1)-16*np.exp(-((a-math.pi/2)/.22)**2)*-1      # inner cliff line, recessed at the falls
def ends(a): d = np.minimum(a-R(-90+OPEN), R(270-OPEN)-a); return smooth(d, 0, .85)
def top(a): e = ends(a); return (16+e*(66+20*np.sin(3*a+.4)+13*np.sin(7*a+2)))*(1-0*a)
def wide(a): return 26+ends(a)*(120+30*np.sin(2*a+1))
def bp(deg, q):
    """Point on the beach shelf: angle round the bay (deg) and 0 water edge .. 1 foot of the cliff."""
    a = R(deg); r = float(rw(a)-46*(1-q)*(.35+.65*ends(a))); return (C[0]+r*math.cos(a), C[1]+r*math.sin(a))
class Hidden:
    def __init__(s, density=1., seed=3, sound=True):
        a = arc(); na = len(a); s.a = a; r0 = rw(a); T = top(a); fl = np.exp(-((a-math.pi/2)/.125)**2); T = T*(1-fl)+(FALL_Z+1.0)*fl; W = wide(a); e = ends(a); rs = np.random.RandomState(seed); s.rs = rs
        prof = []   # (radius, height, kind) rows: 0 ground 1 cliff 2 plateau
        for q in np.linspace(0, 1, 14): prof.append((r0-46*(1-q)*(.35+.65*e)-0, np.interp(q, [0, .10, .45, 1], [-2.5, .25, 1.7, 5.5])*np.ones(na), 0))
        for q in np.linspace(0, 1, 46)[1:]: prof.append((r0+4+15*q**1.4, 5.5+(T-5.5)*q, 1))
        for q in np.linspace(0, 1, 30)[1:]:
            hill = e*(74*np.exp(-((q-.62)/.26)**2)*(.70+.30*np.sin(4*a+.8)+.22*np.sin(9*a))+4)*(1-.93*np.exp(-((a-math.pi/2)/.16)**2)*(q < .8)); prof.append((r0+19+(W-19)*q, T+hill*smooth(np.array(q), .04, .45), 2))
        ro = r0+W; Te = prof[-1][1]
        for q in np.linspace(0, 1, 30)[1:]: prof.append((ro+12*q**1.3, Te*(1-q)-3*q, 1))
        P = np.array([p[0] for p in prof]); H = np.array([p[1]*np.ones(na) for p in prof]); K = np.array([p[2] for p in prof]); X = C[0]+P*np.cos(a); Y = C[1]+P*np.sin(a)
        n1 = nfbm(X+H*.35, Y-H*.2, 1/26, 3, 4); n2 = nfbm(X*1.0+37, Y+H*.9, 1/9, 11, 3); led = np.abs(((H+5*nfbm(X, Y, 1/40, 21, 2))/11.5) % 1-.5)*2; col = nfbm(a[None]*P*.13, H*.018, 1., 31, 3); c = (K == 1)[:, None]*smooth(H, 3, 12); out = c*(7.5*n1+3.0*n2+3.2*(led-.5)+6.0*col); sgn = np.where(np.arange(len(prof))[:, None] < 60, -1, 1); X += sgn*out*np.cos(a); Y += sgn*out*np.sin(a); H = H+(K == 2)[:, None]*4*n1+(K == 0)[:, None]*(H > 1)*.8*n2
        gap = (K == 0)[:, None]*np.exp(-((a-math.pi/2)/.17)**4); H = H*(1-gap)-2.6*gap; s.X, s.Y, s.H, s.K = X, Y, H, K; nr = len(prof); V = np.stack([X, Y, H], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(nr-1), np.arange(na-1), indexing='ij'); q = (i*na+j).ravel(); F = np.stack([q, q+1, q+na+1, q+na], 1)
        rock, t = newmat('hcliff'); g = t.node('ShaderNodeNewGeometry'); p = g.outputs['Position']; z = t.node('ShaderNodeSeparateXYZ'); t.set(z.inputs[0], g.outputs['Normal']); b1 = t.noise(t.mapping(p, (.22, .22, .035)), 1, 6, .7, .6); b2 = t.noise(t.mapping(p, (.05, .05, .30)), 1, 4, .9); b3 = t.noise(p, .55, 5, .6); k = t.math('ADD', t.math('ADD', t.math('MULTIPLY', b1, .45), t.math('MULTIPLY', b2, .30)), t.math('MULTIPLY', b3, .25)); cc = t.ramp(k, [(.34, hx('#3b3131')), (.44, hx('#6d5449')), (.52, hx('#94725a')), (.60, hx('#b9957a')), (.70, hx('#d6b896'))])
        cc = t.mix(t.math('MULTIPLY', t.step(t.math('ADD', z.outputs[2], t.math('MULTIPLY', t.math('SUBTRACT', b3, .5), .9)), .42, .60), .92), cc, t.ramp(b3, [(.35, hx('#33622b')), (.6, hx('#6c9635'))])); b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], cc); b.inputs['Roughness'].default_value = .88; finish(t, b.outputs[0])
        sand = mat('hsand', '#dcc18c', .22, .9, scale=.35); soil = mat('hsoil', '#5d5a2f', .5, .9, scale=.4); zf = H[:-1, :-1].ravel(); kf = np.repeat(K[1:], na-1); mi = np.where(kf == 1, 0, np.where((kf == 0) & (zf < 2.3), 1, 2)); s.o = mesh('hidden', V, F, [rock, sand, soil], mi.tolist(), smooth=False); s.F = F; s.V = V; s.mi = mi
        s.plant(density); s.falls(); s.stacks(); s.ruins(); s.birds = Birds(26); s.val = getattr(s, 'val', [])
    def faces(s, m):   # area-weighted random points on part of the surface
        T = s.V[s.F[m]]; e1 = T[:, 1]-T[:, 0]; e2 = T[:, 3]-T[:, 0]; N = np.cross(e1, e2); A = np.linalg.norm(N, axis=1); N = N/(A[:, None]+1e-9); N *= np.sign(N[:, 2:]+1e-9); return T, N, A
    def pick(s, m, n): T, N, A = s.faces(m); i = s.rs.choice(len(T), n, p=A/A.sum()); u, v = s.rs.rand(2, n); P = T[i, 0]*((1-u)*(1-v))[:, None]+T[i, 1]*(u*(1-v))[:, None]+T[i, 2]*(u*v)[:, None]+T[i, 3]*((1-u)*v)[:, None]; return P, N[i]
    def plant(s, d):
        z = s.V[s.F][:, :, 2].mean(1); ang = np.arctan2(s.V[s.F][:, :, 1].mean(1)-C[1], s.V[s.F][:, :, 0].mean(1)-C[0]); rad = np.hypot(s.V[s.F][:, :, 0].mean(1)-C[0], s.V[s.F][:, :, 1].mean(1)-C[1]); river = (np.abs(ang-math.pi/2) < .17) & (rad < 185); p = RF.Plant(21); r = p.r; ok = lambda P, m: P
        P, N = s.pick((s.mi == 2) & (z > 8) & ~river, int(5200*d))
        for q in P: u = r.rand(); p.put(q+[0, 0, .2], RF.DOME if u < .42 else ([RF.BLOB, 6, 7, 8] if u < .74 else ([0, 1, 2, 3, 3] if u < .93 else [4, 5, RF.FERN])), r.uniform(1.7, 3.4) if u < .42 else (r.uniform(2., 3.6) if u < .74 else r.uniform(1.2, 2.1)))
        P, N = s.pick((s.mi == 2) & (z < 8), int(1500*d))
        for q in P:
            if q[2] < 1.9 or s.keep(q) or (abs(q[0]) < 26 and q[1] > 380): continue
            u = r.rand(); p.put(q, [6, 7, 8, RF.FERN] if u < .60 else ([0, 1, 2, 3, 4, 5] if u < .90 else RF.DOME), r.uniform(.9, 1.7) if u < .6 else (r.uniform(.95, 1.55) if u < .9 else r.uniform(.9, 1.5)))
        P, N = s.pick((s.mi == 0) & (z > 7) & ~river, int(9000*d))     # ledges and hanging green
        for q, n in zip(P, N):
            if n[2] < .36 and r.rand() > .05: continue
            u = r.rand(); p.put(q, [6, 7, 8, RF.FERN, RF.BLOB] if u < .85 else [0, 2, 4], r.uniform(1.0, 2.3) if u < .85 else r.uniform(.7, 1.1))
        P, N = s.pick((s.mi == 1), int(260*d)); [p.put(q, RF.ROCK, r.uniform(.3, 1.5)) for q in P if -1.4 < q[2] and not s.keep(q) and not (abs(q[0]) < 14 and q[1] > 380)]
        for e in (0, -1):     # headland boulders
            for _ in range(70): i = r.randint(len(s.V)//560); x, y = s.X[i, e], s.Y[i, e]; p.put((x+r.uniform(-9, 9), y+r.uniform(-12, 5), r.uniform(-1, 1)), RF.ROCK, r.uniform(1.4, 5.))
        a = s.a; ro = s.X[-1], s.Y[-1]
        for i in range(0, 560, 3): p.put((ro[0][i]+r.uniform(-3, 3), ro[1][i]+r.uniform(-3, 3), r.uniform(-1.5, .6)), RF.ROCK, r.uniform(1.6, 5.2))
        s.trees = p.done()
    def keep(s, q): return any(math.hypot(q[0]-x, q[1]-y) < k for x, y, k in s.CLEAR)
    CLEAR = [(*bp(a, q), k) for a, q, k in ((199, .42, 13), (190, .52, 11), (208, .46, 11), (203, .26, 8), (211, .14, 9), (195, .16, 7), (201, .1, 10))]
    def ground(s, x, y):   # height of the beach shelf
        d = math.hypot(x-C[0], y-C[1]); a = math.atan2(y-C[1], x-C[0]); a = a+2*math.pi if a < R(-90) else a; i = int(np.argmin(np.abs(s.a-a))); r = np.hypot(s.X[:14, i]-C[0], s.Y[:14, i]-C[1]); return float(np.interp(d, r, s.H[:14, i]))
    # ------------------------------------------------ waterfall, pool, cave
    def falls(s):
        i = int(np.argmin(np.abs(s.a-math.pi/2))); yw = s.Y[13:59, i]; zw = s.H[13:59, i]; s.yb = float(yw[2]); yl = float(yw[-1]); w = 20.; m, t = newmat('hfall'); uv = t.node('ShaderNodeTexCoord').outputs['UV']; v = t.node('ShaderNodeCombineXYZ'); s.flow = v; ad = t.node('ShaderNodeVectorMath', operation='ADD'); t.set(ad.inputs[0], uv); t.set(ad.inputs[1], v.outputs[0]); n = t.noise(t.mapping(ad.outputs[0], (1.0, .055, 1)), 1.0, 6, .9, .62); n2 = t.noise(t.mapping(ad.outputs[0], (2.6, .11, 1)), 1.3, 4, .6); q = t.math('ADD', t.math('MULTIPLY', n, .62), t.math('MULTIPLY', n2, .38))
        col = t.ramp(q, [(.32, hx('#4f9cb6')), (.44, hx('#9fd5e0')), (.55, hx('#e6f6f7')), (.68, hx('#ffffff'))]); d = t.node('ShaderNodeBsdfDiffuse'); t.set(d.inputs[0], col); e = t.node('ShaderNodeEmission'); t.set(e.inputs[0], col); e.inputs[1].default_value = .42; sh = t.node('ShaderNodeAddShader'); t.l.new(d.outputs[0], sh.inputs[0]); t.l.new(e.outputs[0], sh.inputs[1]); at = t.node('ShaderNodeAttribute', attribute_name='edge').outputs['Fac']; al = t.step(t.math('ADD', t.math('MULTIPLY', q, .9), t.math('SUBTRACT', at, .62)), .34, .50); hz = t.node('ShaderNodeGroup'); hz.node_tree = haze_group(); t.l.new(sh.outputs[0], hz.inputs[0]); tr = t.node('ShaderNodeBsdfTransparent'); mx = t.node('ShaderNodeMixShader'); t.set(mx.inputs[0], al); t.l.new(tr.outputs[0], mx.inputs[1]); t.l.new(hz.outputs[0], mx.inputs[2]); o_ = t.node('ShaderNodeOutputMaterial'); t.l.new(mx.outputs[0], o_.inputs[0])
        s.yf = s.yb-10.; s.yl = yl
        for lay, (wd, dy, th) in enumerate(((1, 0, 1.), (.72, -1.6, .86), (.34, -2.8, .74))):
            V = []; F = []; U = []; E = []; nx = 27; nz = 46
            for i_ in range(nz):
                k = i_/(nz-1)
                if k < .12: q_ = k/.12; y = yl+16-17*q_; zz = FALL_Z+1.6-.5*q_**3
                else: q_ = (k-.12)/.88; y = yl-1+(s.yf-yl+1)*q_**.62; zz = (FALL_Z+1.1)*(1-q_**1.25)-1.2*q_
                for j in range(nx): u = 2*j/(nx-1)-1; x = u*w*wd*(1+.22*max(0, k-.12))+1.2*math.sin(k*5+j*.7); V.append((x, y+dy*min(1, k*5)+.5*math.cos(j*1.1)-5.5*min(1, max(0, (k-.08)*6)), zz)); U.append((u*w*wd*.8+lay*17, k*FALL_Z)); g = 1-abs(u)**2.4; crack = 1-.95*math.exp(-((u*wd-.02)/.18)**2)*max(0, min(1, (k-.78)/.10)); E.append(g*th*crack)
            for i_ in range(nz-1):
                for j in range(nx-1): a = i_*nx+j; F.append((a, a+1, a+nx+1, a+nx))
            o = mesh('hfall', V, F, m, uv=U, smooth=True); o.data.attributes.new('edge', 'FLOAT', 'POINT').data.foreach_set('value', np.array(E, np.float32)); o.visible_shadow = False
        # the opening: a tall broken arch, darker than any shadow around it
        dk = mat('hvoid', '#07080b', .1, 1); rim = MATS['hcliff']; yc = s.yf+2.0; s.cave = (0, yc, 9.); pts = [(8.2*math.cos(u)*(1+.10*math.sin(u*5)), 2+(14.5 if u < math.pi else 3)*math.sin(u)*(1+.07*math.sin(u*7+1))) for u in np.linspace(0, math.pi, 22)]; V = [(0, yc+.6, 6)]+[(x, yc+.6, z) for x, z in pts]+[(-8.2, yc+.6, -2), (8.2, yc+.6, -2)]; k = len(V)-1; mesh('cave', V, [(0, j, j % k+1) for j in range(1, k+1)], dk)
        for j, (x, z) in enumerate(pts): inst(sorted(RF.kit().objects, key=lambda o: o.name)[12+j % 2], (x*1.13, yc+.4, z*1.06), (j, j*2, j), 2.4+.7*math.sin(j*2.1))
        gl, t = newmat('hglow'); uv = t.node('ShaderNodeTexCoord').outputs['Object']; ln = t.node('ShaderNodeVectorMath', operation='LENGTH'); t.set(ln.inputs[0], uv); f = t.math('POWER', t.math('SUBTRACT', 1, ln.outputs['Value'], True), 1.8); e = t.node('ShaderNodeEmission'); e.inputs[0].default_value = hx('#ffc56a'); s.glow = e.inputs[1]; s.glow.default_value = 0; tr = t.node('ShaderNodeBsdfTransparent'); ads = t.node('ShaderNodeAddShader'); mm = t.node('ShaderNodeMixShader'); t.set(mm.inputs[0], f); t.l.new(tr.outputs[0], mm.inputs[1]); t.l.new(e.outputs[0], mm.inputs[2]); o_ = t.node('ShaderNodeOutputMaterial'); t.l.new(mm.outputs[0], o_.inputs[0]); s.gm = mm; q_ = lathe([(.001, 0), (1, .001)], gl, 32); q_.rotation_euler = (R(90), 0, 0); q_.location = (.8, yc+.3, 6.2); q_.scale = (4.6, 4.6, 1); q_.visible_shadow = False; s.gl = q_; q_.hide_render = True
        # white water, mist
        rr = s.rs; fm = mat('hfoam', '#eef9f9', .06, .9, emit=.22)
        for _ in range(95): a = rr.rand()*6.283; q_ = rr.rand()**.6*17; sphere(rr.uniform(.5, 1.9), (q_*math.cos(a)*1.25, s.yf-4+q_*math.sin(a)*.45, rr.uniform(-.7, .5)), fm, 8, (1, 1, .5))
        s.mist = [Mist((x, s.yf-6+y, z), q_, .55) for x, y, z, q_ in ((-15, 0, 6, 14), (15, -1, 6, 14), (0, -5, 5, 12), (-29, -6, 4, 11), (29, -6, 4, 11), (4, -2, 16, 10), (-5, 0, 22, 8))]
        for sx in (-1, 1):
            for j in range(9): inst(sorted(RF.kit().objects, key=lambda o: o.name)[12+j % 2], (sx*(16+rr.rand()*9), s.yf+4-rr.rand()*12, rr.uniform(-1, 2)), (j, 0, j*2), rr.uniform(2.5, 5.5))
    def foamfn(s, X, Y, Z, foam):   # water around the fall and shore wash; the bay itself is sheltered
        d = np.hypot((X)/1.4, Y-(s.yf-6)); r = np.hypot(X-C[0], Y-C[1]); an = np.arctan2(Y-C[1], X-C[0]); an = np.where(an < R(-90), an+2*math.pi, an); inn = np.interp(an, s.a, rw(s.a)-41*(.35+.65*ends(s.a)), 0, 0); mouth = (an > s.a[0]) & (an < s.a[-1]); calm = np.clip((130-r)/60, 0, 1); Z = Z*(1-.8*calm); f = np.exp(-(d/20)**2)*1.1+mouth*.55*np.exp(-((r-inn)/2.6)**2); return Z, np.maximum(foam, np.clip(f, 0, 1))
    def stacks(s):
        rk = MATS['hcliff']
        for k, (x, y, r, h) in enumerate(((-128, 196, 15, 46), (-101, 168, 9, 24), (139, 205, 18, 58), (112, 172, 8, 19), (-165, 222, 12, 34), (171, 188, 10, 26), (60, 214, 6, 12))):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
            for v in bm.verts: q = v.co.copy(); f = 1+.30*noise.noise(Vector((q.x*1.7+k, q.y*1.7, q.z*.7)))+.16*noise.noise(Vector((q.x*4, q.y*4+k, q.z*2)))+.05*math.sin(q.z*17); v.co.x *= f*(1.0-.30*max(0, q.z)); v.co.y *= f*(1.0-.30*max(0, q.z))
            o = from_bm('stack', bm, rk); o.location = (x, y, h*.36); o.scale = (r, r, h*.62); p = RF.Plant(50+k)
            for _ in range(int(r*3.2)): a = p.r.rand()*6.28; q = p.r.rand()**.5*r*.52; p.put((x+q*math.cos(a), y+q*math.sin(a), h*.36+h*.62*(.93-.16*(q/r)**2)), [6, 7, 8, RF.FERN, 0, 2, RF.BLOB], p.r.uniform(1., 2.))
            for _ in range(12): a = p.r.rand()*6.28; p.put((x+r*1.05*math.cos(a), y+r*1.05*math.sin(a), -.3), RF.ROCK, p.r.uniform(1.2, 3.6))
            p.done()
    # ------------------------------------------------ what was left behind
    def ruins(s):
        W = mat('oldwood', '#927d63', .42, .92, scale=2.6, rnd=.35); D = mat('oldwood2', '#65543f', .42, .92, scale=2.6, rnd=.3); th = mat('thatch', '#8f7c4e', .5, .95, scale=2.2); s.wood = W; rp = mat('oldrope', '#7d6a4c', .3, .9); r = random.Random(4); post = lambda p, q, w=.16, m=W: ink(tube([p, q], [w, w*.8], m, 7), .02)
        def hut(x, y, yaw, k, lean, fallen):
            z = s.ground(x, y); g = empty('hut', (x, y, z)); g.rotation_euler = (R(lean), R(-lean*.6), R(yaw)); g.scale = [k]*3; B = lambda sz, p, m=W, rot=(0, 0, 0): ink(box(sz, p, m, .015, rot, g, True), .015)
            for a in (-2, 0, 2):
                for b in (-1.6, 1.6): o = ink(tube([(a, b, -1.4), (a+r.uniform(-.1, .1), b, 4.2 if a != 2 or not fallen else 2.9)], .13, D, 7, g), .02)
            for i in range(17):
                if r.random() < .12: continue
                B((.25, 3.7+r.uniform(-.3, .4), .08), (-2.1+i*.265, r.uniform(-.1, .1), 1.42), W, (0, r.uniform(-.03, .03), r.uniform(-.03, .03)))
            for sd, ax in ((-1.65, 0), (1.65, 0)):
                for i in range(16):
                    if (sd < 0 and 5 < i < 10) or r.random() < .2: continue
                    h = 2.3*r.uniform(.55, 1.05); B((.24, .06, h), (-2+i*.262, sd, 1.45+h/2), W, (r.uniform(-.05, .05), r.uniform(-.07, .07), 0))
            for i in range(12):
                if r.random() < .15: continue
                h = 2.4*r.uniform(.7, 1.05); B((.06, .26, h), (-2.08, -1.5+i*.272, 1.45+h/2))
            for sd in (-1, 1):   # sagging thatch, one slope torn open
                n = 13; V = []; F = []; 
                for i in range(n):
                    for j in range(8): u = i/(n-1); v = j/7; V.append((-2.7+5.4*u, sd*(.02+2.5*v), 5.15-1.55*v-.35*math.sin(math.pi*u)*(1-v)+r.uniform(-.06, .06)-(1.2*u*v if fallen and sd < 0 else 0)))
                for i in range(n-1):
                    for j in range(7):
                        if fallen and sd < 0 and i > 6 and j > 1 and r.random() < .75 or r.random() < .05: continue
                        a = i*8+j; F.append((a, a+8, a+9, a+1))
                o = mesh('th', V, F, th, parent=g); sd_ = o.modifiers.new('t', 'SOLIDIFY'); sd_.thickness = .16
            ink(tube([(-2.8, 0, 5.2), (0, 0, 4.9), (2.8, 0, 5.15)], .11, D, 6, g), .015)
            for a in (-2.6, -1.5, -.2, 1.1, 2.4): ink(tube([(a, .1, 5.35), (a+.1, 2.7, 3.55)], .06, D, 5, g), .012)
            for i in range(6): B((.85, .09, .07), (.15, -2.0-.02*i, .15+i*.24), D)
            return g
        hut(*bp(199, .47), 62, 1.35, 4, False); hut(*bp(190.5, .55), 40, 1.2, -7, True); hut(*bp(208, .50), 84, 1.1, 9, True)
        # lookout tower
        x, y = bp(204, .30); z = s.ground(x, y); L = [(x+a, y+b) for a, b in ((-1.6, -1.6), (1.6, -1.6), (1.6, 1.6), (-1.6, 1.6))]; tp = [(x+a*.55+1.1, y+b*.55-.4, z+12.5) for a, b in ((-1.6, -1.6), (1.6, -1.6), (1.6, 1.6), (-1.6, 1.6))]
        for (a, b), q in zip(L, tp): post((a, b, z-1), q, .19, D)
        for h in (.25, .5, .75):
            ring = [Vector((a, b, z)).lerp(Vector(q), h) for (a, b), q in zip(L, tp)]; [post(ring[i], ring[(i+1) % 4], .09) for i in range(4)]; r2 = [Vector((a, b, z)).lerp(Vector(q), h-.24) for (a, b), q in zip(L, tp)]; [post(r2[i], ring[(i+1) % 4], .07) for i in range(4) if (i+int(h*4)) % 3]
        for i in range(8): ink(box((.34, 3.0, .09), (x-.2+i*.36, y-.4, z+12.6), W, .01, (0, .05, r.uniform(-.05, .05)), uvm=True), .015)
        for i in range(4): post(tp[i], Vector(tp[i])+Vector((.1, 0, 1.6 if i != 1 else .5)), .10); 
        post(Vector(tp[0])+Vector((0, 0, 1.4)), Vector(tp[3])+Vector((0, 0, 1.4)), .07); post(Vector(tp[2])+Vector((0, 0, 1.4)), Vector(tp[3])+Vector((0, 0, 1.4)), .07)
        tubes([((tp[1][0], tp[1][1], tp[1][2]), (x+3.6, y-2.6, z+2.5))], .035, rp)
        # broken jetty running into the bay
        a = Vector((*bp(200, .16), 0)); d = Vector((.96, -.28, 0)); n = Vector((.28, .96, 0))
        for i in range(12):
            for sd in (-1, 1):
                if i in (6, 9) and sd > 0: continue
                p = a+d*i*2.3+n*sd*1.1; post(p+Vector((0, 0, -3)), p+Vector((r.uniform(-.2, .2), r.uniform(-.2, .2), 1.8+r.uniform(-.5, .7) if i < 9 else r.uniform(.4, 1.3))), .15, D)
            if i < 8:
                for j in range(8):
                    if r.random() < (.10+.06*i): continue
                    p = a+d*(i*2.3+j*.285); ink(box((.25, 2.5+r.uniform(-.2, .3), .08), (p.x, p.y, 1.55-.05*i+r.uniform(-.04, .04)), W, .01, (r.uniform(-.05, .05)*(1+i*.4), r.uniform(-.03, .03), math.atan2(d.y, d.x)+r.uniform(-.05, .05)), uvm=True), .012)
        s.boat(bp(210, .15), 160, 1.6); s.sign(bp(195, .24))
    def boat(s, p, yaw, k):   # wrecked longboat, ribs showing through the planking
        z = s.ground(*p); g = empty('wreck', (p[0], p[1], max(z, .1)+.35)); g.rotation_euler = (R(27), R(-5), R(yaw)); g.scale = [k]*3; W = s.wood; D = MATS['oldwood2']; L = 3.1; hb = lambda x: 1.0*max(.02, 1-abs(x/L)**2.6)**.7; hz = lambda x: .18*(x/L)**2+.18*max(0, x/L)**4
        for sd in (-1, 1):
            for row in range(5):
                n = 18; V = []; F = []; U = []
                for i in range(n):
                    x = -L+2*L*i/(n-1)
                    for q in (row, row+.96): v = q/5; V.append((x, sd*hb(x)*math.sin(v*1.45+.02)/math.sin(1.47), .02+hz(x)*1.6+.86*(1-math.cos(v*1.5)))); U.append((x, v*1.1))
                hole = (lambda i: sd > 0 and row in (1, 2, 3) and 7 < i < 12-(row == 1))
                F = [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n-1) if not hole(i)]; o = mesh('plank', V, F, W if row % 2 else D, uv=U, parent=g); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .05; m.offset = 0
            ink(tube([(x, sd*hb(x)*1.02, .90+hz(x)*1.6) for x in np.linspace(-L, L, 19)], .05, D, 6, g), .012)
        for x in np.linspace(-2.5, 2.5, 9): ink(tube([(x, sd*hb(x)*.96*math.sin(v)/math.sin(1.47), .05+hz(x)*1.6+.86*(1-math.cos(v))) for sd, v in [(-1, 1.45), (-1, 1.0), (-1, .5), (1, .02), (1, .5), (1, 1.0), (1, 1.45)]], .04, D, 5, g), .01)
        for x in (-1.5, .4): ink(box((.34, hb(x)*1.9, .06), (x, 0, .66), W, .01, (.04, 0, .06), g, True), .012)
        ink(tube([(-L-.02, 0, 0), (-L-.08, 0, 1.25)], .07, D, 6, g), .012); ink(tube([(L+.02, 0, .3), (L+.12, 0, 1.55)], .07, D, 6, g), .012); ink(tube([(-1.8, .5, .95), (1.4, -.9, 1.15)], .035, W, 6, g), .01)
    def sign(s, p):   # half-buried board: an eye set inside a falling wave, three notches beneath. Nobody aboard knows it.
        z = s.ground(*p); g = empty('sign', (p[0], p[1], z)); g.rotation_euler = (R(-7), R(9), R(52)); s.sg = g; W = s.wood; D = MATS['oldwood2']; cv = mat('carve', '#1d1613', .3, .95)
        for x in (-.72, .70): ink(tube([(x, .06, -.8), (x+.03, .06, 1.75 if x < 0 else 1.5)], .085, D, 7, g), .014)
        bd = [box((w, .07, .31), (o, -.03, h), W, .02, (0, R((-1.5, 1, -2.5)[i]), 0), g, True) for i, (h, w, o) in enumerate(((.62, 1.95, .05), (.95, 2.1, -.04), (1.28, 1.8, .06)))]; K = []
        st = lambda P, w=.036: K.append(tube([(x, -.066, z_) for x, z_ in P], w, cv, 4, g, smooth=False))
        th = np.linspace(-.10, math.pi+.10, 17); st([(-.46*math.cos(a), .97+.25*math.sin(a)) for a in th]); st([(-.46*math.cos(a), .97-.20*math.sin(a)) for a in th]); rg = lambda k, r=.125, w=.034: (r*math.cos(k[0])+w*math.cos(k[1])*math.cos(k[0]), -.066+w*math.sin(k[1]), .98+r*math.sin(k[0])+w*math.cos(k[1])*math.sin(k[0])); N = 24; K.append(mesh('ring', [rg((6.28318*i/N, math.pi/2*j)) for i in range(N) for j in range(4)], [(4*i+j, 4*i+(j+1) % 4, 4*((i+1) % N)+(j+1) % 4, 4*((i+1) % N)+j) for i in range(N) for j in range(4)], cv, smooth=False, parent=g)); K.append(sphere(.055, (0, -.066, .98), cv, 10, parent=g))
        st([(-.62, 1.36), (-.35, 1.44), (0, 1.33), (.35, 1.44), (.62, 1.36)]); [st([(x, .70), (x+.03, .54)]) for x in (-.16, 0, .16)]
        for c in K:      # cutters must be closed and face outwards
            bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(c.data); bm.free()
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        for q in bd:      # the mark is really cut into the timber: every stroke is subtracted from the boards
            q.data.materials.append(cv)
            for c in K: m = q.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c; m.solver = 'EXACT'; m.material_mode = 'TRANSFER'
        dg.update(); new = [bpy.data.meshes.new_from_object(q.evaluated_get(dg)) for q in bd]; assert all(len(me.polygons) > 40 for me in new), [len(me.polygons) for me in new]
        for q, me in zip(bd, new): q.modifiers.clear(); q.data = me; ink(q, .010)
        for c in K: bpy.data.objects.remove(c)
    def at(s, t, light=0):
        s.flow.inputs[1].default_value = t*30; s.birds.at(t); s.gl.hide_render = light <= .01; s.glow.default_value = 1.7*light
        for i, m in enumerate(s.mist): m.at(t, i)
class Mist:
    """Soft round puff: opacity falls to nothing at its silhouette."""
    def __init__(s, p, r, op=.6, col='#e4f1f2', sq=.75):
        m, t = newmat(f'mist{len(MATS)}'); lw = t.node('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; f = t.math('POWER', t.math('SUBTRACT', 1, lw.outputs['Facing']), 2.0); q = t.node('ShaderNodeNewGeometry').outputs['Position']; n = t.noise(q, 1.6/r, 4, .7); al = t.math('MULTIPLY', t.math('MULTIPLY', f, t.step(n, .28, .66)), t.math('MULTIPLY', t.node('ShaderNodeLightPath').outputs['Is Camera Ray'], op)); e = t.node('ShaderNodeEmission'); e.inputs[0].default_value = hx(col); e.inputs[1].default_value = .92; tr = t.node('ShaderNodeBsdfTransparent'); mx = t.node('ShaderNodeMixShader'); t.set(mx.inputs[0], al); t.l.new(tr.outputs[0], mx.inputs[1]); t.l.new(e.outputs[0], mx.inputs[2]); o = t.node('ShaderNodeOutputMaterial'); t.l.new(mx.outputs[0], o.inputs[0]); s.o = sphere(r, p, m, 24, (1.25, 1, sq)); s.p = Vector(p); s.r = r; s.o.visible_shadow = s.o.visible_diffuse = s.o.visible_glossy = False
    def at(s, t, i=0): s.o.location = s.p+Vector((math.sin(t*.35+i*2)*s.r*.16, 0, math.sin(t*.5+i)*s.r*.10)); s.o.scale = [1+.06*math.sin(t*.7+i*1.3)]*3
class FogBank:
    """Low drifting sheets of sea mist, layered in depth; thin(t) opens them for a reveal."""
    def __init__(s, items, col='#dfe9e8', seed=0, foot=0):   # (x, y, z, width, height, opacity); foot: metres above the water over which a sheet melts away, so it never cuts a line into the sea
        s.L = []
        for i, (x, y, z, w, h, op) in enumerate(items):
            m, t = newmat(f'fog{seed}_{i}'); uv = t.node('ShaderNodeTexCoord').outputs['UV']; sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], uv); cv = t.node('ShaderNodeCombineXYZ'); ad = t.node('ShaderNodeVectorMath', operation='ADD'); t.set(ad.inputs[0], t.mapping(uv, (w/h*1.2, 1.5, 1))); t.set(ad.inputs[1], cv.outputs[0]); n = t.noise(ad.outputs[0], 1.5, 5, .6, .55); X, Y = sp.outputs[0], sp.outputs[1]; bell = lambda q: t.math('MULTIPLY', t.math('MULTIPLY', q, t.math('SUBTRACT', 1, q)), 4); f = t.math('MULTIPLY', t.math('POWER', bell(X), .6), t.math('POWER', bell(Y), 1.2)); f = t.math('MULTIPLY', f, t.step(n, .26, .62)); f = t.math('MULTIPLY', f, t.step(Y, (h/2-z+.35)/h, (h/2-z+.35+foot)/h)) if foot else f; v = t.node('ShaderNodeValue'); v.outputs[0].default_value = op; al = t.math('MULTIPLY', t.math('MULTIPLY', f, v.outputs[0]), t.node('ShaderNodeLightPath').outputs['Is Camera Ray']); e = t.node('ShaderNodeEmission'); e.inputs[0].default_value = hx(col); tr = t.node('ShaderNodeBsdfTransparent'); mx = t.node('ShaderNodeMixShader'); t.set(mx.inputs[0], al); t.l.new(tr.outputs[0], mx.inputs[1]); t.l.new(e.outputs[0], mx.inputs[2]); o_ = t.node('ShaderNodeOutputMaterial'); t.l.new(mx.outputs[0], o_.inputs[0]); o = mesh('fog', [(-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.location = (x, y, z); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; s.L.append((o, v.outputs[0], op, cv.inputs, x))
    def at(s, t, k=1., spread=0):
        for i, (o, v, op, c, x) in enumerate(s.L): v.default_value = op*k; c[0].default_value = t*(.035+.012*i)*(1 if i % 2 else -1); c[1].default_value = t*.02; o.location.x = x+(1 if x > 0 or (x == 0 and i % 2) else -1)*spread
class Birds:
    """White seabirds with three-part wings, gliding and flapping round slow circles."""
    def __init__(s, n, c=(0, 320, 95), r=(35, 120), size=1.5, seed=2):
        rs = random.Random(seed); w = mat('bird', '#fbf8ef', .06, .7, emit=.12); k = mat('birdtip', '#3b3f47', .1, .7); s.B = []; s.c = c
        for i in range(n):
            g = empty('bird'); g.scale = [size*rs.uniform(.8, 1.2)]*3; ink(sphere(.16, (0, 0, 0), w, 10, (.75, 2.6, .8), g), .02); W = []
            for sx in (-1, 1): a = empty('w', (sx*.08, 0, .04), g); mesh('w', [(0, -.22, 0), (sx*.75, -.30, 0), (sx*.72, .10, 0), (0, .20, 0)], [(0, 1, 2, 3)], w, parent=a); b = empty('w2', (sx*.73, 0, 0), a); mesh('w', [(0, -.30, 0), (sx*.55, -.12, 0), (0, .10, 0)], [(0, 1, 2)], w, parent=b); mesh('w', [(sx*.40, -.17, .004), (sx*.72, .02, .004), (sx*.40, -.01, .004)], [(0, 1, 2)], k, parent=b); W.append((sx, a, b))
            s.B.append((g, W, rs.uniform(*r), rs.uniform(0, 6.28), rs.uniform(-28, 30), rs.uniform(.8, 1.25), rs.choice((-1, 1))))
    def at(s, t, c=None):
        c = c or s.c
        for g, W, r, p, z, v, d in s.B:
            a = p+d*v*t*9/r; g.location = (c[0]+r*math.cos(a), c[1]+r*math.sin(a), c[2]+z+1.5*math.sin(t*.6+p)); g.rotation_euler = (0, R(-d*16), a+(math.pi if d > 0 else 0)); q = math.sin(t*7*v+p)*(.35+.65*max(0, math.sin(t*.8+p*3)))
            for sx, w1, w2 in W: w1.rotation_euler = (0, -sx*(.18+.55*q), 0); w2.rotation_euler = (0, sx*(.30-.45*q), 0)
