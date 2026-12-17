"""Core helpers: scene reset, materials, fast bmesh primitives, decals, keys."""
import math
import os

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEX = os.path.join(ROOT, "assets", "tex")
FPS = 30


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()
    _IMGS.clear()
    sc = bpy.context.scene
    sc.render.fps = FPS
    return sc


# ------------------------------------------------------------ materials ----
_MATS = {}
_IMGS = {}


def srgb(c):
    """hex or 0-255 tuple or 0-1 tuple -> linear RGBA."""
    if isinstance(c, str):
        c = c.lstrip("#")
        c = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    if max(c[:3]) > 1.0:
        c = tuple(v / 255.0 for v in c[:3])

    def lin(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (lin(c[0]), lin(c[1]), lin(c[2]), 1.0)


def image(name):
    if name not in _IMGS:
        _IMGS[name] = bpy.data.images.load(os.path.join(TEX, name), check_existing=True)
    return _IMGS[name]


def mat(name, color=(0.8, 0.8, 0.8), rough=0.6, metal=0.0, emit=None, strength=0.0,
        tex=None, alpha=False, spec=0.4, coat=0.0, unique=False):
    key = name
    if key in _MATS and not unique:
        return _MATS[key]
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = srgb(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if tex:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = image(tex)
        t.interpolation = "Cubic"
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if alpha:
            nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
            try:
                m.surface_render_method = "DITHERED"
            except Exception:
                pass
        if emit == "tex":
            nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = strength
    if emit is not None and emit != "tex":
        b.inputs["Emission Color"].default_value = srgb(emit)
        b.inputs["Emission Strength"].default_value = strength
    _MATS[key] = m
    return m


def emission_key(m, frame, strength):
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Emission Strength"].keyframe_insert("default_value", frame=frame)


# ----------------------------------------------------------- collections ---
def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


_ACTIVE = [None]


def set_coll(c):
    _ACTIVE[0] = c


def link(ob):
    (_ACTIVE[0] or bpy.context.scene.collection).objects.link(ob)
    return ob


# ------------------------------------------------------------ primitives ---
def empty(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, size=0.2):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = size
    e.location = loc
    e.rotation_euler = rot
    link(e)
    if parent:
        e.parent = parent
    return e


def _obj(name, bm, material, loc, rot, scale, parent, smooth, bevel, bevel_segs):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    if material is not None:
        me.materials.append(material)
    ob.location = loc
    ob.rotation_euler = rot
    ob.scale = scale
    link(ob)
    if parent:
        ob.parent = parent
    if bevel:
        md = ob.modifiers.new("bev", "BEVEL")
        md.width = bevel
        md.segments = bevel_segs
        md.limit_method = "ANGLE"
        md.harden_normals = False
        if not smooth:
            for p in me.polygons:
                p.use_smooth = True
            try:
                me.set_sharp_from_angle(angle=math.radians(35))
            except Exception:
                pass
    return ob


def box(name, size, loc=(0, 0, 0), material=None, rot=(0, 0, 0), parent=None,
        bevel=0.0, bevel_segs=2, smooth=False):
    """size = full dimensions (x, y, z), centred on loc."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    return _obj(name, bm, material, loc, rot, (1, 1, 1), parent, smooth, bevel, bevel_segs)


def sphere(name, radius, loc=(0, 0, 0), material=None, scale=(1, 1, 1), rot=(0, 0, 0),
           parent=None, segs=24, rings=12):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius, calc_uvs=True)
    return _obj(name, bm, material, loc, rot, scale, parent, True, 0, 1)


def cyl(name, r1, r2, depth, loc=(0, 0, 0), material=None, rot=(0, 0, 0), parent=None,
        segs=20, smooth=True, scale=(1, 1, 1), cap=True, base_at_origin=False, bevel=0.0):
    """Cylinder / cone along local Z.  base_at_origin: z from 0 down to -depth."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=segs,
                          radius1=r1, radius2=r2, depth=depth, calc_uvs=True)
    if base_at_origin:
        bmesh.ops.translate(bm, vec=Vector((0, 0, -depth / 2)), verts=bm.verts)
        # r1 is at the bottom (z = -depth) and r2 at the top (z = 0)
    ob = _obj(name, bm, material, loc, rot, scale, parent, smooth, bevel, 2)
    if smooth:
        try:
            ob.data.set_sharp_from_angle(angle=math.radians(40))
        except Exception:
            pass
    return ob


def limb(name, r_top, r_bot, length, material, parent, loc=(0, 0, 0), segs=14):
    """Capsule-ish limb hanging down from its pivot (z 0 .. -length)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=r_bot, radius2=r_top, depth=length)
    bmesh.ops.translate(bm, vec=Vector((0, 0, -length / 2)), verts=bm.verts)
    ob = _obj(name, bm, material, loc, (0, 0, 0), (1, 1, 1), parent, True, 0, 1)
    md = ob.modifiers.new("bev", "BEVEL")
    md.width = min(r_top, r_bot) * 0.8
    md.segments = 3
    md.limit_method = "ANGLE"
    return ob


def plane(name, w, h, loc=(0, 0, 0), material=None, rot=(0, 0, 0), parent=None):
    """Upright plane in local XZ, facing -Y (readable from -Y)."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    v = [bm.verts.new(p) for p in ((-w / 2, 0, -h / 2), (w / 2, 0, -h / 2),
                                    (w / 2, 0, h / 2), (-w / 2, 0, h / 2))]
    f = bm.faces.new(v)
    for loop, co in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = co
    f.normal_update()
    if f.normal.y > 0:
        f.normal_flip()
    return _obj(name, bm, material, loc, rot, (1, 1, 1), parent, False, 0, 1)


def ground_plane(name, w, h, loc=(0, 0, 0), material=None, uv_scale=1.0, parent=None):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    v = [bm.verts.new(p) for p in ((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0),
                                    (w / 2, h / 2, 0), (-w / 2, h / 2, 0))]
    f = bm.faces.new(v)
    for loop, co in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = (co[0] * uv_scale * w / max(w, h), co[1] * uv_scale * h / max(w, h))
    return _obj(name, bm, material, loc, (0, 0, 0), (1, 1, 1), parent, False, 0, 1)


def decal(name, tex, w, h, loc, rot=(0, 0, 0), parent=None, emit=0.0, alpha=True, rough=0.5):
    m = mat("decal_" + tex + ("_e%.2f" % emit if emit else ""), tex=tex, alpha=alpha, rough=rough,
            emit="tex" if emit else None, strength=emit)
    return plane(name, w, h, loc, m, rot, parent)


def join_children(root, name):
    """Merge every mesh under root (recursively) into one mesh for speed."""
    obs = [o for o in root.children_recursive if o.type == "MESH"]
    if not obs:
        return None
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ctx = bpy.context.copy()
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs,
                                   selected_objects=obs):
        bpy.ops.object.convert(target="MESH")
        bpy.ops.object.join()
    j = bpy.context.view_layer.objects.active
    j.name = name
    return j


# ------------------------------------------------------------- animation ---
def key_loc(ob, frame, loc=None):
    if loc is not None:
        ob.location = loc
    ob.keyframe_insert("location", frame=frame)


def key_rot(ob, frame, rot=None):
    if rot is not None:
        ob.rotation_euler = rot
    ob.keyframe_insert("rotation_euler", frame=frame)


def key_scale(ob, frame, s=None):
    if s is not None:
        ob.scale = s
    ob.keyframe_insert("scale", frame=frame)


def linear_keys(ob):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def _fcurves(action):
    try:
        return list(action.fcurves)
    except Exception:
        out = []
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out.extend(cb.fcurves)
        return out


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def look_at_rot(src, dst, roll=0.0):
    d = Vector(dst) - Vector(src)
    q = d.to_track_quat("-Z", "Y")
    e = q.to_euler()
    if roll:
        e.rotate_axis("Z", roll)
    return e


# ---------------------------------------------------------------- camera ---
def camera(name="Cam", lens=35):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36
    cd.clip_start = 0.1
    cd.clip_end = 6000
    cam = bpy.data.objects.new(name, cd)
    link(cam)
    bpy.context.scene.camera = cam
    return cam


def cam_key(cam, frame, pos, target, lens=None, roll=0.0):
    cam.location = pos
    cam.rotation_euler = look_at_rot(pos, target, roll)
    cam.keyframe_insert("location", frame=frame)
    cam.keyframe_insert("rotation_euler", frame=frame)
    if lens is not None:
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=frame)


def cam_path(cam, f0, f1, keys, step=1):
    """keys: list of (t 0..1, pos, target, lens).  Smoothly interpolated, baked per frame."""
    import bisect
    ts = [k[0] for k in keys]
    for f in range(f0, f1 + 1, step):
        t = 0 if f1 == f0 else (f - f0) / (f1 - f0)
        i = max(0, min(len(keys) - 2, bisect.bisect_right(ts, t) - 1))
        a, b = keys[i], keys[i + 1]
        u = 0 if b[0] == a[0] else (t - a[0]) / (b[0] - a[0])
        u = ease(u) if len(keys) == 2 else u * u * (3 - 2 * u) if (i == 0 or i == len(keys) - 2) else u
        pos = lerp(a[1], b[1], u)
        tgt = lerp(a[2], b[2], u)
        lens = a[3] + (b[3] - a[3]) * u
        cam_key(cam, f, pos, tgt, lens)
    linear_keys(cam)
    try:
        linear_keys_data(cam.data)
    except Exception:
        pass


def linear_keys_data(idb):
    ad = idb.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
