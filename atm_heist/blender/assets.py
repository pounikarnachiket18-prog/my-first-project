"""ATM-heist asset library (shared by every phase).

Materials and builders for: charcoal + mustard ATM interior, charcoal steel
cash box, Indian ₹500/₹200 notes and bundles, crowbar, purple security ink.
Units are metres. Scene origin = centre of the cash box footprint on the
ATM shelf.
"""
import math
import os
import random

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "textures")

# ---------------------------------------------------------------- palette
CHARCOAL = (0.045, 0.047, 0.05, 1)       # ATM interior walls
CHARCOAL_DARK = (0.018, 0.019, 0.021, 1)
MUSTARD = (0.62, 0.40, 0.035, 1)          # #D4A72C-ish in linear
BOX_STEEL = (0.68, 0.16, 0.015, 1)        # cash box: orange painted steel
INK_PURPLE = (0.26, 0.004, 0.50, 1)
GROUND_TAN = (0.33, 0.165, 0.06, 1)

# cash box dimensions (outer, metres)
BOX_W, BOX_D, BOX_H = 0.48, 0.30, 0.25
WALL = 0.008
LID_T = 0.018
LID_SKIRT = 0.028
A_MAXZ = BOX_H - 0.016  # loose notes stay under the closed lid
NOTE_500 = (0.150, 0.066)
NOTE_200 = (0.146, 0.066)
BUNDLE_T = 0.0105  # 100 notes


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


# ---------------------------------------------------------------- helpers
def _nodes(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    return nt, out


def _img(path, non_color=False):
    img = bpy.data.images.load(path, check_existing=True)
    if non_color:
        img.colorspace_settings.name = "Non-Color"
    return img


def principled(name, color, metallic=0.0, rough=0.5, coat=0.0, noise_rough=0.0, scale=40.0):
    mat = bpy.data.materials.new(name)
    nt, out = _nodes(mat)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = color
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    if noise_rough:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = scale
        nz.inputs["Detail"].default_value = 8
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = rough - noise_rough
        mr.inputs["To Max"].default_value = rough + noise_rough
        nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.04
        nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs[0])
    return mat


def steel_material(name="BoxSteel"):
    """Orange painted steel (cash box) with an X-ray wipe input.

    Node 'XRAY' (Value) = world-X threshold: x < XRAY -> see-through glass
    with glowing edges; x >= XRAY -> solid steel. -1 = fully solid.
    """
    mat = bpy.data.materials.new(name)
    nt, out = _nodes(mat)
    L = nt.links
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = BOX_STEEL
    b.inputs["Metallic"].default_value = 0.3
    b.inputs["Roughness"].default_value = 0.36
    b.inputs["Anisotropic"].default_value = 0.2
    b.inputs["Coat Weight"].default_value = 0.3
    b.inputs["Coat Roughness"].default_value = 0.2
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # brushed streaks
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.0, 260.0, 260.0)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 6
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.28
    mr.inputs["To Max"].default_value = 0.46
    L.new(nz.outputs["Fac"], mr.inputs["Value"])
    L.new(mr.outputs["Result"], b.inputs["Roughness"])
    # large-scale smudges tint
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 9.0
    L.new(tc.outputs["Object"], nz2.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.58, 0.13, 0.012, 1)
    cr.color_ramp.elements[1].color = (0.74, 0.19, 0.02, 1)
    L.new(nz2.outputs["Fac"], cr.inputs["Fac"])
    L.new(cr.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.025
    L.new(nz.outputs["Fac"], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], b.inputs["Normal"])

    _xray_mix(nt, b.outputs[0], out, glass=True)
    return mat


def _xray_mix(nt, solid_socket, out, glass):
    L = nt.links
    x = nt.nodes.new("ShaderNodeValue")
    x.name = x.label = "XRAY"
    x.outputs[0].default_value = -1.0
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    L.new(geo.outputs["Position"], sep.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    L.new(sep.outputs[0], lt.inputs[0])
    L.new(x.outputs[0], lt.inputs[1])
    # bright scan line at the wipe boundary
    d = nt.nodes.new("ShaderNodeMath")
    d.operation = "SUBTRACT"
    L.new(sep.outputs[0], d.inputs[0])
    L.new(x.outputs[0], d.inputs[1])
    ab = nt.nodes.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    L.new(d.outputs[0], ab.inputs[0])
    line = nt.nodes.new("ShaderNodeMath")
    line.operation = "LESS_THAN"
    line.inputs[1].default_value = 0.0035
    L.new(ab.outputs[0], line.inputs[0])

    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    if glass:
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (1.0, 0.72, 0.18, 1)
        em.inputs["Strength"].default_value = 0.10
        g = nt.nodes.new("ShaderNodeMixShader")
        g.inputs[0].default_value = 0.12
        L.new(tr.outputs[0], g.inputs[1])
        L.new(em.outputs[0], g.inputs[2])
        see = g.outputs[0]
    else:
        see = tr.outputs[0]
    m = nt.nodes.new("ShaderNodeMixShader")
    L.new(lt.outputs[0], m.inputs[0])
    L.new(solid_socket, m.inputs[1])
    L.new(see, m.inputs[2])
    em2 = nt.nodes.new("ShaderNodeEmission")
    em2.inputs["Color"].default_value = (1.0, 0.85, 0.45, 1)
    em2.inputs["Strength"].default_value = 6.0
    m2 = nt.nodes.new("ShaderNodeMixShader")
    L.new(line.outputs[0], m2.inputs[0])
    L.new(m.outputs[0], m2.inputs[1])
    L.new(em2.outputs[0], m2.inputs[2])
    L.new(m2.outputs[0], out.inputs[0])


def xray_edge_material():
    """Glowing outline tubes: visible only where x < XRAY."""
    mat = bpy.data.materials.new("XrayEdge")
    nt, out = _nodes(mat)
    L = nt.links
    x = nt.nodes.new("ShaderNodeValue")
    x.name = x.label = "XRAY"
    x.outputs[0].default_value = -1.0
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    L.new(geo.outputs["Position"], sep.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    L.new(sep.outputs[0], lt.inputs[0])
    L.new(x.outputs[0], lt.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.78, 0.30, 1)
    em.inputs["Strength"].default_value = 3.5
    m = nt.nodes.new("ShaderNodeMixShader")
    L.new(lt.outputs[0], m.inputs[0])
    L.new(tr.outputs[0], m.inputs[1])
    L.new(em.outputs[0], m.inputs[2])
    L.new(m.outputs[0], out.inputs[0])
    return mat


def set_xray(value):
    for mat in bpy.data.materials:
        if mat.use_nodes and "XRAY" in mat.node_tree.nodes:
            mat.node_tree.nodes["XRAY"].outputs[0].default_value = value


def key_xray(value, frame):
    for mat in bpy.data.materials:
        if mat.use_nodes and "XRAY" in mat.node_tree.nodes:
            s = mat.node_tree.nodes["XRAY"].outputs[0]
            s.default_value = value
            s.keyframe_insert("default_value", frame=frame)


def note_material(denom, side):
    mat = bpy.data.materials.new(f"INR{denom}_{side}")
    nt, out = _nodes(mat)
    L = nt.links
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = 0.62
    b.inputs["Sheen Weight"].default_value = 0.25
    b.inputs["Subsurface Weight"].default_value = 0.0
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = _img(os.path.join(TEX, f"inr{denom}_{side}.png"))
    t.interpolation = "Smart"
    uv = nt.nodes.new("ShaderNodeUVMap")
    if side == "back":  # seen from below: mirror U so the print reads correctly
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Location"].default_value = (1, 0, 0)
        mp.inputs["Scale"].default_value = (-1, 1, 1)
        L.new(uv.outputs[0], mp.inputs["Vector"])
        L.new(mp.outputs[0], t.inputs[0])
    else:
        L.new(uv.outputs[0], t.inputs[0])
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Value"].default_value = 0.78
    hsv.inputs["Saturation"].default_value = 1.25
    L.new(t.outputs[0], hsv.inputs["Color"])
    L.new(hsv.outputs[0], b.inputs["Base Color"])
    # paper fibre bump
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 900
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    L.new(nz.outputs["Fac"], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], b.inputs["Normal"])
    # thin paper: let light through a little
    tl = nt.nodes.new("ShaderNodeBsdfTranslucent")
    L.new(hsv.outputs[0], tl.inputs["Color"])
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = 0.08
    L.new(b.outputs[0], mx.inputs[1])
    L.new(tl.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs[0])
    return mat


def ink_material():
    mat = bpy.data.materials.new("PurpleSecurityInk")
    nt, out = _nodes(mat)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = INK_PURPLE
    b.inputs["Roughness"].default_value = 0.12
    b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Coat Roughness"].default_value = 0.05
    b.inputs["Subsurface Weight"].default_value = 0.1
    b.inputs["Subsurface Radius"].default_value = (0.5, 0.05, 0.9)
    b.inputs["Subsurface Scale"].default_value = 0.01
    nt.links.new(b.outputs[0], out.inputs[0])
    return mat


# ---------------------------------------------------------------- geometry
def cube(name, size, loc, mat=None, bevel=0.0, segs=2, parent=None, coll=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        m = o.modifiers.new("Bevel", "BEVEL")
        m.width = bevel
        m.segments = segs
        m.limit_method = "ANGLE"
    if mat:
        o.data.materials.append(mat)
    if parent:
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    if coll:
        for c in o.users_collection:
            c.objects.unlink(o)
        coll.objects.link(o)
    return o


def collection(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c


def poly_wall(name, pts2d, z0, z1, thick, mat, coll):
    """Extruded wall along a 2D polyline (x,y) between heights z0..z1."""
    verts, faces = [], []
    for i in range(len(pts2d) - 1):
        a, b = Vector((*pts2d[i], 0)), Vector((*pts2d[i + 1], 0))
        d = (b - a).normalized()
        n = Vector((-d.y, d.x, 0)) * thick
        base = len(verts)
        for p in (a, b, b + n, a + n):
            verts.append((p.x, p.y, z0))
        for p in (a, b, b + n, a + n):
            verts.append((p.x, p.y, z1))
        faces += [(base, base + 1, base + 5, base + 4), (base + 1, base + 2, base + 6, base + 5),
                  (base + 2, base + 3, base + 7, base + 6), (base + 3, base, base + 4, base + 7),
                  (base + 4, base + 5, base + 6, base + 7), (base, base + 3, base + 2, base + 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(mat)
    coll.objects.link(o)
    return o


def strip(name, a, b, w, t, mat, coll, z_up=True):
    """Raised trim strip from point a to b (3D), width w, thickness t."""
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2
    length = (b - a).length
    bpy.ops.mesh.primitive_cube_add(size=1, location=mid)
    o = bpy.context.active_object
    o.name = name
    o.scale = (w, t, length)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((b - a).normalized())
    bpy.ops.object.transform_apply(scale=True, rotation=False)
    m = o.modifiers.new("Bevel", "BEVEL")
    m.width = min(w, t) * 0.35
    m.segments = 2
    o.data.materials.append(mat)
    for c in o.users_collection:
        c.objects.unlink(o)
    coll.objects.link(o)
    return o


def build_atm_interior():
    """Cash compartment of the mustard/charcoal ATM, opened from the front."""
    coll = collection("ATM_Interior")
    wall = principled("ATM_Charcoal", CHARCOAL, metallic=0.35, rough=0.42, noise_rough=0.08, scale=6)
    trim = principled("ATM_Trim", (0.07, 0.072, 0.078, 1), metallic=0.6, rough=0.3)
    mustard = principled("ATM_Mustard", MUSTARD, metallic=0.2, rough=0.35, coat=0.3)
    chrome = principled("ATM_Chrome", (0.75, 0.75, 0.75, 1), metallic=1.0, rough=0.18)
    dark = principled("ATM_DarkPanel", CHARCOAL_DARK, metallic=0.3, rough=0.5)

    BACK_Y, FRONT_Y, SIDE_X, CH = 0.28, -0.20, 0.42, 0.15
    TOP = 1.05
    # back + chamfers + side walls (inner surface faces the box)
    pts = [(-SIDE_X, FRONT_Y - 0.3), (-SIDE_X, BACK_Y - CH), (-SIDE_X + CH * 1.1, BACK_Y),
           (SIDE_X - CH * 1.1, BACK_Y), (SIDE_X, BACK_Y - CH), (SIDE_X, FRONT_Y - 0.3)]
    poly_wall("ATM_Walls", pts, -0.0, TOP, -0.03, wall, coll)
    # shelf (compartment floor) with chrome front lip and mustard trim line
    cube("ATM_Shelf", (2 * SIDE_X + 0.1, BACK_Y - FRONT_Y + 0.05, 0.04), (0, (BACK_Y + FRONT_Y) / 2 + 0.02, -0.02), wall, bevel=0.003, coll=coll)
    cube("ATM_Lip", (2 * SIDE_X + 0.1, 0.022, 0.016), (0, FRONT_Y - 0.004, -0.004), chrome, bevel=0.005, coll=coll)
    cube("ATM_LipMustard", (2 * SIDE_X + 0.1, 0.006, 0.010), (0, FRONT_Y - 0.016, -0.026), mustard, bevel=0.002, coll=coll)
    # front fascia below the shelf, recessed plinth, mustard kick strip
    cube("ATM_Fascia", (2 * SIDE_X + 0.2, 0.04, 0.20), (0, FRONT_Y + 0.01, -0.13), wall, bevel=0.004, coll=coll)
    cube("ATM_Plinth", (2 * SIDE_X + 0.2, 0.04, 0.09), (0, FRONT_Y + 0.05, -0.275), dark, bevel=0.003, coll=coll)
    cube("ATM_PlinthMustard", (2 * SIDE_X + 0.2, 0.006, 0.012), (0, FRONT_Y + 0.028, -0.236), mustard, coll=coll)
    # back-wall roof / light housing
    cube("ATM_Roof", (2 * SIDE_X + 0.1, BACK_Y - FRONT_Y + 0.05, 0.03), (0, (BACK_Y + FRONT_Y) / 2, TOP + 0.015), wall, coll=coll)

    # panel seams: raised vertical strips at every corner of the polyline
    for i, (x, y) in enumerate(pts[1:-1]):
        strip(f"ATM_Seam{i}", (x, y - 0.004 * (1 if y < BACK_Y else -1), 0.0), (x, y, TOP), 0.026, 0.02, trim, coll)
    # vertical strips on side walls near the front
    for s in (-1, 1):
        strip(f"ATM_SideRib{s}", (s * (SIDE_X - 0.01), FRONT_Y + 0.05, 0), (s * (SIDE_X - 0.01), FRONT_Y + 0.05, TOP), 0.03, 0.02, trim, coll)
        # diagonal braces on the chamfer panels (as in the reference)
        x0, y0 = pts[1] if s < 0 else pts[4]
        x1, y1 = pts[2] if s < 0 else pts[3]
        for zb in (0.30, 0.62):
            strip(f"ATM_SideBrace{s}_{zb}", (s * (SIDE_X - 0.012), BACK_Y - CH - 0.02, zb + 0.08), (s * (SIDE_X - 0.012), FRONT_Y + 0.08, zb - 0.02), 0.014, 0.02, trim, coll)
    # subtle mustard accents: thin vertical light-guide strips on the back panel edges
    for s in (-1, 1):
        strip(f"ATM_BackMustard{s}", (s * (SIDE_X - CH * 1.1 - 0.03), BACK_Y - 0.006, 0.02), (s * (SIDE_X - CH * 1.1 - 0.03), BACK_Y - 0.006, TOP - 0.05), 0.008, 0.006, mustard, coll)
    cube("ATM_ShelfMustardBack", (2 * (SIDE_X - CH * 1.1), 0.006, 0.008), (0, BACK_Y - 0.008, 0.006), mustard, coll=coll)
    # torn outer shell overhang top-right (from the removal in phase 1)
    cube("ATM_ShellOverhang", (0.10, 0.20, 0.05), (0.30, FRONT_Y - 0.22, 0.80), dark, bevel=0.01, coll=coll)

    # outside ground (tan tiles, phase-1 forecourt)
    tile = bpy.data.materials.new("GroundTiles")
    nt, out = _nodes(tile)
    L = nt.links
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = 0.65
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = GROUND_TAN
    br.inputs["Color2"].default_value = (0.29, 0.145, 0.055, 1)
    br.inputs["Mortar"].default_value = (0.16, 0.12, 0.08, 1)
    br.inputs["Scale"].default_value = 1.6
    br.inputs["Mortar Size"].default_value = 0.008
    br.offset = 0.0
    br.inputs["Brick Width"].default_value = 1.0
    br.inputs["Row Height"].default_value = 1.0
    L.new(tc.outputs["Object"], br.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 25
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = 0.35
    L.new(br.outputs["Color"], mx.inputs["A"])
    L.new(nz.outputs["Color"], mx.inputs["B"])
    L.new(mx.outputs["Result"], b.inputs["Base Color"])
    L.new(b.outputs[0], out.inputs[0])
    cube("Ground", (6, 6, 0.02), (0, FRONT_Y - 3.0 + 0.07, -0.33), tile, coll=coll)
    return coll


def build_cash_box():
    """Hollow charcoal steel cash box with a hinged lid. Returns (body, lid_pivot)."""
    coll = collection("CashBox")
    steel = steel_material()
    latch = principled("BoxLatch", (0.16, 0.165, 0.17, 1), metallic=1.0, rough=0.25)
    hole = principled("BoxRecess", (0.005, 0.005, 0.006, 1), rough=0.6)
    for m in (latch, hole):
        nt = m.node_tree
        out = nt.nodes["Material Output"]
        bsdf = nt.nodes["Principled BSDF"]
        _xray_mix(nt, bsdf.outputs[0], out, glass=False)
    edge = xray_edge_material()

    W, D, H, t = BOX_W, BOX_D, BOX_H, WALL
    body = bpy.data.objects.new("CashBox", None)
    coll.objects.link(body)
    parts = [
        ("Box_Bottom", (W, D, t), (0, 0, t / 2)),
        ("Box_Front", (W, t, H), (0, -D / 2 + t / 2, H / 2)),
        ("Box_Back", (W, t, H), (0, D / 2 - t / 2, H / 2)),
        ("Box_Left", (t, D, H), (-W / 2 + t / 2, 0, H / 2)),
        ("Box_Right", (t, D, H), (W / 2 - t / 2, 0, H / 2)),
    ]
    for n, s, l in parts:
        cube(n, s, l, steel, bevel=0.0025, parent=body, coll=coll)
    # rolled top rim
    for n, s, l in [("Rim_F", (W, 0.012, 0.01), (0, -D / 2 + 0.006, H - 0.005)),
                    ("Rim_B", (W, 0.012, 0.01), (0, D / 2 - 0.006, H - 0.005)),
                    ("Rim_L", (0.012, D, 0.01), (-W / 2 + 0.006, 0, H - 0.005)),
                    ("Rim_R", (0.012, D, 0.01), (W / 2 - 0.006, 0, H - 0.005))]:
        cube(n, s, l, steel, bevel=0.003, parent=body, coll=coll)
    # front handle recess + bar, hasp staple
    cube("Box_HandleRecess", (0.085, 0.004, 0.032), (0, -D / 2 - 0.001, H - 0.085), hole, bevel=0.003, parent=body, coll=coll)
    cube("Box_HandleBar", (0.07, 0.008, 0.007), (0, -D / 2 - 0.004, H - 0.094), latch, bevel=0.003, parent=body, coll=coll)
    cube("Box_Staple", (0.03, 0.008, 0.02), (0, -D / 2 - 0.004, H - 0.03), latch, bevel=0.003, parent=body, coll=coll)
    # corner rivets
    for sx in (-1, 1):
        for z in (0.04, H - 0.04):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0045, location=(sx * (W / 2 - 0.018), -D / 2 - 0.001, z), segments=12, ring_count=6)
            r = bpy.context.active_object
            r.name = "Box_Rivet"
            r.scale.y = 0.5
            r.data.materials.append(latch)
            r.parent = body
            for c in r.users_collection:
                c.objects.unlink(r)
            coll.objects.link(r)

    # lid: pivot on the back top edge
    pivot = bpy.data.objects.new("LidPivot", None)
    pivot.location = (0, D / 2 + 0.006, H + 0.002)
    coll.objects.link(pivot)
    LW, LD = W + 0.012, D + 0.012
    lid_c = Vector((0, -LD / 2 + 0.006, LID_T / 2))
    top = cube("Lid_Top", (LW, LD, LID_T), pivot.location + lid_c, steel, bevel=0.004, parent=pivot, coll=coll)
    cube("Lid_SkirtF", (LW, 0.006, LID_SKIRT), pivot.location + Vector((0, -LD + 0.009, -LID_SKIRT / 2 + 0.004)), steel, bevel=0.002, parent=pivot, coll=coll)
    cube("Lid_SkirtL", (0.006, LD, LID_SKIRT), pivot.location + Vector((-LW / 2 + 0.003, -LD / 2 + 0.006, -LID_SKIRT / 2 + 0.004)), steel, bevel=0.002, parent=pivot, coll=coll)
    cube("Lid_SkirtR", (0.006, LD, LID_SKIRT), pivot.location + Vector((LW / 2 - 0.003, -LD / 2 + 0.006, -LID_SKIRT / 2 + 0.004)), steel, bevel=0.002, parent=pivot, coll=coll)
    cube("Lid_Hasp", (0.034, 0.006, 0.05), pivot.location + Vector((0, -LD + 0.004, -0.012)), latch, bevel=0.003, parent=pivot, coll=coll)
    cube("Lid_HaspSlot", (0.014, 0.004, 0.012), pivot.location + Vector((0, -LD + 0.0005, -0.022)), hole, parent=pivot, coll=coll)
    cube("Lid_BackTab", (0.03, 0.02, 0.012), pivot.location + Vector((0, 0.004, 0.012)), latch, bevel=0.002, parent=pivot, coll=coll)
    # hinge knuckles on the back
    for x in (-0.15, 0.15):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=0.06, location=pivot.location + Vector((x, 0.001, 0)), rotation=(0, math.pi / 2, 0))
        h = bpy.context.active_object
        h.name = "Lid_Hinge"
        h.data.materials.append(latch)
        h.parent = body
        for c in h.users_collection:
            c.objects.unlink(h)
        coll.objects.link(h)

    # X-ray outline tubes along body + lid edges (invisible when solid)
    def tube(a, b, par):
        a, b = Vector(a), Vector(b)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0016, depth=(b - a).length, location=(a + b) / 2, vertices=8)
        o = bpy.context.active_object
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(b - a)
        o.name = "XrayEdge"
        o.data.materials.append(edge)
        o.visible_shadow = False
        o.parent = par
        o.matrix_parent_inverse = par.matrix_world.inverted()
        for c in o.users_collection:
            c.objects.unlink(o)
        coll.objects.link(o)
    hw, hd = W / 2 + 0.002, D / 2 + 0.002
    cs = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
    for i in range(4):
        (x0, y0), (x1, y1) = cs[i], cs[(i + 1) % 4]
        tube((x0, y0, 0.0), (x1, y1, 0.0), body)
        tube((x0, y0, H + LID_T + 0.004), (x1, y1, H + LID_T + 0.004), pivot)
        tube((x0, y0, 0.0), (x0, y0, H + LID_T + 0.004), body)
    return body, pivot


# ---------------------------------------------------------------- currency
def note_mesh(name, denom, bend=0.0, seed=0):
    """Single note: thin plane, front/back materials, optional curl."""
    w, h = NOTE_500 if denom == "500" else NOTE_200
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=12, y_subdivisions=4, size=1)
    o = bpy.context.active_object
    o.name = name
    o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(bpy.data.materials.get(f"INR{denom}_front") or note_material(denom, "front"))
    o.data.materials.append(bpy.data.materials.get(f"INR{denom}_back") or note_material(denom, "back"))
    sol = o.modifiers.new("Thick", "SOLIDIFY")
    sol.thickness = 0.0003
    sol.material_offset = 1
    if bend:
        rnd = random.Random(seed)
        me = o.data
        for v in me.vertices:
            x, y = v.co.x / w, v.co.y / h
            v.co.z += bend * (x * x * 1.6 + 0.4 * math.sin(x * 5 + seed) * y + rnd.uniform(-0.04, 0.04))
    return o


def bundle_mesh(name, denom):
    """A strapped 100-note bundle (box with note faces, paper edges, band)."""
    w, h = NOTE_500 if denom == "500" else NOTE_200
    tth = BUNDLE_T
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object
    o.name = name
    o.scale = (w, h, tth)
    bpy.ops.object.transform_apply(scale=True)
    fm = bpy.data.materials.get(f"INR{denom}_front") or note_material(denom, "front")
    bm = bpy.data.materials.get(f"INR{denom}_back") or note_material(denom, "back")
    em = bpy.data.materials.get(f"INR{denom}_edgemat")
    if not em:
        em = bpy.data.materials.new(f"INR{denom}_edgemat")
        nt, out = _nodes(em)
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        b.inputs["Roughness"].default_value = 0.75
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = _img(os.path.join(TEX, f"inr{denom}_edge.png"))
        nt.links.new(t.outputs[0], b.inputs["Base Color"])
        nt.links.new(b.outputs[0], out.inputs[0])
    for m in (fm, bm, em):
        o.data.materials.append(m)
    me = o.data
    uvl = me.uv_layers.active.data
    for p in me.polygons:
        nz = p.normal.z
        p.material_index = 0 if nz > 0.5 else (1 if nz < -0.5 else 2)
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if abs(nz) > 0.5:
                uvl[li].uv = (co.x / w + 0.5, co.y / h + 0.5)
            else:
                u = (co.x / w + 0.5) if abs(p.normal.y) > 0.5 else (co.y / h + 0.5)
                uvl[li].uv = (u, co.z / tth + 0.5)
    bev = o.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.0012
    bev.segments = 2
    # paper band around the middle
    bpy.ops.mesh.primitive_cube_add(size=1)
    b = bpy.context.active_object
    b.name = name + "_band"
    b.scale = (0.024, h + 0.0012, tth + 0.0012)
    bpy.ops.object.transform_apply(scale=True)
    bandm = bpy.data.materials.get(f"INR{denom}_bandmat") or principled(f"INR{denom}_bandmat", (0.78, 0.74, 0.66, 1), rough=0.7)
    b.data.materials.append(bandm)
    b.parent = o
    return o


def fill_box_with_cash(coll_name="Cash", seed=7, top_z=None):
    """Stacks of bundles + heap of loose notes inside the cash box."""
    coll = collection(coll_name)
    rnd = random.Random(seed)
    for d in ("500", "200"):
        if not bpy.data.materials.get(f"INR{d}_front"):
            note_material(d, "front")
            note_material(d, "back")
    protos = {d: bundle_mesh(f"BundleProto{d}", d) for d in ("500", "200")}
    for p in protos.values():
        p.location = (0, 0, -5)
        for c in p.users_collection:
            c.objects.unlink(p)
        coll.objects.link(p)
        for ch in p.children:
            for c in ch.users_collection:
                c.objects.unlink(ch)
            coll.objects.link(ch)
    inner_w, inner_d = BOX_W - 2 * WALL - 0.008, BOX_D - 2 * WALL - 0.008
    cols, rows = 3, 4
    layers = 16
    for ci in range(cols):
        for ri in range(rows):
            denom = "500" if (ci + ri) % 2 == 0 else "200"
            x = -inner_w / 2 + (ci + 0.5) * inner_w / cols
            y = -inner_d / 2 + (ri + 0.5) * inner_d / rows
            for li in range(layers - rnd.randint(0, 2)):
                src = protos[denom]
                o = src.copy()
                o.data = src.data
                o.location = (x + rnd.uniform(-0.003, 0.003), y + rnd.uniform(-0.002, 0.002), WALL + BUNDLE_T * (li + 0.5))
                o.rotation_euler.z = rnd.uniform(-0.03, 0.03) + (math.pi if rnd.random() < 0.5 else 0)
                coll.objects.link(o)
                band = src.children[0].copy()
                band.parent = o
                band.matrix_parent_inverse.identity()
                coll.objects.link(band)
    # loose heap on top
    base = WALL + BUNDLE_T * layers
    notes = []
    for i in range(90):
        denom = "500" if rnd.random() < 0.55 else "200"
        n = note_mesh(f"LooseNote{i}", denom, bend=rnd.uniform(0.004, 0.012), seed=i)
        for c in n.users_collection:
            c.objects.unlink(n)
        coll.objects.link(n)
        rx = rnd.uniform(-0.16, 0.16)
        ry = rnd.uniform(-0.09, 0.09)
        # mound: higher in the middle
        mound = 0.03 * (1 - (rx / 0.2) ** 2) * (1 - (ry / 0.13) ** 2)
        n.location = (rx, ry, min(A_MAXZ, base + 0.004 + i * 0.00022 + mound))
        n.rotation_euler = (rnd.uniform(-0.18, 0.18), rnd.uniform(-0.18, 0.18), rnd.uniform(-0.9, 0.9) + (math.pi if rnd.random() < 0.5 else 0))
        if rnd.random() < 0.35:
            n.rotation_euler.x += math.pi  # show the back
        notes.append(n)
    return coll, notes


def build_crowbar():
    """Matte black hex crowbar with a curved claw tip at the local origin."""
    coll = collection("Crowbar")
    mat = principled("CrowbarBlack", (0.012, 0.012, 0.013, 1), metallic=0.6, rough=0.45, noise_rough=0.1, scale=80)
    cu = bpy.data.curves.new("CrowbarCurve", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("BEZIER")
    pts = [(0, 0, 0.0), (0.0, 0, 0.05), (0.04, 0, 0.09), (0.9, 0, 0.62)]
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    cu.bevel_depth = 0.011
    cu.bevel_resolution = 1  # chunky, faceted like a hex bar
    cu.resolution_u = 16
    o = bpy.data.objects.new("Crowbar", cu)
    o.data.materials.append(mat)
    coll.objects.link(o)
    # flattened claw at the tip
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.002, 0, -0.006))
    c = bpy.context.active_object
    c.name = "CrowbarClaw"
    c.scale = (0.03, 0.022, 0.006)
    c.rotation_euler.y = 0.25
    c.data.materials.append(mat)
    c.parent = o
    for cc in c.users_collection:
        cc.objects.unlink(c)
    coll.objects.link(c)
    return o


# ---------------------------------------------------------------- lighting
def build_lighting():
    coll = collection("Lights")
    # top spot washing the back wall (the reference's hot spot)
    sp = bpy.data.lights.new("TopSpot", "SPOT")
    sp.energy = 75
    sp.spot_size = math.radians(70)
    sp.spot_blend = 0.9
    sp.shadow_soft_size = 0.08
    sp.color = (1.0, 0.97, 0.92)
    o = bpy.data.objects.new("TopSpot", sp)
    o.location = (0, -0.05, 1.0)
    o.rotation_euler = (math.radians(32), 0, 0)
    coll.objects.link(o)
    # soft key over the camera
    ar = bpy.data.lights.new("FrontSoft", "AREA")
    ar.energy = 16
    ar.size = 0.9
    ar.color = (1.0, 0.96, 0.9)
    o = bpy.data.objects.new("FrontSoft", ar)
    o.location = (0.15, -1.4, 1.1)
    o.rotation_euler = (math.radians(55), 0, math.radians(6))
    coll.objects.link(o)
    # cool kicker from above-left for metal edges
    ar2 = bpy.data.lights.new("RimLeft", "AREA")
    ar2.energy = 8
    ar2.size = 0.4
    ar2.color = (0.85, 0.9, 1.0)
    o = bpy.data.objects.new("RimLeft", ar2)
    o.location = (-0.35, 0.05, 0.75)
    o.rotation_euler = (math.radians(20), math.radians(-35), 0)
    coll.objects.link(o)
    # daylight spilling in from outside (phase-1 exterior)
    sun = bpy.data.lights.new("Daylight", "SUN")
    sun.energy = 1.2
    sun.angle = math.radians(3)
    sun.color = (1.0, 0.95, 0.86)
    o = bpy.data.objects.new("Daylight", sun)
    o.rotation_euler = (math.radians(50), 0, math.radians(-25))
    coll.objects.link(o)
    w = bpy.data.worlds.new("World")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.62, 0.72, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.2
    bpy.context.scene.world = w


def render_settings(scene, samples=48, res=(1080, 1920)):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transparent_max_bounces = 12
    scene.cycles.transmission_bounces = 4
    scene.cycles.sample_clamp_indirect = 6
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_depth = "8"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.film_transparent = False
    scene.render.use_persistent_data = True
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
