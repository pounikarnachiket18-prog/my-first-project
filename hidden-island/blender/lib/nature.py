"""Foliage masters, ocean, island with waterfall, Japanese recon plane."""
from .core import *
GREENS = ['#3f8f2b', '#5aa62e', '#2f7a35', '#86b52f']
def leafmat(name, col, rnd=.5): return mat('leaf_'+name, col, paint=.3, rough=.5, scale=2.5, rnd=rnd, trans=.28)
def masters(wilt=0):
    """Build the foliage kit once per scene. wilt 0..1 turns the kit from green to dry orange."""
    key = f'kit{wilt}'
    if key in CACHE: return CACHE[key]
    def mixc(a, b): A = hx(a); B = hx(b); c = [x+(y-x)*wilt for x, y in zip(A, B)]; return '#'+''.join('%02x' % int(round((1.055*x**(1/2.4)-.055 if x > .0031308 else 12.92*x)*255)) for x in c[:3])
    rng = random.Random(4); K = {}; W = str(wilt); trunk = mat('trunk', '#8a5a38', .35, .85, scale=4)
    lm = [leafmat(f'{i}_{W}', mixc(c, ['#c9801f', '#d8a02c', '#a8551c', '#c2691d'][i])) for i, c in enumerate(['#4c9a2a', '#7fb52e', '#2f7d33', '#a5bf35'])]
    def leaf(V, F, base, d, up, L, w, droop=.25, fold=.12):
        d = Vector(d).normalized(); up = Vector(up); s = d.cross(up).normalized(); n = s.cross(d); o = len(V); pr = [(0, .0), (.25, .8), (.55, 1), (.82, .55), (1, 0)]
        for t, q in pr:
            c = Vector(base)+d*L*t-Vector((0, 0, 1))*droop*L*t*t
            V += [c-s*w*q*.5+n*fold*w*q, c, c+s*w*q*.5+n*fold*w*q]
        for i in range(4):
            a = o+i*3; F += [(a, a+1, a+4, a+3), (a+1, a+2, a+5, a+4)]
    def frond(V, F, az, L, rise, droop, base=Vector((0, 0, 0)), nl=11):
        h = Vector((math.cos(az), math.sin(az), 0)); s = Vector((-h.y, h.x, 0)); P = [base+h*L*t+Vector((0, 0, L*(rise*t-droop*t*t))) for t in np.linspace(0, 1, nl+1)]
        for i in range(1, nl+1):
            t = i/nl; d = (P[i]-P[i-1]).normalized(); w = L*.30*math.sin(math.pi*min(1, t*.86+.14))**.7; n = s.cross(d)
            for sg in (-1, 1):   # jagged low-poly leaflets
                a = P[i-1]; b = P[i]; tip = b+s*sg*w+d*L*.11-Vector((0, 0, w*.42)); tip2 = tip-d*L*.05-n*.02
                o = len(V); V += [a, b, tip, tip2]; F += [(o, o+1, o+2, o+3)] if sg > 0 else [(o+3, o+2, o+1, o)]
    # palms
    for k in range(3):
        V = []; F = []; H = [5.2, 6.4, 4.2][k]; lean = [.9, -1.3, .5][k]; pts = [(lean*(t**1.8), .25*math.sin(t*2), H*t) for t in np.linspace(0, 1, 9)]
        tr = tube(pts, [.20-.09*t for t in np.linspace(0, 1, 9)], trunk, 8, smooth=False); top = Vector(pts[-1])
        for i in range(11): frond(V, F, i*2.4+k, 2.5+rng.random()*.6, .55-.5*(i % 3)/2, .85+rng.random()*.3, top)
        fr = mesh('fr', V, F, lm[k % 2]); nuts = [sphere(.13, top+Vector((.18*math.cos(a), .18*math.sin(a), -.14)), trunk, 8) for a in (0, 2, 4)]
        K[f'palm{k}'] = stash(join([tr, fr]+nuts, 'palm'))
    # fern crown, leafy bush, broad-leaf spray, canopy, rocks
    V = []; F = []
    for i in range(9): frond(V, F, i*.7+rng.random()*.3, 1.15+rng.random()*.35, .75, .85, nl=8)
    K['fern'] = stash(mesh('fern', V, F, lm[1]))
    for k in range(3):
        V = []; F = []; r = .55; N = 95
        for i in range(N):
            z = 1-1.55*(i+.5)/N; a = i*2.39996; q = math.sqrt(max(0, 1-z*z)); d = Vector((q*math.cos(a), q*math.sin(a), z))
            dd = (d+Vector([rng.uniform(-.5, .5) for _ in range(3)])).normalized(); u = Vector((0, 0, 1)) if abs(dd.z) < .9 else Vector((1, 0, 0)); leaf(V, F, d*r*.72, dd, u, .36+rng.random()*.2, .20, .3)
        lv = mesh('l', V, F, lm[(k*2) % 4 if k < 2 else 1]); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r*.82); core = from_bm('c', bm, lm[2]); K[f'bush{k}'] = stash(join([lv, core], 'bush'))
    V = []; F = []; st = []
    for b in range(6):
        a = b*1.05; d = Vector((math.cos(a)*.55, math.sin(a)*.55, 1)); p = [Vector((0, 0, 0)), d*.5, d*1.0+Vector((0, 0, .1))]; st.append(tube(p, [.028, .02, .008], trunk, 5))
        for i in range(7): t = .35+i*.1; leaf(V, F, d*t*1.05, (math.cos(a+i*2.2), math.sin(a+i*2.2), .45), (0, 0, 1), .42, .17, .35)
    K['branch'] = stash(join([mesh('l', V, F, lm[1])]+st, 'branch'))
    for k in range(3):
        parts = []
        for i in range(7 if k else 5):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
            for v in bm.verts: v.co *= 1+.22*noise.noise(v.co*1.7+Vector((i, k, 0)))
            o = from_bm('b', bm, lm[[2, 0, 0][k]] if i % 3 else lm[1]); a = i*2.4; q = .95 if i else 0; o.location = (q*math.cos(a), q*math.sin(a), .55-.13*i+.45*(i == 0)); o.scale = [1.05-.05*i]*3; parts.append(o)
        K[f'canopy{k}'] = stash(join(parts, 'canopy'))
    rm = mat('rock', '#8a6a55', .4, .85, scale=1.5, rnd=.35)
    for k in range(3):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
        for v in bm.verts: v.co *= 1+.38*noise.noise(v.co*1.1+Vector((k*7, 0, 0))); v.co.z *= .72
        K[f'rock{k}'] = stash(from_bm('rock', bm, rm))
    CACHE[key] = K; return K

def ocean(size=900, t=0, shallow=(), wake=None, deep='#0f5f9c', mid='#1590b4', lite='#45cfc6', amp=.22, foam=1., near=(0, 0)):
    """Displaced sheet, denser near the action. shallow = [(x,y,radius)] turquoise shelves with foam rims."""
    N = 260; u = np.linspace(-1, 1, N); g = np.sign(u)*(np.abs(u)**2.6*size+np.abs(u)*45); X, Y = np.meshgrid(g+near[0], g+near[1], indexing='ij'); Z = np.zeros_like(X); D = np.hypot(X-near[0], Y-near[1]); fade = np.exp(-D/140)
    for a, L, h, sp in ((.4, 17, 1, 1), (1.3, 11, .7, 1.2), (2.4, 7.3, .45, 1.6), (-.5, 4.6, .28, 2), (.9, 3.1, .16, 2.4)):
        ph = (X*math.cos(a)+Y*math.sin(a))*2*math.pi/L-t*sp; Z += amp*h*(1-np.abs(np.sin(ph/2+.6*np.sin((X-Y)/23)))*1.3)*fade*np.minimum(1, L/(.02*D+1.2))
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(N-1), np.arange(N-1), indexing='ij'); a = (i*N+j).ravel(); F = np.stack([a, a+N, a+N+1, a+1], 1)
    name = 'ocean'
    if name not in MATS:
        m, T = newmat(name); geo = T.node('ShaderNodeNewGeometry').outputs['Position']; flat = T.mapping(geo, (1, 1, 0))
        n = T.noise(flat, .045, 4, 1.6); n2 = T.noise(flat, .16, 4, 2.2)     # painterly cloud-like patches
        col = T.ramp(T.math('ADD', T.math('MULTIPLY', n, .6), T.math('MULTIPLY', n2, .4)), [(.36, hx(deep)), (.5, hx(mid)), (.66, hx(lite))])
        sh = None; rim = None
        for x, y, r in shallow:
            vd = T.node('ShaderNodeVectorMath', operation='DISTANCE'); T.set(vd.inputs[0], flat); vd.inputs[1].default_value = (x, y, 0); d = T.math('ADD', T.math('DIVIDE', vd.outputs['Value'], r), T.math('MULTIPLY', T.math('SUBTRACT', n2, .5), .5))
            s = T.math('SUBTRACT', 1, T.step(d, .78, 1.0)); sh = s if sh is None else T.math('MAXIMUM', sh, s)
        if sh is not None: col = T.mix(T.math('MULTIPLY', sh, .85), col, T.ramp(n2, [(.35, hx('#28b9b5')), (.65, hx('#8df0d8'))]))
        cell = T.node('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); wob = T.node('ShaderNodeVectorMath', operation='ADD'); T.set(wob.inputs[0], flat)
        nn = T.node('ShaderNodeTexNoise'); T.set(nn.inputs['Vector'], flat); nn.inputs['Scale'].default_value = .5; sc = T.node('ShaderNodeVectorMath', operation='SCALE'); T.set(sc.inputs[0], nn.outputs[1]); sc.inputs['Scale'].default_value = 3; T.set(wob.inputs[1], sc.outputs[0])
        T.set(cell.inputs['Vector'], wob.outputs[0]); cell.inputs['Scale'].default_value = .3
        lace = T.math('SUBTRACT', 1, T.step(cell.outputs[0], .015, .075)); msk = T.step(n2, .54, .66)
        fo = T.math('MULTIPLY', T.math('MULTIPLY', lace, msk), .5*foam); at = T.node('ShaderNodeAttribute', attribute_name='foam').outputs['Fac']; brk = T.step(T.math('ADD', T.noise(flat, 1.3, 4, 1.5), T.math('SUBTRACT', at, .5)), .48, .62)
        fo = T.math('MAXIMUM', fo, T.math('MULTIPLY', brk, T.step(at, .02, .3))); col = T.mix(fo, col, hx('#f2fcff'))
        b = T.node('ShaderNodeBsdfPrincipled'); T.set(b.inputs['Base Color'], col); b.inputs['Roughness'].default_value = .22; b.inputs['Specular IOR Level'].default_value = .45
        bp = T.node('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .25; T.set(bp.inputs['Height'], T.noise(flat, .9, 3, .8)); T.l.new(bp.outputs[0], b.inputs['Normal']); finish(T, b.outputs[0])
    o = mesh('ocean', V, F, MATS[name], smooth=True); at = o.data.attributes.new('foam', 'FLOAT', 'POINT'); f = np.zeros(len(V))
    if wake: f = np.maximum(f, wake(V[:, 0], V[:, 1]))
    at.data.foreach_set('value', f.astype(np.float32)); return o

def fbm(x, y, s, seed=0, o=4): return sum(noise.noise(Vector((x*s*2**k+seed, y*s*2**k, k*3.1)))/2**k for k in range(o))
class Island:
    """Terraced highland with a horseshoe cliff and a waterfall into a lagoon opening to -Y."""
    def __init__(s, c=(0, 0), r=62, top=44, fall=True, seed=0, n=190, density=1.):
        s.c = c; s.r = r; s.top = top; s.fall = fall; s.seed = seed; K = masters(); rng = random.Random(seed+9); s.fw = r*.085
        g = np.linspace(-r*1.15, r*1.15, n); H = np.array([[s.h(x, y) for y in g] for x in g]); s.g = g; s.H = H
        j3 = lambda x, y, z, q: 1.5*noise.noise(Vector((x*.13+q, y*.13, z*.16)))*min(1, max(0, z-2)/5)
        V = [(x+c[0]+j3(x, y, H[i, j], 0), y+c[1]+j3(x, y, H[i, j], 9), H[i, j]) for i, x in enumerate(g) for j, y in enumerate(g)]; F = []; mi = []; q = g[1]-g[0]
        for i in range(n-1):
            for j in range(n-1):
                hs = (H[i, j], H[i+1, j], H[i+1, j+1], H[i, j+1])
                if max(hs) < -1.2: continue
                a = i*n+j; F.append((a, a+n, a+n+1, a+1)); sl = (max(hs)-min(hs))/q; z = sum(hs)/4; mi.append(1 if sl > 1.15 else (2 if z < 1.3 else 0))
        cl = MATS.get('cliff')
        if not cl:
            cl, T = newmat('cliff'); p = T.node('ShaderNodeNewGeometry').outputs['Position']; a = T.noise(T.mapping(p, (.5, .5, .07)), 1.1, 5, .8); b_ = T.noise(p, .16, 3, .5)
            col = T.ramp(T.math('ADD', T.math('MULTIPLY', a, .7), T.math('MULTIPLY', b_, .3)), [(.33, hx('#4e3a35')), (.48, hx('#8d6a55')), (.6, hx('#b48e72')), (.7, hx('#cfae8d'))]); b = T.node('ShaderNodeBsdfPrincipled'); T.set(b.inputs['Base Color'], col); b.inputs['Roughness'].default_value = .9; finish(T, b.outputs[0])
        mesh('island', V, F, [mat('grass', '#4e8f2c', .35, .9, scale=.25), cl, mat('sand', '#ecd3a0', .2, .9, scale=.4)], mi)
        # planting
        cnt = int(r*r*.62*density); pal = 0
        for _ in range(cnt):
            x = rng.uniform(-r, r); y = rng.uniform(-r, r); z = s.h(x, y)
            if z < .7 or s.lagoon(x, y) < 1.03: continue
            sl = max(abs(s.h(x+1, y)-z), abs(s.h(x, y+1)-z)); P = (x+c[0], y+c[1], z-.15); rz = rng.random()*6.28
            if z < 4.5:
                u = rng.random()
                if u < .24: inst(K[f'palm{rng.randrange(3)}'], P, (rng.uniform(-.1, .1), rng.uniform(-.1, .1), rz), rng.uniform(.95, 1.5))
                elif z > 1.4 and u < .8: inst(K[rng.choice(['bush0', 'bush1', 'fern', 'bush2'])], P, (0, 0, rz), rng.uniform(1.4, 2.6))
                elif u > .93: inst(K[f'rock{rng.randrange(3)}'], P, (0, 0, rz), rng.uniform(.5, 1.5))
            elif sl < 1.5 or rng.random() < .30:
                u = rng.random()
                if u < .62: inst(K[f'canopy{rng.randrange(3)}'], P, (0, 0, rz), rng.uniform(1.5, 3.3))
                elif u < .80: inst(K[f'palm{rng.randrange(3)}'], P, (0, 0, rz), rng.uniform(1.1, 1.7))
                else: inst(K[rng.choice(['fern', 'bush1'])], P, (0, 0, rz), rng.uniform(2, 3.4))
        for _ in range(int(r*22) if fall else 0):     # crown the clifftops around the falls
            x = rng.uniform(-.55*r, .55*r); y = rng.uniform(-.3*r, .7*r); L = s.lagoon(x, y); z = s.h(x, y)
            if 1.09 < L < 1.6 and z > top*.42 and not (abs(x) < s.fw*1.35 and y > 0): inst(K[rng.choice(['canopy0', 'canopy1', 'canopy2', 'palm0', 'palm1', 'fern'])], (x+c[0], y+c[1], z-.2), (0, 0, rng.random()*6.28), rng.uniform(1.3, 2.6))
        for i in range(int(r*2.2)):     # shoreline boulders
            a = rng.random()*6.283; e = s.edge(a)*rng.uniform(.97, 1.06); x = e*math.cos(a); y = e*math.sin(a)
            if s.fall and s.lagoon(x, y) < .85: continue
            inst(K[f'rock{rng.randrange(3)}'], (x+c[0], y+c[1], -.1), (0, 0, rng.random()*6), rng.uniform(.7, 2.4))
        if fall: s.waterfall(K, rng)
    def edge(s, a): return s.r*(.86+.16*noise.noise(Vector((math.cos(a)*1.4+s.seed, math.sin(a)*1.4, 0)))+.06*noise.noise(Vector((math.cos(a)*5+s.seed, math.sin(a)*5, 2))))
    def lagoon(s, x, y):
        if not s.fall: return 9
        # lagoon: disc at centre joined to open sea in front (-Y)
        r = s.r; w = .30*r+.05*r*noise.noise(Vector((x*.09, y*.09, s.seed))); d = math.hypot(x, max(0, y+.10*r)) if y > -.10*r else abs(x)*(1-.18*(-y/r)); return d/w
    def h(s, x, y):
        r = s.r; d = math.hypot(x, y); a = math.atan2(y, x); e = d/s.edge(a)
        if e > 1.12: return -2.5
        base = 3.4*min(1, max(0, (1-e)/.13))-1.0*max(0, (e-1)/.05) if e > .0 else 0
        n = fbm(x, y, 2.2/r, s.seed); hill = max(0, 1-(e/.80)**2.6)*s.top*(.78+.42*n)*(.62+.38*min(1, max(0, (y/r+.55)/.9)))
        st = s.top/5.2; k = hill/st; f = k-math.floor(k); hill = (math.floor(k)+min(1, max(0, (f-.62)/.26)))*st   # terraces -> cliffs
        z = base+hill
        if s.fall:
            L = s.lagoon(x, y)
            if L < 1.22: z = min(z, -2.6+max(0, (L-.93)/.10)*5.5 if L < 1.03 else 3+(L-1.03)/.17*s.top*1.1) if y < .1*r else (-2.6 if L < .98 else max(z, 0) if L > 1.10 else max(z, s.top*.80)*min(1, (L-.98)/.07)-2.6*(1-min(1, (L-.98)/.07)))
            if y > 0 and abs(x) < s.fw*1.15 and L > 1.0: z = min(z, s.top*.80) if y < .75*r else z    # river notch
        return z+.5*fbm(x, y, .12, 5, 2)*(z > 1)
    def waterfall(s, K, rng):
        r = s.r; y0 = next(y for y in np.arange(0, r, .1) if s.lagoon(0, y) > 1.06); zt = s.top*.80+.6; s.fp = (s.c[0], s.c[1]+y0-1.6); m, T = newmat('fall'); uv = T.node('ShaderNodeTexCoord').outputs['UV']
        mp = T.node('ShaderNodeMapping'); T.set(mp.inputs[0], uv); mp.inputs['Scale'].default_value = (1.1, .085, 1); s.flow = mp
        n = T.noise(mp.outputs[0], 1.5, 5, .7); col = T.ramp(n, [(.34, hx('#4fb4d8')), (.46, hx('#a9e4f2')), (.56, hx('#ffffff'))]); b = T.node('ShaderNodeBsdfPrincipled'); T.set(b.inputs['Base Color'], col); b.inputs['Roughness'].default_value = .35
        T.set(b.inputs['Emission Color'], col); b.inputs['Emission Strength'].default_value = .22; ux = T.node('ShaderNodeSeparateXYZ'); T.set(ux.inputs[0], uv); at = T.node('ShaderNodeAttribute', attribute_name='edge').outputs['Fac']
        al = T.step(T.math('SUBTRACT', T.math('ADD', at, T.math('MULTIPLY', n, .8)), .3), .22, .34); tr = T.node('ShaderNodeBsdfTransparent'); mx = T.node('ShaderNodeMixShader'); T.set(mx.inputs[0], al); T.l.new(tr.outputs[0], mx.inputs[1]); T.l.new(b.outputs[0], mx.inputs[2]); finish(T, mx.outputs[0])
        for lay, (wd, dy) in enumerate(((1, 0), (.7, -.8))):
            V = []; F = []; U = []; E = []; nx = 15; nz = 34; W = s.fw*wd
            for i in range(nz):
                t = i/(nz-1)
                if t < .16: q = t/.16; y = y0+4-5*q-.4*q*q; z = zt-.25*q**3
                else: q = (t-.16)/.84; y = y0-1.4-1.9*q**.6; z = zt-.3-(zt+.2)*q**1.12
                for j in range(nx): x = (2*j/(nx-1)-1)*W*(1+.28*max(0, t-.16)); V.append((x+s.c[0], y+dy+s.c[1]+.35*math.sin(j*1.7), z)); U.append((x+lay*31, t*zt*1.2)); E.append(1-abs(2*j/(nx-1)-1)**2.5)
            for i in range(nz-1):
                for j in range(nx-1): a = i*nx+j; F.append((a, a+1, a+nx+1, a+nx))
            o = mesh('fall', V, F, m, uv=U, smooth=True); e = o.data.attributes.new('edge', 'FLOAT', 'POINT'); e.data.foreach_set('value', np.array(E, np.float32))
        fm = mat('foamball', '#f4fcff', .08, .9, emit=.25)
        kf = s.fw/7.5   # falls dressing grows with the island
        for i in range(int(70*kf)):
            a = rng.random()*6.283; q = rng.random()**.6*s.fw*1.7; sphere(rng.uniform(.3, 1.15)*kf**.7, (s.fp[0]+q*math.cos(a)*1.15, s.fp[1]-1.5+q*math.sin(a)*.6, rng.uniform(-.3, .5)), fm, 10, (1, 1, .55))
        # soft mist puffs: spheres that fade towards their silhouette
        mm, T = newmat('mist'); lw = T.node('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; f = T.math('POWER', T.math('SUBTRACT', 1, lw.outputs['Facing']), 2.2); p = T.node('ShaderNodeNewGeometry').outputs['Position']
        f = T.math('MULTIPLY', T.math('MULTIPLY', f, T.step(T.noise(p, .22, 3, .6), .3, .7)), .75); em = T.node('ShaderNodeEmission'); em.inputs[0].default_value = hx('#e9f8ff'); em.inputs[1].default_value = .95
        tr = T.node('ShaderNodeBsdfTransparent'); mx = T.node('ShaderNodeMixShader'); T.set(mx.inputs[0], T.math('MULTIPLY', f, T.node('ShaderNodeLightPath').outputs['Is Camera Ray'])); T.l.new(tr.outputs[0], mx.inputs[1]); T.l.new(em.outputs[0], mx.inputs[2]); o = T.node('ShaderNodeOutputMaterial'); T.l.new(mx.outputs[0], o.inputs[0])
        s.mist = [sphere(q*kf*1.25, (s.fp[0]+x*s.fw, s.fp[1]-3+y*kf, z*kf), mm, 20) for x, y, z, q in ((-1, -1, 2, 5), (1, -2, 2, 5.5), (0, -4, 3, 6.5), (-1.9, -4, 1.5, 5), (2, -4, 1.5, 5), (0, -1, 7, 4.5))]
        for sx in (-1, 1):
            for i in range(5): inst(K[f'rock{i % 3}'], (s.fp[0]+sx*(s.fw*1.25+rng.random()*2), s.fp[1]-rng.random()*3.5, rng.uniform(-.2, 1)), (0, 0, i), rng.uniform(1.1, 2.1)*kf)
    def shelf(s): return (s.c[0], s.c[1], s.r*1.22)
def headland(c, r, top, seed, density=1.): return Island(c, r, top, False, seed, int(50+r*1.6), density)

def plane(loc=(0, 0, 0), rot=(0, 0, 0), s=1):
    """Stylised single-engine recon plane; nose to -Y."""
    g = empty('plane'); gr = mat('pl', '#f4f2ea', .08, .45, scale=1.2); bl = mat('cowl', '#20222b', .2, .4); red = mat('disc', '#d0142c', .06, .6); gl = mat('glass', '#9fd0e6', .1, .12)
    prof = [(.02, -3.0), (.55, -2.9), (.66, -2.2), (.64, -.8), (.55, .6), (.36, 2.4), (.12, 3.9), (.02, 4.0)]
    b = lathe([(r, z) for r, z in prof[2:]], gr, 20, g); b.rotation_euler = (R(-90), 0, 0); ink(b, .035); c = lathe([(.02, -3.0), (.56, -2.95), (.70, -2.7), (.70, -1.9), (.66, -1.85)], bl, 20, g); c.rotation_euler = (R(-90), 0, 0); ink(c, .035)
    ink(sphere(.42, (0, .1, .55), gl, 16, (.8, 2.2, .9), g), .03)
    def wing(sp, ch, y, z, m, dih=.05, t=.11):
        V = []; n = 13; xs = np.linspace(-1, 1, n)
        for x in xs: q = ch*(1-.0*abs(x))*(1-abs(x)**5)**.5*(1-.35*abs(x)); q = max(q, .12); V += [(x*sp, y-q*.45, z+abs(x)*dih*sp), (x*sp, y, z+abs(x)*dih*sp+t), (x*sp, y+q*.55, z+abs(x)*dih*sp), (x*sp, y, z+abs(x)*dih*sp-t*.7)]
        F = [(i*4+j, i*4+(j+1) % 4, i*4+4+(j+1) % 4, i*4+4+j) for i in range(n-1) for j in range(4)]+[(3, 2, 1, 0), tuple(range(4*n-4, 4*n))]; ink(mesh('w', V, F, m, smooth=False, parent=g), .035)
    wing(5.4, 2.0, -.7, -.2, gr); wing(1.9, 1.0, 3.3, .12, gr, 0, .06)
    for sx in (-1, 1):
        for sg in (1, -1):   # wing roundels follow the wing's own folded surface
            def wz(x, y): a = abs(x)/5.4; q = 2.0*(1-a**5)**.5*(1-.35*a); e = y+.7; k = max(0, 1-(abs(e)/(q*.45 if e < 0 else q*.55))); return -.2+a*.05*5.4+(.11*k+.014 if sg > 0 else -.077*k-.014)
            cx, cy, rr = sx*2.75, -.64, .72; V = [(cx, cy, wz(cx, cy))]; F = []
            for k in range(1, 13):
                for j in range(40): a = j/40*2*math.pi; x = cx+rr*k/12*math.cos(a); y = cy+rr*k/12*math.sin(a); V.append((x, y, wz(x, y)))
            for j in range(40):
                F.append((0, 1+j, 1+(j+1) % 40))
                for k in range(11): F.append((1+k*40+j, 1+k*40+40+j, 1+k*40+40+(j+1) % 40, 1+k*40+(j+1) % 40))
            mesh('roundel', V, F, red, parent=g)
        # fuselage roundel, wrapped on the tapering body so it reads from the side
        yc, rr = 1.45, .40; rad = lambda y: .55+(y-.6)/1.8*(.36-.55)+.014; V = [(sx*rad(yc), yc, 0)]; F = []
        for k in range(1, 5):
            for j in range(28): a = j/28*2*math.pi; y = yc+rr*k/4*math.cos(a); h = rr*k/4*math.sin(a); r_ = rad(y); V.append((sx*r_*math.cos(h/r_), y, r_*math.sin(h/r_)))
        for j in range(28):
            F.append((0, 1+j, 1+(j+1) % 28))
            for k in range(3): F.append((1+k*28+j, 1+k*28+28+j, 1+k*28+28+(j+1) % 28, 1+k*28+(j+1) % 28))
        mesh('roundel', V, F, red, smooth=True, parent=g)
    ink(mesh('fin', [(-.04, 2.6, .3), (-.04, 3.9, .2), (-.04, 4.05, 1.25), (-.04, 3.5, 1.35), (.04, 2.6, .3), (.04, 3.9, .2), (.04, 4.05, 1.25), (.04, 3.5, 1.35)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (3, 2, 6, 7), (2, 1, 5, 6)], gr, parent=g), .03)
    sp = sphere(.2, (0, -3.1, 0), mat('spin', '#d9dbd6', .1, .3), 12, (1, 1.6, 1), g); g['prop'] = 1; pr = empty('prop', (0, -3.2, 0), g)
    for i in range(3): box((.16, .05, 1.35), (0, 0, 0), bl, .02, parent=pr).matrix_local = Matrix.Rotation(i*2.094, 4, 'Y')@Matrix.Translation((0, 0, .7))
    g.location = loc; g.rotation_euler = [R(x) for x in rot]; g.scale = (s, s, s); return g
