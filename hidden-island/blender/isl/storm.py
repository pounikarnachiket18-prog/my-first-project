"""Waterspout, rotating cloud wall, rain, lightning, spray and water on deck."""
from .world import *
from lib.realisland import scatter
def alpha_mat(name, col, a, emit=.0, rough=.9):
    """a(t) returns the opacity socket."""
    if name in MATS: return MATS[name]
    m, t = newmat(name); al = a(t); c = col(t) if callable(col) else hx(col); d = t.node('ShaderNodeBsdfDiffuse'); t.set(d.inputs[0], c); e = t.node('ShaderNodeEmission'); t.set(e.inputs[0], c); e.inputs[1].default_value = 1; e.name = 'glow'; mx = t.node('ShaderNodeMixShader'); mx.inputs[0].default_value = emit; t.l.new(d.outputs[0], mx.inputs[1]); t.l.new(e.outputs[0], mx.inputs[2])
    tr = t.node('ShaderNodeBsdfTransparent'); m2 = t.node('ShaderNodeMixShader'); t.set(m2.inputs[0], al); t.l.new(tr.outputs[0], m2.inputs[1]); t.l.new(mx.outputs[0], m2.inputs[2]); h = t.node('ShaderNodeGroup'); h.node_tree = haze_group(); t.l.new(m2.outputs[0], h.inputs[0])
    # haze only where the surface is opaque
    m3 = t.node('ShaderNodeMixShader'); t.set(m3.inputs[0], al); t.l.new(tr.outputs[0], m3.inputs[1]); t.l.new(mx.outputs[0], h.inputs[0]); t.l.new(h.outputs[0], m3.inputs[2]); o = t.node('ShaderNodeOutputMaterial'); t.l.new(m3.outputs[0], o.inputs[0]); return m
class Spout:
    """Funnel from sea to cloud: a dense twisting core inside two torn, faster-turning veils."""
    def __init__(s, base=(0, 230), H=170, r0=13., flare=120, grow=1., spin=1.9, seed=0):
        s.b = base; s.H = H; s.r0 = r0; s.fl = flare; s.spin = spin; s.grow = grow; s.val = []; s.L = []; s.nz = 120; s.na = 88
        for k, (sc, al) in enumerate(((1., None), (1.22, .50), (1.55, .30))):
            m = s.mat(k, al); th = np.linspace(0, 2*math.pi, s.na+1); zz = np.linspace(0, 1, s.nz); U = [(a, z) for z in zz for a in th]; F = [(i*(s.na+1)+j, i*(s.na+1)+j+1, (i+1)*(s.na+1)+j+1, (i+1)*(s.na+1)+j) for i in range(s.nz-1) for j in range(s.na)]; o = mesh('funnel', [(0, 0, 0)]*len(U), F, m, uv=U, smooth=True); o.visible_shadow = k == 0; s.L.append((o, sc))
        s.U = np.array(U); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
        s.sp = Droplets(2600, '#dbe8e8', .22, seed=5)
    def mat(s, k, al):
        m, t = newmat(f'funnel{k}'); uv = t.node('ShaderNodeTexCoord').outputs['UV']; sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], uv); v = t.node('ShaderNodeValue'); s.val.append(v); z = sp.outputs[1]
        a = t.math('ADD', t.math('ADD', sp.outputs[0], t.math('MULTIPLY', z, 9.0-1.5*k)), t.math('MULTIPLY', v.outputs[0], -(1+.35*k))); cv = t.node('ShaderNodeCombineXYZ'); t.set(cv.inputs[0], t.math('COSINE', a)); t.set(cv.inputs[1], t.math('SINE', a)); t.set(cv.inputs[2], t.math('MULTIPLY', z, 1.8+.7*k))
        n = t.noise(cv.outputs[0], 2.1+.5*k, 6, .9, .60); n2 = t.noise(cv.outputs[0], 6.5, 3, .5); q = t.math('ADD', t.math('MULTIPLY', n, .75), t.math('MULTIPLY', n2, .25)); col = t.ramp(q, [(.32, hx('#141d25')), (.45, hx('#2c3a44')), (.55, hx('#566770')), (.65, hx('#97a7aa')), (.76, hx('#dde6e4'))])
        d = t.node('ShaderNodeBsdfDiffuse'); t.set(d.inputs[0], col); e = t.node('ShaderNodeEmission'); t.set(e.inputs[0], col); e.inputs[1].default_value = .55; e.name = 'glow'; mx = t.node('ShaderNodeMixShader'); mx.inputs[0].default_value = .45; t.l.new(d.outputs[0], mx.inputs[1]); t.l.new(e.outputs[0], mx.inputs[2]); h = t.node('ShaderNodeGroup'); h.node_tree = haze_group(); t.l.new(mx.outputs[0], h.inputs[0])
        lw = t.node('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; fc = t.math('SUBTRACT', 1, lw.outputs['Facing']); o = t.node('ShaderNodeOutputMaterial'); tr = t.node('ShaderNodeBsdfTransparent'); m2 = t.node('ShaderNodeMixShader')
        a_ = t.step(fc, .04, .30) if al is None else t.math('MULTIPLY', t.math('MULTIPLY', t.step(q, .50, .66), t.step(fc, .05, .45)), al*1.5); t.set(m2.inputs[0], a_); t.l.new(tr.outputs[0], m2.inputs[1]); t.l.new(h.outputs[0], m2.inputs[2]); t.l.new(m2.outputs[0], o.inputs[0]); return m
    def axis(s, z, t):   # z 0..1; the foot trails, the waist snakes
        k = z*(1-z)*4; return s.b[0]+k*(16*np.sin(z*4.2-t*.55)+7*np.sin(z*9-t*1.3))-22*(1-z)**2, s.b[1]+k*(12*np.cos(z*3.6-t*.45))
    def rad(s, z): return s.r0*(.62+.75*np.exp(-z/.05)+1.1*z)+s.fl*np.clip(z-.42, 0, 1)**2.3*2.9
    def at(s, t, grow=None, touch=0.):      # touch 0..1: the pointed tip opens into a full foot once it has reached the sea
        g = s.grow if grow is None else grow; a = s.U[:, 0]; z = s.U[:, 1]
        for (o, sc), v in zip(s.L, s.val):
            q = 1-(1-z)*min(1, g) if g < 1 else z; cx, cy = s.axis(q, t); r = s.rad(q)*sc*(1+.10*np.sin(3*a+q*26-t*s.spin*3)+.06*np.sin(5*a-q*31-t*s.spin*4)); r = r*(np.clip((z+.02)/.25, 0, 1)**.7*(1-touch)+touch if g < 1 or touch else 1); V = np.stack([cx+r*np.cos(a), cy+r*np.sin(a), q*s.H], -1); o.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); o.data.update(); v.outputs[0].default_value = t*s.spin
        if g >= .98:   # spray thrown out of the foot in a rising spiral
            n = s.sp.n; r = np.random.RandomState(3); ph = r.rand(n); q = (ph+t*(.25+.2*r.rand(n))) % 1; an = r.rand(n)*6.283+t*(2.4-1.2*q)+0*ph; rr = s.r0*(1.0+2.3*q**.8+.5*r.rand(n)); cx, cy = s.axis(np.zeros(1), t); P = np.stack([cx+rr*np.cos(an), cy+rr*np.sin(an), 26*(1-(1-q)**2)*(1-.75*q)*(.3+r.rand(n))], -1); s.sp.set(P, (.22+.95*r.rand(n)**3)*np.sin(math.pi*np.clip(q*.97+.03, 0, 1)), None)
        else: s.sp.set(np.zeros((s.sp.n, 3))-900, np.zeros(s.sp.n), None)
    def dimple(s, t):   # sea is heaped and whitened under the funnel
        def f(X, Y, Z, foam):
            cx, cy = s.axis(np.zeros(1), t); d = np.hypot(X-cx, Y-cy); an = np.arctan2(Y-cy, X-cx); k = np.exp(-(d/(s.r0*3.4))**2); return Z+k*(3.4+1.4*np.sin(an*3+d*.35-t*5)), np.maximum(foam, np.clip(1.5*np.exp(-(d/(s.r0*4.6))**2)*(.7+.4*np.sin(an*2+d*.20-t*3)), 0, 1))
        return f
_ICO = None
class Droplets:
    """Cheap water: hundreds of little faceted beads in one mesh, stretched along their motion."""
    def __init__(s, n, col='#e8f4f5', emit=.35, seed=0, parent=None):
        s.n = n; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); s.v = np.array([v.co[:] for v in bm.verts]); f = np.array([[v.index for v in q.verts] for q in bm.faces]); bm.free(); k = len(s.v); F = (f[None]+np.arange(n)[:, None, None]*k).reshape(-1, 3); m = mat(f'bead{col}{emit}', col, .08, .25, emit=emit); s.o = mesh('beads', np.zeros((n*k, 3)), F, m, smooth=True, parent=parent); s.o.visible_shadow = False
    def set(s, P, r, vel=None, stretch=.05, cap=2.2):
        V = s.v[None]*np.asarray(r)[:, None, None]
        if vel is not None:
            sp = np.linalg.norm(vel, axis=1)+1e-6; d = vel/sp[:, None]; al = np.einsum('nki,ni->nk', V, d); V = V+al[..., None]*d[:, None]*np.minimum(cap, sp*stretch)[:, None, None]
        s.o.data.vertices.foreach_set('co', (V+np.asarray(P)[:, None]).astype(np.float32).ravel()); s.o.data.update()
class Burst:
    """A wave breaking against timber: a rising, curling sheet of water that tears into beads and falls with gravity."""
    def __init__(s, ship, p0, p1, t0, up=9., inn=4.5, n=1100, seed=0, big=.10):
        s.sh = ship; s.t0 = t0; r = s.r = np.random.RandomState(seed); n *= 4; s.d = Droplets(n, '#eaf4f4', .55); u = r.rand(n); s.P = np.outer(1-u, p0)+np.outer(u, p1); side = 1 if p0[1] > 0 else -1; pw = np.sin(math.pi*np.clip(u, .03, .97))**.6; s.V = np.stack([r.normal(0, 1.5, n), -side*inn*r.uniform(-.25, 1.25, n)*pw, up*r.uniform(.35, 1.12, n)*pw], -1); s.r_ = .062*r.rand(n)**2.4+.014; s.dl = r.rand(n)*.22; s.d.o.parent = ship.root; s.side = side
        nu, nv = 46, 14; s.nu, s.nv = nu, nv; F = [(i*nv+j, i*nv+nv+j, i*nv+nv+j+1, i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]; U = [(i/(nu-1), j/(nv-1)) for i in range(nu) for j in range(nv)]; s.val = None
        def a(t):
            uv = t.node('ShaderNodeTexCoord').outputs['UV']; sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], uv); v = t.node('ShaderNodeValue'); v.name = 'tear'; n_ = t.noise(t.mapping(uv, (13, 5, 1)), 2.6, 7, .6, .68); return t.math('MULTIPLY', t.step(t.math('SUBTRACT', t.math('SUBTRACT', t.math('ADD', n_, .36), t.math('MULTIPLY', sp.outputs[1], .42)), v.outputs[0]), .40, .50), .92)
        def c(t): uv = t.node('ShaderNodeTexCoord').outputs['UV']; return t.ramp(t.noise(t.mapping(uv, (12, 3.5, 1)), 2.4, 6, .5, .65), [(.36, hx('#7fb4b6')), (.46, hx('#c3dfde')), (.56, hx('#f3faf9'))])
        nm = f'sheet{seed}_{t0}'; m = alpha_mat(nm, c, a, .5); s.tear = m.node_tree.nodes['tear']; s.o = mesh('sheet', np.zeros((nu*nv, 3)), F, m, uv=U, smooth=True, parent=ship.root); s.o.visible_shadow = False; s.a = np.array(p0, float); s.b = np.array(p1, float); s.up = up; s.inn = inn; s.O = [s.o]; s.fz = [Fizz(np.array(p0)*(1-k)+np.array(p1)*k, ship.root, seed*10+i) for i, k in enumerate((.12, .26, .40, .54, .68, .82))]; x_ = np.linspace(0, 1, nu); s.ed = .92+.16*np.sin(x_*17+seed)+.10*np.sin(x_*41+seed*2)
    def at(s, t, cam=None):
        u = t-s.t0; q = np.clip(u-s.dl, 0, 9)[:, None]; P = s.P+s.V*q+np.array([0, 0, -4.905])*q*q; near = .55 if cam is None else .55*np.clip((np.linalg.norm(P-np.array(s.sh.root.matrix_world.inverted()@cam.location), axis=1)-.8)/7, 0, 1); on = (u > s.dl) & (P[:, 2] > S.deckz(0)-3); s.d.set(np.where(on[:, None], P, -900), np.where(on, s.r_*near*np.clip(1.25-u*.32, 0, 1), 0), s.V+np.array([0, 0, -9.81])*q, .42, 5.)
        s.o.hide_render = not 0 < u < 1.75
        for i, z in enumerate(s.fz): z.at(u-.05*i, s.up, -s.side*s.inn)
        if s.o.hide_render: return
        U = np.linspace(0, 1, s.nu); k = np.linspace(0, 1, s.nv); pw = np.sin(math.pi*np.clip(U, .02, .98))**.6*s.ed; tt = np.outer(np.ones(s.nu), k)*u; base = np.outer(1-U, s.a)+np.outer(U, s.b); z = pw[:, None]*s.up*.86*tt-4.905*tt*tt; y = -s.side*(pw[:, None]*s.inn*.8*tt*(1+.5*k[None])); V = base[:, None, :]+np.stack([np.zeros_like(z)+.35*np.sin(U*19+u*3)[:, None]*k[None], y, z], -1); s.o.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); s.o.data.update(); s.tear.outputs[0].default_value = max(0, u-.35)*.42
class Fizz:
    """Soft cloud of atomised water that swells and thins inside the burst."""
    def __init__(s, p, parent, seed):
        m, t = newmat(f'fizz{len(MATS)}'); lw = t.node('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; q = t.node('ShaderNodeTexCoord').outputs['Object']; n = t.noise(q, 2.6, 6, .5, .62); n.node.inputs['Vector'].links[0].from_socket; v = t.node('ShaderNodeValue'); s.v = v.outputs[0]; f = t.math('POWER', t.math('SUBTRACT', 1, lw.outputs['Facing']), 2.6); a = t.math('MULTIPLY', t.math('MULTIPLY', f, t.step(n, .36, .62)), t.math('MULTIPLY', s.v, t.node('ShaderNodeLightPath').outputs['Is Camera Ray'])); e = t.node('ShaderNodeEmission'); e.inputs[0].default_value = hx('#e6f1f0'); e.inputs[1].default_value = 1.15; tr = t.node('ShaderNodeBsdfTransparent'); mx = t.node('ShaderNodeMixShader'); t.set(mx.inputs[0], a); t.l.new(tr.outputs[0], mx.inputs[1]); t.l.new(e.outputs[0], mx.inputs[2]); o = t.node('ShaderNodeOutputMaterial'); t.l.new(mx.outputs[0], o.inputs[0])
        s.o = sphere(1, (0, 0, 0), m, 24, parent=parent); s.p = np.array(p, float); s.s = seed; s.o.visible_shadow = s.o.visible_diffuse = s.o.visible_glossy = False
    def at(s, u, up, vy):
        s.o.hide_render = not 0 < u < 1.9
        if s.o.hide_render: return
        s.o.location = s.p+np.array([math.sin(s.s)*.5*u, vy*.45*u, up*.42*u-2.9*u*u]); r = .5+1.25*(1-math.exp(-2.6*u)); s.o.scale = (r*1.1, r*.9, r); s.o.rotation_euler = (s.s, u*.5, s.s*2); s.v.default_value = .62*min(1, u*9)*max(0, 1-u/1.5)**1.5
class DeckWash:
    """Knee-deep water sluicing across the planks and out through the lee scuppers."""
    def __init__(s, ship, x0=-8, x1=13, t0=0, side=1, dur=3.2):
        s.sh = ship; s.t0 = t0; s.side = side; s.dur = dur; nx, ny = 60, 26; s.n = (nx, ny); s.x = np.linspace(x0, x1, nx); w = np.array([S.half(v)*.88 for v in s.x]); s.Y = np.outer(w, np.linspace(-1, 1, ny)); s.X = np.repeat(s.x[:, None], ny, 1); s.Z = np.array([S.deckz(v) for v in s.x])[:, None]+np.zeros((nx, ny))
        def a(t):
            p = t.node('ShaderNodeTexCoord').outputs['Object']; v = t.node('ShaderNodeCombineXYZ'); v.name = 'flow'; ad = t.node('ShaderNodeVectorMath', operation='ADD'); t.set(ad.inputs[0], p); t.set(ad.inputs[1], v.outputs[0]); n_ = t.noise(t.mapping(ad.outputs[0], (1, .55, 1)), .8, 5, 1.1, .6); at = t.node('ShaderNodeAttribute', attribute_name='wet').outputs['Fac']; s.nn = n_; return t.math('MULTIPLY', t.step(t.math('ADD', n_, t.math('SUBTRACT', at, 1)), .44, .60), .60)
        def c(t): return t.ramp(s.nn, [(.44, hx('#eef7f5')), (.53, hx('#b4d2d1')), (.66, hx('#6d9ea2'))])
        m = alpha_mat(f'wash{t0}', c, a, .12); s.fl = m.node_tree.nodes['flow']; F = [(i*ny+j, i*ny+ny+j, i*ny+ny+j+1, i*ny+j+1) for i in range(nx-1) for j in range(ny-1)]; s.o = mesh('wash', np.zeros((nx*ny, 3)), F, m, smooth=True, parent=ship.root); s.o.data.attributes.new('wet', 'FLOAT', 'POINT'); s.o.visible_shadow = False
    def at(s, t):
        u = (t-s.t0)/s.dur; s.o.hide_render = not 0 < u < 1
        if s.o.hide_render: return
        f = -s.side*(s.Y/5.0); front = ease(u, 0, .38)*2.6-1.2; tail = ease(u, .32, .92)*2.5-1.35; k = np.clip((front-f)/.35, 0, 1)*np.clip((f-tail)/.5, 0, 1); dep = k*(.035+.13*np.exp(-((front-f)/.3)**2)+.05*np.sin(s.X*2.1+t*5)*np.cos(s.Y*1.7-t*7)); s.o.data.vertices.foreach_set('co', np.stack([s.X, s.Y, s.Z+.02+np.maximum(0, dep)], -1).astype(np.float32).ravel()); s.o.data.attributes['wet'].data.foreach_set('value', k.astype(np.float32).ravel()); s.o.data.update(); s.fl.inputs[1].default_value = s.side*t*3.6; s.fl.inputs[0].default_value = t*.5
class Rain:
    """Wind-driven streaks in a box carried in front of the lens; k scales the drops for wide shots."""
    def __init__(s, n=700, k=1., wind=(7, -3), box_=(9, 14, 9), op=.42, seed=0):
        r = np.random.RandomState(seed); s.k = k; s.n = n; s.B = np.array(box_)*k; s.P = r.rand(n, 3)*s.B; s.v = np.array([wind[0], wind[1], -17.])*(.6+.4*k); s.w = (.0035+.006*r.rand(n))*k; s.L = (.022+.022*r.rand(n)); s.sp = .85+.3*r.rand(n); m, t = newmat(f'rain{seed}{k}'); e = t.node('ShaderNodeEmission'); e.inputs[0].default_value = hx('#c4d4da'); e.inputs[1].default_value = .9; tr = t.node('ShaderNodeBsdfTransparent'); mx = t.node('ShaderNodeMixShader'); t.set(mx.inputs[0], t.math('MULTIPLY', t.node('ShaderNodeLightPath').outputs['Is Camera Ray'], op)); s.op = mx; t.l.new(tr.outputs[0], mx.inputs[1]); t.l.new(e.outputs[0], mx.inputs[2]); o = t.node('ShaderNodeOutputMaterial'); t.l.new(mx.outputs[0], o.inputs[0])
        s.o = mesh('rain', np.zeros((n*4, 3)), np.arange(n*4).reshape(-1, 4), m); s.o.visible_shadow = s.o.visible_diffuse = s.o.visible_glossy = False
    def at(s, t, cam):
        c = np.array(cam.location); f = np.array(cam.rotation_euler.to_matrix()@Vector((0, 0, -1))); o = c+f*s.B.min()*.62-s.B/2; P = o+(s.P+np.outer(s.sp*t, s.v)-o) % s.B; d = s.v/np.linalg.norm(s.v); view = P-c; dist = np.linalg.norm(view, axis=1); side = np.cross(view, d); side /= np.linalg.norm(side, axis=1)[:, None]+1e-6; L = np.outer(s.L*np.linalg.norm(s.v), d)*(1 if s.k < 3 else 1.6); w = side*(s.w*(dist > 1.8*s.k))[:, None]; s.o.data.vertices.foreach_set('co', np.stack([P-w, P+w, P+w*.4-L, P-w*.4-L], 1).astype(np.float32).ravel()); s.o.data.update()
class Clouds:
    """Rotating wall cloud: sculpted puffs on counter-sheared rings above the funnel."""
    def __init__(s, c=(0, 260), base=150, rings=((48, 16, 27), (88, 24, 36), (140, 30, 48), (205, 34, 62), (290, 38, 80), (400, 44, 100)), seed=0, dark='#0f171e', lite='#4f5f68'):
        s.c = c; col = bpy.data.collections.new('puffs'); r = np.random.RandomState(seed); m, t = newmat('cloudpuff'); g = t.node('ShaderNodeNewGeometry'); sp = t.node('ShaderNodeSeparateXYZ'); t.set(sp.inputs[0], g.outputs['Normal']); p = g.outputs['Position']; n = t.noise(p, .05, 6, .4, .6); lt = t.node('ShaderNodeVectorMath', operation='DOT_PRODUCT'); t.set(lt.inputs[0], g.outputs['Normal']); lt.inputs[1].default_value = (-.62, -.60, -.28); k = t.math('ADD', t.math('MULTIPLY', n, .42), t.math('ADD', .24, t.math('MULTIPLY', lt.outputs['Value'], .26))); cc = t.ramp(k, [(.30, hx(dark)), (.47, tuple((a+b)/2 for a, b in zip(hx(dark), hx(lite)))), (.66, hx(lite)), (.80, hx('#93a3a3'))]); d = t.node('ShaderNodeBsdfDiffuse'); t.set(d.inputs[0], cc); e = t.node('ShaderNodeEmission'); t.set(e.inputs[0], cc); e.inputs[1].default_value = .42; e.name = 'glow'; ad = t.node('ShaderNodeAddShader'); t.l.new(d.outputs[0], ad.inputs[0]); t.l.new(e.outputs[0], ad.inputs[1]); finish(t, ad.outputs[0]); s.m = m
        for i in range(4):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
            for v in bm.verts: q = v.co.copy(); v.co *= 1+.34*noise.noise(q*1.5+Vector((i*5, 0, 0)))+.18*abs(noise.noise(q*3.6+Vector((i*5, 9, 0))))+.07*abs(noise.noise(q*8)); v.co.z *= .62
            o = from_bm(f'puff{i}', bm, m, True)
            for c_ in list(o.users_collection): c_.objects.unlink(o)
            col.objects.link(o)
        s.R = []
        for q, (rad, n_, sz) in enumerate(rings):
            P = []; I = []; C = []; Q = []
            for i in range(n_):
                a = 2*math.pi*(i+r.uniform(-.3, .3))/n_; rr = rad*r.uniform(.86, 1.16); P.append((rr*math.cos(a), rr*math.sin(a), base-c[1]*0+q*7+12*math.sin(a*2+q)+r.uniform(-6, 9)+sz*.15)); I.append(r.randint(4)); C.append(sz*r.uniform(.62, 1.05)); Q.append((r.uniform(-.15, .15), r.uniform(-.15, .15), r.rand()*6.28))
            o = scatter(P, I, C, Q, col); o.location = (c[0], c[1], 0); o.visible_shadow = False; s.R.append((o, .34/(1+q*.62)))
    def at(s, t):
        for o, w in s.R: o.rotation_euler = (0, 0, w*t)
def storm_sky(k=1., glow='#93a9a5', seed=11):
    """k 0 = fair, 1 = under the storm. A pale break near the horizon keeps silhouettes readable."""
    mixh = lambda a, b: '#'+''.join('%02x' % int(int(a[i:i+2], 16)*(1-k)+int(b[i:i+2], 16)*k) for i in (1, 3, 5))
    sky(mixh('#3f86cc', '#8b9f9c'), mixh('#bfe0ea', glow), .55-.17*k, 1.-.28*k, mixh('#ffffff', '#76888a'), seed); s = sun(24, -118, 6-3.6*k, mixh('#fff0cc', '#cfe0e6'), 3); set_haze(1150-150*k, mixh('#a9d6e0', glow), 1-.32*k); return s
class Lightning:
    """Forked bolt plus a flash that reaches the clouds, the sea and the faces. times = strike moments in seconds."""
    def __init__(s, times, p=(-60, 330, 215), az=170, power=9., seed=1):
        s.t = times; s.l = sun(38, az, 0, '#cfe0ff', 1.); s.l.visible_glossy = False; s.pw = power; rs = random.Random(seed); m = mat('bolt', '#f4f8ff', flat=True); s.o = []; s.g = []
        for q, _ in enumerate(times):
            a = Vector(p)+Vector((rs.uniform(-60, 60), rs.uniform(-10, 40), 0)); pts = [a]; seg = []
            while pts[-1].z > 0: pts.append(pts[-1]+Vector((rs.uniform(-11, 11), rs.uniform(-4, 4), -rs.uniform(9, 17))))
            seg.append(tube(pts, [1.5-.9*i/len(pts) for i in range(len(pts))], m, 5))
            for b in range(4):
                i = rs.randrange(2, len(pts)-5); w = [pts[i]]; dx = rs.choice((-1, 1))
                for _ in range(rs.randrange(4, 8)): w.append(w[-1]+Vector((dx*rs.uniform(4, 13), rs.uniform(-3, 3), -rs.uniform(5, 12))))
                seg.append(tube(w, [.7*(1-j/len(w))+.08 for j in range(len(w))], m, 4))
            for o in seg: o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
            s.o.append(seg)
        s.glow = [(n, n.inputs[1].default_value) for mt in bpy.data.materials if mt.node_tree for n in mt.node_tree.nodes if n.name == 'glow' and mt.name.startswith(('cloud', 'funnel'))]; s.w = [(n, n.inputs[1].default_value) for n in bpy.context.scene.world.node_tree.nodes if n.bl_idname == 'ShaderNodeBackground']
    def level(s, t):   # one flash that blooms in two frames and fades; no strobing
        return max([min(1, (t-a)/.05)*math.exp(-max(0, t-a-.07)*4.5) for a in s.t if 0 <= t-a < 1.4] or [0])
    def at(s, t):
        k = s.level(t); s.l.data.energy = s.pw*k
        for a, seg in zip(s.t, s.o):
            for o in seg: o.hide_render = not 0 <= t-a < .24
        for n, b in s.glow: n.inputs[1].default_value = b*(1+1.7*k)
        for n, b in s.w: n.inputs[1].default_value = b*(1+.8*k)
