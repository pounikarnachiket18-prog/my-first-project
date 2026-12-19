"""Procedural building blocks: materials, lofted meshes, people (empty-rigged), scooter."""
import math
import random

import bpy  # noqa: must precede bmesh in module mode
import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

# --------------------------------------------------------------------------- basics

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 30
    return sc


def link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.05
    e.location = loc
    e.rotation_euler = rot
    link(e)
    if parent:
        e.parent = parent
    return e


def mesh_obj(name, bm, mat=None, parent=None, loc=(0, 0, 0), smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    link(ob)
    if mat:
        me.materials.append(mat)
    ob.location = loc
    if parent:
        ob.parent = parent
    return ob


def box(name, size, loc=(0, 0, 0), mat=None, parent=None, bevel=0.0, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    ob = mesh_obj(name, bm, mat, parent, loc, smooth=False)
    ob.rotation_euler = rot
    if bevel > 0:
        m = ob.modifiers.new("bev", "BEVEL")
        m.width = bevel
        m.segments = 2
    return ob


def cyl(name, r, depth, loc=(0, 0, 0), mat=None, parent=None, rot=(0, 0, 0), verts=24, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    ob = mesh_obj(name, bm, mat, parent, loc, smooth=True)
    ob.rotation_euler = rot
    return ob


def sphere(name, r, loc=(0, 0, 0), mat=None, parent=None, scale=(1, 1, 1), seg=24, rings=12):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    for v in bm.verts:
        v.co.x *= scale[0]
        v.co.y *= scale[1]
        v.co.z *= scale[2]
    return mesh_obj(name, bm, mat, parent, loc)


def torus(name, R, r, loc=(0, 0, 0), mat=None, parent=None, rot=(0, 0, 0), seg=40, rseg=12):
    bm = bmesh.new()
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        ring = []
        for j in range(rseg):
            b = 2 * math.pi * j / rseg
            x = (R + r * math.cos(b)) * math.cos(a)
            y = (R + r * math.cos(b)) * math.sin(a)
            z = r * math.sin(b)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for i in range(seg):
        for j in range(rseg):
            a, b = rings[i], rings[(i + 1) % seg]
            bm.faces.new((a[j], b[j], b[(j + 1) % rseg], a[(j + 1) % rseg]))
    ob = mesh_obj(name, bm, mat, parent, loc)
    ob.rotation_euler = rot
    return ob


def loft(name, rings, mat=None, parent=None, loc=(0, 0, 0), seg=24, cap=True, axis="Z", rot=(0, 0, 0)):
    """rings: list of (t, rx, ry[, cx, cy]) cross-sections (ellipses) stacked along local axis."""
    bm = bmesh.new()
    vrings = []
    for r in rings:
        t, rx, ry = r[0], r[1], r[2]
        cx = r[3] if len(r) > 3 else 0.0
        cy = r[4] if len(r) > 4 else 0.0
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
            if axis == "Z":
                co = (x, y, t)
            elif axis == "Y":
                co = (x, t, y)
            else:
                co = (t, x, y)
            ring.append(bm.verts.new(co))
        vrings.append(ring)
    for k in range(len(vrings) - 1):
        a, b = vrings[k], vrings[k + 1]
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    if cap:
        for ring in (vrings[0], vrings[-1]):
            c = bm.verts.new(sum((v.co for v in ring), Vector()) / len(ring))
            for i in range(seg):
                try:
                    bm.faces.new((ring[i], ring[(i + 1) % seg], c))
                except ValueError:
                    pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_obj(name, bm, mat, parent, loc)
    ob.rotation_euler = rot
    return ob


def keyrot(ob, frame, rot):
    ob.rotation_euler = rot
    ob.keyframe_insert("rotation_euler", frame=frame)


def keyloc(ob, frame, loc):
    ob.location = loc
    ob.keyframe_insert("location", frame=frame)


# --------------------------------------------------------------------------- materials
_MATS = {}


def _p(m):
    return m.node_tree.nodes["Principled BSDF"]


def mat(name, color, rough=0.5, metal=0.0, emit=None, emit_strength=0.0, sss=0.0, coat=0.0, alpha=1.0):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = _p(m)
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Radius"].default_value = (0.9, 0.4, 0.25)
        p.inputs["Subsurface Scale"].default_value = 0.01
    if coat:
        p.inputs["Coat Weight"].default_value = coat
    if emit:
        p.inputs["Emission Color"].default_value = (*emit, 1)
        p.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1:
        p.inputs["Alpha"].default_value = alpha
    _MATS[name] = m
    return m


def noise_color(m, c1, c2, scale=8.0, detail=6.0, bump=0.0, bump_scale=None, coord="Object"):
    nt = m.node_tree
    p = _p(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    nt.links.new(tc.outputs[coord], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*c1, 1)
    ramp.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    if bump:
        nz2 = nt.nodes.new("ShaderNodeTexNoise")
        nz2.inputs["Scale"].default_value = bump_scale or scale * 6
        nz2.inputs["Detail"].default_value = 8
        nt.links.new(tc.outputs[coord], nz2.inputs["Vector"])
        b = nt.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        nt.links.new(nz2.outputs["Fac"], b.inputs["Height"])
        nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    return m


def asphalt():
    if "asphalt" in _MATS:
        return _MATS["asphalt"]
    m = mat("asphalt", (0.05, 0.05, 0.052), rough=0.62)
    noise_color(m, (0.028, 0.028, 0.03), (0.085, 0.083, 0.08), scale=3.0, bump=0.25, bump_scale=180)
    return m


def stripes_mat(name, c1, c2, period=1.0, rough=0.5):
    if name in _MATS:
        return _MATS[name]
    m = mat(name, c1, rough)
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mth = nt.nodes.new("ShaderNodeMath")
    mth.operation = "MULTIPLY"
    mth.inputs[1].default_value = 1.0 / period
    nt.links.new(sep.outputs[0], mth.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath")
    fr.operation = "FRACT"
    nt.links.new(mth.outputs[0], fr.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.5
    nt.links.new(fr.outputs[0], gt.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*c1, 1)
    mix.inputs[7].default_value = (*c2, 1)
    nt.links.new(gt.outputs[0], mix.inputs[0])
    nt.links.new(mix.outputs[2], _p(m).inputs["Base Color"])
    return m


def image_mat(name, path, rough=0.7, emit=0.0):
    m = mat(name, (1, 1, 1), rough)
    nt = m.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path)
    nt.links.new(tex.outputs["Color"], _p(m).inputs["Base Color"])
    if emit:
        nt.links.new(tex.outputs["Color"], _p(m).inputs["Emission Color"])
        _p(m).inputs["Emission Strength"].default_value = emit
    return m


def emissive(name, color, strength):
    return mat(name, (0.0, 0.0, 0.0), 0.5, emit=color, emit_strength=strength)


# --------------------------------------------------------------------------- people
SKINS = [(0.46, 0.29, 0.19), (0.38, 0.23, 0.15), (0.52, 0.34, 0.23), (0.33, 0.2, 0.13), (0.43, 0.27, 0.18), (0.5, 0.32, 0.21)]


class Person:
    """Empty-rigged lofted human, faces +Y. Joints: pelvis, spine, neck, head, sh_L/R, el_L/R, wr_L/R, hip_L/R, kn_L/R, an_L/R."""

    def __init__(self, name, skin, shirt, trousers, shoes=(0.03, 0.025, 0.02), jacket=None, hair=(0.03, 0.025, 0.02),
                 hair_style="short", mustache=False, glasses=False, female=False, belly=1.0, height=1.0, sleeves="full"):
        self.name = name
        s = height
        self.s = s
        n = name
        M = lambda k, c, r=0.6, **kw: mat(f"{n}_{k}", c, r, **kw)
        self.m_skin = mat(f"{n}_skin", skin, 0.48, sss=0.15)
        m_shirt = M("shirt", shirt, 0.75)
        noise_color(m_shirt, tuple(c * 0.88 for c in shirt), shirt, scale=40, bump=0.08, bump_scale=300)
        m_tr = M("trousers", trousers, 0.8)
        m_shoe = M("shoe", shoes, 0.35)
        m_hair = M("hair", hair, 0.45)
        m_dark = mat("eye_dark", (0.01, 0.008, 0.006), 0.2)
        m_white = mat("eye_white", (0.75, 0.72, 0.68), 0.25)
        m_lip = mat(f"{n}_lip", tuple(c * 0.7 for c in skin), 0.4)

        self.root = empty(f"{n}_root")
        J = {}
        J["pelvis"] = empty(f"{n}_pelvis", (0, 0, 0.95 * s), self.root)
        J["spine"] = empty(f"{n}_spine", (0, 0, 0.02 * s), J["pelvis"])
        b = belly
        torso = [(-0.0, 0.15, 0.10), (0.08, 0.15 * b, 0.105 * b), (0.18, 0.155 * b, 0.11 * b), (0.30, 0.16, 0.105),
                 (0.40, 0.175, 0.105), (0.48, 0.185, 0.10), (0.54, 0.175, 0.09), (0.58, 0.12, 0.07), (0.60, 0.06, 0.05)]
        if female:
            torso = [(-0.0, 0.15, 0.10), (0.1, 0.13, 0.09), (0.2, 0.12, 0.085), (0.3, 0.135, 0.1), (0.38, 0.15, 0.105),
                     (0.46, 0.16, 0.09), (0.52, 0.155, 0.08), (0.56, 0.11, 0.065), (0.58, 0.05, 0.045)]
        torso = [(t * s, rx * s, ry * s) for t, rx, ry in torso]
        loft(f"{n}_torso", torso, m_shirt, J["spine"])
        top = torso[-1][0]
        if jacket:
            m_j = M("jacket", jacket, 0.7)
            noise_color(m_j, tuple(c * 0.85 for c in jacket), jacket, scale=60, bump=0.1, bump_scale=400)
            jt = [(t, rx * 1.06 + 0.004, ry * 1.08 + 0.004) for t, rx, ry in torso[:-1]]
            jt[0] = (jt[0][0] - 0.04 * s, jt[0][1], jt[0][2])
            loft(f"{n}_jacket", jt, m_j, J["spine"])
            loft(f"{n}_collar", [(top - 0.025 * s, 0.062 * s, 0.056 * s), (top + 0.03 * s, 0.058 * s, 0.052 * s)], m_j, J["spine"], cap=False)
            gold = mat("button", (0.6, 0.5, 0.3), 0.3, metal=1)
            for k in range(4):
                sphere(f"{n}_btn{k}", 0.008 * s, (0, 0.112 * s * (1 if k < 3 else 1.05) + 0.01, (0.47 - k * 0.11) * s), gold, J["spine"])
        else:
            loft(f"{n}_collar", [(top - 0.02 * s, 0.06 * s, 0.055 * s), (top + 0.025 * s, 0.058 * s, 0.054 * s)], m_shirt, J["spine"], cap=False)
        # hips / trousers
        loft(f"{n}_hips", [(-0.16 * s, 0.155 * s, 0.10 * s), (-0.06 * s, 0.16 * s, 0.105 * s), (0.04 * s, 0.15 * s, 0.10 * s)], m_tr, J["pelvis"])
        box(f"{n}_belt", (0.31 * s, 0.215 * s, 0.03 * s), (0, 0, 0.02 * s), mat("belt", (0.02, 0.015, 0.01), 0.3), J["pelvis"]) if not female else None
        # neck + head
        J["neck"] = empty(f"{n}_neck", (0, 0, top - 0.01 * s), J["spine"])
        loft(f"{n}_neckm", [(0, 0.05 * s, 0.05 * s), (0.09 * s, 0.045 * s, 0.047 * s)], self.m_skin, J["neck"])
        J["head"] = empty(f"{n}_head", (0, 0.01 * s, 0.08 * s), J["neck"])
        hs = s * (0.93 if female else 1.0)
        head = [(0.0, 0.035, 0.04, 0, 0.035), (0.025, 0.055, 0.06, 0, 0.03), (0.06, 0.068, 0.08, 0, 0.018), (0.11, 0.077, 0.095, 0, 0.008),
                (0.16, 0.08, 0.1, 0, 0.0), (0.2, 0.074, 0.092, 0, -0.004), (0.235, 0.052, 0.066, 0, -0.006), (0.252, 0.012, 0.016, 0, -0.006)]
        head = [(t * hs, a * hs, b_ * hs, c * hs, d * hs) for t, a, b_, c, d in head]
        loft(f"{n}_headm", head, self.m_skin, J["head"], seg=28)
        H = lambda *v: tuple(x * hs for x in v)
        for sx in (-1, 1):
            sphere(f"{n}_eye{sx}", 0.0125 * hs, H(sx * 0.033, 0.083, 0.135), m_white, J["head"])
            sphere(f"{n}_iris{sx}", 0.0075 * hs, H(sx * 0.033, 0.093, 0.135), m_dark, J["head"])
            box(f"{n}_brow{sx}", H(0.034, 0.008, 0.007), H(sx * 0.034, 0.094, 0.158), m_hair, J["head"], rot=(0, 0, -sx * 0.08))
            sphere(f"{n}_ear{sx}", 0.022 * hs, H(sx * 0.079, 0.0, 0.125), self.m_skin, J["head"], scale=(0.35, 0.7, 1.1))
        nose = cyl(f"{n}_nose", 0.016 * hs, 0.04 * hs, H(0, 0.105, 0.112), self.m_skin, J["head"], rot=(-1.25, 0, 0), r2=0.006 * hs, verts=12)
        self.mouth = box(f"{n}_mouth", H(0.034, 0.008, 0.008), H(0, 0.091, 0.073), m_lip, J["head"])
        if mustache:
            box(f"{n}_mus", H(0.05, 0.012, 0.012), H(0, 0.097, 0.088), m_hair, J["head"], bevel=0.003)
        if glasses:
            gm = mat("glasses", (0.02, 0.02, 0.02), 0.2, metal=0.6)
            for sx in (-1, 1):
                torus(f"{n}_gl{sx}", 0.021 * hs, 0.0025 * hs, H(sx * 0.034, 0.104, 0.136), gm, J["head"], rot=(math.pi / 2, 0, 0), seg=24, rseg=6)
                cyl(f"{n}_arm{sx}", 0.002 * hs, 0.1 * hs, H(sx * 0.072, 0.055, 0.14), gm, J["head"], rot=(math.pi / 2, 0, 0), verts=6)
            cyl(f"{n}_bridge", 0.002 * hs, 0.026 * hs, H(0, 0.106, 0.14), gm, J["head"], rot=(0, math.pi / 2, 0), verts=6)
        if hair_style:
            hr = [(t * 1.0, rx * 1.07 + 0.004, ry * 1.07 + 0.004, cx, cy) for t, rx, ry, cx, cy in head[3:]]
            ob = loft(f"{n}_hair", hr, m_hair, J["head"], seg=28)
            me = ob.data
            bm = bmesh.new()
            bm.from_mesh(me)
            dele = []
            for v in bm.verts:
                z, y = v.co.z / hs, v.co.y / hs
                lim = 0.175 if hair_style == "short" else 0.2
                if hair_style == "receding":
                    lim = 0.215
                if y > 0.02 and z < lim + 0.01 * (1 - y * 8):
                    dele.append(v)
                elif z < 0.12 and abs(v.co.x / hs) > 0.0 and y > -0.02:
                    dele.append(v)
            bmesh.ops.delete(bm, geom=dele, context="VERTS")
            bm.to_mesh(me)
            bm.free()
            for p in me.polygons:
                p.use_smooth = True
            if hair_style == "receding":
                ob.scale = (1, 1, 1)
        if female:
            # ponytail below helmet line
            loft(f"{n}_pony", [(0, 0.03, 0.035), (-0.08, 0.035, 0.03), (-0.18, 0.025, 0.02), (-0.24, 0.008, 0.008)], m_hair,
                 J["head"], loc=H(0, -0.085, 0.09), rot=(-0.35, 0, 0))
        # arms
        sw = (0.165 if female else 0.19) * s
        sz = top - 0.06 * s
        arm_m = m_shirt if sleeves == "full" else self.m_skin
        for side, sx in (("L", -1), ("R", 1)):
            sh = J[f"sh_{side}"] = empty(f"{n}_sh_{side}", (sx * sw, 0, sz), J["spine"])
            loft(f"{n}_ua_{side}", [(0.03 * s, 0.05 * s, 0.05 * s), (0, 0.052 * s, 0.05 * s), (-0.15 * s, 0.045 * s, 0.043 * s), (-0.29 * s, 0.038 * s, 0.037 * s), (-0.31 * s, 0.02 * s, 0.02 * s)],
                 m_shirt, sh)
            el = J[f"el_{side}"] = empty(f"{n}_el_{side}", (0, 0, -0.29 * s), sh)
            loft(f"{n}_fa_{side}", [(0.02 * s, 0.038 * s, 0.037 * s), (-0.1 * s, 0.037 * s, 0.034 * s), (-0.25 * s, 0.03 * s, 0.026 * s), (-0.265 * s, 0.015 * s, 0.015 * s)],
                 arm_m if sleeves == "full" else self.m_skin, el)
            if sleeves == "full":
                loft(f"{n}_wrist_{side}", [(-0.235 * s, 0.026 * s, 0.022 * s), (-0.27 * s, 0.025 * s, 0.021 * s)], self.m_skin, el)
            wr = J[f"wr_{side}"] = empty(f"{n}_wr_{side}", (0, 0, -0.265 * s), el)
            loft(f"{n}_hand_{side}", [(0, 0.027 * s, 0.017 * s), (-0.05 * s, 0.042 * s, 0.017 * s), (-0.1 * s, 0.038 * s, 0.014 * s), (-0.13 * s, 0.02 * s, 0.01 * s)],
                 self.m_skin, wr)
            sphere(f"{n}_thumb_{side}", 0.012 * s, (-sx * 0.035 * s, 0.012 * s, -0.045 * s), self.m_skin, wr, scale=(1, 1, 2.2))
        # legs
        for side, sx in (("L", -1), ("R", 1)):
            hp = J[f"hip_{side}"] = empty(f"{n}_hip_{side}", (sx * 0.085 * s, 0, -0.08 * s), J["pelvis"])
            loft(f"{n}_th_{side}", [(0.05 * s, 0.08 * s, 0.085 * s), (0, 0.08 * s, 0.085 * s), (-0.22 * s, 0.065 * s, 0.07 * s), (-0.44 * s, 0.055 * s, 0.057 * s), (-0.46 * s, 0.03 * s, 0.03 * s)],
                 m_tr, hp)
            kn = J[f"kn_{side}"] = empty(f"{n}_kn_{side}", (0, 0, -0.44 * s), hp)
            loft(f"{n}_sh_{side}m", [(0.03 * s, 0.055 * s, 0.057 * s), (-0.15 * s, 0.05 * s, 0.054 * s), (-0.40 * s, 0.045 * s, 0.045 * s), (-0.42 * s, 0.03 * s, 0.03 * s)],
                 m_tr, kn)
            an = J[f"an_{side}"] = empty(f"{n}_an_{side}", (0, 0, -0.42 * s), kn)
            loft(f"{n}_foot_{side}", [(-0.05 * s, 0.03 * s, 0.025 * s, 0, -0.06 * s), (0.0, 0.045 * s, 0.04 * s, 0, -0.035 * s), (0.08 * s, 0.047 * s, 0.035 * s, 0, -0.04 * s), (0.17 * s, 0.035 * s, 0.025 * s, 0, -0.05 * s), (0.2 * s, 0.02 * s, 0.015 * s, 0, -0.055 * s)],
                 m_shoe, an, axis="Y")
        self.J = J

    # ---- posing helpers
    def key(self, frame, **rots):
        for j, r in rots.items():
            keyrot(self.J[j], frame, r)

    def sit(self, frame, seat_h=0.47, recline=0.0):
        self.J["pelvis"].location = (0, -0.05, seat_h + 0.06)
        self.J["pelvis"].keyframe_insert("location", frame=frame)
        self.key(frame, hip_L=(1.5 + recline, 0.05, 0), hip_R=(1.5 + recline, -0.05, 0), kn_L=(-1.45 - recline * 0.5, 0, 0),
                 kn_R=(-1.45 - recline * 0.5, 0, 0), an_L=(0, 0, 0), an_R=(0, 0, 0), spine=(-recline, 0, 0))

    def stand(self, frame):
        self.J["pelvis"].location = (0, 0, 0.95 * self.s)
        self.J["pelvis"].keyframe_insert("location", frame=frame)
        self.key(frame, hip_L=(0, 0, 0.03), hip_R=(0, 0, -0.03), kn_L=(0, 0, 0), kn_R=(0, 0, 0))


# --------------------------------------------------------------------------- two bone IK

def ik2(root_world, target_world, parent_mw, a, b, pole_world):
    """Return (shoulder euler in parent space, elbow X angle) for a limb hanging along local -Z."""
    pinv = parent_mw.to_3x3().inverted()
    d = pinv @ (target_world - root_world)
    pole = (pinv @ pole_world).normalized()
    L = min(d.length, (a + b) * 0.999)
    dn = d.normalized()
    cos_a = (a * a + L * L - b * b) / (2 * a * L)
    alpha = math.acos(max(-1, min(1, cos_a)))
    # component of pole perpendicular to d
    perp = (pole - dn * pole.dot(dn)).normalized()
    u = (dn * math.cos(alpha) + perp * math.sin(alpha)).normalized()  # upper arm dir
    elbow = u * a
    f = (d - elbow).normalized() if (d - elbow).length > 1e-6 else dn
    # local frame: -Z = u ; +Y = forearm bend direction perpendicular to u
    z = -u
    y = (f - u * f.dot(u))
    if y.length < 1e-6:
        y = perp
    y.normalize()
    # elbow bends toward +Y with +X rotation  => forearm dir = rot about X of (0,0,-1)
    x = y.cross(z).normalized()
    y = z.cross(x).normalized()
    R = Matrix((x, y, z)).transposed()
    cos_e = max(-1, min(1, u.dot(f)))
    return R.to_euler("XYZ"), math.acos(cos_e)


# --------------------------------------------------------------------------- scooter

class Scooter:
    """Modern Indian scooter. root: position + yaw; lean: roll/pitch about ground; steer: front assembly."""

    def __init__(self, name="scooty", paint=(0.62, 0.03, 0.04)):
        n = name
        m_paint = mat("paint", paint, 0.28, coat=1.0)
        m_dark = mat("sc_dark", (0.03, 0.03, 0.035), 0.55)
        m_grey = mat("sc_grey", (0.18, 0.18, 0.19), 0.4, metal=0.3)
        m_chrome = mat("chrome", (0.85, 0.85, 0.87), 0.12, metal=1.0)
        m_tyre = mat("tyre", (0.02, 0.02, 0.02), 0.85)
        m_seat = mat("seat", (0.025, 0.02, 0.018), 0.45)
        self.m_ind_L = mat("ind_L", (0.7, 0.3, 0.02), 0.2, emit=(1.0, 0.38, 0.0), emit_strength=0.0)
        m_ind_off = mat("ind_off", (0.45, 0.22, 0.03), 0.2)
        m_head = emissive("headlamp", (1.0, 0.97, 0.9), 40.0)
        m_tail = mat("taillamp", (0.4, 0.0, 0.0), 0.2, emit=(1, 0.02, 0.01), emit_strength=6.0)
        self.root = empty(f"{n}_root")
        self.lean = empty(f"{n}_lean", parent=self.root)
        self.lean.rotation_mode = "YXZ"
        L = self.lean
        R = 0.265
        self.R = R
        self.wb = 1.28
        # rear wheel
        self.rw = empty(f"{n}_rw", (0, -0.64, R), L)
        self.rw.rotation_mode = "XYZ"
        self._wheel("r", self.rw, m_tyre, m_grey, m_chrome)
        # rear body (lofted along Y)
        rb = [(-0.93, 0.08, 0.06, 0, 0.62), (-0.88, 0.15, 0.14, 0, 0.6), (-0.7, 0.19, 0.2, 0, 0.56), (-0.4, 0.21, 0.23, 0, 0.53), (-0.1, 0.2, 0.22, 0, 0.52),
              (0.12, 0.17, 0.18, 0, 0.52), (0.2, 0.13, 0.12, 0, 0.54)]
        loft(f"{n}_rear", rb, m_paint, L, axis="Y", seg=32)
        loft(f"{n}_seat", [(-0.78, 0.1, 0.03, 0, 0.78), (-0.7, 0.16, 0.06, 0, 0.8), (-0.3, 0.17, 0.07, 0, 0.8), (0.0, 0.16, 0.065, 0, 0.79), (0.08, 0.1, 0.03, 0, 0.78)],
             m_seat, L, axis="Y", seg=24)
        box(f"{n}_grabrail", (0.3, 0.05, 0.03), (0, -0.86, 0.79), m_grey, L, bevel=0.01)
        box(f"{n}_tail", (0.16, 0.04, 0.05), (0, -0.93, 0.66), m_tail, L, bevel=0.01)
        box(f"{n}_plate", (0.2, 0.01, 0.1), (0, -0.95, 0.5), mat("plate", (0.9, 0.9, 0.85), 0.4), L)
        box(f"{n}_ind_RL", (0.05, 0.04, 0.03), (-0.14, -0.93, 0.64), self.m_ind_L, L, bevel=0.006)
        box(f"{n}_ind_RR", (0.05, 0.04, 0.03), (0.14, -0.93, 0.64), m_ind_off, L, bevel=0.006)
        # engine/swingarm
        box(f"{n}_engine", (0.12, 0.5, 0.16), (0.12, -0.5, 0.3), m_grey, L, bevel=0.03)
        cyl(f"{n}_muffler", 0.05, 0.45, (0.17, -0.62, 0.24), m_chrome, L, rot=(math.pi / 2, 0, 0))
        # floorboard
        box(f"{n}_floor", (0.34, 0.5, 0.06), (0, 0.18, 0.34), m_dark, L, bevel=0.02)
        box(f"{n}_floorside", (0.36, 0.52, 0.08), (0, 0.18, 0.28), m_paint, L, bevel=0.02)
        # front leg shield / apron (fixed to frame)
        loft(f"{n}_apron", [(0.3, 0.2, 0.08, 0, 0.5), (0.65, 0.19, 0.075, 0, 0.53), (0.95, 0.16, 0.065, 0, 0.56), (1.05, 0.11, 0.05, 0, 0.57), (1.1, 0.06, 0.03, 0, 0.57)],
             m_paint, L, seg=28)
        box(f"{n}_apronin", (0.3, 0.02, 0.6), (0, 0.48, 0.68), m_dark, L, bevel=0.02)
        # steering assembly
        self.steer = empty(f"{n}_steer", (0, 0.62, 0), L)
        S = self.steer
        self.fw = empty(f"{n}_fw", (0, 0.02, R), S)
        self.fw.rotation_mode = "XYZ"
        self._wheel("f", self.fw, m_tyre, m_grey, m_chrome)
        loft(f"{n}_fender", [(-0.2, 0.08, 0.0, 0, 0.0), (0.0, 0.085, 0.0, 0, 0.0)], m_paint, S, cap=True) if False else None
        fen = torus(f"{n}_fender", 0.30, 0.07, (0, 0.02, R), m_paint, S, rot=(0, math.pi / 2, 0), seg=32, rseg=10)
        fen.scale = (1.0, 1, 0.9)
        # cut lower half of fender
        bm = bmesh.new(); bm.from_mesh(fen.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < -0.02 or v.co.z < -0.35 or (v.co.x < 0.12 and v.co.z > 0.18)], context="VERTS")
        bm.to_mesh(fen.data); bm.free()
        for sx in (-1, 1):
            cyl(f"{n}_fork{sx}", 0.022, 0.5, (sx * 0.08, 0.0, 0.5), m_grey, S)
        cyl(f"{n}_column", 0.03, 0.35, (0, -0.05, 0.92), m_dark, S)
        # handlebar cowl with headlamp + front indicators
        loft(f"{n}_cowl", [(-0.12, 0.08, 0.05, 0, 1.0), (-0.05, 0.2, 0.08, 0, 1.03), (0.05, 0.22, 0.085, 0, 1.04), (0.12, 0.16, 0.06, 0, 1.03), (0.16, 0.06, 0.03, 0, 1.02)],
             m_paint, S, axis="Y", seg=28)
        cyl(f"{n}_lamp", 0.065, 0.02, (0, 0.165, 1.035), m_head, S, rot=(math.pi / 2, 0, 0))
        cyl(f"{n}_bar", 0.012, 0.66, (0, -0.02, 1.07), m_dark, S, rot=(0, math.pi / 2, 0), verts=12)
        for sx in (-1, 1):
            cyl(f"{n}_grip{sx}", 0.02, 0.12, (sx * 0.30, -0.02, 1.07), m_seat, S, rot=(0, math.pi / 2, 0), verts=12)
            cyl(f"{n}_mstem{sx}", 0.006, 0.22, (sx * 0.2, -0.04, 1.17), m_chrome, S, rot=(0, sx * 0.3, 0), verts=8)
            sphere(f"{n}_mirror{sx}", 0.055, (sx * 0.24, -0.04, 1.28), m_dark, S, scale=(1.2, 0.3, 0.8))
        self.ind_FL = sphere(f"{n}_ind_FL", 0.032, (-0.2, 0.08, 1.03), self.m_ind_L, S, scale=(1.3, 1.0, 0.7))
        sphere(f"{n}_ind_FR", 0.032, (0.2, 0.08, 1.03), m_ind_off, S, scale=(1.3, 1.0, 0.7))
        # front indicator light (real light for glow on surroundings)
        ld = bpy.data.lights.new(f"{n}_indlight", "POINT")
        ld.color = (1.0, 0.5, 0.05)
        ld.energy = 0.0
        ld.shadow_soft_size = 0.03
        self.ind_light = bpy.data.objects.new(f"{n}_indlight", ld)
        link(self.ind_light)
        self.ind_light.parent = S
        self.ind_light.location = (-0.24, 0.12, 1.03)
        ld2 = bpy.data.lights.new(f"{n}_indlight_r", "POINT")
        ld2.color = (1.0, 0.5, 0.05); ld2.energy = 0.0; ld2.shadow_soft_size = 0.03
        self.ind_light_r = bpy.data.objects.new(f"{n}_indlight_r", ld2)
        link(self.ind_light_r); self.ind_light_r.parent = L; self.ind_light_r.location = (-0.16, -0.98, 0.64)
        # headlight beam
        hl = bpy.data.lights.new(f"{n}_beam", "SPOT")
        hl.energy = 260
        hl.spot_size = math.radians(55)
        hl.spot_blend = 0.6
        hl.color = (1.0, 0.95, 0.85)
        hl.shadow_soft_size = 0.05
        beam = bpy.data.objects.new(f"{n}_beam", hl)
        link(beam)
        beam.parent = S
        beam.location = (0, 0.2, 1.03)
        beam.rotation_euler = (math.radians(80), 0, 0)  # spot points -Z; tilt to +Y and slightly down
        self.beam = beam
        # rider attachment frames (in lean space)
        self.seat_pt = Vector((0, -0.28, 0.83))
        self.grip_L = (S, Vector((-0.30, -0.02, 1.07)))
        self.grip_R = (S, Vector((0.30, -0.02, 1.07)))
        self.foot_L = Vector((-0.1, 0.22, 0.38))
        self.foot_R = Vector((0.1, 0.22, 0.38))

    def _wheel(self, tag, parent, m_tyre, m_grey, m_chrome):
        n = f"scooty_{tag}"
        torus(f"{n}_tyre", 0.195, 0.07, (0, 0, 0), m_tyre, parent, rot=(0, math.pi / 2, 0), seg=40, rseg=14)
        cyl(f"{n}_rim", 0.15, 0.08, (0, 0, 0), m_grey, parent, rot=(0, math.pi / 2, 0), verts=32)
        for k in range(5):
            box(f"{n}_spoke{k}", (0.09, 0.03, 0.24), (0, 0, 0), m_chrome, parent, rot=(k * 2 * math.pi / 5, 0, 0)).scale = (1, 1, 1)
        cyl(f"{n}_hub", 0.05, 0.1, (0, 0, 0), m_chrome, parent, rot=(0, math.pi / 2, 0), verts=16)
        if tag == "f":
            cyl(f"{n}_disc", 0.11, 0.008, (-0.05, 0, 0), m_chrome, parent, rot=(0, math.pi / 2, 0), verts=32)
