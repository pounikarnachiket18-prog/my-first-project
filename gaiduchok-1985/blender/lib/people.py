"""Period people: MakeHuman CC0 body data + garments cut from its helper cages.

person(spec) -> armature object, with mesh children. Faces -Y, feet at z=0, metres.
Pose with walk(arm, phase) / stand(arm, ...); all rotations are in armature axes.
"""
import bpy, json, gzip, os, math, random
import numpy as np
from mathutils import Matrix, Vector
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'mh')) + '/'
_c = {}


def _base():
    if 'b' in _c: return _c['b']
    V, T, F, FT, FG = [], [], [], [], []; g = None
    for l in open(ROOT + '3dobjs/base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '): T.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('g '): g = l.split()[1]
        elif l.startswith('f '):
            p = [t.split('/') for t in l.split()[1:]]
            F.append([int(a[0]) - 1 for a in p]); FT.append([int(a[1]) - 1 if len(a) > 1 and a[1] else 0 for a in p]); FG.append(g)
    V = np.array(V); G = {}
    for f, n in zip(F, FG): G.setdefault(n, set()).update(f)
    G = {k: np.array(sorted(v)) for k, v in G.items()}
    W = json.load(open(ROOT + 'rigs/standard/weights.default.json'))['weights']
    R = json.load(open(ROOT + 'rigs/standard/rig.default.json')); R = R.get('bones', R)
    dom = np.full(len(V), '', dtype=object); best = np.zeros(len(V))
    for b, ws in W.items():
        for i, w in ws:
            if w > best[i]: best[i] = w; dom[i] = b
    _c['b'] = dict(V=V, T=np.array(T), F=F, FT=FT, FG=np.array(FG), G=G, W=W, R=R, dom=dom)
    return _c['b']


def _target(path):
    if path in _c: return _c[path]
    idx, d = [], []
    for l in gzip.open(ROOT + 'targets/' + path + '.target.gz', 'rt'):
        if l[0] in '#"\n': continue
        p = l.split(); idx.append(int(p[0])); d.append([float(x) for x in p[1:4]])
    _c[path] = (np.array(idx, int), np.array(d).reshape(-1, 3)); return _c[path]


def body(gender='male', age='young', weight=0.0, old=0.0, scale=1.0, extra=()):
    """weight -1..1; old blends young->old."""
    b = _base(); V = b['V'].copy()
    def add(p, w):
        if w:
            i, d = _target(p); V[i] += d * w
    for a, k in ((age, 1 - old), ('old', old)):
        add(f'macrodetails/caucasian-{gender}-{a}', k)
        u = f'macrodetails/universal-{gender}-{a}-averagemuscle-'
        add(u + 'averageweight', k * (1 - abs(weight))); add(u + ('maxweight' if weight > 0 else 'minweight'), k * abs(weight))
    for p, w in extra: add(p, w)
    V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1) * 0.1 * scale
    V[:, 2] -= V[b['G']['body'], 2].min() - 0.018      # sole thickness
    return V


def mat(name, col, rough=.85, noise=.12, scale=60, img=None, sss=0, alpha=None, bump=.15, tint=None, spec=.3, check=None, grey=False):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree; b = N.nodes['Principled BSDF']; L = N.links.new
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    if img:
        t = N.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img, check_existing=True); out = t.outputs[0]
        if grey: g_ = N.nodes.new('ShaderNodeRGBToBW'); L(out, g_.inputs[0]); out = g_.outputs[0]
        if tint:
            mx = N.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
            mx.inputs[7].default_value = (*tint, 1); L(out, mx.inputs[6]); out = mx.outputs[2]
        L(out, b.inputs['Base Color'])
        if alpha: L(t.outputs[1], b.inputs['Alpha'])
    else:
        n = N.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 5
        c = N.nodes.new('ShaderNodeValToRGB'); tc = N.nodes.new('ShaderNodeTexCoord'); L(tc.outputs['Object'], n.inputs['Vector'])
        c.color_ramp.elements[0].position = .3; c.color_ramp.elements[1].position = .7
        c.color_ramp.elements[0].color = (*[x * (1 - noise * 2) for x in col], 1); c.color_ramp.elements[1].color = (*[min(1, x * (1 + noise)) for x in col], 1)
        L(n.outputs[0], c.inputs[0]); out = c.outputs[0]
        if check:                                           # woven check / plaid
            for ax in (0, 2):
                w = N.nodes.new('ShaderNodeTexWave'); w.bands_direction = 'XYZ'[ax]; w.inputs['Scale'].default_value = 9
                L(tc.outputs['Object'], w.inputs['Vector']); r = N.nodes.new('ShaderNodeMath'); r.operation = 'GREATER_THAN'; r.inputs[1].default_value = .85; L(w.outputs[1], r.inputs[0])
                k = N.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = .55; L(r.outputs[0], k.inputs[0])
                mx = N.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (*check, 1); L(k.outputs[0], mx.inputs[0]); L(out, mx.inputs[6]); out = mx.outputs[2]
        L(out, b.inputs['Base Color'])
        w2 = N.nodes.new('ShaderNodeTexNoise'); w2.inputs['Scale'].default_value = 7; w2.inputs['Detail'].default_value = 3; L(tc.outputs['Object'], w2.inputs['Vector'])
        bp = N.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .05; L(w2.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
        b.inputs['Sheen Weight'].default_value = .15
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.012, .005, .003); b.inputs['Subsurface Scale'].default_value = 1
    return m


def tailored(name, col, shirt, H, kind='coat', check=None):
    """Cloth with V-neck shirt, lapels, front opening and buttons painted from rest position."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, col, check=check); N = m.node_tree; L = N.links.new; b = N.nodes['Principled BSDF']; src = b.inputs['Base Color'].links[0].from_socket
    a = N.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'rest'; sp = N.nodes.new('ShaderNodeSeparateXYZ'); L(a.outputs['Vector'], sp.inputs[0])
    def M(op, x, y=None, z=None):
        n = N.nodes.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((x, y, z)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    ax = M('ABSOLUTE', sp.outputs[0]); z = sp.outputs[2]; front = M('LESS_THAN', sp.outputs[1], .0)
    def over(c, fac):
        nonlocal src
        x = N.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[7].default_value = (*c, 1); L(fac, x.inputs[0]); L(src, x.inputs[6]); src = x.outputs[2]
    if kind == 'apron':
        over(C['black'], M('MULTIPLY', front, M('LESS_THAN', ax, M('ADD', .075, M('MULTIPLY', M('LESS_THAN', z, H * .6), .06))))); over(C['white'], M('GREATER_THAN', z, H * .80))
    else:
        z0 = H * (.71 if kind == 'jacket' else .775); v = M('MULTIPLY', M('SUBTRACT', z, z0), .30 if kind == 'jacket' else .42)
        lap = tuple(min(1, x * .55 + .004) for x in col)
        over(lap, M('MULTIPLY', front, M('LESS_THAN', ax, M('ADD', v, M('MULTIPLY', M('GREATER_THAN', z, z0 + .01), .030)))))
        over(tuple(x * .25 for x in col), M('MULTIPLY', front, M('MULTIPLY', M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', sp.outputs[0], .008)), .0022), M('LESS_THAN', z, z0))))
        over(tuple(x * .3 for x in col), M('MULTIPLY', front, M('MULTIPLY', M('GREATER_THAN', v, .0), M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', ax, M('ADD', v, .036))), .0025))))
        over(shirt, M('MULTIPLY', front, M('LESS_THAN', ax, v)))
        dz = M('SUBTRACT', M('MULTIPLY', M('FRACT', M('DIVIDE', z, .105)), .105), .052); dx = M('ADD', sp.outputs[0], .014)
        over((.02, .015, .012), M('MULTIPLY', M('MULTIPLY', front, M('LESS_THAN', z, z0 - .01)), M('LESS_THAN', M('ADD', M('MULTIPLY', dz, dz), M('MULTIPLY', dx, dx)), .000121)))
        if kind == 'jacket': over(C['burg'] if col[0] < .06 else C['navy'], M('MULTIPLY', front, M('LESS_THAN', ax, M('MINIMUM', v, .022))))   # tie
    L(src, b.inputs['Base Color']); return m


def _mesh(name, V, faces, uvs=None, material=None, smooth=True):
    used = sorted({i for f in faces for i in f}); mp = {o: n for n, o in enumerate(used)}
    me = bpy.data.meshes.new(name); me.from_pydata([V[i] for i in used], [], [[mp[i] for i in f] for f in faces])
    if uvs is not None:
        l = me.uv_layers.new(); l.data.foreach_set('uv', np.array([u for f in uvs for u in f], 'f').ravel())
    if material: me.materials.append(material)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    at = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', np.array([V[i] for i in used], 'f').ravel())
    o = bpy.data.objects.new(name, me); return o, used


def _normals(V, faces):
    n = np.zeros_like(V)
    for f in faces:
        a = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
        if len(f) == 4: a = a + np.cross(V[f[2]] - V[f[0]], V[f[3]] - V[f[0]])
        for i in f: n[i] += a
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


class Person:
    def __init__(s, coll, name, V):
        s.b = _base(); s.V = V; s.name = name; s.coll = coll; s._rig()

    def _joint(s, spec):
        if spec.get('strategy') == 'CUBE' and spec.get('cube_name') in s.b['G']: return Vector(s.V[s.b['G'][spec['cube_name']]].mean(0))
        if 'vertex_index' in spec and spec.get('strategy') == 'VERTEX': return Vector(s.V[spec['vertex_index']])
        if spec.get('strategy') == 'MEAN': return Vector(s.V[spec['vertex_indices']].mean(0))
        return Vector(spec['default_position'])

    def _rig(s):
        a = bpy.data.armatures.new(s.name); s.arm = bpy.data.objects.new(s.name, a); s.coll.objects.link(s.arm)
        bpy.context.view_layer.objects.active = s.arm; bpy.ops.object.mode_set(mode='EDIT')
        for n, d in s.b['R'].items():
            e = a.edit_bones.new(n); e.head = s._joint(d['head']); e.tail = s._joint(d['tail'])
            if (e.tail - e.head).length < 1e-4: e.tail = e.head + Vector((0, 0, .01))
        for n, d in s.b['R'].items():
            if d.get('parent'): a.edit_bones[n].parent = a.edit_bones[d['parent']]
        bpy.ops.object.mode_set(mode='OBJECT'); s.arm.hide_render = True
        s.rest = {b.name: b.matrix_local.to_3x3() for b in a.bones}

    def skin(s, o, used, wmap=None):
        """wmap: per-vertex [(base index, weight)] for clothes; else direct."""
        g = {}
        if wmap is None: wmap = [[(i, 1.0)] for i in used]
        if 'inv' not in _c:
            inv = [[] for _ in range(len(s.b['V']))]
            for b, ws in s.b['W'].items():
                for i, w in ws: inv[i].append((b, w))
            _c['inv'] = inv
        for vi, lst in enumerate(wmap):
            acc = {}
            for bi, k in lst:
                for b, w in _c['inv'][bi]: acc[b] = acc.get(b, 0) + w * k
            for b, w in acc.items():
                if w > .01: g.setdefault(b, []).append((vi, w))
        for b, ws in g.items():
            vg = o.vertex_groups.new(name=b)
            for vi, w in ws: vg.add([vi], w, 'REPLACE')
        s.coll.objects.link(o); o.parent = s.arm
        md = o.modifiers.new('a', 'ARMATURE'); md.object = s.arm; return o

    def rigid(s, o, bone='head'):
        vg = o.vertex_groups.new(name=bone); vg.add(range(len(o.data.vertices)), 1, 'REPLACE')
        s.coll.objects.link(o); o.parent = s.arm; md = o.modifiers.new('a', 'ARMATURE'); md.object = s.arm; return o

    # ---- pieces -------------------------------------------------------
    def skinmesh(s, tex, legs=False, arms=False):
        b = s.b; F, UV = [], []
        keep = ('head', 'jaw', 'neck', 'special', 'oculi', 'orbic', 'oris', 'levator', 'risorius', 'temporalis', 'eye', 'tongue', 'wrist', 'finger', 'metacarpal', 'clavicle') + (('lowerleg', 'foot') if legs else ()) + (('lowerarm',) if arms else ())
        ok = np.array([d.startswith(keep) for d in b['dom']])
        for f, t, g in zip(b['F'], b['FT'], b['FG']):
            if g == 'body' and any(ok[i] for i in f): F.append(f); UV.append(b['T'][t])
        o, u = _mesh(s.name + '_skin', s.V, F, UV, mat('skin_' + os.path.basename(tex), (1, 1, 1), .55, img=tex, sss=.12)); s.skin(o, u)
        F, UV = [], []
        for f, t, g in zip(b['F'], b['FT'], b['FG']):
            if g in ('helper-l-eye', 'helper-r-eye'): F.append(f)
        if F:                                                                  # iris and pupil are projected from the front: the helper eyeballs carry no eye UVs
            for sg in (-1, 1):
                q = s.V[list({i for f in F for i in f if (s.V[i][0] > 0) == (sg > 0)})]; c = (q.min(0) + q.max(0)) / 2; R = (q.max(0) - q.min(0))[2] / 2
                UV += [(f, [(.5 + (s.V[i][0] - c[0]) / (2 * R), .5 + (s.V[i][2] - c[2]) / (2 * R)) for i in f]) for f in F if (s.V[f[0]][0] > 0) == (sg > 0)]
            o, u = _mesh(s.name + '_eye', s.V, [f for f, _ in UV], [v for _, v in UV], mat('eye', (1, 1, 1), .12, img=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'eye_front.png'), spec=.35)); s.skin(o, u)

    def cage(s, m, regions, off, group='helper-tights', zmin=None, zmax=None, tag='g', thick=.006, flare=0, sub=1, drop=None):
        b = s.b; dom = b['dom']; F = []
        for f, g in zip(b['F'], b['FG']):
            if g != group: continue
            if regions and not all(any(dom[i].startswith(r) for r in regions) for i in f): continue
            z = np.mean([s.V[i][2] for i in f])
            if zmin is not None and z < zmin or zmax is not None and z > zmax: continue
            if drop and drop(np.mean([s.V[i] for i in f], 0)): continue
            F.append(f)
        n = _normals(s.V, F); V = s.V + n * off
        if flare:
            zt = max(V[i][2] for f in F for i in f); zb = min(V[i][2] for f in F for i in f); k = (zt - V[:, 2]) / (zt - zb)
            V[:, :2] *= (1 + flare * np.clip(k, 0, 1))[:, None]
        o, u = _mesh(f'{s.name}_{tag}', V, F, None, m); s.skin(o, u)
        if thick: so = o.modifiers.new('t', 'SOLIDIFY'); so.thickness = thick; so.offset = 1
        if sub: sd = o.modifiers.new('s', 'SUBSURF'); sd.levels = sd.render_levels = sub
        return o

    def collar(s, m, H):
        c = s.V[s.b['G']['joint-neck']].mean(0) if 'joint-neck' in s.b['G'] else np.array(s.arm.data.bones['neck01'].head_local); nk = [i for i in s.b['G']['body'] if s.b['dom'][i].startswith('neck') and abs(s.V[i][2] - H * .85) < .012]
        q = s.V[nk]; lo, hi = q.min(0), q.max(0); c = (lo + hi) / 2; r = (hi - lo)[:2] / 2; V, F = [], []; n = 26
        for e, z in ((.018, -.022), (.012, .012), (.016, .016), (.030, -.016)):
            for k in range(n):
                a = math.radians(-90 + 9 + (342) * k / (n - 1)); f = max(0, -math.sin(a)) ** 3
                V.append((c[0] + (r[0] + e) * math.cos(a), c[1] + (r[1] + e) * math.sin(a), H * .85 + z - f * .024 * (1.7 if e == .030 else 1)))
        for j in range(3):
            for k in range(n - 1): a = j * n + k; F.append((a, a + 1, a + 1 + n, a + n))
        o, _ = _mesh(s.name + '_col', V, F, None, m); s.rigid(o, 'neck01'); so = o.modifiers.new('t', 'SOLIDIFY'); so.thickness = .003

    def _neck(s, H):
        nk = [i for i in s.b['G']['body'] if s.b['dom'][i].startswith('neck') and abs(s.V[i][2] - H * .85) < .014]; q = s.V[nk]; lo, hi = q.min(0), q.max(0); return (lo + hi) / 2, (hi - lo)[:2] / 2

    def muffler(s, m, H):
        """Knitted scarf / turned-up collar: closes the coat at the throat."""
        c, r = s._neck(H); V, F = [], []; n, q = 48, 14
        u = s.V[[i for i in s.b['G']['body'] if s.b['dom'][i].startswith('neck') and abs(s.V[i][2] - H * .872) < .010]]; ci, ri = (u.min(0) + u.max(0)) / 2, (u.max(0) - u.min(0))[:2] / 2      # inner edge hugs the neck, outer edge rests on the coat
        for k in range(n):
            a = 2 * math.pi * k / n; f = max(0, -math.sin(a)); A = np.array([math.cos(a), math.sin(a)]); pi_, po = ci[:2] + (ri + .002) * A, c[:2] + (r + .040 + .022 * f) * A
            for j in range(q):
                b = 2 * math.pi * j / q; w = .5 - .5 * math.cos(b); xy = pi_ + (po - pi_) * w + .003 * math.sin(5 * a) * A
                V.append((xy[0], xy[1], H * .866 - .034 * w ** 1.3 + .030 * math.sin(b) + .005 * math.sin(3 * b + 2 * a) - .012 * f * w + .004 * math.sin(3 * a + 1)))
        for k in range(n):
            for j in range(q): a, b = k * q + j, k * q + (j + 1) % q; a2, b2 = ((k + 1) % n) * q + j, ((k + 1) % n) * q + (j + 1) % q; F.append((a, a2, b2, b))
        o, _ = _mesh(s.name + '_muf', V, F, None, m); s.rigid(o, 'neck01')

    def headscarf(s, m):
        """Platok tied under the chin: clean face opening, falls to the nape."""
        lo, hi = s.head(); c = (lo + hi) / 2; R = (hi - lo) / 2 * np.array([1.13, 1.10, 1.07]); c = c + np.array([0, .004, .004]); V, F = [], []; n, q = 40, 14
        for j in range(q + 1):
            t = math.radians(62 + (178 - 62) * j / q)
            for k in range(n):
                a = 2 * math.pi * k / n; d = np.array([math.sin(t) * math.cos(a), -math.cos(t), math.sin(t) * math.sin(a)])
                pt = c + R * d; low = max(0, -d[2])
                if d[2] < 0: pt[0] = c[0] + (pt[0] - c[0]) * (1 - .18 * low); pt[2] -= .055 * max(0, d[1]) * low + .012 * low
                pt = pt + .0035 * math.sin(7 * a + 3 * t) * d; V.append(tuple(pt))
        for j in range(q):
            for k in range(n): a, b = j * n + k, j * n + (k + 1) % n; F.append((a, b, b + n, a + n))
        F.append(tuple(range(q * n, (q + 1) * n))); o, _ = _mesh(s.name + '_scarf', V, F, None, m); s.rigid(o); so = o.modifiers.new('t', 'SOLIDIFY'); so.thickness = .004
        kz = lo[2] - .012; ky = lo[1] + .03
        for x, sc in ((-.022, (1.5, .7, .55)), (.022, (1.5, .7, .55)), (0, (.8, .9, .8))): s.ball((c[0] + x, ky, kz), .020, m, 'head', sc, 'knot')

    def mhclo(s, folder, tint=None, alpha=False, name=None, off=0, rough=.7, grey=False, zcut=None):
        d = ROOT + folder + '/'; cl = [f for f in os.listdir(d) if f.endswith('.mhclo')][0]
        sc = [1, 1, 1]; rows = []; obj = None; img = None; on = False
        for l in open(d + cl):
            p = l.split()
            if not p or p[0][0] == '#': continue
            if p[0] in ('x_scale', 'y_scale', 'z_scale'):
                ax = {'x': 0, 'z': 1, 'y': 2}[p[0][0]]; sc[ax] = abs(s.V[int(p[1])][ax] - s.V[int(p[2])][ax]) / float(p[3]); continue
            if p[0] == 'obj_file': obj = p[1]
            if p[0] == 'verts': on = True; continue
            if on:
                try: r = [float(x) for x in p]
                except ValueError:
                    if rows: on = False
                    continue
                rows.append(r)
        P, wm = [], []
        for r in rows:
            if len(r) == 1: P.append(s.V[int(r[0])]); wm.append([(int(r[0]), 1)])
            else:
                i = [int(x) for x in r[:3]]; w = r[3:6]; o = r[6:9]
                P.append(sum(w[k] * s.V[i[k]] for k in range(3)) + np.array([o[0] * sc[0], -o[2] * sc[1], o[1] * sc[2]])); wm.append([(i[k], max(0, w[k])) for k in range(3)])
        wm = [[(i, w / max(1e-6, sum(q for _, q in l))) for i, w in l] for l in wm]
        T, F, UV = [], [], []
        for l in open(d + obj):
            if l.startswith('vt '): T.append([float(x) for x in l.split()[1:3]])
            elif l.startswith('f '):
                p = [t.split('/') for t in l.split()[1:]]; F.append([int(a[0]) - 1 for a in p]); UV.append([T[int(a[1]) - 1] for a in p])
        img = [f for f in os.listdir(d) if f.endswith(('diffuse.png', 'diffuse.jpg'))] or [f for f in os.listdir(d) if f.endswith('.png') and 'normal' not in f and '_ao' not in f]
        P = np.array(P)
        if zcut:
            kp = [all(P[i][2] < zcut for i in f) for f in F]; F = [f for f, k in zip(F, kp) if k]; UV = [u for u, k in zip(UV, kp) if k]
        if off: P = P + _normals(P, F) * off
        key = name or os.path.basename(folder) + ('' if not tint else '_%02d%02d%02d' % tuple(min(99, int(t * 10)) for t in tint))
        o, u = _mesh(s.name + '_' + os.path.basename(folder), P, F, UV, mat(key, (1, 1, 1), rough, img=d + img[0], alpha=alpha, tint=tint, grey=grey)); s.skin(o, u, [wm[i] for i in u]); return o

    def head(s):
        i = s.b['G']['body']; h = [k for k in i if s.b['dom'][k].startswith(('head', 'special', 'temporalis', 'oculi'))]; p = s.V[h]
        return p.min(0), p.max(0)

    def flatcap(s, m, beret=False):
        lo, hi = s.head(); c = (lo + hi) / 2; rx, ry = (hi - lo)[:2] / 2 * 1.10; top = hi[2]; zb = top - .095
        V, F = [], []; n = 28
        prof = ([(1.0, 0), (1.03, .02), (1.24, .055), (1.2, .085), (.8, .115), (.3, .125)] if beret else [(1.0, 0), (1.02, .03), (1.13, .06), (1.05, .09), (.75, .108), (.3, .115)])
        for r, z in prof:
            for k in range(n):
                a = 2 * math.pi * k / n; f = -math.sin(a)   # front = -Y
                V.append((c[0] + rx * r * math.cos(a) + (.02 if beret else 0) * (z / .1), c[1] + ry * r * math.sin(a) * (1.06 if not beret else 1) - (0 if beret else .012 * (z / .1)), zb + z * (1 - .22 * f if not beret else 1)))
        for j in range(len(prof) - 1):
            for k in range(n): a, b = j * n + k, j * n + (k + 1) % n; F.append((a, b, b + n, a + n))
        F.append(tuple(range((len(prof) - 1) * n, len(prof) * n)))
        if not beret:                                    # visor
            st = len(V); q = 11
            for r in (1.0, 1.32):
                for k in range(q):
                    a = math.radians(-150 + 120 * k / (q - 1)); e = r if r == 1 else 1 + .32 * math.sin(math.pi * k / (q - 1)) ** .6
                    V.append((c[0] + rx * e * math.cos(a), c[1] + ry * e * math.sin(a) * 1.06, zb + (.004 if r == 1 else -.012)))
            for k in range(q - 1): F.append((st + k, st + k + 1, st + q + k + 1, st + q + k))
        o, _ = _mesh(s.name + '_cap', V, F, None, m); s.rigid(o)
        so = o.modifiers.new('t', 'SOLIDIFY'); so.thickness = .005; sd = o.modifiers.new('s', 'SUBSURF'); sd.levels = sd.render_levels = 1

    def ball(s, p, r, m, bone, sc=(1, 1, 1), tag='b', seg=10):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2 + 1, radius=1); o = bpy.context.object; me = o.data; bpy.data.objects.remove(o)
        me.transform(Matrix.Translation(p) @ Matrix.Diagonal((*[r * q for q in sc], 1))); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        o = bpy.data.objects.new(s.name + tag, me); return s.rigid(o, bone)

    def box(s, center, size, m, bone, tag='box', bev=.012):
        x, y, z = [q / 2 for q in size]; v = [(center[0] + a * x, center[1] + b * y, center[2] + c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
        o, _ = _mesh(s.name + tag, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], None, m, False); s.rigid(o, bone)
        bv = o.modifiers.new('b', 'BEVEL'); bv.width = bev; bv.segments = 2; return o

    # ---- pose ---------------------------------------------------------
    def rot(s, bone, x=0, y=0, z=0, frame=None):
        pb = s.arm.pose.bones[bone]; R = Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(y), 3, 'Y') @ Matrix.Rotation(math.radians(x), 3, 'X')
        r = s.rest[bone]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (r.inverted() @ R @ r).to_quaternion()
        if frame is not None: pb.keyframe_insert('rotation_quaternion', frame=frame)

    def aim(s, sd, up, lo, frame=None):
        """Point the upper arm and forearm along armature-space directions (relative to the torso)."""
        B = s.arm.data.bones; P = s.arm.pose.bones; h = lambda n: B[n + '.' + sd].head_local; u0 = (h('lowerarm01') - h('upperarm01')).normalized(); f0 = (h('wrist') - h('lowerarm01')).normalized()
        R1 = u0.rotation_difference(Vector(up).normalized()).to_matrix(); R2 = f0.rotation_difference(R1.transposed() @ Vector(lo).normalized()).to_matrix()
        for n, R_ in (('upperarm01', R1), ('lowerarm01', R2)):
            m = B[n + '.' + sd].matrix_local.to_3x3(); b = P[n + '.' + sd]; b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = (m.transposed() @ R_ @ m).to_quaternion()
            if frame is not None: b.keyframe_insert('rotation_quaternion', frame=frame)

    def arms(s, sd, swing=0, elbow=14, spread=0, frame=None, twist=0, cross=0):
        """swing: + forward, degrees from vertical; elbow: extra forward bend; cross: forearm turned in."""
        sg = 1 if sd == 'L' else -1; a, b, c = math.radians(swing), math.radians(swing + elbow), math.radians(cross); o = .13 + (.05 if s.kind in ('coat', 'babushka', 'woman') else 0)
        s.aim(sd, (sg * (o + math.sin(math.radians(spread))), -math.sin(a), -math.cos(a)), (sg * (.05 + o * .4) - sg * math.sin(c), -math.sin(b), -math.cos(b)), frame)

    def rotax(s, bone, ax, deg, frame=None):
        pb = s.arm.pose.bones[bone]; r = s.rest[bone]; pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = (r.inverted() @ Matrix.Rotation(math.radians(deg), 3, ax) @ r).to_quaternion()
        if frame is not None: pb.keyframe_insert('rotation_quaternion', frame=frame)

    # ---- hands --------------------------------------------------------
    def _def(s, n):
        """Accumulated deform rotation of a bone in armature space."""
        return s.arm.pose.bones[n].matrix.to_3x3() @ s.arm.data.bones[n].matrix_local.to_3x3().inverted()

    def reach(s, sd, tgt, pole=(0, .3, -1), fwd=None, palm=(0, 0, -1), curl=12, thumb=10):
        """Put the wrist at a world point (two-bone solve after the spine is posed). fwd: finger direction, palm: palm normal (world). curl: degrees per finger joint."""
        B = s.arm.data.bones; PB = s.arm.pose.bones; sg = 1 if sd == 'L' else -1; h = lambda n: B[n + '.' + sd].head_local; up = lambda: bpy.context.view_layer.update()
        PB['upperarm01.' + sd].rotation_mode = PB['lowerarm01.' + sd].rotation_mode = 'QUATERNION'; PB['upperarm01.' + sd].rotation_quaternion = (1, 0, 0, 0); PB['lowerarm01.' + sd].rotation_quaternion = (1, 0, 0, 0); up()
        W = s.arm.matrix_world; WR = W.to_3x3().normalized(); Q = s._def('upperarm01.' + sd); d = Q.transposed() @ (W.inverted() @ Vector(tgt) - PB['upperarm01.' + sd].head); a = (h('lowerarm01') - h('upperarm01')).length; b = (h('wrist') - h('lowerarm01')).length
        L = min(d.length, (a + b) * .998); s.short = d.length - L; n = d.normalized(); c = (a * a - b * b + L * L) / (2 * L); q = Q.transposed() @ WR.transposed() @ Vector((pole[0] + sg * .5, pole[1], pole[2])); q = (q - n * q.dot(n)).normalized(); e = n * c + q * math.sqrt(max(0, a * a - c * c)); s.aim(sd, e, n * L - e); up()
        f0 = (h('finger3-1') - h('wrist')).normalized(); ac = h('finger5-1') - h('finger2-1'); ac = (ac - f0 * ac.dot(f0)).normalized(); pn = f0.cross(ac) * -sg
        if fwd:
            f = WR.transposed() @ Vector(fwd).normalized(); p = WR.transposed() @ Vector(palm); p = (p - f * p.dot(f)).normalized(); R = Matrix((f, p, f.cross(p))).transposed() @ Matrix((f0, pn, f0.cross(pn))); r = s.rest['wrist.' + sd]; Qp = s._def('lowerarm02.' + sd); k = PB['wrist.' + sd]; k.rotation_mode = 'QUATERNION'; k.rotation_quaternion = (r.transposed() @ Qp.transposed() @ R @ r).to_quaternion()
        x = f0.cross(pn)
        for i in range(2, 6):
            for j in range(1, 4): s.rotax(f'finger{i}-{j}.{sd}', x, curl * (.7 + .15 * i / 5 + .15 * j))
        for j in (2, 3): s.rotax(f'finger1-{j}.{sd}', x, thumb)

    def sit(s, turn=0, nod=0, lean=0, knee=82):
        s.arm.delta_location.z = 0
        for sd, g in (('L', 1), ('R', -1)): s.rot('upperleg01.' + sd, x=-knee, z=g * 3); s.rot('lowerleg01.' + sd, x=knee); s.arms(sd, 22, 55, cross=25)
        s.rot('spine03', x=lean, z=turn * .3); s.rot('neck01', z=turn * .3); s.rot('head', z=turn * .5, x=nod)

    STANCE = .60

    def leg(s):
        B = s.arm.data.bones; h = lambda n: B[n].head_local; return (h('lowerleg01.L') - h('upperleg01.L')).length + (h('foot.L') - h('lowerleg01.L')).length

    def stride(s):
        """Ground covered by one full cycle (two steps). Move the body exactly this far per cycle and feet do not slide."""
        return 1.32 * s.leg()

    def step(s, sd, u, drop, frame=None):
        """Two-bone leg solve. u: 0 heel strike, STANCE toe off. The stance ankle travels back at body speed, so it is still in the world."""
        B = s.arm.data.bones; P = s.arm.pose.bones; k = s.leg() / .85; D = s.stride(); q = s.STANCE; r = q * D / 2; e = lambda t: t * t * (3 - 2 * t)
        H, K, A = (B[n + '.' + sd].head_local.copy() for n in ('upperleg01', 'lowerleg01', 'foot')); u %= 1
        if u < q: y = -r + D * u; z = 0; pitch = -16 * max(0, 1 - u / .09) + 38 * e(max(0, (u - .38) / (q - .38)))
        else: t = (u - q) / (1 - q); y = r - 2 * r * e(t); z = .055 * k * math.sin(math.pi * t) ** 1.2; pitch = 38 * (1 - e(min(1, t / .6))) - 16 * e(max(0, (t - .5) / .5))
        z += (.125 * math.sin(math.radians(max(0, pitch))) + .035 * math.sin(math.radians(max(0, -pitch)))) * k
        T = Vector((A.x, A.y + y, A.z + z + drop)); d = T - H; a, b = (K - H).length, (A - K).length; L = min(d.length, (a + b) * .9985); n = d.normalized(); c = (a * a - b * b + L * L) / (2 * L); f = Vector((0, -1, 0)); f = (f - n * f.dot(n)).normalized(); Kn = H + n * c + f * math.sqrt(max(0, a * a - c * c)); An = H + n * L
        R1 = (K - H).rotation_difference(Kn - H).to_matrix(); R2 = (A - K).rotation_difference(R1.transposed() @ (An - Kn)).to_matrix(); R3 = (R1 @ R2).transposed() @ Matrix.Rotation(math.radians(pitch), 3, 'X')
        for m, R_ in (('upperleg01', R1), ('lowerleg01', R2), ('foot', R3)):
            g = B[m + '.' + sd].matrix_local.to_3x3(); pb = P[m + '.' + sd]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (g.transposed() @ R_ @ g).to_quaternion()
            if frame is not None: pb.keyframe_insert('rotation_quaternion', frame=frame)

    def walk(s, ph, amp=1.0, frame=None, hold=None, stoop=4):
        """ph 0..1 gait phase, 0 = left heel strike. hold: 'L'/'R' arm kept still (carrying)."""
        k = dict(frame=frame); c = math.cos(2 * math.pi * ph); L = s.leg(); B = s.arm.data.bones; h = B['upperleg01.L'].head_local.z - B['foot.L'].head_local.z; r = s.STANCE * s.stride() / 2
        drop = max(0, h - math.sqrt((.992 * L) ** 2 - r * r)) - .016 * L * (1 - math.cos(4 * math.pi * ph)) / 2; s.arm.delta_location.z = -drop + (.008 if s.kind in ('girl', 'boy') else .020)
        s.step('L', ph, drop, frame); s.step('R', ph + .5, drop, frame)
        for sd, g in (('L', 1), ('R', -1)): sw = -17 * amp * c * g; s.arms(sd, 3 if hold == sd else sw, 5 if hold == sd else 13 + sw * .35, **k)      # arm opposes leg
        s.rot('spine03', x=stoop, z=-4 * amp * c, **k); s.rot('head', x=-stoop * .5, z=2.5 * amp * c, **k)

    def stand(s, armL=2, armR=2, elbowL=9, elbowR=5, turn=0, nod=0, lean=0, frame=None, w=0):
        k = dict(frame=frame); s.arm.delta_location.z = 0
        for sd, a, e, g in (('L', armL, elbowL, 1), ('R', armR, elbowR, -1)):
            s.arms(sd, -a, e, **k)
            s.rot('upperleg01.' + sd, x=-2, y=-g * 1.5, **k); s.rot('lowerleg01.' + sd, x=3, **k)
        s.rot('spine03', x=3 + lean, z=turn * .3, **k); s.rot('neck01', z=turn * .3, x=nod * .4, **k); s.rot('head', z=turn * .5, x=nod, **k)


TORSO = ('spine', 'breast', 'clavicle', 'shoulder', 'neck', 'upperarm', 'lowerarm', 'root')
LEGS = ('upperleg', 'lowerleg', 'pelvis', 'root', 'spine05')
C = dict(  # muted Soviet textile palette (sRGB-ish linear)
    navy=(.022, .032, .07), grey=(.11, .11, .115), dgrey=(.04, .042, .048), brown=(.10, .055, .032), dbrown=(.045, .027, .018), beige=(.42, .33, .21),
    olive=(.085, .085, .045), burg=(.15, .02, .03), teal=(.03, .12, .13), red=(.45, .02, .02), white=(.72, .70, .66), blue=(.05, .12, .28), mustard=(.40, .22, .04), green=(.04, .11, .06), black=(.012, .012, .014))


def person(coll, name, kind='man', top='grey', bottom='dgrey', hat=None, hatc='dgrey', hair='short02', hairt=None, weight=0., old=0., scale=1., skin=None, bag=None, shoes='shoes03', check=None, shirt='white', extra=(), muf=None):
    fem = kind in ('woman', 'babushka', 'girl'); child = kind in ('girl', 'boy')
    V = body('female' if fem else 'male', 'child' if child else 'young', weight, old, scale, extra)
    p = Person(coll, name, V); p.kind = kind
    H = V[_base()['G']['body'], 2].max()
    ag = 'old' if old > .6 else 'middleage' if old > .25 else 'young'; g = 'female' if fem else 'male'
    d = f'{ROOT}skins/{skin or ag + "_caucasian_" + g}/'; tex = d + [f for f in os.listdir(d) if f.endswith('diffuse.png') or f.endswith('.png')][0]
    cloth = lambda c, **k: mat('cl_' + c + (check and '_ck' or ''), C[c], check=C[check] if check else None, **k)
    plain = lambda c: mat('cl_' + c, C[c])
    p.skinmesh(tex, legs=fem or child)
    ck = C[check] if check else None; tl = lambda k: tailored(f'tl_{k}_{top}_{check}_{shirt}_{round(H,2)}', C[top], C[shirt], H, k, ck)
    if fem:
        ln = .33 if child else .27 if kind == 'babushka' else .30; m = tl('apron' if child else 'coat')
        p.cage(m, TORSO, .020 if not child else .010, zmin=H * .56, zmax=H * .862, tag='top'); p.cage(m, None, .025 if not child else .015, 'helper-skirt', zmin=H * ln, tag='skirt', flare=.10)
        p.cage(mat('stock_' + ('w' if child else 'b'), (.70, .68, .64) if child else (.23, .13, .085), .6, .03, bump=0), ('lowerleg', 'foot', 'upperleg', 'toe'), .003, zmin=0, zmax=H * .42, tag='stock', thick=0)
    elif kind == 'suit':
        o = p.mhclo('clothes/male_elegantsuit01', tint=[x * 9 for x in C[top]], rough=.9)
    else:
        m = tl('jacket' if kind in ('man', 'boy') else 'coat')
        p.cage(plain(bottom), LEGS, .014, zmin=H * .045, tag='trs')
        p.cage(m, TORSO, .022 if not child else .013, zmin=H * .52, zmax=H * .862, tag='top'); p.cage(m, None, .026 if not child else .016, 'helper-skirt', zmin=H * (.455 if kind != 'coat' else .28), tag='tail', flare=.05)
    p.mhclo('clothes/' + shoes, off=.007)
    if kind in ('coat', 'woman', 'babushka'): p.muffler(mat('muf_' + (muf or hatc), C[muf or hatc], bump=.5, scale=140), H)
    elif kind != 'suit': p.collar(mat('shirt_' + (shirt if not child or fem else 'white'), C[shirt], bump=.05), H)
    if hat != 'scarf' and hair:
        ht = p.head()[1][2]; p.mhclo('hair/' + hair, tint=hairt, alpha=True, grey=bool(hairt), zcut=ht - .062 if hat in ('fedora', 'cap') else ht - .05 if hat == 'beret' else None)
    if hat == 'scarf': p.headscarf(mat('scarf_' + hatc + (check or ''), C[hatc], check=C['white'], bump=.3))
    elif hat in ('cap', 'beret'): p.flatcap(mat('hat_' + hatc, C[hatc]), hat == 'beret')
    elif hat == 'fedora': p.mhclo('clothes/fedora01', tint=[min(1, x * 6) for x in C[hatc]])
    if bag:
        sd, typ, col = bag; w = np.array(p.arm.data.bones['wrist.' + sd].tail_local); sg = 1 if sd == 'L' else -1
        # hang from the hand: built in rest pose axis along the forearm
        ax = np.array((p.arm.data.bones['wrist.' + sd].tail_local - p.arm.data.bones['lowerarm01.' + sd].head_local).normalized())
        size = dict(case=(.09, .38, .28), shop=(.12, .34, .32), avoska=(.17, .2, .3))[typ]; c = w + ax * (.12 + size[2] / 2)
        o = p.box((0, 0, 0), size, mat('bag_' + typ + col, C[col], .5), 'wrist.' + sd, 'bag', .03)
        q = Vector((0, 0, -1)).rotation_difference(Vector(ax)).to_matrix().to_4x4(); o.data.transform(Matrix.Translation(c) @ q)
        h = p.box((0, 0, 0), (.02, .14, .12), mat('bag_h', C['black'], .5), 'wrist.' + sd, 'hdl', .008); h.data.transform(Matrix.Translation(w + ax * .08) @ q)
    if child:
        z = H * .66; p.box((0, H * .073, z), (.23 * scale, .09 * scale, .22 * scale), mat('satchel_' + top, C['burg' if fem else 'dbrown'], .45), 'spine02', 'satchel', .025)
        if fem:
            lo, hi = p.head()
            for sg in (-1, 1): p.ball(((lo[0] + hi[0]) / 2 + sg * .095, hi[1] - .06, hi[2] - .05), .042, mat('bow', (.85, .84, .82), .8, bump=.6, scale=20), 'head', (1, .55, .8), f'bow{sg}')
    return p
