"""Shared helpers: mesh builders, materials, parenting. Blender 5.x (bpy)."""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler

C = bpy.context
D = bpy.data


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)


JCB_YELLOW = srgb('#F4C400')
IND_BLACK = srgb('#17191C')
EARTH = srgb('#55483C')
SILVER = srgb('#AEB7BD')
AMBER = srgb('#FFB000')

# ---------------------------------------------------------------- objects

def link(ob, parent=None, coll=None):
    (coll or C.scene.collection).objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    ob = D.objects.new(name, None)
    ob.location = loc
    ob.rotation_euler = rot
    ob.empty_display_size = 0.2
    return link(ob, parent)


def mesh_ob(name, verts, faces, mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth_angle=35,
            bevel=0.0, seg=2):
    me = D.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate()
    me.update()
    ob = D.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    if mat:
        me.materials.append(mat)
    link(ob, parent)
    finish(ob, smooth_angle, bevel, seg)
    return ob


def finish(ob, smooth_angle=35, bevel=0.0, seg=2):
    me = ob.data
    try:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(smooth_angle))
    except Exception:
        for p in me.polygons:
            p.use_smooth = False
    if bevel > 0:
        m = ob.modifiers.new('bevel', 'BEVEL')
        m.width = bevel
        m.segments = seg
        m.limit_method = 'ANGLE'
        m.angle_limit = math.radians(40)
        m.harden_normals = False
        w = ob.modifiers.new('wn', 'WEIGHTED_NORMAL')
        w.keep_sharp = True
    return ob


def box(name, size, loc=(0, 0, 0), mat=None, parent=None, rot=(0, 0, 0), bevel=0.012, seg=2):
    sx, sy, sz = [s / 2 for s in size]
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
         (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return mesh_ob(name, v, f, mat, parent, loc, rot, bevel=bevel, seg=seg)


def prism(name, pts, w0, w1, axis='Y', mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.012, seg=2):
    """Extrude closed 2D polygon pts (a,b) between w0..w1 along axis.
    axis 'Y': pts are (x,z). axis 'Z': pts are (x,y). axis 'X': pts are (y,z)."""
    n = len(pts)

    def P(a, b, w):
        if axis == 'Y':
            return (a, w, b)
        if axis == 'Z':
            return (a, b, w)
        return (w, a, b)
    # ensure CCW orientation
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    if area < 0:
        pts = pts[::-1]
    v = [P(a, b, w0) for a, b in pts] + [P(a, b, w1) for a, b in pts]
    f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        f.append((i, j, n + j, n + i))
    ob = mesh_ob(name, v, f, mat, parent, loc, rot, bevel=bevel, seg=seg)
    # fix normals
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free()
    return ob


def cyl(name, r, h, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None, n=24, bevel=0.0, r2=None, cap=True):
    """Cylinder along local +Z from 0..h."""
    r2 = r if r2 is None else r2
    v = []
    for i in range(n):
        a = 2 * math.pi * i / n
        v.append((r * math.cos(a), r * math.sin(a), 0))
    for i in range(n):
        a = 2 * math.pi * i / n
        v.append((r2 * math.cos(a), r2 * math.sin(a), h))
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    if cap:
        f.append(tuple(range(n))[::-1])
        f.append(tuple(range(n, 2 * n)))
    return mesh_ob(name, v, f, mat, parent, loc, rot, smooth_angle=50, bevel=bevel)


def torus_ring(name, R, r, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None, n=24, m=10):
    v, f = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        for j in range(m):
            b = 2 * math.pi * j / m
            v.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
    for i in range(n):
        for j in range(m):
            f.append((i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m))
    return mesh_ob(name, v, f, mat, parent, loc, rot, smooth_angle=80)


def sphere(name, r, loc=(0, 0, 0), mat=None, parent=None, n=16, m=10, scale=(1, 1, 1)):
    v, f = [(0, 0, -r)], []
    for j in range(1, m):
        b = -math.pi / 2 + math.pi * j / m
        for i in range(n):
            a = 2 * math.pi * i / n
            v.append((r * math.cos(b) * math.cos(a), r * math.cos(b) * math.sin(a), r * math.sin(b)))
    v.append((0, 0, r))
    top = len(v) - 1
    for i in range(n):
        f.append((0, 1 + (i + 1) % n, 1 + i))
    for j in range(m - 2):
        for i in range(n):
            a = 1 + j * n + i; b = 1 + j * n + (i + 1) % n
            f.append((a, b, b + n, a + n))
    for i in range(n):
        f.append((top, 1 + (m - 2) * n + i, 1 + (m - 2) * n + (i + 1) % n))
    ob = mesh_ob(name, v, f, mat, parent, loc, smooth_angle=89)
    ob.scale = scale
    return ob


def tube_between(name, p0, p1, r, mat, parent=None, n=16):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    ob = cyl(name, r, d.length, mat=mat, parent=parent, n=n)
    ob.location = p0
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return ob


def curve_tube(name, pts, r, mat, parent=None, res=10):
    cu = D.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    cu.resolution_u = res
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cu.use_fill_caps = True
    ob = D.objects.new(name, cu)
    cu.materials.append(mat)
    return link(ob, parent)


def text(name, s, size, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), extrude=0.004, font=None,
         align='CENTER'):
    cu = D.curves.new(name, 'FONT')
    cu.body = s
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = 'CENTER'
    if font:
        cu.font = font
    ob = D.objects.new(name, cu)
    ob.location = loc
    ob.rotation_euler = rot
    cu.materials.append(mat)
    return link(ob, parent)

# ---------------------------------------------------------------- materials

def new_mat(name):
    m = D.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    return m


def nodes(m):
    return m.node_tree.nodes, m.node_tree.links


def principled(name, color, rough=0.5, metal=0.0, coat=0.0, spec=0.5):
    m = new_mat(name)
    nt, ln = nodes(m)
    b = nt.get('Principled BSDF')
    b.inputs['Base Color'].default_value = color
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.12
    b.inputs['Specular IOR Level'].default_value = spec
    return m


def add_highlight(m, color=AMBER, strength=3.0, tint=0.35):
    """Adds a Value node 'HL' (0..1) driving an amber rim emission + base tint."""
    nt, ln = nodes(m)
    b = nt.get('Principled BSDF')
    hl = nt.new('ShaderNodeValue'); hl.name = 'HL'; hl.label = 'HL'
    hl.outputs[0].default_value = 0.0
    lw = nt.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    mix = nt.new('ShaderNodeMath'); mix.operation = 'MULTIPLY_ADD'
    ln.new(lw.outputs['Facing'], mix.inputs[0]); mix.inputs[1].default_value = 0.8; mix.inputs[2].default_value = 0.25
    mul = nt.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    ln.new(mix.outputs[0], mul.inputs[0]); ln.new(hl.outputs[0], mul.inputs[1])
    mul2 = nt.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'
    ln.new(mul.outputs[0], mul2.inputs[0]); mul2.inputs[1].default_value = strength
    b.inputs['Emission Color'].default_value = color
    ln.new(mul2.outputs[0], b.inputs['Emission Strength'])
    # base tint
    base = b.inputs['Base Color']
    if not base.is_linked:
        mixc = nt.new('ShaderNodeMix'); mixc.data_type = 'RGBA'
        mixc.inputs['A'].default_value = base.default_value
        mixc.inputs['B'].default_value = color
        t = nt.new('ShaderNodeMath'); t.operation = 'MULTIPLY'
        ln.new(hl.outputs[0], t.inputs[0]); t.inputs[1].default_value = tint
        ln.new(t.outputs[0], mixc.inputs['Factor'])
        ln.new(mixc.outputs['Result'], base)
    return m


def set_hl(m, v):
    n = m.node_tree.nodes.get('HL')
    if n:
        n.outputs[0].default_value = v


def grime(m, coord='Object', scale=2.5, amount=0.5, mud=srgb('#2b2119'), zgrad=None, scratch=True):
    """Mix mud splotches (and optional low-height gradient) + fine scratches into principled base."""
    nt, ln = nodes(m)
    b = nt.get('Principled BSDF')
    base_col = tuple(b.inputs['Base Color'].default_value)
    base_rough = b.inputs['Roughness'].default_value
    tc = nt.new('ShaderNodeTexCoord')
    noise = nt.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = scale
    noise.inputs['Detail'].default_value = 8; noise.inputs['Roughness'].default_value = 0.62
    ln.new(tc.outputs[coord], noise.inputs['Vector'])
    ramp = nt.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.62 - amount * 0.18
    ramp.color_ramp.elements[1].position = 0.70 - amount * 0.12
    ln.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    fac = ramp.outputs['Color']
    if zgrad is not None:
        sep = nt.new('ShaderNodeSeparateXYZ'); ln.new(tc.outputs[coord], sep.inputs[0])
        mr = nt.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = zgrad[1]; mr.inputs['From Max'].default_value = zgrad[0]
        ln.new(sep.outputs['Z'], mr.inputs['Value'])
        add = nt.new('ShaderNodeMath'); add.operation = 'ADD'; add.use_clamp = True
        n2 = nt.new('ShaderNodeMath'); n2.operation = 'MULTIPLY'
        ln.new(mr.outputs[0], n2.inputs[0]); ln.new(noise.outputs['Fac'], n2.inputs[1])
        n3 = nt.new('ShaderNodeMath'); n3.operation = 'MULTIPLY'; n3.inputs[1].default_value = 1.6
        ln.new(n2.outputs[0], n3.inputs[0])
        bw = nt.new('ShaderNodeRGBToBW'); ln.new(ramp.outputs['Color'], bw.inputs[0])
        ln.new(bw.outputs[0], add.inputs[0]); ln.new(n3.outputs[0], add.inputs[1])
        fac = add.outputs[0]
    col = nt.new('ShaderNodeMix'); col.data_type = 'RGBA'
    col.inputs['A'].default_value = base_col
    # mud colour variation
    mudn = nt.new('ShaderNodeTexNoise'); mudn.inputs['Scale'].default_value = 14
    ln.new(tc.outputs[coord], mudn.inputs['Vector'])
    mudc = nt.new('ShaderNodeMix'); mudc.data_type = 'RGBA'
    mudc.inputs['A'].default_value = mud
    mudc.inputs['B'].default_value = srgb('#4a3b2c')
    ln.new(mudn.outputs['Fac'], mudc.inputs['Factor'])
    ln.new(mudc.outputs['Result'], col.inputs['B'])
    ln.new(fac, col.inputs['Factor'])
    out_col = col.outputs['Result']
    rough = nt.new('ShaderNodeMapRange')
    rough.inputs['To Min'].default_value = base_rough; rough.inputs['To Max'].default_value = 0.85
    ln.new(fac, rough.inputs['Value'])
    if scratch:
        sc = nt.new('ShaderNodeTexNoise'); sc.inputs['Scale'].default_value = 60
        sc.inputs['Detail'].default_value = 2
        mp = nt.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 18)
        ln.new(tc.outputs[coord], mp.inputs['Vector']); ln.new(mp.outputs[0], sc.inputs['Vector'])
        sr = nt.new('ShaderNodeValToRGB')
        sr.color_ramp.elements[0].position = 0.72; sr.color_ramp.elements[1].position = 0.78
        ln.new(sc.outputs['Fac'], sr.inputs['Fac'])
        c2 = nt.new('ShaderNodeMix'); c2.data_type = 'RGBA'
        ln.new(out_col, c2.inputs['A']); c2.inputs['B'].default_value = srgb('#6e6a62')
        f2 = nt.new('ShaderNodeMath'); f2.operation = 'MULTIPLY'; f2.inputs[1].default_value = 0.55
        ln.new(sr.outputs['Color'], f2.inputs[0])
        ln.new(f2.outputs[0], c2.inputs['Factor'])
        out_col = c2.outputs['Result']
    ln.new(out_col, b.inputs['Base Color'])
    ln.new(rough.outputs[0], b.inputs['Roughness'])
    bump = nt.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25
    ln.new(fac, bump.inputs['Height'])
    ln.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def glass_mat(name='glass', tint=(0.85, 0.9, 0.88, 1)):
    m = new_mat(name)
    nt, ln = nodes(m)
    for n in list(nt):
        if n.type != 'OUTPUT_MATERIAL':
            nt.remove(n)
    out = nt.get('Material Output')
    tr = nt.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = tint
    gl = nt.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.02
    fr = nt.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
    mx = nt.new('ShaderNodeMixShader')
    mul = nt.new('ShaderNodeMath'); mul.operation = 'MULTIPLY_ADD'
    ln.new(fr.outputs[0], mul.inputs[0]); mul.inputs[1].default_value = 1.0; mul.inputs[2].default_value = 0.03
    ln.new(mul.outputs[0], mx.inputs[0])
    ln.new(tr.outputs[0], mx.inputs[1]); ln.new(gl.outputs[0], mx.inputs[2])
    # dirt film
    lp = nt.new('ShaderNodeLightPath')
    tr2 = nt.new('ShaderNodeBsdfTransparent')
    mx2 = nt.new('ShaderNodeMixShader')
    ln.new(lp.outputs['Is Shadow Ray'], mx2.inputs[0])
    ln.new(mx.outputs[0], mx2.inputs[1]); ln.new(tr2.outputs[0], mx2.inputs[2])
    ln.new(mx2.outputs[0], out.inputs['Surface'])
    return m


def emission_image(name, path, strength=1.5):
    m = new_mat(name)
    nt, ln = nodes(m)
    b = nt.get('Principled BSDF')
    tex = nt.new('ShaderNodeTexImage'); tex.name = 'IMG'
    tex.image = D.images.load(path)
    b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    b.inputs['Roughness'].default_value = 0.08
    b.inputs['Coat Weight'].default_value = 1.0
    ln.new(tex.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = strength
    return m


def apply_scale_rot(ob):
    ob.data.transform(Matrix.LocRotScale(None, ob.rotation_euler, ob.scale))
    ob.rotation_euler = (0, 0, 0)
    ob.scale = (1, 1, 1)
