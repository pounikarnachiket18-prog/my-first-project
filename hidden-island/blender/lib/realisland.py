"""Lush tropical island: soft eroded mountains under closed rainforest canopy, V-shaped with a hidden inlet, beach ring, reef lagoon."""
from .core import *
from numba import njit
EXT = 430.; N = 640; BERTH = (0., -86., 90.)   # x, y, yaw of the ship tucked into the V
def _perlin(x, y, seed=0):
    rs = np.random.RandomState(seed); p = rs.permutation(512); a = rs.rand(512)*2*np.pi; gx, gy = np.cos(a), np.sin(a)
    xi = np.floor(x).astype(int); yi = np.floor(y).astype(int); xf = x-xi; yf = y-yi; u = xf**3*(xf*(xf*6-15)+10); v = yf**3*(yf*(yf*6-15)+10)
    def g(i, j): h = p[(p[(xi+i) & 511]+yi+j) & 511]; return gx[h]*(xf-i)+gy[h]*(yf-j)
    return 1.5*((1-v)*((1-u)*g(0, 0)+u*g(1, 0))+v*((1-u)*g(0, 1)+u*g(1, 1)))
def nfbm(x, y, s, seed=0, o=5, ridge=False):
    r = 0; a = 1; t = 0
    for k in range(o): n = _perlin(x*s+k*17.3, y*s-k*9.1, seed+k); r = r+a*((1-np.abs(n)*2) if ridge else n); t += a; a *= .5; s *= 2.03
    return r/t
def smooth(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
@njit(cache=True)
def erode(H, drops, seed):
    """Raindrop erosion: carves the gullies and sharp ridges real volcanic islands have."""
    np.random.seed(seed); n = H.shape[0]
    for _ in range(drops):
        x = np.random.random()*(n-3)+1; y = np.random.random()*(n-3)+1; dx = 0.; dy = 0.; v = 1.; w = 1.; s = 0.
        if H[int(x), int(y)] < .5: continue
        for _ in range(70):
            i = int(x); j = int(y); u = x-i; q = y-j; a = H[i, j]; b = H[i+1, j]; c = H[i, j+1]; d = H[i+1, j+1]
            gx = (b-a)*(1-q)+(d-c)*q; gy = (c-a)*(1-u)+(d-b)*u; h = a*(1-u)*(1-q)+b*u*(1-q)+c*(1-u)*q+d*u*q
            dx = dx*.1-gx*.9; dy = dy*.1-gy*.9; l = math.sqrt(dx*dx+dy*dy)
            if l < 1e-9: break
            dx /= l; dy /= l; x2 = x+dx; y2 = y+dy
            if x2 < 1 or y2 < 1 or x2 > n-3 or y2 > n-3: break
            i2 = int(x2); j2 = int(y2); u2 = x2-i2; q2 = y2-j2; h2 = H[i2, j2]*(1-u2)*(1-q2)+H[i2+1, j2]*u2*(1-q2)+H[i2, j2+1]*(1-u2)*q2+H[i2+1, j2+1]*u2*q2; dh = h2-h; cap = max(-dh, .02)*v*w*5
            if s > cap or dh > 0:
                e = min(dh, s) if dh > 0 else (s-cap)*.25; s -= e; H[i, j] += e*(1-u)*(1-q); H[i+1, j] += e*u*(1-q); H[i, j+1] += e*(1-u)*q; H[i+1, j+1] += e*u*q
            else:
                e = min((cap-s)*.3, -dh); s += e
                for a1 in range(-1, 3):
                    for b1 in range(-1, 3):
                        if 0 <= i+a1 < n and 0 <= j+b1 < n: H[i+a1, j+b1] -= e*(.13 if 0 <= a1 <= 1 and 0 <= b1 <= 1 else .04)
            v = math.sqrt(max(0., v*v-dh*2)); w *= .985; x = x2; y = y2
            if h2 < 0: break
    return H
def heights():
    g = np.linspace(-EXT, EXT, N); X, Y = np.meshgrid(g, g, indexing='ij')
    wx = X+15*nfbm(X, Y, 1/85, 3, 4); wy = Y+15*nfbm(X, Y, 1/85, 9, 4)
    def arm(x1, y1, r0, r1, x0=0., y0=148.):   # tapered limb from the apex of the V
        vx, vy = x1-x0, y1-y0; t = np.clip(((wx-x0)*vx+(wy-y0)*vy)/(vx*vx+vy*vy), 0, 1); return r0+(r1-r0)*t-np.hypot(wx-x0-vx*t, wy-y0-vy*t)
    p, q = arm(-158, -205, 84, 60), arm(150, -228, 84, 56); k = 14.; h = np.clip(.5+.5*(p-q)/k, 0, 1); e = (q*(1-h)+p*h+k*h*(1-h))/200
    pk = lambda x, y, h, s: h*np.exp(-(np.hypot(wx-x, wy-y)/s)**1.7)
    P = [pk(6, 158, 158, 80), pk(-62, 28, 112, 62), pk(66, 14, 124, 62), pk(-112, -92, 84, 56), pk(112, -120, 92, 56), pk(-152, -190, 44, 44), pk(146, -212, 40, 42)]
    M = (sum(q**4 for q in P))**.25; H = M*(.86+.26*nfbm(wx, wy, 1/95, 31, 4, True))+5*nfbm(X, Y, 1/45, 5, 3)+7
    land = 3.0*smooth(e, -.012, .085)-.6+H*smooth(e, .06, .27)
    shelf = -2.6+1.0*nfbm(X, Y, 1/22, 51, 4); reef = 2.3*np.exp(-((e+.235+.03*nfbm(X, Y, 1/60, 61, 3))/.016)**2)*smooth(nfbm(X, Y, 1/48, 66, 3), -.35, .05); reef = reef*(1-smooth(-Y, 20, 60)*smooth(-np.abs(X), -105, -80))
    sea_ = shelf*smooth(-e, 0, .06)+reef-24*smooth(-e, .25, .62); H = np.where(e > -.012, land, np.minimum(sea_, -.15 if False else sea_)-.35*smooth(-e, .0, .02))
    er = erode(H.copy(), 60000, 5); er = np.where(e < .05, H, er)
    for _ in range(4): er = er*.6+.4*(np.roll(er, 1, 0)+np.roll(er, -1, 0)+np.roll(er, 1, 1)+np.roll(er, -1, 1))/4
    return g, np.where(e < .05, H, er)
def sample(g, H, x, y):
    s = (len(g)-1)/(g[-1]-g[0]); u = np.clip((np.asarray(x)-g[0])*s, 0, len(g)-1.001); v = np.clip((np.asarray(y)-g[0])*s, 0, len(g)-1.001); i = u.astype(int); j = v.astype(int); a = u-i; b = v-j
    return H[i, j]*(1-a)*(1-b)+H[i+1, j]*a*(1-b)+H[i, j+1]*(1-a)*b+H[i+1, j+1]*a*b
def leaf_mat(name, c1, c2):
    if name in MATS: return MATS[name]
    m, t = newmat(name); r = t.node('ShaderNodeObjectInfo').outputs['Random']; p = t.node('ShaderNodeNewGeometry').outputs['Position']; big = t.noise(p, .022, 3, .5)
    col = t.ramp(t.math('ADD', t.math('MULTIPLY', r, .55), t.math('MULTIPLY', big, .5)), [(.2, hx(c1)), (.55, tuple((a+b)/2 for a, b in zip(hx(c1), hx(c2)))), (.85, hx(c2))])
    b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], col); b.inputs['Roughness'].default_value = .55; b.inputs['Specular IOR Level'].default_value = .3
    tr = t.node('ShaderNodeBsdfTranslucent'); t.set(tr.inputs[0], col); mx = t.node('ShaderNodeMixShader'); mx.inputs[0].default_value = .22; t.l.new(b.outputs[0], mx.inputs[1]); t.l.new(tr.outputs[0], mx.inputs[2]); finish(t, mx.outputs[0]); return m
def forest_kit():
    if 'forest' in CACHE: return CACHE['forest']
    rs = np.random.RandomState(3); col = CACHE['forest'] = bpy.data.collections.new('forest'); bark = mat('bark', '#6b5744', .35, .9, scale=3); out = []
    lm = [leaf_mat('lfA', '#2c6a17', '#74ad2c'), leaf_mat('lfB', '#35771c', '#9cc93a'), leaf_mat('lfC', '#1f5a1c', '#569a2e'), leaf_mat('lfP', '#4a8a1e', '#b0d44a')]
    for k in range(6):       # broadleaf crowns: thousands of small leaf cards on uneven lobes
        V = []; F = []; h = [6.5, 8, 6, 9.5, 7.2, 5.4][k]; L = 9; cs = [(0, 0, h*.86, 2.3)]+[(2.1*math.cos(i*.785+rs.rand()*.5)*rs.uniform(.75, 1.1), 2.1*math.sin(i*.785+rs.rand()*.5)*rs.uniform(.75, 1.1), h*rs.uniform(.55, .78), rs.uniform(1.35, 2.0)) for i in range(L-1)]; core = []
        for cx, cy, cz, q in cs:
            core.append(sphere(q*.84, (cx, cy, cz), lm[k % 3], 10, (1, 1, .85)))
            for _ in range(300):
                d = rs.randn(3); d /= np.linalg.norm(d); d[2] = abs(d[2]) if rs.rand() < .75 else d[2]; c = np.array([cx, cy, cz])+d*q*np.array([1, 1, .85])*rs.uniform(.86, 1.1); u = np.cross(d, rs.randn(3)); u /= np.linalg.norm(u); w = np.cross(d, u)+d*rs.uniform(-.7, .7); z = rs.uniform(.2, .42); o = len(V); V += [c-u*z, c-w*z*.6, c+u*z, c+w*z*.6]; F.append((o, o+1, o+2, o+3))
        lv = mesh('lv', V, F, lm[k % 3]); tr = tube([(0, 0, -2), (.15, .1, h*.4), (0, 0, h*.72)], [.30, .22, .10], bark, 6); out.append(join([lv, tr]+core, f'a_tree{k}'))
    for k in range(3):       # coconut palms with slim separate leaflets
        V = []; F = []; h = [9, 11.5, 7.5][k]; ln = [1.8, -2.4, 1.0][k]; P = [(ln*t**1.9, .3*math.sin(2*t), h*t) for t in np.linspace(-.12, 1, 10).clip(0)]; P[0] = (0, 0, -1.2); top = np.array(P[-1])
        for i in range(17):
            az = i*2.4+rs.rand()*.3; Lg = rs.uniform(3.3, 4.3); rise = rs.uniform(-.25, .85); dr = rs.uniform(.65, 1.05); hd = np.array([math.cos(az), math.sin(az), 0]); sd = np.array([-hd[1], hd[0], 0]); C = [top+hd*Lg*t+np.array([0, 0, Lg*(rise*t-dr*t*t)]) for t in np.linspace(0, 1, 23)]
            for j in range(2, 23):
                t = j/22; dd = C[j]-C[j-1]; dd /= np.linalg.norm(dd); w = .95*math.sin(math.pi*min(1, t*.85+.15))**.6
                for s in (-1, 1): b0 = C[j]; tip = b0+sd*s*w+dd*w*.55-np.array([0, 0, w*rs.uniform(.35, .7)]); o = len(V); V += [b0-dd*.045, b0+dd*.055, tip]; F.append((o, o+1, o+2))
        fr = mesh('fr', V, F, lm[3]); out.append(join([fr, tube(P, list(np.linspace(.24, .13, 10)), bark, 7)], f'b_palm{k}'))
    for k in range(2):       # shrubs / ferns for steep ground
        V = []; F = []
        for _ in range(420): d = rs.randn(3); d /= np.linalg.norm(d); d[2] = abs(d[2]); c = d*np.array([1.3, 1.3, .9])*rs.uniform(.6, 1); u = np.cross(d, rs.randn(3)); u /= np.linalg.norm(u); w = np.cross(d, u); z = rs.uniform(.12, .28); o = len(V); V += [c-u*z, c-w*z*.6, c+u*z, c+w*z*.6]; F.append((o, o+1, o+2, o+3))
        out.append(mesh(f'c_shrub{k}', V, F, lm[k]))
    rm = mat('basalt', '#5d5550', .4, .9, scale=.8, rnd=.2)
    for k in range(2):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
        for v in bm.verts: v.co *= 1+.35*noise.noise(v.co*1.2+Vector((k*7, 0, 0)))+.12*noise.noise(v.co*4); v.co.z *= .7
        out.append(from_bm(f'd_rock{k}', bm, rm))
    for i, o in enumerate(out): o.name = f'{i:02d}_'+o.name; bpy.context.scene.collection.objects.unlink(o); col.objects.link(o)
    return col
def sway(t, rot, out):
    """Gentle travelling gusts through the canopy."""
    tm = t.node('GeometryNodeInputSceneTime').outputs['Seconds']; sp = t.node('ShaderNodeSeparateXYZ'); t.l.new(t.node('GeometryNodeInputPosition').outputs[0], sp.inputs[0]); ph = t.math('ADD', t.math('MULTIPLY', sp.outputs[0], .11), t.math('MULTIPLY', sp.outputs[1], .07))
    cv = t.node('ShaderNodeCombineXYZ')
    for i, (w, a) in enumerate(((1.9, .045), (1.4, .03))): t.set(cv.inputs[i], t.math('MULTIPLY', t.math('SINE', t.math('ADD', t.math('MULTIPLY', tm, w), t.math('MULTIPLY', ph, 1+i))), a))
    ad = t.node('ShaderNodeVectorMath', operation='ADD'); t.l.new(rot, ad.inputs[0]); t.l.new(cv.outputs[0], ad.inputs[1]); t.l.new(ad.outputs[0], out)
def sea_time(t):
    bpy.data.materials['sea'].node_tree.nodes['seaT'].outputs[0].default_value = t*.22
def scatter(P, idx, scale, rot, col):
    """One points mesh + one instancer node group: cheap even with tens of thousands of trees."""
    me = bpy.data.meshes.new('pts'); me.from_pydata([tuple(p) for p in P], [], []); ob = link(bpy.data.objects.new('trees', me))
    for n, a, ty in (('idx', idx, 'INT'), ('scl', scale, 'FLOAT')): me.attributes.new(n, ty, 'POINT').data.foreach_set('value', np.asarray(a, np.int32 if ty == 'INT' else np.float32))
    me.attributes.new('rot', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.asarray(rot, np.float32).ravel())
    g = bpy.data.node_groups.new('scatter', 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); t = NT(g)
    i = t.node('NodeGroupInput'); o = t.node('NodeGroupOutput'); mp = t.node('GeometryNodeMeshToPoints'); t.l.new(i.outputs[0], mp.inputs['Mesh']); ip = t.node('GeometryNodeInstanceOnPoints'); t.l.new(mp.outputs[0], ip.inputs['Points'])
    ci = t.node('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = col; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True; t.l.new(ci.outputs[0], ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value = True
    for n, ty, k in (('idx', 'INT', 'Instance Index'), ('scl', 'FLOAT', 'Scale'), ('rot', 'FLOAT_VECTOR', 'Rotation')): a = t.node('GeometryNodeInputNamedAttribute', data_type=ty); a.inputs['Name'].default_value = n; t.l.new(a.outputs['Attribute'], ip.inputs[k]) if n != 'rot' else sway(t, a.outputs['Attribute'], ip.inputs[k])
    t.l.new(ip.outputs[0], o.inputs[0]); ob.modifiers.new('scatter', 'NODES').node_group = g; return ob
def terrain(g, H, loc=(0, 0)):
    X, Y = np.meshgrid(g, g, indexing='ij'); q = g[1]-g[0]; n = len(g); V = np.stack([X+loc[0], Y+loc[1], H], -1); steep = np.hypot(*np.gradient(H, q)); jit = np.stack([nfbm(Y+H, H*1.3, 1/11, 81, 3), nfbm(X+H, H*1.3, 1/11, 91, 3)], -1)*(smooth(steep, 1.2, 3)*4.)[..., None]; V[..., :2] += jit
    i, j = np.meshgrid(np.arange(n-1), np.arange(n-1), indexing='ij'); a = (i*n+j).ravel(); F = np.stack([a, a+n, a+n+1, a+1], 1)[(H[:-1, :-1] > -8).ravel()]
    m, t = newmat('terrain'); ge = t.node('ShaderNodeNewGeometry'); p = ge.outputs['Position']; sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], p); at = t.node('ShaderNodeAttribute', attribute_name='steep').outputs['Fac']; n1 = t.noise(p, .11, 6, .4); n2 = t.noise(p, .6, 5, .3); st = t.noise(t.mapping(p, (.35, .35, .05)), 1, 6, .6)
    rock = t.ramp(t.math('ADD', t.math('MULTIPLY', st, .6), t.math('MULTIPLY', n2, .4)), [(.3, hx('#2f2a27')), (.46, hx('#5a4f48')), (.6, hx('#7f7165')), (.74, hx('#9c8d7c'))]); moss = t.ramp(n2, [(.3, hx('#1f4716')), (.55, hx('#37701f')), (.75, hx('#5f9430'))])
    f = t.step(t.math('ADD', t.math('MULTIPLY', at, .3), t.math('MULTIPLY', t.math('SUBTRACT', n1, .5), .9)), .97, 1.0); col = moss   # fully vegetated: no bare rock
    sz = t.math('ADD', t.math('MULTIPLY', sp.outputs[2], .1), t.math('MULTIPLY', t.math('SUBTRACT', n1, .5), .35)); sand = t.ramp(n2, [(.3, hx('#ecdcb2')), (.7, hx('#fbf2d8'))]); wet = t.mix(t.step(sz, .02, .09), hx('#94835f'), sand); gentle = t.math('SUBTRACT', 1, t.step(t.math('MULTIPLY', at, .5), .35, .5)); col = t.mix(t.math('MULTIPLY', t.math('SUBTRACT', 1, t.step(sz, .27, .34)), 1), col, wet)
    b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], col); b.inputs['Roughness'].default_value = .92; bp = t.node('ShaderNodeBump'); bp.inputs['Strength'].default_value = .8; bp.inputs['Distance'].default_value = 1.6; t.set(bp.inputs['Height'], t.math('ADD', st, n2)); t.l.new(bp.outputs[0], b.inputs['Normal']); finish(t, b.outputs[0])
    o = mesh('terrain', V.reshape(-1, 3), F, m, smooth=True); o.data.attributes.new('steep', 'FLOAT', 'POINT').data.foreach_set('value', steep.ravel().astype(np.float32)); return V, steep
def sea(g, H, near=(0, -150), wake=None, foot=None, size=2600, t=0):
    n = 420; u = np.linspace(-1, 1, n); s = np.sign(u)*(np.abs(u)**3.2*size+np.abs(u)*230); X, Y = np.meshgrid(s+near[0], s+near[1], indexing='ij'); ins = (np.abs(X) < EXT*.99) & (np.abs(Y) < EXT*.99); dep = np.where(ins, sample(g, H, X, Y), -26.); Z = .16*nfbm(X+t*2, Y, 1/14, 7, 3)*np.exp(-np.hypot(X-near[0], Y-near[1])/500)
    i, j = np.meshgrid(np.arange(n-1), np.arange(n-1), indexing='ij'); a = (i*n+j).ravel(); fo = np.exp(-np.abs(dep+.2)/.55)*.62
    if wake: fo = np.maximum(fo, wake(X.ravel(), Y.ravel()).reshape(X.shape))
    if foot: 
        for f, r in foot: fo = np.maximum(fo, .95*np.exp(-(np.hypot(X-f[0], (Y-f[1]+6)*1.3)/r)**2))
    m, T = newmat('sea'); W = T.node('ShaderNodeValue'); W.name = 'seaT'
    def wv(vec, sc, det, dist=0, rough=.5):
        o = T.noise(vec, sc, det, dist, rough); nd = o.node; nd.noise_dimensions = '4D'; T.set(nd.inputs['W'], W.outputs[0]); return nd.outputs[0]
    p = T.node('ShaderNodeNewGeometry').outputs['Position']; d = T.node('ShaderNodeAttribute', attribute_name='depth').outputs['Fac']; n1 = T.noise(p, .02, 5, .6); n2 = T.noise(p, .09, 5, .5); dd = T.math('ADD', d, T.math('ADD', T.math('MULTIPLY', T.math('SUBTRACT', n1, .5)  , .10), T.math('MULTIPLY', T.math('SUBTRACT', n2, .5), .16)))
    col = T.ramp(dd, [(0, hx('#d2f3da')), (.05, hx('#8be8d4')), (.12, hx('#3fd0c8')), (.3, hx('#17a3b8')), (.6, hx('#0c6fa6')), (.95, hx('#0a4a86'))]); f = T.node('ShaderNodeAttribute', attribute_name='foam').outputs['Fac']; br = T.step(T.math('ADD', T.noise(p, .35, 7, 1.2, .65), T.math('SUBTRACT', f, .5)), .50, .68); br = T.math('MULTIPLY', br, T.step(f, .03, .3))
    b = T.node('ShaderNodeBsdfPrincipled'); T.set(b.inputs['Base Color'], T.mix(br, col, hx('#eef5f5'))); T.set(b.inputs['Roughness'], T.math('ADD', .16, T.math('MULTIPLY', br, .6))); bp = T.node('ShaderNodeBump'); bp.inputs['Strength'].default_value = .85; bp.inputs['Distance'].default_value = 1.7; T.set(bp.inputs['Height'], T.math('ADD', wv(T.mapping(p, (1, 1.7, 1)), .22, 7, .12, .6), T.math('MULTIPLY', wv(p, .035, 3, .4), 1.2))); T.l.new(bp.outputs[0], b.inputs['Normal']); finish(T, b.outputs[0])
    o = mesh('sea', np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([a, a+n, a+n+1, a+1], 1), m, smooth=True)
    for k, v in (('depth', np.clip(-dep/26, 0, 1)), ('foam', fo)): o.data.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', v.ravel().astype(np.float32))
def build(spacing=3.5, wake=None):
    g, H = heights(); V, steep = terrain(g, H); rs = np.random.RandomState(1); c = np.arange(-EXT, EXT, spacing); X, Y = np.meshgrid(c, c); X = X.ravel()+rs.uniform(-.5, .5, X.size)*spacing; Y = Y.ravel()+rs.uniform(-.5, .5, Y.size)*spacing; z = sample(g, H, X, Y); n = X.size
    line = 2.75+.7*nfbm(X, Y, 1/18, 77, 3); ok = z > line; palm = ok & ((z < 9) & (rs.rand(n) < .75) | (rs.rand(n) < .035)); idx = rs.randint(0, 6, n); idx[palm] = 6+rs.randint(0, 3, palm.sum()); sc = rs.uniform(.72, 1.15, n); sc[rs.rand(n) < .05] *= 1.3; sc[palm] = rs.uniform(.85, 1.35, palm.sum())
    under = (z > line-.35) & (z < 5) & ~palm; ok |= under; idx[under] = 9+rs.randint(0, 2, under.sum()); sc[under] = rs.uniform(1.0, 2.2, under.sum())
    rk = (z > -1.0) & (z < .9) & (rs.rand(n) < .05*(nfbm(X, Y, 1/40, 88, 2) > .1)); ok |= rk; idx[rk] = 11+rs.randint(0, 2, rk.sum()); sc[rk] = rs.uniform(.6, 2.2, rk.sum())
    rot = np.stack([rs.uniform(-.08, .08, n), rs.uniform(-.08, .08, n), rs.rand(n)*6.283], 1); scatter(np.stack([X, Y, z-.25], 1)[ok], idx[ok], sc[ok], rot[ok], forest_kit()); sea(g, H, wake=wake); print('plants', ok.sum(), 'peak', round(H.max())); return g, H
def disguise(K, amount=1., seed=3):
    """Dress the ship with the same rainforest so it reads as one more wooded spur. Ship space, bow +X."""
    from . import ship as S
    rs = np.random.RandomState(seed); P = []; I = []; C = []; Q = []
    def put(p, i, s, r=None): P.append(p); I.append(i); C.append(s); Q.append(r or (rs.uniform(-.2, .2), rs.uniform(-.2, .2), rs.rand()*6.28))
    lim = S.L0-1+(S.L1-S.L0+3)*amount; env = lambda x: 2.2+7.4*math.exp(-((x-.5)/6.5)**2)+4.6*math.exp(-((x+13)/4.6)**2)+4.8*math.exp(-((x-11)/4)**2)
    for _ in range(1500):     # leafy nets over both sides, right to the water
        x = rs.uniform(S.L0-.6, S.L1+1.2); sy = rs.choice((-1, 1)); xx = min(max(x, S.L0), S.L1-.3); z = rs.uniform(-.1, S.rail(xx)+.3); X, w = S.hp(xx, min(z, S.rail(xx)))
        if x < lim: put((X+x-xx, sy*(w+.1), z-.2), rs.randint(9, 11), rs.uniform(.55, 1.05), (-sy*rs.uniform(-1.3, -.7), 0, rs.rand()*.6))
    for _ in range(130 if amount > .05 else 0): put((S.L0-1.0-rs.rand()*.8, rs.uniform(-4.2, 4.2), rs.uniform(-.4, S.rail(S.L0)+.4)), rs.randint(9, 11), rs.uniform(.9, 1.7), (rs.uniform(-.3, .3), rs.uniform(-1., -.2), rs.rand()*6))
    for _ in range(26 if amount > .05 else 0): sc = rs.uniform(.3, .5); put((S.L0-1.6+rs.rand()*2, rs.uniform(-4.4, 4.4), rs.uniform(1.5, 7.5)-sc*6), rs.randint(0, 6), sc)
    for _ in range(620):      # canopy heaped over decks and lowered masts
        x = rs.uniform(S.L0+.2, S.L1+.9); y = rs.uniform(-1, 1); xx = min(x, S.L1-.6); sc = rs.uniform(.26, .5)
        if x < lim: put((x, y*S.half(xx)*1.02, S.deckz(xx)+env(x)*(1-abs(y)**1.8)*rs.uniform(.8, 1.05)+.7-sc*6), rs.randint(0, 6), sc)
    for x in np.arange(S.L0+.8, S.L1+.6, .62):
        y = rs.uniform(-.95, .95); xx = min(x, S.L1-1)
        if x < lim: put((x, y*S.half(xx), S.deckz(xx)+max(0, env(x)*(1-abs(y)**1.8)-3.2)), rs.randint(6, 9), rs.uniform(.5, .8), (-y*.3+rs.uniform(-.1, .1), rs.uniform(-.2, .2), rs.rand()*6.28))
    for x, h in S.MASTS:      # leafy crowns hide every mast head
        if x < lim:
            for _ in range(16): sc = rs.uniform(.30, .46); put((x+rs.uniform(-1.3, 1.3), rs.uniform(-1.3, 1.3), S.deckz(x)+h*.56*rs.uniform(.55, 1.03)-sc*5.4), rs.randint(0, 6), sc)
    for _ in range(34 if amount > .05 else 0):   # uneven overhang so the stern is not a flat wall
        sc = rs.uniform(.3, .62); y = rs.uniform(-5, 5); put((S.L0-.6-rs.rand()**2*4.2*(1-abs(y)/7), y, rs.uniform(.6, 6.5)-sc*5.6), rs.randint(0, 6), sc)
    o = scatter(P, I, C, Q, forest_kit()); o.parent = K['root']; return o
