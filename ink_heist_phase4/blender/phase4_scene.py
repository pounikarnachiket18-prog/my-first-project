"""PHASE 4 (00:18-00:24) - stained money and bank rejection.

Builds the scene procedurally, animates it frame by frame against the
reference timing, and renders 180 frames (6 s @ 30 fps) at 1080x1920.

  python phase4_scene.py                       # build + save .blend only
  python phase4_scene.py --render              # full render
  python phase4_scene.py --render --scale 30 --samples 8 --frames 1,40,60,70,85,100,140,180
"""
import argparse, math, os, sys
import bpy, bmesh
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
TEX = os.path.join(ROOT, "textures")
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"

ap = argparse.ArgumentParser()
ap.add_argument("--render", action="store_true")
ap.add_argument("--scale", type=int, default=100)
ap.add_argument("--samples", type=int, default=28)
ap.add_argument("--frames", default="")
ap.add_argument("--out", default=os.path.join(ROOT, "frames"))
ap.add_argument("--skip-existing", action="store_true")
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

FPS, NF = 30, 180

# ---------------------------------------------------------------- palette
def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)

CREAM = srgb("EADBC0")
CREAM_D = srgb("CDB894")
MAROON = srgb("5A1A24")
MAROON_D = srgb("3E1018")
BRICK_A = srgb("B4562E")
BRICK_B = srgb("9A4426")
MUSTARD = srgb("D4A017")
CHARCOAL = srgb("2E3035")
STEEL = srgb("3B3F45")
PAVE = srgb("C79A68")
INK = srgb("9B22E0")

# ---------------------------------------------------------------- reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.frame_start, scn.frame_end = 1, NF
scn.render.fps = FPS


def link(ob):
    scn.collection.objects.link(ob)
    return ob


# ---------------------------------------------------------------- materials
def principled(name, col, rough=0.55, metal=0.0, emit=None, estr=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = emit
        b.inputs["Emission Strength"].default_value = estr
    return m


def img_mat(name, path, rough=0.6, shine=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path, check_existing=True)
    t.interpolation = "Cubic"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if shine:  # animated light sweep across the note (UV x band)
        uv = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(uv.outputs["UV"], sep.inputs[0])
        add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
        nt.links.new(sep.outputs["X"], add.inputs[0])
        nt.links.new(sep.outputs["Y"], add.inputs[1])
        add.inputs[1].default_value = 0
        val = nt.nodes.new("ShaderNodeValue"); val.name = "sweep"
        val.outputs[0].default_value = -2.0
        sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
        nt.links.new(add.outputs[0], sub.inputs[0]); nt.links.new(val.outputs[0], sub.inputs[1])
        ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
        nt.links.new(sub.outputs[0], ab.inputs[0])
        band = nt.nodes.new("ShaderNodeMath"); band.operation = "LESS_THAN"
        band.inputs[1].default_value = 0.09
        nt.links.new(ab.outputs[0], band.inputs[0])
        b.inputs["Emission Color"].default_value = srgb("FFE7A8")
        nt.links.new(band.outputs[0], b.inputs["Emission Strength"])
    return m


def tiles_mat():
    m = bpy.data.materials.new("Pavement")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.006
    br.inputs["Brick Width"].default_value = 1.2
    br.inputs["Row Height"].default_value = 1.2
    br.inputs["Color1"].default_value = PAVE
    br.inputs["Color2"].default_value = srgb("BF915F")
    br.inputs["Mortar"].default_value = srgb("7E6146")
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 12.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.6
    nt.links.new(br.outputs["Color"], mix.inputs["A"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.5, 0.4, 0.3, 1)
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs[0])
    nt.links.new(ramp.outputs["Color"], mix.inputs["B"])
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 22.0
    nz2.inputs["Detail"].default_value = 6.0
    nz2.inputs["Roughness"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
    ramp2 = nt.nodes.new("ShaderNodeValToRGB")
    ramp2.color_ramp.elements[0].position = 0.42
    ramp2.color_ramp.elements[0].color = (0.62, 0.5, 0.38, 1)
    ramp2.color_ramp.elements[1].position = 0.62
    ramp2.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(nz2.outputs["Fac"], ramp2.inputs[0])
    mix2 = nt.nodes.new("ShaderNodeMix"); mix2.data_type = "RGBA"; mix2.blend_type = "MULTIPLY"
    mix2.inputs["Factor"].default_value = 0.7
    nt.links.new(mix.outputs["Result"], mix2.inputs["A"])
    nt.links.new(ramp2.outputs["Color"], mix2.inputs["B"])
    nt.links.new(mix2.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.3
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def brick_mat():
    m = bpy.data.materials.new("Brick")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    com = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], com.inputs["X"])
    nt.links.new(sep.outputs["Z"], com.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.008
    br.inputs["Brick Width"].default_value = 0.24
    br.inputs["Row Height"].default_value = 0.082
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Color1"].default_value = BRICK_A
    br.inputs["Color2"].default_value = BRICK_B
    br.inputs["Mortar"].default_value = srgb("8F7C66")
    nt.links.new(com.outputs[0], br.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30
    nt.links.new(com.outputs[0], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.3
    nt.links.new(br.outputs["Color"], mix.inputs["A"])
    nt.links.new(nz.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.5
    bump.invert = True
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def stack_side_mat(name, scan):
    """Sides of a note bundle: purple paper edges. With scan=True the part
    left of the animated scan line shows the white paper layers (ink only on
    the faces), the rest stays solid ink."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 1.0 / 0.0034  # one paper layer
    nt.links.new(sep.outputs["Z"], mul.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
    nt.links.new(mul.outputs[0], fr.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"
    lt.inputs[1].default_value = 0.18
    nt.links.new(fr.outputs[0], lt.inputs[0])
    dark = srgb("4A0A73")
    mix1 = nt.nodes.new("ShaderNodeMix"); mix1.data_type = "RGBA"
    mix1.inputs["A"].default_value = INK
    mix1.inputs["B"].default_value = dark
    nt.links.new(lt.outputs[0], mix1.inputs["Factor"])
    out = mix1.outputs["Result"]
    if scan:
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
        gt.inputs[1].default_value = 0.62
        nt.links.new(fr.outputs[0], gt.inputs[0])
        mix2 = nt.nodes.new("ShaderNodeMix"); mix2.data_type = "RGBA"
        nt.links.new(out, mix2.inputs["A"])
        mix2.inputs["B"].default_value = srgb("F4EEF8")
        sep2 = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep2.inputs[0])
        val = nt.nodes.new("ShaderNodeValue"); val.name = "scan"
        val.outputs[0].default_value = -99
        lt2 = nt.nodes.new("ShaderNodeMath"); lt2.operation = "LESS_THAN"
        nt.links.new(sep2.outputs["X"], lt2.inputs[0]); nt.links.new(val.outputs[0], lt2.inputs[1])
        both = nt.nodes.new("ShaderNodeMath"); both.operation = "MULTIPLY"
        nt.links.new(gt.outputs[0], both.inputs[0]); nt.links.new(lt2.outputs[0], both.inputs[1])
        nt.links.new(both.outputs[0], mix2.inputs["Factor"])
        out = mix2.outputs["Result"]
    nt.links.new(out, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6
    return m


M = {
    "pave": tiles_mat(),
    "brick": brick_mat(),
    "cream": principled("Cream", CREAM, 0.6),
    "cream_d": principled("CreamDark", CREAM_D, 0.7),
    "maroon": principled("Maroon", MAROON, 0.45),
    "maroon_d": principled("MaroonDark", MAROON_D, 0.5),
    "mustard": principled("Mustard", MUSTARD, 0.4),
    "charcoal": principled("Charcoal", CHARCOAL, 0.45),
    "steel": principled("CharcoalSteel", STEEL, 0.32, 0.85),
    "chrome": principled("Chrome", srgb("D6D8DC"), 0.18, 1.0),
    "glass": principled("Glass", srgb("9FB9B4"), 0.08),
    "blind": principled("Blind", srgb("E9E4D6"), 0.6),
    "lamp": principled("Lamp", CREAM, 0.4, emit=srgb("FFE9C2"), estr=4.0),
    "letter": principled("Letter", srgb("F3E8D0"), 0.35),
    "x_red": principled("XRed", srgb("E5404E"), 0.4, emit=srgb("E5404E"), estr=0.6),
    "x_edge": principled("XEdge", srgb("FFF4E6"), 0.4),
    "scan": principled("Scan", srgb("7DF2FF"), 0.3, emit=srgb("7DF2FF"), estr=12.0),
    "light": principled("Indicator", srgb("3BEA6A"), 0.3, emit=srgb("3BEA6A"), estr=6.0),
    "side_ink": stack_side_mat("BundleSideInk", False),
    "side_scan": stack_side_mat("BundleSideScan", True),
    "n500": img_mat("Note500", os.path.join(TEX, "note500.png")),
    "n200": img_mat("Note200", os.path.join(TEX, "note200.png")),
    "n500i": img_mat("Note500Ink", os.path.join(TEX, "note500_ink.png")),
    "n200i": img_mat("Note200Ink", os.path.join(TEX, "note200_ink.png")),
    "n500i_shine": img_mat("Note500InkShine", os.path.join(TEX, "note500_ink.png"), shine=True),
}


# ---------------------------------------------------------------- geometry helpers
def box(name, size, loc, mat, rot=(0, 0, 0), bevel=0.0, parent=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me))
    ob.location = loc
    ob.rotation_euler = rot
    me.materials.append(mat)
    if bevel:
        md = ob.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = 2
    if parent:
        ob.parent = parent
    for p in me.polygons:
        p.use_smooth = False
    return ob


def note_mesh(name, w=0.20, h=0.088, wave=0.0, phase=0.0, nx=28, ny=8):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    grid = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            x, y = (u - 0.5) * w, (v - 0.5) * h
            z = wave * math.sin(u * 2 * math.pi * 1.1 + phase) + wave * 0.4 * math.sin(v * math.pi)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            for lp in f.loops:
                co = lp.vert.co
                lp[uvl].uv = (co.x / w + 0.5, co.y / h + 0.5)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def note(name, mat, loc=(0, 0, 0), rot=(0, 0, 0), wave=0.0, phase=0.0, parent=None, size=(0.20, 0.088)):
    ob = link(bpy.data.objects.new(name, note_mesh(name, size[0], size[1], wave, phase)))
    ob.data.materials.append(mat)
    ob.location = loc; ob.rotation_euler = rot
    sol = ob.modifiers.new("thick", "SOLIDIFY"); sol.thickness = 0.0007
    if parent:
        ob.parent = parent
    return ob


def empty(name, loc=(0, 0, 0)):
    e = link(bpy.data.objects.new(name, None))
    e.location = loc
    return e


def text(name, body, size, loc, rot, mat, extrude=0.01, parent=None):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.size = size
    cu.extrude = extrude
    cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.space_character = 1.08
    ob = link(bpy.data.objects.new(name, cu))
    ob.location = loc; ob.rotation_euler = rot
    cu.materials.append(mat)
    if parent:
        ob.parent = parent
    return ob


def x_stamp(name, loc, rot, s, parent=None):
    root = empty(name, loc)
    root.rotation_euler = rot
    if parent:
        root.parent = parent
    for a in (math.radians(45), math.radians(-45)):
        box(name + "_r", (s, s * 0.24, s * 0.03), (0, 0, s * 0.03), M["x_red"], rot=(0, 0, a), parent=root)
        box(name + "_e", (s * 1.12, s * 0.36, s * 0.02), (0, 0, 0), M["x_edge"], rot=(0, 0, a), parent=root)
    root.scale = (0, 0, 0)
    return root


# ---------------------------------------------------------------- world layout
WALL_Y = 1.6          # front face of the bank wall
ATM_X = -2.45         # ATM stands in front of the bank, left of the panel
STACK = Vector((ATM_X - 0.08, -0.78, 0.0))
PANEL = Vector((2.2, WALL_Y - 0.035, 1.46))

# ground
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
ground = bpy.context.active_object; ground.data.materials.append(M["pave"])

# --- bank facade (cream / brick / dark maroon)
box("Wall", (14, 0.4, 5.6), (0, WALL_Y + 0.2, 2.8), M["brick"])
box("Plinth", (14, 0.46, 0.42), (0, WALL_Y + 0.17, 0.21), M["cream_d"], bevel=0.01)
for z in (1.27, 2.12):
    box("Band", (14, 0.46, 0.1), (0, WALL_Y + 0.17, z), M["cream"], bevel=0.008)
box("Fascia", (14, 0.6, 0.86), (0, WALL_Y - 0.08, 3.78), M["maroon"], bevel=0.02)
box("FasciaTrim", (14, 0.64, 0.06), (0, WALL_Y - 0.08, 3.33), M["cream"])
box("Cornice", (14, 0.72, 0.16), (0, WALL_Y - 0.1, 4.3), M["cream"], bevel=0.01)
for i in range(-60, 61):  # dentils
    box("Dentil", (0.06, 0.08, 0.08), (i * 0.115, WALL_Y - 0.43, 4.18), M["cream"])
box("CorniceTop", (14, 0.8, 0.1), (0, WALL_Y - 0.12, 4.43), M["cream_d"])
text("SignBANK", "BANK", 0.62, (1.75, WALL_Y - 0.39, 3.74), (math.radians(90), 0, 0), M["letter"], extrude=0.02)

# window (left)
WX0, WX1 = -1.35, -0.05
box("WinFrame", (WX1 - WX0 + 0.16, 0.2, 2.86), ((WX0 + WX1) / 2, WALL_Y - 0.02, 1.92), M["cream"])
box("WinGlass", (WX1 - WX0, 0.06, 2.62), ((WX0 + WX1) / 2, WALL_Y - 0.1, 1.94), M["glass"])
for k in range(12):  # blinds behind the upper glass
    box("Blind", (WX1 - WX0 - 0.04, 0.02, 0.05), ((WX0 + WX1) / 2, WALL_Y - 0.135, 2.4 + k * 0.07), M["blind"])
box("WinMullion", (0.05, 0.08, 2.62), (WX0 + 0.42, WALL_Y - 0.13, 1.94), M["cream"])
box("WinSill", (WX1 - WX0 + 0.3, 0.3, 0.08), ((WX0 + WX1) / 2, WALL_Y - 0.12, 0.6), M["cream_d"])

# wall lamp
box("LampPlate", (0.1, 0.03, 0.26), (0.3, WALL_Y - 0.015, 2.42), M["charcoal"])
box("Lamp", (0.08, 0.08, 0.2), (0.3, WALL_Y - 0.07, 2.42), M["lamp"], bevel=0.01)
pl = bpy.data.lights.new("LampGlow", "POINT"); pl.energy = 6; pl.color = (1, 0.85, 0.6)
link(bpy.data.objects.new("LampGlow", pl)).location = (0.3, WALL_Y - 0.25, 2.42)

# door (right)
box("DoorFrame", (1.1, 0.18, 2.75), (3.55, WALL_Y - 0.01, 1.375), M["maroon_d"])
box("DoorGlass", (0.92, 0.05, 2.55), (3.55, WALL_Y - 0.09, 1.33), M["glass"])
box("DoorRail", (0.92, 0.07, 0.06), (3.55, WALL_Y - 0.11, 1.15), M["maroon_d"])
box("DoorHandle", (0.025, 0.05, 0.42), (3.18, WALL_Y - 0.16, 1.2), M["chrome"])

# wall-mounted note slot panel
panel = box("Panel", (0.62, 0.07, 0.32), PANEL, M["maroon"], bevel=0.012)
box("PanelBezel", (0.66, 0.05, 0.36), PANEL + Vector((0, 0.02, 0)), M["maroon_d"], bevel=0.01)
text("PanelBANK", "BANK", 0.095, PANEL + Vector((-0.07, -0.037, 0.045)), (math.radians(90), 0, 0), M["letter"], extrude=0.002)
indicator = box("Indicator", (0.15, 0.012, 0.06), PANEL + Vector((0.19, -0.037, -0.07)), M["light"], bevel=0.006)
box("Slot", (0.26, 0.01, 0.012), PANEL + Vector((-0.12, -0.036, -0.115)), M["charcoal"])

# --- ATM (mustard-yellow + charcoal), forced open, cash box exposed
atm = empty("ATM", (ATM_X, 0.0, 0.0))
box("ATMPlinth", (0.98, 0.84, 0.16), (0, 0, 0.08), M["charcoal"], parent=atm, bevel=0.01)
box("ATMPlinthLip", (1.0, 0.86, 0.03), (0, 0, 0.165), M["chrome"], parent=atm)
box("ATMSideL", (0.06, 0.76, 1.5), (-0.44, 0.02, 0.93), M["mustard"], parent=atm, bevel=0.01)
box("ATMSideR", (0.06, 0.76, 1.5), (0.44, 0.02, 0.93), M["mustard"], parent=atm, bevel=0.01)
box("ATMBack", (0.88, 0.06, 1.5), (0, 0.37, 0.93), M["charcoal"], parent=atm)
box("ATMTop", (0.94, 0.8, 0.07), (0, 0.02, 1.7), M["mustard"], parent=atm, bevel=0.01)
box("ATMHead", (0.88, 0.5, 0.42), (0, 0.12, 1.47), M["charcoal"], parent=atm)
box("ATMScreen", (0.5, 0.02, 0.3), (0, -0.14, 1.5), M["glass"], parent=atm)
box("ATMShelf", (0.82, 0.7, 0.04), (0, 0.02, 0.86), M["charcoal"], parent=atm)
box("ATMInnerFloor", (0.82, 0.7, 0.02), (0, 0.02, 0.19), M["charcoal"], parent=atm)
box("ATMRail", (0.82, 0.03, 0.03), (0, -0.33, 0.2), M["chrome"], parent=atm)
door = empty("ATMDoorHinge", (0.47, -0.36, 0.0)); door.parent = atm
box("ATMDoor", (0.9, 0.07, 0.66), (-0.45, -0.035, 0.53), M["mustard"], parent=door, bevel=0.012)
box("ATMDoorIn", (0.8, 0.02, 0.56), (-0.45, 0.01, 0.53), M["steel"], parent=door)
box("ATMDoorStrip", (0.9, 0.075, 0.07), (-0.45, -0.036, 0.25), M["charcoal"], parent=door)
door.rotation_euler = (0, 0, math.radians(-112))
# charcoal steel cash box (lid open) inside the lower compartment
cb = empty("CashBox", (0, 0.02, 0.2)); cb.parent = atm
box("CBBase", (0.62, 0.5, 0.03), (0, 0, 0.015), M["steel"], parent=cb)
box("CBFront", (0.62, 0.03, 0.3), (0, -0.235, 0.15), M["steel"], parent=cb, bevel=0.004)
box("CBBack", (0.62, 0.03, 0.3), (0, 0.235, 0.15), M["steel"], parent=cb, bevel=0.004)
box("CBL", (0.03, 0.5, 0.3), (-0.295, 0, 0.15), M["steel"], parent=cb, bevel=0.004)
box("CBR", (0.03, 0.5, 0.3), (0.295, 0, 0.15), M["steel"], parent=cb, bevel=0.004)
box("CBRim", (0.64, 0.52, 0.015), (0, 0, 0.3), M["chrome"], parent=cb)
lid = empty("CBLidHinge", (0, 0.25, 0.3)); lid.parent = cb
box("CBLid", (0.64, 0.52, 0.03), (0, -0.26, 0.015), M["steel"], parent=lid, bevel=0.004)
lid.rotation_euler = (math.radians(-100), 0, 0)
box("CBHandle", (0.16, 0.02, 0.03), (0, -0.255, 0.22), M["chrome"], parent=cb)
for k in range(5):  # leftover inked notes inside the box
    box("CBNotes", (0.2, 0.09, 0.02), (-0.15 + k * 0.07, -0.05 + (k % 2) * 0.08, 0.04 + k * 0.004), M["side_ink"], rot=(0, 0, 0.3 * (k - 2)), parent=cb)
# chain from the truck hook (left of the plinth)
for k in range(6):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.017,
                                     location=(ATM_X - 0.52 - k * 0.11, -0.28 - k * 0.02, 0.05 + (0.02 if k % 2 else 0)),
                                     rotation=(math.radians(90) if k % 2 else 0, 0, math.radians(8)))
    ch = bpy.context.active_object; ch.scale = (1.35, 1, 1); ch.data.materials.append(M["chrome"])
    bpy.ops.object.shade_smooth()

# --- the ink-stained notes on the ground (two bundles, carried over from Phase 3)
stack = empty("Stack", STACK)
stack.rotation_euler = (0, 0, math.radians(-3))
NW, NH = 0.20, 0.088
box("BundleLow", (NW, NH, 0.056), (0, 0, 0.028), M["side_ink"], parent=stack, bevel=0.002)
note("BundleLowTop", M["n500i"], (0, 0, 0.0565), parent=stack)
box("BundleLowStrap", (0.035, NH + 0.002, 0.057), (-0.05, 0, 0.028), M["side_ink"], parent=stack)
up = empty("BundleUp", (0.004, -0.003, 0.057)); up.parent = stack
box("BundleUpBlock", (NW, NH, 0.07), (0, 0, 0.035), M["side_scan"], parent=up, bevel=0.0015)
note("BundleUpTop", M["n500i"], (0, 0, 0.0705), parent=up)
curl_hinge = empty("CurlHinge", (0, NH / 2, 0.0712)); curl_hinge.parent = up
curl = note("CurlNote", M["n500i"], (0, -NH / 2, 0.0), parent=curl_hinge)
x1 = x_stamp("StackX", (0.0, -NH / 2 - 0.004, 0.001), (0, 0, math.radians(4)), 0.075, parent=curl_hinge)
# scan line (L-shape: across the top, down the front face)
scan = empty("ScanLine", (0, 0, 0)); scan.parent = up
box("ScanTop", (0.0022, NH + 0.006, 0.0012), (0, 0, 0.0722), M["scan"], parent=scan)
box("ScanFront", (0.0022, 0.0012, 0.071), (0, -NH / 2 - 0.0006, 0.0355), M["scan"], parent=scan)
scan.scale = (0, 0, 0)

# flying inked note (box -> wall slot -> rejected)
fly = note("FlyNote", M["n500i"], wave=0.006, phase=0.6)

# floating notes for the comparison (clean vs ink)
grp = empty("NotesGroup")
fan = empty("Fan"); fan.parent = grp
fan_specs = [("n500", -0.075, 0.0, -14, 0.004), ("n200", -0.03, 0.012, -5, 0.010), ("n500", 0.02, 0.008, 6, 0.016), ("n200", 0.07, -0.006, 16, 0.022)]
fan_notes = []
for i, (mk, dx, dz, ang, dy) in enumerate(fan_specs):
    fan_notes.append(note("Fan%d" % i, M[mk], (dx, -dy, dz), (math.radians(90), math.radians(ang), 0), wave=0.007, phase=i * 0.9, parent=fan))
purple_root = empty("PurpleRoot"); purple_root.parent = grp
purple = note("PurpleNote", M["n500i_shine"], (0, 0, 0), (math.radians(90), 0, 0), wave=0.008, phase=2.0, parent=purple_root)
x2 = x_stamp("PurpleX", (0, -0.006, 0), (math.radians(90), 0, math.radians(3)), 0.07, parent=purple_root)

# ---------------------------------------------------------------- lights / world
sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 3.6; sun.angle = math.radians(6)
sun.color = (1.0, 0.95, 0.86)
so = link(bpy.data.objects.new("Sun", sun)); so.rotation_euler = Euler((math.radians(50), math.radians(-18), math.radians(-28)))
fill = bpy.data.lights.new("Fill", "AREA"); fill.energy = 160; fill.size = 6; fill.color = (0.9, 0.93, 1.0)
fo = link(bpy.data.objects.new("Fill", fill)); fo.location = (0.5, -6, 3.5); fo.rotation_euler = (math.radians(70), 0, 0)
world = bpy.data.worlds.new("World"); scn.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = srgb("B9CCE4")
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.65

# ---------------------------------------------------------------- camera
cam_d = bpy.data.cameras.new("Cam"); cam = link(bpy.data.objects.new("Cam", cam_d)); scn.camera = cam
cam_d.sensor_fit = "AUTO"; cam_d.sensor_width = 36
aim = empty("Aim"); focus = empty("Focus")
tr = cam.constraints.new("TRACK_TO"); tr.target = aim; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
cam_d.dof.use_dof = True; cam_d.dof.focus_object = focus


# ---------------------------------------------------------------- animation (per-frame)
def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def ease_out(u):
    u = min(max(u, 0.0), 1.0)
    return 1 - (1 - u) ** 3


def lerp(a, b, u):
    if isinstance(a, (int, float)):
        return a + (b - a) * u
    return Vector(a).lerp(Vector(b), u)


def catmull(pts, u):
    """Uniform Catmull-Rom through pts, u in [0,1]."""
    n = len(pts) - 1
    s = min(u * n, n - 1e-6)
    i = int(s); t = s - i
    p0 = Vector(pts[max(i - 1, 0)]); p1 = Vector(pts[i]); p2 = Vector(pts[i + 1]); p3 = Vector(pts[min(i + 2, n)])
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)


S = STACK
NOTES_C = Vector((1.42, 0.1, 1.6))    # floating notes settle here (1 m off the wall) ...
NOTES_E = Vector((1.42, -1.26, 1.5))     # ... then drift toward the camera

# camera key poses (matched to the reference frame by frame)
A0 = dict(loc=S + Vector((0.0, -0.58, 0.58)), aim=S + Vector((0.0, -0.02, 0.04)))
A1 = dict(loc=S + Vector((0.0, -0.5, 0.5)), aim=S + Vector((0.0, -0.02, 0.05)))
W1 = dict(loc=Vector((ATM_X + 0.5, -2.55, 1.5)), aim=Vector((ATM_X + 0.02, -0.2, 0.42)))     # hard cut 19.87
W1b = dict(loc=Vector((-0.7, -2.9, 1.45)), aim=Vector((-0.4, WALL_Y, 1.1)))
W2 = dict(loc=Vector((1.55, -2.45, 1.4)), aim=Vector((2.3, WALL_Y, 1.75)))
B0 = dict(loc=PANEL + Vector((-0.12, -2.3, 0.06)), aim=PANEL + Vector((-0.1, 0.0, -0.03)))
B1 = dict(loc=PANEL + Vector((-0.2, -1.78, 0.05)), aim=PANEL + Vector((-0.17, 0.0, -0.04)))
W3 = dict(loc=PANEL + Vector((-0.75, -3.0, 0.0)), aim=PANEL + Vector((-1.05, 0.0, 0.15)))
C0 = dict(loc=Vector((1.34, -3.7, 1.35)), aim=Vector((1.36, WALL_Y, 1.75)))
C1 = dict(loc=Vector((1.4, -2.9, 1.4)), aim=Vector((1.44, WALL_Y, 1.62)))
FOC_A = S + Vector((0, 0, 0.09))


def camera_at(t):
    """t = local frame 0..179 (0 == 00:18.000). returns loc, aim, lens, fstop, focus."""
    if t <= 55:   # slow push-in on the stack
        u = smooth(t / 55)
        return lerp(A0["loc"], A1["loc"], u), lerp(A0["aim"], A1["aim"], u), 35, 3.0, FOC_A
    if t <= 60:   # hard cut to the ATM wide, fast pan right to the bank wall
        u = smooth((t - 56) / 4)
        loc = catmull([W1["loc"], W1b["loc"], W2["loc"]], u)
        a = catmull([W1["aim"], W1b["aim"], W2["aim"]], u)
        return loc, a, 26, 6.0, ATM_BOX_WORLD if t == 56 else PANEL
    if t <= 65:   # dolly in to the note slot
        u = ease_out((t - 60) / 5)
        return lerp(W2["loc"], B0["loc"], u), lerp(W2["aim"], B0["aim"], u), lerp(26, 35, u), lerp(6.0, 2.2, u), PANEL
    if t <= 90:
        u = smooth((t - 65) / 25)
        return lerp(B0["loc"], B1["loc"], u), lerp(B0["aim"], B1["aim"], u), 35, 2.2, PANEL + Vector((-0.12, -0.04, -0.03))
    if t <= 96:   # pull back, out of focus
        u = smooth((t - 90) / 6)
        loc = catmull([B1["loc"], W3["loc"], C0["loc"]], u)
        a = catmull([B1["aim"], W3["aim"], C0["aim"]], u)
        return loc, a, 35, lerp(2.2, 1.6, u), lerp(PANEL + Vector((0, -1.2, 0)), NOTES_C, u)
    u = smooth((t - 97) / 82)
    return lerp(C0["loc"], C1["loc"], u), lerp(C0["aim"], C1["aim"], u), 35, lerp(1.6, 0.55, smooth((t - 100) / 50)), notes_at(t) + Vector((0, 0, 0.03))


def notes_at(t):
    if t < 103:
        return lerp(C0["loc"] + Vector((0.4, 1.6, -0.12)), NOTES_C, ease_out((t - 97) / 6))
    u = (t - 103) / 76
    return lerp(NOTES_C, NOTES_E, 1 - (1 - u) ** 1.8)


def key_all(ob, t):
    ob.keyframe_insert("location", frame=t + 1)
    ob.keyframe_insert("rotation_euler", frame=t + 1)
    ob.keyframe_insert("scale", frame=t + 1)


def pop(t, t0, s=1.0):
    """scale pop: 0 -> 1.25 -> 1 over 5 frames."""
    if t < t0:
        return 0.0
    u = (t - t0) / 5.0
    if u >= 1:
        return s
    return s * (1.25 * math.sin(min(u, 1) * math.pi * 0.62) / math.sin(math.pi * 0.62) if u < 0.62 else 1.25 - 0.25 * smooth((u - 0.62) / 0.38))


scan_node = M["side_scan"].node_tree.nodes["scan"].outputs[0]
sweep_node = M["n500i_shine"].node_tree.nodes["sweep"].outputs[0]
light_b = M["light"].node_tree.nodes["Principled BSDF"]
GREEN, RED = srgb("3BEA6A"), srgb("FF6F86")

ATM_BOX_WORLD = Vector((ATM_X + 0.2, -0.24, 0.47))   # front-right lip of the cash box
SLOT_POS = PANEL + Vector((-0.17, -0.05, -0.12))


def bez(p0, p1, p2, p3, u):
    return (1 - u) ** 3 * p0 + 3 * (1 - u) ** 2 * u * p1 + 3 * (1 - u) * u ** 2 * p2 + u ** 3 * p3


for t in range(NF):
    f = t + 1
    # camera
    loc, a, lens, fst, foc = camera_at(t)
    cam.location = loc; aim.location = a; focus.location = foc
    cam_d.lens = lens; cam_d.dof.aperture_fstop = fst
    for ob in (cam, aim, focus):
        ob.keyframe_insert("location", frame=f)
    cam_d.keyframe_insert("lens", frame=f); cam_d.dof.keyframe_insert("aperture_fstop", frame=f)

    # scan line 18.20 -> 18.75 (t 6..22) left -> right across the upper bundle
    xs = lerp(-NW / 2 - 0.004, NW / 2 + 0.004, smooth((t - 6) / 16))
    scan.location = (xs, 0, 0)
    scan.scale = (1, 1, 1) if 6 <= t <= 23 else (0, 0, 0)
    key_all(scan, t)
    wx = (S.x + 0.004 + xs) if t >= 6 else -99
    if t > 23:
        wx = 99
    scan_node.default_value = wx
    scan_node.keyframe_insert("default_value", frame=f)

    # red X on the stack at 19.20 (t 36)
    s1 = pop(t, 36)
    x1.scale = (s1, s1, s1); key_all(x1, t)
    # top note starts to peel up at 19.80 (t 54-55), back flat after the cut
    if 53 <= t <= 55:
        uc = (t - 52) / 3
        curl_hinge.rotation_euler = (math.radians(-28) * uc, 0, 0)
        curl_hinge.location = (0, NH / 2, 0.0712 + 0.012 * uc)
    else:
        curl_hinge.rotation_euler = (0, 0, 0); curl_hinge.location = (0, NH / 2, 0.0712)
    key_all(curl_hinge, t)

    # flying inked note: at the box lip after the cut (t 56), flies to the slot (t 64),
    # light turns red at 20.50 (t 75), pushed out to the left from t 78
    if t < 56:
        fly.location = ATM_BOX_WORLD; fly.rotation_euler = (0, 0, 0); fly.scale = (0, 0, 0)
    elif t <= 64:
        u = (t - 56) / 8
        uu = smooth(u)
        p0 = ATM_BOX_WORLD; p3 = SLOT_POS
        p1 = p0 + Vector((0.9, -0.5, -0.12)); p2 = p3 + Vector((-1.6, -0.5, -0.5))
        fly.location = bez(p0, p1, p2, p3, uu)
        fly.rotation_euler = (lerp(0.25, math.radians(90), uu), 0.25 * math.sin(u * 7), lerp(0.5, 0.0, uu))
        fly.scale = (1, 1, 1)
    elif t <= 78:
        fly.location = SLOT_POS + Vector((0, 0.01 * smooth((t - 64) / 5), 0.006 * math.sin((t - 64) * 0.4) * (1 - smooth((t - 64) / 8))))
        fly.rotation_euler = (math.radians(90), 0.05, 0); fly.scale = (1, 1, 1)
    else:
        u = (t - 78) / 17
        uu = smooth(u)
        fly.location = SLOT_POS + Vector((0, 0.01, 0)) + Vector((-0.5 * uu * uu, -0.12 * uu, -0.03 * uu))
        fly.rotation_euler = (math.radians(90) - 0.2 * uu, 0.05 + 0.25 * uu, 0.3 * uu)
        fly.scale = (1, 1, 1) if t < 95 else (0, 0, 0)
    key_all(fly, t)

    # indicator light green -> red at 20.50 (t 75)
    red = t >= 75
    col = RED if red else GREEN
    light_b.inputs["Base Color"].default_value = col
    light_b.inputs["Emission Color"].default_value = col
    light_b.inputs["Emission Strength"].default_value = 10.0 if red else 6.0
    for k in ("Base Color", "Emission Color", "Emission Strength"):
        light_b.inputs[k].keyframe_insert("default_value", frame=f)

    # comparison notes: fly in from close bottom-right at 21.25 (t 97) and settle away from
    # camera by t 103; purple note rises above the clean fan 22.25-22.7 (t 127-140),
    # light sweep 22.7-23.0 (t 141-150), X at 23.9 (t 177); clean fan drifts down/forward.
    if t < 97:
        grp.location = notes_at(97); grp.scale = (0, 0, 0)
    else:
        u = ease_out((t - 97) / 6)
        bob = 0.006 * math.sin(t * 0.18)
        grp.location = notes_at(t) + Vector((0, 0, bob))
        grp.rotation_euler = (0, lerp(-0.45, 0.0, u) + 0.03 * math.sin(t * 0.11), lerp(0.5, 0.0, u))
        grp.scale = (1.9, 1.9, 1.9)
    key_all(grp, t)
    ur = smooth((t - 127) / 13)
    purple_root.location = (lerp(0.0, -0.005, ur), lerp(0.03, 0.0, ur), lerp(0.035, 0.135, ur))
    purple_root.rotation_euler = (0, lerp(0.08, -0.03, ur) + 0.025 * math.sin(t * 0.13 + 1), 0)
    key_all(purple_root, t)
    uf = smooth((t - 127) / 52)
    fan.location = (lerp(0, 0.01, uf), lerp(0, -0.17, uf), lerp(0, -0.06, uf))
    fan.rotation_euler = (lerp(0, -0.12, uf), 0.03 * math.sin(t * 0.15), 0)
    key_all(fan, t)
    sweep_node.default_value = lerp(-0.3, 2.3, (t - 141) / 9) if 141 <= t <= 150 else -2.0
    sweep_node.keyframe_insert("default_value", frame=f)
    s2 = pop(t, 176)
    x2.scale = (s2, s2, s2); key_all(x2, t)


# constant interpolation for the step-like values
for m in (M["side_scan"], M["n500i_shine"], M["light"]):
    ad = m.node_tree.animation_data
    if ad and ad.action:
        for layer in getattr(ad.action, "layers", []):
            pass
for ob in bpy.data.objects:
    ad = ob.animation_data
    if ad and ad.action:
        try:
            fcs = ad.action.fcurves
        except AttributeError:
            fcs = [fc for l in ad.action.layers for s in l.strips for cb_ in s.channelbags for fc in cb_.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
                if ob.name in ("Cam", "Aim", "Focus") and int(round(kp.co.x)) == 56:
                    kp.interpolation = "CONSTANT"   # hard cut 19.83 -> 19.87
cad = cam_d.animation_data
if cad and cad.action:
    try:
        fcs = cad.action.fcurves
    except AttributeError:
        fcs = [fc for l in cad.action.layers for s_ in l.strips for cb_ in s_.channelbags for fc in cb_.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT" if int(round(kp.co.x)) == 56 else "LINEAR"

# ---------------------------------------------------------------- render settings
r = scn.render
r.engine = "CYCLES"
scn.cycles.device = "CPU"
scn.cycles.samples = args.samples
scn.cycles.use_adaptive_sampling = True
scn.cycles.adaptive_threshold = 0.05
scn.cycles.use_denoising = True
scn.cycles.max_bounces = 4
scn.cycles.diffuse_bounces = 2
scn.cycles.glossy_bounces = 2
scn.cycles.transmission_bounces = 2
scn.cycles.caustics_reflective = False
scn.cycles.caustics_refractive = False
r.resolution_x, r.resolution_y = 1080, 1920
r.resolution_percentage = args.scale
r.use_motion_blur = True
r.motion_blur_shutter = 0.05
r.motion_blur_position = "START"
r.image_settings.file_format = "PNG"
r.use_persistent_data = True
scn.view_settings.view_transform = "Standard"
try:
    scn.view_settings.look = "AgX - Medium High Contrast"
except TypeError:
    pass
scn.view_settings.exposure = -0.35

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "phase4.blend"))

if args.render:
    os.makedirs(args.out, exist_ok=True)
    frames = [int(x) for x in args.frames.split(",")] if args.frames else list(range(1, NF + 1))
    for f in frames:
        if args.skip_existing and os.path.exists(os.path.join(args.out, "f%04d.png" % f)):
            continue
        scn.frame_set(f)
        r.filepath = os.path.join(args.out, "f%04d.png" % f)
        bpy.ops.render.render(write_still=True)
        print("rendered", f, flush=True)
