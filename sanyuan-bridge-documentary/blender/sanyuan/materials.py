"""Shared material library for the Sanyuan Bridge master scene.

Every emissive material (windows, lamps, headlights, floodlights) reads the
shared node group ``LightState``; changing its values in lighting.py switches
the whole city between DAY / SUNSET / NIGHT / SUNRISE without touching geometry.
"""
import bpy

_cache = {}


def light_state_group():
    """Node group whose outputs are the global light-state scalars."""
    g = bpy.data.node_groups.get("LightState")
    if g:
        return g
    g = bpy.data.node_groups.new("LightState", "ShaderNodeTree")
    out = g.nodes.new("NodeGroupOutput")
    for name, val in (("Night", 0.0), ("Windows", 0.0), ("Lamps", 0.0), ("Vehicle", 0.0)):
        g.interface.new_socket(name, in_out="OUTPUT", socket_type="NodeSocketFloat")
        v = g.nodes.new("ShaderNodeValue")
        v.name = name
        v.label = name
        v.outputs[0].default_value = val
        g.links.new(v.outputs[0], out.inputs[name])
    return g


def set_light_state(**vals):
    g = light_state_group()
    for k, v in vals.items():
        g.nodes[k].outputs[0].default_value = v


def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    return m, nt, nt.nodes["Material Output"]


def _bsdf(nt, color, rough=0.6, metal=0.0, spec=0.5):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
    return b


def _ls(nt):
    n = nt.nodes.new("ShaderNodeGroup")
    n.node_tree = light_state_group()
    return n


def _math(nt, op, a=None, b=None, v0=0.0, v1=0.0):
    m = nt.nodes.new("ShaderNodeMath")
    m.operation = op
    m.inputs[0].default_value = v0
    m.inputs[1].default_value = v1
    if a is not None:
        nt.links.new(a, m.inputs[0])
    if b is not None:
        nt.links.new(b, m.inputs[1])
    return m.outputs[0]


def simple(name, color, rough=0.6, metal=0.0, noise=0.0, noise_scale=2.0):
    """Plain stylised material with optional subtle colour noise (concrete etc.)."""
    if name in _cache:
        return _cache[name]
    m, nt, out = _new(name)
    b = _bsdf(nt, color, rough, metal)
    if noise > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = noise_scale
        nz.inputs["Detail"].default_value = 6
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = noise
        mix.inputs["A"].default_value = (*color, 1)
        nt.links.new(nz.outputs["Color"], mix.inputs["B"])
        nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.15
        nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs[0])
    _cache[name] = m
    return m


def emissive(name, color, strength, channel="Lamps", base=0.0, surface=(0.8, 0.8, 0.8)):
    """Light source surface. Emission = strength * (base + LightState[channel])."""
    if name in _cache:
        return _cache[name]
    m, nt, out = _new(name)
    b = _bsdf(nt, surface, 0.3)
    b.inputs["Emission Color"].default_value = (*color, 1)
    ls = _ls(nt)
    s = _math(nt, "ADD", ls.outputs[channel], None, 0, base)
    s = _math(nt, "MULTIPLY", s, None, 0, strength)
    nt.links.new(s, b.inputs["Emission Strength"])
    nt.links.new(b.outputs[0], out.inputs[0])
    _cache[name] = m
    return m


def object_color(name, rough=0.35, metal=0.15, clearcoat=True):
    """Car paint etc.: base colour comes from each object's ``color`` property."""
    if name in _cache:
        return _cache[name]
    m, nt, out = _new(name)
    b = _bsdf(nt, (0.5, 0.5, 0.5), rough, metal)
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    nt.links.new(oi.outputs["Color"], b.inputs["Base Color"])
    if clearcoat and "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = 0.6
        b.inputs["Coat Roughness"].default_value = 0.05
    nt.links.new(b.outputs[0], out.inputs[0])
    _cache[name] = m
    return m


def road(name="Road", lane_w=3.5, dash=6.0, gap=6.0, line_w=0.16, edge=0.35, lanes_total_w=14.0):
    """Asphalt with procedural dashed lane lines from UV (u, v in metres)."""
    if name in _cache:
        return _cache[name]
    m, nt, out = _new(name)
    b = _bsdf(nt, (0.06, 0.062, 0.068), 0.82)
    uv = nt.nodes.new("ShaderNodeUVMap")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs[0], sep.inputs[0])
    u, v = sep.outputs[0], sep.outputs[1]
    # lane dashes: |fract((u+lw/2)/lane_w) * lane_w - lw/2| < line_w/2
    t = _math(nt, "DIVIDE", u, None, 0, lane_w)
    t = _math(nt, "FRACT", t)
    t = _math(nt, "MULTIPLY", t, None, 0, lane_w)
    near0 = _math(nt, "LESS_THAN", t, None, 0, line_w)
    inside = _math(nt, "GREATER_THAN", u, None, 0, 1.0)
    inside2 = _math(nt, "LESS_THAN", u, None, 0, lanes_total_w - 1.0)
    d = _math(nt, "DIVIDE", v, None, 0, dash + gap)
    d = _math(nt, "FRACT", d)
    dashed = _math(nt, "LESS_THAN", d, None, 0, dash / (dash + gap))
    lane = _math(nt, "MULTIPLY", near0, inside)
    lane = _math(nt, "MULTIPLY", lane, inside2)
    lane = _math(nt, "MULTIPLY", lane, dashed)
    # solid edge lines
    e1 = _math(nt, "LESS_THAN", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", u, None, 0, edge)), None, 0, line_w / 2)
    e2 = _math(nt, "LESS_THAN", _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", u, None, 0, lanes_total_w - edge)), None, 0, line_w / 2)
    mark = _math(nt, "MAXIMUM", lane, _math(nt, "MAXIMUM", e1, e2))
    # asphalt grain + wear
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.35
    nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    asph = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(nz.outputs["Fac"], asph.inputs[0])
    asph.inputs["To Min"].default_value = 0.045
    asph.inputs["To Max"].default_value = 0.085
    col = nt.nodes.new("ShaderNodeMix")
    col.data_type = "RGBA"
    nt.links.new(mark, col.inputs["Factor"])
    nt.links.new(asph.outputs[0], col.inputs["A"])
    col.inputs["B"].default_value = (0.82, 0.82, 0.8, 1)
    nt.links.new(col.outputs["Result"], b.inputs["Base Color"])
    rough = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(mark, rough.inputs[0])
    rough.inputs["To Min"].default_value = 0.78
    rough.inputs["To Max"].default_value = 0.5
    nt.links.new(rough.outputs[0], b.inputs["Roughness"])
    nt.links.new(b.outputs[0], out.inputs[0])
    _cache[name] = m
    return m


def highlight(name, color, alpha=0.45, strength=1.5):
    """Translucent glowing overlay (yellow bridge highlight, red crack band, blue grid)."""
    if name in _cache:
        return _cache[name]
    m, nt, out = _new(name)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = alpha
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    _cache[name] = m
    return m


def building(name="Tower", palette=None, glass=(0.16, 0.24, 0.32), win_w=3.0, floor_h=3.6):
    """Skyscraper facade: window grid from world position, random lit windows at night.

    The facade colour is picked from ``palette`` per object (Object Info > Random).
    The horizontal window coordinate is x+y, so it works on any axis-aligned face.
    """
    key = name
    if key in _cache:
        return _cache[key]
    palette = palette or [(0.62, 0.48, 0.3), (0.3, 0.34, 0.4), (0.55, 0.3, 0.18), (0.26, 0.36, 0.3), (0.7, 0.62, 0.48),
                          (0.75, 0.5, 0.2), (0.38, 0.3, 0.26)]
    m, nt, out = _new(name)
    b = _bsdf(nt, (0.5, 0.5, 0.5), 0.6)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    h = _math(nt, "ADD", sep.outputs[0], sep.outputs[1])
    z = sep.outputs[2]
    hu = _math(nt, "DIVIDE", h, None, 0, win_w)
    zu = _math(nt, "DIVIDE", z, None, 0, floor_h)
    fh = _math(nt, "FRACT", hu)
    fz = _math(nt, "FRACT", zu)
    wx = _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", fh, None, 0, 0.12), _math(nt, "LESS_THAN", fh, None, 0, 0.88))
    wz = _math(nt, "MULTIPLY", _math(nt, "GREATER_THAN", fz, None, 0, 0.22), _math(nt, "LESS_THAN", fz, None, 0, 0.86))
    win = _math(nt, "MULTIPLY", wx, wz)
    # not on roofs / floors
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    nsep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], nsep.inputs[0])
    side = _math(nt, "LESS_THAN", _math(nt, "ABSOLUTE", nsep.outputs[2]), None, 0, 0.5)
    win = _math(nt, "MULTIPLY", win, side)
    # floor bands every 8 floors (gold accent band look)
    band = _math(nt, "LESS_THAN", _math(nt, "FRACT", _math(nt, "DIVIDE", z, None, 0, floor_h * 6)), None, 0, 0.05)
    # some towers get gold vertical fins (object random > 0.6)
    fin = _math(nt, "LESS_THAN", _math(nt, "FRACT", _math(nt, "DIVIDE", h, None, 0, win_w * 4)), None, 0, 0.06)
    fin = _math(nt, "MULTIPLY", fin, _math(nt, "GREATER_THAN", oi.outputs["Random"], None, 0, 0.62))
    band = _math(nt, "MAXIMUM", band, fin)
    # cell id -> random lit
    cell = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(_math(nt, "FLOOR", hu), cell.inputs[0])
    nt.links.new(_math(nt, "FLOOR", zu), cell.inputs[1])
    nt.links.new(oi.outputs["Random"], cell.inputs[2])
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "3D"
    nt.links.new(cell.outputs[0], wn.inputs["Vector"])
    wn2 = nt.nodes.new("ShaderNodeTexWhiteNoise")
    wn2.noise_dimensions = "3D"
    sc2 = nt.nodes.new("ShaderNodeVectorMath")
    sc2.operation = "SCALE"
    sc2.inputs["Scale"].default_value = 1.37
    nt.links.new(cell.outputs[0], sc2.inputs[0])
    nt.links.new(sc2.outputs[0], wn2.inputs["Vector"])
    lit = _math(nt, "GREATER_THAN", wn2.outputs["Value"], None, 0, 0.74)
    lit = _math(nt, "MULTIPLY", lit, _math(nt, "ADD", wn.outputs["Value"], None, 0, 0.35))
    warm = nt.nodes.new("ShaderNodeValToRGB")
    warm.color_ramp.elements[0].color = (1.0, 0.5, 0.18, 1)
    warm.color_ramp.elements[1].color = (1.0, 0.82, 0.6, 1)
    nt.links.new(wn.outputs["Value"], warm.inputs[0])
    # facade palette
    pr = nt.nodes.new("ShaderNodeValToRGB")
    cr = pr.color_ramp
    cr.interpolation = "CONSTANT"
    n = len(palette)
    while len(cr.elements) < n:
        cr.elements.new(0.5)
    for i, c in enumerate(palette):
        cr.elements[i].position = i / n
        cr.elements[i].color = (*c, 1)
    nt.links.new(oi.outputs["Random"], pr.inputs[0])
    # windows glass tint varies slightly per window (tiled glass look of the reference)
    gl = nt.nodes.new("ShaderNodeMix")
    gl.data_type = "RGBA"
    gl.inputs["A"].default_value = (glass[0] * 0.45, glass[1] * 0.5, glass[2] * 0.6, 1)
    gl.inputs["B"].default_value = (glass[0] * 1.5, glass[1] * 1.45, glass[2] * 1.35, 1)
    gsq = _math(nt, "POWER", wn.outputs["Value"], None, 0, 2.0)
    nt.links.new(gsq, gl.inputs["Factor"])
    # ~18 % of panes catch the low sun (gold glint tiles seen in the reference)
    glint = nt.nodes.new("ShaderNodeMix")
    glint.data_type = "RGBA"
    nt.links.new(_math(nt, "GREATER_THAN", wn2.outputs["Value"], None, 0, 0.82), glint.inputs["Factor"])
    nt.links.new(gl.outputs["Result"], glint.inputs["A"])
    glint.inputs["B"].default_value = (0.75, 0.48, 0.16, 1)
    base = nt.nodes.new("ShaderNodeMix")
    base.data_type = "RGBA"
    nt.links.new(win, base.inputs["Factor"])
    nt.links.new(pr.outputs["Color"], base.inputs["A"])
    nt.links.new(glint.outputs["Result"], base.inputs["B"])
    gold = nt.nodes.new("ShaderNodeMix")
    gold.data_type = "RGBA"
    nt.links.new(band, gold.inputs["Factor"])
    nt.links.new(base.outputs["Result"], gold.inputs["A"])
    gold.inputs["B"].default_value = (0.85, 0.58, 0.18, 1)
    nt.links.new(gold.outputs["Result"], b.inputs["Base Color"])
    rough = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(win, rough.inputs[0])
    rough.inputs["To Min"].default_value = 0.7
    rough.inputs["To Max"].default_value = 0.12
    nt.links.new(rough.outputs[0], b.inputs["Roughness"])
    met = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(_math(nt, "MAXIMUM", win, band), met.inputs[0])
    met.inputs["To Min"].default_value = 0.0
    met.inputs["To Max"].default_value = 0.55
    nt.links.new(met.outputs[0], b.inputs["Metallic"])
    # emission = win * lit * Windows * 6
    ls = _ls(nt)
    e = _math(nt, "MULTIPLY", win, lit)
    e = _math(nt, "MULTIPLY", e, ls.outputs["Windows"])
    e = _math(nt, "MULTIPLY", e, None, 0, 1.7)
    nt.links.new(warm.outputs["Color"], b.inputs["Emission Color"])
    nt.links.new(e, b.inputs["Emission Strength"])
    nt.links.new(b.outputs[0], out.inputs[0])
    _cache[key] = m
    return m


def foliage(name="Foliage"):
    if name in _cache:
        return _cache[name]
    m, nt, out = _new(name)
    b = _bsdf(nt, (0.1, 0.32, 0.06), 0.8)
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.025, 0.12, 0.015, 1)
    ramp.color_ramp.elements[1].color = (0.14, 0.32, 0.03, 1)
    nt.links.new(oi.outputs["Random"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    nt.links.new(b.outputs[0], out.inputs[0])
    _cache[name] = m
    return m


def grass(name="Grass"):
    if name in _cache:
        return _cache[name]
    m, nt, out = _new(name)
    b = _bsdf(nt, (0.1, 0.35, 0.05), 0.9)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.6
    nz.inputs["Detail"].default_value = 10
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.05, 0.22, 0.03, 1)
    ramp.color_ramp.elements[1].color = (0.2, 0.45, 0.06, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    nt.links.new(b.outputs[0], out.inputs[0])
    _cache[name] = m
    return m


def palette():
    """Named shared materials used by all builders."""
    return dict(
        concrete=simple("BridgeConcrete", (0.56, 0.47, 0.32), 0.75, noise=0.25, noise_scale=0.8),
        concrete_dark=simple("ConcreteDark", (0.38, 0.32, 0.22), 0.8, noise=0.25, noise_scale=0.8),
        wall=simple("RetainingWall", (0.6, 0.5, 0.33), 0.8, noise=0.3, noise_scale=0.5),
        pavement=simple("Pavement", (0.55, 0.5, 0.42), 0.85, noise=0.2, noise_scale=1.5),
        curb=simple("Curb", (0.7, 0.68, 0.62), 0.7),
        brick=simple("BrickPath", (0.42, 0.1, 0.06), 0.85, noise=0.3),
        ground=simple("Ground", (0.38, 0.34, 0.28), 0.9, noise=0.25, noise_scale=0.05),
        lot=simple("ParkingAsphalt", (0.09, 0.09, 0.095), 0.85, noise=0.3, noise_scale=0.5),
        white=simple("PaintWhite", (0.85, 0.85, 0.82), 0.5),
        yellow_paint=simple("PaintYellow", (0.9, 0.7, 0.08), 0.5),
        roof=simple("Roof", (0.3, 0.29, 0.28), 0.85),
        trunk=simple("Trunk", (0.2, 0.12, 0.06), 0.9),
        tire=simple("Tire", (0.02, 0.02, 0.02), 0.85),
        hub=simple("Hub", (0.6, 0.6, 0.62), 0.3, metal=0.8),
        car_glass=simple("CarGlass", (0.02, 0.03, 0.04), 0.05, metal=0.3),
        car_paint=object_color("CarPaint"),
        steel=simple("Steel", (0.42, 0.43, 0.45), 0.35, metal=0.85),
        steel_dark=simple("SteelDark", (0.12, 0.12, 0.13), 0.5, metal=0.6),
        orange=simple("MachineOrange", (0.9, 0.22, 0.02), 0.45, metal=0.1),
        crane_yellow=simple("CraneYellow", (0.95, 0.55, 0.02), 0.45, metal=0.1),
        scaffold_red=simple("ScaffoldRed", (0.75, 0.06, 0.03), 0.5, metal=0.3),
        hoarding=simple("HoardingBlue", (0.05, 0.12, 0.35), 0.6),
        deck_top=simple("NewDeckTop", (0.55, 0.2, 0.13), 0.8, noise=0.2),
        grass=grass(),
        foliage=foliage(),
        tower=building("Tower"),
        tower_glass=building("TowerGlass", palette=[(0.2, 0.28, 0.36), (0.25, 0.3, 0.33), (0.3, 0.38, 0.42)], glass=(0.12, 0.2, 0.3)),
        headlight=emissive("Headlight", (1.0, 0.95, 0.85), 40.0, "Vehicle", base=0.02),
        taillight=emissive("Taillight", (1.0, 0.02, 0.01), 25.0, "Vehicle", base=0.05, surface=(0.5, 0.02, 0.02)),
        lamp=emissive("StreetLamp", (1.0, 0.68, 0.32), 30.0, "Lamps", surface=(0.9, 0.85, 0.7)),
        flood=emissive("Floodlight", (1.0, 0.82, 0.55), 16.0, "Night", surface=(0.95, 0.95, 0.9)),
        beacon=emissive("Beacon", (1.0, 0.35, 0.02), 30.0, "Night", base=0.1, surface=(1, 0.4, 0.05)),
        hl_yellow=highlight("HL_Yellow", (1.0, 0.82, 0.15), 0.42, 2.0),
        hl_red=highlight("HL_Red", (1.0, 0.08, 0.04), 0.5, 3.0),
        hl_blue=highlight("HL_Blue", (0.15, 0.6, 1.0), 0.5, 4.0),
    )
