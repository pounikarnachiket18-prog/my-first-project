"""Sets for the submarine and the train, in the look of the island film (its library is imported, not copied). x runs along the railway, the sea is at y < 0, land at y > 0; metres; people 1.7 m."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); ISL = os.path.join(HERE, '..', '..', 'hidden-island', 'blender'); sys.path[:0] = [HERE, ISL, os.path.join(ISL, 'shots')]
from hunt import *
from lib.people import cast, CAST
from smoke import *
Y_T = 20.; Z_T = 2.55      # the railway
def moon(k=1.5, el=42, az=30, dist=170, warm='#34506a', cool='#1c2f44', top='#0c1626', strength=.95): A = dawn(el, az, k, key='#a9c8f4', warm=warm, cool=cool, top=top, strength=strength, dist=dist, glow=.10, low=.7, hs=45, cap=.93, soft=1.6, cloud=.52); SUN[0] = Vector((0, 0, -1)); return A
def hh(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float); b = np.interp(y, [-40, -8, 0, 9, 13.5, 16.5, 23.5, 27, 45, 90, 170], [-7, -1.1, .02, .95, 1.95, 2.15, 2.15, 2.7, 7, 27, 52]); k = np.clip(np.abs(y-Y_T)/5-.7, 0, 1); return b+k*(.10*nfbm(x, y, .5, 3, 3)+np.clip((y-22)/22, 0, 3)*2.2*nfbm(x, y, .035, 8, 4)+.12*np.clip((y+6)/8, 0, 1)*nfbm(x, y, .13, 5, 3))
hz = lambda x, y: float(hh(np.array([[x]]), np.array([[y]]))[0, 0])
def land(x0=-150, x1=150, near=(0, 14, 16), sand='#c7ab79'):
    def sheet(X, Y, lift=0): n, k = X.shape; i, j = np.meshgrid(np.arange(n-1), np.arange(k-1), indexing='ij'); a = (i*k+j).ravel(); return mesh('land', np.stack([X, Y, hh(X, Y)+lift], -1).reshape(-1, 3), np.stack([a, a+k, a+k+1, a+1], 1), m, smooth=True)
    m, t = newmat('coast'); p = t.node('ShaderNodeNewGeometry').outputs['Position']; s = t.node('ShaderNodeSeparateXYZ'); t.set(s.inputs[0], p); n = t.noise(p, .35, 5, .6); f = t.noise(p, 6, 4, .5); y = t.math('ADD', s.outputs[1], t.math('MULTIPLY', t.math('SUBTRACT', n, .5), 5)); sd = t.mix(t.step(f, .35, .7), hx('#a98d60'), hx(sand)); sd = t.mix(t.step(s.outputs[2], .10, .34), hx('#7d6a4c'), sd); gr = t.ramp(t.math('ADD', t.math('MULTIPLY', n, .5), t.math('MULTIPLY', f, .5)), [(.34, hx('#2c4a22')), (.5, hx('#4d7a2e')), (.66, hx('#7da03c'))]); c = t.mix(t.step(t.math('MULTIPLY', y, .02), .20, .25), sd, gr); b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], c); b.inputs['Roughness'].default_value = .9; u = t.node('ShaderNodeBump'); u.inputs['Strength'].default_value = .5; u.inputs['Distance'].default_value = .05; t.set(u.inputs['Height'], f); t.l.new(u.outputs[0], b.inputs['Normal']); finish(t, b.outputs[0])
    gx = np.unique(np.concatenate([np.arange(x0, x1, 2.5), np.arange(near[0]-near[2], near[0]+near[2], .3)])); gy = np.unique(np.concatenate([np.arange(-40, 172, 2.5), np.arange(max(-8, near[1]-near[2]), near[1]+near[2], .3)])); X, Y = np.meshgrid(gx, gy, indexing='ij'); return sheet(X, Y)
_P = {}
def pinemesh(k):
    if k in _P: return _P[k]
    r = np.random.RandomState(40+k); H = 1.; V = []; F = []; MI = []; m = mat('pine', ['#2f6b3a', '#3b7a3a', '#28603f'][k % 3], .35, .75, scale=2.2, rnd=.35); bk = mat('pinebark', '#5a3d2a', .4, .85, scale=6); n = 22
    for i in range(7): a = 2*math.pi*i/7; V += [(.028*math.cos(a), .028*math.sin(a), -.06), (.015*math.cos(a), .015*math.sin(a), .5)]
    F += [(2*i, (2*i+2) % 14, (2*i+3) % 14, 2*i+1) for i in range(7)]; MI += [1]*7; L = 6
    for q in range(L):
        z = .16+.70*q/L; w = .27*(1-q/L*.80)*r.uniform(.92, 1.08); h = .27*(1-.35*q/L); b = len(V); ph = r.rand()*6; V += [(0, 0, z+h)]
        for ring, (rr, dz) in enumerate(((.45, .52), (.80, .18), (1., 0))):
            for j in range(n): a = 2*math.pi*j/n+ph; e = 1 if j % 2 else (.80 if ring == 2 else .93); V.append((w*rr*e*math.cos(a), w*rr*e*math.sin(a), z+h*dz-(.030 if ring == 2 and j % 2 else 0)))
        F += [(b, b+1+j, b+1+(j+1) % n) for j in range(n)]; MI += [0]*n
        for ring in (0, 1): s0 = b+1+ring*n; F += [(s0+j, s0+n+j, s0+n+(j+1) % n, s0+(j+1) % n) for j in range(n)]; MI += [0]*n
        s0 = b+1+2*n; F.append(tuple(range(s0, s0+n))[::-1]); MI.append(0)
    o = mesh('pine', V, F, [m, bk], MI, smooth=False); _P[k] = o.data; bpy.data.objects.remove(o); return _P[k]
def pine(x, y, h, k=0, inked=False, z=None):
    o = link(bpy.data.objects.new('pine', pinemesh(k))); o.location = (x, y, hz(x, y) if z is None else z); o.scale = (h*1.0, h*1.0, h); o.rotation_euler = (0, 0, x*3.7)
    if inked: o.data = o.data.copy(); ink(o, .004)
    return o
def forest(x0=-120, x1=120, seed=2, clear=lambda x, y: False, n=520, bush=260, bx=(-26, 26)):
    r = np.random.RandomState(seed); T = []
    for _ in range(n*4):
        if len(T) >= n: break
        x = r.uniform(x0, x1); y = 27+118*r.rand()**1.5; d = 2.1+.03*y
        if clear(x, y) or any(abs(x-a) < d and abs(y-b) < d for a, b in T): continue
        T.append((x, y)); pine(x, y, r.uniform(7, 12.5), r.randint(3), y < 38 and abs(x) < 30)
    p = RF.Plant(seed+5)
    for _ in range(bush):
        x = r.uniform(*bx); y = r.uniform(11.6, 15.6) if r.rand() < .55 else r.uniform(24.4, 30)
        if clear(x, y): continue
        p.put((x, y, hz(x, y)-.05), RF.BUSH if r.rand() < .55 else [RF.FERN], r.uniform(.35, .75))
    for _ in range(60): x = r.uniform(-60, 60); y = r.uniform(-2, 10); (None if clear(x, y) else p.put((x, y, hz(x, y)-.05), RF.ROCK, r.uniform(.15, .5)))
    p.done(); return T
def track(x0=-140, x1=140, gap=None):
    rl = mat('rail', '#8b93a0', .15, .28, metal=.75, scale=5); sl = mat('sleeper', '#5d4030', .45, .8, scale=4, rnd=.3); st = mat('ballast', '#7e786d', .5, .95, scale=9)
    V = []; X = np.arange(x0, x1, .5)
    for x in X: V += [(x, Y_T+s, z+.03*math.sin(x*7+s*9)) for s, z in ((-2.1, 2.05), (-1.35, 2.38), (0, 2.42), (1.35, 2.38), (2.1, 2.05))]
    mesh('ballast', V, [(5*i+j, 5*i+5+j, 5*i+6+j, 5*i+1+j) for i in range(len(X)-1) for j in range(4)], st, smooth=True); r = np.random.RandomState(1)
    for i, x in enumerate(np.arange(max(x0, -46), min(x1, 46), .62)):
        o = box((.24, 2.3, .16), (x, Y_T, 2.45), sl, .02, (0, 0, r.uniform(-.02, .02))); (ink(o, .009) if abs(x) < 16 else None)
    for s in (-.62, .62): ink(box((x1-x0, .075, .13), ((x0+x1)/2, Y_T+s, Z_T+.02), rl, .015), .008); box((x1-x0, .15, .03), ((x0+x1)/2, Y_T+s, Z_T-.05), rl)
def disc(r, w, m, parent, loc, n=26, inkw=.012): o = tube([(0, -w/2, 0), (0, w/2, 0)], r, m, n, parent); o.location = loc; return ink(o, inkw)
class Puffs:
    """Drawn smoke: soft-lit balls that swell and thin out along the wind."""
    def __init__(s, n=26, dark='#59617a', light='#b9c1d2', seed=3, op=.80, glow=.10): s.n = n; m = smokemat('puff'+light, dark, light, op, glow); s.o = [cloud(i, m) for i in range(n)]; s.q = np.random.RandomState(seed).rand(n, 5)
    def trail(s, src, t, v, life=3.4, up=1.5, r0=.30, r1=2.1, wind=(0, .25)):
        """src(t) is the mouth of the chimney in the world."""
        for i, o in enumerate(s.o): u = (t/life+i/s.n) % 1; a = u*life; p = src(t-a); q = s.q[i]; r = r0+(r1-r0)*u**.75*(.75+.5*q[0]); r *= 1-sm(u, .78, .22); o.location = p+Vector((wind[0]*a+(q[1]-.5)*.7*u, wind[1]*a+(q[2]-.5)*.7*u, up*a*(1-.22*u))); o.scale = [max(1e-4, r)]*3; o.rotation_euler = (q[0]*6, q[1]*6+a*.5, q[2]*6)
class Train:
    """A small steam locomotive, its tender, and a string of goods wagons. Runs towards +x; at(x) puts the buffer beam at x."""
    def __init__(s, cars=6, lamp=1.):
        blk = mat('loco', '#2b313c', .3, .38, metal=.25, scale=3); red = mat('locored', '#a8262a', .25, .5, scale=4); br = mat('brass', '#c99a3a', .2, .3, metal=.7); gy = mat('locogrey', '#59616e', .25, .45, metal=.3); win = mat('litwin', '#ffcf73', emit=1.6); coal = mat('coal', '#15141a', .5, .8, scale=8); s.root = g = empty('loco'); s.wh = []; s.U = [(g, 0.)]
        ink(box((8.0, 1.5, .26), (-4.1, 0, .98), blk, .03, parent=g), .012); ink(box((.22, 2.25, .5), (-.05, 0, .98), red, .04, parent=g), .014)
        for y in (-.72, .72): ink(tube([(.05, y, 1.0), (.38, y, 1.0)], .07, gy, 12, g), .008); disc(.17, .06, gy, g, (.42, y, 1.0)).rotation_euler = (0, 0, math.pi/2)
        ink(tube([(-.55, 0, 2.05), (-5.4, 0, 2.05)], .82, blk, 32, g), .016); ink(tube([(-.35, 0, 2.05), (-1.5, 0, 2.05)], .87, blk, 32, g), .016); ink(tube([(-.32, 0, 2.05), (-.24, 0, 2.05)], .66, gy, 28, g), .010); ink(sphere(.10, (-.2, 0, 2.05), br, 14, parent=g), .006)
        for x in (-2.0, -3.2, -4.6): tube([(x-.035, 0, 2.05), (x+.035, 0, 2.05)], .845, br, 32, g)
        ink(lathe([(.24, 2.75), (.21, 2.95), (.21, 3.45), (.32, 3.62), (.32, 3.72), (.22, 3.74)], blk, 26, g, (-1.0, 0, 0)), .014); s.ch = Vector((-1.0, 0, 3.75))
        ink(lathe([(.36, 2.7), (.36, 3.0), (.28, 3.2), (.02, 3.28)], blk, 24, g, (-2.6, 0, 0)), .012); ink(lathe([(.28, 2.7), (.28, 2.98), (.20, 3.12), (.02, 3.18)], br, 24, g, (-3.9, 0, 0)), .012)
        ink(box((2.0, 2.15, 1.35), (-6.25, 0, 1.75), blk, .04, parent=g), .014)
        for x in (-7.15, -5.35):
            for y in (-1., 1.): box((.14, .10, 1.0), (x, y, 2.9), blk, parent=g)
        ink(box((1.9, 2.0, .5), (-6.25, 0, 2.65), blk, .02, parent=g), .01); box((1.6, 1.9, .62), (-6.25, 0, 2.95), win, .02, parent=g); V = [(x, 1.32*math.sin(a), 3.0+.62*math.cos(a)) for x in (-7.5, -4.95) for a in np.linspace(-1.15, 1.15, 13)]; ink(mesh('roof', V, [(i, i+1, i+14, i+13) for i in range(12)], blk, smooth=True, parent=g), .03)
        for y in (-.80, .80):
            for x in (-2.35, -3.75, -5.15): s.wheel(g, .66, x, y, red)
            for x in (-.75, -1.45): s.wheel(g, .36, x, y, red)
            s.wheel(g, .42, -6.6, y, red); ink(box((1.0, .34, .48), (-1.1, y*1.25, .98), blk, .05, parent=g), .01)
        s.rod = [ink(box((3.1, .07, .13), (0, 0, 0), gy, .02, parent=g), .008) for _ in (0, 1)]
        s.lamp = ink(lathe([(.02, -.16), (.20, -.14), (.24, .10), (.25, .12)], br, 22, g, (0, 0, 0)), .010); s.lamp.rotation_euler = (0, math.pi/2, 0); s.lamp.location = (-.25, 0, 3.02); disc(.215, .02, mat('lampg', '#fff3c4', emit=26.), g, (-.11, 0, 3.02), inkw=.001).rotation_euler = (0, 0, math.pi/2); L = bpy.data.lights.new('beam', 'SPOT'); L.energy = 5200*lamp; L.color = hx('#ffe2a0')[:3]; L.spot_size = R(34); L.spot_blend = .5; L.shadow_soft_size = .2; s.spot = link(bpy.data.objects.new('beam', L), g); s.spot.location = (.05, 0, 3.02); s.spot.rotation_euler = (0, R(-84), 0); s.cone(g, lamp)
        fl = bpy.data.lights.new('firebox', 'POINT'); fl.energy = 60*lamp; fl.color = hx('#ff9238')[:3]; fl.shadow_soft_size = .3; link(bpy.data.objects.new('firebox', fl), g).location = (-7.4, 0, 2.6)
        tn = empty('tender'); s.U.append((tn, -7.9)); ink(box((4.2, 2.1, 1.35), (-2.1, 0, 1.75), blk, .05, parent=tn), .014); ink(box((4.3, 1.5, .22), (-2.1, 0, .98), blk, .02, parent=tn), .01); r = np.random.RandomState(3); [ink(sphere(r.uniform(.2, .34), (r.uniform(-3.9, -.5), r.uniform(-.75, .75), 2.42), coal, 8, parent=tn), .008) for _ in range(34)]
        [s.wheel(tn, .42, x, y, red) for x in (-.8, -2.1, -3.4) for y in (-.8, .8)]; cols = ['#8c3b2a', '#6d5a3c', '#7a4330', '#4e6152', '#8c3b2a', '#75603f']
        for i in range(cars):
            c = empty('car'); s.U.append((c, -12.5-7.0*i)); wd = planks(f'car{i%6}', cols[i % 6], .22, 3., .75, .05, .22); ink(box((6.4, 2.2, 2.05), (-3.2, 0, 2.15), wd, .03, parent=c, uvm=True), .014); ink(box((6.6, 1.5, .22), (-3.2, 0, .98), blk, .02, parent=c), .01); V = [(x, 1.25*math.sin(a), 2.62+.95*math.cos(a)) for x in (-6.55, .15) for a in np.linspace(-1.05, 1.05, 11)]; ink(mesh('roof', V, [(q, q+1, q+12, q+11) for q in range(10)], gy, smooth=True, parent=c), .03)
            for y in (-1.13, 1.13):
                ink(box((1.7, .06, 1.85), (-3.2, y, 2.12), wd, .02, parent=c, uvm=True), .010)
                for x in (-.15, -2.25, -4.15, -6.25): box((.12, .08, 2.05), (x, y, 2.15), blk, parent=c)
                s_ = box((.10, .08, 2.2), (-1.2, y, 2.15), blk, parent=c); s_.rotation_euler = (0, .75, 0)
            [s.wheel(c, .42, x, y, red) for x in (-1.0, -1.9, -4.5, -5.4) for y in (-.8, .8)]
        # whose train it is: the national flag on the wagons and the engine's nose, the railway's name on the cab
        FL_ = image_mat('jpflag', os.path.join(HERE, '..', 'textures', 'jp_flag.png'), .75); PL = image_mat('jpplate', os.path.join(HERE, '..', 'textures', 'jp_plate.png'), .5, .25)
        def decal(g, m, x, y, z, w, h):
            for sd in (-1, 1): mesh('mark', [(x+sd*w/2, sd*y, z-h/2), (x-sd*w/2, sd*y, z-h/2), (x-sd*w/2, sd*y, z+h/2), (x+sd*w/2, sd*y, z+h/2)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], parent=g)
            [setattr(o, 'visible_shadow', False) for o in g.children if o.name.startswith('mark')]
        for c, o in s.U[2:]: decal(c, FL_, -3.2, 1.165, 2.22, 1.35, .90)
        decal(g, PL, -6.25, 1.095, 1.98, 1.35, .45); decal(tn, FL_, -2.1, 1.065, 1.80, 1.2, .8)
        for sd in (-1, 1):
            a, b = Vector((.06, sd*.10, 1.18)), Vector((.12, sd*1.02, 2.62)); ink(tube([a, b], .022, br, 8, g), .005); u = (b-a).normalized(); v = Vector((0, sd*u.z, -sd*u.y))*1.; W, H = .86, .58; P = [b-u*H, b, b+v*W, b+v*W-u*H]; n = 10; V = []; UV = []
            for i in range(n+1):
                for j in (0, 1): q = i/n; w_ = Vector((.05*math.sin(q*6+sd), 0, -.06*q*q)); V.append((b-u*H if j == 0 else b)+v*W*q+w_); UV.append((q, j))
            mesh('nose', V, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)], FL_, uv=UV, smooth=True, parent=g)
        for c, o in s.U: c.location = (o, Y_T, Z_T+.08)
        s.sm = Puffs(46)
    def wheel(s, g, r, x, y, m):
        q = empty('wheel', (x, y, r), g); tube([(0, -.05, 0), (0, .05, 0)], r*.80, mat('whub', '#4d1519', .3, .6), 24, q); ink(tube([(r*.9*math.cos(a), 0, r*.9*math.sin(a)) for a in np.linspace(0, 2*math.pi, 29)], r*.115, mat('tyre', '#9aa0aa', .1, .3, metal=.7), 7, q), .008); n = 8
        for i in range(n): a = math.pi*2*i/n; ink(tube([(0, math.copysign(.07, y), 0), (r*.84*math.cos(a), math.copysign(.07, y), r*.84*math.sin(a))], r*.06, m, 6, q), .005)
        ink(sphere(r*.17, (0, math.copysign(.08, y), 0), m, 12, (1, .6, 1), q), .006); s.wh.append((q, r))
    def cone(s, g, k):
        m, t = newmat('beamfog'); uv = t.node('ShaderNodeAttribute', attribute_name='h').outputs['Fac']; lw = t.node('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; al = t.math('MULTIPLY', t.math('MULTIPLY', t.math('POWER', t.math('SUBTRACT', 1, lw.outputs['Facing']), 1.6), t.math('POWER', t.math('SUBTRACT', 1, uv), 1.7)), .30*k); e = t.node('ShaderNodeEmission'); e.inputs[0].default_value = hx('#ffe7ae'); e.inputs[1].default_value = 1.; tr = t.node('ShaderNodeBsdfTransparent'); mx = t.node('ShaderNodeMixShader'); t.set(mx.inputs[0], al); t.l.new(tr.outputs[0], mx.inputs[1]); t.l.new(e.outputs[0], mx.inputs[2]); o = t.node('ShaderNodeOutputMaterial'); t.l.new(mx.outputs[0], o.inputs[0])
        n = 40; Q = np.linspace(0, 1, 9); V = [(16*q, (.2+3.3*q)*math.cos(a), 3.02-1.3*q+(.2+3.3*q)*math.sin(a)) for q in Q for a in np.linspace(0, 2*math.pi, n, endpoint=False)]; o = mesh('beam', V, [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(8) for j in range(n)], m, smooth=True, parent=g); o.data.attributes.new('h', 'FLOAT', 'POINT').data.foreach_set('value', np.repeat(Q, n).astype(np.float32)); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; s.beam = o
    def at(s, X, t, toss=0.):      # X(t): where the front of the engine is
        x = X(t); jig = lambda i: .012*math.sin(x*1.7+i*2)
        for i, (c, o) in enumerate(s.U): c.location = (x+o, Y_T, Z_T+.08+jig(i)); c.rotation_euler = (R(.25*math.sin(x*.9+i)), 0, 0)
        for q, r in s.wh: q.rotation_euler = (0, x/r, 0)
        a = x/.66
        for sd, o in zip((-1, 1), s.rod): o.location = (-3.75+.34*math.sin(a+(sd > 0)*1.57), sd*.93, .66+.34*math.cos(a+(sd > 0)*1.57))
        s.sm.trail(lambda q: Vector((X(q), Y_T, Z_T))+s.ch, t, 0)
class Sub:
    """A fleet submarine of 1945, a little shorter and rounder than life. Bow is +x, waterline z = 0, deck at 1.7, bridge floor at FL."""
    L = 31.; FL = 4.5; BX = 3.4
    hb = staticmethod(lambda x: 3.0*max(.004, 1-abs(x/31.)**(2.7 if x > 0 else 3.2))**.62); dk = staticmethod(lambda x: 1.7+.75*max(0, x/31.)**2.4)
    def __init__(s, sea, number='220', flag=True):
        s.sea = sea; s.root = g = empty('sub'); hull = mat('subhull', '#66788a', .24, .38, metal=.2, scale=1.2); dark = mat('subdark', '#2c3440', .25, .5, metal=.2, scale=2); rust = mat('subred', '#7a332c', .35, .7, scale=1.5); dkp = planks('subdeck', '#5b5148', .16, 3.2, .7, .10, .22); wh = mat('subwhite', '#e9ecec', flat=True); br = mat('brass', '#c99a3a', .2, .3, metal=.7); s.r = 0.
        X = np.concatenate([np.linspace(-s.L, -s.L+3, 8), np.linspace(-s.L+4, s.L-5, 44), np.linspace(s.L-4, s.L, 12)]); V = []
        def sec(x): b, d = s.hb(x), s.dk(x); w = .80*b; return [(0, -3.0*(b/3)**.4), (.55*b, -2.5*(b/3)**.4), (.93*b, -1.3), (b, -.2), (.985*b, .62), (.90*b, 1.0), (w+.02, d-.10), (w, d)]
        for x in X: P = sec(x); V += [(x, y, z) for y, z in P]+[(x, -y, z) for y, z in P[::-1]]
        n = 16; F = [(i*n+j, i*n+(j+1), (i+1)*n+(j+1), (i+1)*n+j) for i in range(len(X)-1) for j in range(n-1) if j != 7]; mi = [1 if (j < 2 or j > 12) else 0 for i in range(len(X)-1) for j in range(n-1) if j != 7]; ink(mesh('hull', V, F, [hull, rust], mi, smooth=True, parent=g), .03)
        V = [(x, sd*.80*s.hb(x), s.dk(x)+.01) for x in X for sd in (-1, 1)]; mesh('deck', V, [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(len(X)-1)], dkp, uv=[(v[0], v[1]) for v in V], parent=g)
        for sd in (-1, 1):
            ink(tube([(x, sd*.80*s.hb(x), s.dk(x)+.02) for x in X], .045, hull, 6, g), .008)
            for x in np.arange(-24, 26, 1.15): o = box((.62, .03, .16), (x, sd*(.965*s.hb(x)-.02), .82), dark, .02, parent=g)
        # fairwater
        def ring(cx, a, b, z, n=48, p=2.6): return [(cx+a*math.copysign(abs(math.cos(u))**(2/p), math.cos(u)), b*math.copysign(abs(math.sin(u))**(2/p), math.sin(u)), z) for u in np.linspace(0, 2*math.pi, n, endpoint=False)]
        def wall(cx, a, b, z0, z1, m, th=.0, top=True):
            n = 48; V = ring(cx, a*1.03, b*1.05, z0)+ring(cx, a, b, z1); F = [(j, (j+1) % n, n+(j+1) % n, n+j) for j in range(n)]; F += [tuple(range(n, 2*n))] if top else []; return ink(mesh('sail', V, F, m, smooth=False, parent=g), .02)
        wall(1.6, 5.2, 1.55, 1.5, 3.55, hull); wall(s.BX, 2.35, 1.32, 3.5, s.FL, hull); f = s.FL
        for (z0, z1, k) in ((f-.02, f+1.02, 1.),): 
            n = 48; V = ring(s.BX, 2.35, 1.32, z0)+ring(s.BX, 2.40, 1.36, z1)+ring(s.BX, 2.30, 1.27, z1)+ring(s.BX, 2.26, 1.24, z0); F = [(q*n+j, q*n+(j+1) % n, (q+1)*n+(j+1) % n, (q+1)*n+j) for q in range(3) for j in range(n)]; ink(mesh('bulwark', V, F, hull, smooth=False, parent=g), .016)
        ink(tube(ring(s.BX, 2.36, 1.32, f+1.04)+ring(s.BX, 2.36, 1.32, f+1.04)[:1], .05, dark, 8, g), .008)
        for x in np.arange(-3.2, .9, .62):
            for y in (-1.42, 1.42): tube([(x, y*(1-.10*max(0, -x-1.8)), 3.5), (x, y*(1-.10*max(0, -x-1.8)), 4.5)], .028, dark, 6, g)
        for z in (4.0, 4.5): tube([(.95, -1.4, z), (-1.8, -1.42, z), (-3.1, -1.24, z), (-3.5, 0, z), (-3.1, 1.24, z), (-1.8, 1.42, z), (.95, 1.4, z)], .032, dark, 6, g)
        s.gun(g, (-2.0, 0, 3.55), .55, dark, hull)
        for sd in (-1, 1):
            o = text(number, 1.15, (0, 0, 0), (0, 0, 0), wh, .01, g); o.matrix_local = Matrix.Translation((3.2, sd*(1.60 if sd else 1), 2.55))@Matrix.Rotation(math.pi if sd > 0 else 0, 4, 'Z')@Matrix.Rotation(math.pi/2, 4, 'X')
        # periscope shears
        for x, h in ((1.55, 10.6), (.75, 9.6)): ink(tube([(x, 0, 4.0), (x, 0, 8.0)], .19, hull, 14, g), .012); ink(tube([(x, 0, 8.0), (x, 0, h)], .085, mat('scope', '#8a94a0', .1, .3, metal=.6), 12, g), .010); ink(box((.24, .22, .34), (x+.03, 0, h+.1), dark, .05, parent=g), .010); sphere(.075, (x+.15, 0, h+.14), mat('lens', '#bfe4ff', .05, .08, emit=.6), 12, (.5, 1, 1), g)
        ink(box((1.5, .12, .10), (1.15, 0, 7.5), hull, .02, parent=g), .008); ink(box((1.5, .12, .10), (1.15, 0, 6.2), hull, .02, parent=g), .008); ink(tube([(-.15, 0, 4), (-.15, 0, 9.0)], .06, dark, 10, g), .008); q = s.rad = empty('radar', (-.15, 0, 9.1), g); [tube([(.12, y, z), (.18, 0, z)][:0]+[(.10*abs(y)*1.4, y, z) for y in np.linspace(-.6, .6, 9)], .02, dark, 5, q) for z in (-.16, -.05, .06, .17)]
        for a, b in (((1.15, 1.25, 7.5), (29.0, .35, 2.5)), ((.7, 1.25, 7.5), (-28.5, 0, 1.9))): V_ = [Vector(a).lerp(Vector(b), u)-Vector((0, 0, .9*4*u*(1-u))) for u in np.linspace(0, 1, 26)]; tube(V_, .018, dark, 5, g)
        s.gun(g, (12.5, 0, 1.8), 1.0, dark, hull)
        for x in (-17, 20): ink(lathe([(.55, 0), (.55, .16), (.45, .24), (.02, .27)], dark, 26, g, (x, 0, s.dk(x))), .012)
        for x in (-25, -9, 17.5, 26):
            for sd in (-1, 1): ink(lathe([(.09, 0), (.07, .16), (.12, .22), (.02, .25)], dark, 10, g, (x, sd*.62*s.hb(x), s.dk(x))), .008)
        s.flag = None
        if flag: s.pole = Vector((-3.6, 0, 3.5)); tube([s.pole, s.pole+Vector((-.25, 0, 3.0))], .03, br, 8, g); s.flagm = image_mat('usflag', os.path.join(ISL, '..', 'textures', 'flag48.png'), .8); s.flag = s.cloth(g, s.flagm, 1.9, 1.05)
        s.red = area((0, 0, 0), (1, 0, 0), .5, 0, '#ff5a3a'); sea.hull = s._water; s.v = 1.
    def cloth(s, g, m, w, h, nx=24, ny=12): U = [(i/nx, j/ny) for i in range(nx+1) for j in range(ny+1)]; o = mesh('flag', [(0, 0, 0)]*len(U), [(i*(ny+1)+j, (i+1)*(ny+1)+j, (i+1)*(ny+1)+j+1, i*(ny+1)+j+1) for i in range(nx) for j in range(ny)], m, uv=U, smooth=True, parent=g); o['w'] = w; o['h'] = h; s.fu = np.array(U); return o
    def wave(s, t):
        if not s.flag: return
        w, h = s.flag['w'], s.flag['h']; u, v = s.fu[:, 0], s.fu[:, 1]; a = .16*u*np.sin(u*7-t*6)+.05*u*np.sin(u*15-t*9+v*2); s.flag.data.vertices.foreach_set('co', np.stack([s.pole.x-.18-w*u*.97, s.pole.y+a, s.pole.z+1.85+h*v-.10*u*u*w], -1).astype(np.float32).ravel()); s.flag.data.update()
    def gun(s, g, p, k, d, h): q = empty('gun', p, g); q.scale = [k]*3; ink(lathe([(.62, 0), (.55, .18), (.32, .30), (.28, .85), (.02, .9)], h, 24, q), .012); ink(box((.9, .55, .5), (.1, 0, 1.05), d, .06, parent=q), .012); ink(tube([(.3, 0, 1.15), (1.9, 0, 1.30), (3.3, 0, 1.43)], [.15, .11, .085], d, 16, q), .012); ink(tube([(3.22, 0, 1.42), (3.42, 0, 1.445)], .12, d, 16, q), .008)
    def at(s, t, x, y, yaw, v=0., amp=1.):
        s.p = (x, y); s.yw = yaw; s.v = v; c, si = math.cos(R(yaw)), math.sin(R(yaw)); H = [float(s.sea.h(x+c*q, y+si*q, t)) for q in (-18, -6, 6, 18)]; s.root.location = (x, y, amp*sum(H)/4*.8); s.root.rotation_euler = (R(amp*1.6*math.sin(t*.7)), -math.atan2((H[3]+H[2]-H[0]-H[1])/2, 24)*.8, R(yaw)); s.rad.rotation_euler = (0, 0, t*1.4); s.wave(t); bpy.context.view_layer.update()
    def _water(s, X, Y, Z, foam):
        c, si = math.cos(R(s.yw)), math.sin(R(s.yw)); lx = (X-s.p[0])*c+(Y-s.p[1])*si; ly = np.abs(-(X-s.p[0])*si+(Y-s.p[1])*c); q = np.linspace(-s.L, s.L, 70); b = np.interp(lx, q, [s.hb(a) for a in q], 0, 0); Z = Z-1.4*np.clip((b*.9-ly)/.5, 0, 1); e = ly-b; k = min(1.3, s.v/4); on = (np.abs(lx) < s.L)
        f = on*np.exp(-(np.maximum(0, e)/(.35+.9*k))**2)*(.35+.65*k)+k*np.exp(-((ly-b-.33*np.clip(s.L-lx, 0, 90))/1.1)**2)*np.exp(-np.clip(s.L-lx, 0, 200)/26)*(lx < s.L)+k*np.exp(-(ly/2.6)**2)*np.exp((lx+s.L)/38)*(lx < -s.L+2); return Z, np.maximum(foam, np.clip(f, 0, 1))
    def w(s, p): return s.root.matrix_world@Vector(p)
class Free_: root = None
def sailor(i, expr='calm'): m = Mate(Free_, i, expr); m.scale = 1.; m.root.scale = [1]*3; return m
class Raft:
    """A rubber boat with four paddlers. Bow is +x."""
    SEAT = [(1.05, .62), (1.05, -.62), (-.55, .66), (-.55, -.66)]
    def __init__(s, sea, crew): 
        s.sea = sea; s.root = g = empty('raft'); m = mat('rubber', '#46525c', .22, .5, scale=3); d = mat('rubberd', '#2b333b', .2, .6, scale=3); lt = mat('rubberl', '#8e9aa3', .15, .5); P = [(2.35*c if c > 0 else 1.85*c, .86*sn*(1-.42*max(0, c)**3), .22+.24*max(0, c)**3) for c, sn in ((math.copysign(abs(math.cos(a))**.72, math.cos(a)), math.copysign(abs(math.sin(a))**.72, math.sin(a))) for a in np.linspace(0, 2*math.pi, 57))]
        ink(tube(P, .27, m, 16, g, caps=False), .014); box((3.5, 1.4, .06), (.1, 0, .05), d, .02, parent=g); [ink(tube([(x, -.72, .27), (x, .72, .27)], .17, m, 12, g), .010) for x in (.35, -1.15)]; tube([(x, y*1.31+math.copysign(.0, y), z+.05+.05*math.sin(i*1.4)) for i, (x, y, z) in enumerate(P)], .016, lt, 5, g)
        s.crew = crew; s.pd = []; wd = mat('paddle', '#b98a55', .3, .55, scale=4)
        for (x, y), p in zip(s.SEAT, crew): p.root.parent = g; o = empty('paddle', parent=p.root); ink(tube([(0, 0, 0), (0, 0, 1.15)], .020, wd, 8, o), .006); ink(sphere(.5, (0, 0, 1.32), wd, 16, (.17, .035, .42), o), .007); sphere(.034, (0, 0, 0), wd, 10, (1.5, 1, .7), o); s.pd.append(o)
        s.pos = lambda t: (0, 0); s.k = 1.; sea.extra.append(s.water); s.yw = 0
    def at(s, t, pos, yaw, hard=1., look=None, T=1.15, row=1.):
        s.t = t; s.pos = pos; s.yw = yaw; x, y = pos(t); c, si = math.cos(R(yaw)), math.sin(R(yaw)); a, b = float(s.sea.h(x+c*1.5, y+si*1.5, t)), float(s.sea.h(x-c*1.5, y-si*1.5, t)); ph = 2*math.pi*t/T; s.root.location = (x, y, (a+b)/2+.05+.02*math.sin(ph*2)); s.root.rotation_euler = (R(1.8*math.sin(t*1.3)), -math.atan2(a-b, 3)*.9-R(1.6*hard*math.sin(ph)), R(yaw))
        for i, ((px, py), p, o) in enumerate(zip(s.SEAT, s.crew, s.pd)):
            out = 1 if py > 0 else -1; q = ph+.25*(i > 1); sw = row*math.sin(q); dip = (.5+.5*math.cos(q))*row; top = Vector((-out*.02, -.34-.10*sw, 1.16+.05*(1-dip))); bl = Vector((out*.66, -.44-.42*sw, .14+.30*(1-dip))); d = (bl-top).normalized(); lo = top+d*.52; o.location = top; o.rotation_euler = d.to_track_quat('Z', 'X').to_euler(); hl, hr = (lo, top) if out < 0 else (top, lo)
            p.place((px, py, .43+.07-.60*p.scale), 90); p.pose(hl=hl[:], hr=hr[:], fl=(-.12, -.40, .30), fr=(.12, -.40, .30), lean=(9*hard+9*sw*hard, 0, 4*out*sw), head=(-7*hard, 0, (look[i] if look else 0)))
    def water(s, X, Y, Z, foam):
        x, y = s.pos(getattr(s, 't', 0)); c, si = math.cos(R(s.yw)), math.sin(R(s.yw)); lx = (X-x)*c+(Y-y)*si; ly = np.abs(-(X-x)*si+(Y-y)*c); ins = (np.abs(lx) < 2.0) & (ly < .8); f = np.exp(-((ly-1.15-.25*np.clip(1.8-lx, 0, 30))/.30)**2)*np.exp(-np.clip(1.8-lx, 0, 60)/6)*(lx < 1.8)+.7*np.exp(-(ly/.8)**2)*np.exp((lx+1.8)/7)*(lx < -1.8); return np.where(ins, Z-.35, Z), np.maximum(foam, .8*np.clip(f, 0, 1))
class Blast:
    """The charge goes off under the engine: a ball of drawn fire, a cap of smoke, sparks, and wagons thrown like toys. u = seconds since the bang."""
    def __init__(s, p, k=1., n=34, seed=2):
        s.p = Vector(p); s.k = k; r = s.r = np.random.RandomState(seed); m = firemat(); sm_ = smokemat('blastsmoke', '#17141c', '#544a55', .95, .02); s.f = [(cloud(i, m), r.rand(6)) for i in range(n)]; s.s = [(cloud(i+3, sm_), r.rand(6)) for i in range(n)]; s.d = Droplets(620, '#ffc250', 9., seed); s.q = r.rand(620, 7); L = bpy.data.lights.new('blast', 'POINT'); L.color = hx('#ff8a30')[:3]; L.shadow_soft_size = 2.5; s.l = link(bpy.data.objects.new('blast', L)); wd = mat('debris', '#5d4030', .4, .8, rnd=.3); s.b = [(ink(box((r.uniform(.5, 2.2), .22, .13), (0, 0, -900), wd, .01), .01), r.rand(8)) for _ in range(34)]
    def at(s, u, power=5.2e4):
        k = s.k; on = u > 0; g = (1-math.exp(-max(0, u)*4.2)); s.l.data.energy = power*k*k*(math.exp(-max(0, u)*.9) if on else 0); s.l.location = s.p+Vector((0, -3, 5.5*k))
        for i, (o, q) in enumerate(s.f): a = 6.283*q[0]; el = q[1]**.8*1.45; rr = k*(1.2+6.0*q[2]**.7)*g; o.location = s.p+Vector((math.cos(a)*math.cos(el)*rr*1.25, math.sin(a)*math.cos(el)*rr*.8, math.sin(el)*rr*1.45+1.6*max(0, u)*q[3])) if on else (0, 0, -900); z = k*(1.0+1.5*q[4])*g*(1-.35*sm(u, .7, 1.8)); o.scale = [max(1e-3, z*1.35)]*3; o.color = [max(0, 1.12-.55*max(0, u)-.25*q[5])]*3+[1]; o.rotation_euler = (q[0]*6, q[1]*6, u*.4)
        for i, (o, q) in enumerate(s.s): a = 6.283*q[0]; h = 5.2+7.5*q[1]; rr = k*(1.0+3.6*q[2])*g*(.7+.10*h*.6); o.location = s.p+Vector((math.cos(a)*rr, math.sin(a)*rr+.8, k*h*g+2.2*max(0, u)*(.4+q[3]))) if on else (0, 0, -900); o.scale = [max(1e-3, k*(1.5+2.0*q[4])*g)]*3; o.rotation_euler = (q[0]*6, q[1]*6, q[2]*6+u*.2)
        q = s.q; a = 6.283*q[:, 0]; v = k*(6+19*q[:, 1]); el = .25+1.25*q[:, 2]; V = np.stack([np.cos(a)*np.cos(el)*v, np.sin(a)*np.cos(el)*v, np.sin(el)*v*1.15], -1); tt = max(0, u); dr = (1-math.exp(-1.1*tt))/1.1; P = np.array(s.p)+V*dr+np.array([0, 0, -3.6])*tt*tt; s.d.set(P if on else P*0-900, (.035+.075*q[:, 3]**2)*k*np.clip(1.5-tt*(.35+.5*q[:, 4]), 0, 1), V*math.exp(-1.1*tt)+np.array([0, 0, -7.2])*tt, .07, 7)
        for o, q in s.b: a = 6.283*q[0]; v = k*(5+9*q[1]); el = .5+.9*q[2]; o.location = s.p+Vector((math.cos(a)*math.cos(el)*v*tt, math.sin(a)*math.cos(el)*v*tt, math.sin(el)*v*1.3*tt-4.9*tt*tt+.5)) if on else (0, 0, -900); o.rotation_euler = (q[3]*6+tt*7*q[4], q[5]*6+tt*6, q[6]*6)
    def toss(s, tr, X, u, h=1.):      # the train after the bang: engine rears, wagons fly up in an arc
        tt = max(0, u)
        for i, (c, o) in enumerate(tr.U):
            x = X+o; k = math.exp(-((x-s.p.x)/13)**2); up = (12.5*tt-4.9*tt*tt)*k*h*(1.35 if i != 1 else 1.); c.location = (x-1.5*tt*k, Y_T+(-1)**i*1.5*tt*k, Z_T+.08+max(0, up)); c.rotation_euler = (R((-1)**i*46*tt*k), R((-30 if i == 0 else 24*(-1)**i)*tt*k), R((-1)**i*20*tt*k))
