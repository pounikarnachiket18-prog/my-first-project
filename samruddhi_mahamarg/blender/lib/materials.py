"""Stylised documentary palette: bright, clean, slightly saturated (matches the reference's look)."""
import bpy


def _p(name, rgb, rough=0.8, metal=0.0, emit=None, emit_str=0.0, alpha=None):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_str
    m.diffuse_color = (*rgb, 1)
    return m


def asphalt():
    """dark asphalt with subtle noise variation and tyre-wear darkening"""
    m = bpy.data.materials.get("asphalt")
    if m:
        return m
    m = bpy.data.materials.new("asphalt")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.88
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.35
    noise.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.045, 0.047, 0.052, 1)
    ramp.color_ramp.elements[1].color = (0.075, 0.077, 0.082, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    m.diffuse_color = (0.06, 0.06, 0.065, 1)
    return m


def fields():
    """Patchwork farmland: voronoi cells coloured from a Maharashtra crop palette
    (green soybean/cotton, pale wheat stubble, dark black-cotton soil), with mowing stripes."""
    m = bpy.data.materials.get("fields")
    if m:
        return m
    m = bpy.data.materials.new("fields")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mapn = nt.nodes.new("ShaderNodeMapping")
    mapn.inputs["Scale"].default_value = (1 / 90, 1 / 60, 1)       # field cells ~90 x 60 m
    nt.links.new(tc.outputs["Object"], mapn.inputs["Vector"])
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.voronoi_dimensions = "2D"
    vor.inputs["Randomness"].default_value = 0.85
    nt.links.new(mapn.outputs["Vector"], vor.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    cols = [(0.0, (0.085, 0.23, 0.04)), (0.28, (0.12, 0.28, 0.05)), (0.50, (0.07, 0.19, 0.035)),
            (0.66, (0.24, 0.27, 0.09)), (0.80, (0.13, 0.09, 0.05)), (0.90, (0.10, 0.25, 0.045))]
    er = ramp.color_ramp.elements
    er[0].position, er[0].color = cols[0][0], (*cols[0][1], 1)
    er[1].position, er[1].color = cols[1][0], (*cols[1][1], 1)
    for pos, c in cols[2:]:
        e = er.new(pos)
        e.color = (*c, 1)
    # random per cell: voronoi Color output -> separate R
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vor.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Red"], ramp.inputs["Fac"])
    # crop row stripes (wave) for texture
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 0.9
    wave.inputs["Distortion"].default_value = 0.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.12
    nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
    nt.links.new(wave.outputs["Color"], mix.inputs["B"])
    # bunds: darken cell borders (distance to edge)
    vor2 = nt.nodes.new("ShaderNodeTexVoronoi")
    vor2.voronoi_dimensions = "2D"
    vor2.feature = "DISTANCE_TO_EDGE"
    vor2.inputs["Randomness"].default_value = 0.85
    nt.links.new(mapn.outputs["Vector"], vor2.inputs["Vector"])
    edge = nt.nodes.new("ShaderNodeMapRange")
    edge.inputs["From Min"].default_value = 0.0
    edge.inputs["From Max"].default_value = 0.025
    edge.inputs["To Min"].default_value = 0.55
    edge.inputs["To Max"].default_value = 1.0
    edge.clamp = True
    nt.links.new(vor2.outputs["Distance"], edge.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(mix.outputs["Result"], mul.inputs["A"])
    comb = nt.nodes.new("ShaderNodeCombineColor")
    for k in ("Red", "Green", "Blue"):
        nt.links.new(edge.outputs["Result"], comb.inputs[k])
    nt.links.new(comb.outputs["Color"], mul.inputs["B"])
    nt.links.new(mul.outputs["Result"], b.inputs["Base Color"])
    m.diffuse_color = (0.22, 0.45, 0.08, 1)
    return m


def grass_mown():
    """bright mown verge/infield grass with stripes like the reference"""
    m = bpy.data.materials.get("grass_mown")
    if m:
        return m
    m = bpy.data.materials.new("grass_mown")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.08
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.10, 0.27, 0.045, 1)
    ramp.color_ramp.elements[1].color = (0.14, 0.33, 0.06, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    m.diffuse_color = (0.28, 0.57, 0.09, 1)
    return m


def knoll():
    """hillock: monsoon green with dry-grass patches, basalt showing on the steep flanks"""
    m = bpy.data.materials.get("knoll")
    if m:
        return m
    m = bpy.data.materials.new("knoll")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.012
    noise.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = (0.06, 0.17, 0.025, 1)
    ramp.color_ramp.elements[1].position = 0.58
    ramp.color_ramp.elements[1].color = (0.20, 0.20, 0.05, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep.inputs["Vector"])
    steep = nt.nodes.new("ShaderNodeMapRange")
    steep.inputs["From Min"].default_value = 0.80
    steep.inputs["From Max"].default_value = 0.74
    nt.links.new(sep.outputs["Z"], steep.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["B"].default_value = (0.22, 0.17, 0.12, 1)
    nt.links.new(steep.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    m.diffuse_color = (0.08, 0.18, 0.04, 1)
    return m


def palette():
    return {
        "asphalt": asphalt(),
        "fields": fields(),
        "grass": grass_mown(),
        "grass_bank": _p("grass_bank", (0.12, 0.30, 0.05), 0.95),
        "concrete": _p("concrete", (0.52, 0.50, 0.46), 0.8),
        "concrete_dark": _p("concrete_dark", (0.34, 0.33, 0.31), 0.85),
        "paint_white": _p("paint_white", (0.75, 0.75, 0.73), 0.55),
        "paint_yellow": _p("paint_yellow", (0.90, 0.66, 0.02), 0.55),
        "reflector": _p("reflector", (1.0, 0.85, 0.3), 0.3, emit=(1.0, 0.75, 0.2), emit_str=0.5),
        "metal_grey": _p("metal_grey", (0.55, 0.57, 0.6), 0.35, 0.9),
        "lamp_head": _p("lamp_head", (1, 1, 1), 0.3, emit=(1.0, 0.85, 0.6), emit_str=0.0),
        "trunk": _p("trunk", (0.22, 0.14, 0.08), 0.9),
        "leaf_a": _p("leaf_a", (0.05, 0.20, 0.03), 0.85),
        "leaf_b": _p("leaf_b", (0.08, 0.25, 0.04), 0.85),
        "leaf_c": _p("leaf_c", (0.12, 0.24, 0.04), 0.85),
        "hill": _p("hill", (0.16, 0.24, 0.14), 0.95),
        "knoll": knoll(),
        "hill_far": _p("hill_far", (0.22, 0.30, 0.34), 0.95),
        "rock": _p("rock", (0.36, 0.30, 0.26), 0.9),
        "sign_back": _p("sign_back", (0.6, 0.62, 0.64), 0.4, 0.7),
    }
