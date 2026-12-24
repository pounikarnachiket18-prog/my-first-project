"""Premium look: physically based materials, implicit sculpting (smooth-blended solids), hair strands."""
import bpy, math, os, sys, random, importlib.util
import numpy as np
from mathutils import Vector, Matrix
from skimage.measure import marching_cubes
R = math.radians
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); TEX = ROOT+'/textures/'
_p = os.path.join(os.path.dirname(ROOT), 'impossible-camouflage', 'blender', 'lib')      # earlier film's helpers and ship, reused read-only
_s = importlib.util.spec_from_file_location('iclib', _p+'/__init__.py', submodule_search_locations=[_p]); _k = importlib.util.module_from_spec(_s); sys.modules['iclib'] = _k; _s.loader.exec_module(_k)
import iclib.core as C  # noqa: E402
NT, hx, mesh, tube, lathe, sphere, box, empty, link, area, camera, aim, text = C.NT, C.hx, C.mesh, C.tube, C.lathe, C.sphere, C.box, C.empty, C.link, C.area, C.camera, C.aim, C.text
M = {}
def reset(): C.reset(); M.clear()
# ------------------------------------------------------------------ materials
def _new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); t = NT(m.node_tree); b = t.node('ShaderNodeBsdfPrincipled'); o = t.node('ShaderNodeOutputMaterial'); t.l.new(b.outputs[0], o.inputs[0]); M[name] = m; return m, t, b
def _bump(t, b, h, dist, strength=1.):
    n = t.node('ShaderNodeBump'); t.set(n.inputs['Height'], h); n.inputs['Distance'].default_value = dist; n.inputs['Strength'].default_value = strength; t.l.new(n.outputs[0], b.inputs['Normal'])
def _obj(t): return t.node('ShaderNodeTexCoord').outputs['Object']
def skin(name, col, flush='#c9402c'):
    if name in M: return M[name]
    m, t, b = _new(name); v = _obj(t); red = t.node('ShaderNodeAttribute', attribute_name='flush').outputs['Fac']; dark = t.node('ShaderNodeAttribute', attribute_name='dark').outputs['Fac']
    n = t.noise(v, 9, 4, .3); c = hx(col); lo = tuple(x*.86 for x in c[:3])+(1,); c1 = t.ramp(n, [(.3, lo), (.7, c)])
    c2 = t.mix(red, c1, hx(flush)); c3 = t.mix(dark, c2, hx('#3a0d0c')); t.set(b.inputs['Base Color'], c3)
    b.inputs['Subsurface Weight'].default_value = .32; b.inputs['Subsurface Radius'].default_value = (1., .32, .16); b.inputs['Subsurface Scale'].default_value = .045
    t.set(b.inputs['Roughness'], t.ramp(t.noise(v, 30, 2), [(.3, (.38,)*3), (.7, (.52,)*3)])); b.inputs['Coat Weight'].default_value = .12; b.inputs['Coat Roughness'].default_value = .3
    _bump(t, b, t.math('ADD', t.math('MULTIPLY', t.noise(v, 170, 2), .6), t.math('MULTIPLY', n, 1.2)), .0022, .55); return m
def cloth(name, col, weave=520, rough=.85, sheen=.5, vary=.22, twill=True):
    if name in M: return M[name]
    m, t, b = _new(name); v = _obj(t); c = hx(col); n = t.noise(v, 5, 5, .4); f = t.noise(v, 60, 3)
    k = t.math('ADD', t.math('MULTIPLY', n, .7), t.math('MULTIPLY', f, .3)); t.set(b.inputs['Base Color'], t.ramp(k, [(.3, tuple(x*(1-vary) for x in c[:3])), (.7, tuple(min(1, x*(1+vary)) for x in c[:3]))]))
    b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .4; b.inputs['Sheen Tint'].default_value = tuple(min(1, x*1.5+.12) for x in c[:3])+(1,)
    hs = []
    for sc in ((1, 1, 1), (1, 1, -1)) if twill else ((1, 1, 0), (0, 0, 1)):
        w = t.node('ShaderNodeTexWave', wave_type='BANDS', bands_direction='DIAGONAL' if twill else 'X' if sc[2] == 0 else 'Z'); t.set(w.inputs['Vector'], t.mapping(v, sc if twill else (1, 1, 1))); w.inputs['Scale'].default_value = weave/3.2; w.inputs['Distortion'].default_value = .6; hs.append(w.outputs['Fac'])
    _bump(t, b, t.math('ADD', t.math('ADD', hs[0], t.math('MULTIPLY', hs[1], .6)), t.math('MULTIPLY', f, 2.)), .0007, .5); return m
def metal(name, col, rough=.28, wear=.5):
    if name in M: return M[name]
    m, t, b = _new(name); v = _obj(t); n = t.noise(v, 14, 6, .5, .62); c = hx(col); t.set(b.inputs['Base Color'], t.ramp(n, [(.3, tuple(x*(1-wear*.7) for x in c[:3])), (.6, c)])); b.inputs['Metallic'].default_value = 1
    t.set(b.inputs['Roughness'], t.ramp(t.noise(v, 22, 5, .6), [(.3, (rough*.7,)*3), (.7, (min(1, rough*1.7),)*3)])); _bump(t, b, n, .002, .35); return m
def plain(name, col, rough=.5, coat=0, metalness=0, emit=0, sss=0, bump=0):
    if name in M: return M[name]
    m, t, b = _new(name); b.inputs['Base Color'].default_value = hx(col); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .06; b.inputs['Metallic'].default_value = metalness
    if emit: b.inputs['Emission Color'].default_value = hx(col); b.inputs['Emission Strength'].default_value = emit
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Scale'].default_value = .02
    if bump: _bump(t, b, t.noise(_obj(t), bump, 4), .003, .5)
    return m
def pbr(name, tex, size=1., tint=None, rough=1., nor=1., uv=True, sat=1., val=1., rot=0, wet=0):
    """Scanned surface; UVs are in metres when uv, else box-projected from object space."""
    if name in M: return M[name]
    m, t, b = _new(name); tc = t.node('ShaderNodeTexCoord'); mp = t.node('ShaderNodeMapping'); t.l.new(tc.outputs['UV' if uv else 'Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = (1/size,)*3; mp.inputs['Rotation'].default_value = (0, 0, rot)
    def im(k, data):
        n = t.node('ShaderNodeTexImage'); n.image = bpy.data.images.load(f'{TEX}{tex}_{k}.jpg', check_existing=True); t.l.new(mp.outputs[0], n.inputs[0])
        if data: n.image.colorspace_settings.name = 'Non-Color'
        if not uv: n.projection = 'BOX'; n.projection_blend = .25
        return n.outputs[0]
    c = im('col', 0); h = t.node('ShaderNodeHueSaturation'); t.set(h.inputs['Color'], c); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; c = h.outputs[0]
    if tint: c = t.mix(1, c, hx(tint), 'MULTIPLY')
    big = t.noise(tc.outputs['Object'], .7, 4, .6); g = t.node('ShaderNodeCombineColor'); k = t.math('ADD', .72, t.math('MULTIPLY', big, .55)); [t.set(g.inputs[i], k) for i in range(3)]; t.set(b.inputs['Base Color'], t.mix(1, c, g.outputs[0], 'MULTIPLY'))
    r = t.math('MULTIPLY', im('rough', 1), rough)
    if wet: r = t.math('MULTIPLY', r, t.ramp(big, [(.42, (.25,)*3), (.58, (1,)*3)]))
    t.set(b.inputs['Roughness'], r); nm = t.node('ShaderNodeNormalMap'); t.set(nm.inputs['Color'], im('nor', 1)); nm.inputs['Strength'].default_value = nor
    if uv: t.l.new(nm.outputs[0], b.inputs['Normal'])
    else: _bump(t, b, t.node('ShaderNodeRGBToBW').outputs[0] if False else c, .004*nor, .7)
    return m
def hairmat(name, col, rough=.32):
    if name in M: return M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); t = NT(m.node_tree); h = t.node('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'COLOR'; h.inputs['Color'].default_value = hx(col); h.inputs['Roughness'].default_value = rough; h.inputs['Radial Roughness'].default_value = .45; [setattr(i, 'default_value', .35) for i in h.inputs if i.name == 'Random Color']
    o = t.node('ShaderNodeOutputMaterial'); t.l.new(h.outputs[0], o.inputs[0]); M[name] = m; return m
def eyemat(name, iris):
    """Object space: -Y is the gaze. Pupil, streaked iris, limbal ring, veined sclera, glassy coat."""
    if name in M: return M[name]
    m, t, b = _new(name); v = _obj(t); s = t.node('ShaderNodeSeparateXYZ'); t.set(s.inputs[0], v); x, y, z = s.outputs
    r = t.math('SQRT', t.math('ADD', t.math('MULTIPLY', x, x), t.math('MULTIPLY', z, z))); a = t.math('ARCTAN2', x, z); cv = t.node('ShaderNodeCombineXYZ'); t.set(cv.inputs[0], t.math('MULTIPLY', a, 5)); t.set(cv.inputs[1], t.math('MULTIPLY', r, 5)); st = t.noise(cv.outputs[0], 3, 3, .3)
    c = hx(iris); lo = tuple(q*.35 for q in c[:3]); hi = tuple(min(1, q*1.9+.03) for q in c[:3]); ic = t.ramp(st, [(.3, lo), (.7, hi)])
    q = t.math('DIVIDE', r, .5); inner = t.ramp(q, [(.40, (1, 1, 1)), (.95, (.55, .55, .55))]); ic = t.mix(1, ic, inner, 'MULTIPLY'); front = t.math('LESS_THAN', y, 0)
    sc = t.ramp(t.noise(v, 2.2, 4, .6), [(.3, (.80, .74, .70)), (.6, (.90, .88, .86))]); col = t.mix(t.math('MULTIPLY', front, t.step(q, 1.03, .95) if False else t.ramp(q, [(.93, (1,)*3), (1.02, (0,)*3)])), sc, ic)
    ring = t.ramp(q, [(.80, (0,)*3), (.92, (1,)*3), (1.03, (0,)*3)]); col = t.mix(t.math('MULTIPLY', t.math('MULTIPLY', ring, front), .85), col, (.012, .010, .012, 1)); col = t.mix(t.math('MULTIPLY', front, t.ramp(q, [(.40, (1,)*3), (.46, (0,)*3)])), col, (.002, .002, .003, 1))
    t.set(b.inputs['Base Color'], col); b.inputs['Roughness'].default_value = .25; b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .015; b.inputs['Coat IOR'].default_value = 1.5; b.inputs['Subsurface Weight'].default_value = .1; b.inputs['Subsurface Scale'].default_value = .02; return m
# ------------------------------------------------------------------ implicit sculpting
def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b+(a-b)*h-k*h*(1-h)
class Clay:
    """Accumulates solids on a grid; k is the blend radius."""
    def __init__(s, lo, hi, res):
        s.lo = np.array(lo, np.float32); s.res = res; ax = [np.arange(l, h, res, dtype=np.float32) for l, h in zip(lo, hi)]; s.P = np.stack(np.meshgrid(*ax, indexing='ij'), -1); s.d = np.full(s.P.shape[:3], 9., np.float32)
    def _loc(s, c, rot):
        q = s.P-np.array(c, np.float32)
        if rot is not None: q = q@np.array(rot.to_matrix() if hasattr(rot, 'to_matrix') else rot, np.float32)
        return q
    def f_ell(s, c, r, rot=None): q = s._loc(c, rot)/np.array(r, np.float32); k0 = np.sqrt((q*q).sum(-1)); q2 = q/np.array(r, np.float32); k1 = np.sqrt((q2*q2).sum(-1))+1e-6; return k0*(k0-1)/k1
    def f_cap(s, a, b, ra, rb=None):
        a = np.array(a, np.float32); b = np.array(b, np.float32); rb = ra if rb is None else rb; pa = s.P-a; ba = b-a; h = np.clip((pa@ba)/(ba@ba+1e-9), 0, 1); return np.sqrt(((pa-h[..., None]*ba)**2).sum(-1))-(ra+(rb-ra)*h)
    def f_box(s, c, h, r, rot=None): q = np.abs(s._loc(c, rot))-(np.array(h, np.float32)-r); return np.sqrt((np.maximum(q, 0)**2).sum(-1))+np.minimum(q.max(-1), 0)-r
    def add(s, f, k=.02): s.d = smin(s.d, f, k) if k else np.minimum(s.d, f); return s
    def cut(s, f, k=.01): s.d = -smin(-s.d, f, k) if k else np.maximum(s.d, -f); return s
    def keep(s, f, k=.01): s.d = -smin(-s.d, -f, k); return s
    def ell(s, c, r, k=.02, rot=None): return s.add(s.f_ell(c, r, rot), k)
    def cap(s, a, b, ra, rb=None, k=.02): return s.add(s.f_cap(a, b, ra, rb), k)
    def path(s, pts, rr, k=.02):
        d = None
        for i in range(len(pts)-1): f = s.f_cap(pts[i], pts[i+1], rr[i], rr[i+1]); d = f if d is None else np.minimum(d, f)
        return s.add(d, k)
    def front(s, side=-1):
        """Height field of the front surface: fn(x, z) -> y. Lets trims drape on whatever was sculpted."""
        ins = s.d < 0; ny = s.d.shape[1]; i = ins.argmax(1) if side < 0 else ny-1-ins[:, ::-1].argmax(1); has = ins.any(1); Y = s.lo[1]+i*s.res; lo, res = s.lo, s.res
        from scipy.ndimage import gaussian_filter as G
        w = has.astype(float); Y = G(Y*w, 2)/np.maximum(G(w, 2), 1e-3); from scipy.ndimage import map_coordinates as mc
        return lambda x, z: mc(Y, [(np.atleast_1d(x)-lo[0])/res, (np.atleast_1d(z)-lo[2])/res], order=1, mode='nearest')
    def verts(s, relax=2):
        V, F, N, _ = marching_cubes(s.d, 0); V = V*s.res+s.lo; F = F[:, ::-1]
        for lam in [.5, -.52]*relax:       # Taubin smoothing removes the voxel terraces without shrinking
            A = np.zeros_like(V); n = np.zeros(len(V), np.float32)
            for i, j in ((0, 1), (1, 2), (2, 0)):
                for a, b in ((i, j), (j, i)):
                    for ax in range(3): A[:, ax] += np.bincount(F[:, a], V[F[:, b], ax], len(V))
                    n += np.bincount(F[:, a], minlength=len(V))
            V = V+lam*(A/np.maximum(n, 1)[:, None]-V)
        return V, F
    def bake(s, m, name='clay', parent=None, relax=3, attrs=None, warp=None):
        V, F = s.verts(relax)
        if warp: V = warp(V)
        o = fastmesh(name, V, F, m, parent)
        for k, fn in (attrs or {}).items(): o.data.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', np.clip(fn(V), 0, 1).astype(np.float32))
        return o
def fastmesh(name, V, F, m, parent=None):
    me = bpy.data.meshes.new(name); V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); k = F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k)); me.update(calc_edges=True); me.shade_smooth(); me.materials.append(m); return link(bpy.data.objects.new(name, me), parent)
def drape(fr, A, B, m, out=.012, th=.010, parent=None, nu=40, nv=9, puff=.010, name='drape'):
    """Cloth strip between two x-z outlines, laid on a front height field, with thickness and a soft roll."""
    def rs(P): P = np.array(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, L[-1], nu); return np.stack([np.interp(u, L, P[:, 0]), np.interp(u, L, P[:, 1])], 1)
    a, b = rs(A), rs(B); V = []
    for j in range(nv): k = j/(nv-1); q = a*(1-k)+b*k; y = fr(q[:, 0], q[:, 1])-out-puff*math.sin(math.pi*k); V += list(np.stack([q[:, 0], y, q[:, 1]], 1))
    F = [(j*nu+i, j*nu+i+1, j*nu+nu+i+1, j*nu+nu+i) for j in range(nv-1) for i in range(nu-1)]; o = mesh(name, V, F, m, smooth=True, parent=parent); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = th; s.offset = 0; v = o.modifiers.new('b', 'BEVEL'); v.width = th*.35; v.segments = 2; o.modifiers.new('s', 'SUBSURF').render_levels = 1; return o
def gauss(c, r): c = np.array(c); r = np.array(r) if np.ndim(r) else np.full(3, r); return lambda V: np.exp(-(((V-c)/r)**2).sum(-1))
def normals(V, F):
    n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); N = np.zeros_like(V)
    for i in range(3):
        for a in range(3): N[:, a] += np.bincount(F[:, i], n[:, a], len(V))
    return N/(np.linalg.norm(N, axis=1)[:, None]+1e-9), np.linalg.norm(n, axis=1)*.5
def scatter(V, F, dens, n, rng):
    """n random points on the surface, weighted by dens(V). -> points, normals"""
    N, A = normals(V, F); w = A*np.clip(dens(V), 0, 1)[F].mean(1); f = rng.choice(len(F), n, p=w/w.sum()); a, b = rng.random((2, n)); q = a+b > 1; a[q] = 1-a[q]; b[q] = 1-b[q]; T = F[f]; u = np.stack([1-a-b, a, b], 1)
    P = (V[T]*u[..., None]).sum(1); n_ = (N[T]*u[..., None]).sum(1); return P, n_/np.linalg.norm(n_, axis=1)[:, None]
def strands(name, P, N, flow, length, m, parent=None, k=9, rad=.0016, clump=.55, clumps=120, lift=.35, curl=.0, sag=0, rng=None, frizz=.004):
    """Hair as real curves. flow(P)->direction, length(P)->metres. Strands gather into tapering locks."""
    rng = rng or np.random.default_rng(1); n = len(P); D = flow(P).astype(float); D -= N*(D*N).sum(1)[:, None]*.85; D /= np.linalg.norm(D, axis=1)[:, None]+1e-9; L = length(P)*rng.uniform(.72, 1.08, n); t = np.linspace(0, 1, k)
    X = np.zeros((n, k, 3)); X[:, 0] = P-N*.004; v = N*lift+D*(1-lift*.5)
    for i in range(1, k):
        u = t[i]; v = v*.72+(D+N*.10*(1-u)+np.array([0, 0, -sag]))*.28; v /= np.linalg.norm(v, axis=1)[:, None]; X[:, i] = X[:, i-1]+v*(L/(k-1))[:, None]
    if clump:
        G = rng.choice(n, min(clumps, n), replace=False); g = np.argmin(((P[:, None]-P[G][None])**2).sum(-1), 1) if n*len(G) < 6e7 else np.concatenate([np.argmin(((p[:, None]-P[G][None])**2).sum(-1), 1) for p in np.array_split(P, 40)]); Q = X[G][g]; w = (clump*t**1.1)[None, :, None]; X = X*(1-w)+Q*w
        if curl: ph = rng.uniform(0, 6.28, len(G))[g]; S = np.cross(D, N); X += curl*(t**1.0)[None, :, None]*(np.sin(ph[:, None]+t[None]*9)[..., None]*S[:, None]+np.cos(ph[:, None]+t[None]*9)[..., None]*N[:, None])
    X += rng.normal(0, frizz, (n, 1, 3))*t[None, :, None]**1.5
    c = bpy.data.hair_curves.new(name); c.add_curves([k]*n); c.attributes['position'].data.foreach_set('vector', X.astype(np.float32).ravel()); at = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.tile(rad*(1-.75*t**1.6), n).astype(np.float32)); c.materials.append(m); return link(bpy.data.objects.new(name, c), parent)
def setup(w, h, spp, threads=4, exposure=0, look='AgX - Medium High Contrast', th=.05):
    s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; r.resolution_x = w; r.resolution_y = h; r.threads_mode = 'FIXED'; r.threads = threads; c = s.cycles; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = th; c.use_denoising = True; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transparent_max_bounces = 12; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 6
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure; r.image_settings.file_format = 'PNG'
def hdri(tex, strength=1., rot=0, sat=1.):
    w = bpy.data.worlds.new('hdri'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); t = NT(w.node_tree); mp = t.mapping(t.node('ShaderNodeTexCoord').outputs['Generated']); mp.node.inputs['Rotation'].default_value = (0, 0, R(rot)); e = t.node('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'{TEX}{tex}_hdr.hdr', check_existing=True); t.l.new(mp, e.inputs[0]); b = t.node('ShaderNodeBackground'); t.l.new(e.outputs[0], b.inputs[0]); b.inputs[1].default_value = strength; o = t.node('ShaderNodeOutputWorld'); t.l.new(b.outputs[0], o.inputs[0]); return b
