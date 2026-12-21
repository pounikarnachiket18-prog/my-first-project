"""Shared helpers: mesh builder, node shorthand, render setup."""
import bpy, math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PH = os.path.join(ROOT, "assets", "polyhaven")

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene

class MB:
    """Accumulates geometry for one object with several materials."""
    def __init__(s): s.v, s.f, s.m, s.sm, s.mats = [], [], [], [], []
    def mat(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def add(s, verts, faces, m, smooth=False):
        o, i = len(s.v), s.mat(m)
        s.v += [tuple(map(float, p)) for p in verts]
        for f in faces: s.f.append(tuple(o + k for k in f)); s.m.append(i); s.sm.append(smooth)
    def box(s, c, d, m, R=None):
        x, y, z = [k / 2 for k in d]
        p = np.array([[a*x, b*y, e*z] for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)])
        if R is not None: p = p @ np.asarray(R).T
        s.add(p + np.array(c), [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)], m)
    def tube(s, pts, r, m, n=10, caps=True):
        """Round tube through a polyline."""
        P = np.array(pts, float); k = len(P)
        T = np.gradient(P, axis=0) if k > 2 else np.array([P[1]-P[0]]*2)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        a = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0])
        U = np.cross(T[0], a); U /= np.linalg.norm(U); V = []
        rr = np.broadcast_to(r, k); t = np.linspace(0, 2*np.pi, n, endpoint=False)
        for i in range(k):
            U = U - T[i]*np.dot(U, T[i]); U /= np.linalg.norm(U); W = np.cross(T[i], U)
            V += list(P[i] + rr[i]*(np.cos(t)[:, None]*U + np.sin(t)[:, None]*W))
        F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(k-1) for j in range(n)]
        if caps: F += [tuple(range(n))[::-1], tuple(range((k-1)*n, k*n))]
        s.add(V, F, m, True)
    def lathe(s, prof, c, axis, m, n=32):
        """Revolve (radius, along) profile about axis 'x','y' or 'z'."""
        t = np.linspace(0, 2*np.pi, n, endpoint=False); V = []
        for r, a in prof:
            C, S = r*np.cos(t), r*np.sin(t); A = np.full(n, a)
            V += list(np.stack({'y': (C, A, S), 'x': (A, C, S), 'z': (C, S, A)}[axis], 1) + np.array(c))
        k = len(prof)
        F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(k-1) for j in range(n)]
        s.add(V, F, m, True)
    def obj(s, name, angle=35, col=None, bevel=0):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set("material_index", s.m); me.polygons.foreach_set("use_smooth", [True]*len(s.f))
        me.update(); me.validate()
        o = bpy.data.objects.new(name, me); (col or bpy.context.scene.collection).objects.link(o)
        fix_normals(me); me.set_sharp_from_angle(angle=math.radians(angle))
        if bevel:
            b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
        return o

def fix_normals(me):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()

class NT:
    """Tiny node-tree shorthand."""
    def __init__(s, tree): s.t = tree
    def n(s, typ, inp=None, **kw):
        x = s.t.nodes.new(typ)
        for k, v in kw.items(): setattr(x, k, v)
        for k, v in (inp or {}).items(): s.set(x.inputs[k], v)
        return x
    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif isinstance(v, bpy.types.Node): s.t.links.new(v.outputs[0], sock)
        else:
            if hasattr(v, '__len__') and len(v) == 3 and sock.type == 'RGBA': v = (*v, 1)
            sock.default_value = v
    def math(s, op, a, b=0., c=0., clamp=False):
        x = s.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)): s.set(x.inputs[i], v)
        return x.outputs[0]
    def ramp(s, f, a, b, lo=0., hi=1.):
        x = s.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        for k, v in zip(('Value', 'From Min', 'From Max', 'To Min', 'To Max'), (f, a, b, lo, hi)): s.set(x.inputs[k], v)
        return x.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        x = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        s.set(x.inputs[0], f); s.set(x.inputs[6], a); s.set(x.inputs[7], b); return x.outputs[2]
    def noise(s, vec, scale, detail=6, rough=.55, dist=0.):
        return s.n('ShaderNodeTexNoise', {'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist}).outputs[0]
    def img(s, path, vec=None, data=False, **kw):
        im = bpy.data.images.load(path, check_existing=True)
        if data: im.colorspace_settings.name = 'Non-Color'
        x = s.n('ShaderNodeTexImage', **kw); x.image = im
        if vec is not None: s.set(x.inputs[0], vec)
        return x

def new_mat(name):
    m = bpy.data.materials.new(name)
    if not m.node_tree: m.use_nodes = True
    m.node_tree.nodes.clear(); t = NT(m.node_tree)
    out = t.n('ShaderNodeOutputMaterial'); return m, t, out

def simple(name, col, rough=.5, metal=0., **extra):
    m, t, out = new_mat(name)
    b = t.n('ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': rough, 'Metallic': metal, **extra})
    t.set(out.inputs[0], b); return m

def camera(loc, target, lens=35, focus=None, fstop=4., sensor=36):
    from mathutils import Vector
    c = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", c); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    c.sensor_fit = 'VERTICAL'; c.sensor_height = sensor; c.lens = lens; c.clip_end = 2000; c.clip_start = .02
    if focus is not None: c.dof.use_dof = True; c.dof.focus_distance = focus; c.dof.aperture_fstop = fstop
    bpy.context.scene.camera = o; return o

def cycles(w=1080, h=1920, pct=100, samples=64, exr=None, bounces=6):
    sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles
    c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = bounces; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 5; c.transparent_max_bounces = 16
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.blur_glossy = 1
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, pct; r.fps = 30
    r.use_persistent_data = True
    vl = sc.view_layers[0]; vl.use_pass_z = True
    s = r.image_settings
    if exr: s.media_type = 'MULTI_LAYER_IMAGE'; s.file_format = 'OPEN_EXR_MULTILAYER'; s.color_depth = '16'; r.filepath = exr
    else: s.file_format = 'PNG'
    return sc
