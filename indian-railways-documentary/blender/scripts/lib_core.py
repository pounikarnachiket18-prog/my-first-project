"""Core helpers: scene reset, materials, primitive meshes, camera, world, render settings.

All units are metres. Track runs along +X, rail top at Z = RAIL_TOP.
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEX = os.path.join(ROOT, "blender", "textures")

# Indian broad gauge: 1676 mm between rail gauge faces.
GAUGE = 1.676
RAIL_H = 0.172           # UIC-60 / 60 kg rail height
SLEEPER_TOP = 0.0
RAIL_TOP = SLEEPER_TOP + 0.01 + RAIL_H   # 10 mm rubber pad
RAIL_Y = GAUGE / 2 + 0.036              # rail centre-line (head is 72 mm wide)
WHEEL_R = 0.46
AXLE_Z = RAIL_TOP + WHEEL_R


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


# ---------------------------------------------------------------- materials
_MATS = {}


def principled(name, color, rough=0.5, metal=0.0, coat=0.0, emit=None, emit_str=0.0,
               alpha=1.0, transmission=0.0, spec=0.5):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Specular IOR Level"].default_value = spec
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_str
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    _MATS[name] = m
    return m


def _nodes(m):
    return m.node_tree.nodes, m.node_tree.links


def noisy(name, c1, c2, scale=8.0, rough=(0.5, 0.8), metal=0.0, bump=0.2, detail=6.0,
          coords="Object"):
    """Two-colour noise material with roughness variation and bump."""
    if name in _MATS:
        return _MATS[name]
    m = principled(name, c1, rough[0], metal)
    nt, ln = _nodes(m)
    b = nt["Principled BSDF"]
    tc = nt.new("ShaderNodeTexCoord")
    n = nt.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    ln.new(tc.outputs[coords], n.inputs["Vector"])
    ramp = nt.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*c1, 1)
    ramp.color_ramp.elements[1].color = (*c2, 1)
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.7
    ln.new(n.outputs["Fac"], ramp.inputs["Fac"])
    ln.new(ramp.outputs["Color"], b.inputs["Base Color"])
    mr = nt.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = rough[0]
    mr.inputs["To Max"].default_value = rough[1]
    ln.new(n.outputs["Fac"], mr.inputs["Value"])
    ln.new(mr.outputs["Result"], b.inputs["Roughness"])
    if bump:
        bp = nt.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        n2 = nt.new("ShaderNodeTexNoise")
        n2.inputs["Scale"].default_value = scale * 6
        ln.new(tc.outputs[coords], n2.inputs["Vector"])
        ln.new(n2.outputs["Fac"], bp.inputs["Height"])
        ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def image_mat(name, path, rough=0.4, metal=0.0, coat=0.0, emit=0.0, interp="Linear"):
    if name in _MATS:
        return _MATS[name]
    m = principled(name, (1, 1, 1), rough, metal, coat)
    nt, ln = _nodes(m)
    b = nt["Principled BSDF"]
    tex = nt.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = interp
    ln.new(tex.outputs["Color"], b.inputs["Base Color"])
    if emit:
        ln.new(tex.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    return m


class M:
    """Shared material palette, created by build_materials()."""


def build_materials():
    M.rail = noisy("rail", (0.22, 0.13, 0.08), (0.30, 0.20, 0.14), 14, (0.55, 0.85), 0.6, 0.3)
    M.railhead = principled("railhead", (0.62, 0.62, 0.62), 0.22, 1.0)
    M.concrete = noisy("concrete", (0.50, 0.49, 0.46), (0.62, 0.61, 0.58), 6, (0.8, 0.95), 0, 0.5)
    M.ballast = noisy("ballast", (0.07, 0.068, 0.065), (0.26, 0.25, 0.24), 55, (0.75, 0.95), 0, 1.0, detail=10)
    M.rock = noisy("rock", (0.20, 0.195, 0.19), (0.46, 0.45, 0.43), 5, (0.55, 0.9), 0, 0.6, coords="Generated")
    M.clip = principled("clip", (0.10, 0.10, 0.11), 0.5, 0.8)
    M.pad = principled("pad", (0.02, 0.02, 0.02), 0.8)
    M.steel = noisy("stainless", (0.55, 0.55, 0.54), (0.68, 0.68, 0.66), 2.5, (0.18, 0.42), 1.0, 0.08)
    M.steel_dark = principled("steel_dark", (0.35, 0.35, 0.36), 0.4, 1.0)
    M.black_plastic = principled("black_plastic", (0.02, 0.022, 0.025), 0.42)
    M.rubber = principled("rubber", (0.015, 0.015, 0.015), 0.65)
    M.conduit = noisy("conduit", (0.08, 0.08, 0.085), (0.16, 0.16, 0.17), 40, (0.4, 0.6), 0.3, 0.3)
    M.white = principled("vb_white", (0.82, 0.83, 0.84), 0.22, 0.0, coat=0.6)
    M.blue = principled("vb_blue", (0.015, 0.05, 0.25), 0.25, 0.0, coat=0.6)
    M.grey_skirt = principled("vb_skirt", (0.33, 0.35, 0.37), 0.35, 0.3, coat=0.3)
    M.glass = principled("vb_glass", (0.01, 0.012, 0.015), 0.04, 0.0, coat=1.0, spec=0.9)
    M.under = noisy("underframe", (0.035, 0.035, 0.037), (0.09, 0.085, 0.08), 9, (0.55, 0.85), 0.3, 0.3)
    M.bogie = noisy("bogie", (0.07, 0.07, 0.075), (0.15, 0.14, 0.13), 7, (0.45, 0.8), 0.4, 0.3)
    M.wheel = noisy("wheel", (0.06, 0.05, 0.045), (0.16, 0.11, 0.08), 12, (0.5, 0.75), 0.6, 0.3)
    M.wheel_tread = principled("wheel_tread", (0.62, 0.61, 0.6), 0.2, 1.0)
    M.spring = principled("spring", (0.05, 0.05, 0.05), 0.5, 0.5)
    M.yellow = principled("yellow", (0.8, 0.55, 0.02), 0.5)
    M.mast = noisy("mast", (0.42, 0.43, 0.44), (0.55, 0.55, 0.55), 5, (0.4, 0.6), 1.0, 0.1)
    M.wire = principled("wire", (0.35, 0.22, 0.12), 0.35, 1.0)
    M.insulator = principled("insulator", (0.45, 0.15, 0.08), 0.15, 0.0, coat=1.0)
    M.ground = noisy("ground", (0.32, 0.26, 0.17), (0.40, 0.34, 0.22), 3, (0.85, 1.0), 0, 0.5)
    M.grass = noisy("grass", (0.10, 0.17, 0.04), (0.22, 0.28, 0.08), 2, (0.7, 0.95), 0, 0.3)
    M.leaf = noisy("leaf", (0.045, 0.08, 0.025), (0.12, 0.16, 0.06), 6, (0.6, 0.9), 0, 0.6)
    M.bark = noisy("bark", (0.10, 0.08, 0.06), (0.2, 0.16, 0.12), 10, (0.8, 0.95), 0, 0.5)
    M.label = principled("label", (0.9, 0.9, 0.88), 0.5)
    return M


# ---------------------------------------------------------------- primitives
def mesh_obj(name, verts, faces, mat=None, smooth=False, coll=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    link(o, coll)
    if mat:
        o.data.materials.append(mat)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return o


def box(name, size, loc, mat=None, bevel=0.0, coll=None, segs=2):
    sx, sy, sz = (s / 2 for s in size)
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
         (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = mesh_obj(name, v, f, mat, coll=coll)
    o.location = loc
    if bevel:
        bm = o.modifiers.new("bev", "BEVEL")
        bm.width = bevel
        bm.segments = segs
        bm.limit_method = "ANGLE"
        o.modifiers.new("wn", "WEIGHTED_NORMAL")
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def cyl(name, r, depth, loc, rot=(0, 0, 0), mat=None, verts=32, coll=None, cap=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, segments=verts, radius1=r, radius2=r, depth=depth)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    link(o, coll)
    o.location = loc
    o.rotation_euler = rot
    if mat:
        me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = len(p.vertices) == 4
    return o


def lathe(name, profile, segs=48, mat=None, axis="Y", coll=None):
    """Revolve a list of (radius, offset) points about the given axis."""
    verts, faces = [], []
    n = len(profile)
    for i in range(segs):
        a = 2 * math.pi * i / segs
        for r, h in profile:
            c, s = r * math.cos(a), r * math.sin(a)
            if axis == "Y":
                verts.append((c, h, s))
            elif axis == "X":
                verts.append((h, c, s))
            else:
                verts.append((c, s, h))
    for i in range(segs):
        j = (i + 1) % segs
        for k in range(n - 1):
            faces.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    o = mesh_obj(name, verts, faces, mat, smooth=True, coll=coll)
    return o


def extrude_profile(name, pts, x0, x1, mat=None, coll=None, smooth=False):
    """Extrude a closed YZ polygon along X from x0 to x1 with end caps."""
    n = len(pts)
    v = [(x0, y, z) for y, z in pts] + [(x1, y, z) for y, z in pts]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    f.append(tuple(reversed(range(n))))
    f.append(tuple(range(n, 2 * n)))
    return mesh_obj(name, v, f, mat, smooth, coll)


def join(objs, name=None):
    objs = [o for o in objs if o]
    ctx = {"active_object": objs[0], "selected_editable_objects": objs, "selected_objects": objs}
    with bpy.context.temp_override(**ctx):
        bpy.ops.object.join()
    if name:
        objs[0].name = name
    return objs[0]


def parent(child, par):
    child.parent = par
    child.matrix_parent_inverse = par.matrix_world.inverted()
    return child


def empty(name, loc=(0, 0, 0), coll=None):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    link(e, coll)
    return e


def apply_mods(o):
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        for m in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=m.name)


# ---------------------------------------------------------------- animation
def key(obj, path, frame, value, interp=None):
    setattr(obj, path, value) if not isinstance(value, (tuple, list)) else None
    if isinstance(value, (tuple, list)):
        getattr(obj, path)[:] = value
    obj.keyframe_insert(path, frame=frame)
    if interp:
        ad = obj.animation_data
        for fc in _fcurves(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = interp


def _fcurves(action):
    if hasattr(action, "fcurves") and action.fcurves is not None:
        try:
            return list(action.fcurves)
        except Exception:
            pass
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


def drive_x(obj, fn, f0, f1, step=1):
    """Bake obj.location.x = fn(frame) for frames f0..f1 (linear interpolation)."""
    for f in range(f0, f1 + 1, step):
        obj.location.x = fn(f)
        obj.keyframe_insert("location", index=0, frame=f)
    for fc in _fcurves(obj.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


# ---------------------------------------------------------------- camera / world / render
def camera(loc, target, lens=35, fstop=None, focus=None, name="Cam", sensor=36):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = sensor
    cd.sensor_fit = "VERTICAL"
    cd.clip_start = 0.02
    cd.clip_end = 3000
    cam = bpy.data.objects.new(name, cd)
    link(cam)
    cam.location = loc
    tgt = empty(name + "_tgt", target)
    c = cam.constraints.new("TRACK_TO")
    c.target = tgt
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        if isinstance(focus, Vector):
            focus = empty(name + "_focus", tuple(focus))
        if isinstance(focus, bpy.types.Object):
            cd.dof.focus_object = focus
        else:
            cd.dof.focus_distance = focus or (Vector(loc) - Vector(target)).length
    bpy.context.scene.camera = cam
    return cam, tgt


def sky_world(sun_elev=35.0, sun_rot=200.0, strength=0.35, sun_strength=3.5, air=1.0, dust=1.0,
              sun_lamp=True, haze=0.0):
    w = bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    sky = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = "NISHITA"
    except TypeError:
        sky.sky_type = sky.bl_rna.properties["sky_type"].enum_items[0].identifier
    for attr, val in (("sun_elevation", math.radians(sun_elev)), ("sun_rotation", math.radians(sun_rot)),
                      ("air_density", air), ("aerosol_density", dust), ("dust_density", dust),
                      ("sun_disc", False)):
        if hasattr(sky, attr):
            try:
                setattr(sky, attr, val)
            except Exception:
                pass
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    sun = None
    if sun_lamp:
        ld = bpy.data.lights.new("Sun", "SUN")
        ld.energy = sun_strength
        ld.angle = math.radians(1.2)
        ld.color = (1.0, 0.93, 0.82) if sun_elev < 20 else (1.0, 0.97, 0.92)
        sun = bpy.data.objects.new("Sun", ld)
        link(sun)
        # Point the sun from the sky position toward the origin.
        el, rot = math.radians(sun_elev), math.radians(sun_rot)
        d = Vector((math.sin(rot) * math.cos(el), -math.cos(rot) * math.cos(el), math.sin(el)))
        sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    if haze:
        vol = nt.nodes.new("ShaderNodeVolumePrincipled")
        vol.inputs["Density"].default_value = haze
        vol.inputs["Color"].default_value = (0.8, 0.85, 0.95, 1)
        nt.links.new(vol.outputs[0], nt.nodes["World Output"].inputs["Volume"])
    return w, sun


def render_settings(w=1080, h=1920, pct=50, samples=16, fps=30, motion_blur=True, shutter=0.5,
                    exposure=0.0, look="AgX - Medium High Contrast"):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.05
    s.cycles.use_denoising = True
    try:
        s.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    s.cycles.max_bounces = 4
    s.cycles.diffuse_bounces = 2
    s.cycles.glossy_bounces = 2
    s.cycles.transmission_bounces = 2
    s.cycles.transparent_max_bounces = 4
    s.cycles.caustics_reflective = False
    s.cycles.caustics_refractive = False
    s.cycles.blur_glossy = 1.0
    s.render.use_persistent_data = True
    s.render.resolution_x = w
    s.render.resolution_y = h
    s.render.resolution_percentage = pct
    s.render.fps = fps
    s.render.use_motion_blur = motion_blur
    s.render.motion_blur_shutter = shutter
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 93
    s.view_settings.view_transform = "AgX"
    try:
        s.view_settings.look = look
    except TypeError:
        pass
    s.view_settings.exposure = exposure
    return s
