"""Shared helpers: materials, mesh primitives, collections."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix

_MATS = {}


def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def link(obj, c=None):
    for uc in list(obj.users_collection):
        uc.objects.unlink(obj)
    (c or bpy.context.scene.collection).objects.link(obj)
    return obj


def _bsdf(m):
    return m.node_tree.nodes.get("Principled BSDF")


def mat(name, color, rough=0.5, metal=0.0, emit=None, emit_strength=1.0,
        alpha=1.0, spec=0.5, coat=0.0):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*color[:3], 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    try:
        b.inputs["Specular IOR Level"].default_value = spec
    except KeyError:
        pass
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit[:3], 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    m.diffuse_color = (*color[:3], 1)
    _MATS[name] = m
    return m


def noise_mat(name, c1, c2, scale=5.0, rough=0.7, detail=4.0, metal=0.0,
              vcol=False, bump=0.0, c3=None, scale2=None):
    """Two-tone procedural material (noise -> color ramp)."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = _bsdf(m)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*c1[:3], 1)
    ramp.color_ramp.elements[1].color = (*c2[:3], 1)
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.65
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    out = ramp.outputs["Color"]
    if vcol:
        ca = nt.nodes.new("ShaderNodeVertexColor")
        ca.layer_name = "Col"
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(ca.outputs["Color"], mix.inputs["A"])
        nt.links.new(out, mix.inputs["B"])
        out = mix.outputs["Result"]
    nt.links.new(out, b.inputs["Base Color"])
    if bump > 0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        nz2 = nt.nodes.new("ShaderNodeTexNoise")
        nz2.inputs["Scale"].default_value = scale2 or scale * 8
        nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
        nt.links.new(nz2.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*c1[:3], 1)
    _MATS[name] = m
    return m


def stripe_mat(name, c1, c2, freq=2.0, axis="X", rough=0.5):
    """Hazard stripes (diagonal) in object space."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = _bsdf(m)
    b.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    if axis == "Z":            # horizontal bands (planks / shingles)
        nt.links.new(sep.outputs[2], add.inputs[0])
        add.inputs[1].default_value = 0.0
    else:
        nt.links.new(sep.outputs[0 if axis == "X" else 1], add.inputs[0])
        nt.links.new(sep.outputs[2], add.inputs[1])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = freq
    nt.links.new(add.outputs[0], mul.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
    nt.links.new(mul.outputs[0], fr.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.5
    nt.links.new(fr.outputs[0], gt.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*c1[:3], 1)
    mix.inputs["B"].default_value = (*c2[:3], 1)
    nt.links.new(gt.outputs[0], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    m.diffuse_color = (*c1[:3], 1)
    _MATS[name] = m
    return m


def mesh_obj(name, verts, faces, material=None, c=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    ob = bpy.data.objects.new(name, me)
    (c or bpy.context.scene.collection).objects.link(ob)
    if material:
        me.materials.append(material)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return ob


def bm_obj(name, bm, material=None, c=None, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    (c or bpy.context.scene.collection).objects.link(ob)
    if material:
        me.materials.append(material)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return ob


def box(name, size, loc=(0, 0, 0), material=None, c=None, parent=None,
        bevel=0.0, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    ob = bm_obj(name, bm, material, c)
    ob.location = loc
    ob.rotation_euler = rot
    if bevel > 0:
        md = ob.modifiers.new("bev", "BEVEL")
        md.width = bevel
        md.segments = 2
        md.limit_method = "ANGLE"
        for p in ob.data.polygons:
            p.use_smooth = True
        md.harden_normals = False
    if parent:
        ob.parent = parent
    return ob


def cyl(name, r, depth, loc=(0, 0, 0), rot=(0, 0, 0), material=None, c=None,
        parent=None, verts=24, r2=None, smooth=True, caps=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=verts,
                          radius1=r, radius2=r if r2 is None else r2,
                          depth=depth)
    ob = bm_obj(name, bm, material, c, smooth=smooth)
    if smooth:
        _autosmooth(ob)
    ob.location = loc
    ob.rotation_euler = rot
    if parent:
        ob.parent = parent
    return ob


def sphere(name, r, loc=(0, 0, 0), material=None, c=None, parent=None,
           seg=24, rings=12, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    ob = bm_obj(name, bm, material, c, smooth=True)
    ob.location = loc
    ob.scale = scale
    if parent:
        ob.parent = parent
    return ob


def torus(name, R, r, loc=(0, 0, 0), rot=(0, 0, 0), material=None, c=None,
          parent=None, seg=32, mseg=12):
    verts, faces = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(mseg):
            b = 2 * math.pi * j / mseg
            x = (R + r * math.cos(b)) * math.cos(a)
            y = (R + r * math.cos(b)) * math.sin(a)
            z = r * math.sin(b)
            verts.append((x, y, z))
    for i in range(seg):
        for j in range(mseg):
            a = i * mseg + j
            b = ((i + 1) % seg) * mseg + j
            cc = ((i + 1) % seg) * mseg + (j + 1) % mseg
            d = i * mseg + (j + 1) % mseg
            faces.append((a, b, cc, d))
    ob = mesh_obj(name, verts, faces, material, c, smooth=True)
    ob.location = loc
    ob.rotation_euler = rot
    if parent:
        ob.parent = parent
    return ob


def _autosmooth(ob):
    try:
        with bpy.context.temp_override(object=ob, active_object=ob,
                                       selected_objects=[ob],
                                       selected_editable_objects=[ob]):
            bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
    except Exception:
        pass


def empty(name, loc=(0, 0, 0), parent=None, c=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    (c or bpy.context.scene.collection).objects.link(e)
    e.location = loc
    e.rotation_euler = rot
    if parent:
        e.parent = parent
    return e


def text_obj(name, body, size, loc, rot, material, c=None, parent=None,
             font_path=None, align="CENTER", extrude=0.0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.extrude = extrude
    if font_path:
        try:
            cu.font = bpy.data.fonts.load(font_path, check_existing=True)
        except Exception:
            pass
    ob = bpy.data.objects.new(name, cu)
    (c or bpy.context.scene.collection).objects.link(ob)
    ob.data.materials.append(material)
    ob.location = loc
    ob.rotation_euler = rot
    if parent:
        ob.parent = parent
    return ob


def join(objs, name):
    """Join meshes (applies modifiers by converting)."""
    objs = [o for o in objs if o.type == "MESH"]
    if not objs:
        return None
    ctx = {"active_object": objs[0], "object": objs[0],
           "selected_objects": objs, "selected_editable_objects": objs}
    with bpy.context.temp_override(**ctx):
        bpy.ops.object.join()
    objs[0].name = name
    return objs[0]


FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
