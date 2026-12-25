"""C. Nobody has seen what stands behind the mask. A door of ship's timber thirty metres high, the island's own sign cut into it, and one living eye behind."""
from isl.giants import *
def paintwood():
    if 'mwood' in MATS: return MATS['mwood']
    m, t = newmat('mwood'); p = t.node('ShaderNodeTexCoord').outputs['Object']; a = t.node('ShaderNodeAttribute', attribute_name='tint').outputs['Color']; g = t.node('ShaderNodeNewGeometry'); gr = t.noise(t.mapping(p, (2.6, 2.6, .16)), 1, 6, .8, .65); w = t.ramp(gr, [(.32, hx('#2d211a')), (.48, hx('#5d4633')), (.62, hx('#8b6d4e')), (.75, hx('#b29571'))]); wear = t.step(t.math('ADD', t.math('MULTIPLY', gr, .55), t.math('MULTIPLY', t.noise(p, .55, 5, .7), .55)), .50, .56); c = t.mix(t.math('MULTIPLY', t.math('SUBTRACT', 1, wear), .93), w, a); c = t.mix(1., c, t.mix(t.step(g.outputs['Pointiness'], .43, .53), hx('#4a3f3a'), hx('#ffffff')), 'MULTIPLY'); st = t.step(t.noise(t.mapping(p, (.9, .9, .10)), 1, 4, .5), .56, .72); c = t.mix(t.math('MULTIPLY', st, .5), c, hx('#33301f'))
    b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], c); b.inputs['Roughness'].default_value = .78; u = t.node('ShaderNodeBump'); u.inputs['Strength'].default_value = .8; u.inputs['Distance'].default_value = .18; t.set(u.inputs['Height'], t.math('ADD', gr, t.math('MULTIPLY', wear, .25))); t.l.new(u.outputs[0], b.inputs['Normal']); finish(t, b.outputs[0]); MATS['mwood'] = m; return m
def half(z): return 11.2*np.sqrt(np.clip(1-((z-1.0)/16.6)**2, 0, 1))**.62*(1-.30*np.clip(-z/16, 0, 1))      # outline of the mask, half width at height z
def front(x, z): return -4.6*np.sqrt(np.clip(1-(x/13.5)**2-(z/21)**2, 0, 1))      # it is bowed like a shield
class Masked:
    """Mask centre is the origin of s.mask; the two leaves hinge at their outer edges. open 0..1"""
    H = 84.
    def __init__(s, loc=(0, 0, 0), yaw=0):
        s.root = g = empty('masked', loc); g.rotation_euler = (0, 0, R(yaw)); s.body = empty('mbody', (0, 0, 0), g); s.mask = empty('mask', (0, -10, 60), s.body); wd = paintwood(); s.leaf = []; r = np.random.RandomState(5); dark = mat('mvoid', '#050505', .05, 1.)
        BONE, RED, INK, OCH = [np.array(hx(c)[:3]) for c in ('#d9ccaa', '#8c2a1c', '#15110f', '#c08a34')]
        def carve(x, z):      # depth cut and paint at a point of the front: the eye inside the falling wave, three strokes beneath
            X = np.abs(x); d = np.zeros_like(x); col = np.tile(BONE, (len(x), 1)); ze = z-1.2; E = np.hypot(x/8.4, ze/(4.7*np.sqrt(np.clip(1-(x/9.2)**2, .02, 1))+.02)); lid = np.abs(ze)/(4.6*np.clip(1-(x/8.6)**2, 1e-3, 1)); band = (np.abs(lid-1) < .20) & (X < 8.6); inn = (lid < .82) & (X < 8.4); rr = np.hypot(x, ze); ring = np.abs(rr-2.95) < .55; pup = rr < 1.35
            col[inn] = OCH*.95; col[band] = INK; d[band] = .55; col[ring] = INK; d[ring] = .55; col[pup] = INK; d[pup] = .7
            for k in range(3):      # crest above: three rows of breaking wave
                w = 7.7+2.35*k+.9*np.abs(((x*.30+k*.5) % 1)-.5)*2.4-.055*x*x*.35; q = np.abs(z-w) < .42; col[q] = RED if k != 1 else INK; d[q] = .42
            for x0 in (-2.7, 0, 2.7): q = (np.abs(x-x0-.06*(z+7)) < .58) & (np.abs(z+7.6) < 1.9); col[q] = INK; d[q] = .65
            q = (np.abs(z+11.2-.05*x*x*.5) < .45); col[q] = RED; d[q] = .4; e = X > half(z)-1.0; col[e] = RED*.8
            for k in range(3): q = (X > 5.0) & (np.abs(z+4.2+1.5*k+(X-5)*.5) < .30); col[q] = RED; d[q] = .3
            return d, col
        for sd in (-1, 1):
            hinge = 10.6; e = empty('leaf', (sd*hinge, -.6, 0), s.mask); s.leaf.append((e, sd)); VV = []; FF = []; CC = []; n0 = 0; xs = np.linspace(0, 11.4, 7)
            for i in range(6):      # planks, each its own board: own height, own warp, small gaps
                a, b = xs[i]+.04, xs[i+1]-.04; nx, nz = 11, 190; u = np.linspace(a, b, nx); zt = r.uniform(-.7, .7); zb = r.uniform(-.8, .8); wp = r.uniform(-.25, .25); Z = np.linspace(-17, 18.2, nz); X_, Z_ = np.meshgrid(u, Z, indexing='ij'); xm = (a+b)/2; hh = np.where(half(Z)+.35 > xm, 1, 0); zz = Z[hh > 0]
                if not len(zz): continue
                zz = np.linspace(zz.min()+zb, zz.max()+zt, nz); X_, Z_ = np.meshgrid(u, zz, indexing='ij'); x = X_.ravel()*sd; z = Z_.ravel(); d, c = carve(x, z); ed = np.minimum(X_.ravel()-a, b-X_.ravel()); y = front(x, z)+wp+d+.35*np.clip(1-ed/.16, 0, 1)**2+.10*np.sin(z*1.7+i)*0; f = np.stack([x-sd*hinge, y+.6, z], 1); bk = f.copy(); bk[:, 1] = (front(x, z)+.6+1.15); n = nx*nz; q = lambda i_, j_: i_*nz+j_+n0; I_, J_ = np.meshgrid(np.arange(nx-1), np.arange(nz-1), indexing='ij'); A = q(I_, J_).ravel(); Fq = np.stack([A, A+nz, A+nz+1, A+1], 1); Fb = np.stack([A+n, A+n+1, A+n+nz+1, A+n+nz], 1); rim = [q(i_, 0) for i_ in range(nx)]+[q(nx-1, j_) for j_ in range(1, nz)]+[q(i_, nz-1) for i_ in range(nx-2, -1, -1)]+[q(0, j_) for j_ in range(nz-2, 0, -1)]; Fr = np.array([(rim[k], rim[(k+1) % len(rim)], rim[(k+1) % len(rim)]+n, rim[k]+n) for k in range(len(rim))]); AF = np.concatenate([Fq, Fb, Fr]); AF = AF if sd > 0 else AF[:, ::-1]
                VV += [f, bk]; CC += [c, np.tile(np.array(hx('#4a3626')[:3]), (n, 1))]; FF.append(AF); n0 += 2*n
            V = np.concatenate(VV); C = np.concatenate(CC); o = mesh('board', V, np.concatenate(FF), wd, smooth=False, parent=e); at_ = o.data.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); at_.data.foreach_set('color', np.concatenate([C, np.ones((len(C), 1))], 1).astype(np.float32).ravel())
            ir = mat('mirn', '#3a2f28', .5, .55, metal=.6, rnd=.4)
            for z in (-9.5, 5.6, 13.2):      # iron straps with ship's bolts
                w = float(half(z)); pts = [(sd*x-sd*hinge, float(front(np.array(x), np.array(z)))+.42, z) for x in np.linspace(.35, w-.1, 12)]; tube(pts, .30, ir, 6, e); [sphere(.34, (p[0], p[1]-.30, p[2]), ir, 8, parent=e) for p in pts[1::3]]
        # crown: ribs of the ships it has kept
        cr = mat('mcrown', '#54402e', .55, .85, scale=1.2, rnd=.4)
        for sd in (-1, 1):
            for k, (x, l, a) in enumerate(((1.6, 13, 6), (4.2, 15.5, 17), (6.9, 13.5, 32), (9.4, 10.5, 52), (11.0, 7, 78))): z0 = 1+16.6*math.sqrt(max(0, 1-(x/11.8)**2))**1.3-1.5; an = R(a); P = [(sd*(x+l*q_*math.sin(an*(1-.55*q_))), 1.4-1.2*q_, z0+l*q_*math.cos(an*(1-.55*q_))) for q_ in np.linspace(0, 1, 9)]; tube(P, [1.0*(1-.8*q_)+.08 for q_ in np.linspace(0, 1, 9)], cr, 7, s.mask)
        tube([(x, .6, 15.6-.028*x*x) for x in np.linspace(-11, 11, 13)], .8, cr, 8, s.mask)
        # behind it: dark, and an eye
        sphere(1, (0, 13.5, 0), dark, 24, (12.6, 8.0, 17), s.mask); s.eye = empty('eye', (0, 3.4, 1.2), s.mask); em, t = newmat('meye'); q = t.node('ShaderNodeTexCoord').outputs['Object']; sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], q); rad = t.math('SQRT', t.math('ADD', t.math('POWER', t.math('ABSOLUTE', sp.outputs[0]), 2), t.math('POWER', t.math('ABSOLUTE', sp.outputs[2]), 2))); an = t.math('ARCTAN2', sp.outputs[2], sp.outputs[0]); cv = t.node('ShaderNodeCombineXYZ'); t.set(cv.inputs[0], t.math('MULTIPLY', t.math('SINE', an), 6)); t.set(cv.inputs[1], t.math('MULTIPLY', t.math('COSINE', an), 6)); t.set(cv.inputs[2], t.math('MULTIPLY', rad, .25)); fb_ = t.noise(cv.outputs[0], 1.9, 4, .5); s.iris = t.node('ShaderNodeValue').outputs[0]; s.iris.default_value = 1.; rr = t.math('DIVIDE', rad, 6.2)
        base = t.ramp(rr, [(.0, hx('#020202')), (.165, hx('#020202')), (.185, hx('#ffd24a')), (.30, hx('#ff8a1a')), (.45, hx('#b32408')), (.52, hx('#1c0503')), (.56, hx('#cdbd98')), (.85, hx('#7c5a44'))]); fibre = t.mix(t.step(fb_, .35, .65), hx('#6b2a10'), hx('#ffffff')); ink_ = t.step(rr, .53, .56); c = t.mix(1., base, t.mix(ink_, fibre, hx('#ffffff')), 'MULTIPLY'); vein = t.step(t.noise(cv.outputs[0], .8, 6, .9), .60, .66); c = t.mix(t.math('MULTIPLY', t.math('MULTIPLY', vein, ink_), .8), c, hx('#8c1d12'))
        b = t.node('ShaderNodeBsdfPrincipled'); t.set(b.inputs['Base Color'], c); b.inputs['Roughness'].default_value = .06; t.set(b.inputs['Emission Color'], c); t.set(b.inputs['Emission Strength'], t.math('MULTIPLY', t.math('SUBTRACT', 1.25, ink_), s.iris)); finish(t, b.outputs[0]); sphere(6.2, (0, 0, 0), em, 64, parent=s.eye)
        fl = mat('mflesh', '#1d1413', .6, .22, scale=.8, rnd=.5); s.lids = []
        for sg in (1, -1): L = lathe([(6.75*math.sin(u), sg*6.75*math.cos(u)) for u in np.linspace(.02, 1.45, 16)], fl, 48, s.mask); L.location = (0, 3.4, 1.2); s.lids.append((L, sg))
        nf = 72; rg = [(6.7, -1.1), (7.3, -2.0), (8.3, -1.9), (9.4, -.6), (10.8, 1.6), (12.6, 4.6), (14.5, 9)]; V = [((q_+.42*math.sin(k*5.0*6.283/nf*3+j)*(j > 0)*.6+.35*noise.noise(Vector((k*.35, j*.9, 1))))*math.cos(6.283*k/nf), 3.4+y_+.75*noise.noise(Vector((math.cos(6.283*k/nf)*3.2, math.sin(6.283*k/nf)*3.2, j*.7))), 1.2+(q_*(1.16 if j > 2 else 1.0))*math.sin(6.283*k/nf)) for j, (q_, y_) in enumerate(rg) for k in range(nf)]; so = mesh('socket', V, [(j*nf+k, j*nf+(k+1) % nf, (j+1)*nf+(k+1) % nf, (j+1)*nf+k) for j in range(len(rg)-1) for k in range(nf)], fl, smooth=True, parent=s.mask); m_ = so.modifiers.new('s', 'SUBSURF'); m_.levels = m_.render_levels = 1
        s.lamp = link(bpy.data.objects.new('ml', bpy.data.lights.new('ml', 'POINT')), s.mask); s.lamp.location = (0, -7.5, -5.5); s.lamp.data.color = hx('#ff9a3a')[:3]; s.lamp.data.shadow_soft_size = 2; s.lamp.data.energy = 0
        # the cloak: rope, net, weed and torn sail, falling sixty metres
        rp = [mat(f'mrope{k}', c, .6, .9, scale=.5, rnd=.6) for k, c in enumerate(('#3d352a', '#5a4c38', '#2c2f22', '#6d5f45', '#1f1d1a'))]; T = []
        prof = lambda z: 9.5+13.5*(1-min(1, max(0, z/72))**1.6)+4.0*math.exp(-((z-58)/7)**2); s.T = []; col = lathe([(max(.3, prof(z)-2.4), z) for z in np.linspace(0, 74, 20)]+[(.2, 78)], dark, 32, s.body, sc=(1.10, .46)); hid = lambda x, y, z: y < 1.5 and abs(x) < 11.8 and 44.5 < z < 77
        for i in range(330):
            a = r.uniform(0, 6.283); z0 = r.uniform(56, 74) if r.rand() < .8 else r.uniform(30, 56); l = r.uniform(.45, 1.05)*z0; ph = r.uniform(0, 6.28); N = 14; P = []
            for k_ in range(N): z = z0-l*k_/(N-1); q_ = prof(z)+r.uniform(-.2, .6); aa = a+.10*math.sin(ph+k_*.5); P.append((1.12*q_*math.cos(aa), .74*q_*math.sin(aa), z))
            P = P[:next((k_ for k_, q_ in enumerate(P) if False), len(P))]; vis = [k_ for k_, q_ in enumerate(P) if not hid(*q_)]
            if len(vis) < 4: continue
            P = P[vis[0]:]; N = len(P); w = r.uniform(.28, .85); T.append(tube(P, [w*(1.05-.55*k_/(N-1)) for k_ in range(N)], rp[r.randint(5)], 6))
        o = join(T, 'cloak'); o.parent = s.body; cl, t = newmat('mcloth'); q = t.node('ShaderNodeTexCoord').outputs['Object']; c = t.ramp(t.noise(q, .22, 6, .6), [(.35, hx('#26251c')), (.52, hx('#4a4533')), (.68, hx('#75694b'))]); d1 = t.node('ShaderNodeBsdfDiffuse'); t.set(d1.inputs[0], c); tr = t.node('ShaderNodeBsdfTransparent'); mh = t.node('ShaderNodeMixShader'); t.set(mh.inputs[0], t.step(t.noise(q, .20, 5, .6), .40, .42)); t.l.new(tr.outputs[0], mh.inputs[1]); t.l.new(d1.outputs[0], mh.inputs[2]); finish(t, mh.outputs[0]); V = []; NA, NZ = 90, 30
        for j in range(NZ):
            z = 72-70*j/(NZ-1)
            for i in range(NA): a = 2*math.pi*i/NA; q_ = prof(z)+.5+1.1*math.sin(a*13+j*.10)*(.3+.7*j/NZ)+.6*math.sin(a*29+1); V.append((1.12*q_*math.cos(a), .74*q_*math.sin(a), z))
        mesh('robe', V, [(j*NA+i, (j+1)*NA+i, (j+1)*NA+(i+1) % NA, j*NA+(i+1) % NA) for j in range(NZ-1) for i in range(NA) if not (hid(*V[j*NA+i]) or hid(*V[(j+1)*NA+i]) or hid(*V[j*NA+(i+1) % NA]))], cl, smooth=True, parent=s.body); s.prof = prof
        s.pose()
    def pose(s, open_=0., lid=1., look=(0, 0), iris=1., tilt=(0, 0, 0), head=(0, -10, 60)):
        """lid 0 shut, 1 wide; look = degrees (right, up)"""
        s.mask.location = head; s.mask.rotation_euler = [R(x) for x in tilt]
        for e, sd in s.leaf: e.rotation_euler = (0, 0, R(-sd*108*open_))
        s.eye.rotation_euler = (R(-look[1]), 0, R(look[0])); s.iris.default_value = iris*open_
        for L, sg in s.lids: L.rotation_euler = (R(-sg*66*lid), 0, 0)
        s.lamp.data.energy = 5200*open_*iris*lid
    def shed(s):
        """The falls break over its shoulders and run down the cloak: same water, same clock as the island's fall (needs Hidden built first)."""
        m = next(o for o in bpy.data.objects if o.name.startswith('hfall')).data.materials[0]; r = np.random.RandomState(9)
        for sd in (-1, 1):
            for a0, a1, zt, zb, off, th in ((-4, 62, 66, -1, 1.5, 1.), (20, 48, 69, -1, 2.6, .8), (-30, 6, 67, -1, 1.8, .95), (56, 70, 44, -1, 1.6, .7)):
                nx, nz = 19, 54; V = []; U = []; E = []
                for i in range(nz):
                    k = i/(nz-1); z = zt+(zb-zt)*k; q = s.prof(min(z, 60))+off+.5*math.sin(k*9+a0)+2.2*k*k
                    for j in range(nx): u = 2*j/(nx-1)-1; a = R(-(a0+(a1-a0)*(j/(nx-1)))); q_ = q+.35*math.cos(j*1.3+k*4); fade = min(1, k*9); V.append((sd*1.12*q_*math.cos(a)*(1 if z < 60 else 1-.05*(z-60)), .78*q_*math.sin(a), z)); U.append((u*9+a0+sd*13, math.sqrt(2*max(0, 86-z*1.12)/9.81)*46)); E.append((1-abs(u)**2.2)*th*fade)
                o = mesh('shed', V, [(i*nx+j, i*nx+j+1, (i+1)*nx+j+1, (i+1)*nx+j) for i in range(nz-1) for j in range(nx-1)], m, uv=U, smooth=True, parent=s.body); o.data.attributes.new('edge', 'FLOAT', 'POINT').data.foreach_set('value', np.array(E, np.float32)); o.visible_shadow = False
