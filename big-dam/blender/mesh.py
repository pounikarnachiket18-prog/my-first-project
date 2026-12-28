"""Small mesh/material toolkit on top of bpy."""
import bpy, numpy as np, math, os
from mathutils import Vector, Matrix
A = os.environ['DAM_ASSETS']

class MB:
    def __init__(s): s.v = []; s.f = []; s.m = []; s.sm = []; s.n = 0; s.mats = []
    def mi(s, mat):
        if mat not in s.mats: s.mats.append(mat)
        return s.mats.index(mat)
    def add(s, V, F, mat, smooth=False, M=None):
        V = np.asarray(V, float)
        if M is not None: V = V @ np.array(M.to_3x3()).T + np.array(M.translation)
        s.v.append(V); k = s.mi(mat)
        for f in F: s.f.append([i + s.n for i in f]); s.m.append(k); s.sm.append(smooth)
        s.n += len(V)
    def box(s, c, d, mat, rz=0, M=None):
        x, y, z = np.array(d) / 2
        V = np.array([(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)])
        if rz: V = V @ np.array(Matrix.Rotation(rz, 3, 'Z')).T
        s.add(V + np.array(c), [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, False, M)
    def lathe(s, p0, p1, prof, mat, n=24, caps=True, smooth=True, M=None, arc=None):
        """prof: list of (t along axis in absolute units, radius)"""
        p0 = Vector(p0); ax = (Vector(p1) - p0).normalized(); q = ax.to_track_quat('Z', 'Y').to_matrix()
        V = []; F = []
        a = np.linspace(0, 2 * np.pi, n, endpoint=False) if arc is None else np.linspace(arc[0], arc[1], n)
        e = np.array(q[:]) if False else np.array([list(r) for r in q])
        for t, r in prof:
            L = np.stack([r * np.cos(a), r * np.sin(a), np.full(n, t)], 1); V.append(L @ e.T + np.array(p0))
        k = len(prof); rng = range(n if arc is None else n - 1)
        for i in range(k - 1):
            for j in rng: F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
        s.add(np.vstack(V), F, mat, smooth, M)
        if caps and arc is None:
            s.add(V[0], [tuple(range(n))[::-1]], mat, False, M); s.add(V[-1], [tuple(range(n))], mat, False, M)
    def cyl(s, p0, p1, r, mat, n=16, r1=None, caps=True, smooth=True, M=None):
        L = (Vector(p1) - Vector(p0)).length
        s.lathe(p0, p1, [(0, r), (L, r if r1 is None else r1)], mat, n, caps, smooth, M)
    def torus(s, c, ax, R, r, mat, n=32, k=10, M=None):
        q = np.array([list(v) for v in Vector(ax).normalized().to_track_quat('Z', 'Y').to_matrix()])
        V = []; F = []
        for i in range(n):
            a = 2 * np.pi * i / n
            for j in range(k):
                b = 2 * np.pi * j / k; V.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
        for i in range(n):
            for j in range(k): F.append((i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + (j + 1) % k, i * k + (j + 1) % k))
        s.add(np.array(V) @ q.T + np.array(c), F, mat, True, M)
    def tube(s, P, r, mat, n=8):
        P = np.asarray(P, float); V = []; F = []; r = np.broadcast_to(r, len(P))
        for i, p in enumerate(P):
            d = Vector(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            u = d.cross(Vector((0.03, .01, 1)) if abs(d.z) < .95 else Vector((1, 0, 0))).normalized(); w = d.cross(u)
            for j in range(n):
                a = 2 * np.pi * j / n; V.append(p + r[i] * (np.array(u) * math.cos(a) + np.array(w) * math.sin(a)))
        for i in range(len(P) - 1):
            for j in range(n): F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
        s.add(V, F, mat, True)
    def obj(s, name, bevel=0, coll=None, loc=None):
        me = bpy.data.meshes.new(name); V = np.vstack(s.v)
        if loc is not None: V = V - np.array(loc)
        me.from_pydata(V.tolist(), [], s.f)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', s.sm); me.update()
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        if loc is not None: o.location = loc
        if bevel:
            md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 1; md.limit_method = 'ANGLE'
        return o

def raw_mesh(name, V, F, mat=None, smooth=True, attrs=None):
    """fast mesh from numpy arrays; F is (n,3|4) int array"""
    me = bpy.data.meshes.new(name); V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); k = F.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32))
    me.polygons.foreach_set('use_smooth', np.full(len(F), smooth))
    me.update(calc_edges=True)
    if mat: me.materials.append(mat)
    for n, (a, ty) in (attrs or {}).items(): set_attr(me, n, a, ty)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o

def set_attr(me, n, a, ty='FLOAT', dom='POINT'):
    at = me.attributes.get(n) or me.attributes.new(n, ty, dom)
    a = np.asarray(a, np.float32)
    if ty == 'FLOAT_COLOR' and a.shape[1] == 3: a = np.concatenate([a, np.ones((len(a), 1), np.float32)], 1)
    at.data.foreach_set({'FLOAT': 'value', 'FLOAT_VECTOR': 'vector', 'FLOAT_COLOR': 'color', 'FLOAT2': 'vector'}[ty], a.ravel())

def grid_faces(ny, nx):
    i = np.arange(ny * nx).reshape(ny, nx)
    return np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)

# ------------------------------------------------------------- shader helper
_img = {}
def image(p, nc=False):
    if p not in _img:
        im = bpy.data.images.load(p); _img[p] = im
        if nc: im.colorspace_settings.name = 'Non-Color'
    return _img[p]

VALS = {}
def drive(name, v):
    for nd in VALS.get(name, []):
        if abs(nd.outputs[0].default_value - v) > 1e-7: nd.outputs[0].default_value = v

class Sh:
    def __init__(s, name):
        s.mat = bpy.data.materials.new(name); s.mat.use_nodes = True
        s.t = s.mat.node_tree; s.t.nodes.clear()
    def n(s, ty, inp=None, **kw):
        nd = s.t.nodes.new(ty)
        for k, v in kw.items(): setattr(nd, k, v)
        for k, v in (inp or {}).items():
            sk = nd.inputs[k]
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sk)
            elif v is not None: sk.default_value = v
        return nd
    def val(s, name, v=0.):
        """a number the frame loop can change without touching any mesh"""
        nd = s.n('ShaderNodeValue'); nd.outputs[0].default_value = v; VALS.setdefault(name, []).append(nd); return nd.outputs[0]
    def math(s, op, a, b=None, c=None, clamp=False):
        i = {0: a}
        if b is not None: i[1] = b
        if c is not None: i[2] = c
        return s.n('ShaderNodeMath', i, operation=op, use_clamp=clamp).outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        nd = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, nd.inputs[i])
            else: nd.inputs[i].default_value = v if i == 0 else (tuple(v) + (1,))[:4]
        return nd.outputs[2]
    def attr(s, n, out='Fac'): return s.n('ShaderNodeAttribute', attribute_name=n).outputs[out]
    def pos(s): return s.n('ShaderNodeNewGeometry').outputs['Position']
    def objco(s): return s.n('ShaderNodeTexCoord').outputs['Object']
    def smooth(s, x, a, b): return s.n('ShaderNodeMapRange', {0: x, 1: a, 2: b, 3: 0., 4: 1.}, interpolation_type='SMOOTHSTEP').outputs[0]
    def scale(s, v, k):
        k = (k,) * 3 if np.isscalar(k) else k
        return s.n('ShaderNodeMapping', {'Vector': v, 'Scale': k}).outputs[0]
    def noise(s, v, sc=1., d=3., r=.5, out=0, dist=0.): return s.n('ShaderNodeTexNoise', {'Vector': v, 'Scale': sc, 'Detail': d, 'Roughness': r, 'Distortion': dist}).outputs[out]
    def img(s, name, v, kind='diff', box=False, blend=.25):
        nd = s.n('ShaderNodeTexImage', {'Vector': v}); nd.image = image(f'{A}/tex/{name}_{kind}.jpg', kind != 'diff')
        if box: nd.projection = 'BOX'; nd.projection_blend = blend
        return nd.outputs[0]
    def hsv(s, c, h=.5, sat=1., val=1.): return s.n('ShaderNodeHueSaturation', {'Color': c, 'Hue': h, 'Saturation': sat, 'Value': val}).outputs[0]
    def tint(s, c, col, k=1.0):
        """re-colour texture by luminance around a target colour"""
        l = s.n('ShaderNodeRGBToBW', {0: c}).outputs[0]
        return s.mix(k, c, s.n('ShaderNodeVectorMath', {0: s.n('ShaderNodeCombineColor', {0: l, 1: l, 2: l}).outputs[0], 1: col}, operation='MULTIPLY').outputs[0])
    def bump(s, h, st=.5, d=.05, nrm=None): return s.n('ShaderNodeBump', {'Height': h, 'Strength': st, 'Distance': d, 'Normal': nrm}).outputs[0]
    def bsdf(s, col, rough=.8, metal=0., nrm=None, spec=.4, emit=None, es=0.):
        i = {'Base Color': col if isinstance(col, bpy.types.NodeSocket) else (tuple(col) + (1,))[:4], 'Roughness': rough, 'Metallic': metal, 'Specular IOR Level': spec, 'Normal': nrm}
        if emit is not None: i['Emission Color'] = emit if isinstance(emit, bpy.types.NodeSocket) else (tuple(emit) + (1,))[:4]; i['Emission Strength'] = es
        return s.n('ShaderNodeBsdfPrincipled', i).outputs[0]
    def out(s, sh, haze=True, simple=None):
        if simple:   # non-camera rays see a flat stand-in, so the full node tree is skipped for bounces
            d = s.n('ShaderNodeBsdfDiffuse', {0: tuple(simple) + (1,)}).outputs[0]
            sh = s.n('ShaderNodeMixShader', {0: s.n('ShaderNodeLightPath').outputs['Is Camera Ray'], 1: d, 2: sh}).outputs[0]
        if haze:
            g = s.n('ShaderNodeGroup'); g.node_tree = haze_group(); s.t.links.new(sh, g.inputs[0]); sh = g.outputs[0]
        o = s.n('ShaderNodeOutputMaterial'); s.t.links.new(sh, o.inputs[0]); return s.mat

def haze_group():
    g = bpy.data.node_groups.get('Haze')
    if g: return g
    g = bpy.data.node_groups.new('Haze', 'ShaderNodeTree')
    g.interface.new_socket('S', in_out='INPUT', socket_type='NodeSocketShader'); g.interface.new_socket('S', in_out='OUTPUT', socket_type='NodeSocketShader')
    N = g.nodes.new; L = g.links.new
    i = N('NodeGroupInput'); o = N('NodeGroupOutput'); cd = N('ShaderNodeCameraData')
    a = N('ShaderNodeMath'); a.operation = 'SUBTRACT'; L(cd.outputs['View Distance'], a.inputs[0]); a.inputs[1].default_value = 25; a.name = 'START'
    b = N('ShaderNodeMath'); b.operation = 'DIVIDE'; L(a.outputs[0], b.inputs[0]); b.inputs[1].default_value = -420; b.name = 'DIST'
    m = N('ShaderNodeMath'); m.operation = 'MINIMUM'; L(b.outputs[0], m.inputs[0]); m.inputs[1].default_value = 0
    e = N('ShaderNodeMath'); e.operation = 'EXPONENT'; L(m.outputs[0], e.inputs[0])
    f = N('ShaderNodeMath'); f.operation = 'SUBTRACT'; f.inputs[0].default_value = 1; L(e.outputs[0], f.inputs[1])
    lp = N('ShaderNodeLightPath'); r = N('ShaderNodeMath'); r.operation = 'MAXIMUM'; L(lp.outputs['Is Camera Ray'], r.inputs[0]); L(lp.outputs['Is Glossy Ray'], r.inputs[1])
    q = N('ShaderNodeMath'); q.operation = 'MULTIPLY'; L(f.outputs[0], q.inputs[0]); L(r.outputs[0], q.inputs[1])
    em = N('ShaderNodeEmission'); em.name = 'COL'; em.inputs[0].default_value = (.55, .68, .82, 1); em.inputs[1].default_value = 1
    mx = N('ShaderNodeMixShader'); L(q.outputs[0], mx.inputs[0]); L(i.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
    return g
_hz = [None]
def set_haze(start, dist, col, st=1.):
    k = (start, dist, tuple(col), st)
    if _hz[0] == k: return      # touching the group re-syncs every material, so only when it changes
    _hz[0] = k
    n = haze_group().nodes; n['START'].inputs[1].default_value = start; n['DIST'].inputs[1].default_value = -dist
    n['COL'].inputs[0].default_value = (*col, 1); n['COL'].inputs[1].default_value = st

def instancer(name, src, P, R, Sc, tilt=None):
    """instance object src on points (static or updated via attribute 'rot')"""
    me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel())
    set_attr(me, 'rot', R, 'FLOAT_VECTOR'); Sc = np.asarray(Sc, np.float32)
    if Sc.ndim == 1: Sc = np.repeat(Sc[:, None], 3, 1)
    set_attr(me, 'scl', Sc, 'FLOAT_VECTOR')
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    g.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = g.nodes.new; L = g.links.new
    i = N('NodeGroupInput'); u = N('NodeGroupOutput'); ip = N('GeometryNodeInstanceOnPoints'); oi = N('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = src
    oi.inputs['As Instance'].default_value = True
    L(i.outputs[0], ip.inputs['Points']); L(oi.outputs['Geometry'], ip.inputs['Instance']); L(ip.outputs[0], u.inputs[0])
    for nm, sk in (('rot', 'Rotation'), ('scl', 'Scale')):
        a = N('GeometryNodeInputNamedAttribute'); a.data_type = 'FLOAT_VECTOR'; a.inputs[0].default_value = nm; L(a.outputs[0], ip.inputs[sk])
    o.modifiers.new('g', 'NODES').node_group = g
    return o
