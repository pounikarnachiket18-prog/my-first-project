"""Accurate bottom-port MEMS microphone, cut away along its centre plane (scale: 1 unit = 1 mm).

Substrate (laminate with copper layers) with the acoustic port; silicon MEMS die with its
anisotropically etched back cavity (54.7 deg walls); a thin polysilicon diaphragm and a perforated
backplate over a small air gap (the variable capacitor); the readout ASIC; gold wire bonds; and
the nickel lid that forms the back volume. Everything with y < 0 is cut away so the camera,
on the -Y side, looks straight into the section.
"""
import math

import bmesh
import bpy
from mathutils import Vector

from lib import core as C

DIE_X = -0.62
DIA_Z = 0.78          # diaphragm height
GAP = 0.035           # diaphragm-backplate air gap
PORT_R = 0.2


def mats():
    return {
        "laminate": C.mat("ms_laminate", "#1F3A2C", rough=0.45, coat=0.4, coat_rough=0.2, bump=0.05, bump_scale=30),
        "core": C.mat("ms_core", "#C8B98A", rough=0.8, bump=0.2, bump_scale=60),
        "copper": C.mat("ms_copper", "#C46A3A", rough=0.3, metal=1.0),
        "gold": C.mat("ms_gold", "#E2B65A", rough=0.18, metal=1.0),
        "silicon": C.mat("ms_silicon", "#3E4652", rough=0.12, metal=0.55, spec=0.8, thin_film=260, thin_film_ior=1.46),
        "silicon_cut": C.mat("ms_silicon_cut", "#8C96A4", rough=0.35, metal=0.3),
        "poly": C.mat("ms_poly", "#B88A52", rough=0.2, metal=0.6, thin_film=420, thin_film_ior=2.0),
        "backplate": C.mat("ms_backplate", "#6F7C8C", rough=0.22, metal=0.6, thin_film=180, thin_film_ior=2.0),
        "asic": C.mat("ms_asic", "#2B2F38", rough=0.15, metal=0.5, thin_film=300),
        "nickel": C.mat("ms_nickel", "#B9BCC0", rough=0.22, metal=1.0, aniso=0.3, rough_var=0.05, bump=0.02, bump_scale=40),
        "nickel_cut": C.mat("ms_nickel_cut", "#D9DBDE", rough=0.4, metal=1.0),
        "glue": C.mat("ms_glue", "#C9C2B2", rough=0.6, sss=0.3),
        "board": C.mat("ms_board", "#123024", rough=0.5, coat=0.5, coat_rough=0.2, bump=0.08, bump_scale=6),
    }


def _cut(o, keep_section_mat=None):
    """Remove the y<0 half and give the freshly cut faces a lighter 'section' material."""
    cutter = C.box(o.name + "_cutter", (40, 20, 40), (0, -10, 0))
    C.boolean(o, cutter)
    C.apply_mods(o)
    bpy.data.objects.remove(cutter)
    if keep_section_mat:
        o.data.materials.append(keep_section_mat)
        idx = len(o.data.materials) - 1
        for poly in o.data.polygons:
            if poly.normal.y < -0.99 and abs(poly.center.y) < 1e-3:
                poly.material_index = idx
    return o


def _frustum(name, bot, top, h, z0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=bot * math.sqrt(2) / 2,
                          radius2=top * math.sqrt(2) / 2, depth=h)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.pi / 4, 3, "Z"))
    o = C.obj_from_bm(name, bm, smooth=False, loc=(DIE_X, 0, z0 + h / 2))
    return o


def build():
    M = mats()
    root = C.empty("MEMS", (0, 0, 0))
    parts = {}
    # --- substrate with copper layers and the acoustic port
    sub = C.box("ms_sub", (3.5, 2.65, 0.3), (0, 0, 0.15), M["laminate"])
    port = C.cyl("ms_portcut", PORT_R, 1.0, (DIE_X, 0, 0.15), verts=48)
    C.boolean(sub, port)
    C.apply_mods(sub)
    bpy.data.objects.remove(port)
    _cut(sub, M["core"])
    parts["sub"] = sub
    for z in (0.04, 0.26):
        cu = C.box("ms_cu", (3.4, 2.55, 0.025), (0, 0, z), M["copper"])
        pc = C.cyl("ms_cupc", PORT_R + 0.06, 1, (DIE_X, 0, z), verts=48)
        C.boolean(cu, pc)
        C.apply_mods(cu)
        bpy.data.objects.remove(pc)
        _cut(cu)
    for x in (-1.2, 0.0, 1.2):           # bottom solder pads
        _cut(C.box("ms_pad", (0.5, 0.6, 0.03), (x, 0.6, -0.015), M["gold"]))
    # --- MEMS die with KOH back cavity
    die = C.box("ms_die", (1.15, 1.15, 0.42), (DIE_X, 0, 0.3 + 0.21), M["silicon"])
    cav = _frustum("ms_cav", 0.95, 0.95 - 2 * 0.44 / math.tan(math.radians(54.7)), 0.44, 0.29)
    C.boolean(die, cav)
    C.apply_mods(die)
    bpy.data.objects.remove(cav)
    _cut(die, M["silicon_cut"])
    parts["die"] = die
    # die attach glue fillet
    _cut(C.box("ms_glue", (1.2, 1.2, 0.02), (DIE_X, 0, 0.31), M["glue"]))
    # --- diaphragm (flexes) and perforated backplate
    dia = C.cyl("ms_diaphragm", 0.36, 0.008, (DIE_X, 0, DIA_Z), M["poly"], verts=96)
    sub_d = dia.modifiers.new("sub", "SUBSURF")
    sub_d.levels = sub_d.render_levels = 3
    sub_d.subdivision_type = "SIMPLE"
    C.apply_mods(dia)
    _cut(dia, M["poly"])
    parts["dia"] = dia
    bp = C.cyl("ms_backplate", 0.4, 0.03, (DIE_X, 0, DIA_Z + GAP + 0.015), M["backplate"], verts=96)
    holes = []
    for i in range(-5, 6):
        for j in range(-5, 6):
            x = i * 0.07 + (0.035 if j % 2 else 0)
            y = j * 0.0606
            if x * x + y * y < 0.33 ** 2:
                holes.append(C.cyl("ms_h", 0.019, 0.2, (DIE_X + x, y, DIA_Z + GAP + 0.015), verts=10))
    for h in holes[1:]:
        h.select_set(True)
    bpy.ops.object.select_all(action="DESELECT")
    for h in holes:
        h.select_set(True)
    bpy.context.view_layer.objects.active = holes[0]
    bpy.ops.object.join()
    C.boolean(bp, holes[0])
    C.apply_mods(bp)
    bpy.data.objects.remove(holes[0])
    _cut(bp, M["backplate"])
    # anchors that hold the backplate above the diaphragm
    ring = C.lathe("ms_anchor", [(0.36, DIA_Z + 0.004), (0.45, DIA_Z + 0.004), (0.45, DIA_Z + GAP + 0.03),
                                 (0.39, DIA_Z + GAP + 0.03), (0.39, DIA_Z + GAP), (0.36, DIA_Z + GAP)], M["silicon"], steps=96)
    ring.location.x = DIE_X
    _cut(ring, M["silicon_cut"])
    # --- ASIC with its circuitry
    asic = C.box("ms_asic", (0.85, 0.75, 0.18), (0.75, 0, 0.3 + 0.09), _asic_mat())
    _cut(asic, M["silicon_cut"])
    parts["asic"] = asic
    # --- gold wire bonds (only the y>0 ones survive the cut, so place them there)
    def bond(a, b, h):
        a, b = Vector(a), Vector(b)
        mid = (a + b) / 2 + Vector((0, 0, h))
        C.tube("ms_wire", [a, a + Vector((0, 0, h * 0.8)), mid, b + Vector((0, 0, h * 0.4)), b], 0.011, M["gold"],
               res=16, bevel_res=4)
        C.sphere("ms_ball", 0.025, a, M["gold"], seg=16, scale=(1, 1, 0.6))
    for y in (0.18, 0.34):
        bond((DIE_X + 0.45, y, 0.72), (0.45, y * 0.9, 0.48), 0.22)
        bond((1.05, y * 0.9, 0.48), (1.45, y + 0.2, 0.3), 0.16)
        _cut(C.box("ms_bondpad", (0.08, 0.08, 0.01), (1.45, y + 0.2, 0.305), M["gold"]))
    # --- lid (can) with its section
    lid = C.box("ms_lid", (3.5, 2.65, 0.95), (0, 0, 0.3 + 0.475), M["nickel"], bevel=0.12, segs=6)
    C.apply_mods(lid)
    inner = C.box("ms_lidin", (3.36, 2.51, 0.95), (0, 0, 0.3 + 0.475 - 0.07), None)
    C.boolean(lid, inner)
    C.apply_mods(lid)
    bpy.data.objects.remove(inner)
    _cut(lid, M["nickel_cut"])
    parts["lid"] = lid
    # --- phone logic board the mic sits on, with its own sound hole
    board = C.box("ms_board", (14, 10, 0.6), (0, 3.5, -0.33), M["board"])
    bh = C.cyl("ms_boardhole", PORT_R + 0.05, 2, (DIE_X, 0, -0.3), verts=48)
    C.boolean(board, bh)
    C.apply_mods(board)
    bpy.data.objects.remove(bh)
    _cut(board, M["core"])
    # tracking points for labels
    for nm, p in (("TRK_diaphragm", (DIE_X - 0.2, 0.0, DIA_Z)), ("TRK_backplate", (DIE_X + 0.2, 0.0, DIA_Z + GAP + 0.03)),
                  ("TRK_asic", (0.75, 0.0, 0.48)), ("TRK_port", (DIE_X, 0.0, 0.0)), ("TRK_lid", (0.0, 0.0, 1.25)),
                  ("TRK_cavity", (DIE_X, 0.0, 0.5))):
        C.empty(nm, p)
    return parts


def _asic_mat():
    m = bpy.data.materials.new("ms_asic_circ")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 18
    br.inputs["Mortar Size"].default_value = 0.004
    br.inputs["Color1"].default_value = C.lin("#2A3040")
    br.inputs["Color2"].default_value = C.lin("#34304A")
    br.inputs["Mortar"].default_value = C.lin("#B08A4A")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 60
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs["Factor"].default_value = 0.25
    nt.links.new(br.outputs["Color"], mx.inputs["A"])
    nt.links.new(vo.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
    p.inputs["Metallic"].default_value = 0.6
    p.inputs["Roughness"].default_value = 0.2
    p.inputs["Thin Film Thickness"].default_value = 300
    return m


def air_particles(name="ms_air", amp=0.06, wavelength=0.9, freq_hz=0.9, x=DIE_X, box=None, count=900,
                  z0=-2.2, z1=0.72, color="#A9C8FF", r=0.011):
    """Air molecules carrying a sound wave: a longitudinal wave (compressions/rarefactions) along +Z.
    Evaluated in geometry nodes from scene time, so it is exact on every frame."""
    import random
    rnd = random.Random(7)
    bm = bmesh.new()
    rad = PORT_R * 0.92
    n = 0
    for k in range(count):
        z = z0 + (z1 - z0) * rnd.random()
        # inside the port below the die; widening into the etched cavity above
        lim = rad if z < 0.3 else rad + (z - 0.3) * 0.75
        lim = min(lim, 0.44)
        if z < -0.62:
            lim = 0.55         # below the board: the air column in the phone's port channel
        a = rnd.random() * math.pi            # y >= 0 half only
        rr = lim * math.sqrt(rnd.random())
        bm.verts.new((x + rr * math.cos(a) * (1 if rnd.random() < 0.5 else -1), abs(rr * math.sin(a)), z))
        n += 1
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    C.link(o)
    g, gi, go = C.gn_group(name + "_gn")
    pos = g.nodes.new("GeometryNodeInputPosition")
    sep = g.nodes.new("ShaderNodeSeparateXYZ")
    g.links.new(pos.outputs[0], sep.inputs[0])
    tm = g.nodes.new("GeometryNodeInputSceneTime")
    k = 2 * math.pi / wavelength
    w = 2 * math.pi * freq_hz
    kz = C.math_node(g, "MULTIPLY", sep.outputs["Z"], None, vb=k)
    wt = C.math_node(g, "MULTIPLY", tm.outputs["Seconds"], None, vb=w)
    ph = C.math_node(g, "SUBTRACT", kz, wt)
    sn = C.math_node(g, "SINE", ph)
    dz = C.math_node(g, "MULTIPLY", sn, None, vb=amp)
    comb = g.nodes.new("ShaderNodeCombineXYZ")
    g.links.new(dz, comb.inputs["Z"])
    sp = g.nodes.new("GeometryNodeSetPosition")
    g.links.new(gi.outputs[0], sp.inputs["Geometry"])
    g.links.new(comb.outputs[0], sp.inputs["Offset"])
    ico = g.nodes.new("GeometryNodeMeshIcoSphere")
    ico.inputs["Radius"].default_value = r
    ico.inputs["Subdivisions"].default_value = 2
    inst = g.nodes.new("GeometryNodeInstanceOnPoints")
    g.links.new(sp.outputs[0], inst.inputs["Points"])
    # compressions (where -du/dz is high) read as denser, brighter, slightly larger molecules
    cs = C.math_node(g, "COSINE", ph)
    sc_ = C.math_node(g, "SUBTRACT", None, C.math_node(g, "MULTIPLY", cs, None, vb=0.55), va=1.0)
    g.links.new(sc_, inst.inputs["Scale"])
    g.links.new(ico.outputs["Mesh"], inst.inputs["Instance"])
    smat = g.nodes.new("GeometryNodeSetMaterial")
    smat.inputs["Material"].default_value = C.mat(name + "_m", color, rough=0.3, emit=color, emit_strength=0.35)
    g.links.new(inst.outputs[0], smat.inputs["Geometry"])
    g.links.new(smat.outputs[0], go.inputs[0])
    C.apply_gn(o, g)
    return o


def flex_diaphragm(dia, amp=0.02, wavelength=0.9, freq_hz=0.9, z=DIA_Z):
    """Drive the diaphragm with the same wave that arrives at its height (clamped edge, so it bows)."""
    g, gi, go = C.gn_group("ms_flex")
    pos = g.nodes.new("GeometryNodeInputPosition")
    sep = g.nodes.new("ShaderNodeSeparateXYZ")
    g.links.new(pos.outputs[0], sep.inputs[0])
    tm = g.nodes.new("GeometryNodeInputSceneTime")
    k = 2 * math.pi / wavelength
    w = 2 * math.pi * freq_hz
    wt = C.math_node(g, "MULTIPLY", tm.outputs["Seconds"], None, vb=w)
    ph = C.math_node(g, "SUBTRACT", None, wt, va=k * z)
    sn = C.math_node(g, "SINE", ph)
    dx = C.math_node(g, "SUBTRACT", sep.outputs["X"], None, vb=DIE_X)
    r2 = C.math_node(g, "ADD", C.math_node(g, "MULTIPLY", dx, dx), C.math_node(g, "MULTIPLY", sep.outputs["Y"], sep.outputs["Y"]))
    prof = C.math_node(g, "MAXIMUM", C.math_node(g, "SUBTRACT", None, C.math_node(g, "DIVIDE", r2, None, vb=0.36 ** 2), va=1.0),
                       None, vb=0.0)
    dz = C.math_node(g, "MULTIPLY", C.math_node(g, "MULTIPLY", sn, prof), None, vb=amp)
    comb = g.nodes.new("ShaderNodeCombineXYZ")
    g.links.new(dz, comb.inputs["Z"])
    sp = g.nodes.new("GeometryNodeSetPosition")
    g.links.new(gi.outputs[0], sp.inputs["Geometry"])
    g.links.new(comb.outputs[0], sp.inputs["Offset"])
    g.links.new(sp.outputs[0], go.inputs[0])
    C.apply_gn(dia, g)
