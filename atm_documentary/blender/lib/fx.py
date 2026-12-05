"""Overheat FX: procedural smoke and fire as animated Cycles volumes (no baking).

Both are cube domains with a Principled Volume whose density comes from 4D noise
(w = time) advected upward, shaped by falloff masks. Strength over time is a driver
expression of `frame`, so nothing needs keyframes."""
import bpy
from .common import collection, link


def _math(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _driver_value(nt, expr):
    v = nt.nodes.new("ShaderNodeValue")
    fc = v.outputs[0].driver_add("default_value")
    fc.driver.expression = expr
    return v.outputs[0]


def _domain(name, center, size, coll):
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = center
    ob.scale = size
    ob.visible_shadow = True
    link(ob, coll)
    return ob


def _volume_mat(name, kind, gate_expr, speed=0.35, scale=3.2):
    """kind 'smoke' or 'fire'. Object coords run -1..1 across the domain."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    x, y, z = sep.outputs[0], sep.outputs[1], sep.outputs[2]
    t = _driver_value(nt, "frame/30.0")
    gate = _driver_value(nt, gate_expr)
    # advect upward: sample noise at (x, y, z - t*speed)
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(x, comb.inputs[0])
    nt.links.new(y, comb.inputs[1])
    nt.links.new(_math(nt, "SUBTRACT", z, _math(nt, "MULTIPLY", t, speed * 2.0)), comb.inputs[2])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.6
    nt.links.new(comb.outputs[0], noise.inputs["Vector"])
    nt.links.new(_math(nt, "MULTIPLY", t, 0.6), noise.inputs["W"])
    n = noise.outputs["Fac"]
    # radial falloff (column) and height falloff (z from -1 bottom to +1 top)
    r2 = _math(nt, "ADD", _math(nt, "MULTIPLY", x, x), _math(nt, "MULTIPLY", y, y))
    zz = _math(nt, "MULTIPLY", _math(nt, "ADD", z, 1.0), 0.5)  # 0..1
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    if kind == "smoke":
        # column widens with height; smoke fills upward as gate rises (gate 0..1 = fill height)
        width = _math(nt, "ADD", 0.25, _math(nt, "MULTIPLY", zz, 0.75))
        radial = _math(nt, "SUBTRACT", 1.0, _math(nt, "DIVIDE", r2, _math(nt, "MULTIPLY", width, width)), clamp=True)
        top = _math(nt, "DIVIDE", _math(nt, "SUBTRACT", gate, zz), 0.25, clamp=True)
        wisps = _math(nt, "POWER", _math(nt, "DIVIDE", _math(nt, "SUBTRACT", n, 0.42), 0.4, clamp=True), 1.6)
        dens = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", wisps, radial), top)
        nt.links.new(_math(nt, "MULTIPLY", dens, 22.0), vol.inputs["Density"])
        vol.inputs["Color"].default_value = (0.55, 0.55, 0.57, 1)
        vol.inputs["Anisotropy"].default_value = 0.3
    else:
        # flames: dense at the bottom, licking upward, hot core
        radial = _math(nt, "SUBTRACT", 1.0, _math(nt, "DIVIDE", r2, 0.7), clamp=True)
        rise = _math(nt, "SUBTRACT", 1.0, _math(nt, "POWER", zz, 0.8), clamp=True)
        flame = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", radial, rise), _math(nt, "DIVIDE", _math(nt, "SUBTRACT", n, 0.30), 0.22, clamp=True))
        flame = _math(nt, "MULTIPLY", flame, gate)
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        cr = ramp.color_ramp
        cr.elements[0].position = 0.0
        cr.elements[0].color = (0.6, 0.05, 0.0, 1)
        cr.elements[1].position = 1.0
        cr.elements[1].color = (1.0, 0.75, 0.25, 1)
        e = cr.elements.new(0.5)
        e.color = (1.0, 0.3, 0.02, 1)
        nt.links.new(flame, ramp.inputs[0])
        nt.links.new(ramp.outputs[0], vol.inputs["Emission Color"])
        nt.links.new(_math(nt, "MULTIPLY", _math(nt, "POWER", flame, 1.2), 450.0), vol.inputs["Emission Strength"])
        nt.links.new(_math(nt, "MULTIPLY", flame, 1.5), vol.inputs["Density"])
        vol.inputs["Color"].default_value = (0.05, 0.03, 0.02, 1)
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    return m


def build(smoke_gate, fire_gate, coll_name="FX", smoke=True, detail=6.0):
    """smoke_gate/fire_gate: driver expressions of `frame` returning 0..1."""
    c = collection(coll_name)
    if smoke:
        sm = _domain("FX_Smoke", (0.0, -0.45, 1.25), (0.75, 0.75, 1.2), c)
        sm.data.materials.append(_volume_mat("FX_SmokeVol", "smoke", smoke_gate, speed=0.3, scale=2.6))
    fmat = _volume_mat("FX_FireVol", "fire", fire_gate, speed=0.9, scale=4.5)
    for nd in fmat.node_tree.nodes:
        if nd.type == "TEX_NOISE":
            nd.inputs["Detail"].default_value = detail
    # in front of the cassettes (seen through the open door) and along the open left side
    fire = _domain("FX_Fire", (-0.04, -0.61, 0.40), (0.30, 0.09, 0.34), c)
    fire.data.materials.append(fmat)
    fire2 = _domain("FX_FireSide", (-0.36, -0.36, 0.42), (0.07, 0.26, 0.36), c)
    fire2.data.materials.append(fmat)
    # warm flicker light from the fire
    L = bpy.data.lights.new("FX_FireLight", "POINT")
    L.color = (1.0, 0.45, 0.12)
    L.shadow_soft_size = 0.2
    fc = L.driver_add("energy")
    fc.driver.expression = f"({fire_gate}) * (90 + 35*sin(frame*1.7) + 20*sin(frame*3.1))"
    lo = bpy.data.objects.new("FX_FireLight", L)
    lo.location = (-0.05, -0.75, 0.45)
    link(lo, c)
    return c
