"""1985 vehicles. PAZ-672 is modelled here to factory proportions (approx. 7.15 x 2.44 x 2.95 m, wheelbase 3.6 m);
VAZ-2101 (CC0, INuruhusssen) and IZh-27151 (CC-BY, Terrikon) are cleaned BlendSwap models. All face +X, origin on ground."""
import bpy, os, math
from mathutils import Matrix, Vector
A = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'veh')) + '/'


def paint(name, col, rough=.38, dirt=.45, zd=.75, metal=0, coat=.25):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree; L = N.links.new; b = N.nodes['Principled BSDF']
    b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .2
    g = N.nodes.new('ShaderNodeNewGeometry'); tc = N.nodes.new('ShaderNodeTexCoord'); sp = N.nodes.new('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], sp.inputs[0])
    n = N.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.2; n.inputs['Detail'].default_value = 8; L(tc.outputs['Object'], n.inputs['Vector'])
    r = N.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = zd; r.inputs[2].default_value = .15; L(sp.outputs[2], r.inputs[0])
    k = N.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = dirt; L(r.outputs[0], k.inputs[0])
    k2 = N.nodes.new('ShaderNodeMapRange'); k2.inputs[1].default_value = .45; k2.inputs[2].default_value = .8; k2.inputs[4].default_value = .22 * (dirt / .45); L(n.outputs[0], k2.inputs[0]); L(k2.outputs[0], k.inputs[2])
    x = N.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (*col, 1); x.inputs[7].default_value = (.20, .16, .115, 1); L(k.outputs[0], x.inputs[0]); L(x.outputs[2], b.inputs['Base Color'])
    q = N.nodes.new('ShaderNodeMapRange'); q.inputs[3].default_value = rough; q.inputs[4].default_value = .9; L(k.outputs[0], q.inputs[0]); L(q.outputs[0], b.inputs['Roughness'])
    return m


def simple(name, col, rough=.5, metal=0, trans=0, emit=0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Transmission Weight'].default_value = trans
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    return m


def glass():
    m = bpy.data.materials.get('vglass')
    if m: return m
    m = bpy.data.materials.new('vglass'); m.use_nodes = True; N = m.node_tree; N.nodes.clear(); o = N.nodes.new('ShaderNodeOutputMaterial'); mx = N.nodes.new('ShaderNodeMixShader'); t = N.nodes.new('ShaderNodeBsdfTransparent'); g = N.nodes.new('ShaderNodeBsdfGlossy'); f = N.nodes.new('ShaderNodeFresnel'); f.inputs[0].default_value = 1.75
    t.inputs[0].default_value = (.62, .68, .66, 1); g.inputs['Roughness'].default_value = .04; N.links.new(f.outputs[0], mx.inputs[0]); N.links.new(t.outputs[0], mx.inputs[1]); N.links.new(g.outputs[0], mx.inputs[2]); N.links.new(mx.outputs[0], o.inputs[0]); return m


class B:
    def __init__(s, coll, name):
        s.c = coll; s.root = bpy.data.objects.new(name, None); coll.objects.link(s.root); s.n = name; s.wheels = []
    def add(s, me, m, par=None, tag='p', smooth=False):
        me.materials.append(m) if m else None
        if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        o = bpy.data.objects.new(s.n + '_' + tag, me); s.c.objects.link(o); o.parent = par or s.root; return o
    def box(s, c, d, m, bev=.01, rot=None, tag='box', par=None):
        x, y, z = [q / 2 for q in d]; v = [Vector((a * x, b * y, e * z)) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]
        me = bpy.data.meshes.new(tag); me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        M = Matrix.Translation(c) @ (rot.to_4x4() if rot else Matrix()); me.transform(M); o = s.add(me, m, par, tag)
        if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = min(bev, min(d) * .45); b.segments = 2
        return o
    def cyl(s, c, r, l, m, axis='X', tag='cyl', n=28, par=None, r2=None):
        v, f = [], []
        for e, rr in ((-.5, r), (.5, r2 or r)):
            for k in range(n): a = 2 * math.pi * k / n; v.append((rr * math.cos(a), rr * math.sin(a), e * l))
        for k in range(n): j = (k + 1) % n; f.append((k, j, j + n, k + n))
        f += [tuple(reversed(range(n))), tuple(range(n, 2 * n))]; me = bpy.data.meshes.new(tag); me.from_pydata(v, [], f)
        R = {'X': Matrix.Rotation(math.pi / 2, 4, 'Y'), 'Y': Matrix.Rotation(math.pi / 2, 4, 'X'), 'Z': Matrix()}[axis]; me.transform(Matrix.Translation(c) @ R)
        o = s.add(me, m, par, tag); b = o.modifiers.new('b', 'BEVEL'); b.width = min(r, l) * .12; b.segments = 2; b.limit_method = 'ANGLE'; return o
    def wheel(s, x, y, r, w, hub, dual=False):
        e = bpy.data.objects.new(s.n + '_w', None); e.location = (x, y, r); e.parent = s.root; s.c.objects.link(e); s.wheels.append((e, r)); sg = 1 if y > 0 else -1
        ty = simple('tyre', (.018, .017, .016), .92)
        prof = [(.62, -.5), (.72, -.52), (.93, -.5), (1, -.34), (1, .34), (.93, .5), (.72, .52), (.62, .5)]; v, f = [], []; n = 40
        for q, z in prof:
            for k in range(n): a = 2 * math.pi * k / n; v.append((r * q * math.cos(a), z * w, r * q * math.sin(a)))
        for j in range(len(prof) - 1):
            for k in range(n): t = (k + 1) % n; f.append((j * n + k, j * n + t, (j + 1) * n + t, (j + 1) * n + k))
        me = bpy.data.meshes.new('ty'); me.from_pydata(v, [], f); s.add(me, ty, e, 'ty', True)
        s.cyl((0, sg * w * (.12 if not dual else -.1), 0), r * .63, w * .5, hub, 'Y', par=e); s.cyl((0, sg * w * (.42 if not dual else .2), 0), r * .22, w * .3, hub, 'Y', par=e)
        for k in range(6 if r > .4 else 4): a = k * math.pi / 3 if r > .4 else k * math.pi / 2; s.cyl((r * .36 * math.cos(a), sg * w * (.40 if not dual else .17), r * .36 * math.sin(a)), r * .045, .03, simple('bolt', (.09, .085, .08), .6, .5), 'Y', par=e, n=8)
        for k in range(8): a = k * math.pi / 4 + .39; s.cyl((r * .5 * math.cos(a), sg * w * (.378 if not dual else .157), r * .5 * math.sin(a)), r * .055, .012, simple('blk', (.01, .01, .01), .9), 'Y', par=e, n=10)


def text(b, body, size, loc, rot, m, font=None, ext=.002, par=None, sx=1):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = ext
    if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.materials.append(m); o = bpy.data.objects.new('t', cu); b.c.objects.link(o); o.parent = par or b.root; o.location = loc; o.rotation_euler = rot; o.scale.x = sx; return o


FN = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'


def plate(b, txt, x, z, front=True, w=.52, h=.112, tilt=0):
    """GOST 3207-77 style: white field, black characters. Letter series are placeholders (see docs)."""
    g = 1 if front else -1; b.box((x, 0, z), (.008, w, h), simple('plw', (.72, .72, .68), .5), .003)
    text(b, txt, h * .92, (x + g * .006, 0, z), (math.pi / 2, 0, g * math.pi / 2), simple('plb', (.01, .01, .01), .5), FN, .001, sx=.80)


def paz672(coll, name='paz', low=(.055, .15, .27), up=(.70, .66, .55), route='ЖИРНОВСК', num='1', no='12-47 ВДА', door=0.):
    """Body is a lofted superellipse shell: rounded nose and tail, sloped roof shoulders with roof-edge windows."""
    b = B(coll, name); LQ, WQ = 7.15, 2.40; pu = paint('paz_up' + name, up); pl = paint('paz_lo' + name, low); gl = glass(); ch = simple('chrome', (.62, .62, .60), .22, 1); rb = simple('rubber', (.015, .015, .015), .8); inn = simple('paz_in', (.36, .33, .27), .7)
    def sect(x):                                   # half-width, roof height at station x (0=nose .. L=tail)
        def e(t, p, r): return (1 - max(0, 1 - t / r) ** p) ** (1 / p)
        w = WQ / 2 * min(e(max(x, .0), 2.6, .62), e(max(LQ - x, .0), 2.6, .45)); top = 2.86 - .34 * max(0, 1 - x / 1.0) ** 2.2 - .28 * max(0, 1 - (LQ - x) / .8) ** 2.4; return w, top
    zs = [.50, .62, .98, 1.18, 1.32, 2.06, 2.22, 2.42, 2.58, 2.72, 2.80, 2.82]; ins = [.05, .015, 0, 0, .004, .055, .075, .13, .25, .50, .82, 1.2]
    xs = [0.0, .05, .16, .36, .62, .95, 1.10, 1.62, 1.72, 2.52, 2.62, 3.42, 3.52, 4.32, 4.42, 5.22, 5.32, 6.12, 6.30, 6.70, 6.95, 7.09, 7.15]
    def pt(x, j, sg):
        w, top = sect(x); f = zs[j] / 2.82; z = zs[j] if zs[j] < 2.1 else 2.1 + (zs[j] - 2.1) * (top - 2.1) / (2.82 - 2.1); y = max(0, w - ins[j] * (w / 1.2)); rake = max(0, z - 1.3) * .16 * max(0, 1 - x / .62) ** 1.0
        rk2 = max(0, z - 1.3) * .10 * max(0, 1 - (LQ - x) / .45); return (LQ / 2 - x - rake + rk2, sg * y, z)
    xs = [max(x, .004) if x < .01 else min(x, LQ - .004) for x in xs]; n = len(zs); V, F, MI = [], [], []
    ring = [(j, 1) for j in range(n)] + [(j, -1) for j in range(n - 2, -1, -1)]; R = len(ring)
    for x in xs:
        for j, sg in ring: V.append(pt(x, j, sg))
    win = {(7, 9), (9, 11), (11, 13), (13, 15), (15, 17)}
    def isw(i, j, sg):
        side = (xs[i], xs[i + 1]); wide = side[1] - side[0] > .45
        return j == 4 and (wide and 1.0 < side[0] < 6.0 or i in (4,)) or j == 7 and wide and 1.0 < side[0] < 6.0
    dr = lambda i, sg: sg == -1 and (i == 6 or i == 16)       # right side folding doors (front and rear)
    for i in range(len(xs) - 1):
        for k in range(R - 1):
            j0, s0 = ring[k]; j1, s1 = ring[k + 1]; sg = 1 if k < n - 1 else -1; j = min(j0, j1); f = (i * R + k, (i + 1) * R + k, (i + 1) * R + k + 1, i * R + k + 1)
            mi = 3 if isw(i, j, sg) else 1 if j <= 2 else 0
            F.append(f); MI.append(mi)
    for e in (0, len(xs) - 1):                       # nose and tail caps in strips
        for j in range(n - 1): a, c = e * R + j, e * R + (R - 1 - j); d, g = a + 1, c - 1; F.append((a, d, g, c) if g != d else (a, d, c)); MI.append(3 if False else 1 if j <= 2 else 0)
    me = bpy.data.meshes.new('body'); me.from_pydata(V, [], F); [me.materials.append(q) for q in (pu, pl, inn, gl, rb)]; me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.validate()
    o = bpy.data.objects.new(name + '_body', me); coll.objects.link(o); o.parent = b.root
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); w = [f for f in bm.faces if f.material_index == 3]
    bmesh.ops.inset_individual(bm, faces=w, thickness=.035, depth=-.012, use_even_offset=True); fr = set(bm.faces) ; bm.to_mesh(me); bm.free()
    # window frames: faces ringed by inset keep glass index -> recolour the thin rims
    for p in me.polygons:
        if p.material_index == 3 and p.area < .09 and p.center.z < 2.15: p.material_index = 4
    L2 = LQ / 2
    # windscreen: two curved panes + centre post, destination window above
    def nose(y, z):
        lo, hi = 0., .62                              # invert half-width -> station
        for _ in range(24):
            m = (lo + hi) / 2; w = sect(m)[0]; w -= (.0 if z < 1.32 else (z - 1.32) / .74 * .055 if z < 2.06 else .055 + (z - 2.06) * .2) * (w / 1.2)
            if w < abs(y): lo = m
            else: hi = m
        return L2 - hi - max(0, z - 1.3) * .16 * max(0, 1 - hi / .62)
    def tailx(y, z):
        lo, hi = 0., .45
        for _ in range(24):
            m = (lo + hi) / 2; w = sect(LQ - m)[0]
            if w < abs(y): lo = m
            else: hi = m
        return -(L2 - hi) + max(0, z - 1.3) * .10 * max(0, 1 - hi / .45)
    def panel(y0, y1, z0, z1, off, m, tag, fn=nose, ny=10, nz=5, r=.09):
        v, f = [], []; g = 1 if fn is nose else -1; cy, cz = (y0 + y1) / 2, (z0 + z1) / 2; hy, hz = (y1 - y0) / 2, (z1 - z0) / 2
        for a in range(ny + 1):
            for c in range(nz + 1):
                u, w = -1 + 2 * a / ny, -1 + 2 * c / nz; y, z = u * hy, w * hz                  # rounded corners
                dy, dz = abs(y) - (hy - r), abs(z) - (hz - r)
                if dy > 0 and dz > 0: q = math.hypot(dy, dz); k = r / max(q, r); y = math.copysign(hy - r + dy * k, y); z = math.copysign(hz - r + dz * k, z)
                y += cy; z += cz; v.append((fn(y, z) + g * off, y, z))
        for a in range(ny):
            for c in range(nz): i = a * (nz + 1) + c; f.append((i, i + nz + 1, i + nz + 2, i + 1))
        me = bpy.data.meshes.new(tag); me.from_pydata(v, [], f); return b.add(me, m, None, tag, True)
    dark = simple('cabin', (.035, .04, .042), .12)
    for a, c in ((-1.0, -.03), (.03, 1.0)): panel(a, c, 1.30, 2.06, .006, rb, 'wsr'); panel(a + .035, c - .035, 1.335, 2.025, .012, dark, 'ws')
    panel(-.52, .52, 2.18, 2.40, .012, rb, 'dst'); panel(-.49, .49, 2.205, 2.375, .017, simple('dest', (.70, .67, .56), .7), 'dst2')
    text(b, route, .115, (nose(0, 2.29) + .024, .12, 2.29), (math.pi / 2, 0, math.pi / 2), simple('ink', (.02, .02, .03), .6), FN, sx=.85); text(b, num, .16, (nose(.4, 2.29) + .026, -.40, 2.29), (math.pi / 2, 0, math.pi / 2), simple('inkr', (.35, .02, .02), .6), FN)
    # slatted grille, chrome-rimmed round lamps
    panel(-.50, .50, .80, 1.10, .008, simple('grbk', (.02, .02, .02), .9), 'gr', r=.12)
    for k in range(5): z = .845 + k * .052; h = .47 - (.05 if k in (0, 4) else 0); [b.box(((nose(y, z) + .018), y, z), (.022, .165, .026), ch, .006, tag='slat') for y in [(-h + .08) + q * (2 * h - .16) / 5 for q in range(6)]]
    lamp = simple('lamp', (.75, .75, .70), .08); 
    for sg in (-1, 1):
        x = nose(.79, .93); R_ = Matrix.Rotation(sg * math.radians(24), 4, 'Z')
        for r, l, m, dx in ((.125, .07, ch, .0), (.103, .085, lamp, .004)): c = b.cyl((0, 0, 0), r, l, m, 'X'); c.data.transform(Matrix.Translation((x + dx, sg * .79, .95)) @ R_)
        c = b.cyl((0, 0, 0), .045, .05, simple('amber', (.75, .22, .02), .25), 'X'); c.data.transform(Matrix.Translation((nose(.86, 1.17) + .01, sg * .86, 1.17)) @ R_)
        for z, m, r in ((1.02, 'tlr', .055), (.88, 'amber', .05)): b.cyl((tailx(.92, z) - .01, sg * .92, z), r, .05, simple(m, (.45, .01, .01) if m == 'tlr' else (.75, .22, .02), .25), 'X')
        b.box((nose(1.0, 1.75) + .14, sg * 1.33, 1.74), (.05, .15, .27), rb, .02); b.box((nose(1.0, 1.75) + .06, sg * 1.22, 1.86), (.03, .26, .025), rb, .005)
        for y in (.30,): b.box((nose(sg * .4, 1.5) + .03, sg * .42, 1.52), (.012, .012, .46), rb, .003, Matrix.Rotation(sg * .5, 3, 'X'))
    panel(-.82, .82, 1.36, 2.02, .006, rb, 'rw', tailx); panel(-.79, .79, 1.39, 1.99, .012, dark, 'rw2', tailx)
    for f, s_ in ((nose, 1), (tailx, -1)):             # curved bumpers
        v, fc = [], []
        ys = [-1.12 + 2.24 * k / 16 for k in range(17)]
        for y in ys:
            for dz, dx in ((.50, .05), (.52, .10), (.63, .10), (.65, .05)): v.append((f(min(abs(y), 1.1), .6) + s_ * dx, y, dz))
        for k in range(16):
            for q in range(3): a = k * 4 + q; fc.append((a, a + 4, a + 5, a + 1))
        me = bpy.data.meshes.new('bmp'); me.from_pydata(v, [], fc); o = b.add(me, simple('bmpr', (.55, .53, .47), .5), None, 'bmp', True); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .012
    plate(b, no, nose(0, .6) + .112, .575); plate(b, no, tailx(0, .8) - .012, .80, False)
    # belt mouldings, doors, wheel arches, interior
    for sg in (-1, 1):
        for z in (1.20,): b.box((-.1, sg * 1.203, z), (5.9, .012, .028), ch, .004, tag='belt')
    for xc in (L2 - 1.36, -L2 + 1.42):
        b.box((xc, -1.196, 1.38), (.70, .03, 1.62), rb, .02, tag='dframe')
        for q in (-1, 1):
            b.box((xc + q * .165, -1.208, 1.02), (.30, .03, .82), pl, .01, tag='dlow'); b.box((xc + q * .165, -1.196, 1.80), (.30, .03, .70), pu, .01, tag='dup'); b.box((xc + q * .165, -1.208, 1.80), (.22, .02, .58), dark, .03, tag='dgl')
    for x in (1.95, -1.65):
        for sg in (-1, 1): a = b.cyl((x, sg * 1.09, .47), .54, .234, simple('arch', (.012, .012, .012), .95), 'Y', n=48, tag='arch'); a.modifiers.clear(); [setattr(v.co, 'z', max(v.co.z, .505)) for v in a.data.vertices]; b.wheel(x, sg * 1.092, .46, .25, simple('hub', (.38, .36, .31), .55), dual=x < 0)
    b.box((0, 0, .52), (6.6, 2.1, .06), simple('under', (.02, .02, .02), .95), .0); b.box((-.2, 0, .74), (6.3, 2.2, .03), inn, 0)
    st = simple('seat', (.17, .045, .03), .6)
    for k in range(6):
        for y in (-.72, .72):
            if y < 0 and k in (0, 5): continue
            b.box((1.6 - k * .78, y, 1.12), (.42, .82, .10), st, .03); b.box((1.4 - k * .78, y, 1.42), (.08, .82, .58), st, .03)
    b.box((0, 0, 2.1), (5.4, .02, .02), ch, .004); return b


def _load(coll, name, f, keep=None):
    with bpy.data.libraries.load(A + f) as (s, d): d.objects = list(s.objects)
    return [o for o in d.objects if o]


def _bake(coll, name, objs, M, repl):
    """Join evaluated meshes (static) keeping wheels as separate objects."""
    b = B(coll, name); tmp = bpy.data.collections.new('tmp'); bpy.context.scene.collection.children.link(tmp)
    for o in objs:
        if o.name not in tmp.objects: tmp.objects.link(o)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in objs:
        if o.type != 'MESH' or o.hide_render: continue
        ev = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev); me.transform(M @ ev.matrix_world)
        if M.to_3x3().determinant() < 0: me.flip_normals()
        for i, m in enumerate(me.materials):
            r = repl(m.name if m else '', o.name)
            if r: me.materials[i] = r
        out.append((o.name, me))
    for o in objs: bpy.data.objects.remove(o)
    bpy.data.collections.remove(tmp); return b, out


def _finish(b, out, dirtsmooth=True):
    for n, me in out:
        o = bpy.data.objects.new(b.n + '_' + n, me); b.c.objects.link(o); o.parent = b.root
    return b


def vaz2101(coll, name='vaz', col=(.60, .50, .33), no='д 34-12 ВД'):
    P = paint('vaz_' + name, col); ch = simple('chrome', (.62, .62, .60), .22, 1); rb = simple('rubber', (.015, .015, .015), .8); gl = glass(); dk = simple('cabin2', (.03, .028, .026), .7)
    ob = _load(coll, name, 'lada.blend'); keep = [o for o in ob if o.type == 'MESH' and 'wheel' not in o.name.lower() and o.name.split('.')[0] not in ('Plane',) and o.name not in ('Roof.001', 'Roof.002', 'Interior.001', 'Hood')]
    def rep(m, o):
        if m.startswith('Body'): return P
        if 'Glass' in m and 'Head' not in m: return gl
        if 'Headlight' in m: return simple('lamp', (.75, .75, .70), .08)
        if 'metal' in m or 'logo' in m or 'Exhaust' in m: return ch
        if m.startswith('Light'): return simple('tlr', (.45, .01, .01), .25) if 'Back' in o or '001' in o or '002' in o else simple('amber', (.75, .22, .02), .25)
        if 'ubber' in m or 'details' in m or 'bottom' in m: return rb
        return dk
    for o in ob:
        if o.type == 'ARMATURE': o.data.pose_position = 'REST'      # source file is saved in a drift pose
    S = 4.07 / 2.66; b, out = _bake(coll, name, ob, Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Diagonal((S, S, S, 1)), rep)
    bb = lambda me: [[f(v.co[i] for v in me.vertices) for i in range(3)] for f in (min, max)]
    whl = [bb(me) for n, me in out if n.lower().startswith(('wheel', 'def--wheel'))]
    out = [(n, me) for n, me in out if len(me.vertices) and not n.lower().startswith(('wheel', 'def--wheel', 'wgt', 'plane', 'wips', 'secondrt light holder.001')) and not n.startswith(('Roof.00', 'Hood\0'))]
    lo = [min(bb(me)[0][i] for _, me in out) for i in range(3)]; hi = [max(bb(me)[1][i] for _, me in out) for i in range(3)]; cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    print('vaz body', lo, hi, 'wheels', whl); dz = 1.44 - hi[2]
    for _, me in out: me.transform(Matrix.Translation((-cx, -cy, dz)))
    _finish(b, out); hub = simple('hubc', (.42, .42, .41), .35, .8); W = [((l[0] + h[0]) / 2 - cx, (l[1] + h[1]) / 2 - cy) for l, h in whl]
    for x, y in W: b.wheel(x, math.copysign(.665, y), .295, .165, hub)
    plate(b, no, 2.04, .40); plate(b, no, -2.04, .52, False); return b


def izh27151(coll, name='izh', col=(.10, .20, .16), no='45-08 ВДЕ'):
    P = paint('izh_' + name, col); ob = _load(coll, name, 'izh.blend'); ch = simple('chrome', (.62, .62, .60), .22, 1)
    rep = lambda m, o: P if m.startswith('car_kuzov') else glass() if m == 'car_glass' else ch if m == 'car_chrome' else None
    S = 4.13 / 6.6; b, out = _bake(coll, name, ob, Matrix.Diagonal((S, S * .92, S, 1)) @ Matrix.Translation((-.3, 0, 0)), rep); _finish(b, out); plate(b, no, 2.08, .36); plate(b, no, -2.08, .62, False); return b
