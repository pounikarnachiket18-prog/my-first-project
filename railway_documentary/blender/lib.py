"""Shared procedural assets for the JUST KNOW IT railway documentary.

Everything is built from Blender primitives + node materials so the film has
no third-party models or textures. Units: metres. Track runs along +X.
"""
import math
import bpy
from mathutils import Vector

# --------------------------------------------------------------- helpers

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links


def principled(name, color, rough=0.5, metal=0.0, coat=0.0, emit=None, emit_str=0.0, alpha=1.0, transmission=0.0):
    m, n, l = new_mat(name)
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.08
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_str
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


def grunge(mat, scale=6.0, amount=0.25):
    """Add noise-driven roughness/colour variation so surfaces don't look plastic."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord")
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 8
    l.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = n.new("ShaderNodeMapRange")
    ramp.inputs["To Min"].default_value = b.inputs["Roughness"].default_value
    ramp.inputs["To Max"].default_value = min(1, b.inputs["Roughness"].default_value + amount)
    l.new(noise.outputs["Fac"], ramp.inputs["Value"])
    l.new(ramp.outputs["Result"], b.inputs["Roughness"])
    # subtle colour mottling
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = amount * 0.6
    base = tuple(b.inputs["Base Color"].default_value)
    mix.inputs["A"].default_value = base
    l.new(noise.outputs["Color"], mix.inputs["B"])
    l.new(mix.outputs["Result"], b.inputs["Base Color"])
    return mat


def box(name, size, loc, mat=None, bevel=0.0, coll=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        m = o.modifiers.new("bev", "BEVEL")
        m.width = bevel
        m.segments = 3
        m.limit_method = "ANGLE"
    if mat:
        o.data.materials.append(mat)
    if coll:
        for c in o.users_collection:
            c.objects.unlink(o)
        coll.objects.link(o)
    bpy.ops.object.shade_smooth() if bevel else None
    return o


def cyl(name, r, depth, loc, rot=(0, 0, 0), mat=None, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.active_object
    o.name = name
    if mat:
        o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    return o


def array(o, count, offset):
    m = o.modifiers.new("arr", "ARRAY")
    m.use_relative_offset = False
    m.use_constant_offset = True
    m.constant_offset_displace = offset
    m.count = count
    return m

# --------------------------------------------------------------- materials

class M:
    pass


def build_materials():
    M.paint_blue = grunge(principled("RoyalBlue", (0.012, 0.04, 0.24), rough=0.42, metal=0.1, coat=0.2), 3, 0.12)
    M.paint_cream = grunge(principled("Cream", (0.62, 0.55, 0.40), rough=0.45, metal=0.05, coat=0.25), 3, 0.1)
    M.gold = principled("GoldStripe", (0.95, 0.62, 0.18), rough=0.25, metal=0.9)
    M.roof = grunge(principled("RoofGrey", (0.22, 0.23, 0.25), rough=0.55, metal=0.6), 2, 0.3)
    M.under = grunge(principled("Underframe", (0.025, 0.025, 0.028), rough=0.7, metal=0.5), 4, 0.25)
    M.steel = principled("Steel", (0.56, 0.57, 0.6), rough=0.28, metal=1.0)
    M.rail = principled("RailHead", (0.62, 0.6, 0.58), rough=0.18, metal=1.0)
    M.rust = grunge(principled("RailWeb", (0.16, 0.07, 0.035), rough=0.85, metal=0.3), 12, 0.2)
    M.sleeper = grunge(principled("Sleeper", (0.36, 0.34, 0.31), rough=0.9), 9, 0.15)
    M.glass = principled("Glass", (0.02, 0.025, 0.03), rough=0.04, metal=0.0, coat=1.0)
    M.interior = principled("InteriorWarm", (0.9, 0.7, 0.45), rough=0.8, emit=(1.0, 0.72, 0.42), emit_str=2.2)
    M.frame = principled("WindowFrame", (0.6, 0.6, 0.62), rough=0.3, metal=1.0)
    M.door = grunge(principled("DoorBlue", (0.01, 0.028, 0.16), rough=0.4, metal=0.3, coat=0.6), 3, 0.15)
    M.rubber = principled("Rubber", (0.015, 0.015, 0.015), rough=0.85)
    M.platform_edge = principled("EdgeYellow", (0.85, 0.6, 0.05), rough=0.6)
    M.concrete = grunge(principled("Concrete", (0.42, 0.4, 0.37), rough=0.85), 5, 0.15)
    M.canopy = grunge(principled("Canopy", (0.75, 0.73, 0.7), rough=0.6, metal=0.2), 2, 0.2)
    M.pole = principled("PolePaint", (0.18, 0.2, 0.2), rough=0.5, metal=0.6)
    M.wire = principled("Wire", (0.08, 0.06, 0.05), rough=0.4, metal=1.0)
    M.ballast = ballast_mat()
    M.tiles = tile_mat()
    M.ground = ground_mat()
    return M


def ballast_mat():
    m, n, l = new_mat("Ballast")
    b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord")
    v = n.new("ShaderNodeTexVoronoi")
    v.inputs["Scale"].default_value = 28
    l.new(tc.outputs["Object"], v.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.13, 0.12, 0.11, 1)
    ramp.color_ramp.elements[1].color = (0.42, 0.39, 0.35, 1)
    l.new(v.outputs["Distance"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.9
    l.new(v.outputs["Distance"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.95
    return m


def tile_mat():
    m, n, l = new_mat("PlatformTiles")
    b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    br = n.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 0.45
    br.inputs["Row Height"].default_value = 0.45
    br.inputs["Mortar Size"].default_value = 0.006
    br.inputs["Color1"].default_value = (0.62, 0.58, 0.52, 1)
    br.inputs["Color2"].default_value = (0.55, 0.51, 0.46, 1)
    br.inputs["Mortar"].default_value = (0.25, 0.23, 0.21, 1)
    l.new(mp.outputs["Vector"], br.inputs["Vector"])
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.5
    l.new(tc.outputs["Object"], noise.inputs["Vector"])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.55
    l.new(br.outputs["Color"], mix.inputs["A"])
    l.new(noise.outputs["Color"], mix.inputs["B"])
    l.new(mix.outputs["Result"], b.inputs["Base Color"])
    rr = n.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = 0.16
    rr.inputs["To Max"].default_value = 0.6
    l.new(noise.outputs["Fac"], rr.inputs["Value"])
    l.new(rr.outputs["Result"], b.inputs["Roughness"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    l.new(br.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def ground_mat():
    m, n, l = new_mat("DryGround")
    b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord")
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.08
    noise.inputs["Detail"].default_value = 10
    l.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.30, 0.22, 0.12, 1)
    ramp.color_ramp.elements[1].color = (0.22, 0.24, 0.09, 1)
    l.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    n2 = n.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 3
    l.new(tc.outputs["Object"], n2.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.4
    l.new(n2.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m

# --------------------------------------------------------------- rolling stock

COACH_LEN = 23.5
COACH_W = 3.2
BODY_Z0 = 1.15   # underside of body above rail top
BODY_H = 2.75


def coach(name, x0=0.0, y=0.0, open_door=False):
    """One passenger coach built along +X starting at x0. Returns parent empty."""
    parts = []
    L, W = COACH_LEN, COACH_W
    zc = BODY_Z0 + BODY_H / 2
    # body shell (lower blue)
    parts.append(box(name + "_body", (L, W, BODY_H), (x0 + L / 2, y, zc), M.paint_blue, bevel=0.06))
    # cream window band, slightly proud
    band_z = BODY_Z0 + 1.85
    parts.append(box(name + "_band", (L - 0.3, W + 0.02, 0.95), (x0 + L / 2, y, band_z), M.paint_cream, bevel=0.02))
    # gold pinstripes
    for dz in (-0.52, 0.52):
        parts.append(box(name + "_pin", (L - 0.3, W + 0.035, 0.045), (x0 + L / 2, y, band_z + dz), M.gold))
    parts.append(box(name + "_pin2", (L - 0.3, W + 0.035, 0.07), (x0 + L / 2, y, BODY_Z0 + 0.35), M.gold))
    # roof: flattened cylinder
    r = cyl(name + "_roof", W / 2, L - 0.1, (x0 + L / 2, y, BODY_Z0 + BODY_H - 0.05), rot=(0, math.pi / 2, 0), mat=M.roof, verts=48)
    r.scale = (1, 1, 1)
    r.scale.x = 0.32  # after rotation, local x is world z
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(r)
    # roof vents
    for i in range(5):
        parts.append(box(name + "_vent", (0.9, 0.9, 0.18), (x0 + 3 + i * 4.4, y, BODY_Z0 + BODY_H + 0.42), M.roof, bevel=0.05))
    # windows on both sides
    win_xs = [x0 + 3.6 + i * 1.95 for i in range(9)]
    for side in (-1, 1):
        sy = y + side * (W / 2 + 0.03)
        for wx in win_xs:
            parts.append(box(name + "_wf", (1.25, 0.04, 0.78), (wx, sy, band_z), M.frame, bevel=0.015))
            parts.append(box(name + "_wg", (1.15, 0.05, 0.68), (wx, sy + side * 0.004, band_z), M.glass))
            # warm interior card just behind the glass
            parts.append(box(name + "_wi", (1.15, 0.02, 0.68), (wx, sy - side * 0.06, band_z), M.interior))
            # window bars
            for k in range(3):
                parts.append(box(name + "_bar", (1.15, 0.06, 0.025), (wx, sy + side * 0.01, band_z - 0.2 + k * 0.2), M.frame))
        # doors at both ends
        for dx in (1.35, L - 1.35):
            parts.append(box(name + "_door", (0.95, 0.05, 2.15), (x0 + dx, sy, BODY_Z0 + 1.2), M.door, bevel=0.02))
            parts.append(box(name + "_dwin", (0.5, 0.06, 0.55), (x0 + dx, sy, BODY_Z0 + 1.85), M.glass))
            parts.append(box(name + "_handle", (0.03, 0.12, 0.9), (x0 + dx + 0.55, sy + side * 0.05, BODY_Z0 + 1.2), M.steel))
    # underframe and equipment boxes
    parts.append(box(name + "_uf", (L - 5, W - 0.6, 0.35), (x0 + L / 2, y, BODY_Z0 - 0.15), M.under))
    for i in range(4):
        parts.append(box(name + "_ebox", (1.6, W - 1.0, 0.55), (x0 + 6.5 + i * 3.4, y, BODY_Z0 - 0.45), M.under, bevel=0.03))
    # gangway bellows
    for gx in (x0 + 0.05, x0 + L - 0.05):
        parts.append(box(name + "_gw", (0.4, 1.4, 2.3), (gx, y, BODY_Z0 + 1.3), M.rubber, bevel=0.08))
    body = join(parts, name + "_shell")
    bogies = [bogie(name + "_bg%d" % i, x0 + bx, y) for i, bx in enumerate((3.4, L - 3.4))]
    root = bpy.data.objects.new(name, None)
    link(root)
    body.parent = root
    for b in bogies:
        b.parent = root
        for wn in b["wheels"]:
            bpy.data.objects[wn].parent = root
    return root, bogies


def wheelset(name, x, y):
    parts = []
    axle = cyl(name + "_axle", 0.08, 1.9, (x, y, 0.46), rot=(math.pi / 2, 0, 0), mat=M.steel)
    parts.append(axle)
    wheels = []
    for s in (-1, 1):
        w = cyl(name + "_w", 0.46, 0.14, (x, y + s * 0.72, 0.46), rot=(math.pi / 2, 0, 0), mat=M.steel, verts=48)
        wheels.append(w)
        hub = cyl(name + "_hub", 0.2, 0.18, (x, y + s * 0.72, 0.46), rot=(math.pi / 2, 0, 0), mat=M.under)
        wheels.append(hub)
        # spoke marks so rotation reads on camera
        for k in range(4):
            a = k * math.pi / 2
            size = (0.3, 0.16, 0.06) if k % 2 == 0 else (0.06, 0.16, 0.3)
            sp = box(name + "_sp", size, (x + math.cos(a) * 0.25, y + s * 0.78, 0.46 + math.sin(a) * 0.25), M.under)
            wheels.append(sp)
    ws = join([axle] + wheels, name)
    # set origin to axle centre so it can spin
    bpy.context.scene.cursor.location = (x, y, 0.46)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    return ws


def bogie(name, x, y):
    frame = []
    for s in (-1, 1):
        frame.append(box(name + "_side", (3.0, 0.18, 0.45), (x, y + s * 0.95, 0.62), M.under, bevel=0.04))
        frame.append(cyl(name + "_spring", 0.16, 0.45, (x, y + s * 0.95, 0.98), mat=M.steel))
    frame.append(box(name + "_bolster", (0.5, 2.1, 0.3), (x, y, 0.8), M.under))
    f = join(frame, name)
    w1 = wheelset(name + "_ws1", x - 1.25, y)
    w2 = wheelset(name + "_ws2", x + 1.25, y)
    f["wheels"] = [w1.name, w2.name]
    return f


def train(n_coaches, x0=0.0, y=0.0, gap=0.5):
    """A rake of coaches. Returns a parent empty you can animate along X."""
    root = bpy.data.objects.new("Train", None)
    link(root)
    wheels = []
    for i in range(n_coaches):
        c, bogies = coach("Coach%02d" % i, x0 + i * (COACH_LEN + gap), y)
        coach_lettering(c, x0 + i * (COACH_LEN + gap), y)
        c.parent = root
        for b in bogies:
            wheels += [bpy.data.objects[w] for w in b["wheels"]]
    return root, wheels

# --------------------------------------------------------------- track & station

def track(length, y=0.0, x0=-50.0, sleeper_mat=None):
    objs = []
    bal = box("Ballast", (length, 4.2, 0.35), (x0 + length / 2, y, -0.2), M.ballast)
    sl = box("Sleeper", (0.26, 2.6, 0.18), (x0, y, 0.03), sleeper_mat or M.sleeper, bevel=0.01)
    array(sl, int(length / 0.65), (0.65, 0, 0))
    for s in (-1, 1):
        head = box("RailHead", (length, 0.075, 0.05), (x0 + length / 2, y + s * 0.72, 0.17), M.rail)
        web = box("RailWeb", (length, 0.03, 0.12), (x0 + length / 2, y + s * 0.72, 0.1), M.rust)
        foot = box("RailFoot", (length, 0.14, 0.02), (x0 + length / 2, y + s * 0.72, 0.13), M.rust)
        objs += [head, web, foot]
    return bal, sl, objs


def platform(length, y_edge, depth=9.0, x0=-40.0, height=0.95):
    """Platform whose track-side edge is at y_edge, extending toward +Y."""
    yc = y_edge + depth / 2
    slab = box("Platform", (length, depth, height), (x0 + length / 2, yc, height / 2 - 0.2), M.tiles)
    edge = box("PlatformEdge", (length, 0.45, 0.01), (x0 + length / 2, y_edge + 0.35, height - 0.195), M.platform_edge)
    coping = box("Coping", (length, 0.3, 0.12), (x0 + length / 2, y_edge + 0.1, height - 0.25), M.concrete, bevel=0.03)
    face = box("PlatformFace", (length, 0.2, height), (x0 + length / 2, y_edge, height / 2 - 0.2), M.concrete)
    return slab


def canopy(length, y_edge, x0=-40.0, depth=9.0, height=0.95):
    objs = []
    top = height - 0.2 + 5.2
    roof = box("CanopyRoof", (length, depth - 1.2, 0.18), (x0 + length / 2, y_edge + depth / 2 + 0.4, top), M.canopy, bevel=0.03)
    roof.rotation_euler.x = math.radians(-4)
    objs.append(roof)
    for i in range(int(length / 9)):
        cx = x0 + 4 + i * 9
        objs.append(box("Column", (0.28, 0.28, 5.2), (cx, y_edge + depth / 2 + 0.6, height - 0.2 + 2.6), M.pole, bevel=0.03))
        objs.append(box("Truss", (0.2, depth - 1.6, 0.35), (cx, y_edge + depth / 2 + 0.4, top - 0.25), M.pole))
        # hanging lamp
        lamp = box("Lamp", (1.2, 0.18, 0.06), (cx + 4.5, y_edge + 2.5, top - 0.6), principled("LampEm", (1, 0.9, 0.7), emit=(1, 0.86, 0.65), emit_str=8))
        objs.append(lamp)
    return objs


def catenary(length, y=0.0, x0=-50.0, spacing=45.0, side=-1):
    mast_y = y + side * 3.3
    for i in range(int(length / spacing) + 1):
        x = x0 + i * spacing
        box("Mast", (0.3, 0.3, 8.0), (x, mast_y, 4.0), M.pole, bevel=0.02)
        box("Bracket", (0.12, 3.6, 0.12), (x, y + side * 1.6, 7.0), M.pole)
    for z in (6.2, 7.3):
        cyl("Wire", 0.012, length, (x0 + length / 2, y, z), rot=(0, math.pi / 2, 0), mat=M.wire, verts=6)


def tree(name, loc, scale=1.0, seed=0):
    """Low-cost but natural tree: trunk + clustered displaced icospheres."""
    import random
    rnd = random.Random(seed)
    trunk = cyl(name + "_trunk", 0.18 * scale, 3.2 * scale, (loc[0], loc[1], loc[2] + 1.6 * scale),
                mat=grunge(principled(name + "bark", (0.12, 0.08, 0.05), rough=0.9), 20, 0.2))
    leaf = principled(name + "leaf", (0.06, 0.16 + rnd.random() * 0.05, 0.035), rough=0.7)
    leaf.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.15
    blobs = []
    for k in range(7):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=(1.0 + rnd.random() * 0.7) * scale,
                                              location=(loc[0] + rnd.uniform(-1.3, 1.3) * scale,
                                                        loc[1] + rnd.uniform(-1.3, 1.3) * scale,
                                                        loc[2] + (3.4 + rnd.uniform(0, 1.6)) * scale))
        o = bpy.context.active_object
        d = o.modifiers.new("d", "DISPLACE")
        tex = bpy.data.textures.new(name + "n%d" % k, "CLOUDS")
        tex.noise_scale = 0.35
        d.texture = tex
        d.strength = 0.45 * scale
        o.data.materials.append(leaf)
        bpy.ops.object.shade_smooth()
        blobs.append(o)
    return trunk, blobs

# --------------------------------------------------------------- world, camera, render

def golden_hour_world(sun_elev=7.0, sun_rot=250.0, strength=0.55, haze=0.004):
    w = bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    sky = n.new("ShaderNodeTexSky")
    for attr, val in (("sun_elevation", math.radians(sun_elev)), ("sun_rotation", math.radians(sun_rot)),
                      ("air_density", 1.2), ("aerosol_density", 2.5), ("dust_density", 2.5)):
        if hasattr(sky, attr):
            setattr(sky, attr, val)
    bg = n["Background"]
    bg.inputs["Strength"].default_value = strength
    l.new(sky.outputs["Color"], bg.inputs["Color"])
    if haze:
        # local haze volume (a world volume would absorb the sun over infinite distance)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 25))
        hb = bpy.context.active_object
        hb.name = "Haze"
        hb.scale = (700, 700, 60)
        hm, hn, hl = new_mat("HazeVol")
        hn.remove(hn["Principled BSDF"])
        vol = hn.new("ShaderNodeVolumePrincipled")
        vol.inputs["Density"].default_value = haze
        vol.inputs["Color"].default_value = (1.0, 0.82, 0.62, 1)
        hl.new(vol.outputs["Volume"], hn["Material Output"].inputs["Volume"])
        hb.data.materials.append(hm)
        hb.visible_shadow = False
    # warm low sun
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 4.5
    sun.color = (1.0, 0.72, 0.45)
    sun.angle = math.radians(1.2)
    so = bpy.data.objects.new("Sun", sun)
    link(so)
    e, r = math.radians(sun_elev), math.radians(sun_rot)
    sun_pos = Vector((math.sin(r) * math.cos(e), math.cos(r) * math.cos(e), math.sin(e)))
    so.rotation_euler = (-sun_pos).to_track_quat("-Z", "Y").to_euler()
    return so


def camera(loc, target, lens=28, dof_dist=None, fstop=2.8, name="Cam"):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36
    cam = bpy.data.objects.new(name, cd)
    link(cam)
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if dof_dist:
        cd.dof.use_dof = True
        cd.dof.focus_distance = dof_dist
        cd.dof.aperture_fstop = fstop
    bpy.context.scene.camera = cam
    return cam


def render_settings(w=1080, h=1920, samples=64, path="/tmp/out.png", fps=30, pct=100):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 6
    s.cycles.volume_bounces = 1
    s.render.resolution_x = w
    s.render.resolution_y = h
    s.render.resolution_percentage = pct
    s.render.use_persistent_data = True
    s.cycles.adaptive_threshold = 0.05
    s.render.fps = fps
    s.render.filepath = path
    s.render.image_settings.file_format = "PNG"
    s.view_settings.view_transform = "AgX"
    try:
        s.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass
    s.render.film_transparent = False
    s.view_settings.exposure = -0.85
    s.cycles.use_adaptive_sampling = True
    s.render.threads_mode = "AUTO"

# --------------------------------------------------------------- people

SKIN = [(0.42, 0.24, 0.15), (0.33, 0.18, 0.1), (0.5, 0.3, 0.19), (0.26, 0.14, 0.08)]


def _capsule(name, r, length, loc, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12)
    o = bpy.context.active_object
    o.name = name
    o.scale.z = (length / 2) / r
    o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


def _limb(parts, name, p0, p1, r, mat):
    mid = (p0 + p1) / 2
    d = p1 - p0
    o = _capsule(name, r, d.length + r, mid, mat)
    # orient capsule (local Z) along d
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    parts.append(o)
    return o


def person(name, loc, shirt=(0.6, 0.45, 0.05), pants=(0.03, 0.035, 0.06), skin=0, heading=0.0, stride=0.0, h=1.7,
           seated=False, beard=0.0, hair=(0.01, 0.008, 0.006), reach=0.0, tiffin=False, kurta=False, bag=False):
    """Stylised adult figure (8-head canon), built facing +X.
    stride in [-1,1] poses a walk; seated bends hips/knees 90 deg (hip at z+0.88h/1.7);
    beard 0..1 grows a beard; reach 0..1 raises the right arm forward; tiffin puts a steel tiffin in the left hand."""
    s = h / 1.7
    x, y, z = loc
    sk = principled(name + "skin", SKIN[skin % len(SKIN)], rough=0.45)
    sk.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.25
    sh = grunge(principled(name + "shirt", shirt, rough=0.8), 30, 0.2)
    pa = grunge(principled(name + "pants", pants, rough=0.75), 30, 0.2)
    hm = principled(name + "hair", hair, rough=0.55)
    O = Vector((x, y, z))
    V = lambda a, b_, c: O + Vector((a, b_, c)) * s
    parts = []
    torso_len = 0.78 if kurta else 0.6
    torso_z = 1.23 - (0.09 if kurta else 0)
    t = _capsule(name + "torso", 0.17 * s, torso_len * s, V(0, 0, torso_z), sh)
    t.scale = (0.62, 1.0, 1.0)
    bpy.ops.object.select_all(action="DESELECT"); t.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(t)
    hp = _capsule(name + "hips", 0.15 * s, 0.22 * s, V(0, 0, 0.92), pa)
    hp.scale = (0.66, 1.0, 1.0)
    bpy.ops.object.select_all(action="DESELECT"); hp.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts.append(hp)
    parts.append(_capsule(name + "neck", 0.055 * s, 0.12 * s, V(0, 0, 1.53), sk))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11 * s, location=V(0.005, 0, 1.65), segments=32, ring_count=16)
    head = bpy.context.active_object
    head.scale = (0.92, 0.8, 1.08)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    head.data.materials.append(sk); bpy.ops.object.shade_smooth(); parts.append(head)
    # nose + ears give the head a readable front
    parts.append(_capsule(name + "nose", 0.022 * s, 0.05 * s, V(0.105, 0, 1.64), sk))
    for e in (-1, 1):
        parts.append(_capsule(name + "ear", 0.018 * s, 0.05 * s, V(0.0, e * 0.092, 1.65), sk))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.116 * s, location=V(-0.012, 0, 1.69), segments=32, ring_count=16)
    hr = bpy.context.active_object
    hr.scale = (0.97, 0.86, 0.84)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    hr.data.materials.append(hm); bpy.ops.object.shade_smooth(); parts.append(hr)
    if beard > 0:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1 * s, location=V(0.035 + 0.015 * beard, 0, 1.555 - 0.025 * beard), segments=24, ring_count=12)
        bd = bpy.context.active_object
        bd.scale = (0.68 + 0.12 * beard, 0.86, 0.3 + 0.45 * beard)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bd.data.materials.append(hm); bpy.ops.object.shade_smooth(); parts.append(bd)
    # legs
    shoe = principled(name + "shoeM", (0.05, 0.03, 0.02), rough=0.5)
    for side, ph in ((-1, 1), (1, -1)):
        hip = V(0, side * 0.09, 0.88)
        if seated:
            knee = hip + Vector((0.46, side * 0.02, 0.0)) * s
            ankle = knee + Vector((0.04, 0, -0.44)) * s
        else:
            a = math.radians(24) * stride * ph
            knee = hip + Vector((math.sin(a) * 0.45, 0, -math.cos(a) * 0.45)) * s
            ka = a - (math.radians(22) * abs(stride) if a < 0 else 0)
            ankle = knee + Vector((math.sin(ka) * 0.43, 0, -math.cos(ka) * 0.43)) * s
        _limb(parts, name + "thigh", hip, knee, 0.075 * s, pa)
        _limb(parts, name + "shin", knee, ankle, 0.06 * s, pa)
        parts.append(box(name + "shoe", (0.26 * s, 0.1 * s, 0.08 * s), (ankle.x + 0.07 * s, ankle.y, ankle.z - 0.03 * s), shoe, bevel=0.03 * s))
    # arms
    for side, ph in ((-1, -1), (1, 1)):
        sh0 = V(0, side * 0.22, 1.45)
        if seated:
            el = sh0 + Vector((0.12, side * 0.03, -0.28)) * s
            wr = el + Vector((0.27, 0, -0.06)) * s
        elif side == 1 and reach > 0:
            a = math.radians(80) * reach
            el = sh0 + Vector((math.sin(a) * 0.3, -0.04, -math.cos(a) * 0.3)) * s
            wr = el + Vector((math.sin(a) * 0.27, -0.04, -math.cos(a) * 0.27)) * s
        else:
            a = math.radians(20) * stride * ph
            el = sh0 + Vector((math.sin(a) * 0.3, side * 0.03, -math.cos(a) * 0.3)) * s
            b2 = a * 1.4 + 0.15
            wr = el + Vector((math.sin(b2) * 0.27, 0, -math.cos(b2) * 0.27)) * s
        _limb(parts, name + "uarm", sh0, el, 0.055 * s, sh)
        _limb(parts, name + "farm", el, wr, 0.042 * s, sh if kurta else sk)
        parts.append(_capsule(name + "hand", 0.045 * s, 0.1 * s, wr + Vector((0, 0, -0.04)) * s, sk))
        if tiffin and side == (1 if reach > 0 else -1):
            ts = principled(name + "tiffinM", (0.8, 0.8, 0.82), rough=0.18, metal=1.0)
            for k in range(3):
                parts.append(cyl(name + "tif", 0.09 * s, 0.07 * s, tuple(wr + Vector((0.0, 0, -0.17 - k * 0.075)) * s), mat=ts))
            parts.append(box(name + "tifh", (0.02 * s, 0.02 * s, 0.2 * s), tuple(wr + Vector((0, 0, -0.08)) * s), ts))
    if bag:
        bm = grunge(principled(name + "bagM", (0.35, 0.16, 0.06), rough=0.6), 10, 0.2)
        parts.append(box(name + "bag", (0.45 * s, 0.18 * s, 0.32 * s), tuple(V(0.0, 0.33, 0.6)), bm, bevel=0.03))
    if kurta:
        # kurta hem flares over the hips
        hm2 = _capsule(name + "hem", 0.165 * s, 0.42 * s, V(0, 0, 0.98), sh)
        hm2.scale = (0.7, 1.0, 1.0)
        bpy.ops.object.select_all(action="DESELECT"); hm2.select_set(True)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        parts.append(hm2)
    o = join(parts, name)
    bpy.context.scene.cursor.location = (x, y, z)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    o.rotation_euler.z = heading
    return o


def set_visible(obj, frame, vis):
    obj.hide_render = not vis
    obj.hide_viewport = not vis
    obj.keyframe_insert("hide_render", frame=frame)
    obj.keyframe_insert("hide_viewport", frame=frame)


def walker(name, path, f0, f1, step_frames=5, **kw):
    """Walking figure: three stride poses swapped every step_frames, carried by an empty from path[0] to path[1]."""
    root = bpy.data.objects.new(name, None)
    link(root)
    p0, p1 = Vector(path[0]), Vector(path[1])
    d = p1 - p0
    root.rotation_euler.z = math.atan2(d.y, d.x)
    root.location = p0
    root.keyframe_insert("location", frame=f0)
    root.location = p1
    root.keyframe_insert("location", frame=f1)
    for fc in root.animation_data.action.fcurves if hasattr(root.animation_data.action, "fcurves") else []:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    _linear(root)
    poses = [person(name + "_p%d" % i, (0, 0, 0), stride=sv, **kw) for i, sv in enumerate((-1.0, 0.0, 1.0, 0.0))]
    for p in poses:
        p.parent = root
    seq = [0, 1, 2, 3]
    for f in range(f0 - 1, f1 + 2):
        k = (f // step_frames) % 4
        if f == f0 - 1 or f % step_frames == 0:
            for i, p in enumerate(poses):
                set_visible(p, f, i == seq[k])
    _constant_all(poses)
    return root, poses


def _iter_fcurves(obj):
    ad = obj.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves") and len(act.fcurves):
        return list(act.fcurves)
    out = []
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out += list(cb.fcurves)
    except AttributeError:
        pass
    return out


def _linear(obj):
    for fc in _iter_fcurves(obj):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"


def _constant_all(objs):
    for o in objs:
        for fc in _iter_fcurves(o):
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"


def key(obj, path, frame, value, interp=None):
    setattr(obj, path, value) if not isinstance(path, tuple) else None
    obj.keyframe_insert(path, frame=frame)


# --------------------------------------------------------------- signage

ASSETS = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))), "assets")


def image_mat(name, file, rough=0.5, metal=0.0, alpha=False, emit=0.0):
    m, n, l = new_mat(name)
    b = n["Principled BSDF"]
    t = n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(__import__("os").path.join(ASSETS, file), check_existing=True)
    t.interpolation = "Cubic"
    l.new(t.outputs["Color"], b.inputs["Base Color"])
    if alpha:
        l.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if emit:
        l.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


def plane(name, w, h, loc, rot, mat):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    return o


def coach_lettering(coach_root, x0, y=0.0):
    """Gold 'राजधानी एक्सप्रेस • RAJDHANI EXPRESS' on the lower blue panel, both sides."""
    if not hasattr(M, "rajdhani"):
        M.rajdhani = image_mat("RajdhaniLetters", "coach_rajdhani.png", rough=0.3, metal=0.8, alpha=True)
    z = BODY_Z0 + 0.98
    for side, rot in ((1, (math.pi / 2, 0, math.pi)), (-1, (math.pi / 2, 0, 0))):
        p = plane(coach_root.name + "_letters", 13.0, 13.0 * 256 / 4096, (x0 + COACH_LEN / 2, y + side * (COACH_W / 2 + 0.04), z), rot, M.rajdhani)
        p.parent = coach_root


def station_board(loc, facing_deg=90.0, w=3.2):
    """Yellow bilingual station-name board on two posts.
    facing_deg rotates the face normal: 0 -> faces -Y, 90 -> faces +X."""
    if not hasattr(M, "station"):
        M.station = image_mat("StationBoard", "station_delhi_cantt.png", rough=0.55)
    h = w * 900 / 2400
    x, y, z = loc  # z = board centre height
    a = math.radians(facing_deg)
    nx, ny = math.sin(a), -math.cos(a)      # face normal
    ux, uy = math.cos(a), math.sin(a)       # along the board width
    board = plane("StationBoard", w, h, (x, y, z), (math.pi / 2, 0, a), M.station)
    back = box("BoardBack", (w + 0.1, 0.06, h + 0.1), (x - nx * 0.035, y - ny * 0.035, z), M.pole, bevel=0.01)
    back.rotation_euler.z = a
    ground = 0.75
    for s in (-0.4, 0.4):
        px, py = x + ux * s * w - nx * 0.1, y + uy * s * w - ny * 0.1
        top = z + h / 2
        box("BoardPost", (0.1, 0.1, top - ground), (px, py, (top + ground) / 2), M.pole)
    return board
