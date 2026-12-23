"""Natural volcanic island: eroded mountains, instanced rainforest, waterfall valley, depth-coloured sea."""
from .core import *
from numba import njit
R0 = 262.; EXT = 400.; N = 640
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
FY = 28.   # y of the waterfall cliff
def heights():
    p = os.path.join(ROOT, 'textures', 'island_height.npz'); key = '%s' % open(__file__).read().split('# end-height')[0].__hash__()
    g = np.linspace(-EXT, EXT, N); X, Y = np.meshgrid(g, g, indexing='ij')
    wx = X+22*nfbm(X, Y, 1/90, 3, 4); wy = Y+22*nfbm(X, Y, 1/90, 9, 4); a = np.arctan2(wy, wx); d = np.hypot(wx, wy*1.12)
    edge = R0*(.92+.20*nfbm(np.cos(a)*1.5, np.sin(a)*1.5, 1, 21, 4)); e = 1-d/edge
    pk = lambda x, y, h, s: h*np.exp(-(np.hypot(wx-x, wy-y)/s)**1.55)
    M = np.maximum.reduce([pk(30, 128, 196, 118), pk(-104, 84, 146, 84), pk(134, 56, 128, 80), pk(-176, 10, 92, 70), pk(122, 178, 268, 84), pk(-88, 186, 286, 82), pk(186, -40, 76, 60), pk(-205, 110, 120, 66), pk(208, 96, 130, 62)])
    rd = nfbm(wx, wy, 1/130, 31, 5, True); H = M*(.80+.40*rd)+9*nfbm(X, Y, 1/38, 5, 4)+10
    H = H*smooth(e, .0, .26)+3.2*smooth(e, -.01, .05)
    H = np.where(e < .01, -26*(1-np.exp(-np.maximum(0, .01-e)/.22)), H)
    # waterfall valley: a bay whose head is a tall basalt wall
    wob = 10*nfbm(X, Y, 1/30, 44, 4); t = np.clip((FY-Y)/(R0+FY), 0, 1); w = 34+30*t**.8+wob; D = np.where(Y > FY-30, np.hypot(X, np.maximum(0, Y-(FY-30))*1.13), np.abs(X-14*np.sin(Y/60)))-w
    head = smooth(Y, -95, 5); cap = np.where(D < 0, np.maximum(-9., D*.45), D*(.50+5.0*head**3)); cap = np.where(cap > 92, 92+(D-92/(.50+5.0*head**3))*.95, cap); H = np.minimum(H, cap+4*nfbm(X, Y, 1/14, 71, 3)*(D > 2))
    er = erode(H.copy(), 170000, 5); er = np.where(D < 1, H, er); k = .35
    for _ in range(3): er = er*(1-k)+k*(np.roll(er, 1, 0)+np.roll(er, -1, 0)+np.roll(er, 1, 1)+np.roll(er, -1, 1))/4
    return g, er
# end-height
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
    rs = np.random.RandomState(3); col = bpy.data.collections.new('forest'); bark = mat('bark', '#6b5744', .35, .9, scale=3); out = []
    lm = [leaf_mat('lfA', '#264d18', '#5f8a2c'), leaf_mat('lfB', '#2e5720', '#7f9f38'), leaf_mat('lfC', '#1f451d', '#4c7c30'), leaf_mat('lfP', '#41691f', '#96b04a')]
    for k in range(6):       # broadleaf crowns: thousands of small leaf cards on uneven lobes
        V = []; F = []; h = [7, 9, 6, 11, 8, 5][k]; L = rs.randint(6, 10); cs = [(rs.uniform(-1, 1)*2.3, rs.uniform(-1, 1)*2.3, h*rs.uniform(.62, .95), rs.uniform(1.1, 2.0)) for _ in range(L)]
        for cx, cy, cz, q in cs:
            for _ in range(330):
                d = rs.randn(3); d /= np.linalg.norm(d); d[2] = abs(d[2])*1.0-.25*(rs.rand() < .4); c = np.array([cx, cy, cz])+d*q*np.array([1, 1, .72])*rs.uniform(.75, 1.05); u = np.cross(d, rs.randn(3)); u /= np.linalg.norm(u); w = np.cross(d, u)+d*rs.uniform(-.6, .6); z = rs.uniform(.16, .34); o = len(V); V += [c-u*z, c-w*z*.6, c+u*z, c+w*z*.6]; F.append((o, o+1, o+2, o+3))
        lv = mesh('lv', V, F, lm[k % 3]); tr = tube([(0, 0, -2), (.15, .1, h*.4), (0, 0, h*.72)], [.30, .22, .10], bark, 6); out.append(join([lv, tr], f'a_tree{k}'))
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
def scatter(P, idx, scale, rot, col):
    """One points mesh + one instancer node group: cheap even with tens of thousands of trees."""
    me = bpy.data.meshes.new('pts'); me.from_pydata([tuple(p) for p in P], [], []); ob = link(bpy.data.objects.new('trees', me))
    for n, a, ty in (('idx', idx, 'INT'), ('scl', scale, 'FLOAT')): me.attributes.new(n, ty, 'POINT').data.foreach_set('value', np.asarray(a, np.int32 if ty == 'INT' else np.float32))
    me.attributes.new('rot', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.asarray(rot, np.float32).ravel())
    g = bpy.data.node_groups.new('scatter', 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); t = NT(g)
    i = t.node('NodeGroupInput'); o = t.node('NodeGroupOutput'); mp = t.node('GeometryNodeMeshToPoints'); t.l.new(i.outputs[0], mp.inputs['Mesh']); ip = t.node('GeometryNodeInstanceOnPoints'); t.l.new(mp.outputs[0], ip.inputs['Points'])
    ci = t.node('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = col; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True; t.l.new(ci.outputs[0], ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value = True
    for n, ty, k in (('idx', 'INT', 'Instance Index'), ('scl', 'FLOAT', 'Scale'), ('rot', 'FLOAT_VECTOR', 'Rotation')): a = t.node('GeometryNodeInputNamedAttribute', data_type=ty); a.inputs['Name'].default_value = n; t.l.new(a.outputs['Attribute'], ip.inputs[k])
    t.l.new(ip.outputs[0], o.inputs[0]); ob.modifiers.new('scatter', 'NODES').node_group = g; return ob
def terrain(g, H, loc=(0, 0)):
    X, Y = np.meshgrid(g, g, indexing='ij'); q = g[1]-g[0]; n = len(g); V = np.stack([X+loc[0], Y+loc[1], H], -1); steep = np.hypot(*np.gradient(H, q)); jit = np.stack([nfbm(Y+H, H*1.3, 1/11, 81, 3), nfbm(X+H, H*1.3, 1/11, 91, 3)], -1)*(smooth(steep, 1.2, 3)*4.)[..., None]; V[..., :2] += jit
    i, j = np.meshgrid(np.arange(n-1), np.arange(n-1), indexing='ij'); a = (i*n+j).ravel(); F = np.stack([a, a+n, a+n+1, a+1], 1)[(H[:-1, :-1] > -8).ravel()]
    m, t = newmat('terrain'); ge = t.node('ShaderNodeNewGeometry'); p = ge.outputs['Position']; sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], p); at = t.node('ShaderNodeAttribute', attribute_name='steep').outputs['Fac']; n1 = t.noise(p, .11, 6, .4); n2 = t.noise(p, .6, 5, .3); st = t.noise(t.mapping(p, (.35, .35, .05)), 1, 6, .6)
    rock = t.ramp(t.math('ADD', t.math('MULTIPLY', st, .6), t.math('MULTIPLY', n2, .4)), [(.3, hx('#2f2a27')), (.46, hx('#5a4f48')), (.6, hx('#7f7165')), (.74, hx('#9c8d7c'))]); moss = t.ramp(n2, [(.3, hx('#22361a')), (.55, hx('#3a5423')), (.75, hx('#5d7233'))])
    f = t.step(t.math('ADD', t.math('MULTIPLY', at, .3), t.math('MULTIPLY', t.math('SUBTRACT', n1, .5), .9)), .62, .92); col = t.mix(f, moss, rock)
    sz = t.math('ADD', t.math('MULTIPLY', sp.outputs[2], .1), t.math('MULTIPLY', t.math('SUBTRACT', n1, .5), .35)); sand = t.ramp(n2, [(.3, hx('#cdb98f')), (.7, hx('#e9dcb8'))]); wet = t.mix(t.step(sz, .02, .09), hx('#94835f'), sand); gentle = t.math('SUBTRACT', 1, t.step(t.math('MULTIPLY', at, .5), .35, .5)); col = t.mix(t.math('MULTIPLY', t.math('SUBTRACT', 1, t.step(sz, .26, .36)), gentle), col, wet)
    b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], col); b.inputs['Roughness'].default_value = .92; bp = t.node('ShaderNodeBump'); bp.inputs['Strength'].default_value = .8; bp.inputs['Distance'].default_value = 1.6; t.set(bp.inputs['Height'], t.math('ADD', st, n2)); t.l.new(bp.outputs[0], b.inputs['Normal']); finish(t, b.outputs[0])
    o = mesh('terrain', V.reshape(-1, 3), F, m, smooth=True); o.data.attributes.new('steep', 'FLOAT', 'POINT').data.foreach_set('value', steep.ravel().astype(np.float32)); return V, steep
def falls(g, H, x0, w, seed=0):
    """Water sheet that hugs the carved cliff, breaking into strands, with spray at the foot."""
    ys = np.arange(FY+60, FY-60, -.5); z = sample(g, H, np.full_like(ys, x0), ys); foot = np.argmax(z < .6); lipz = 84.
    lip = max(i for i in range(foot) if z[i] >= min(lipz, z[:foot].max()*.97)); y = ys[max(0, lip-14):foot+1]; zz = np.minimum.accumulate(z[max(0, lip-14):foot+1])+.9; s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(y), np.diff(zz)))]); k = np.linspace(0, s[-1], 90); y = np.interp(k, s, y); zz = np.interp(k, s, zz)
    if 'realfall' not in MATS:
        m, t = newmat('realfall'); uv = t.node('ShaderNodeTexCoord').outputs['UV']; mp = t.node('ShaderNodeMapping'); t.set(mp.inputs[0], uv); mp.inputs['Scale'].default_value = (1, .06, 1); mp.name = 'flow'; n = t.noise(mp.outputs[0], 1.1, 8, .5, .62); n2 = t.noise(t.mapping(uv, (.35, .03, 1)), 1.4, 4, .4)
        e = t.node('ShaderNodeAttribute', attribute_name='edge').outputs['Fac']; al = t.step(t.math('ADD', e, t.math('ADD', t.math('MULTIPLY', t.math('SUBTRACT', n, .5), 1.5), t.math('MULTIPLY', t.math('SUBTRACT', n2, .5), 1.2))), .22, .75)
        b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], t.ramp(n, [(.3, hx('#b9cfd6')), (.55, hx('#f4f9fa'))])); b.inputs['Roughness'].default_value = .6; tr = t.node('ShaderNodeBsdfTransparent'); mx = t.node('ShaderNodeMixShader'); t.set(mx.inputs[0], al); t.l.new(tr.outputs[0], mx.inputs[1]); t.l.new(b.outputs[0], mx.inputs[2]); finish(t, mx.outputs[0])
        m, t = newmat('spray'); lw = t.node('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; f = t.math('POWER', t.math('SUBTRACT', 1, lw.outputs['Facing']), 1.8); p = t.node('ShaderNodeNewGeometry').outputs['Position']; f = t.math('MULTIPLY', t.math('MULTIPLY', f, t.step(t.noise(p, .09, 5, .8), .32, .72)), .5)
        em = t.node('ShaderNodeEmission'); em.inputs[0].default_value = hx('#e6eff2'); em.inputs[1].default_value = .92; tr = t.node('ShaderNodeBsdfTransparent'); mx = t.node('ShaderNodeMixShader'); t.set(mx.inputs[0], t.math('MULTIPLY', f, t.node('ShaderNodeLightPath').outputs['Is Camera Ray'])); t.l.new(tr.outputs[0], mx.inputs[1]); t.l.new(em.outputs[0], mx.inputs[2]); o = t.node('ShaderNodeOutputMaterial'); t.l.new(mx.outputs[0], o.inputs[0])
    for lay in (0, 1):
        V = []; U = []; E = []; F = []; nx = 17
        for i in range(90):
            v = i/89; ww = w*(.72+.55*v)*(1 if not lay else .7); push = 1.4+4.5*smooth(v, .1, .5)+lay*1.3
            for j in range(nx): u = 2*j/(nx-1)-1; V.append((x0+u*ww+1.2*math.sin(v*5+seed), y[i]-push+.7*math.sin(j*2.1+seed), zz[i])); U.append((u*ww+lay*37+seed*11, k[i])); E.append(1-abs(u)**2.2)
        for i in range(89): F += [(i*nx+j, i*nx+j+1, i*nx+nx+j+1, i*nx+nx+j) for j in range(nx-1)]
        o = mesh('realfall', V, F, MATS['realfall'], uv=U, smooth=True); o.data.attributes.new('edge', 'FLOAT', 'POINT').data.foreach_set('value', np.array(E, np.float32))
    yf = y[-1]-6; [sphere(q*w/9, (x0+a*w, yf+b, c), MATS['spray'], 24) for a, b, c, q in ((-.8, 0, 4, 13), (.9, -2, 4, 14), (0, -8, 6, 17), (-1.8, -9, 3, 12), (1.9, -8, 3, 12), (0, 2, 17, 11))]; return (x0, yf)
def sea(g, H, near=(0, -150), wake=None, foot=None, size=2600, t=0):
    n = 420; u = np.linspace(-1, 1, n); s = np.sign(u)*(np.abs(u)**3.2*size+np.abs(u)*230); X, Y = np.meshgrid(s+near[0], s+near[1], indexing='ij'); ins = (np.abs(X) < EXT*.99) & (np.abs(Y) < EXT*.99); dep = np.where(ins, sample(g, H, X, Y), -26.); Z = .16*nfbm(X+t*2, Y, 1/14, 7, 3)*np.exp(-np.hypot(X-near[0], Y-near[1])/500)
    i, j = np.meshgrid(np.arange(n-1), np.arange(n-1), indexing='ij'); a = (i*n+j).ravel(); fo = np.exp(-np.abs(dep+.2)/.55)*.62
    if wake: fo = np.maximum(fo, wake(X.ravel(), Y.ravel()).reshape(X.shape))
    if foot: 
        for f, r in foot: fo = np.maximum(fo, .95*np.exp(-(np.hypot(X-f[0], (Y-f[1]+6)*1.3)/r)**2))
    m, T = newmat('sea'); p = T.node('ShaderNodeNewGeometry').outputs['Position']; d = T.node('ShaderNodeAttribute', attribute_name='depth').outputs['Fac']; n1 = T.noise(p, .02, 5, .6); n2 = T.noise(p, .09, 5, .5); dd = T.math('ADD', d, T.math('ADD', T.math('MULTIPLY', T.math('SUBTRACT', n1, .5), .22), T.math('MULTIPLY', T.math('SUBTRACT', n2, .5), .16)))
    col = T.ramp(dd, [(0, hx('#c4ead0')), (.08, hx('#66d6c8')), (.26, hx('#1fa9b4')), (.55, hx('#0d76a0')), (.95, hx('#0a4c80'))]); f = T.node('ShaderNodeAttribute', attribute_name='foam').outputs['Fac']; br = T.step(T.math('ADD', T.noise(p, .35, 7, 1.2, .65), T.math('SUBTRACT', f, .5)), .50, .68); br = T.math('MULTIPLY', br, T.step(f, .03, .3))
    b = T.node('ShaderNodeBsdfPrincipled'); T.set(b.inputs['Base Color'], T.mix(br, col, hx('#eef5f5'))); T.set(b.inputs['Roughness'], T.math('ADD', .16, T.math('MULTIPLY', br, .6))); bp = T.node('ShaderNodeBump'); bp.inputs['Strength'].default_value = .85; bp.inputs['Distance'].default_value = 1.7; T.set(bp.inputs['Height'], T.math('ADD', T.noise(p, .16, 8, .6, .62), T.math('MULTIPLY', T.noise(p, .035, 3, .4), 1.2))); T.l.new(bp.outputs[0], b.inputs['Normal']); finish(T, b.outputs[0])
    o = mesh('sea', np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([a, a+n, a+n+1, a+1], 1), m, smooth=True)
    for k, v in (('depth', np.clip(-dep/26, 0, 1)), ('foam', fo)): o.data.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', v.ravel().astype(np.float32))
def build(spacing=3.05, wake=None):
    g, H = heights(); V, steep = terrain(g, H); rs = np.random.RandomState(1); c = np.arange(-EXT, EXT, spacing); X, Y = np.meshgrid(c, c); X = X.ravel()+rs.uniform(-.5, .5, X.size)*spacing; Y = Y.ravel()+rs.uniform(-.5, .5, Y.size)*spacing; z = sample(g, H, X, Y); s = sample(g, steep, X, Y); u = rs.rand(X.size)
    river = (np.abs(X) < 11) & (Y > FY-34) & (Y < FY+42); ok = ~river & (((z > 3.0) & (s < 2.0)) | ((z > 3) & (s < 4.5) & (u < .8)) | ((z > 6) & (u < .34))); palm = ok & (z < 9) & (rs.rand(X.size) < .62); shrub = ok & (s >= 2.0); idx = rs.randint(0, 6, X.size); idx[palm] = 6+rs.randint(0, 3, palm.sum()); idx[shrub] = 9+rs.randint(0, 2, shrub.sum()); sc = rs.uniform(.6, 1.12, X.size)*np.where(palm, .95, 1); sc[shrub] = rs.uniform(1.2, 3.0, shrub.sum())
    rk = (z > -1.2) & (z < 2.2) & (rs.rand(X.size) < .16); ok |= rk; idx[rk] = 11+rs.randint(0, 2, rk.sum()); sc[rk] = rs.uniform(.5, 2.4, rk.sum())**1.1; rot = np.stack([rs.uniform(-.09, .09, X.size), rs.uniform(-.09, .09, X.size), rs.rand(X.size)*6.283], 1)
    scatter(np.stack([X, Y, z-.25], 1)[ok], idx[ok], sc[ok], rot[ok], forest_kit()); f1 = falls(g, H, 0, 14); f2 = falls(g, H, 31, 4, 2); sea(g, H, wake=wake, foot=[(f1, 32), (f2, 13)]); print('trees', ok.sum(), 'peak', H.max()); return g, H
