"""Build the master ATM cash-box scene (Blender 5.x, Cycles) and save it as a .blend.

Run:  python build_scene.py <project_dir>
Creates <project_dir>/scene/atm_cashbox_master.blend

Objects (names are used by render_phase3.py):
  CashBox, CashBoxLid (pivot at hinge), Note.### (loose notes), NoteBed (packed bundles)
  ATM_* cabinet parts, Ground, Chain.*, Camera, CamTarget, lights
"""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Matrix, Euler

PROJ = os.path.abspath(sys.argv[-1])
TEX = os.path.join(PROJ, "assets", "textures")
random.seed(7)
BY = -0.03          # cash-box centre (y); the stain map is centred on it

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
col = scn.collection

# ---------------------------------------------------------------- palette (linear)
MUSTARD = (0.62, 0.36, 0.012, 1)        # ~ #D4A017
CHARCOAL = (0.030, 0.034, 0.038, 1)     # charcoal steel
CHARCOAL_DARK = (0.012, 0.013, 0.015, 1)
INK = (0.40, 0.012, 0.56, 1)            # reference purple ~ (173,33,193) sRGB
TILE = (0.46, 0.26, 0.105, 1)           # tan pavement

def link(ob):
    col.objects.link(ob)
    return ob

def principled(name, color, metal=0.0, rough=0.5, **kw):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    for k, v in kw.items():
        b.inputs[k].default_value = v
    return m

def add_box(name, size, loc, mat, bevel=0.0, parent=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me))
    ob.location = loc
    me.materials.append(mat)
    if bevel:
        md = ob.modifiers.new("bevel", "BEVEL"); md.width = bevel; md.segments = 3
        md.limit_method = 'ANGLE'
    for p in me.polygons: p.use_smooth = True
    if parent: ob.parent = parent
    return ob

# ---------------------------------------------------------------- materials
def brushed_steel(name, color, rough=0.32):
    m = principled(name, color, metal=0.75, rough=rough)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (400, 4, 4)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 6
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = rough - 0.08; rr.inputs["To Max"].default_value = rough + 0.08
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    return m

M_BOX = brushed_steel("CharcoalSteel", CHARCOAL, 0.42)
M_BOX.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.35
M_BOX_DARK = principled("CharcoalDark", CHARCOAL_DARK, metal=0.4, rough=0.45)
M_CHROME = principled("Chrome", (0.8, 0.8, 0.82, 1), metal=1.0, rough=0.12)
M_MUSTARD = principled("MustardPaint", MUSTARD, metal=0.0, rough=0.38, **{"Coat Weight": 0.35, "Coat Roughness": 0.15})
M_MUSTARD_DEEP = principled("MustardShade", (0.42, 0.22, 0.006, 1), rough=0.45)
M_LED = bpy.data.materials.new("LEDPanel"); M_LED.use_nodes = True
e = M_LED.node_tree.nodes["Principled BSDF"]
e.inputs["Base Color"].default_value = (1, 1, 1, 1)
e.inputs["Emission Color"].default_value = (0.92, 0.96, 1.0, 1)
e.inputs["Emission Strength"].default_value = 14.0

# ground: tan tiles with darker grout and mottling (reference pavement)
M_GROUND = bpy.data.materials.new("TanTiles"); M_GROUND.use_nodes = True
nt = M_GROUND.node_tree; b = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord")
br = nt.nodes.new("ShaderNodeTexBrick")
br.offset = 0.0; br.squash = 1.0
br.inputs["Scale"].default_value = 1.6
br.inputs["Mortar Size"].default_value = 0.008
br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.5
br.inputs["Color1"].default_value = TILE; br.inputs["Color2"].default_value = (0.40, 0.22, 0.085, 1)
br.inputs["Mortar"].default_value = (0.16, 0.09, 0.04, 1)
br.inputs["Bias"].default_value = 0.0
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9; nz.inputs["Detail"].default_value = 8; nz.inputs["Roughness"].default_value = 0.6
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (0.33, 0.18, 0.07, 1)
ramp.color_ramp.elements[1].position = 0.7; ramp.color_ramp.elements[1].color = (0.55, 0.33, 0.15, 1)
mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
mix.inputs["Factor"].default_value = 0.55
nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
nt.links.new(br.outputs["Color"], mix.inputs[6])
nt.links.new(ramp.outputs["Color"], mix.inputs[7])
mix2 = nt.nodes.new("ShaderNodeMix"); mix2.data_type = 'RGBA'; mix2.blend_type = 'OVERLAY'
mix2.inputs["Factor"].default_value = 0.6
nt.links.new(br.outputs["Color"], mix2.inputs[6]); nt.links.new(ramp.outputs["Color"], mix2.inputs[7])
nt.links.new(mix2.outputs[2], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.8
bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25
nt.links.new(br.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])

# brick wall (bank building seen behind the ATM in wide shots)
M_BRICK = bpy.data.materials.new("BankBrick"); M_BRICK.use_nodes = True
nt = M_BRICK.node_tree; b = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord")
br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 4.0
br.inputs["Color1"].default_value = (0.42, 0.12, 0.05, 1); br.inputs["Color2"].default_value = (0.55, 0.18, 0.07, 1)
br.inputs["Mortar"].default_value = (0.5, 0.45, 0.38, 1); br.inputs["Mortar Size"].default_value = 0.015
nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.85

M_INK = principled("SecurityInk", (0.20, 0.005, 0.32, 1), rough=0.08, **{"Coat Weight": 0.7, "Coat Roughness": 0.03, "Specular IOR Level": 0.7})
M_WATER = principled("Water", (0.95, 0.98, 1.0, 1), rough=0.0, **{"Transmission Weight": 1.0, "IOR": 1.333})

# ---------------------------------------------------------------- banknote material
def note_material(name, img_path):
    """Paper print + animated ink stain.
    Stain = max(edge soak (per-note UV, driven by node 'SoakFront'), stain map (world XY image 'StainMap').R)
    StainMap.G = wet ink sheen, StainMap.B = water wetness.
    """
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    out = N["Material Output"]
    uv = N.new("ShaderNodeUVMap")
    img = N.new("ShaderNodeTexImage"); img.image = bpy.data.images.load(img_path, check_existing=True)
    img.interpolation = 'Cubic'
    L.new(uv.outputs["UV"], img.inputs["Vector"])
    # stained colour: ink tinted by print luminance (print stays visible through the dye)
    bw = N.new("ShaderNodeRGBToBW"); L.new(img.outputs["Color"], bw.inputs["Color"])
    lum = N.new("ShaderNodeMath"); lum.operation = 'MULTIPLY_ADD'
    lum.inputs[1].default_value = 1.05; lum.inputs[2].default_value = 0.10
    L.new(bw.outputs["Val"], lum.inputs[0])
    inkc = N.new("ShaderNodeMix"); inkc.data_type = 'RGBA'; inkc.blend_type = 'MULTIPLY'
    inkc.inputs["Factor"].default_value = 1.0
    inkc.inputs[6].default_value = (0.37, 0.011, 0.54, 1)
    cv = N.new("ShaderNodeCombineColor")
    for i in range(3): L.new(lum.outputs[0], cv.inputs[i])
    L.new(cv.outputs[0], inkc.inputs[7])

    # ---- edge soak: e = min(u,1-u, (v,1-v)*0.44) ; stained where e < front + noise
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs["UV"], sep.inputs[0])
    def m1(op, a, bb=None, c=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        if c is not None: n.inputs[2].default_value = c
        if isinstance(a, float): n.inputs[0].default_value = a
        else: L.new(a, n.inputs[0])
        if bb is not None:
            if isinstance(bb, float): n.inputs[1].default_value = bb
            else: L.new(bb, n.inputs[1])
        return n.outputs[0]
    u = sep.outputs[0]; v = sep.outputs[1]
    eu = m1('MINIMUM', u, m1('SUBTRACT', 1.0, u))
    ev = m1('MULTIPLY', m1('MINIMUM', v, m1('SUBTRACT', 1.0, v)), 0.44)
    edge = m1('MINIMUM', eu, ev)
    obinfo = N.new("ShaderNodeObjectInfo")
    nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = '4D'
    nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 6.0; nz.inputs["Roughness"].default_value = 0.6
    L.new(uv.outputs["UV"], nz.inputs["Vector"])
    L.new(m1('MULTIPLY', obinfo.outputs["Random"], 50.0), nz.inputs["W"])
    nzc = m1('MULTIPLY', m1('SUBTRACT', nz.outputs["Fac"], 0.5), 0.16)
    front = N.new("ShaderNodeValue"); front.name = "SoakFront"; front.label = "SoakFront"
    front.outputs[0].default_value = -0.2
    # per-note delay: front_i = front*(0.75+0.5*rand) - 0.06*rand
    fr = m1('SUBTRACT', m1('MULTIPLY', front.outputs[0], m1('MULTIPLY_ADD', obinfo.outputs["Random"], 0.5, 0.75)), m1('MULTIPLY', obinfo.outputs["Random"], 0.06))
    dist = m1('SUBTRACT', fr, m1('ADD', edge, nzc))            # >0 => soaked
    edge_soak = N.new("ShaderNodeMapRange"); edge_soak.inputs["From Min"].default_value = -0.01
    edge_soak.inputs["From Max"].default_value = 0.012
    L.new(dist, edge_soak.inputs["Value"])

    # ---- world-XY stain map (ink splats soaking in, water wetness)
    geo = N.new("ShaderNodeNewGeometry")
    mp = N.new("ShaderNodeMapping")
    X0, X1, Y0, Y1 = -0.30, 0.30, BY - 0.20, BY + 0.20
    mp.inputs["Scale"].default_value = (1 / (X1 - X0), 1 / (Y1 - Y0), 1)
    mp.inputs["Location"].default_value = (-X0 / (X1 - X0), -Y0 / (Y1 - Y0), 0)
    L.new(geo.outputs["Position"], mp.inputs["Vector"])
    smap = N.new("ShaderNodeTexImage"); smap.name = "StainMap"
    smap.image = bpy.data.images.get("StainMap"); smap.extension = 'CLIP'; smap.interpolation = 'Linear'
    L.new(mp.outputs["Vector"], smap.inputs["Vector"])
    sc = N.new("ShaderNodeSeparateColor"); L.new(smap.outputs["Color"], sc.inputs[0])
    stain = m1('MAXIMUM', edge_soak.outputs["Result"], sc.outputs[0])
    # rim: darker dye at the wet front
    rim = m1('MULTIPLY', m1('MULTIPLY', stain, m1('SUBTRACT', 1.0, stain)), 4.0)
    darken = N.new("ShaderNodeMix"); darken.data_type = 'RGBA'; darken.blend_type = 'MULTIPLY'
    L.new(m1('MULTIPLY', rim, 0.55), darken.inputs["Factor"])
    L.new(inkc.outputs[2], darken.inputs[6]); darken.inputs[7].default_value = (0.35, 0.05, 0.45, 1)
    final = N.new("ShaderNodeMix"); final.data_type = 'RGBA'
    L.new(stain, final.inputs["Factor"])
    L.new(img.outputs["Color"], final.inputs[6]); L.new(darken.outputs[2], final.inputs[7])
    # water darkens paper slightly
    wetdark = N.new("ShaderNodeMix"); wetdark.data_type = 'RGBA'; wetdark.blend_type = 'MULTIPLY'
    L.new(m1('MULTIPLY', sc.outputs[2], 0.35), wetdark.inputs["Factor"])
    L.new(final.outputs[2], wetdark.inputs[6]); wetdark.inputs[7].default_value = (0.6, 0.6, 0.65, 1)
    L.new(wetdark.outputs[2], b.inputs["Base Color"])
    wet = m1('MAXIMUM', sc.outputs[1], sc.outputs[2])
    rough = N.new("ShaderNodeMapRange"); rough.inputs["To Min"].default_value = 0.55; rough.inputs["To Max"].default_value = 0.06
    L.new(wet, rough.inputs["Value"]); L.new(rough.outputs["Result"], b.inputs["Roughness"])
    L.new(m1('MULTIPLY', wet, 0.8), b.inputs["Coat Weight"])
    b.inputs["Coat Roughness"].default_value = 0.04
    # subtle intaglio bump
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.06; bump.inputs["Distance"].default_value = 0.0004
    L.new(bw.outputs["Val"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.35
    return m

sm = bpy.data.images.new("StainMap", 1024, 683, alpha=False, float_buffer=True)
sm.colorspace_settings.name = "Non-Color"
sm.pixels.foreach_set([0.0] * (1024 * 683 * 4))
sm.pack()

M_N500 = note_material("Note500", os.path.join(TEX, "note_500.png"))
M_N200 = note_material("Note200", os.path.join(TEX, "note_200.png"))
# packed bundle bed: note top texture tiled + paper-edge stripes on the sides
M_BED = M_N500.copy(); M_BED.name = "NoteBed"

# ---------------------------------------------------------------- cash box (charcoal steel)
BW, BD, BH, T = 0.60, 0.40, 0.30, 0.012
box_root = link(bpy.data.objects.new("CashBox", None))
box_root.location = (0, BY, 0.0)
add_box("CashBox_Floor", (BW, BD, T), (0, 0, T / 2), M_BOX, 0.003, box_root)
add_box("CashBox_Front", (BW, T, BH), (0, -BD / 2 + T / 2, BH / 2), M_BOX, 0.004, box_root)
add_box("CashBox_Back", (BW, T, BH), (0, BD / 2 - T / 2, BH / 2), M_BOX, 0.004, box_root)
add_box("CashBox_Left", (T, BD, BH), (-BW / 2 + T / 2, 0, BH / 2), M_BOX, 0.004, box_root)
add_box("CashBox_Right", (T, BD, BH), (BW / 2 - T / 2, 0, BH / 2), M_BOX, 0.004, box_root)
# rolled top rim
add_box("CashBox_RimF", (BW + 0.01, 0.02, 0.012), (0, -BD / 2 + 0.004, BH - 0.002), M_BOX, 0.005, box_root)
add_box("CashBox_RimL", (0.02, BD, 0.012), (-BW / 2 + 0.004, 0, BH - 0.002), M_BOX, 0.005, box_root)
add_box("CashBox_RimR", (0.02, BD, 0.012), (BW / 2 - 0.004, 0, BH - 0.002), M_BOX, 0.005, box_root)
# recessed front handle
add_box("CashBox_HandleRecess", (0.16, 0.004, 0.05), (0, -BD / 2 - 0.001, 0.19), M_BOX_DARK, 0.002, box_root)
add_box("CashBox_Handle", (0.13, 0.012, 0.012), (0, -BD / 2 - 0.006, 0.175), M_CHROME, 0.004, box_root)
# lid, pivot on back hinge, opened past vertical (as in the reference)
lid = link(bpy.data.objects.new("CashBoxLid", None))
lid.parent = box_root
lid.location = (0, BD / 2, BH)
add_box("CashBoxLid_Panel", (BW + 0.01, BD + 0.01, 0.012), (0, -BD / 2, 0.006), M_BOX, 0.004, lid)
add_box("CashBoxLid_LipF", (BW + 0.01, 0.012, 0.03), (0, -BD - 0.0, -0.01), M_BOX, 0.003, lid)
add_box("CashBoxLid_Tab", (0.05, 0.02, 0.012), (0, -BD - 0.01, 0.014), M_BOX_DARK, 0.002, lid)
add_box("CashBox_Hinge", (BW * 0.9, 0.018, 0.018), (0, 0, 0), M_CHROME, 0.006, lid)
lid.rotation_euler = (math.radians(-100), 0, 0)    # past vertical, leaning back

# ---------------------------------------------------------------- notes
IX0, IX1 = -BW / 2 + T, BW / 2 - T
IY0, IY1 = -BD / 2 + T + BY, BD / 2 - T + BY
NL, NW = 0.190, 0.084   # stylised scale: ~3.2 notes across the box, as in the reference

def note_mesh(name, curl, twist, crumple, seed):
    rnd = random.Random(seed)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    nx, ny = 14, 6
    verts = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = (i / nx - 0.5) * NL; y = (j / ny - 0.5) * NW
            z = curl * (x / (NL / 2)) ** 2 * 0.006 + twist * x * y * 1.2 + crumple * rnd.uniform(-1, 1) * 0.0008
            verts.append(bm.verts.new((x, y, z)))
    bm.verts.ensure_lookup_table()
    uvl = bm.loops.layers.uv.new("UVMap")
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            f = bm.faces.new((verts[a], verts[a + 1], verts[a + nx + 2], verts[a + nx + 1]))
            for lp, (di, dj) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                lp[uvl].uv = ((i + di) / nx, (j + dj) / ny)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me

notes = []
LAYERS = [(0.226, 26), (0.235, 28), (0.244, 30), (0.253, 30), (0.262, 30), (0.271, 26)]
idx = 0
for li, (z0, count) in enumerate(LAYERS):
    for k in range(count):
        den = 500 if random.random() < 0.55 else 200
        me = note_mesh(f"NoteMesh.{idx:03d}", random.uniform(-1.0, 1.6), random.uniform(-0.4, 0.4),
                       random.uniform(0.3, 1.0), idx)
        me.materials.append(M_N500 if den == 500 else M_N200)
        ob = link(bpy.data.objects.new(f"Note.{idx:03d}", me))
        ob["denom"] = den
        ob["layer"] = li
        # mostly aligned with the box (bundles were dumped), some rotated
        rz = random.choice([0, 0, math.pi]) + random.gauss(0, 0.45)
        if random.random() < 0.18: rz += math.pi / 2
        half = 0.5 * (abs(math.cos(rz)) * NL + abs(math.sin(rz)) * NW)
        halfy = 0.5 * (abs(math.sin(rz)) * NL + abs(math.cos(rz)) * NW)
        x = random.uniform(IX0 + half + 0.004, IX1 - half - 0.004)
        y = random.uniform(IY0 + halfy + 0.004, IY1 - halfy - 0.004)
        dome = 0.030 * (1 - (x / 0.29) ** 2) * (1 - ((y - BY) / 0.19) ** 2)
        ob.location = (x, y, z0 + dome + random.uniform(0, 0.006))
        ob.rotation_euler = (random.gauss(0, 0.10), random.gauss(0, 0.12), rz)
        sd = ob.modifiers.new("thick", "SOLIDIFY"); sd.thickness = 0.0005; sd.offset = 0
        notes.append(ob)
        idx += 1

# packed bed of bundles under the loose notes (fills the box)
bed = add_box("NoteBed", (BW - 2 * T - 0.002, BD - 2 * T - 0.002, 0.215), (0, BY, 0.012 + 0.1075), M_BED)
bpy.context.view_layer.objects.active = bed
bed.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.cube_project(cube_size=0.15); bpy.ops.object.mode_set(mode='OBJECT')

# ---------------------------------------------------------------- ATM cash compartment (mustard + charcoal)
CW, CD, CH = 0.80, 0.62, 0.98
CY0 = -0.29            # front opening plane
atm = link(bpy.data.objects.new("ATM", None))
add_box("ATM_Floor", (CW, CD, 0.03), (0, CY0 + CD / 2, -0.015), M_BOX_DARK, 0.004, atm)
add_box("ATM_Back", (CW, 0.03, CH), (0, CY0 + CD + 0.015, CH / 2), M_MUSTARD, 0.004, atm)
add_box("ATM_Left", (0.03, CD, CH), (-CW / 2 - 0.015, CY0 + CD / 2, CH / 2), M_MUSTARD, 0.004, atm)
add_box("ATM_Right", (0.03, CD, CH), (CW / 2 + 0.015, CY0 + CD / 2, CH / 2), M_MUSTARD, 0.004, atm)
add_box("ATM_Ceiling", (CW, CD, 0.03), (0, CY0 + CD / 2, CH + 0.015), M_MUSTARD_DEEP, 0.004, atm)
# vertical ribs / panel grooves on the walls
for i in range(7):
    x = -CW / 2 + 0.06 + i * (CW - 0.12) / 6
    add_box(f"ATM_BackRib.{i}", (0.012, 0.01, CH - 0.06), (x, CY0 + CD - 0.002, CH / 2), M_MUSTARD_DEEP, 0.003, atm)
for s in (-1, 1):
    for i in range(4):
        y = CY0 + 0.1 + i * 0.14
        add_box(f"ATM_SideRib.{s}.{i}", (0.01, 0.012, CH - 0.06), (s * (CW / 2 - 0.002), y, CH / 2), M_MUSTARD_DEEP, 0.003, atm)
# charcoal front frame of the vault opening
F = 0.07
add_box("ATM_FrameL", (F, 0.06, CH + 2 * F), (-CW / 2 - F / 2, CY0 - 0.03, CH / 2), M_BOX, 0.006, atm)
add_box("ATM_FrameR", (F, 0.06, CH + 2 * F), (CW / 2 + F / 2, CY0 - 0.03, CH / 2), M_BOX, 0.006, atm)
add_box("ATM_FrameT", (CW + 2 * F, 0.06, F), (0, CY0 - 0.03, CH + F / 2), M_BOX, 0.006, atm)
add_box("ATM_Sill", (CW + 2 * F, 0.10, 0.05), (0, CY0 - 0.04, -0.025), M_BOX, 0.008, atm)
add_box("ATM_SillChrome", (CW, 0.012, 0.012), (0, CY0 - 0.088, -0.006), M_CHROME, 0.004, atm)
# LED strip in ceiling
add_box("ATM_LED", (CW * 0.7, 0.10, 0.006), (0, CY0 + 0.16, CH - 0.004), M_LED, 0, atm)
# outer shell (mustard body, charcoal plinth) below and around
add_box("ATM_ShellL", (0.12, CD + 0.12, CH + 0.3), (-CW / 2 - F - 0.06, CY0 + CD / 2, CH / 2 - 0.05), M_MUSTARD, 0.01, atm)
add_box("ATM_ShellR", (0.12, CD + 0.12, CH + 0.3), (CW / 2 + F + 0.06, CY0 + CD / 2, CH / 2 - 0.05), M_MUSTARD, 0.01, atm)
add_box("ATM_Plinth", (CW + 0.40, CD + 0.15, 0.55), (0, CY0 + CD / 2 - 0.02, -0.30), M_BOX, 0.01, atm)
add_box("ATM_PlinthTrim", (CW + 0.42, 0.02, 0.03), (0, CY0 - 0.10, -0.06), M_CHROME, 0.005, atm)
add_box("ATM_Top", (CW + 0.40, CD + 0.15, 0.25), (0, CY0 + CD / 2, CH + 0.20), M_MUSTARD, 0.01, atm)
# open vault door, hinged on the left
door = link(bpy.data.objects.new("ATM_Door", None)); door.parent = atm
door.location = (-CW / 2 - F, CY0 - 0.06, CH / 2)
add_box("ATM_DoorSlab", (CW + 0.1, 0.09, CH + 0.1), ((CW + 0.1) / 2, -0.045, 0), M_MUSTARD, 0.01, door)
add_box("ATM_DoorInner", (CW - 0.06, 0.01, CH - 0.08), ((CW + 0.1) / 2, 0.003, 0), M_BOX, 0.004, door)
for i in range(3):
    b_ = add_box(f"ATM_DoorBolt.{i}", (0.06, 0.035, 0.035), (CW + 0.12, -0.045, -0.3 + i * 0.3), M_CHROME, 0.01, door)
door.rotation_euler = (0, 0, math.radians(-118))
# ATM screen housing above the compartment (seen in wide shots)
add_box("ATM_Fascia", (CW + 0.40, 0.08, 0.30), (0, CY0 - 0.08, CH + 0.22), M_BOX, 0.01, atm)

# ground pavement, bank brick wall behind
gr = bpy.data.meshes.new("Ground")
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=6); bm.to_mesh(gr); bm.free()
g = link(bpy.data.objects.new("Ground", gr)); g.location = (0, 0, -0.575); gr.materials.append(M_GROUND)
add_box("BankWall", (8, 0.3, 5), (-1.5, 2.2, 1.9), M_BRICK)

# chain from Phase 1/2 (truck tow chain hooked to the ATM) lying on the ground
for i in range(9):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.045, minor_radius=0.011, major_segments=32, minor_segments=12)
    ch = bpy.context.active_object; ch.name = f"Chain.{i}"
    ch.location = (-0.62 - i * 0.075, -0.55 - i * 0.03, -0.575 + 0.012 if i % 2 == 0 else -0.575 + 0.045)
    ch.rotation_euler = (0 if i % 2 == 0 else math.pi / 2, 0, math.radians(20))
    ch.scale = (1.0, 0.62, 1.0)
    ch.data.materials.append(M_CHROME)
    bpy.ops.object.shade_smooth()

# ---------------------------------------------------------------- ink / water liquid containers (filled per frame)
for nm, mat in (("InkJet", M_INK), ("WaterFlow", M_WATER)):
    mb = bpy.data.metaballs.new(nm)
    mb.resolution = 0.004; mb.render_resolution = 0.0012; mb.threshold = 0.6
    mb.update_method = 'FAST'
    mb.materials.append(mat)
    link(bpy.data.objects.new(nm, mb))
# thin water film on the notes: clear coat over what is beneath (no refraction, no dark interior)
M_WFILM = bpy.data.materials.new("WaterFilm"); M_WFILM.use_nodes = True
nt = M_WFILM.node_tree; N = nt.nodes
N.remove(N["Principled BSDF"])
tr = N.new("ShaderNodeBsdfTransparent")
gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.02
fr = N.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.33
lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
mx = N.new("ShaderNodeMixShader")
ad = N.new("ShaderNodeMath"); ad.operation = 'ADD'; ad.use_clamp = True
nt.links.new(fr.outputs[0], ad.inputs[0]); nt.links.new(lw.outputs["Facing"], ad.inputs[1])
nt.links.new(ad.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
for nm, mat in (("InkSplats", M_INK), ("WaterSplash", M_WFILM)):
    me = bpy.data.meshes.new(nm); me.materials.append(mat)
    link(bpy.data.objects.new(nm, me))

# ---------------------------------------------------------------- lights, world, camera
w = bpy.data.worlds.new("World"); scn.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.42, 0.56, 0.80, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6

def area(name, loc, rot, size, power, color=(1, 1, 1), sy=None):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.color = color
    ld.shape = 'RECTANGLE'; ld.size = size; ld.size_y = sy or size
    ob = link(bpy.data.objects.new(name, ld)); ob.location = loc; ob.rotation_euler = rot
    return ob

area("L_CeilingLED", (0, CY0 + 0.16, CH - 0.012), (0, 0, 0), CW * 0.7, 13, (0.92, 0.96, 1.0), sy=0.10)
area("L_VaultFill", (0, CY0 + 0.3, 0.75), (0, 0, 0), 0.5, 2, (1.0, 0.95, 0.88), sy=0.3)
key = area("L_Daylight", (0.6, -2.0, 1.9), (math.radians(55), 0, math.radians(15)), 1.8, 105, (1.0, 0.95, 0.88))
area("L_Rim", (-0.9, -0.8, 1.4), (math.radians(50), 0, math.radians(-50)), 0.8, 25, (0.85, 0.9, 1.0))
sun = bpy.data.lights.new("Sun", 'SUN'); sun.energy = 0.9; sun.angle = math.radians(6); sun.color = (1.0, 0.95, 0.86)
so = link(bpy.data.objects.new("Sun", sun)); so.rotation_euler = (math.radians(50), 0, math.radians(-25))

tgt = link(bpy.data.objects.new("CamTarget", None))
camd = bpy.data.cameras.new("Camera"); camd.lens = 30; camd.sensor_fit = 'VERTICAL'; camd.sensor_height = 36
camd.clip_start = 0.01; camd.clip_end = 50
camd.dof.use_dof = True; camd.dof.focus_object = tgt; camd.dof.aperture_fstop = 9.0
cam = link(bpy.data.objects.new("Camera", camd)); scn.camera = cam
c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
cam.location = (0, -0.60, 1.00); tgt.location = (0, 0.07, 0.14)

# ---------------------------------------------------------------- render settings
scn.render.engine = 'CYCLES'
cy = scn.cycles
cy.device = 'CPU'; cy.samples = 48; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.03
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 2; cy.glossy_bounces = 3; cy.transmission_bounces = 6
cy.caustics_reflective = False; cy.caustics_refractive = False; cy.blur_glossy = 1.0
scn.render.use_persistent_data = True
scn.render.resolution_x = 1080; scn.render.resolution_y = 1920; scn.render.resolution_percentage = 100
scn.render.fps = 30; scn.frame_start = 1; scn.frame_end = 180
scn.render.use_motion_blur = True; scn.render.motion_blur_shutter = 0.4
scn.view_settings.view_transform = 'Standard'
try:
    scn.view_settings.look = 'Medium High Contrast'
except TypeError:
    pass
scn.view_settings.exposure = -1.3
scn.render.image_settings.file_format = 'PNG'

os.makedirs(os.path.join(PROJ, "scene"), exist_ok=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PROJ, "scene", "atm_cashbox_master.blend"), compress=True)
print("saved; notes:", len(notes))
