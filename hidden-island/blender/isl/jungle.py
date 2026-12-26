"""Inside the island: a forest floor with a trail, giant trees, the things that live there, and a fire to sit round. Metres; the trail runs along y, people walk towards -y."""
from isl.shore import *; from isl.storm import Droplets
V3 = lambda *a: Vector(a)
KIT = lambda: sorted(RF.kit().objects, key=lambda o: o.name)
class Trail:      # what Gait needs: a along the walk (towards -y), b across it
    def __init__(s, bank=1., amp=.35, wide=1.7, seed=0): s.k = bank; s.amp = amp; s.wd = wide; s.sd = seed
    def h(s, x, y): return s.amp*nfbm(np.asarray(x, float), np.asarray(y, float), .16, 5+s.sd, 3)+.05*nfbm(np.asarray(x, float), np.asarray(y, float), 1.1, 9, 2)+s.k*(1.6*smooth(np.abs(x-s.mid(y)), s.wd, s.wd+5.)+.05*np.maximum(0, np.abs(x)-6))
    def mid(s, y): return .9*np.sin(np.asarray(y, float)*.16+s.sd)
    def z(s, x, y): return float(s.h(np.array([[x]]), np.array([[y]]))[0, 0])
    def w(s, a, b, z=0.): return Vector((b, -a, z))
    def g(s, a, b): return s.z(b, -a)
    def yaw(s, da, db): return math.degrees(math.atan2(db, da))
    u = Vector((0, -1, 0)); v = Vector((1, 0, 0))
def floor(tr, x0, x1, y0, y1, step=.22):
    X, Y = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step), indexing='ij'); n, k = X.shape; V = np.stack([X, Y, tr.h(X, Y)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n-1), np.arange(k-1), indexing='ij'); a = (i*k+j).ravel(); m, t = newmat('jfloor'); p = t.node('ShaderNodeNewGeometry').outputs['Position']; b = t.node('ShaderNodeBsdfPrincipled'); q = t.math('ADD', t.math('MULTIPLY', t.noise(p, .8, 5, .6), .6), t.math('MULTIPLY', t.noise(p, 7, 4, .6), .4)); t.set(b.inputs['Base Color'], t.ramp(q, [(.32, hx('#2e2114')), (.46, hx('#5a4326')), (.58, hx('#6f6a2f')), (.72, hx('#5d7a30'))])); b.inputs['Roughness'].default_value = .9; u = t.node('ShaderNodeBump'); u.inputs['Strength'].default_value = .6; u.inputs['Distance'].default_value = .05; t.set(u.inputs['Height'], t.noise(p, 14, 4, .6)); t.l.new(u.outputs[0], b.inputs['Normal']); finish(t, b.outputs[0])
    return mesh('jfloor', V, np.stack([a, a+k, a+k+1, a+1], 1), m, smooth=True)
def barkmat():
    if 'jbark' in MATS: return MATS['jbark']
    m, t = newmat('jbark'); g = t.node('ShaderNodeNewGeometry'); p = g.outputs['Position']; z = t.node('ShaderNodeSeparateXYZ'); t.set(z.inputs[0], g.outputs['Normal']); b1 = t.noise(t.mapping(p, (3.2, 3.2, .5)), 1, 6, .6, .5); b2 = t.noise(p, .7, 5, .6); c = t.ramp(b1, [(.30, hx('#2b1c14')), (.48, hx('#5e432d')), (.62, hx('#8a6a48')), (.78, hx('#a98d64'))]); ms = t.step(t.math('ADD', t.math('MULTIPLY', z.outputs[2], .7), b2), .52, .66); c = t.mix(ms, c, t.ramp(b2, [(.4, hx('#38551f')), (.7, hx('#7d9a3a'))])); b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], c); b.inputs['Roughness'].default_value = .85; u = t.node('ShaderNodeBump'); u.inputs['Strength'].default_value = .8; u.inputs['Distance'].default_value = .08; t.set(u.inputs['Height'], b1); t.l.new(u.outputs[0], b.inputs['Normal']); finish(t, b.outputs[0]); return m
def fallbark():      # bark for a trunk that moves: the pattern travels with the wood, wet and dark, moss only in patches
    m, t = newmat('fbark'); o = t.node('ShaderNodeTexCoord'); p = o.outputs['Object']; z = t.node('ShaderNodeSeparateXYZ'); t.set(z.inputs[0], o.outputs['Normal']); b1 = t.noise(t.mapping(p, (5.5, 5.5, .8)), 1, 6, .65, .6); b2 = t.noise(p, 1.5, 6, .65); c = t.ramp(b1, [(.32, hx('#150e0a')), (.46, hx('#3d2b1e')), (.60, hx('#66503a')), (.76, hx('#8a7458'))]); ms = t.step(t.math('ADD', t.math('MULTIPLY', z.outputs[0], .16), b2), .56, .66); c = t.mix(ms, c, t.ramp(b1, [(.35, hx('#1f3015')), (.68, hx('#4d6430'))])); b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], c); b.inputs['Roughness'].default_value = .5; u = t.node('ShaderNodeBump'); u.inputs['Strength'].default_value = 1.; u.inputs['Distance'].default_value = .10; t.set(u.inputs['Height'], b1); t.l.new(u.outputs[0], b.inputs['Normal']); finish(t, b.outputs[0]); return m
def giant(x, y, z, r, h, seed):      # a tree as wide as a room, standing on its own roots
    q = np.random.RandomState(seed); nr = q.randint(5, 8); ph = q.uniform(0, 6.28, nr); sz = q.uniform(.6, 1.3, nr); ln = q.uniform(-.05, .05, 2); A = np.linspace(0, 2*math.pi, 73)[:-1]; Z = np.concatenate([np.linspace(-.6, 4, 22), np.linspace(4, h, 14)[1:]]); V = []
    for zz in Z:
        k = max(0, 1-zz/3.8)**2.1; R_ = r*(1-.32*zz/h)*np.ones(72)
        for p, s_ in zip(ph, sz): d = np.angle(np.exp(1j*(A-p-.25*math.sin(zz*1.3+p)))); R_ = R_+r*1.9*s_*k*np.exp(-(d/(.15+.12*(1-k)))**2)+r*.10*np.exp(-(d/.2)**2)
        R_ = R_*(1+.05*nfbm((np.cos(A)*3)[None], np.sin(A)[None]*3+zz*.5, 1., seed, 3)[0]); V += [(x+ln[0]*zz+a*b, y+ln[1]*zz+c*b, z+zz) for a, c, b in zip(np.cos(A), np.sin(A), R_)]
    F = [(i*72+j, i*72+(j+1) % 72, (i+1)*72+(j+1) % 72, (i+1)*72+j) for i in range(len(Z)-1) for j in range(72)]; return ink(mesh('giant', V, F, barkmat(), smooth=True), .03)
def vines(P, seed=1):
    r = random.Random(seed); m = mat('jvine', '#4d5a26', .4, .7, scale=4, rnd=.2)
    for x, y, z, l in P: dx, dy = r.uniform(-.5, .5), r.uniform(-.5, .5); tube([(x+dx*u*u+.10*math.sin(u*7+x), y+dy*u*u, z-l*u) for u in np.linspace(0, 1, 12)], [.030]*11+[.012], m, 6)
def woods(tr, y0, y1, seed=4, half=15, clear=lambda x, y: False, n=520, trees=16, bush=1.):
    p = RF.Plant(seed); r = p.r; T = []
    for i in range(trees*30):
        if len(T) >= trees: break
        x, y = r.uniform(-half, half), r.uniform(y0, y1); d = abs(x-float(tr.mid(y)))
        if d < tr.wd+1.9 or y < y0+5.5 or clear(x, y) or any(math.hypot(x-a, y-b) < 3.6 for a, b in T): continue
        T.append((x, y)); giant(x, y, tr.z(x, y), r.uniform(.55, 1.15), r.uniform(16, 22), int(seed*100+i))
    for i in range(int(n*bush)):
        x, y = r.uniform(-half, half), r.uniform(y0, y1); d = abs(x-float(tr.mid(y)))
        if d < tr.wd-.1 or clear(x, y): continue
        z = tr.z(x, y); u = r.rand(); near = d < tr.wd+1.2
        if y < y0+5 and not near and d < tr.wd+4.5: near = True
        if near: p.put((x, y, z), [RF.FERN, RF.FERN, 6, 7, 8], r.uniform(.22, .48))
        else: p.put((x, y, z), [RF.FERN, 6, 7, 8] if u < .58 else ([0, 1, 2, 3, 4, 5] if u < .9 and d > tr.wd+4.2 and y > y0+7 else ([RF.FERN, 7, 8] if u < .9 else RF.ROCK)), r.uniform(.6, 1.25) if u < .58 else (r.uniform(.7, 1.25) if u < .9 else r.uniform(.3, .8)))
    for i in range(int(130*bush)):      # the roof
        x, y = r.uniform(-half, half), r.uniform(y0, y1); p.put((x, y, r.uniform(11, 16)), [RF.BLOB, RF.BLOB, RF.DOME[0], RF.DOME[1]], r.uniform(1.6, 3.0), None, .5)
    p.done(); vines([(r.uniform(-7, 7), r.uniform(y0, y1), r.uniform(8, 11), r.uniform(3, 6.5)) for _ in range(26)], seed); return T
def shafts(L, col='#ffe0a0', k=.20, power=.6):
    m, t = newmat(f'jshaft{len(MATS)}'); uv = t.node('ShaderNodeTexCoord').outputs['UV']; sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], uv); f = t.math('MULTIPLY', t.math('SINE', t.math('MULTIPLY', sp.outputs[0], math.pi)), t.math('SINE', t.math('MULTIPLY', sp.outputs[1], math.pi))); e = t.node('ShaderNodeEmission'); e.inputs[0].default_value = hx(col); e.inputs[1].default_value = power; tr = t.node('ShaderNodeBsdfTransparent'); mx = t.node('ShaderNodeMixShader'); t.set(mx.inputs[0], t.math('MULTIPLY', t.math('POWER', f, 1.4), k)); t.l.new(tr.outputs[0], mx.inputs[1]); t.l.new(e.outputs[0], mx.inputs[2]); o = t.node('ShaderNodeOutputMaterial'); t.l.new(mx.outputs[0], o.inputs[0]); m['e'] = 1
    for a, b, w in L:
        a, b = Vector(a), Vector(b); s_ = Vector((1, .15, 0)).normalized(); o = mesh('shaft', [a-s_*w*.7, a+s_*w*.7, b+s_*w, b-s_*w], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.visible_shadow = False
    return e.inputs[1]
# ---------------------------------------------------------------- what lives here
def eyemat(name='jeye'):
    """The mark itself: dot, ring, almond. Glows by its own light, as cats' eyes seem to."""
    m, t = newmat(name); p = t.node('ShaderNodeTexCoord').outputs['Object']; s_ = t.node('ShaderNodeSeparateXYZ'); t.set(s_.inputs[0], p); r = t.math('SQRT', t.math('ADD', t.math('POWER', s_.outputs[0], 2), t.math('POWER', s_.outputs[2], 2))); fib = t.noise(t.mapping(p, (30, 1, 30)), 1, 3); rr = t.math('ADD', r, t.math('MULTIPLY', t.math('SUBTRACT', fib, .5), .05)); c = t.ramp(rr, [(.0, hx('#050302')), (.205, hx('#050302')), (.225, hx('#ffd45a')), (.44, hx('#f08a1c')), (.475, hx('#0d0705')), (.565, hx('#0d0705')), (.60, hx('#e9d9a8')), (.98, hx('#b79a5e'))]); b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], c); b.inputs['Roughness'].default_value = .08; t.set(b.inputs['Emission Color'], c); b.inputs['Emission Strength'].default_value = 0; o = t.node('ShaderNodeOutputMaterial'); t.l.new(b.outputs[0], o.inputs[0]); return m, b.inputs['Emission Strength']
class Watcher:
    """A moss-covered thing the size of a melon. Eye shut, it is a stone or a fruit; eye open, it is the mark on the sign."""
    def __init__(s, loc, yaw=0, size=1., glow=.0, seed=0, arms=True):
        s.root = empty('watcher', loc); s.root.rotation_euler = (0, 0, R(yaw)); s.root.scale = [size]*3; r = random.Random(seed); s.ph = r.uniform(0, 6); s.b = empty('wb', (0, 0, .30), s.root); mo = mat('wmoss', '#5f7a2a', .55, .95, scale=9, rnd=.25); sk = mat('wskin', '#4a3a2a', .4, .7, scale=7)
        A = []; n = 26; m_ = 40      # shaggy round body
        for i in range(n+1):
            th = math.pi*i/n
            for j in range(m_): f = 2*math.pi*j/m_; k = .30*(1+.05*math.sin(5*f+seed)*math.sin(th)+.035*math.sin(9*f+7*th)); A.append((k*math.sin(th)*math.cos(f), k*.92*math.sin(th)*math.sin(f), k*(.95 if th < 1.57 else .86)*math.cos(th)))
        F = [(i*m_+j, (i+1)*m_+j, (i+1)*m_+(j+1) % m_, i*m_+(j+1) % m_) for i in range(n) for j in range(m_)]; ink(mesh('wbody', A, F, mo, smooth=True, parent=s.b), .010)
        V = []; F = []      # blades
        for k in range(420):
            th = r.uniform(.05, 2.3); f = r.uniform(0, 6.283); d = Vector((math.sin(th)*math.cos(f), math.sin(th)*math.sin(f), math.cos(th)))
            if d.y < -.55 and abs(d.z) < .62: continue
            o = d*.285; sd = d.cross(Vector((r.uniform(-1, 1), r.uniform(-1, 1), .3))).normalized()*r.uniform(.010, .020); l = r.uniform(.06, .15); tip = o+d*l+Vector((0, 0, -.45*l)); i = len(V); V += [o-sd, o+sd, o+d*l*.6+sd*.6, tip]; F += [(i, i+1, i+2), (i, i+2, i+3)]
        mesh('wfur', V, F, mat('wleaf', '#86a03a', .5, .8, scale=8, rnd=.5, trans=.25), parent=s.b)
        for k in range(r.randint(1, 3)): x = r.uniform(-.12, .12); y = r.uniform(-.05, .1); tube([(x, y, .26), (x*1.3, y, .36+.03*k)], [.010, .006], mat('wstem', '#d8cfae', .2, .6), 6, s.b); lathe([(.001, .05), (.03, .045), (.048, .015), (.045, .005), (.001, .012)], mat('wcap', '#c9502e', .3, .5), 14, s.b, (x*1.3, y, .35+.03*k))
        s.eye = empty('we', (0, -.155, .02), s.b); s.eye.scale = [.185]*3; m, s.g = eyemat(f'jeye{len(MATS)}'); sphere(1., (0, 0, 0), m, 36, parent=s.eye); s.glow = glow; ld = mat('wlid', '#55702a', .5, .9, scale=9); s.lid = []
        for up in (1, -1):
            V = []; n = 14
            for i in range(n+1):
                for j in range(25): a = math.pi*i/n; b = math.pi/2*j/24*1.04; V.append((1.05*math.cos(a), -1.05*math.sin(a)*math.cos(b), up*1.05*math.sin(a)*math.sin(b)))
            o = mesh('wl', V, [(i*25+j, (i+1)*25+j, (i+1)*25+j+1, i*25+j+1) for i in range(n) for j in range(24)], ld, smooth=True, parent=empty('wlj', (0, -.155, .02), s.b)); o.parent.scale = [.185]*3; q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = .10; s.lid.append((o.parent, up))
        if arms:
            for sd in (-1, 1):
                tube([(sd*.24, -.05, -.06), (sd*.40, -.16, -.10), (sd*.33, -.30, -.27)], [.026, .021, .017], sk, 8, s.b)
                for k in range(4): x = sd*(.33+.045*(k-1.5)); tube([(sd*.33, -.30, -.27), (x, -.36, -.265), (x*1.03, -.405, -.31)], [.013, .011, .005], sk, 6, s.b)
    def at(s, t, open_=1., look=(0, 0), up=0.):
        bl = max([sm(t, a, .10)*(1-sm(t, a+.14, .16)) for a in (1.7+s.ph*.3, 4.9+s.ph*.2)]); o = open_*(1-bl); s.eye.rotation_euler = (R(-look[1]*24), 0, R(look[0]*30)); s.g.default_value = s.glow*(.2+.8*o)
        for j, u in s.lid: j.rotation_euler = (R(-u*(74*o)), 0, 0)
        s.b.location.z = .30+up+.008*math.sin(t*2.2+s.ph); s.b.scale = (1+.015*math.sin(t*2.2+s.ph), 1, 1-.015*math.sin(t*2.2+s.ph)); return s
class Walker:
    """As tall as a mast: a grove on four root legs that wades through the valley mist. One eye, half asleep."""
    def __init__(s, x, y, z, yaw=0, k=1., seed=0, T=5.2, v=1.5):
        s.p0 = V3(x, y, z); s.yaw = yaw; s.k = k; s.T = T; s.v = v; s.root = empty('walker', s.p0); s.root.rotation_euler = (0, 0, R(yaw)); s.root.scale = [k]*3; r = random.Random(seed); s.ph = r.uniform(0, 1); bk = barkmat(); mo = mat('walkmoss', '#6a8436', .55, .95, scale=.5, rnd=.2); s.b = empty('kb', (0, 0, 21), s.root)
        V = []; n = 28; m_ = 44
        for i in range(n+1):
            th = math.pi*i/n
            for j in range(m_): f = 2*math.pi*j/m_; q = 1+.10*math.sin(3*f+seed)*math.sin(th)+.05*math.sin(8*f+5*th); V.append((4.6*q*math.sin(th)*math.cos(f), 7.0*q*math.sin(th)*math.sin(f), (3.8 if th < 1.57 else 2.5)*q*math.cos(th)))
        ink(mesh('kbody', V, [(i*m_+j, (i+1)*m_+j, (i+1)*m_+(j+1) % m_, i*m_+(j+1) % m_) for i in range(n) for j in range(m_)], mo, smooth=True, parent=s.b), .10)
        p = RF.Plant(seed+5)
        for i in range(46): a = r.uniform(0, 6.28); q = r.uniform(0, .9)**.6; x_, y_ = 4.2*q*math.cos(a), 6.4*q*math.sin(a); u = r.random(); p.put((x_, y_, 3.6*math.sqrt(max(.05, 1-q*q))-.2), RF.DOME if u < .2 else ([RF.BLOB, 6, 7, 8] if u < .62 else [0, 1, 2, 3, RF.FERN]), r.uniform(.5, .95))
        p.done(parent=s.b); ms = mat('khang', '#7d8f4a', .4, .9, scale=2, rnd=.3)
        for i in range(60): a = r.uniform(0, 6.28); l = r.uniform(1.5, 5); x_, y_ = 4.0*math.cos(a), 6.2*math.sin(a); tube([(x_, y_, -.6), (x_*1.03, y_*1.03, -.6-l*.5), (x_+.2, y_, -.6-l)], [.10, .07, .02], ms, 5, s.b)
        s.neck = empty('kn', (0, -6.0, .4), s.b); tube([(0, 1.2, 0), (0, -1.6, .9), (0, -3.6, .2), (0, -4.6, -1.8)], [1.7, 1.25, .95, .85], mo, 16, s.neck); s.head = empty('kh', (0, -4.8, -2.4), s.neck); ink(sphere(1., (0, 0, 0), mo, 28, (1.45, 1.7, 1.25), s.head), .06); s.eye = empty('ke', (0, -1.05, .10), s.head); s.eye.scale = [.92]*3; m, s.g = eyemat(f'jeye{len(MATS)}'); sphere(1., (0, 0, 0), m, 28, parent=s.eye); s.g.default_value = .9
        for up in (1, -1): o = lathe([(1.06*math.sin(a), 1.06*math.cos(a)) for a in np.linspace(.001, 1.5, 14)], mo, 28, None, (0, 0, 0)); e = empty('klj', (0, -1.05, .10), s.head); e.scale = [.92]*3; o.parent = e; e.rotation_euler = (R(18), 0, 0) if up > 0 else (R(180-34), 0, 0)
        for i in range(9): x_ = r.uniform(-1., 1.); tube([(x_, -.2, -.9), (x_*1.1, -.3, -2.2), (x_, -.3, -2.6-r.uniform(.3, 1.8))], [.09, .06, .02], ms, 5, s.head)
        s.legs = []
        for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): s.legs.append((sx, sy, (0, .5, .25, .75)[i], [mesh('kl', *_cap(), bk, smooth=True, parent=s.root) for _ in range(3)], [tube([(0, 0, 0), (math.cos(a)*1.0, math.sin(a)*1.0, -.2), (math.cos(a)*2.1, math.sin(a)*2.1, -.9)], [.40, .26, .08], bk, 7, s.root) for a in np.linspace(0, 6.28, 6)[:-1]]))
    def at(s, t):
        u = t/s.T+s.ph; st = s.v*s.T/s.k; d = R(s.yaw); fw = V3(math.sin(d), -math.cos(d), 0); s.root.location = s.p0+fw*s.v*t; s.b.location = (.35*math.sin(2*math.pi*u), 0, 21+.35*math.sin(4*math.pi*u)); s.b.rotation_euler = (R(1.2*math.sin(4*math.pi*u)), R(1.6*math.sin(2*math.pi*u)), 0); s.neck.rotation_euler = (R(4*math.sin(2*math.pi*u+1)), 0, R(9*math.sin(2*math.pi*u*.5))); s.head.rotation_euler = (R(-6+5*math.sin(2*math.pi*u)), 0, R(10*math.sin(math.pi*u+.6))); B = Matrix.LocRotScale(s.b.location, s.b.rotation_euler, None)
        for sx, sy, ph, seg_, toes in s.legs:
            q = (u+ph) % 1
            if q < .72: y = -st*.5+st*q/.72*1.0; z = 0
            else: w = (q-.72)/.28; w2 = w*w*(3-2*w); y = st*.5-st*w2; z = 3.4*math.sin(math.pi*w)
            y = y*.72; hip = B@V3(sx*3.3, sy*4.4, -.9); ft = V3(sx*4.6, sy*5.4+y, z+.7); kn = hip.lerp(ft, .42)+V3(sx*2.3, sy*1.6, 1.8); an = hip.lerp(ft, .80)+V3(sx*.9, sy*.8, .3)
            for o, a, b, r0 in zip(seg_, (hip, kn, an), (kn, an, ft), (.95, .72, .52)): e = b-a; o.matrix_local = Matrix.LocRotScale(a, e.to_track_quat('Z', 'Y'), Vector((r0, r0, e.length)))
            for o in toes: o.location = ft
def _cap(n=14):
    V = []; P = [(.75, -.05), (1.05, .02), (.95, .25), (.82, .5), (.80, .75), (.84, 1.0), (.6, 1.05)]
    for r, z in P: V += [(r*(1+.08*math.sin(3*2*math.pi*j/n+z*5))*math.cos(2*math.pi*j/n), r*(1+.08*math.sin(3*2*math.pi*j/n+z*5))*math.sin(2*math.pi*j/n), z) for j in range(n)]
    return V, [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(P)-1) for j in range(n)]
# ---------------------------------------------------------------- the camp
class Fire:
    def __init__(s, loc, k=1.):
        s.p = Vector(loc); s.k = k; s.root = empty('fire', loc); s.root.scale = [k]*3; wd = barkmat(); ch = mat('charred', '#1b1310', .4, .95, scale=6); st = mat('fstone', '#6b655c', .4, .85, scale=4, rnd=.3)
        for i in range(7): a = i*.9; tube([(.40*math.cos(a), .40*math.sin(a), .02), (.05*math.cos(a+2), .05*math.sin(a+2), .30)], [.055, .045], ch if i % 2 else wd, 9, s.root)
        for i in range(12): a = i*.5236; ink(sphere(.10, (.56*math.cos(a), .56*math.sin(a), .03), st, 12, (1.1+.2*math.sin(i*3), .85, .75), s.root), .008)
        em, t = newmat('embers'); q = t.node('ShaderNodeTexCoord').outputs['Object']; e = t.node('ShaderNodeEmission'); t.set(e.inputs[0], t.ramp(t.noise(q, 9, 4, .6), [(.40, hx('#1a0503')), (.52, hx('#e0400a')), (.68, hx('#ffc04a'))])); e.inputs[1].default_value = 2.4; o = t.node('ShaderNodeOutputMaterial'); t.l.new(e.outputs[0], o.inputs[0]); sphere(.30, (0, 0, .0), em, 24, (1, 1, .32), s.root); s.em = e.inputs[1]
        fm, t = newmat('ffl'); uv = t.node('ShaderNodeAttribute', attribute_name='h'); lw = t.node('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; e = t.node('ShaderNodeEmission'); t.set(e.inputs[0], t.ramp(uv.outputs['Fac'], [(0, hx('#fff0b0')), (.30, hx('#ffc23c')), (.62, hx('#ff7a14')), (1., hx('#d8320a'))])); e.inputs[1].default_value = 3.0; tr = t.node('ShaderNodeBsdfTransparent'); mx = t.node('ShaderNodeMixShader'); al = t.math('MULTIPLY', t.math('POWER', t.math('SUBTRACT', 1, lw.outputs['Facing']), .8), t.math('SUBTRACT', 1, t.math('MULTIPLY', uv.outputs['Fac'], .55))); t.set(mx.inputs[0], al); t.l.new(tr.outputs[0], mx.inputs[1]); t.l.new(e.outputs[0], mx.inputs[2]); o = t.node('ShaderNodeOutputMaterial'); t.l.new(mx.outputs[0], o.inputs[0]); s.fl = []; r = random.Random(3)
        for i in range(11):
            a = i*2.4; q = .19*math.sqrt(i/11); h = r.uniform(.42, .72)*(1-.45*q/.19*.6); w = r.uniform(.075, .115); n = 12; V = []; H = []
            for j in range(n+1): u = j/n; rr = w*(math.sin(math.pi*min(1, u*1.15+.16))**.9 if u < .74 else math.sin(math.pi*min(1, .74*1.15+.16))**.9*(1-(u-.74)/.26)**1.3)+.001; V += [(rr*math.cos(f), rr*math.sin(f), h*u) for f in np.linspace(0, 6.283, 13)[:-1]]; H += [u]*12
            o = mesh('fl', V, [(j*12+m_, j*12+(m_+1) % 12, (j+1)*12+(m_+1) % 12, (j+1)*12+m_) for j in range(n) for m_ in range(12)], fm, smooth=True, parent=s.root); o.data.attributes.new('h', 'FLOAT', 'POINT').data.foreach_set('value', np.array(H, np.float32)); o.visible_shadow = False; s.fl.append((o, np.array(V, np.float32), np.array(H, np.float32), q*math.cos(a), q*math.sin(a), i*1.7))
        s.l = link(bpy.data.objects.new('firel', bpy.data.lights.new('firel', 'POINT'))); s.l.data.color = hx('#ff9a3e')[:3]; s.l.data.shadow_soft_size = .16*k; s.sp = Droplets(60, '#ffb040', 9., 4); s.q = np.random.RandomState(2).rand(60, 6)
    def at(s, t, k=1., wind=(0, 0), power=150):
        fk = .86+.10*math.sin(t*9.1)+.07*math.sin(t*14.7+1)+.05*math.sin(t*23.3); s.l.data.energy = power*k*fk*s.k**2; s.l.location = s.p+Vector((.03*math.sin(t*11)+wind[0]*.2, .03*math.sin(t*8.3)+wind[1]*.2, .48*s.k*(.5+.5*k))); s.em.default_value = 2.2*(.35+.65*k)*(.9+.1*math.sin(t*3))
        for o, V, H, x, y, ph in s.fl:
            g = max(.02, k*(.80+.22*math.sin(t*7.3+ph)+.16*math.sin(t*12.1+ph*2.3))); P = V.copy(); P[:, 2] *= g; P[:, 0] += x+H**1.6*(.075*np.sin(t*8+ph-H*5)+wind[0]*.5); P[:, 1] += y+H**1.6*(.075*np.sin(t*6.7+ph*1.7-H*5)+wind[1]*.5); P[:, :2] *= .55+.45*min(1, k); o.data.vertices.foreach_set('co', P.ravel()); o.data.update(); o.location = (0, 0, .08)
        q = s.q; u = (t*(.28+.3*q[:, 0])+q[:, 1]) % 1; h = u*2.6; s.sp.set(np.array(s.p)+s.k*np.stack([(q[:, 2]-.5)*.3+.22*np.sin(u*9+q[:, 3]*6)*u+wind[0]*h, (q[:, 4]-.5)*.3+.22*np.cos(u*7+q[:, 5]*6)*u+wind[1]*h, .3+h], 1), (.004+.007*q[:, 5])*(1-u)*min(1, k*1.2))
def pot(p, k=1.):
    g = empty('pot', p); g.scale = [k]*3; ir = mat('iron', '#2a2a2e', .3, .5, .7, scale=5); ink(lathe([(.001, 0), (.15, .01), (.215, .08), (.225, .17), (.19, .25), (.205, .27), (.185, .27), (.17, .24), (.001, .235)], ir, 28, g), .007); sphere(.17, (0, 0, .235), mat('stew', '#a8622a', .5, .3, scale=14, rnd=.3), 20, (1, 1, .09), g); tube([(.20*math.cos(a), 0, .25+.20*math.sin(a)) for a in np.linspace(0, math.pi, 12)], .009, ir, 6, g); return g
def fish(parent, loc, rot, k=1.):
    m = mat('fishc', '#c98a4a', .45, .5, scale=16, rnd=.25); g = empty('fish', loc, parent); g.rotation_euler = [R(x) for x in rot]; g.scale = [k]*3; V = []; n = 14
    for i in range(n+1): u = i/n; r = .052*math.sin(math.pi*min(1, u*1.02+.03))**.7*(1-.35*u); V += [(r*.55*math.cos(a), r*math.sin(a), .10+.30*u) for a in np.linspace(0, 6.283, 13)[:-1]]
    ink(mesh('fb', V, [(i*12+j, i*12+(j+1) % 12, (i+1)*12+(j+1) % 12, (i+1)*12+j) for i in range(n) for j in range(12)], m, smooth=True, parent=g), .004); V = [(0, 0, .38), (0, .065, .49), (0, 0, .455), (0, -.065, .49)]; ink(mesh('ft', V, [(0, 1, 2), (0, 2, 3)], m, parent=g), .004); tube([(0, 0, -.55), (0, 0, .52)], [.012, .006], barkmat(), 6, g); return g
