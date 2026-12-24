"""What makes the island alive: water that falls at the speed water falls, birds that sing, flowers that move in the air."""
from isl.island import *
from isl.storm import Droplets
from isl.act import sm
G_ = 9.81
class Fall:
    """The sheet's texture is laid out in seconds of fall instead of metres, so it leaves the lip slowly, accelerates and stretches; loose water and spray obey the same gravity."""
    def __init__(s, h, n=620, spray=520, seed=4):
        s.h = h; r = np.random.RandomState(seed); s.A = 46.
        for o in bpy.data.objects:
            if o.name.startswith('hfall'):
                me = o.data; k = len(me.vertices); co = np.empty(k*3, np.float32); me.vertices.foreach_get('co', co); drop = np.maximum(0, FALL_Z+1.2-co[2::3]); kk = np.repeat(np.arange(46)/45, 27); tau = np.sqrt(2*drop/G_)+np.minimum(kk, .12)*4; uv = me.uv_layers[0].data; li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); u = np.empty(len(li)*2, np.float32); uv.foreach_get('uv', u); u[1::2] = tau[li]*s.A; uv.foreach_set('uv', u); me.update()
        s.T = math.sqrt(2*FALL_Z/G_); s.x = r.uniform(-1, 1, n); s.x = np.sign(s.x)*np.abs(s.x)**.6*13.5; s.p = r.uniform(0, 1, n); s.r = r.uniform(.07, .22, n)*np.where(r.rand(n) < .12, 1.6, 1); s.o = r.uniform(.3, 3.2, n); s.w = r.uniform(-1, 1, n); s.d = Droplets(n, '#f2fafa', .30, seed)
        a = r.uniform(0, 6.283, spray); s.sx = r.uniform(-20, 20, spray); s.v = np.stack([np.cos(a)*r.uniform(1, 6, spray), -np.abs(np.sin(a))*r.uniform(2, 11, spray), r.uniform(5, 15, spray)], 1); s.sp = r.uniform(0, 1, spray); s.sr = r.uniform(.06, .22, spray); s.b = Droplets(spray, '#f4fbfb', .34, seed+1); s.mz = [m.p.copy() for m in h.mist]
    def at(s, t):
        s.h.flow.inputs[1].default_value = -t*s.A; u = (s.p+t/s.T) % 1; tau = u*s.T; z = FALL_Z+.6-.5*G_*tau**2; y0 = s.h.yl-6.5; y = y0+(s.h.yf-5.5-y0)*u-s.o*np.minimum(1, u*3); P = np.stack([s.x*(1+.12*u)+s.w*u*.8, y, z], 1); V = np.stack([0*z, 0*z-1.5, -G_*tau-1], 1); s.d.set(P, s.r*np.clip(u*8, 0, 1)*np.clip((z+1)/3, 0, 1), V, .16, 6.5)
        T = 2*s.v[:, 2]/G_; q = ((s.sp+t/T) % 1)*T; P = np.stack([s.sx+s.v[:, 0]*q, s.h.yf-7.5+s.v[:, 1]*q, s.v[:, 2]*q-.5*G_*q*q-.2], 1); V = s.v.copy(); V[:, 2] -= G_*q; s.b.set(P, s.sr*np.clip(q*6, 0, 1), V, .05, 1.6)
        for i, m in enumerate(s.h.mist): m.o.location = s.mz[i]+Vector((math.sin(t*.35+i*2)*2.2, -1.2*math.sin(t*.27+i), 1.6*math.sin(t*.5+i*1.7)))
# ---------------------------------------------------------------- flowers
def petal(L, W, n=7, m=5, cup=.22, curl=.35, ruff=.05, seed=0):
    V = []; F = []
    for i in range(n):
        u = i/(n-1); w = W*math.sin(math.pi*min(1, u*.86+.10))**.75
        for j in range(m): v = 2*j/(m-1)-1; V.append((v*w, u*L*(1-.10*v*v), cup*u*L+.18*W*v*v-curl*L*u**2.6+ruff*L*u*u*math.sin(v*5+seed+u*4)))
    for i in range(n-1):
        for j in range(m-1): a = i*m+j; F.append((a, a+1, a+m+1, a+m))
    return V, F
def petalmat(name, tip, base, L):
    if name in MATS: return MATS[name]
    m, t = newmat(name); sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], t.node('ShaderNodeTexCoord').outputs['Object']); y = t.math('DIVIDE', t.math('ADD', sp.outputs[1], t.math('MULTIPLY', t.noise(t.mapping(t.node('ShaderNodeTexCoord').outputs['Object'], (22/L*.1, 2/L*.1, 1)), 6, 3, .4), L*.18)), L); c = t.ramp(y, [(.12, hx(base)), (.42, hx(tip)), (1, tuple(min(1, x*1.25+.03) for x in hx(tip)[:3]))]); q = t.node('ShaderNodeBsdfPrincipled'); t.set(q.inputs['Base Color'], c); q.inputs['Roughness'].default_value = .55; tr = t.node('ShaderNodeBsdfTranslucent'); t.set(tr.inputs[0], c); mx = t.node('ShaderNodeMixShader'); mx.inputs[0].default_value = .35; t.l.new(q.outputs[0], mx.inputs[1]); t.l.new(tr.outputs[0], mx.inputs[2]); finish(t, mx.outputs[0]); return m
def hibiscus(parent, loc, face, size=.16, tip='#e5304c', base='#7d0f2c', open_=1.):
    g = empty('hib', loc, parent); g.rotation_mode = 'XYZ'; g.rotation_euler = Vector(face).to_track_quat('Z', 'Y').to_euler(); m = petalmat('pet'+tip, tip, base, size)
    for i in range(5): V, F = petal(size, size*.50, seed=i*1.7, curl=.42*open_, cup=.55-.30*open_); o = mesh('petal', V, F, m, smooth=True, parent=g); o.rotation_euler = (0, 0, i*1.2566); o.location = (0, 0, .002*i); ink(o, .0022)
    tube([(0, 0, 0), (0, .01, size*.35), (.005, .02, size*.78)], [size*.045, size*.035, size*.03], mat('stamen', '#ffd27a', .1, .5), 7, g)
    for i in range(12): a = i*2.4; k = .45+.5*i/12; sphere(size*.035, (size*.075*math.cos(a), .015*k+size*.075*math.sin(a), size*k*.85), mat('pollen', '#ffc21f', .1, .6), 6, parent=g)
    return g
def plumeria(parent, loc, face, size=.09):
    g = empty('plu', loc, parent); g.rotation_euler = Vector(face).to_track_quat('Z', 'Y').to_euler(); m = petalmat('petwhite', '#fff6e8', '#ffb81c', size)
    for i in range(5): V, F = petal(size, size*.36, curl=.22, cup=.34, ruff=.01); o = mesh('petal', V, F, m, smooth=True, parent=g); o.rotation_euler = (0, .16, i*1.2566); ink(o, .0018)
    return g
def leaf(parent, loc, d, L=.24, W=.065, col='#3f8a34'):
    V, F = petal(L, W, 9, 5, .06, .30, 0); g = empty('leaf', loc, parent); g.rotation_euler = Vector(d).to_track_quat('Y', 'Z').to_euler(); o = mesh('lf', V, F, mat('leafg'+col, col, .3, .38, scale=9, rnd=.2, trans=.30), smooth=True, parent=g); ink(o, .0022); return g
class Spray_:
    """A flowering branch: wood, leaves, blossoms, all stirring in the same breath of wind."""
    def __init__(s, pts, parent, seed=1, nl=26, blooms=5, kind='hib', leafL=.24):
        r = random.Random(seed); P = [Vector(p) for p in pts]; ink(tube(P, [.045*(1-.75*i/len(P)) for i in range(len(P))], mat('bark', '#6d4a34', .45, .9, scale=14, rnd=.3), 9, parent), .004); s.g = []
        def on(u): q = u*(len(P)-1); i = min(len(P)-2, int(q)); return P[i].lerp(P[i+1], q-i), (P[i+1]-P[i]).normalized()
        for i in range(nl):
            u = .06+.94*(i+.5)/nl; p, d = on(u); a = i*2.4; e = d.orthogonal().normalized(); e = e*math.cos(a)+d.cross(e)*math.sin(a); s.g.append((leaf(parent, p, d*.55+e+Vector((0, 0, .12)), leafL*r.uniform(.75, 1.15), .28*leafL*r.uniform(.9, 1.15), r.choice(('#3f8a34', '#57a23a', '#2f6f35'))), r.uniform(0, 6), 1.))
        cols = (('#e5304c', '#7d0f2c'), ('#f0508c', '#8d1746'), ('#ff8a3c', '#b32a1c'), ('#ffd23c', '#c4381e'))
        for i in range(blooms):
            u = (i+.6)/(blooms+.2); p, d = on(u); f = Vector((r.uniform(-.5, .5), -1, r.uniform(-.05, .55))); p = p+Vector((r.uniform(-.05, .05), -.05, r.uniform(-.11, .11)))
            if kind == 'hib': c = cols[(i+seed) % 4]; g = hibiscus(parent, p, f, r.uniform(.12, .165), *c)
            else:
                g = empty('clus', p, parent)
                for j in range(5): a = j*1.2566; plumeria(g, (.085*math.cos(a), -.03-.02*(j % 2), .085*math.sin(a)), (.6*math.cos(a), -1, .6*math.sin(a)), r.uniform(.07, .09))
            s.g.append((g, r.uniform(0, 6), .55))
        s.r0 = [q[0].rotation_euler.copy() for q in s.g]
    def at(s, t):
        w = .55+.45*math.sin(t*.9)*math.sin(t*.37+1)
        for (g, p, k), r in zip(s.g, s.r0): g.rotation_euler = (r[0]+k*w*(.06*math.sin(t*2.3+p)+.03*math.sin(t*5.1+p*2)), r[1]+k*w*.05*math.sin(t*1.9+p*1.3), r[2]+k*w*.05*math.sin(t*2.7+p))
def bloom_mesh(h, n=900, seed=6):
    """Flowering trees and vines over the slopes: one mesh, thousands of blossoms, big enough to colour the island from the sea."""
    r = np.random.RandomState(seed); tv = [(0, 0, 0)]; tf = []
    for i in range(5): a = i*1.2566; o = len(tv); tv += [(.55*math.cos(a-.42), .55*math.sin(a-.42), .16), (1.0*math.cos(a), 1.0*math.sin(a), .10), (.55*math.cos(a+.42), .55*math.sin(a+.42), .16)]; tf.append((0, o, o+1, o+2))
    tv = np.array(tv); M = [mat('bl'+c, c, .15, .6, rnd=.15, emit=.05) for c in ('#e8344f', '#f56aa0', '#ff9a3a', '#ffd84a', '#fff3e0', '#b65ad0')]; V = []; F = []; I = []; o = 0
    z = h.V[h.F][:, :, 2].mean(1); P0, _ = h.pick((h.mi == 2), n); P1, _ = h.pick((h.mi == 0) & (z > 7), n//2); dg = bpy.context.evaluated_depsgraph_get(); P = []; N = []
    for k_, c in enumerate(np.concatenate([P0, P1])):      # settle every cluster on the leaves that are actually there
        d = Vector((0, .55, -1) if k_ < n else (0, 1, -.35)).normalized(); ok, q, nn, *_ = bpy.context.scene.ray_cast(dg, Vector(c)-d*45, d, distance=60)
        if ok and q.z > 2.5 and not (abs(q.x) < 30 and q.y > 372): P.append(q[:]); N.append(nn[:])
    for c, nn in zip(P, N):
        if c[2] < 2.2 or h.keep(c): continue
        k = r.randint(6); up = Vector(nn)*.5+Vector((0, -.45, .8)); big = r.uniform(1.2, 2.6)
        for _ in range(r.randint(9, 20)):
            q = r.normal(0, 1, 3); q /= np.linalg.norm(q)+1e-6; q[2] = abs(q[2]); q[1] = -abs(q[1])*.8; e = (Vector(q)+up*.4).normalized(); R3 = np.array(e.to_track_quat('Z', 'Y').to_matrix()); V.append((tv*r.uniform(.24, .46))@R3.T+np.array(c)+q*big*np.array([1, 1, .75])-np.array(nn)*big*.35); F += [tuple(o+i for i in f) for f in tf]; I += [k]*len(tf); o += len(tv)
    print('blossoms', len(P), flush=True); return mesh('blossoms', np.concatenate(V).tolist(), F, M, I)
# ---------------------------------------------------------------- birds
class Songbird:
    """Perched parrot-kin: quick head turns, a beak that opens on every note, throat, tail and wings that work with it. notes = [(start, length), ...]"""
    def __init__(s, parent, loc, yaw, notes, col=('#e23b2e', '#ffc72e', '#1f7fd0'), size=1., seed=0):
        s.n = notes; s.sd = seed; b, y, w = col; C = lambda c: mat('fea'+c, c, .30, .6, scale=16, rnd=.10); g = s.g = empty('bird', loc, parent); g.rotation_euler = (0, 0, R(yaw)); g.scale = [size]*3; s.l = Vector(loc); s.y = yaw; k = .0032; s.b = empty('bb', (0, 0, .055), g)      # faces -Y
        prof = [(.004, -.115), (.034, -.095), (.058, -.045), (.066, .005), (.058, .055), (.040, .095), (.030, .115)]; zz = np.linspace(-.115, .115, 26); prof = [(float(np.interp(z, [p_[1] for p_ in prof], [p_[0] for p_ in prof]))*1.0, float(z)) for z in zz]; ra = np.convolve(np.pad([p_[0] for p_ in prof], 2, 'edge'), np.ones(5)/5, 'valid'); prof = [(float(a_), z_) for a_, (_, z_) in zip(ra, prof)]; prof = [(.003, -.119)]+prof; t_ = ink(lathe(prof, C(b), 40, s.b), k); t_.location = (0, .0, .085); t_.scale = (1, 1.02, 1); bl = sphere(.052, (0, -.0235, .082), C(y), 40, (.93, .98, 1.50), s.b)
        s.h = empty('bh', (0, -.010, .205), s.b); ink(sphere(.056, (0, -.004, .022), C(b), 20, (1, 1.04, 1), s.h), k); cap = sphere(.050, (0, .006, .036), C(w), 16, (.95, 1.0, 1.0), s.h)
        for i in range(4): ln = .085-.012*i; o = tube([(0, .008+.013*i, .066), (0, .030+.018*i, .066+ln*.75), (0, .062+.02*i, .066+ln)], [.0075, .0085, .002], C(w if i % 2 else y), 6, s.h); ink(o, .0022); s.cr = getattr(s, 'cr', [])+[o]
        for sx in (-1, 1): sphere(.0250, (sx*.034, -.036, .031), mat('eyew', '#ffffff', flat=True), 14, (.55, .72, 1), s.h).rotation_euler = (0, 0, sx*.65); sphere(.0170, (sx*.0405, -.0475, .031), mat('inkface', INK_, flat=True), 12, (.6, .6, 1), s.h).rotation_euler = (0, 0, sx*.65); sphere(.0052, (sx*.0435, -.0600, .0385), mat('eyew', '#ffffff', flat=True), 8, parent=s.h)
        bk = mat('beak', '#2e2a2c' if seed % 2 == 0 else '#f7a52b', .15, .35); s.u = empty('bu', (0, -.050, .018), s.h); ink(tube([(0, .004, .002), (0, -.026, .006), (0, -.046, -.010), (0, -.049, -.027)], [.0225, .0200, .0115, .0015], bk, 10, s.u), .0026); s.d = empty('bd', (0, -.050, .004), s.h); ink(tube([(0, .004, 0), (0, -.024, -.004), (0, -.038, -.003)], [.0165, .0125, .002], bk, 9, s.d), .0024); sphere(.0062, (0, -.012, .003), mat('tongue', '#e8607a', flat=True), 8, (1, 1.7, .5), s.d)
        s.w = []
        for sx in (-1, 1):
            a = empty('bw', (sx*.052, .000, .130), s.b)
            for j, (c, L, z, wd) in enumerate(((w, .185, .004, .036), (y, .135, .009, .034), (b, .085, .013, .033))): V, F = petal(L, wd, 8, 5, 0, .0, 0); V = [(sx*(.010+.16*wd*0+q*.0+z+.010*math.cos(x/wd*1.4)), .010+x*.95+.18*yv, -yv*.92) for x, yv, q in V]; o = mesh('wing', V, F, C(c), smooth=True, parent=a); sl = o.modifiers.new('t', 'SOLIDIFY'); sl.thickness = .004; q = o; ink_ = None
            s.w.append((sx, a))
        s.t = empty('bt', (0, .040, .010), s.b)
        for j, (x, c, L) in enumerate(((-.016, w, .20), (.016, w, .20), (-.008, y, .235), (.008, b, .27))): V, F = petal(L, .0145, 7, 3, 0, .08, 0); o = mesh('tail', [(p+x, q*.42, -q*.9-r_*.3) for p, q, r_ in V], F, C(c), smooth=True, parent=s.t); sl = o.modifiers.new('t', 'SOLIDIFY'); sl.thickness = .003
        for sx in (-1, 1):
            for dx in (-.010, 0, .010): tube([(sx*.022, .006, .070), (sx*.024+dx, -.004, .022), (sx*.024+dx*1.4, -.024, .012), (sx*.024+dx*1.4, -.034, -.008)], .0042, mat('claw', '#5a4a44', .2, .6), 5, g)
    def voice(s, t): return max([sm(t, a, .035)*(1-sm(t, a+d-.05, .06)) for a, d in s.n] or [0])
    def at(s, t):
        v = s.voice(t); q = s.sd; k = sum(sm(t, a-.10, .10)*(1-sm(t, a+d, .16)) for a, d in s.n); k = min(1, k); T = [.0, .85, 1.55, 2.6, 3.3, 4.25, 5.2, 6.1]; yaw = -10; tl = 0
        for i, a in enumerate(T): r = random.Random(q*31+i); m = sm(t, a+.23*q % .6, .11); yaw += (r.uniform(-38, 38)-yaw)*m; tl += (r.uniform(-14, 14)-tl)*m      # birds look in jerks, then hold
        s.h.rotation_euler = (R(-15*k-5*v), R(tl*(1-.6*k)), R(yaw*(1-.45*k))); s.h.location = (0, -.010-.006*k, .205+.010*k); s.u.rotation_euler = (R(-15*v), 0, 0); s.d.rotation_euler = (R(40*v), 0, 0); br = math.sin(t*5.2+q)*.012
        s.b.scale = (1+br+.05*k, 1+br+.06*k, 1); s.b.rotation_euler = (R(-6-7*k+1.2*math.sin(t*1.3+q)), R(1.5*math.sin(t*1.7+q)), 0); s.t.rotation_euler = (R(8*k+9*v+3*math.sin(t*2.1+q)), 0, 0)
        for sx, a in s.w: a.rotation_euler = (0, R(-sx*(3+7*k+5*v)), 0)
        for i, c in enumerate(s.cr): c.rotation_euler = (R(22-34*k-3*i), 0, 0)
INK_ = '#15110f'
class Parrots:
    """Bright birds on the wing: a loose group on a curved course, each with its own beat. path(t) gives the centre."""
    def __init__(s, n, path, size=1., seed=3, spread=(4, 6, 2.4)):
        r = random.Random(seed); s.path = path; s.B = []; cols = (('#e23b2e', '#ffc72e', '#1f7fd0'), ('#1fa884', '#ffd23c', '#1c5fc4'), ('#ffb52e', '#1f7fd0', '#1c4fae'))
        for i in range(n):
            b, y, w = cols[i % 3]; C = lambda c: mat('fea'+c, c, .30, .6, scale=16, rnd=.10); g = empty('parrot'); g.scale = [size*r.uniform(.88, 1.12)]*3; ink(sphere(.16, (0, 0, 0), C(b), 14, (.80, 2.1, .85), g), .016); ink(sphere(.13, (0, .36, .05), C(b), 14, (1, 1, 1), g), .016); tube([(0, .46, .05), (0, .55, .03), (0, .57, -.03)], [.055, .04, .005], mat('beak', '#2e2a2c', .15, .35), 7, g)
            for j, (x, c, L) in enumerate(((-.05, w, .75), (.05, w, .75), (0, y, 1.0))): mesh('tl', [(x-.045, -.24, 0), (x+.045, -.24, 0), (x+.02, -.24-L, .02), (x-.02, -.24-L, .02)], [(0, 1, 2, 3)], C(c), parent=g)
            W = []
            for sx in (-1, 1):
                a = empty('pw', (sx*.10, .05, .06), g); mesh('w1', [(0, .16, 0), (sx*.48, .22, .02), (sx*.46, -.20, 0), (0, -.24, 0)], [(0, 1, 2, 3)], C(b), parent=a); mesh('w1', [(0, -.20, .004), (sx*.46, -.17, .004), (sx*.44, -.36, 0), (0, -.36, 0)], [(0, 1, 2, 3)], C(y), parent=a); q = empty('pw2', (sx*.47, 0, .01), a)
                V = [(0, .22, 0), (sx*.30, .16, 0), (sx*.62, -.10, 0), (sx*.60, -.30, 0), (sx*.40, -.30, 0), (sx*.34, -.38, 0), (sx*.16, -.33, 0), (0, -.36, 0)]; mesh('w2', V, [tuple(range(8))], C(w), parent=q); W.append((sx, a, q))
            s.B.append((g, W, Vector([r.uniform(-d, d) for d in spread]), r.uniform(0, 6.28), r.uniform(3.0, 3.7)))
    def at(s, t):
        for g, W, off, p, hz in s.B:
            T = t+off.y*.03; c = Vector(s.path(T)); v = (Vector(s.path(T+.05))-c); a = (Vector(s.path(T+.35))-Vector(s.path(T+.3)))-v; ph = t*hz*6.283+p; g.location = c+off+Vector((.4*math.sin(t*.9+p), 0, .28*math.sin(t*1.3+p)-.07*math.sin(ph))); yw = math.atan2(-v.x, v.y); g.rotation_euler = (math.atan2(v.z, math.hypot(v.x, v.y)), max(-.7, min(.7, 18*a.x)), yw); q = math.sin(ph); q2 = math.sin(ph-1.0)
            for sx, w1, w2 in W: w1.rotation_euler = (0, -sx*(.10+.72*q), 0); w2.rotation_euler = (0, -sx*(-.10+.62*q2), 0)
class Butterfly:
    def __init__(s, path, col='#ff9a2e', seed=0, size=.07):
        s.p = path; s.sd = seed; s.g = empty('fly'); s.g.scale = [size]*3; m = mat('bf'+col, col, .15, .5, trans=.3); k = mat('bfk', '#2a1a14', .1, .6); ink(sphere(.11, (0, 0, 0), k, 8, (.7, 3.4, .7), s.g), .01); s.w = []
        for sx in (-1, 1): a = empty('fw', (0, 0, 0), s.g); mesh('fw', [(0, .25, 0), (sx*.55, .95, 0), (sx*1.05, .85, 0), (sx*.95, .25, 0), (0, 0, 0)], [(0, 1, 2, 3, 4)], m, parent=a); mesh('fw', [(0, .05, 0), (sx*.80, .10, 0), (sx*.75, -.50, 0), (sx*.35, -.72, 0), (0, -.2, 0)], [(0, 1, 2, 3, 4)], m, parent=a); mesh('fk', [(sx*.55, .95, .006), (sx*1.05, .85, .006), (sx*.97, .35, .006), (sx*.86, .74, .006)], [(0, 1, 2, 3)], k, parent=a); s.w.append((sx, a))
    def at(s, t):
        c = Vector(s.p(t)); v = Vector(s.p(t+.08))-c; k = math.sin(t*2*math.pi*5.5+s.sd); s.g.location = c+Vector((0, 0, .012*k)); s.g.rotation_euler = (.35, .2*math.sin(t*3), math.atan2(-v.x, v.y))
        for sx, a in s.w: a.rotation_euler = (0, -sx*(.55+.75*k), 0)
