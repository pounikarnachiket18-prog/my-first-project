"""Scene setup, materials, keyframe and tracking helpers (Blender 4.5, Cycles)."""
import json
import math
import os

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ---------------------------------------------------------------- colour
def lin(hexstr, a=1.0):
    h = hexstr.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [(v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return (*c, a)


# ---------------------------------------------------------------- scene
def reset(name, frames, pct=50, samples=12, bg="#170C28", fps=30):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()
    sc = bpy.context.scene
    sc.name = name
    sc.frame_start, sc.frame_end = 1, frames
    sc.render.fps = fps
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = pct
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.film_transparent = False
    w = bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    bgn = w.node_tree.nodes["Background"]
    bgn.inputs[0].default_value = lin(bg)
    bgn.inputs[1].default_value = 1.0
    return sc


def glow(sc, threshold=0.9, size=7, mix=-0.55):
    """Compositor fog-glow so emissive pink / mint read as light."""
    sc.use_nodes = True
    nt = sc.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    rl = nt.nodes.new("CompositorNodeRLayers")
    gl = nt.nodes.new("CompositorNodeGlare")
    gl.glare_type = "FOG_GLOW"
    gl.quality = "MEDIUM"
    try:
        gl.threshold = threshold
        gl.size = size
        gl.mix = mix
    except AttributeError:   # 4.5 moved these to inputs
        for k, v in (("Threshold", threshold), ("Size", size / 9.0), ("Strength", 1 + mix)):
            if k in gl.inputs:
                gl.inputs[k].default_value = v
    out = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    nt.links.new(gl.outputs["Image"], out.inputs["Image"])


# ---------------------------------------------------------------- materials
_MATS = {}


def mat_clay(hexc, rough=0.62, name=None, sheen=0.0, coat=0.0):
    key = ("clay", hexc, rough, sheen, coat)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name or f"clay_{hexc}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(hexc)
    b.inputs["Roughness"].default_value = rough
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    _MATS[key] = m
    return m


def mat_emit(hexc, strength=6.0, name=None):
    m = bpy.data.materials.new(name or f"emit_{hexc}")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = lin(hexc)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m


def mat_glass(hexc="#FFFFFF", rough=0.05, ior=1.45):
    m = bpy.data.materials.new("glass")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(hexc)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = ior
    return m


def mat_image(path, emit=0.0, rough=0.35, name=None, alpha=False):
    """Image texture on a plane; optional emission so screens glow."""
    m = bpy.data.materials.new(name or os.path.basename(path))
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path, check_existing=True)
    tx.interpolation = "Cubic"
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    if alpha:
        nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    return m


def set_emit_strength_keys(mat, frames_vals):
    """Animate emission strength (works for emit and image materials)."""
    nt = mat.node_tree
    sock = None
    for n in nt.nodes:
        if n.type == "EMISSION":
            sock = n.inputs["Strength"]
        elif n.type == "BSDF_PRINCIPLED":
            sock = n.inputs["Emission Strength"]
    for f, v in frames_vals:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=f)


def assign(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


# ---------------------------------------------------------------- objects
def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def shade_smooth(obj, angle=40):
    for p in obj.data.polygons:
        p.use_smooth = True
    try:
        mod = obj.modifiers.new("autosmooth", "NODES")
        mod.node_group = bpy.data.node_groups.get("Smooth by Angle")
    except Exception:
        pass
    return obj


def bevel(obj, width=0.05, segs=4):
    m = obj.modifiers.new("bevel", "BEVEL")
    m.width = width
    m.segments = segs
    m.limit_method = "ANGLE"
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def box(name, size, loc=(0, 0, 0), mat=None, bev=0.04, segs=4, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bev:
        bevel(o, bev, segs)
    if mat:
        assign(o, mat)
    return o


def cyl(name, r, h, loc=(0, 0, 0), mat=None, verts=48, bev=0.0, rot=(0, 0, 0), r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=h, vertices=verts, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    if bev:
        bevel(o, bev, 3)
    else:
        shade_smooth(o)
    if mat:
        assign(o, mat)
    return o


def sphere(name, r, loc=(0, 0, 0), mat=None, seg=48, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    for p in o.data.polygons:
        p.use_smooth = True
    if mat:
        assign(o, mat)
    return o


def torus(name, R, r, loc=(0, 0, 0), mat=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot,
                                     major_segments=64, minor_segments=16)
    o = bpy.context.object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    if mat:
        assign(o, mat)
    return o


def plane(name, w, h, loc=(0, 0, 0), mat=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    if mat:
        assign(o, mat)
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    o.location = loc
    link(o)
    if parent:
        o.parent = parent
    return o


def parent(child, par, keep=True):
    mw = child.matrix_world.copy()
    child.parent = par
    if keep:
        child.matrix_world = mw
    return child


def curve_line(name, pts, width=0.02, mat=None, res=12):
    """A tube along points; animate .data.bevel_factor_end to 'draw' it."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = width
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    cu.resolution_u = res
    o = bpy.data.objects.new(name, cu)
    link(o)
    if mat:
        cu.materials.append(mat)
    return o


def dashed_ring(name, R, n=36, w=0.06, h=0.02, z=0.0, mat=None, fill=0.6):
    objs = []
    for i in range(n):
        a = 2 * math.pi * i / n
        L = 2 * math.pi * R / n * fill
        o = box(f"{name}_{i}", (L, w, h), (R * math.cos(a), R * math.sin(a), z), mat, bev=0.005, segs=1,
                rot=(0, 0, a + math.pi / 2))
        objs.append(o)
    root = empty(name)
    for o in objs:
        parent(o, root)
    return root


# ---------------------------------------------------------------- lights & camera
def area(name, loc, target=(0, 0, 0), energy=500, size=3, color="#FFFFFF", shape="DISK"):
    d = bpy.data.lights.new(name, "AREA")
    d.energy = energy
    d.size = size
    d.shape = shape
    d.color = lin(color)[:3]
    o = bpy.data.objects.new(name, d)
    o.location = loc
    link(o)
    aim(o, target)
    return o


def point(name, loc, energy=50, color="#FFFFFF", radius=0.1):
    d = bpy.data.lights.new(name, "POINT")
    d.energy = energy
    d.color = lin(color)[:3]
    d.shadow_soft_size = radius
    o = bpy.data.objects.new(name, d)
    o.location = loc
    link(o)
    return o


def spot(name, loc, target, energy=500, angle=40, blend=0.6, color="#FFFFFF", radius=0.2):
    d = bpy.data.lights.new(name, "SPOT")
    d.energy = energy
    d.spot_size = math.radians(angle)
    d.spot_blend = blend
    d.color = lin(color)[:3]
    d.shadow_soft_size = radius
    o = bpy.data.objects.new(name, d)
    o.location = loc
    link(o)
    aim(o, target)
    return o


def aim(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def iso_cam(target=(0, 0, 0), scale=8.0, azim=45.0, elev=35.26, dist=30.0, ortho=True, lens=50, name="Cam"):
    cd = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cd)
    link(cam)
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = scale
    else:
        cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 500
    place_cam(cam, target, azim, elev, dist)
    bpy.context.scene.camera = cam
    return cam


def place_cam(cam, target, azim, elev, dist):
    a, e = math.radians(azim), math.radians(elev)
    t = Vector(target)
    cam.location = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
    aim(cam, t)


def cam_keys(cam, f, target, azim, elev, dist, scale=None, lens=None):
    place_cam(cam, target, azim, elev, dist)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    if scale is not None:
        cam.data.ortho_scale = scale
        cam.data.keyframe_insert("ortho_scale", frame=f)
    if lens is not None:
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)


def dof(cam, focus_obj, fstop=2.8):
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = focus_obj
    cam.data.dof.aperture_fstop = fstop


# ---------------------------------------------------------------- keyframes
def kf(obj, path, f, value, interp=None, index=-1):
    setattr_path(obj, path, value)
    obj.keyframe_insert(path, frame=f, index=index)
    if interp:
        set_interp(obj, interp)


def setattr_path(obj, path, value):
    if "." in path:
        head, tail = path.rsplit(".", 1)
        setattr(obj.path_resolve(head), tail, value)
    else:
        setattr(obj, path, value)


def set_interp(obj, interp="BEZIER", easing=None):
    ad = obj.animation_data
    if not ad or not ad.action:
        return
    for fc in fcurves(ad.action):
        for k in fc.keyframe_points:
            k.interpolation = interp
            if easing:
                k.easing = easing


def fcurves(action):
    if hasattr(action, "fcurves") and len(action.fcurves):
        return list(action.fcurves)
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


def pop(obj, f, dur=8, s=1.0, overshoot=1.15):
    """Scale-in with a little overshoot."""
    obj.scale = (0.001,) * 3
    obj.keyframe_insert("scale", frame=1)
    obj.keyframe_insert("scale", frame=f)
    obj.scale = (s * overshoot,) * 3
    obj.keyframe_insert("scale", frame=f + int(dur * 0.65))
    obj.scale = (s,) * 3
    obj.keyframe_insert("scale", frame=f + dur)


def unpop(obj, f, dur=6, s=1.0):
    obj.scale = (s,) * 3
    obj.keyframe_insert("scale", frame=f)
    obj.scale = (0.001,) * 3
    obj.keyframe_insert("scale", frame=f + dur)


def hide_until(obj, f, until_off=None):
    """Visibility switch via hide_render keys (constant) on the object and all its children."""
    for o in [obj] + list(obj.children_recursive):
        if o.type == "EMPTY":
            continue
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=1)
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=f)
        if until_off:
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=until_off)
    obj.hide_render = f > 1
    if obj.type == "EMPTY":
        for fr, v in ((1, True), (f, False)) + (((until_off, True),) if until_off else ()):
            obj.hide_render = v
            obj.keyframe_insert("hide_render", frame=fr)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


# ---------------------------------------------------------------- tracking
def export_tracks(path, names):
    """Screen positions (0..1, origin top-left) of named objects for every frame."""
    sc = bpy.context.scene
    cam = sc.camera
    out = {n: [] for n in names}
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f)
        for n in names:
            o = bpy.data.objects[n]
            p = world_to_camera_view(sc, cam, o.matrix_world.translation)
            vis = (not o.hide_render) and p.z > 0
            s = max(o.matrix_world.to_scale())
            out[n].append([round(p.x, 4), round(1 - p.y, 4), 1 if vis else 0, round(s, 3)])
    json.dump(out, open(path, "w"))
