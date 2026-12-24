"""Shared Blender helpers: mesh builder, deforming meshes, node shorthand, render setup."""
import bpy, math, os
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
WORK = os.environ.get("WORK", "/tmp/deep_work")
TAU = 2*math.pi

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _M.clear(); return bpy.context.scene
def ss(a, b, x):
    t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def lerp(a, b, t): return a+(b-a)*t
def nrm(v): v = np.asarray(v, float); return v/(np.linalg.norm(v, axis=-1, keepdims=True)+1e-12)

# ---------------------------------------------------------------- smooth value noise (numpy)
def noise3(p, seed=0):
    p = np.asarray(p, float); i = np.floor(p).astype(np.int64); f = p-i; f = f*f*(3-2*f)
    def h(x, y, z):
        n = (x*374761393+y*668265263+z*2147483647+seed*1274126177) & 0xffffffff
        n = ((n ^ (n >> 13))*1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff)/65535.
    r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                r = r+h(i[..., 0]+a, i[..., 1]+b, i[..., 2]+c)*np.where(a, f[..., 0], 1-f[..., 0])*np.where(b, f[..., 1], 1-f[..., 1])*np.where(c, f[..., 2], 1-f[..., 2])
    return r
def fbm(p, o=5, seed=0, g=.5):
    r, a, s = 0, 1, 0; p = np.asarray(p, float)
    for k in range(o): r = r+a*noise3(p*2**k+k*17.3, seed+k); s += a; a *= g
    return r/s

# ---------------------------------------------------------------- materials
class NT:
    def __init__(s, tree): s.t = tree
    def n(s, typ, inp=None, **kw):
        x = s.t.nodes.new('ShaderNode'+typ)
        for k, v in kw.items(): setattr(x, k, v)
        for k, v in (inp or {}).items(): s.set(x.inputs[k], v)
        return x
    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif isinstance(v, bpy.types.Node): s.t.links.new(v.outputs[0], sock)
        else:
            if hasattr(v, '__len__') and not isinstance(v, str):
                v = tuple(map(float, v))
                if sock.type == 'RGBA' and len(v) == 3: v += (1.,)
            sock.default_value = v
    def m(s, op, a, b=0., c=None, clamp=False):
        x = s.n('Math', operation=op, use_clamp=clamp); s.set(x.inputs[0], a); s.set(x.inputs[1], b)
        if c is not None: s.set(x.inputs[2], c)
        return x.outputs[0]
    def ramp(s, v, a, b, c=0., d=1., smooth=True):
        x = s.n('MapRange', {0: v, 1: a, 2: b, 3: c, 4: d}, interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR'); return x.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        x = s.n('Mix', data_type='RGBA', blend_type=mode); s.set(x.inputs[0], f); s.set(x.inputs[6], a); s.set(x.inputs[7], b); return x.outputs[2]
    def attr(s, name): return s.n('Attribute', attribute_name=name)
    def noise(s, vec, scale, detail=4, rough=.55, dist=0.): return s.n('TexNoise', {'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist}).outputs[0]
    def scalev(s, vec, k): return s.n('Mapping', {'Vector': vec, 'Scale': k}).outputs[0]
    def sep(s, v): return s.n('SeparateXYZ', {0: v}).outputs
    def bump(s, h, strength=.4, dist=.01, normal=None):
        d = {'Height': h, 'Strength': strength, 'Distance': dist}
        if normal is not None: d['Normal'] = normal
        return s.n('Bump', d).outputs[0]
    def pr(s, **kw): return s.n('BsdfPrincipled', {k.replace('_', ' '): v for k, v in kw.items()})
_M = {}
def mat(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes = True
    t = NT(m.node_tree)
    for n in list(m.node_tree.nodes): m.node_tree.nodes.remove(n)
    out = t.n('OutputMaterial'); return m, t, out
def simple(name, col, rough=.5, metal=0., bump=None, **kw):
    """Plain principled material; bump=(scale,strength,distance) adds surface grain."""
    if name in _M: return _M[name]
    m, t, out = mat(name); d = dict(Base_Color=col, Roughness=rough, Metallic=metal); d.update({k.replace(' ', '_'): v for k, v in kw.items()})
    if bump:
        c = t.n('TexCoord').outputs['Object']; n = t.noise(c, bump[0], 5); d['Normal'] = t.bump(n, bump[1], bump[2]); d['Roughness'] = t.ramp(n, .3, .7, rough*.75, min(1, rough*1.3))
    t.set(out.inputs[0], t.pr(**d)); _M[name] = m; return m
def emis(name, col, s=1.):
    if name in _M: return _M[name]
    m, t, out = mat(name); t.set(out.inputs[0], t.n('Emission', {0: col, 1: s})); _M[name] = m; return m

# ---------------------------------------------------------------- mesh building
class MB:
    """Accumulates geometry: verts, faces, material index, optional per-vertex colour / uv."""
    def __init__(s): s.v, s.f, s.mi, s.mats, s.c, s.uv, s.n = [], [], [], [], [], [], 0
    def mat(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def add(s, V, F, m, col=None, uv=None):
        V = np.asarray(V, float).reshape(-1, 3); k = s.mat(m); o = s.n
        s.v.append(V); s.n += len(V)
        s.f += [tuple(int(i)+o for i in f) for f in F]; s.mi += [k]*len(F)
        s.c.append(np.ones((len(V), 3)) if col is None else np.broadcast_to(np.asarray(col, float), (len(V), 3)).copy())
        s.uv.append(np.zeros((len(V), 2)) if uv is None else np.asarray(uv, float)); return slice(o, s.n)
    def grid(s, P, m, cu=False, cv=False, col=None, uv=None, flip=False):
        """P[i,j,3] surface; cu/cv close the i/j direction."""
        P = np.asarray(P, float); a, b = P.shape[:2]; I = np.arange(a*b).reshape(a, b)
        ia = np.arange(a if cu else a-1); jb = np.arange(b if cv else b-1); i, j = np.meshgrid(ia, jb, indexing='ij'); i2, j2 = (i+1) % a, (j+1) % b
        F = np.stack([I[i, j], I[i2, j], I[i2, j2], I[i, j2]], -1).reshape(-1, 4)
        if flip: F = F[:, ::-1]
        if uv is None: uu, vv = np.meshgrid(np.linspace(0, 1, a), np.linspace(0, 1, b), indexing='ij'); uv = np.stack([uu, vv], -1)
        return s.add(P.reshape(-1, 3), F, m, None if col is None else np.broadcast_to(col, (a, b, 3)).reshape(-1, 3), np.asarray(uv).reshape(-1, 2))
    def box(s, c, d, m, R=None, col=None):
        x, y, z = [k/2 for k in d]; p = np.array([[a*x, b*y, e*z] for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)])
        if R is not None: p = p@np.asarray(R).T
        s.add(p+np.array(c), [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, col)
    def tube(s, pts, r, m, n=10, caps=True, col=None, flat=1.):
        P = np.array(pts, float); k = len(P); T = nrm(np.gradient(P, axis=0) if k > 2 else np.array([P[1]-P[0]]*2))
        a = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0]); U = nrm(np.cross(T[0], a)); rr = np.broadcast_to(r, k); t = np.linspace(0, TAU, n, endpoint=False); Q = []
        for i in range(k): U = nrm(U-T[i]*np.dot(U, T[i])); W = np.cross(T[i], U); Q.append(P[i]+rr[i]*(np.cos(t)[:, None]*U+flat*np.sin(t)[:, None]*W))
        sl = s.grid(np.array(Q), m, cv=True, col=col if col is None or np.ndim(col) == 1 else np.asarray(col)[:, None, :])
        if caps:
            o = sl.start; km = s.mat(m); s.f += [tuple(o+i for i in range(n))[::-1], tuple(o+(k-1)*n+i for i in range(n))]; s.mi += [km, km]
        return sl
    def lathe(s, prof, c, axis, m, n=32, a0=0., a1=TAU):
        t = np.linspace(a0, a1, n, endpoint=abs(a1-a0-TAU) > 1e-6); pr = np.array(prof, float); r, a = pr[:, :1], np.repeat(pr[:, 1:], n, 1); C, S = r*np.cos(t), r*np.sin(t)
        P = np.stack({'y': (C, a, S), 'x': (a, C, S), 'z': (C, S, a)}[axis], -1)+np.array(c); return s.grid(P, m, cv=abs(a1-a0-TAU) <= 1e-6)
    def ell(s, c, r, m, n=20, k=12, R=None, col=None):
        a = np.linspace(0, math.pi, k)[:, None]; t = np.linspace(0, TAU, n, endpoint=False); r = np.broadcast_to(r, 3)
        P = np.stack([np.sin(a)*np.cos(t), np.sin(a)*np.sin(t), np.cos(a)*np.ones_like(t)], -1)*r
        if R is not None: P = P@np.asarray(R).T
        return s.grid(P+np.array(c), m, cv=True, col=col)
    def verts(s): return np.concatenate(s.v)
    def obj(s, name, smooth=True, angle=None, bevel=0., recalc=True, col=None):
        V = s.verts(); me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], s.f)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set("material_index", s.mi); me.polygons.foreach_set("use_smooth", [smooth]*len(s.f))
        a = me.attributes.new("rest", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", V.ravel().astype(np.float32))
        C = np.concatenate(s.c); a = me.attributes.new("col", 'FLOAT_COLOR', 'POINT'); a.data.foreach_set("color", np.c_[C, np.ones(len(C))].ravel().astype(np.float32))
        U = np.concatenate(s.uv); a = me.attributes.new("suv", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", np.c_[U, np.zeros(len(U))].ravel().astype(np.float32))
        if recalc:
            import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        if angle: me.set_sharp_from_angle(angle=math.radians(angle))
        o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o)
        if bevel: b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
        return o

class Dyn:
    """A mesh whose vertices are recomputed every frame by fn(rest, t)."""
    def __init__(s, mb, name, fn=None, **kw): s.rest = mb.verts(); s.o = mb.obj(name, **kw); s.fn = fn
    def pose(s, *a, **k):
        V = s.fn(s.rest.copy(), *a, **k); me = s.o.data; me.vertices.foreach_set("co", np.asarray(V, np.float32).ravel()); me.update(); return s
def place(o, loc, fwd=(1, 0, 0), up=(0, 0, 1), scale=1.):
    """Point the object's +X along fwd."""
    f = nrm(fwd); l = nrm(np.cross(up, f)); u = np.cross(f, l); M = Matrix([[f[i]*scale, l[i]*scale, u[i]*scale, loc[i]] for i in range(3)]+[[0, 0, 0, 1]]); o.matrix_world = M; return o
def parent(ch, p):
    for c in ch: c.parent = p
def empty(name="e"): o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); return o
def inst(o, name=None): q = bpy.data.objects.new(name or o.name+"_i", o.data); bpy.context.scene.collection.objects.link(q); return q

# ---------------------------------------------------------------- camera, lights, render
def camera(lens=30, sensor=24, near=.02, dof=None):
    """lens in mm on a 24 mm tall-side sensor: 9:16 frame, sensor is the frame HEIGHT."""
    c = bpy.data.cameras.new("cam"); c.sensor_fit = 'VERTICAL'; c.sensor_height = sensor; c.lens = lens; c.clip_start = near; c.clip_end = 30000
    o = bpy.data.objects.new("cam", c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o
    if dof: c.dof.use_dof = True; c.dof.aperture_fstop = dof
    return o
def look(o, loc, at, roll=0., focus=None):
    d = Vector(at)-Vector(loc); q = d.to_track_quat('-Z', 'Y').to_matrix().to_4x4()@Matrix.Rotation(roll, 4, 'Z'); o.matrix_world = Matrix.Translation(Vector(loc))@q
    if o.data.dof.use_dof: o.data.dof.focus_distance = focus or d.length
def light(kind, energy, col=(1, 1, 1), size=.1, loc=(0, 0, 0), at=None, angle=40, blend=.4, absorb=None):
    l = bpy.data.lights.new(kind, kind); l.energy = energy; l.color = col[:3]
    if kind == 'AREA': l.size = size
    elif kind == 'SUN': l.angle = math.radians(size)
    else: l.shadow_soft_size = size
    if kind == 'SPOT': l.spot_size = math.radians(angle); l.spot_blend = blend
    o = bpy.data.objects.new(kind, l); bpy.context.scene.collection.objects.link(o); aim(o, loc, at)
    return o
def aim(o, loc, at=None):
    o.location = loc
    if at is not None: o.rotation_euler = (Vector(at)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def world(top=(0, 0, 0), bottom=None, strength=1., hide=False):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w
    if w.node_tree is None: w.use_nodes = True
    t = NT(w.node_tree); bg = [n for n in w.node_tree.nodes if n.type == 'BACKGROUND'][0]
    if bottom is not None: z = t.sep(t.n('TexCoord').outputs['Generated'])[2]; t.set(bg.inputs[0], t.mix(t.ramp(z, -.6, .8), bottom, top))
    else: t.set(bg.inputs[0], top)
    lp = t.n('LightPath').outputs[0]; t.set(bg.inputs[1], t.m('MULTIPLY', t.m('SUBTRACT', 1., lp), strength)) if hide else setattr(bg.inputs[1], 'default_value', strength); return t, bg
def cycles(w=720, h=1280, pct=100, spp=8, bounces=1, trans=6, threads=0, denoise=True):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = False
    c.max_bounces = max(bounces, trans); c.diffuse_bounces = bounces; c.glossy_bounces = bounces+1; c.transmission_bounces = trans; c.transparent_max_bounces = 12; c.volume_bounces = 0
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 12; c.use_denoising = denoise; c.blur_glossy = 1.
    if denoise: c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'FAST'
    r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, pct; r.use_persistent_data = True; r.use_motion_blur = False
    if threads: r.threads_mode = 'FIXED'; r.threads = threads
    s.view_settings.view_transform = 'Raw' if 0 else 'Standard'; s.view_layers[0].use_pass_z = True; r.film_transparent = False
    i = r.image_settings
    try: i.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '16'; i.exr_codec = 'DWAA'
def cam_info(o):
    bpy.context.view_layer.update(); M = o.matrix_world; c = o.data
    return dict(R=[[M[i][j] for j in range(3)] for i in range(3)], loc=[M[i][3] for i in range(3)], tan=c.sensor_height/2/c.lens)
