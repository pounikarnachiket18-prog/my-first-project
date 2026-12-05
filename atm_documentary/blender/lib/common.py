"""Shared helpers: scene reset, render setup, materials, primitive builders, animation."""
import math
import os
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(ROOT, "textures")

BRAND = {
    "orange": (0.947, 0.171, 0.008),   # #F97316 linear
    "red": (0.863, 0.058, 0.058),      # #EF4444 linear
    "yellow": (0.955, 0.603, 0.010),   # #FACC15 linear
    "graphite": (0.0086, 0.0097, 0.0168),  # #171923 linear
    "accent": (0.527, 0.0003, 0.0048),     # #C0010F channel logo red (linear) — the one accent colour
}


# ---------------------------------------------------------------- scene / render
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    return sc


def setup_render(sc, w=1920, h=1080, fps=30, samples=48, frame_start=1, frame_end=240,
                 dof=True, motion_blur=True):
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 5
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 16
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    sc.render.resolution_percentage = 100
    sc.render.fps = fps
    sc.frame_start = frame_start
    sc.frame_end = frame_end
    sc.render.use_motion_blur = motion_blur
    sc.render.motion_blur_shutter = 0.35
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.use_persistent_data = True
    vs = sc.view_settings
    try:
        vs.view_transform = "AgX"
        vs.look = "AgX - Medium High Contrast"
    except TypeError:
        vs.view_transform = "Filmic"
        vs.look = "Medium High Contrast"
    vs.exposure = -1.2
    sc.display_settings.display_device = "sRGB"


def world(sc, color=(0.012, 0.013, 0.018), strength=1.0):
    w = bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = strength
    return w


# ---------------------------------------------------------------- materials
def _p(mat):
    return mat.node_tree.nodes["Principled BSDF"]


def _set(bsdf, name, value):
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = value


def mat_basic(name, color, rough=0.5, metal=0.0, coat=0.0, emit=None, emit_strength=0.0,
              spec=0.5, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = _p(m)
    _set(b, "Base Color", (*color, 1))
    _set(b, "Roughness", rough)
    _set(b, "Metallic", metal)
    _set(b, "Coat Weight", coat)
    _set(b, "Coat Roughness", 0.08)
    _set(b, "Specular IOR Level", spec)
    if emit:
        _set(b, "Emission Color", (*emit, 1))
        _set(b, "Emission Strength", emit_strength)
    if alpha < 1:
        _set(b, "Alpha", alpha)
    return m


def mat_brushed(name, color=(0.55, 0.56, 0.58), rough=0.28, scale=(1, 1, 220), aniso=0.6):
    """Brushed aluminium: stretched noise drives roughness + micro bump, anisotropic."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = _p(m)
    _set(b, "Base Color", (*color, 1))
    _set(b, "Metallic", 1.0)
    _set(b, "Anisotropic", aniso)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 6.0
    nz.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = rough * 0.75
    mr.inputs["To Max"].default_value = rough * 1.35
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.04
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_painted_metal(name, color, rough=0.32, flake=0.15):
    """Powder-coated / painted metal with subtle orange-peel bump and clearcoat."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = _p(m)
    _set(b, "Base Color", (*color, 1))
    _set(b, "Metallic", 0.55)
    _set(b, "Roughness", rough)
    _set(b, "Coat Weight", 0.35)
    _set(b, "Coat Roughness", 0.12)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 900.0
    nz.inputs["Detail"].default_value = 2.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = flake
    bump.inputs["Distance"].default_value = 0.0004
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_image(name, path, emit_strength=0.0, rough=0.3, alpha=False, extension="EXTEND"):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = _p(m)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.extension = extension
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    _set(b, "Roughness", rough)
    if emit_strength:
        nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
        _set(b, "Emission Strength", emit_strength)
    if alpha:
        nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
        try:
            m.blend_method = "HASHED"
        except Exception:
            pass
    return m


def mat_emission(name, color, strength):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(_p(m))
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (*color, 1)
    em.inputs[1].default_value = strength
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m


def mat_glass(name, tint=(0.9, 0.95, 1.0), rough=0.02):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = _p(m)
    _set(b, "Base Color", (*tint, 1))
    _set(b, "Transmission Weight", 1.0)
    _set(b, "Roughness", rough)
    _set(b, "IOR", 1.5)
    return m


# ---------------------------------------------------------------- geometry helpers
def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def collection(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def box(name, size, loc, mat=None, bevel=0.004, segs=3, coll=None, rot=(0, 0, 0)):
    """Bevelled box. size = full dimensions (x,y,z)."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    link(ob, coll)
    if bevel > 0:
        md = ob.modifiers.new("bevel", "BEVEL")
        md.width = bevel
        md.segments = segs
        md.limit_method = "ANGLE"
        md.harden_normals = False
    for p in me.polygons:
        p.use_smooth = True
    if mat:
        me.materials.append(mat)
    return ob


def cylinder(name, r, depth, loc, mat=None, rot=(0, 0, 0), verts=32, coll=None, bevel=0.0):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=depth)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    link(ob, coll)
    for p in me.polygons:
        p.use_smooth = True
    if bevel:
        md = ob.modifiers.new("bevel", "BEVEL")
        md.width = bevel
        md.segments = 2
        md.limit_method = "ANGLE"
    if mat:
        me.materials.append(mat)
    return ob


def sphere(name, r, loc, mat=None, scale=(1, 1, 1), coll=None, segs=32, rings=16):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.scale = scale
    link(ob, coll)
    for p in me.polygons:
        p.use_smooth = True
    if mat:
        me.materials.append(mat)
    return ob


def plane(name, size, loc, mat=None, rot=(0, 0, 0), coll=None):
    """XY plane of size (sx, sy) with UVs 0..1."""
    sx, sy = size
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-sx / 2, -sy / 2, 0), (sx / 2, -sy / 2, 0), (sx / 2, sy / 2, 0), (-sx / 2, sy / 2, 0)],
                   [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    link(ob, coll)
    if mat:
        me.materials.append(mat)
    return ob


def parent(children, par):
    bpy.context.view_layer.update()
    for c in children:
        mw = c.matrix_world.copy()
        c.parent = par
        c.matrix_parent_inverse = par.matrix_world.inverted()
        c.matrix_world = mw


def empty(name, loc=(0, 0, 0), coll=None):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    link(e, coll)
    return e


# ---------------------------------------------------------------- lights / camera
def area_light(name, loc, rot, size, energy, color=(1, 1, 1), shape="RECTANGLE", size_y=None, coll=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.color = color
    ld.shape = shape
    ld.size = size
    if size_y:
        ld.size_y = size_y
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = rot
    link(ob, coll)
    return ob


def point_light(name, loc, energy, color=(1, 1, 1), radius=0.05, coll=None):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    link(ob, coll)
    return ob


def camera(name, lens=35, sensor=36, fstop=2.8, focus_obj=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = sensor
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    if focus_obj:
        cd.dof.focus_object = focus_obj
    cd.clip_start = 0.02
    cd.clip_end = 100
    ob = bpy.data.objects.new(name, cd)
    link(ob)
    bpy.context.scene.camera = ob
    return ob


def look_at(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


# ---------------------------------------------------------------- animation
def key(ob, path, frame, value=None, index=-1, interp="BEZIER", easing="AUTO"):
    if value is not None:
        cur = getattr(ob, path)
        if index >= 0:
            cur[index] = value
        else:
            setattr(ob, path, value)
    ob.keyframe_insert(path, frame=frame, index=index)
    ad = ob.animation_data if hasattr(ob, "animation_data") else None
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            if fc.data_path == path:
                for kp in fc.keyframe_points:
                    if kp.co.x == frame:
                        kp.interpolation = interp
                        kp.easing = easing


def _fcurves(action):
    """Blender 4.4+ layered actions vs legacy."""
    if hasattr(action, "fcurves") and len(getattr(action, "fcurves", [])):
        return list(action.fcurves)
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                out.extend(cb.fcurves)
    return out


def all_fcurves(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return []
    return _fcurves(ad.action)


def linear_value_driver(node_socket_owner, socket, frames_per_unit=30.0):
    """Animate a node socket so value = frame / frames_per_unit (linear, extrapolated)."""
    fc = socket.driver_add("default_value")
    fc.driver.expression = f"frame/{frames_per_unit}"
    return fc


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)
