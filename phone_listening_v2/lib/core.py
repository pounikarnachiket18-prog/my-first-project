"""v2 core: physically based scene setup, materials, real-lens cameras and animation helpers.

Units are metres, at real-world scale (the phone is 72 x 152 x 8 mm), so depth of field and lighting
behave like a real camera. Cycles CPU, AgX view, motion blur, HDRI worlds.
"""
import math
import os

import bpy
import bmesh
from mathutils import Vector, Euler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets")


def lin(hexstr, a=1.0):
    h = hexstr.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [(v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return (*c, a)


# ------------------------------------------------------------------ scene
def reset(name, frames, res=(720, 1280), samples=64, fps=24, mblur=True, shutter=0.5):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()          # cached datablocks die with the factory reset
    _SMOOTH.clear()
    sc = bpy.context.scene
    sc.name = name
    sc.frame_start, sc.frame_end = 1, max(1, frames)
    sc.render.fps = fps
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device = "CPU"
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.03
    c.adaptive_min_samples = 8
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.denoising_prefilter = "FAST"
    c.use_animated_seed = True
    c.max_bounces = 6
    c.diffuse_bounces = 2
    c.glossy_bounces = 3
    c.transmission_bounces = 8
    c.volume_bounces = 1
    c.transparent_max_bounces = 12
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.blur_glossy = 0.6
    c.sample_clamp_indirect = 6.0
    c.light_sampling_threshold = 0.01
    c.volume_step_rate = 2.0
    c.volume_max_steps = 256
    sc.render.use_motion_blur = mblur
    sc.render.motion_blur_shutter = shutter
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.filter_size = 1.2
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.view_settings.exposure = 0.0
    w = bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
    return sc


def world_hdri(path, strength=1.0, rot_z=0.0, bg=None, bg_color=None, saturation=1.0):
    """HDRI lighting. `bg` overrides what the camera sees (strength) and `bg_color` replaces it."""
    w = bpy.context.scene.world
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(rot_z))
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(path if os.path.isabs(path) else os.path.join(A, "hdri", path), check_existing=True)
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = saturation
    bgl = nt.nodes.new("ShaderNodeBackground")
    bgl.inputs["Strength"].default_value = strength
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], hsv.inputs["Color"])
    nt.links.new(hsv.outputs["Color"], bgl.inputs["Color"])
    if bg is None and bg_color is None:
        nt.links.new(bgl.outputs[0], out.inputs["Surface"])
        return bgl
    bgc = nt.nodes.new("ShaderNodeBackground")
    if bg_color is not None:
        bgc.inputs["Color"].default_value = lin(bg_color)
        bgc.inputs["Strength"].default_value = 1.0
    else:
        nt.links.new(hsv.outputs["Color"], bgc.inputs["Color"])
        bgc.inputs["Strength"].default_value = bg
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(bgl.outputs[0], mix.inputs[1])
    nt.links.new(bgc.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return bgl


def world_color(hexc, strength=1.0):
    w = bpy.context.scene.world
    w.node_tree.nodes["Background"].inputs[0].default_value = lin(hexc)
    w.node_tree.nodes["Background"].inputs[1].default_value = strength


# ------------------------------------------------------------------ materials
_MATS = {}


def _p(m):
    return m.node_tree.nodes["Principled BSDF"]


def mat(name, base="#808080", rough=0.5, metal=0.0, spec=0.5, coat=0.0, coat_rough=0.05, trans=0.0, ior=1.45,
        sss=0.0, sss_radius=(1.0, 0.5, 0.3), sss_scale=0.01, emit=None, emit_strength=0.0, alpha=1.0,
        aniso=0.0, sheen=0.0, sheen_tint="#FFFFFF", thin_film=0.0, thin_film_ior=1.33, rough_var=0.0, bump=0.0,
        bump_scale=30.0):
    """Principled material. rough_var/bump add a micro-surface noise so nothing looks CG-perfect."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = _p(m)
    p.inputs["Base Color"].default_value = lin(base) if isinstance(base, str) else base
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["IOR"].default_value = ior
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = coat_rough
    p.inputs["Transmission Weight"].default_value = trans
    p.inputs["Subsurface Weight"].default_value = sss
    p.inputs["Subsurface Radius"].default_value = sss_radius
    p.inputs["Subsurface Scale"].default_value = sss_scale
    p.inputs["Anisotropic"].default_value = aniso
    p.inputs["Sheen Weight"].default_value = sheen
    p.inputs["Sheen Tint"].default_value = lin(sheen_tint)
    if "Thin Film Thickness" in p.inputs and thin_film:
        p.inputs["Thin Film Thickness"].default_value = thin_film
        p.inputs["Thin Film IOR"].default_value = thin_film_ior
    if emit:
        p.inputs["Emission Color"].default_value = lin(emit)
        p.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1:
        p.inputs["Alpha"].default_value = alpha
    nt = m.node_tree
    if rough_var or bump:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = bump_scale
        nz.inputs["Detail"].default_value = 8
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        if rough_var:
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["To Min"].default_value = max(0, rough - rough_var)
            mr.inputs["To Max"].default_value = min(1, rough + rough_var)
            nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
            nt.links.new(mr.outputs["Result"], p.inputs["Roughness"])
        if bump:
            b = nt.nodes.new("ShaderNodeBump")
            b.inputs["Strength"].default_value = bump
            b.inputs["Distance"].default_value = 0.001
            nt.links.new(nz.outputs["Fac"], b.inputs["Height"])
            nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    _MATS[name] = m
    return m


def img(path, colorspace="sRGB"):
    full = path if os.path.isabs(path) else os.path.join(A, path)
    im = bpy.data.images.load(full, check_existing=True)
    im.colorspace_settings.name = colorspace
    return im


def tex_mat(name, diffuse, rough_map=None, bump_map=None, normal_map=None, scale=(1, 1, 1), rough=0.5,
            bump=0.3, tint=None, coat=0.0, coat_rough=0.1, spec=0.5, metal=0.0, coords="UV", emit=0.0):
    """Image-based PBR material. coords 'UV' or 'Object' (box projection for primitives)."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = _p(m)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = coat_rough
    p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["Metallic"].default_value = metal
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs[coords], mp.inputs["Vector"])

    def tx(path, cs):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img(path, cs)
        if coords == "Object":
            t.projection = "BOX"
            t.projection_blend = 0.2
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t

    d = tx(diffuse, "sRGB")
    col = d.outputs["Color"]
    if tint:
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs["Factor"].default_value = 1.0
        nt.links.new(col, mx.inputs["A"])
        mx.inputs["B"].default_value = lin(tint)
        col = mx.outputs["Result"]
    nt.links.new(col, p.inputs["Base Color"])
    if emit:
        nt.links.new(col, p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = emit
    if rough_map:
        r = tx(rough_map, "Non-Color")
        nt.links.new(r.outputs["Color"], p.inputs["Roughness"])
    if normal_map:
        n = tx(normal_map, "Non-Color")
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = bump
        nt.links.new(n.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], p.inputs["Normal"])
    elif bump_map:
        b = tx(bump_map, "Non-Color")
        bn = nt.nodes.new("ShaderNodeBump")
        bn.inputs["Strength"].default_value = bump
        bn.inputs["Distance"].default_value = 0.002
        nt.links.new(b.outputs["Color"], bn.inputs["Height"])
        nt.links.new(bn.outputs["Normal"], p.inputs["Normal"])
    _MATS[name] = m
    return m


def screen_mat(name, path, strength=1.0, glass_rough=0.04):
    """Phone display: emissive image under a glossy cover glass."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = _p(m)
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img(path)
    t.interpolation = "Cubic"
    p.inputs["Base Color"].default_value = (0.002, 0.002, 0.002, 1)
    p.inputs["Roughness"].default_value = glass_rough
    p.inputs["Specular IOR Level"].default_value = 0.5
    p.inputs["Coat Weight"].default_value = 1.0
    p.inputs["Coat Roughness"].default_value = 0.02
    nt.links.new(t.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = strength
    m["tex_node"] = t.name
    return m


def set_screen_image(m, path):
    m.node_tree.nodes[m["tex_node"]].image = img(path)


def key_emission(m, frames_vals):
    p = _p(m)
    for f, v in frames_vals:
        p.inputs["Emission Strength"].default_value = v
        p.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)


def assign(obj, m, slot=None):
    if obj.data is None:
        return obj
    if slot is None:
        obj.data.materials.clear()
        obj.data.materials.append(m)
    else:
        while len(obj.data.materials) <= slot:
            obj.data.materials.append(m)
        obj.data.materials[slot] = m
    return obj


# ------------------------------------------------------------------ geometry
def link(o, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


def obj_from_bm(name, bm, m=None, smooth=True, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = loc
    link(o)
    if smooth:
        for poly in me.polygons:
            poly.use_smooth = True
    if m:
        assign(o, m)
    return o


def box(name, size, loc=(0, 0, 0), m=None, bevel=0.0, segs=3, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    o = obj_from_bm(name, bm, m, smooth=bevel > 0, loc=loc)
    o.rotation_euler = rot
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width = bevel
        bv.segments = segs
        bv.limit_method = "ANGLE"
        bv.harden_normals = False
    return o


def cyl(name, r, h, loc=(0, 0, 0), m=None, verts=64, rot=(0, 0, 0), r2=None, bevel=0.0, segs=3, caps=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=verts, radius1=r,
                          radius2=r if r2 is None else r2, depth=h)
    o = obj_from_bm(name, bm, m, smooth=True, loc=loc)
    o.rotation_euler = rot
    auto_smooth(o)
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width = bevel
        bv.segments = segs
        bv.limit_method = "ANGLE"
    return o


def sphere(name, r, loc=(0, 0, 0), m=None, seg=48, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    o = obj_from_bm(name, bm, m, loc=loc)
    o.scale = scale
    return o


def plane(name, w, h, loc=(0, 0, 0), m=None, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    bmesh.ops.scale(bm, vec=Vector((w, h, 1)), verts=bm.verts)
    o = obj_from_bm(name, bm, m, smooth=False, loc=loc)
    o.rotation_euler = rot
    return o


def lathe(name, profile, m=None, steps=96, loc=(0, 0, 0), smooth=True):
    """Revolve a (r, z) profile around Z."""
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in profile]
    for a, b in zip(vs, vs[1:]):
        bm.edges.new((a, b))
    bmesh.ops.spin(bm, geom=bm.verts[:] + bm.edges[:], angle=math.tau, steps=steps, axis=(0, 0, 1), cent=(0, 0, 0))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm(name, bm, m, smooth=smooth, loc=loc)
    return o


def tube(name, pts, radius, m=None, res=12, closed=False, bevel_res=8):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = bevel_res
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    sp.use_cyclic_u = closed
    sp.resolution_u = res
    o = bpy.data.objects.new(name, cu)
    link(o)
    if m:
        cu.materials.append(m)
    return o


def auto_smooth(o, angle=35):
    try:
        mod = o.modifiers.new("smooth", "NODES")
        mod.node_group = _smooth_group()
        mod["Input_1"] = math.radians(angle)
    except Exception:
        pass
    return o


_SMOOTH = {}


def _smooth_group():
    if "g" in _SMOOTH:
        return _SMOOTH["g"]
    g = bpy.data.node_groups.new("SmoothByAngle", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    s = g.interface.new_socket("Angle", in_out="INPUT", socket_type="NodeSocketFloat")
    s.default_value = math.radians(35)
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi = g.nodes.new("NodeGroupInput")
    go = g.nodes.new("NodeGroupOutput")
    sm = g.nodes.new("GeometryNodeSetShadeSmooth")
    ea = g.nodes.new("GeometryNodeInputMeshEdgeAngle")
    cmp = g.nodes.new("FunctionNodeCompare")
    cmp.data_type = "FLOAT"
    cmp.operation = "LESS_EQUAL"
    g.links.new(ea.outputs["Unsigned Angle"], cmp.inputs[0])
    g.links.new(gi.outputs[1], cmp.inputs[1])
    sm.domain = "EDGE"
    g.links.new(gi.outputs[0], sm.inputs["Geometry"])
    g.links.new(cmp.outputs[0], sm.inputs["Shade Smooth"])
    g.links.new(sm.outputs[0], go.inputs[0])
    _SMOOTH["g"] = g
    return g


def empty(name, loc=(0, 0, 0), parent=None, size=0.05):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = size
    e.location = loc
    link(e)
    if parent:
        e.parent = parent
    return e


def parent(child, par):
    mw = child.matrix_world.copy()
    child.parent = par
    child.matrix_world = mw
    return child


def boolean(target, cutter, op="DIFFERENCE", apply=False):
    md = target.modifiers.new("bool_" + cutter.name, "BOOLEAN")
    md.object = cutter
    md.operation = op
    md.solver = "EXACT"
    cutter.hide_render = True
    cutter.hide_viewport = True
    return md


def apply_mods(o):
    dg = bpy.context.evaluated_depsgraph_get()
    oe = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(oe)
    o.modifiers.clear()
    o.data = me
    return o


def import_glb(path, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, name=None):
    full = path if os.path.isabs(path) else os.path.join(A, path)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=full)
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None]
    root = empty(name or os.path.basename(path), loc)
    for r in roots:
        r.parent = root
    root.rotation_euler = rot
    root.scale = (scale,) * 3
    return root, new


# ------------------------------------------------------------------ lights
def area(name, loc, target=None, energy=100, size=1.0, size_y=None, color="#FFFFFF", shape="RECTANGLE", spread=180):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.shape = shape
    ld.size = size
    if size_y:
        ld.size_y = size_y
    ld.color = lin(color)[:3]
    ld.spread = math.radians(spread)
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    link(o)
    if target is not None:
        aim(o, target)
    return o


def spot(name, loc, target, energy=100, angle=40, blend=0.5, color="#FFFFFF", radius=0.05):
    ld = bpy.data.lights.new(name, "SPOT")
    ld.energy = energy
    ld.spot_size = math.radians(angle)
    ld.spot_blend = blend
    ld.color = lin(color)[:3]
    ld.shadow_soft_size = radius
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    link(o)
    aim(o, target)
    return o


def point(name, loc, energy=10, color="#FFFFFF", radius=0.02):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy = energy
    ld.color = lin(color)[:3]
    ld.shadow_soft_size = radius
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    link(o)
    return o


def sun(name, rot_deg, energy=3.0, color="#FFFFFF", angle=0.5):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = energy
    ld.color = lin(color)[:3]
    ld.angle = math.radians(angle)
    o = bpy.data.objects.new(name, ld)
    o.rotation_euler = [math.radians(a) for a in rot_deg]
    link(o)
    return o


def aim(o, target):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


# ------------------------------------------------------------------ camera
def camera(name="Cam", lens=50, fstop=None, sensor=36.0, clip=(0.001, 200)):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = sensor * 16 / 9 / (16 / 9)   # full-frame height on the long (vertical) side
    cd.sensor_width = sensor
    cd.clip_start, cd.clip_end = clip
    cam = bpy.data.objects.new(name, cd)
    link(cam)
    bpy.context.scene.camera = cam
    tgt = empty(name + "_tgt", (0, 0, 0))
    tc = cam.constraints.new("TRACK_TO")
    tc.target = tgt
    tc.track_axis = "TRACK_NEGATIVE_Z"
    tc.up_axis = "UP_Y"
    foc = empty(name + "_focus", (0, 0, 0))
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.aperture_blades = 7
        cd.dof.aperture_ratio = 1.0
        cd.dof.focus_object = foc
    cam["tgt"] = tgt.name
    cam["focus"] = foc.name
    return cam


def cam_tgt(cam):
    return bpy.data.objects[cam["tgt"]]


def cam_focus(cam):
    return bpy.data.objects[cam["focus"]]


def roll(cam, deg, f=None):
    """Dutch angle via the track constraint's up axis is fixed, so roll the camera data with shift trick."""
    cam.constraints[0].influence = 1.0
    if f is None:
        cam["roll"] = deg


# ------------------------------------------------------------------ animation
def key(o, path, f, value, interp="BEZIER", ease="AUTO"):
    """Key any property path (e.g. 'location', 'rotation_euler', 'data.lens')."""
    tgt = o
    parts = path.split(".")
    for p_ in parts[:-1]:
        tgt = getattr(tgt, p_)
    setattr(tgt, parts[-1], value)
    tgt.keyframe_insert(parts[-1], frame=f)
    ad = (o.animation_data if o.animation_data else None)
    if parts[0] == "data":
        ad = o.data.animation_data
    if ad and ad.action:
        for fc in fcurves(ad.action):
            for kp in fc.keyframe_points:
                if int(round(kp.co[0])) == int(f):
                    kp.interpolation = interp
                    kp.easing = ease
                    if interp == "BEZIER":
                        kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"


def fcurves(action):
    if hasattr(action, "fcurves") and len(getattr(action, "fcurves", [])):
        return list(action.fcurves)
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


def path_keys(o, path, frames_vals, interp="BEZIER"):
    for f, v in frames_vals:
        key(o, path, f, v, interp)


def linear_all(o):
    for ad in (o.animation_data, getattr(o.data, "animation_data", None) if hasattr(o, "data") and o.data else None):
        if ad and ad.action:
            for fc in fcurves(ad.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"


def show_between(o, f_on=None, f_off=None, recursive=True):
    objs = [o] + (list(o.children_recursive) if recursive else [])
    for x in objs:
        if f_on is not None:
            x.hide_render = True
            x.keyframe_insert("hide_render", frame=0)
            x.hide_render = False
            x.keyframe_insert("hide_render", frame=f_on)
        if f_off is not None:
            x.hide_render = False
            if f_on is None:
                x.keyframe_insert("hide_render", frame=0)
            x.hide_render = True
            x.keyframe_insert("hide_render", frame=f_off)
        if x.animation_data and x.animation_data.action:
            for fc in fcurves(x.animation_data.action):
                if fc.data_path == "hide_render":
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def smoother(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (t * 6 - 15) + 10)


def lerp(a, b, t):
    if isinstance(a, (tuple, list, Vector)):
        return tuple(x + (y - x) * t for x, y in zip(a, b))
    return a + (b - a) * t


def anim_fn(o, path, f0, f1, fn, step=1, interp="LINEAR"):
    """Bake a python function of frame into keys (for orbits, shakes, procedural motion)."""
    for f in range(f0, f1 + 1, step):
        key(o, path, f, fn(f), interp)


def screen_mat2(name, path_a, path_b, strength=1.0):
    """Display that cross-fades from image A to image B (key 'Factor' with key_screen_mix)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = _p(m)
    ta = nt.nodes.new("ShaderNodeTexImage")
    ta.image = img(path_a)
    tb = nt.nodes.new("ShaderNodeTexImage")
    tb.image = img(path_b)
    for t in (ta, tb):
        t.interpolation = "Cubic"
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs["Factor"].default_value = 0.0
    nt.links.new(ta.outputs["Color"], mx.inputs["A"])
    nt.links.new(tb.outputs["Color"], mx.inputs["B"])
    p.inputs["Base Color"].default_value = (0.002, 0.002, 0.002, 1)
    p.inputs["Roughness"].default_value = 0.04
    p.inputs["Coat Weight"].default_value = 1.0
    p.inputs["Coat Roughness"].default_value = 0.02
    nt.links.new(mx.outputs["Result"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = strength
    m["mix_node"] = mx.name
    m["ta"], m["tb"] = ta.name, tb.name
    return m


def key_screen_mix(m, frames_vals):
    mx = m.node_tree.nodes[m["mix_node"]]
    for f, v in frames_vals:
        mx.inputs["Factor"].default_value = v
        mx.inputs["Factor"].keyframe_insert("default_value", frame=f)


def screen_images(m, a=None, b=None):
    if a:
        m.node_tree.nodes[m["ta"]].image = img(a)
    if b:
        m.node_tree.nodes[m["tb"]].image = img(b)


# ------------------------------------------------------------------ multi-image screens
def screen_matN(name, paths, strength=1.0):
    """Display that can step through several images; use key_screen_step(m, index, frame)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = _p(m)
    texs = []
    for pth in paths:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img(pth)
        t.interpolation = "Cubic"
        texs.append(t)
    cur = texs[0].outputs["Color"]
    mixes = []
    for t in texs[1:]:
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs["Factor"].default_value = 0.0
        nt.links.new(cur, mx.inputs["A"])
        nt.links.new(t.outputs["Color"], mx.inputs["B"])
        cur = mx.outputs["Result"]
        mixes.append(mx.name)
    p.inputs["Base Color"].default_value = (0.002, 0.002, 0.002, 1)
    p.inputs["Roughness"].default_value = 0.04
    p.inputs["Coat Weight"].default_value = 1.0
    p.inputs["Coat Roughness"].default_value = 0.02
    nt.links.new(cur, p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = strength
    m["mixes"] = ",".join(mixes)
    return m


def key_screen_step(m, idx, f):
    mixes = [m.node_tree.nodes[n] for n in m["mixes"].split(",") if n]
    for i, mx in enumerate(mixes):
        v = 1.0 if i < idx else 0.0
        mx.inputs["Factor"].default_value = v
        mx.inputs["Factor"].keyframe_insert("default_value", frame=f)
    if m.node_tree.animation_data and m.node_tree.animation_data.action:
        for fc in fcurves(m.node_tree.animation_data.action):
            for kp in fc.keyframe_points:
                if "Factor" in fc.data_path or "inputs[0]" in fc.data_path:
                    kp.interpolation = "CONSTANT"


# ------------------------------------------------------------------ geometry-nodes helpers
def gn_group(name):
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi = g.nodes.new("NodeGroupInput")
    go = g.nodes.new("NodeGroupOutput")
    return g, gi, go


def math_node(g, op, a=None, b=None, va=None, vb=None):
    n = g.nodes.new("ShaderNodeMath")
    n.operation = op
    if a is not None:
        g.links.new(a, n.inputs[0])
    elif va is not None:
        n.inputs[0].default_value = va
    if b is not None:
        g.links.new(b, n.inputs[1])
    elif vb is not None:
        n.inputs[1].default_value = vb
    return n.outputs[0]


def apply_gn(o, g):
    md = o.modifiers.new(g.name, "NODES")
    md.node_group = g
    return md
