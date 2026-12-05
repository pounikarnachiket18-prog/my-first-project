"""ATM lobby — same layout as the reference: one long back wall (light horizontal
panelling below, dark upper band), a speckled stone floor, a coloured skirting band,
and a corner on the left. Re-skinned: graphite upper wall, warm-grey panels,
dark terrazzo floor, graphite skirting with a thin orange LED line."""
import bpy
from .common import (box, collection, mat_basic, mat_painted_metal, mat_emission, BRAND, link)

WALL_Y = 0.0          # back wall plane (objects stand at y < 0)
PANEL_TOP = 1.95      # top of the light panelling


def mat_terrazzo():
    m = bpy.data.materials.get("Terrazzo")
    if m:
        return m
    m = bpy.data.materials.new("Terrazzo")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 140.0
    vor2 = nt.nodes.new("ShaderNodeTexVoronoi")
    vor2.inputs["Scale"].default_value = 45.0
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    for v in (vor, vor2):
        nt.links.new(tc.outputs["Object"], v.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.05, 0.05, 0.055, 1)
    cr.elements[1].position = 0.55
    cr.elements[1].color = (0.085, 0.085, 0.09, 1)
    e = cr.elements.new(0.8)
    e.color = (0.22, 0.22, 0.22, 1)
    e = cr.elements.new(0.93)
    e.color = (0.5, 0.48, 0.45, 1)
    cr.interpolation = "CONSTANT"
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vor.outputs["Color"], sep.inputs[0])
    sep2 = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vor2.outputs["Color"], sep2.inputs[0])
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    nt.links.new(sep.outputs[0], mx.inputs[0])
    sc2 = nt.nodes.new("ShaderNodeMath")
    sc2.operation = "MULTIPLY"
    sc2.inputs[1].default_value = 0.85
    nt.links.new(sep2.outputs[1], sc2.inputs[0])
    nt.links.new(sc2.outputs[0], mx.inputs[1])
    nt.links.new(mx.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = 0.12
    rr.inputs["To Max"].default_value = 0.32
    nt.links.new(nz.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 0.4
    b.inputs["Coat Roughness"].default_value = 0.06
    return m


def mat_wall_panel():
    m = bpy.data.materials.get("WallPanel")
    if m:
        return m
    m = bpy.data.materials.new("WallPanel")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.36, 0.36, 0.35, 1)
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Coat Weight"].default_value = 0.15
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 400
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.03
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_plaster_dark():
    m = bpy.data.materials.get("WallUpper")
    if m:
        return m
    m = bpy.data.materials.new("WallUpper")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.028, 0.03, 0.04, 1)
    b.inputs["Roughness"].default_value = 0.75
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 60
    nz.inputs["Detail"].default_value = 10
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def build(length=9.0, height=3.4, corner_x=-2.2):
    c = collection("Room")
    floor = box("Floor", (length, 6.0, 0.1), (0, -3.0, -0.05), mat_terrazzo(), bevel=0, coll=c)
    # upper wall
    box("WallUpper", (length, 0.1, height - PANEL_TOP), (0, WALL_Y + 0.05, PANEL_TOP + (height - PANEL_TOP) / 2),
        mat_plaster_dark(), bevel=0, coll=c)
    # light horizontal panelling (reference: white bands with grooves)
    pan = mat_wall_panel()
    groove = mat_basic("Groove", (0.08, 0.08, 0.085), rough=0.6)
    n = 5
    band_h = (PANEL_TOP - 0.14) / n
    for i in range(n):
        z0 = 0.14 + i * band_h
        box(f"Panel{i}", (length, 0.04, band_h - 0.012), (0, WALL_Y - 0.02, z0 + band_h / 2),
            pan, bevel=0.006, segs=2, coll=c)
        box(f"Groove{i}", (length, 0.03, 0.014), (0, WALL_Y - 0.005, z0), groove, bevel=0, coll=c)
    # chair-rail metal trim at top of panelling
    box("Trim", (length, 0.05, 0.03), (0, WALL_Y - 0.025, PANEL_TOP), mat_painted_metal("TrimMetal", (0.25, 0.25, 0.27)),
        bevel=0.004, coll=c)
    # skirting: graphite + thin orange LED reveal (selective brand accent)
    sk = mat_painted_metal("Skirting", BRAND["graphite"], rough=0.4)
    box("Skirting", (length, 0.05, 0.14), (0, WALL_Y - 0.04, 0.07), sk, bevel=0.003, coll=c)
    box("SkirtLED", (length, 0.012, 0.008), (0, WALL_Y - 0.066, 0.145),
        mat_emission("LED_Orange", BRAND["orange"], 6.0), bevel=0, coll=c)
    # left corner wall (reference shows a corner on the left)
    box("WallLeft", (0.1, 6.0, height), (corner_x - 0.05, -3.0, height / 2), mat_plaster_dark(), bevel=0, coll=c)
    box("WallLeftPanel", (0.04, 6.0, PANEL_TOP), (corner_x + 0.02, -3.0, PANEL_TOP / 2), pan, bevel=0.004, coll=c)
    box("SkirtingLeft", (0.05, 6.0, 0.14), (corner_x + 0.065, -3.0, 0.07), sk, bevel=0.003, coll=c)
    # ceiling
    box("Ceiling", (length, 6.0, 0.1), (0, -3.0, height + 0.05), mat_basic("Ceiling", (0.05, 0.05, 0.055), 0.8),
        bevel=0, coll=c)
    return c
