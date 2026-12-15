"""Shared material library for the 5-phase ATM heist film.

Every phase imports these definitions so colours and surface response never
change between phases.  Colours are given in sRGB hex and converted to linear.
"""
import bpy

# ---------------------------------------------------------------- palette ---
PALETTE = {
    # vehicle
    "truck_black": "#121314",      # matte black paint
    "truck_trim": "#2a2c2e",
    "rubber": "#161616",
    # bank (cream / brick / dark maroon)
    "brick_a": "#9a4a2c",
    "brick_b": "#b45e38",
    "brick_c": "#7e3a22",
    "mortar": "#cbbfa6",
    "cream": "#eadcb8",
    "cream_dark": "#cdbb92",
    "maroon": "#5a0f1c",
    "maroon_dark": "#3c0912",
    "stucco": "#d9ccb0",
    "door_frame": "#2b2522",
    # ATM (mustard yellow / charcoal grey)
    "mustard": "#d19a1e",
    "charcoal": "#33373b",
    "charcoal_dark": "#1f2225",
    "console": "#a9adb0",
    # ground
    "concrete_a": "#a7825a",
    "concrete_b": "#94714c",
    # steel
    "steel": "#b9bcbf",
}


def srgb(hexstr, a=1.0):
    h = hexstr.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        c = c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
        out.append(c)
    return (*out, a)


def C(name, a=1.0):
    return srgb(PALETTE[name], a)


def _new(name):
    m = bpy.data.materials.get(name)
    if m:
        return m, None
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt


def principled(name, color, rough=0.5, metal=0.0, spec=0.5, coat=0.0,
               emit=None, emit_strength=0.0, transmission=0.0, alpha=1.0):
    m, nt = _new(name)
    if nt is None:
        return m
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = color
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Transmission Weight"].default_value = transmission
    p.inputs["Alpha"].default_value = alpha
    if emit is not None:
        p.inputs["Emission Color"].default_value = emit
        p.inputs["Emission Strength"].default_value = emit_strength
    m.diffuse_color = color
    return m


def _world_xz(nt):
    """Vector (x, z) of the world-space position, for facade mapping."""
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    nt.links.new(sep.outputs["Y"], comb.inputs["Z"])
    return comb.outputs[0]


def brick():
    m, nt = _new("Bank brick")
    if nt is None:
        return m
    p = nt.nodes["Principled BSDF"]
    vec = _world_xz(nt)
    b = nt.nodes.new("ShaderNodeTexBrick")
    b.offset = 0.5
    b.inputs["Color1"].default_value = C("brick_a")
    b.inputs["Color2"].default_value = C("brick_b")
    b.inputs["Mortar"].default_value = C("mortar")
    b.inputs["Scale"].default_value = 1.0
    b.inputs["Mortar Size"].default_value = 0.010
    b.inputs["Mortar Smooth"].default_value = 0.2
    b.inputs["Bias"].default_value = 0.0
    b.inputs["Brick Width"].default_value = 0.225
    b.inputs["Row Height"].default_value = 0.075
    nt.links.new(vec, b.inputs["Vector"])
    # extra per-brick tone variation with noise
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 3.0
    n.inputs["Detail"].default_value = 6.0
    nt.links.new(vec, n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.35
    nt.links.new(b.outputs["Color"], mix.inputs[6])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.75, 0.72, 0.70, 1)
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1)
    nt.links.new(n.outputs["Fac"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], mix.inputs[7])
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.85
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45
    bump.inputs["Distance"].default_value = 0.01
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(b.outputs["Fac"], inv.inputs[1])
    nt.links.new(inv.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], p.inputs["Normal"])
    return m


def concrete():
    """Tan concrete plaza slabs with dark joints (matches the reference floor)."""
    m, nt = _new("Plaza concrete")
    if nt is None:
        return m
    p = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, 0.42)
    nt.links.new(geo.outputs["Position"], mp.inputs[0])
    b = nt.nodes.new("ShaderNodeTexBrick")
    b.offset = 0.0
    b.inputs["Color1"].default_value = C("concrete_a")
    b.inputs["Color2"].default_value = C("concrete_b")
    b.inputs["Mortar"].default_value = srgb("#4a3a2a")
    b.inputs["Scale"].default_value = 1.0
    b.inputs["Mortar Size"].default_value = 0.012
    b.inputs["Bias"].default_value = -0.2
    b.inputs["Brick Width"].default_value = 3.2
    b.inputs["Row Height"].default_value = 2.4
    nt.links.new(mp.outputs[0], b.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1.4
    n.inputs["Detail"].default_value = 8.0
    n.inputs["Roughness"].default_value = 0.6
    nt.links.new(geo.outputs["Position"], n.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.80, 0.78, 0.75, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (1.05, 1.03, 1.0, 1)
    nt.links.new(n.outputs["Fac"], ramp.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(b.outputs["Color"], mix.inputs[6])
    nt.links.new(ramp.outputs[0], mix.inputs[7])
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs[3].default_value = 0.55
    rr.inputs[4].default_value = 0.8
    nt.links.new(n.outputs["Fac"], rr.inputs[0])
    nt.links.new(rr.outputs[0], p.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    nt.links.new(b.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], p.inputs["Normal"])
    return m


def dust(name, color_hex, density=1.0):
    """Soft dust puff as a camera-facing transparent shell (fast in Cycles).
    Each puff is a unit icosphere.  Object colour R channel = fade (0..1)."""
    m, nt = _new(name)
    if nt is None:
        return m
    out = nt.nodes["Material Output"]
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diff.inputs["Color"].default_value = srgb(color_hex)
    tl = nt.nodes.new("ShaderNodeBsdfTranslucent")
    tl.inputs["Color"].default_value = srgb(color_hex)
    dm = nt.nodes.new("ShaderNodeMixShader")
    dm.inputs[0].default_value = 0.35
    nt.links.new(diff.outputs[0], dm.inputs[1])
    nt.links.new(tl.outputs[0], dm.inputs[2])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 2.2
    nt.links.new(inv.outputs[0], pw.inputs[0])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    info = nt.nodes.new("ShaderNodeObjectInfo")
    add = nt.nodes.new("ShaderNodeVectorMath")
    add.operation = "ADD"
    sc = nt.nodes.new("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    sc.inputs["Scale"].default_value = 50.0
    nt.links.new(info.outputs["Random"], sc.inputs[0])
    nt.links.new(tc.outputs["Object"], add.inputs[0])
    nt.links.new(sc.outputs[0], add.inputs[1])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.4
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.6
    nt.links.new(add.outputs[0], noise.inputs["Vector"])
    nr = nt.nodes.new("ShaderNodeMapRange")
    nr.inputs[1].default_value = 0.30
    nr.inputs[2].default_value = 0.72
    nt.links.new(noise.outputs["Fac"], nr.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    nt.links.new(pw.outputs[0], m1.inputs[0])
    nt.links.new(nr.outputs[0], m1.inputs[1])
    sepc = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(info.outputs["Color"], sepc.inputs[0])
    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    nt.links.new(m1.outputs[0], m2.inputs[0])
    nt.links.new(sepc.outputs[0], m2.inputs[1])
    m3 = nt.nodes.new("ShaderNodeMath")
    m3.operation = "MULTIPLY"
    m3.use_clamp = True
    m3.inputs[1].default_value = 0.95 * density
    nt.links.new(m2.outputs[0], m3.inputs[0])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(m3.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(dm.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def build_all():
    """Create (or fetch) every shared material.  Returns a dict by key."""
    M = {}
    M["truck_paint"] = principled("Truck matte black", C("truck_black"), rough=0.62, spec=0.45)
    M["truck_stripe"] = principled("Truck satin stripe", srgb("#26282a"), rough=0.3, spec=0.6)
    M["truck_trim"] = principled("Truck dark trim", C("truck_trim"), rough=0.55)
    M["chrome"] = principled("Satin chrome", srgb("#c9ccce"), rough=0.18, metal=1.0)
    M["gunmetal"] = principled("Gunmetal", srgb("#5a5d60"), rough=0.35, metal=1.0)
    M["rubber"] = principled("Tyre rubber", C("rubber"), rough=0.85, spec=0.3)
    M["tail_red"] = principled("Tail light", srgb("#a01010"), rough=0.15, emit=srgb("#ff2a1a"), emit_strength=0.6)
    M["amber"] = principled("Amber lens", srgb("#d07a10"), rough=0.15, emit=srgb("#ff9a20"), emit_strength=0.3)
    M["headlamp"] = principled("Headlamp lens", srgb("#e8eef0"), rough=0.05, metal=0.3)
    M["car_glass"] = principled("Tinted glass", srgb("#0c1114"), rough=0.04, spec=0.9)
    M["brick"] = brick()
    M["cream"] = principled("Cream stone", C("cream"), rough=0.6)
    M["cream_dark"] = principled("Cream stone shade", C("cream_dark"), rough=0.65)
    M["maroon"] = principled("Maroon sign", C("maroon"), rough=0.35, spec=0.6, coat=0.3)
    M["maroon_dark"] = principled("Maroon dark", C("maroon_dark"), rough=0.4)
    M["letter_cream"] = principled("Sign letters cream", C("cream"), rough=0.3, emit=C("cream"), emit_strength=0.15)
    M["stucco"] = principled("Stucco", C("stucco"), rough=0.8)
    M["door_frame"] = principled("Bronze frame", C("door_frame"), rough=0.35, metal=0.6)
    M["win_glass"] = principled("Window glass", srgb("#b9d0cf"), rough=0.02, spec=0.8, transmission=1.0)
    M["solid_glass"] = principled("Glass dark", srgb("#3c4c50"), rough=0.05, spec=0.9)
    M["blinds"] = principled("Blinds", srgb("#b8bfbc"), rough=0.5)
    M["interior"] = principled("Dim interior", srgb("#4a4f50"), rough=0.9)
    M["lamp_glow"] = principled("Sconce glow", srgb("#fff2d8"), rough=0.3, emit=srgb("#fff0d0"), emit_strength=2.0)
    M["mustard"] = principled("ATM mustard", C("mustard"), rough=0.32, spec=0.55, coat=0.25)
    M["charcoal"] = principled("ATM charcoal", C("charcoal"), rough=0.4, spec=0.5, coat=0.15)
    M["charcoal_dark"] = principled("ATM charcoal dark", C("charcoal_dark"), rough=0.45)
    M["console"] = principled("ATM console silver", C("console"), rough=0.3, metal=0.7)
    M["keys"] = principled("ATM keys", srgb("#d8dadc"), rough=0.35, metal=0.5)
    M["slot"] = principled("ATM slot black", srgb("#0a0a0b"), rough=0.5)
    M["screen"] = principled("ATM screen", srgb("#203040"), rough=0.1, emit=srgb("#cfe6ff"), emit_strength=1.6)
    M["concrete"] = concrete()
    M["chunk"] = principled("Concrete chunk", srgb("#c8c0b2"), rough=0.9)
    M["steel"] = principled("Chain steel", C("steel"), rough=0.28, metal=1.0)
    M["dust_wheel"] = dust("Dust wheel", "#77695a", density=1.0)
    M["dust_ground"] = dust("Dust ground", "#bdb09c", density=1.0)
    M["sky_dark"] = principled("Lamp post", srgb("#2a2a2a"), rough=0.5, metal=0.4)
    M["leaf"] = principled("Palm leaf", srgb("#2f4a22"), rough=0.7)
    return M
