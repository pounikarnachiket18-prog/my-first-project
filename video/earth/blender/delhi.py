"""New Delhi landmarks for the 90 s reel, built procedurally at real-world scale (metres).

Coordinates follow the rest of the kit: +X = EAST (direction of Earth's rotation), +Y = north, +Z = up.
  * Kartavya Path runs east-west along X and ends at India Gate (x = 0); Rashtrapati Bhavan sits far west on Raisina Hill.
  * India Gate: 42 m triumphal arch, ~30 m wide (N-S) and ~9 m deep, arch opening along the avenue, stepped attic,
    shallow bowl on top, "INDIA" inscribed on the attic; the canopy (chhatri) ~150 m to the east.
  * Sansad Bhavan (the circular Parliament House): ~170 m diameter, red sandstone ground storey, upper veranda with a
    ring of 144 cream sandstone columns, central drum and low dome, national flag on the roof.
The landmarks are shown riding out the storm; they are never destroyed in the reel.
"""
import math, random
import bpy
from mathutils import Vector
from common import new_mat, link_obj, set_mat, principled, emission_mat
from india import MB, paint_material, mats as india_mats, leaf_material
from common import gradient_world, sun_light
from city import fog_all

_D = {}


def dmats():
    if _D:
        return _D
    _D["buff"] = paint_material((0.80, 0.66, 0.52), "SandstoneBuff")      # Bharatpur sandstone
    _D["red"] = paint_material((0.58, 0.29, 0.21), "SandstoneRed")
    _D["cream"] = paint_material((0.86, 0.78, 0.64), "SandstoneCream")
    _D["shadow"] = principled("ArchShadow", (0.25, 0.19, 0.15), rough=0.9)
    _D["grass"] = grass_material()
    _D["path"] = paint_material((0.62, 0.42, 0.34), "RedGranitePath")
    _D["paving"] = paint_material((0.72, 0.68, 0.6), "Paving")
    _D["water"] = principled("CanalWater", (0.05, 0.12, 0.14), rough=0.04, spec=0.9)
    _D["asphalt"] = paint_material((0.2, 0.2, 0.21), "DelhiAsphalt")
    _D["dome"] = paint_material((0.84, 0.74, 0.6), "DomeStone")
    _D["lamp"] = principled("LampPost", (0.08, 0.08, 0.08), rough=0.4, metal=0.8)
    _D["glow"] = emission_mat("LampGlow", (1.0, 0.92, 0.75), 3)
    return _D


def grass_material():
    m, n, l, out = new_mat("Lawn")
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.08; nz.inputs["Detail"].default_value = 6
    l.new(tc.outputs["Object"], nz.inputs[0])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.10, 0.22, 0.05, 1)
    ramp.color_ramp.elements[1].color = (0.22, 0.36, 0.09, 1)
    l.new(nz.outputs["Fac"], ramp.inputs[0])
    b = n.new("ShaderNodeBsdfPrincipled"); b.inputs["Roughness"].default_value = 0.95
    l.new(ramp.outputs[0], b.inputs["Base Color"])
    l.new(b.outputs[0], out.inputs[0])
    return m


def _text(body, loc, size, rot, mat, depth=0.12):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    t = bpy.context.active_object
    t.data.body = body
    t.data.size = size
    t.data.extrude = depth
    t.data.align_x = "CENTER"; t.data.align_y = "CENTER"
    set_mat(t, mat)
    return t


def delhi_day(sun_az=135, sun_elev=42, sun=3.6, sky=1.15, haze=0.0007):
    """Clear Delhi morning: blue sky, warm sun, light haze. Call after building (haze is applied to every material)."""
    gradient_world(top=(0.22, 0.42, 0.8), horizon=(0.8, 0.84, 0.88), strength=sky)
    el, az = math.radians(sun_elev), math.radians(sun_az)
    d = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
    sun_light("Sun", tuple(-d), strength=sun, color=(1.0, 0.95, 0.86), angle_deg=2)
    if haze > 0:
        fog_all((0.78, 0.82, 0.88), haze, 1.0)
    return d


def tree(name, loc, rng, h=10.0):
    """Light-weight avenue tree (jamun-like): trunk + 4 lumpy crown blobs."""
    M = india_mats()
    mb = MB()
    mb.cyl((0, 0, h * 0.3), 0.28, h * 0.6, 0, seg=8)
    trunk = mb.build(name + "_trunk", [M["bark"]], loc=loc)
    crowns = []
    for i in range(4):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=h * rng.uniform(0.17, 0.24),
                                              location=(loc[0] + rng.uniform(-1.6, 1.6), loc[1] + rng.uniform(-1.6, 1.6), loc[2] + h * rng.uniform(0.62, 0.9)))
        c = bpy.context.active_object; c.name = f"{name}_crown{i}"
        tex = bpy.data.textures.get("leafnoise") or bpy.data.textures.new("leafnoise", "CLOUDS")
        tex.noise_scale = 0.25
        dm = c.modifiers.new("d", "DISPLACE"); dm.texture = tex; dm.strength = 0.9
        for p in c.data.polygons:
            p.use_smooth = True
        set_mat(c, M["leaf"])
        c.parent = trunk
        c.matrix_parent_inverse = trunk.matrix_world.inverted()
        crowns.append(c)
    return trunk, crowns


# ---------------------------------------------------------------- India Gate
def india_gate(loc=(0.0, 0.0, 0.0)):
    """Arch opening runs along X (you look through it down Kartavya Path)."""
    M = dmats()
    x0, y0, z0 = loc
    mb = MB()
    D, Wh = 9.4, 15.0                      # depth (X), half-width (Y)
    aw, ah = 4.6, 19.5                     # arch half-width, spring height of the round top
    # stepped red sandstone plinth
    mb.box((0, 0, 0.6), (D + 6, 2 * Wh + 6, 1.2), 1)
    mb.box((0, 0, 1.6), (D + 3, 2 * Wh + 3, 0.8), 1)
    base = 2.0
    # two piers
    for s in (-1, 1):
        mb.box((0, s * (aw + (Wh - aw) / 2), base + 13.5), (D, Wh - aw, 27.0), 0)
        # recessed side panels and small side arches (N/S faces)
        mb.box((0, s * (Wh + 0.05), base + 9.0), (3.4, 0.2, 12.0), 2)
        for k in range(2):  # pilaster bands
            mb.box((s * 0 + (k - 0.5) * 7.0, s * (aw + (Wh - aw) / 2), base + 27.4), (1.2, Wh - aw + 0.4, 0.8), 0)
    # round-headed arch: fill above a semicircle of radius aw springing at ah
    n = 24
    for i in range(n):
        y_a = -aw + 2 * aw * i / n
        y_b = -aw + 2 * aw * (i + 1) / n
        ym = (y_a + y_b) / 2
        zc = base + ah + math.sqrt(max(0.0, aw * aw - ym * ym))
        top = base + 27.0
        mb.box((0, ym, (zc + top) / 2), (D, (y_b - y_a) + 0.02, top - zc), 0)
    # cornices and the attic
    mb.box((0, 0, base + 27.6), (D + 1.2, 2 * Wh + 1.2, 1.2), 0)
    mb.box((0, 0, base + 31.0), (D - 0.6, 2 * Wh - 4.0, 5.6), 0)       # inscription band ("INDIA")
    mb.box((0, 0, base + 34.2), (D + 0.2, 2 * Wh - 3.0, 0.8), 0)
    mb.box((0, 0, base + 36.2), (D - 2.4, 2 * Wh - 12.0, 3.2), 0)      # second attic step
    mb.box((0, 0, base + 38.0), (D - 1.6, 2 * Wh - 11.0, 0.5), 0)
    ob = mb.build("IndiaGate", [M["buff"], M["red"], M["shadow"]], loc=(x0, y0, z0))
    # shallow bowl on top (the "saucer" that crowns the monument), ~42 m overall
    bpy.ops.mesh.primitive_uv_sphere_add(radius=3.4, location=(x0, y0, z0 + base + 39.4), segments=32, ring_count=16)
    bowl = bpy.context.active_object; bowl.name = "IndiaGate_bowl"; bowl.scale = (1.0, 1.0, 0.42)
    set_mat(bowl, M["buff"])
    bpy.ops.mesh.primitive_cylinder_add(radius=1.6, depth=1.2, location=(x0, y0, z0 + base + 38.6))
    neck = bpy.context.active_object; neck.name = "IndiaGate_neck"; set_mat(neck, M["buff"])
    # "INDIA" on both faces of the attic
    for s in (-1, 1):
        _text("INDIA", (x0 + s * (D / 2 - 0.25), y0, z0 + base + 31.0), 3.2, (math.pi / 2, 0, s * math.pi / 2), M["shadow"], 0.2)
        _text("MCMXIV", (x0 + s * (D / 2 - 0.25), y0 - 9.5, z0 + base + 31.0), 1.2, (math.pi / 2, 0, s * math.pi / 2), M["shadow"], 0.1)
        _text("MCMXIX", (x0 + s * (D / 2 - 0.25), y0 + 9.5, z0 + base + 31.0), 1.2, (math.pi / 2, 0, s * math.pi / 2), M["shadow"], 0.1)
    for o in (bowl, neck):
        for p in o.data.polygons:
            p.use_smooth = True
    return ob


def canopy(loc=(150.0, 0.0, 0.0)):
    """The sandstone canopy (chhatri) east of India Gate: four piers, cornice and a dome."""
    M = dmats()
    x0, y0, z0 = loc
    mb = MB()
    mb.box((0, 0, 0.8), (14, 14, 1.6), 1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.box((sx * 4.2, sy * 4.2, 1.6 + 5.5), (1.6, 1.6, 11.0), 0)
    mb.box((0, 0, 13.2), (11.5, 11.5, 1.4), 0)
    mb.box((0, 0, 14.4), (9.5, 9.5, 1.0), 0)
    ob = mb.build("Canopy", [M["buff"], M["red"]], loc=loc)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=4.2, location=(x0, y0, z0 + 15.0), segments=32, ring_count=16)
    d = bpy.context.active_object; d.name = "Canopy_dome"; set_mat(d, M["dome"])
    for p in d.data.polygons:
        p.use_smooth = True
    return ob


# ---------------------------------------------------------------- Kartavya Path
def kartavya_path(x_min=-900.0, x_max=-20.0, rng=None, lamps=True, trees=True, plaza=True):
    """Central red-granite walkway, lawns, the long canals, tree rows and lamps. India Gate stands at x = 0."""
    rng = rng or random.Random(5)
    M = dmats()
    L = x_max - x_min
    cx = (x_min + x_max) / 2
    mb = MB()
    mb.box((cx, 0, -0.05), (L, 400, 0.1), 0)                           # lawns everywhere
    mb.box((cx, 0, 0.04), (L, 26, 0.08), 1)                            # central walkway
    for s in (-1, 1):
        mb.box((cx, s * 21, 0.04), (L, 4, 0.08), 2)                    # side paving strips
        mb.box((cx, s * 62, 0.0), (L, 7, 0.06), 3)                     # canals (water surface just above the lawn)
        mb.box((cx, s * 58.3, 0.05), (L, 0.5, 0.25), 2)               # canal kerbs
        mb.box((cx, s * 65.7, 0.05), (L, 0.5, 0.25), 2)
        mb.box((cx, s * 100, 0.02), (L, 14, 0.06), 4)                 # flanking roads (Rajpath north / south)
    # cross roads (Janpath etc.)
    for xr in (-560.0, -260.0):
        if x_min < xr < x_max:
            mb.box((xr, 0, 0.04), (16, 400, 0.08), 4)
    ob = mb.build("KartavyaPath", [M["grass"], M["path"], M["paving"], M["water"], M["asphalt"]])
    if plaza:
        # C-Hexagon plaza around India Gate
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=135, depth=0.04, location=(0, 0, 0.0))
        hx = bpy.context.active_object; hx.name = "CHexagonRoad"; set_mat(hx, M["asphalt"])
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=118, depth=0.04, location=(0, 0, 0.012))
        pl = bpy.context.active_object; pl.name = "GatePlaza"; set_mat(pl, M["grass"])
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=38, depth=0.04, location=(0, 0, 0.05))
        pv = bpy.context.active_object; pv.name = "GatePaving"; set_mat(pv, M["paving"])
    out = {"ground": ob, "trees": [], "lamps": []}
    if trees:
        for s in (-1, 1):
            for row in (74, 86):
                x = x_min + 8
                while x < x_max - 6:
                    t = tree(f"Jamun{s}_{row}_{int(x)}", (x + rng.uniform(-1.5, 1.5), s * (row + rng.uniform(-1, 1)), 0), rng, h=rng.uniform(9, 12))
                    out["trees"].append(t)
                    x += rng.uniform(16, 22)
    if lamps:
        for s in (-1, 1):
            x = x_min + 10
            while x < x_max:
                out["lamps"].append(lamp_post((x, s * 23.5, 0)))
                x += 30
    return out


def lamp_post(loc):
    M = dmats()
    mb = MB()
    mb.cyl((0, 0, 3.0), 0.09, 6.0, 0, seg=10)
    mb.box((0, 0, 0.3), (0.45, 0.45, 0.6), 0)
    mb.cyl((0, 0, 6.25), 0.28, 0.5, 1, seg=12)
    return mb.build(f"Lamp_{int(loc[0])}_{int(loc[1])}", [M["lamp"], M["glow"]], loc=loc)


def rashtrapati_far(loc=(-2300.0, 0.0, 0.0)):
    """Rashtrapati Bhavan on Raisina Hill, as it reads from India Gate: long low facade, central drum and dome."""
    M = dmats()
    x0, y0, z0 = loc
    mb = MB()
    mb.box((0, 0, 8), (60, 400, 16), 0)                                 # hill / forecourt mass
    mb.box((40, 0, 30), (90, 190, 28), 1)                               # long cream facade
    mb.box((40, 0, 45), (60, 80, 6), 1)
    mb.cyl((40, 0, 55), 26, 16, 1, seg=48)                              # drum
    ob = mb.build("RashtrapatiBhavan", [M["red"], M["cream"]], loc=loc)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=27, location=(x0 + 40, y0, z0 + 63), segments=48, ring_count=24)
    d = bpy.context.active_object; d.name = "RB_dome"; d.scale = (1, 1, 0.62); set_mat(d, M["dome"])
    for p in d.data.polygons:
        p.use_smooth = True
    return ob


# ---------------------------------------------------------------- Sansad Bhavan
def sansad_bhavan(loc=(0.0, 0.0, 0.0), columns=144):
    """The circular Parliament House (~170 m across)."""
    M = dmats()
    x0, y0, z0 = loc
    R = 85.0
    mb = MB()
    # red sandstone ground storey: ring wall with a regular rhythm of windows (dark recesses)
    mb.cyl((0, 0, 4.0), R, 8.0, 1, seg=144)
    mb.cyl((0, 0, 0.4), R + 4, 0.8, 1, seg=144)                         # plinth step
    for i in range(72):
        a = 2 * math.pi * i / 72
        mb.box((math.cos(a) * (R + 0.05), math.sin(a) * (R + 0.05), 4.2), (0.25, 2.4, 3.4), 3, rz=a)
    # upper veranda floor, set back, and the colonnade of cream columns
    mb.cyl((0, 0, 8.4), R - 0.5, 0.8, 2, seg=144)
    for i in range(columns):
        a = 2 * math.pi * i / columns
        mb.cyl((math.cos(a) * (R - 2.0), math.sin(a) * (R - 2.0), 8.8 + 4.6), 0.85, 9.2, 2, seg=12)
        mb.box((math.cos(a) * (R - 2.0), math.sin(a) * (R - 2.0), 8.8 + 0.35), (2.0, 2.0, 0.7), 2, rz=a)     # bases
        mb.box((math.cos(a) * (R - 2.0), math.sin(a) * (R - 2.0), 8.8 + 9.0), (2.0, 2.0, 0.6), 2, rz=a)      # capitals
    mb.cyl((0, 0, 13.0), R - 7.0, 9.0, 3, seg=96)                       # shaded inner wall behind the columns
    # entablature, chhajja (deep overhang) and parapet
    mb.cyl((0, 0, 18.6), R + 0.8, 1.4, 2, seg=144)
    mb.cyl((0, 0, 19.6), R + 2.2, 0.35, 2, seg=144)
    mb.cyl((0, 0, 20.6), R - 0.2, 1.6, 1, seg=144)
    # roof deck, inner ring blocks and the central hall: drum + low dome
    mb.cyl((0, 0, 21.5), R - 1.5, 0.2, 4, seg=96)                     # light roof deck
    mb.cyl((0, 0, 23.0), 34.0, 6.0, 2, seg=72)
    mb.cyl((0, 0, 26.8), 26.0, 2.0, 2, seg=72)
    ob = mb.build("SansadBhavan", [M["buff"], M["red"], M["cream"], M["shadow"], M["paving"]], loc=loc)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=25.0, location=(x0, y0, z0 + 27.6), segments=64, ring_count=32)
    d = bpy.context.active_object; d.name = "Sansad_dome"; d.scale = (1, 1, 0.34); set_mat(d, M["dome"])
    for p in d.data.polygons:
        p.use_smooth = True
    # grounds: lawn, ring road, paving
    bpy.ops.mesh.primitive_plane_add(size=4000, location=(x0, y0, z0 - 0.12))
    gp = bpy.context.active_object; gp.name = "SansadGrounds"; set_mat(gp, M["grass"])
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=R + 60, depth=0.1, location=(x0, y0, z0 - 0.05))
    g = bpy.context.active_object; g.name = "SansadLawn"; set_mat(g, M["grass"])
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=R + 14, depth=0.12, location=(x0, y0, z0 - 0.02))
    rr = bpy.context.active_object; rr.name = "SansadRingRoad"; set_mat(rr, M["paving"])
    flag = national_flag((x0, y0 + 30, z0 + 20.0), mast=14.0)
    return {"building": ob, "dome": d, "flag": flag}


def flag_material():
    """Saffron / white / green tricolour with a navy Ashoka Chakra (24 spokes), procedural on the flag's UVs."""
    m, n, l, out = new_mat("Tiranga")
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["UV"], sep.inputs[0])
    ramp = n.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (0.04, 0.36, 0.06, 1)             # green (bottom)
    e[1].position = 0.333; e[1].color = (0.95, 0.95, 0.95, 1)           # white
    e3 = e.new(0.667); e3.color = (1.0, 0.36, 0.05, 1)                  # saffron (top)
    l.new(sep.outputs["Y"], ramp.inputs[0])
    # chakra: ring + spokes around UV (0.5, 0.5); flag aspect 3:2
    sx = n.new("ShaderNodeMath"); sx.operation = "SUBTRACT"; sx.inputs[1].default_value = 0.5; l.new(sep.outputs["X"], sx.inputs[0])
    sx2 = n.new("ShaderNodeMath"); sx2.operation = "MULTIPLY"; sx2.inputs[1].default_value = 1.5; l.new(sx.outputs[0], sx2.inputs[0])
    sy = n.new("ShaderNodeMath"); sy.operation = "SUBTRACT"; sy.inputs[1].default_value = 0.5; l.new(sep.outputs["Y"], sy.inputs[0])
    cmb = n.new("ShaderNodeCombineXYZ"); l.new(sx2.outputs[0], cmb.inputs[0]); l.new(sy.outputs[0], cmb.inputs[1])
    ln = n.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; l.new(cmb.outputs[0], ln.inputs[0])
    ring = n.new("ShaderNodeMapRange"); ring.inputs[1].default_value = 0.125; ring.inputs[2].default_value = 0.14
    l.new(ln.outputs["Value"], ring.inputs[0])            # 1 outside r=0.14
    inner = n.new("ShaderNodeMapRange"); inner.inputs[1].default_value = 0.12; inner.inputs[2].default_value = 0.105
    l.new(ln.outputs["Value"], inner.inputs[0])           # 1 inside r=0.105
    at = n.new("ShaderNodeMath"); at.operation = "ARCTAN2"; l.new(sy.outputs[0], at.inputs[0]); l.new(sx2.outputs[0], at.inputs[1])
    sp = n.new("ShaderNodeMath"); sp.operation = "MULTIPLY"; sp.inputs[1].default_value = 24.0; l.new(at.outputs[0], sp.inputs[0])
    cs = n.new("ShaderNodeMath"); cs.operation = "COSINE"; l.new(sp.outputs[0], cs.inputs[0])
    spoke = n.new("ShaderNodeMapRange"); spoke.inputs[1].default_value = 0.86; spoke.inputs[2].default_value = 0.93; l.new(cs.outputs[0], spoke.inputs[0])
    inside = n.new("ShaderNodeMath"); inside.operation = "MULTIPLY"; l.new(inner.outputs[0], inside.inputs[0]); l.new(spoke.outputs[0], inside.inputs[1])
    ringm = n.new("ShaderNodeMath"); ringm.operation = "SUBTRACT"; ringm.inputs[0].default_value = 1.0; l.new(ring.outputs[0], ringm.inputs[1])
    ringb = n.new("ShaderNodeMath"); ringb.operation = "SUBTRACT"; l.new(ringm.outputs[0], ringb.inputs[0]); l.new(inner.outputs[0], ringb.inputs[1])
    navy = n.new("ShaderNodeMath"); navy.operation = "MAXIMUM"; l.new(inside.outputs[0], navy.inputs[0]); l.new(ringb.outputs[0], navy.inputs[1])
    mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"
    l.new(navy.outputs[0], mix.inputs[0]); l.new(ramp.outputs[0], mix.inputs[6]); mix.inputs[7].default_value = (0.01, 0.02, 0.35, 1)
    b = n.new("ShaderNodeBsdfPrincipled"); b.inputs["Roughness"].default_value = 0.8
    l.new(mix.outputs[2], b.inputs["Base Color"])
    l.new(b.outputs[0], out.inputs[0])
    m.use_backface_culling = False
    return m


def national_flag(loc, mast=12.0, w=6.0):
    """Mast + a subdivided 3:2 flag (it can be waved with a keyed wave modifier)."""
    M = dmats()
    x0, y0, z0 = loc
    mb = MB()
    mb.cyl((0, 0, mast / 2), 0.12, mast, 0, seg=12)
    mast_ob = mb.build("FlagMast", [india_mats()["chrome"]], loc=loc)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=30, y_subdivisions=20, size=1, location=(x0 + w / 2, y0, z0 + mast - w / 3))
    f = bpy.context.active_object; f.name = "Tiranga"
    f.scale = (w, w * 2 / 3, 1)
    f.rotation_euler = (math.pi / 2, 0, 0)
    set_mat(f, flag_material())
    return {"mast": mast_ob, "flag": f}


def wave_flag(flag, frames, strength=0.35, speed=0.35, stream=0.0):
    """Ripple the flag with a keyed Wave modifier; `stream` > 0 stretches it stiff in a gale."""
    f = flag["flag"]
    w = f.modifiers.new("ripple", "WAVE")
    w.use_x = True; w.use_y = False; w.height = strength; w.width = 1.2; w.narrowness = 1.2; w.speed = speed
    w.start_position_x = -0.5
    return w
