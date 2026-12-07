"""Character system v2: detailed stylised Indian characters with shared pose meshes.

Each distinct body pose is modelled once (canonical 1.70 m figure, facing +X, feet at origin) and cached.
A character is an object that reuses the cached mesh and overrides its materials per object
(skin, shirt, trousers, hair...), so crowds of hundreds stay cheap to build and render.
"""
import math
import zlib
import bpy
from mathutils import Vector
import lib

SAREES = [(0.6, 0.04, 0.18), (0.05, 0.4, 0.3), (0.75, 0.35, 0.02), (0.12, 0.2, 0.6), (0.55, 0.1, 0.5), (0.85, 0.55, 0.05)]
SKIN = [(0.30, 0.16, 0.09), (0.24, 0.12, 0.065), (0.36, 0.2, 0.12), (0.18, 0.09, 0.05)]
ROLES = ("skin", "shirt", "pants", "hair", "shoe", "eyew", "iris", "lip", "steel", "bag", "belt",
         "saree", "gold", "bindi", "button", "flower")
_ROLE_MATS = {}
_MESHES = {}
_MATS = {}


def _role(r):
    if r not in _ROLE_MATS or _ROLE_MATS[r].name not in bpy.data.materials:
        _ROLE_MATS[r] = bpy.data.materials.new("ROLE_" + r)
    return _ROLE_MATS[r]


def reset():
    _ROLE_MATS.clear()
    _MESHES.clear()
    _MATS.clear()


def _cap(parts, r, length, loc, role, axis=None, scale=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=20, ring_count=10)
    o = bpy.context.active_object
    o.scale = (1, 1, max(1.0, (length / 2) / r))
    if scale:
        o.scale = (o.scale[0] * scale[0], o.scale[1] * scale[1], o.scale[2] * scale[2])
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if axis is not None:
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = Vector(axis).to_track_quat("Z", "Y")
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    o.data.materials.append(_role(role))
    parts.append(o)
    return o


def _limb(parts, p0, p1, r, role):
    d = p1 - p0
    return _cap(parts, r, d.length + r, (p0 + p1) / 2, role, axis=d)


def _build(key):
    (seated, stride, kurta, beard, reach, tiffin, bag, mouth, style, female, glasses, gesture) = key
    parts = []
    V = lambda a, b, c: Vector((a, b, c))
    shirt_role = "shirt"
    if female:
        kurta = False
    tl = 0.78 if kurta else 0.6
    tz = 1.23 - (0.09 if kurta else 0)
    if female:
        _cap(parts, 0.15, 0.34, V(0, 0, 1.33), shirt_role, scale=(0.66, 0.98, 1.0))["torso"] = 1     # blouse
        _cap(parts, 0.11, 0.26, V(-0.01, 0, 1.12), "skin", scale=(0.6, 0.9, 1.0))["torso"] = 1       # midriff
        _cap(parts, 0.062, 0.36, V(-0.005, 0, 1.43), shirt_role, axis=(0, 1, 0))        # shoulders
    else:
        _cap(parts, 0.165, tl, V(0, 0, tz), shirt_role, scale=(0.62, 1.0, 1.0))
        _cap(parts, 0.15, 0.3, V(0.012, 0, 1.33), shirt_role, scale=(0.7, 1.08, 1.0))    # chest volume
        _cap(parts, 0.07, 0.42, V(-0.005, 0, 1.43), shirt_role, axis=(0, 1, 0))          # shoulders
        _cap(parts, 0.15, 0.22, V(0, 0, 0.92), "pants", scale=(0.66, 1.0, 1.0))         # hips
        if not kurta:
            # collar points, button placket, buttons, chest pocket
            for e in (-1, 1):
                _cap(parts, 0.03, 0.09, V(0.075, e * 0.035, 1.475), shirt_role, axis=(0.5, -e * 0.6, -1), scale=(0.35, 1.0, 1.0))
            _cap(parts, 0.012, 0.42, V(0.103, 0, 1.24), shirt_role, scale=(0.5, 1.0, 1.0))
            for k in range(4):
                bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0075, location=(0.112, 0, 1.42 - k * 0.1), segments=8, ring_count=5)
                bt = bpy.context.active_object
                bt.data.materials.append(_role("button"))
                parts.append(bt)
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0.104, 0.075, 1.35))
            pk = bpy.context.active_object
            pk.scale = (0.012, 0.085, 0.09)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            pk.data.materials.append(_role(shirt_role))
            parts.append(pk)
    if not kurta and not female:
        bpy.ops.mesh.primitive_torus_add(major_radius=0.142, minor_radius=0.01, location=(0, 0, 0.99))
        b = bpy.context.active_object
        b.scale = (0.66, 1.0, 1.0)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        b.data.materials.append(_role("belt"))
        parts.append(b)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.011, location=(0.005, 0, 1.485))
    col = bpy.context.active_object
    col.data.materials.append(_role(shirt_role))
    parts.append(col)
    _cap(parts, 0.044, 0.11, V(0, 0, 1.54), "skin")                                 # neck
    _cap(parts, 0.11, 0.22, V(0.005, 0, 1.66), "skin", scale=(0.93, 0.84, 1.0))     # cranium
    _cap(parts, 0.06, 0.08, V(0.032, 0, 1.607), "skin", scale=(0.95, 1.15, 0.9))    # jaw / chin
    _cap(parts, 0.019, 0.05, V(0.1, 0, 1.643), "skin", axis=(0.35, 0, -1))          # nose
    _cap(parts, 0.017, 0.024, V(0.103, 0, 1.623), "skin", scale=(1.0, 1.2, 0.8))    # nose tip
    for e in (-1, 1):
        _cap(parts, 0.018, 0.047, V(0.0, e * 0.093, 1.652), "skin")                 # ears
        _cap(parts, 0.022, 0.03, V(0.062, e * 0.05, 1.626), "skin")                  # cheeks
        _cap(parts, 0.021, 0.04, V(0.079, e * 0.037, 1.668), "eyew", scale=(0.7, 1.0, 0.82))
        _cap(parts, 0.012, 0.024, V(0.092, e * 0.037, 1.667), "iris")
        _cap(parts, 0.023, 0.044, V(0.078, e * 0.037, 1.678), "skin", scale=(0.72, 1.0, 0.45))  # upper lid
        _cap(parts, 0.0085 if not female else 0.0055, 0.045, V(0.09, e * 0.038, 1.698), "hair",
             axis=(0, 1, 0.12 * e), scale=(0.6, 1.0, 1.0))                                    # brows
    _cap(parts, 0.0075, 0.044, V(0.09, 0, 1.6), "lip", axis=(0, 1, 0))
    for e in (-1, 1):  # slight smile corners
        _cap(parts, 0.005, 0.012, V(0.083, e * 0.024, 1.604), "lip", axis=(0, e, 0.6))
    if mouth:
        _cap(parts, 0.014, 0.028, V(0.09, 0, 1.594), "iris", scale=(0.6, 1.2, 0.7))
    if female:
        _cap(parts, 0.117, 0.21, V(-0.012, 0, 1.712), "hair", scale=(0.98, 0.9, 0.72))   # hair, centre parting
        for e in (-1, 1):
            _cap(parts, 0.05, 0.12, V(-0.01, e * 0.07, 1.66), "hair", scale=(0.8, 0.6, 1.0))
        _cap(parts, 0.07, 0.1, V(-0.115, 0, 1.6), "hair", scale=(0.9, 1.1, 1.0))        # bun
        bpy.ops.mesh.primitive_cylinder_add(radius=0.009, depth=0.003, location=(0.106, 0, 1.712), rotation=(0, math.pi / 2, 0), vertices=12)
        bd = bpy.context.active_object
        bd.data.materials.append(_role("bindi"))
        parts.append(bd)
        for k in range(5):  # flowers (gajra) round the bun
            a = -1.2 + k * 0.6
            _cap(parts, 0.016, 0.02, V(-0.13 + 0.02 * abs(a), math.sin(a) * 0.075, 1.6 + math.cos(a) * 0.05), "flower")
        for e in (-1, 1):  # earrings
            _cap(parts, 0.009, 0.018, V(0.004, e * 0.098, 1.615), "gold")
    elif style == 0:   # side parting with front volume
        _cap(parts, 0.118, 0.2, V(-0.014, 0, 1.718), "hair", scale=(0.97, 0.9, 0.72))
        _cap(parts, 0.07, 0.17, V(0.035, -0.015, 1.75), "hair", axis=(0, 1, 0.2), scale=(0.85, 1.0, 0.6))
    elif style == 1:   # short crop
        _cap(parts, 0.113, 0.2, V(-0.016, 0, 1.712), "hair", scale=(0.96, 0.88, 0.66))
    elif style == 2:   # fuller wavy hair
        _cap(parts, 0.122, 0.21, V(-0.02, 0, 1.72), "hair", scale=(1.0, 0.93, 0.78))
        for e in (-1, 0, 1):
            _cap(parts, 0.045, 0.08, V(0.055, e * 0.045, 1.765), "hair", scale=(1.0, 1.0, 0.7))
    else:              # receding: sides and back only
        _cap(parts, 0.112, 0.18, V(-0.035, 0, 1.69), "hair", scale=(0.9, 0.9, 0.62))
    if beard > 0:
        _cap(parts, 0.072, 0.1, V(0.03 + 0.005 * beard, 0, 1.575 - 0.012 * beard), "hair",
             scale=(0.72 + 0.08 * beard, 0.92, 0.78 + 0.22 * beard))
        _cap(parts, 0.008, 0.05, V(0.095, 0, 1.613), "hair", axis=(0, 1, 0))         # moustache
    elif not female and style in (0, 3):
        _cap(parts, 0.0075, 0.046, V(0.096, 0, 1.613), "hair", axis=(0, 1, 0))       # moustache
    if glasses:
        for e in (-1, 1):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.0028, location=(0.103, e * 0.037, 1.667),
                                             rotation=(0, math.pi / 2, 0), major_segments=20, minor_segments=6)
            g = bpy.context.active_object
            g.data.materials.append(_role("belt"))
            parts.append(g)
            _cap(parts, 0.003, 0.09, V(0.06, e * 0.075, 1.67), "belt", axis=(1, 0, 0))
        _cap(parts, 0.003, 0.025, V(0.107, 0, 1.672), "belt", axis=(0, 1, 0))
    # legs
    for side, ph in ((-1, 1), (1, -1)):
        hip = V(0, side * 0.09, 0.88)
        if seated:
            knee = hip + V(0.46, side * 0.02, 0.0)
            ankle = knee + V(0.04, 0, -0.44)
        else:
            a = math.radians(26 if not female else 14) * stride * ph
            knee = hip + V(math.sin(a) * 0.45, 0, -math.cos(a) * 0.45)
            bend = math.radians(30) * max(0.0, -stride * ph) + math.radians(8) * (1 - abs(stride))
            ka = a - bend
            ankle = knee + V(math.sin(ka) * 0.43, 0, -math.cos(ka) * 0.43)
        if female:
            _limb(parts, hip, knee, 0.09, "saree")
            _limb(parts, knee, ankle, 0.06, "skin")
        elif kurta:
            _limb(parts, hip, knee, 0.085, "pants")
            _limb(parts, knee, ankle, 0.07, "pants")
        else:
            _limb(parts, hip, knee, 0.075, "pants")
            _limb(parts, knee, ankle, 0.06, "pants")
        foot = ankle + V(0.07, 0, -0.035)
        _cap(parts, 0.048, 0.25, foot, "shoe", axis=(1, 0, -0.05), scale=(1.0, 1.15, 1.0))
    # arms
    for side, ph in ((-1, -1), (1, 1)):
        sh0 = V(0, side * 0.215, 1.43)
        if seated:
            el = sh0 + V(0.1, side * 0.03, -0.28)
            wr = el + V(0.27, 0, -0.06)
        elif gesture == 1:   # hands together in front of chest (clap / namaste)
            el = sh0 + V(0.12, side * 0.03, -0.25)
            wr = V(0.3, side * 0.03, 1.3)
        elif gesture == 2 and side == 1:   # blessing hand raised
            el = sh0 + V(0.27, 0.02, 0.05)
            wr = el + V(0.24, -0.03, 0.18)
        elif side == 1 and reach > 0:
            a = math.radians(80) * reach
            el = sh0 + V(math.sin(a) * 0.3, -0.04, -math.cos(a) * 0.3)
            wr = el + V(math.sin(a) * 0.27, -0.04, -math.cos(a) * 0.27)
        else:
            a = math.radians(22) * stride * ph
            el = sh0 + V(math.sin(a) * 0.29, side * 0.035, -math.cos(a) * 0.29)
            b2 = a * 1.3 + 0.2
            wr = el + V(math.sin(b2) * 0.26, side * 0.01, -math.cos(b2) * 0.26)
        _limb(parts, sh0, el, 0.055, "shirt")
        _limb(parts, el, wr, 0.043 if not female else 0.038, "shirt" if kurta else "skin")
        if not kurta:
            _cap(parts, 0.047, 0.05, el + (wr - el) * 0.12, "shirt")  # short sleeve cuff
        hand = wr + (wr - el).normalized() * 0.055
        _cap(parts, 0.04, 0.11, hand, "skin", axis=(wr - el), scale=(0.7, 1.0, 1.0))
        _cap(parts, 0.015, 0.05, hand + V(0.015, side * -0.03, 0.02), "skin", axis=(wr - el) + V(0, -side * 0.5, 0))  # thumb
        if female:
            for k in range(3):  # bangles
                bpy.ops.mesh.primitive_torus_add(major_radius=0.048, minor_radius=0.006, location=wr - (wr - el).normalized() * (0.01 + 0.014 * k),
                                                 major_segments=16, minor_segments=5)
                bg = bpy.context.active_object
                bg.rotation_mode = "QUATERNION"
                bg.rotation_quaternion = (wr - el).to_track_quat("Z", "Y")
                bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
                bg.data.materials.append(_role("gold"))
                parts.append(bg)
        elif side == -1 and not kurta and style in (1, 2):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.047, minor_radius=0.01, location=wr - (wr - el).normalized() * 0.02,
                                             major_segments=16, minor_segments=5)
            wt = bpy.context.active_object
            wt.rotation_mode = "QUATERNION"
            wt.rotation_quaternion = (wr - el).to_track_quat("Z", "Y")
            bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
            wt.data.materials.append(_role("steel"))
            parts.append(wt)
        if tiffin and side == (1 if reach > 0 else -1):
            for k in range(3):
                bpy.ops.mesh.primitive_cylinder_add(radius=0.085, depth=0.07, location=hand + V(0, 0, -0.17 - k * 0.075), vertices=24)
                t = bpy.context.active_object
                t.data.materials.append(_role("steel"))
                parts.append(t)
            _cap(parts, 0.012, 0.2, hand + V(0, 0, -0.08), "steel")
    if bag:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0.0, 0.33, 0.6))
        b = bpy.context.active_object
        b.scale = (0.45, 0.18, 0.32)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        m = b.modifiers.new("bv", "BEVEL")
        m.width = 0.03
        m.segments = 3
        b.data.materials.append(_role("bag"))
        parts.append(b)
    if kurta:
        _cap(parts, 0.16, 0.44, V(0, 0, 0.97), "shirt", scale=(0.72, 1.0, 1.0))
    if female:
        if seated:
            _cap(parts, 0.17, 0.3, V(0.05, 0, 0.93), "saree", scale=(0.8, 1.05, 0.8))
            for side in (-1, 1):
                _cap(parts, 0.1, 0.1, V(0.48, side * 0.08, 0.66), "saree", scale=(1.0, 1.3, 1.5))
        else:
            bpy.ops.mesh.primitive_cone_add(radius1=0.27, radius2=0.14, depth=1.04, location=(0, 0, 0.54), vertices=28)
            sk = bpy.context.active_object
            sk.scale = (0.85, 1.0, 1.0)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            sk.data.materials.append(_role("saree"))
            parts.append(sk)
            bpy.ops.mesh.primitive_torus_add(major_radius=0.265, minor_radius=0.014, location=(0, 0, 0.05), major_segments=28, minor_segments=6)
            hb = bpy.context.active_object
            hb.scale = (0.85, 1.0, 1.0)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            hb.data.materials.append(_role("gold"))
            parts.append(hb)
        # pallu: a ribbon laid on the torso surface from the left shoulder to the right hip
        ells = [((0, 0, 1.33), (0.099, 0.147, 0.17)), ((-0.01, 0, 1.12), (0.066, 0.099, 0.13))]

        def surf_x(y, z):
            best = 0.02
            for (cx, cy, cz), (ax, by, cz2) in ells:
                q = 1 - ((y - cy) / by) ** 2 - ((z - cz) / cz2) ** 2
                if q > 0:
                    best = max(best, cx + ax * math.sqrt(q))
            return best + 0.01
        a0, a1 = Vector((-0.15, 1.47)), Vector((0.11, 1.02))
        dirv = (a1 - a0).normalized()
        nrm = Vector((-dirv.y, dirv.x))
        verts, faces = [], []
        NS, NW = 16, 4
        for i in range(NS + 1):
            c = a0 + (a1 - a0) * (i / NS)
            for j in range(NW + 1):
                q = c + nrm * (-0.06 + 0.12 * j / NW)
                verts.append((surf_x(q.x, q.y), q.x, q.y))
        for i in range(NS):
            for j in range(NW):
                k = i * (NW + 1) + j
                faces.append((k, k + 1, k + NW + 2, k + NW + 1))
        me = bpy.data.meshes.new("pallu")
        me.from_pydata(verts, [], faces)
        rb = bpy.data.objects.new("pallu", me)
        lib.link(rb)
        so = rb.modifiers.new("so", "SOLIDIFY")
        so.thickness = 0.012
        bpy.context.view_layer.objects.active = rb
        bpy.ops.object.modifier_apply(modifier="so")
        rb.data.materials.append(_role("saree"))
        parts.append(rb)
        border = [(surf_x(q.x, q.y) + 0.004, q.x, q.y) for q in (a0 + (a1 - a0) * (i / NS) + nrm * 0.06 for i in range(NS + 1))]
        for i in range(NS):
            _limb(parts, Vector(border[i]), Vector(border[i + 1]), 0.007, "gold")
        _cap(parts, 0.08, 0.55, V(-0.085, -0.15, 1.18), "saree", scale=(0.28, 1.0, 1.0))   # fall down the back

    for p in parts:
        bpy.context.view_layer.objects.active = p
    o = lib.join(parts, "BODY_%d" % len(_MESHES))
    for p in o.data.polygons:
        p.use_smooth = True
    bpy.context.scene.cursor.location = (0, 0, 0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    for m in list(o.modifiers):
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=m.name)
    mesh = o.data
    mesh.name = "BODYMESH_%d" % len(_MESHES)
    bpy.data.objects.remove(o)
    return mesh


def _mesh(**kw):
    key = (bool(kw.get("seated")), round(kw.get("stride", 0.0), 2), bool(kw.get("kurta")), round(kw.get("beard", 0.0), 2),
           round(kw.get("reach", 0.0), 2), bool(kw.get("tiffin")), bool(kw.get("bag")), bool(kw.get("mouth")),
           int(kw.get("style", 0)), bool(kw.get("female")), bool(kw.get("glasses")), int(kw.get("gesture", 0)))
    if key not in _MESHES:
        _MESHES[key] = _build(key)
    return _MESHES[key]


def _mat(role, color):
    k = (role, tuple(round(c, 3) for c in color))
    if k in _MATS:
        return _MATS[k]
    if role == "skin":
        m = lib.principled("skin", color, rough=0.48)
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Subsurface Weight"].default_value = 0.3
        b.inputs["Subsurface Radius"].default_value = (0.9, 0.45, 0.25)
        b.inputs["Subsurface Scale"].default_value = 0.01
    elif role in ("shirt", "pants", "bag", "saree"):
        m = lib.principled(role, color, rough=0.82)
        n, l = m.node_tree.nodes, m.node_tree.links
        b = n["Principled BSDF"]
        b.inputs["Sheen Weight"].default_value = 0.35
        tc = n.new("ShaderNodeTexCoord")
        wv = n.new("ShaderNodeTexWave")
        wv.inputs["Scale"].default_value = 160
        wv.inputs["Distortion"].default_value = 2
        l.new(tc.outputs["Object"], wv.inputs["Vector"])
        bump = n.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.08
        l.new(wv.outputs["Fac"], bump.inputs["Height"])
        l.new(bump.outputs["Normal"], b.inputs["Normal"])
        # folds: low-frequency shading variation
        nz = n.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 9
        l.new(tc.outputs["Object"], nz.inputs["Vector"])
        mix = n.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 0.25
        mix.inputs["A"].default_value = (*color, 1)
        l.new(nz.outputs["Color"], mix.inputs["B"])
        l.new(mix.outputs["Result"], b.inputs["Base Color"])
    elif role == "hair":
        m = lib.principled("hair", color, rough=0.42)
        m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.2
    elif role == "eyew":
        m = lib.principled("eyew", (0.85, 0.83, 0.8), rough=0.15)
    elif role == "iris":
        m = lib.principled("iris", (0.02, 0.012, 0.008), rough=0.05, coat=1.0)
    elif role == "lip":
        m = lib.principled("lip", (color[0] * 0.75, color[1] * 0.55, color[2] * 0.55), rough=0.4)
    elif role == "steel":
        m = lib.principled("steel", (0.8, 0.8, 0.82), rough=0.16, metal=1.0)
    elif role == "gold":
        m = lib.principled("gold", (0.9, 0.62, 0.22), rough=0.25, metal=1.0)
    elif role == "bindi":
        m = lib.principled("bindi", (0.6, 0.0, 0.02), rough=0.3)
    elif role == "button":
        m = lib.principled("button", (0.9, 0.88, 0.82), rough=0.2)
    elif role == "flower":
        m = lib.principled("flower", (0.95, 0.94, 0.88), rough=0.6)
    elif role == "belt":
        m = lib.principled("belt", (0.04, 0.025, 0.015), rough=0.4)
    else:  # shoe
        m = lib.principled("shoe", color, rough=0.4, coat=0.3)
    _MATS[k] = m
    return m


def person(name, loc, shirt=(0.6, 0.45, 0.05), pants=(0.03, 0.035, 0.06), skin=0, heading=0.0, stride=0.0, h=1.7,
           seated=False, beard=0.0, hair=(0.012, 0.009, 0.007), reach=0.0, tiffin=False, kurta=False, bag=False, mouth=False,
           shoe=(0.06, 0.035, 0.02), bagcol=(0.35, 0.16, 0.06), style=None, female=False, glasses=None, gesture=0,
           saree=None):
    rv = zlib.crc32(name.split("_p")[0].encode())
    if style is None:
        style = rv % 4
    if glasses is None:
        glasses = (rv // 7) % 6 == 0
    if female and saree is None:
        saree = SAREES[(rv // 5) % len(SAREES)]
    mesh = _mesh(seated=seated, stride=stride, kurta=kurta, beard=beard, reach=reach, tiffin=tiffin, bag=bag, mouth=mouth,
                 style=style, female=female, glasses=glasses, gesture=gesture)
    o = bpy.data.objects.new(name, mesh)
    lib.link(o)
    sk = SKIN[skin % len(SKIN)]
    cols = {"skin": sk, "shirt": shirt, "pants": pants, "hair": hair, "shoe": shoe, "eyew": (1, 1, 1), "iris": (0, 0, 0),
            "lip": (0.5, 0.12, 0.14) if female else sk, "steel": (1, 1, 1), "bag": bagcol, "belt": (0, 0, 0), "saree": saree or (0.5, 0.1, 0.2),
            "gold": (1, 1, 1), "bindi": (1, 0, 0), "button": (1, 1, 1), "flower": (1, 1, 1)}
    for i, slot in enumerate(o.material_slots):
        role = mesh.materials[i].name.replace("ROLE_", "").split(".")[0]
        slot.link = "OBJECT"
        slot.material = _mat(role, cols.get(role, (0.5, 0.5, 0.5)))
    s = h / 1.7
    o.scale = (s, s, s)
    o.location = loc
    o.rotation_euler.z = heading
    return o


WALK = [math.sin(2 * math.pi * k / 8) for k in range(8)]


def walker(name, path, f0, f1, step_frames=3, **kw):
    """Walking character: 8-phase stride cycle carried by an empty along a straight path."""
    root = bpy.data.objects.new(name, None)
    lib.link(root)
    p0, p1 = Vector(path[0]), Vector(path[1])
    d = p1 - p0
    root.rotation_euler.z = math.atan2(d.y, d.x)
    root.location = p0
    root.keyframe_insert("location", frame=f0)
    root.location = p1
    root.keyframe_insert("location", frame=f1)
    lib._linear(root)
    poses = [person(name + "_p%d" % i, (0, 0, 0), stride=round(sv, 2), **kw) for i, sv in enumerate(WALK)]
    for p in poses:
        p.parent = root
    phase0 = zlib.crc32(name.encode()) % 8
    for f in range(f0 - 1, f1 + 2):
        if f == f0 - 1 or f % step_frames == 0:
            k = (f // step_frames + phase0) % 8
            for i, p in enumerate(poses):
                lib.set_visible(p, f, i == k)
    lib._constant_all(poses)
    return root, poses
