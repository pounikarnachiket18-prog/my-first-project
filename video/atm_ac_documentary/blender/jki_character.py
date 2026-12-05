"""JUST KNOW IT - main comedy character "Jugnu Bhaiya".

Original stylised Indian character: oversized expressive head, big eyes,
curled handlebar moustache, tall glossy quiff with one springy curl,
pot belly, bright check shirt, teal trousers, white sneakers.

Rig: an Armature ("<name> rig") with deform-free bone parenting for body
parts, plus animatable face controls (brows, upper lids, irises, mouth,
moustache, cheeks) and per-finger curl pivots, so the same character can
be posed in every scene:  pose(), face(), hand(), walk().
"""
import bpy, bmesh, math
from mathutils import Vector
from jki_assets import mat, ORANGE, RED, YELLOW

# ------------------------------------------------------------- materials
def _materials():
    if 'J skin' in bpy.data.materials:
        g = bpy.data.materials.get
        return {k: g('J ' + k) for k in ('skin', 'skin dark', 'hair', 'sclera', 'iris', 'pupil', 'shine',
                                          'shirt', 'trousers', 'sneaker', 'sole', 'belt', 'watch', 'button',
                                          'mouth', 'teeth', 'pen', 'tongue')}
    M = {}
    s = mat('J skin', (0.40, 0.19, 0.10), rough=0.42)
    p = s.node_tree.nodes['Principled BSDF']
    p.inputs['Subsurface Weight'].default_value = 0.35
    p.inputs['Subsurface Radius'].default_value = (0.9, 0.4, 0.22)
    p.inputs['Subsurface Scale'].default_value = 0.03
    p.inputs['Coat Weight'].default_value = 0.08
    M['skin'] = s
    M['skin dark'] = mat('J skin dark', (0.26, 0.10, 0.05), rough=0.45)
    h = mat('J hair', (0.010, 0.007, 0.006), rough=0.28, coat=0.5)       # oiled, glossy
    nt = h.node_tree; hp = nt.nodes['Principled BSDF']
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 40; wv.inputs['Distortion'].default_value = 6
    bmp = nt.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.25
    nt.links.new(wv.outputs['Fac'], bmp.inputs['Height']); nt.links.new(bmp.outputs['Normal'], hp.inputs['Normal'])
    M['hair'] = h
    M['sclera'] = mat('J sclera', (0.92, 0.90, 0.86), rough=0.25, coat=1.0)
    ir = mat('J iris', (0.13, 0.05, 0.015), rough=0.2, coat=1.0)
    nt = ir.node_tree; ip = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.04, 0.012, 0.004, 1); ramp.color_ramp.elements[1].color = (0.32, 0.14, 0.03, 1)
    mix = nt.nodes.new('ShaderNodeMath'); mix.operation = 'ADD'
    nt.links.new(tc.outputs['Object'], gr.inputs[0]); nt.links.new(gr.outputs[0], mix.inputs[0])
    nt.links.new(tc.outputs['Object'], nz.inputs[0]); nt.links.new(nz.outputs[0], mix.inputs[1])
    nt.links.new(mix.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], ip.inputs['Base Color'])
    M['iris'] = ir
    M['pupil'] = mat('J pupil', (0.002, 0.002, 0.002), rough=0.1, coat=1.0)
    M['shine'] = mat('J eye shine', (1, 1, 1), emit=12.0)
    # bright madras-style check: sunflower base, orange + red bands
    sh = mat('J shirt', YELLOW, rough=0.78)
    nt = sh.node_tree; spn = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    uvm = nt.nodes.new('ShaderNodeMapping'); uvm.inputs['Scale'].default_value = (3.0, 1.0, 1.0)
    nt.links.new(tc.outputs['UV'], uvm.inputs['Vector'])
    def bands(axis, scale):
        w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = axis
        w.wave_profile = 'SIN'; w.inputs['Scale'].default_value = scale
        r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'
        r.color_ramp.elements[0].color = (0, 0, 0, 1); r.color_ramp.elements[1].position = 0.88
        nt.links.new(uvm.outputs['Vector'], w.inputs['Vector']); nt.links.new(w.outputs['Fac'], r.inputs[0])
        return r
    bx = bands('X', 4); bz = bands('Y', 4)
    bx2 = bands('X', 12); bz2 = bands('Y', 12)
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs['A'].default_value = (*YELLOW, 1); mx.inputs['B'].default_value = (*ORANGE, 1)
    a1 = nt.nodes.new('ShaderNodeMath'); a1.operation = 'MAXIMUM'
    nt.links.new(bx.outputs[0], a1.inputs[0]); nt.links.new(bz.outputs[0], a1.inputs[1])
    nt.links.new(a1.outputs[0], mx.inputs['Factor'])
    mx2 = nt.nodes.new('ShaderNodeMix'); mx2.data_type = 'RGBA'
    mx2.inputs['B'].default_value = (*RED, 1)
    a2 = nt.nodes.new('ShaderNodeMath'); a2.operation = 'MULTIPLY'
    nt.links.new(bx2.outputs[0], a2.inputs[0]); nt.links.new(bz2.outputs[0], a2.inputs[1])
    nt.links.new(mx.outputs['Result'], mx2.inputs['A']); nt.links.new(a2.outputs[0], mx2.inputs['Factor'])
    nt.links.new(mx2.outputs['Result'], spn.inputs['Base Color'])
    br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 500
    bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.12
    nt.links.new(br.outputs['Fac'], bm.inputs['Height']); nt.links.new(bm.outputs['Normal'], spn.inputs['Normal'])
    spn.inputs['Sheen Weight'].default_value = 0.4
    M['shirt'] = sh
    tr = mat('J trousers', (0.010, 0.22, 0.30), rough=0.82)
    tr.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = 0.3
    M['trousers'] = tr
    M['sneaker'] = mat('J sneaker', (0.85, 0.86, 0.88), rough=0.5)
    M['sole'] = mat('J sole', ORANGE, rough=0.55)
    M['belt'] = mat('J belt', (0.09, 0.03, 0.012), rough=0.35, coat=0.5)
    M['watch'] = mat('J watch gold', (1.0, 0.66, 0.25), metal=1.0, rough=0.15)
    M['button'] = mat('J button', (0.9, 0.9, 0.85), rough=0.2, coat=1)
    M['mouth'] = mat('J mouth', (0.12, 0.012, 0.012), rough=0.6)
    M['teeth'] = mat('J teeth', (0.85, 0.83, 0.75), rough=0.25, coat=0.5)
    M['tongue'] = mat('J tongue', (0.5, 0.06, 0.06), rough=0.4)
    M['pen'] = mat('J pen', (0.0, 0.12, 0.6), rough=0.2, coat=1)
    return M


# ------------------------------------------------------------- helpers
def _obj(kind, name, at, scale, m, rot=(0, 0, 0), sub=0, seg=40):
    if kind == 'sphere':
        bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1, location=at, rotation=rot)
    elif kind == 'cyl':
        bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=1, depth=1, location=at, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cube_add(size=1, location=at, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale
    if sub:
        d = o.modifiers.new('Sub', 'SUBSURF'); d.levels = sub; d.render_levels = sub
    if m:
        o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def _capsule(name, a, b, r0, r1, m, seg=24):
    """Tapered capsule between points a and b (a limb segment)."""
    a, b = Vector(a), Vector(b)
    v = b - a; L = v.length
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=1, depth=1)
    o = bpy.context.object; o.name = name
    bm_ = bmesh.new(); bm_.from_mesh(o.data)
    for vert in bm_.verts:
        t = vert.co.z + 0.5
        r = r0 + (r1 - r0) * t
        vert.co.x *= r; vert.co.y *= r; vert.co.z = t * L
    bm_.to_mesh(o.data); bm_.free()
    # round the ends with spheres joined in
    for p_, r in ((Vector((0, 0, 0)), r0), (Vector((0, 0, L)), r1)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=p_)
        s = bpy.context.object
        s.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.join()
    o.data.materials.clear(); o.data.materials.append(m)
    q = Vector((0, 0, 1)).rotation_difference(v.normalized())
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q; o.location = a
    o.rotation_mode = 'XYZ'
    bpy.ops.object.shade_smooth()
    return o


def _curve(name, pts, radii, bevel, m, closed=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = bevel; cu.bevel_resolution = 6; cu.resolution_u = 24
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, co, r in zip(sp.bezier_points, pts, radii):
        bp.co = co; bp.radius = r; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    sp.use_cyclic_u = closed
    ob = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(m)
    return ob


def reparent(o, parent):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy(); o.parent = parent; o.matrix_world = mw


# ------------------------------------------------------------- build
BONES = {
    #  name        head                 tail                parent
    'root':      ((0, 0, 0),          (0, 0, 0.12),       None),
    'pelvis':    ((0, 0, 0.84),       (0, 0, 0.98),       'root'),
    'spine':     ((0, 0, 0.98),       (0, 0, 1.24),       'pelvis'),
    'neck':      ((0, 0.01, 1.24),    (0, 0.01, 1.31),    'spine'),
    'head':      ((0, 0.01, 1.31),    (0, 0.01, 1.72),    'neck'),
}
for s, t in ((1, 'L'), (-1, 'R')):
    BONES.update({
        f'upperarm.{t}': ((s * 0.215, 0.0, 1.21), (s * 0.235, 0.0, 0.98), 'spine'),
        f'forearm.{t}':  ((s * 0.235, 0.0, 0.98), (s * 0.245, -0.01, 0.77), f'upperarm.{t}'),
        f'hand.{t}':     ((s * 0.245, -0.01, 0.77), (s * 0.25, -0.01, 0.65), f'forearm.{t}'),
        f'thigh.{t}':    ((s * 0.095, 0.0, 0.84), (s * 0.095, -0.005, 0.46), 'pelvis'),
        f'shin.{t}':     ((s * 0.095, -0.005, 0.46), (s * 0.095, 0.01, 0.09), f'thigh.{t}'),
        f'foot.{t}':     ((s * 0.095, 0.01, 0.09), (s * 0.095, -0.12, 0.03), f'shin.{t}'),
    })


def build_character(name='Jugnu', loc=(0, 0, 0), rot_z=0.0):
    """Build the full character at the origin, then move the rig root.
    Returns a handle dict: rig, face controls and finger pivots."""
    M = _materials()
    coll = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(coll)

    arm_data = bpy.data.armatures.new(name + ' rig')
    rig = bpy.data.objects.new(name + ' rig', arm_data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for bn, (h, t, par) in BONES.items():
        b = arm_data.edit_bones.new(bn); b.head = h; b.tail = t; b.roll = 0
        if par:
            b.parent = eb[par]; b.use_connect = False
        eb[bn] = b
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.show_in_front = True
    for pb in rig.pose.bones:
        pb.rotation_mode = 'XYZ'
    bpy.context.view_layer.update()

    parts = []
    def bind(o, bone):
        bpy.context.view_layer.update()
        mw = o.matrix_world.copy()
        o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = bone
        bpy.context.view_layer.update()
        o.matrix_world = mw
        parts.append(o)
        return o

    H = Vector((0, 0.01, 1.50))     # head centre
    # ---- head (oversized: ~0.40 m tall on a 1.62 m body)
    bind(_obj('sphere', 'J skull', H, (0.170, 0.160, 0.190), M['skin']), 'head')
    bind(_obj('sphere', 'J cheeks', H + Vector((0, -0.035, -0.085)), (0.150, 0.130, 0.105), M['skin']), 'head')
    bind(_obj('sphere', 'J chin', H + Vector((0, -0.075, -0.155)), (0.075, 0.06, 0.05), M['skin']), 'head')
    bind(_obj('sphere', 'J nose', H + Vector((0, -0.175, -0.035)), (0.042, 0.040, 0.044), M['skin']), 'head')
    bind(_obj('sphere', 'J nose tip', H + Vector((0, -0.195, -0.05)), (0.03, 0.028, 0.028), M['skin']), 'head')
    for s in (-1, 1):
        bind(_obj('sphere', 'J nostril', H + Vector((s * 0.022, -0.188, -0.072)), (0.014, 0.012, 0.008), M['skin dark']), 'head')
        bind(_obj('sphere', 'J ear', H + Vector((s * 0.168, 0.02, -0.005)), (0.022, 0.035, 0.055), M['skin']), 'head')
        bind(_obj('sphere', 'J ear inner', H + Vector((s * 0.178, 0.012, -0.005)), (0.01, 0.022, 0.035), M['skin dark']), 'head')
    face = {}
    froot = bpy.data.objects.new(name + ' face root', None); coll.objects.link(froot); froot.location = H
    bind(froot, 'head')
    def fbind(o):
        reparent(o, froot); parts.append(o); return o
    # ---- eyes (big) with lids, brows
    for s, t in ((1, 'L'), (-1, 'R')):
        ec = H + Vector((s * 0.062, -0.120, 0.035))
        bind(_obj('sphere', f'J sclera.{t}', ec, (0.050, 0.046, 0.054), M['sclera']), 'head')
        # iris group: origin at eye centre so rotating it = looking around
        iris = _obj('sphere', f'J iris.{t}', ec + Vector((0, -0.043, 0)), (0.030, 0.012, 0.032), M['iris'])
        pup = _obj('sphere', f'J pupil.{t}', ec + Vector((0, -0.054, 0)), (0.015, 0.004, 0.016), M['pupil'])
        shn = _obj('sphere', f'J shine.{t}', ec + Vector((s * -0.010, -0.057, 0.013)), (0.005, 0.002, 0.005), M['shine'])
        look = bpy.data.objects.new(f'J look.{t}', None); coll.objects.link(look); look.location = ec
        look.empty_display_size = 0.03
        fbind(look)
        for o in (iris, pup, shn):
            reparent(o, look); parts.append(o)
        # upper lid: half-shell hinged at eye centre; rot X 0 = open, ~-75 = closed
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=1, location=ec)
        lid = bpy.context.object; lid.name = f'J lid.{t}'
        bm_ = bmesh.new(); bm_.from_mesh(lid.data)
        bmesh.ops.delete(bm_, geom=[v for v in bm_.verts if v.co.z < -0.05], context='VERTS')
        bm_.to_mesh(lid.data); bm_.free()
        lid.scale = (0.056, 0.052, 0.060); lid.rotation_euler = (math.radians(-30), 0, 0)
        so = lid.modifiers.new('Solid', 'SOLIDIFY'); so.thickness = 0.1
        lid.data.materials.append(M['skin']); bpy.ops.object.shade_smooth()
        fbind(lid)
        # brow: thick arched curve, origin at its middle
        bc = ec + Vector((0, -0.040, 0.070))
        brow = _curve(f'J brow.{t}', [bc + Vector((-s * 0.045, 0.012, -0.014)), bc, bc + Vector((s * 0.05, 0.02, -0.010))],
                      [0.75, 1.0, 0.55], 0.021, M['hair'])
        brow.data.splines[0].bezier_points[1].co = (0, 0, 0)
        brow.data.splines[0].bezier_points[0].co = (-s * 0.045, 0.012, -0.014)
        brow.data.splines[0].bezier_points[2].co = (s * 0.05, 0.02, -0.010)
        brow.location = bc
        fbind(brow)
        face[f'lid.{t}'] = lid; face[f'brow.{t}'] = brow; face[f'look.{t}'] = look
        face[f'lid_rest.{t}'] = lid.rotation_euler.copy(); face[f'brow_rest.{t}'] = brow.location.copy()
    # ---- mouth: dark oval under the moustache that can open; lower lip; teeth
    mc = H + Vector((0, -0.150, -0.118))
    mouth = _obj('sphere', 'J mouth', mc, (0.052, 0.03, 0.016), M['mouth'])
    fbind(mouth)
    teeth = _obj('sphere', 'J teeth', mc + Vector((0, -0.006, 0.006)), (0.040, 0.026, 0.008), M['teeth'])
    reparent(teeth, mouth); parts.append(teeth)
    lip = _obj('sphere', 'J lower lip', mc + Vector((0, -0.012, -0.016)), (0.046, 0.022, 0.012), M['skin dark'])
    fbind(lip)
    face['mouth'] = mouth; face['lip'] = lip; face['lip_rest'] = lip.location.copy()
    # ---- signature moustache: thick handlebar with curled-up tips
    mo = H + Vector((0, -0.19, -0.088))
    pts, rad = [], []
    for s in (-1, 1):
        side = [Vector((s * 0.150, 0.045, 0.060)), Vector((s * 0.165, 0.030, 0.020)), Vector((s * 0.130, 0.012, -0.010)),
                Vector((s * 0.070, -0.005, -0.012)), Vector((s * 0.018, -0.012, 0.0))]
        r = [0.42, 0.55, 0.78, 1.0, 0.95]
        if s == -1:
            pts += side; rad += r
        else:
            pts += list(reversed(side)); rad += list(reversed(r))
    mous = _curve('J moustache', [Vector((0, 0, 0)) + p for p in pts], rad, 0.024, M['hair'])
    mous.location = mo
    # flatten so it reads as a moustache, not a tube
    mous.scale = (1.0, 0.75, 0.85)
    fbind(mous)
    # curls at the tips (small spirals)
    for s in (-1, 1):
        cp = []
        for k in range(9):
            a = k / 8 * math.tau * 0.9
            r = 0.02 * (1 - k / 9.5)
            cp.append(Vector((s * (0.150 - r * math.cos(a)), 0.045, 0.06 + r * math.sin(a))))
        c = _curve(f'J moustache curl', cp, [0.42 - 0.035 * k for k in range(9)], 0.024, M['hair'])
        c.location = mo; c.scale = (1.0, 0.75, 0.85)
        reparent(c, mous); parts.append(c)
    face['moustache'] = mous; face['moustache_rest'] = (mous.location.copy(), mous.rotation_euler.copy())
    # ---- hair: glossy side-parted cap + tall swept quiff + one springy curl
    bind(_obj('sphere', 'J hair cap', H + Vector((0, 0.05, 0.115)), (0.177, 0.168, 0.125), M['hair'], rot=(math.radians(24), 0, 0)), 'head')
    bind(_obj('sphere', 'J hair back', H + Vector((0, 0.06, 0.0)), (0.172, 0.13, 0.17), M['hair']), 'head')
    q = _obj('sphere', 'J quiff', H + Vector((0.025, -0.075, 0.175)), (0.15, 0.10, 0.07), M['hair'], rot=(math.radians(-32), math.radians(8), 0))
    bind(q, 'head')
    q2 = _obj('sphere', 'J quiff wave', H + Vector((0.05, -0.12, 0.205)), (0.10, 0.06, 0.045), M['hair'], rot=(math.radians(-45), math.radians(14), 0))
    bind(q2, 'head')
    for s in (-1, 1):
        bind(_obj('sphere', 'J sideburn', H + Vector((s * 0.158, -0.01, -0.03)), (0.02, 0.04, 0.07), M['hair']), 'head')
    cc = H + Vector((-0.035, -0.165, 0.135))
    cp = [cc + Vector((0.0, 0.02, 0.05))]
    for k in range(9):
        a = math.pi / 2 + k * 0.85; r = 0.024 * (1 - k / 11)
        cp.append(cc + Vector((r * math.cos(a), -0.004 * k / 9, r * math.sin(a))))
    curl = _curve('J forehead curl', cp, [1.0] + [0.95 - 0.07 * k for k in range(9)], 0.011, M['hair'])
    bind(curl, 'head')
    face['curl'] = curl
    # ---- neck + torso with pot belly, collar, buttons, pocket, pen
    bind(_capsule('J neck', (0, 0.01, 1.22), (0, 0.01, 1.33), 0.062, 0.058, M['skin']), 'neck')
    bind(_obj('sphere', 'J chest', (0, 0.0, 1.10), (0.205, 0.150, 0.165), M['shirt']), 'spine')
    bind(_obj('sphere', 'J shoulders', (0, 0.01, 1.185), (0.225, 0.13, 0.065), M['shirt']), 'spine')
    bind(_obj('sphere', 'J belly', (0, -0.05, 0.96), (0.205, 0.180, 0.155), M['shirt']), 'pelvis')
    for s in (-1, 1):
        cl = _obj('cube', 'J collar', (s * 0.045, -0.075, 1.225), (0.07, 0.012, 0.05), M['shirt'],
                  rot=(math.radians(-25), math.radians(s * 35), math.radians(s * -15)), sub=2)
        bind(cl, 'spine')
    for k in range(5):
        z = 1.17 - k * 0.07
        y = -0.152 if z > 1.02 else -0.232 + (1.02 - z) * 0.0
        if z <= 1.02:
            y = -(0.05 + 0.18 * math.sqrt(max(0, 1 - ((z - 0.96) / 0.155) ** 2))) - 0.004
        else:
            y = -(0.15 * math.sqrt(max(0, 1 - ((z - 1.10) / 0.165) ** 2))) - 0.006
        b = _obj('cyl', 'J button', (0, y, z), (0.009, 0.009, 0.004), M['button'], rot=(math.radians(90), 0, 0), seg=16)
        bind(b, 'spine' if z > 1.0 else 'pelvis')
    bind(_obj('cube', 'J pocket', (0.10, -0.15, 1.13), (0.07, 0.01, 0.075), M['shirt'], rot=(math.radians(-12), 0, 0), sub=1), 'spine')
    bind(_obj('cyl', 'J pen', (0.08, -0.152, 1.175), (0.007, 0.007, 0.06), M['pen'], seg=12), 'spine')
    bind(_obj('cyl', 'J pen clip', (0.08, -0.162, 1.19), (0.002, 0.002, 0.03), M['watch'], seg=8), 'spine')
    # ---- trousers + belt
    bind(_obj('sphere', 'J hips', (0, 0.0, 0.84), (0.19, 0.15, 0.10), M['trousers']), 'pelvis')
    bind(_obj('cyl', 'J belt', (0, -0.015, 0.875), (0.19, 0.165, 0.025), M['belt']), 'pelvis')
    bind(_obj('cube', 'J buckle', (0, -0.183, 0.875), (0.04, 0.008, 0.03), M['watch'], sub=1), 'pelvis')
    fingers = {}
    for s, t in ((1, 'L'), (-1, 'R')):
        sh = Vector((s * 0.215, 0.0, 1.21)); el = Vector((s * 0.235, 0.0, 0.98)); wr = Vector((s * 0.245, -0.01, 0.77))
        bind(_obj('sphere', f'J sleeve.{t}', sh + Vector((s * 0.01, 0, -0.06)), (0.075, 0.075, 0.105), M['shirt']), f'upperarm.{t}')
        bind(_capsule(f'J upperarm.{t}', sh, el, 0.050, 0.044, M['skin']), f'upperarm.{t}')
        bind(_capsule(f'J forearm.{t}', el, wr, 0.043, 0.036, M['skin']), f'forearm.{t}')
        # slightly oversized hand: palm + 4 fingers + thumb, each finger hinged at its knuckle
        bind(_obj('cube', f'J palm.{t}', wr + Vector((0, 0, -0.05)), (0.030, 0.085, 0.085), M['skin'], sub=2), f'hand.{t}')
        fl = []
        hroot = bpy.data.objects.new(f'{name} hand root.{t}', None); coll.objects.link(hroot); hroot.location = wr
        bind(hroot, f'hand.{t}')
        for k in range(4):
            kn = wr + Vector((0, -0.032 + k * 0.021, -0.092))
            f_ = _capsule(f'J finger{k}.{t}', kn, kn + Vector((0, 0, -0.058 + abs(k - 1.3) * 0.006)), 0.0115, 0.0095, M['skin'], seg=12)
            piv = bpy.data.objects.new(f'J knuckle{k}.{t}', None); coll.objects.link(piv); piv.location = kn
            piv.empty_display_size = 0.01
            reparent(piv, hroot); parts.append(piv)
            reparent(f_, piv); parts.append(f_)
            fl.append(piv)
        tb = wr + Vector((s * -0.0, -0.045, -0.035))
        th = _capsule(f'J thumb.{t}', tb, tb + Vector((s * 0.01, -0.03, -0.04)), 0.013, 0.011, M['skin'], seg=12)
        tp = bpy.data.objects.new(f'J thumbpiv.{t}', None); coll.objects.link(tp); tp.location = tb
        reparent(tp, hroot); parts.append(tp)
        reparent(th, tp); parts.append(th)
        fingers[t] = (fl, tp)
        if t == 'L':
            bind(_obj('cyl', 'J watch', wr + Vector((0, 0, 0.035)), (0.042, 0.042, 0.018), M['watch']), f'forearm.{t}')
            bind(_obj('cyl', 'J watch face', wr + Vector((s * 0.041, 0, 0.035)), (0.022, 0.022, 0.004), M['button'], rot=(0, math.radians(90), 0)), f'forearm.{t}')
        # legs
        hp = Vector((s * 0.095, 0.0, 0.84)); kn = Vector((s * 0.095, -0.005, 0.46)); an = Vector((s * 0.095, 0.01, 0.09))
        bind(_capsule(f'J thigh.{t}', hp, kn, 0.088, 0.066, M['trousers']), f'thigh.{t}')
        bind(_capsule(f'J shin.{t}', kn, an + Vector((0, 0, 0.03)), 0.064, 0.060, M['trousers']), f'shin.{t}')
        # chunky white sneaker with orange sole
        bind(_obj('cube', f'J shoe.{t}', an + Vector((0, -0.05, -0.035)), (0.115, 0.27, 0.085), M['sneaker'], sub=2), f'foot.{t}')
        bind(_obj('cube', f'J sole.{t}', an + Vector((0, -0.05, -0.078)), (0.122, 0.28, 0.03), M['sole'], sub=2), f'foot.{t}')
        bind(_obj('cube', f'J lace.{t}', an + Vector((0, -0.10, -0.0)), (0.05, 0.08, 0.015), M['button'], rot=(math.radians(-25), 0, 0), sub=1), f'foot.{t}')

    for o in parts:
        for c in o.users_collection:
            c.objects.unlink(o)
        coll.objects.link(o)
    rig.location = loc; rig.rotation_euler = (0, 0, rot_z)
    rig.hide_render = True
    return {'rig': rig, 'face': face, 'fingers': fingers, 'name': name, 'coll': coll}


# ------------------------------------------------------------- posing API
def pose(ch, frame=None, **bones):
    """pose(ch, 10, **{'upperarm.L': (x, y, z)}) - degrees, bone-local.
    Limbs: +x swings forward, +z raises outward (both sides). Spine/neck/
    head: +x bends forward (nod), z turns."""
    rig = ch['rig']
    for bn, deg in bones.items():
        pb = rig.pose.bones[bn]
        x, y, z = deg
        if bn.split('.')[0] in ('upperarm', 'forearm', 'hand', 'thigh', 'shin', 'foot'):
            x = -x
            if bn.endswith('.L'):
                z, y = -z, -y   # mirrored: +z raises outward, +y twists, on both sides
        pb.rotation_euler = (math.radians(x), math.radians(y), math.radians(z))
        if frame is not None:
            pb.keyframe_insert('rotation_euler', frame=frame)


def reset_pose(ch, frame=None):
    pose(ch, frame, **{b: (0, 0, 0) for b in BONES if b != 'root'})


def face(ch, frame=None, brows=0.0, brow_tilt=0.0, lids=0.0, mouth=0.0, smile=0.0,
         look=(0, 0), moustache=0.0, asym=0.0):
    """brows: -1 frown .. +1 raised; lids: 0 open .. 1 closed (-0.4 = wide);
    mouth: 0 shut .. 1 wide 'O'; smile: lip curve; look: (yaw, pitch) deg;
    moustache: twitch lift; asym: one-brow-up (skeptical)."""
    F = ch['face']
    for s, t in ((1, 'L'), (-1, 'R')):
        b = F[f'brow.{t}']; r = F[f'brow_rest.{t}']
        lift = brows + (asym if t == 'L' else -asym * 0.3)
        b.location = (r.x, r.y, r.z + 0.03 * lift)
        b.rotation_euler = (0, s * math.radians(-14 * brow_tilt - 6 * min(0, lift)), 0)
        l = F[f'lid.{t}']; lr = F[f'lid_rest.{t}']
        # + closes the lid down over the eye, - opens it wide
        l.rotation_euler = (lr.x + math.radians(80 * lids if lids > 0 else 35 * lids), 0, 0)
        lk = F[f'look.{t}']; lk.rotation_euler = (math.radians(look[1]), 0, math.radians(look[0]))
        if frame is not None:
            for o, p in ((b, 'location'), (b, 'rotation_euler'), (l, 'rotation_euler'), (lk, 'rotation_euler')):
                o.keyframe_insert(p, frame=frame)
    m = F['mouth']
    m.scale = (0.052 * (1 - 0.25 * mouth + 0.15 * smile), 0.03, 0.016 + 0.05 * mouth)
    lip = F['lip']; lr = F['lip_rest']
    lip.location = (lr.x, lr.y, lr.z - 0.05 * mouth + 0.006 * smile)
    mo = F['moustache']; (ml, mr) = F['moustache_rest']
    mo.location = (ml.x, ml.y, ml.z + 0.01 * moustache + 0.006 * smile)
    mo.rotation_euler = (mr.x, mr.y, mr.z)
    if frame is not None:
        for o, p in ((m, 'scale'), (lip, 'location'), (mo, 'location')):
            o.keyframe_insert(p, frame=frame)


def hand(ch, side, frame=None, curl=0.0, point=False, thumb=0.0):
    """curl 0 flat .. 1 fist. point=True curls all but the index finger."""
    fl, tp = ch['fingers'][side]
    for k, piv in enumerate(fl):
        c = curl if not (point and k == 0) else 0.0
        if point and k > 0:
            c = 1.0
        piv.rotation_euler = (math.radians(95 * c), 0, 0)
        if frame is not None:
            piv.keyframe_insert('rotation_euler', frame=frame)
    tp.rotation_euler = (math.radians(50 * (thumb or (0.8 if point else 0))), 0, 0)
    if frame is not None:
        tp.keyframe_insert('rotation_euler', frame=frame)


def walk(ch, path, f0, f1, stride=16, bounce=0.03):
    """Walk the rig along path [(x, y, heading_deg), ...] from frame f0 to f1
    with a slightly bouncy, belly-led gait (the comedy is in the bounce)."""
    rig = ch['rig']; n = len(path) - 1
    for i, (x, y, h) in enumerate(path):
        f = f0 + (f1 - f0) * i / n
        rig.location = (x, y, 0); rig.rotation_euler = (0, 0, math.radians(h))
        rig.keyframe_insert('location', frame=f); rig.keyframe_insert('rotation_euler', frame=f)
    f = f0; k = 0
    while f < f1 - stride / 2:
        s = 1 if k % 2 == 0 else -1
        pose(ch, f, **{
            'thigh.L': (-26 * s, 0, 0), 'thigh.R': (26 * s, 0, 0),
            'shin.L': (30 if s < 0 else 6, 0, 0), 'shin.R': (30 if s > 0 else 6, 0, 0),
            'foot.L': (-10 * s, 0, 0), 'foot.R': (10 * s, 0, 0),
            'upperarm.L': (20 * s, 0, 8), 'upperarm.R': (-20 * s, 0, 8),
            'forearm.L': (25, 0, 0), 'forearm.R': (25, 0, 0),
            'spine': (4, 0, 4 * s), 'pelvis': (0, 0, -5 * s), 'head': (-2, 0, -3 * s),
        })
        pb = rig.pose.bones['root']
        pb.location = (0, 0, 0); pb.keyframe_insert('location', frame=f)
        pb.location = (0, bounce, 0); pb.keyframe_insert('location', frame=f + stride / 2)
        f += stride; k += 1
    reset_pose(ch, f1 + 6)
    rig.pose.bones['root'].location = (0, 0, 0); rig.pose.bones['root'].keyframe_insert('location', frame=f1 + 6)
