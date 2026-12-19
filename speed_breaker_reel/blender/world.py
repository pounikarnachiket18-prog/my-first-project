"""Builds the full shared scene: night road + junction + humps, party house with officers, scooter + rider.

Global timeline: frame 0..642 at 30 fps (21.44 s). Scooter action time t = (frame - 450) / 30.
"""
import json
import math
import os
import random
import sys

import bpy  # noqa: must precede bmesh in module mode
import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector, Euler

sys.path.insert(0, os.path.dirname(__file__))
from lib import *  # noqa
from lib import _p, _MATS  # noqa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets")
FPS = 30
N_FRAMES = 643
HUMP_Y = 55.0          # hidden road-coloured hump centre
HUMP_W = 3.7
HUMP_H = 0.10
YELLOW_Y = -30.0       # visible yellow/black hump
JUNC = (57.5, 63.5)    # side road mouth (left side)
ROOM = dict(x0=9.0, x1=18.0, y0=64.0, y1=76.0, floor=0.5, ceil=3.8)
TABLE = Vector((13.6, 70.0, 0.5 + 0.76))
SHEET = dict(w=0.594, h=0.841)
ACT0 = 450             # global frame where the scooter action starts


def hump_height(u):
    """u = distance from hump centre along road (m). Parabolic profile."""
    k = 2 * u / HUMP_W
    return HUMP_H * max(0.0, 1 - k * k)


# --------------------------------------------------------------------------- environment

def build_world_shader():
    w = bpy.data.worlds.new("night")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = (0.03, 0.05, 0.11, 1)
    ramp.color_ramp.elements[1].position = 0.9
    ramp.color_ramp.elements[1].color = (0.004, 0.008, 0.03, 1)
    nt.links.new(sep.outputs[2], ramp.inputs[0])
    # stars
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 420
    nt.links.new(tc.outputs["Generated"], vor.inputs["Vector"])
    lt = nt.nodes.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    lt.inputs[1].default_value = 0.035
    nt.links.new(vor.outputs["Distance"], lt.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.35
    nt.links.new(lt.outputs[0], mul.inputs[0])
    above = nt.nodes.new("ShaderNodeMath")
    above.operation = "GREATER_THAN"
    above.inputs[1].default_value = 0.53
    nt.links.new(sep.outputs[2], above.inputs[0])
    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"
    nt.links.new(mul.outputs[0], mul2.inputs[0])
    nt.links.new(above.outputs[0], mul2.inputs[1])
    add = nt.nodes.new("ShaderNodeMix")
    add.data_type = "RGBA"
    add.blend_type = "ADD"
    add.inputs[0].default_value = 1.0
    nt.links.new(ramp.outputs[0], add.inputs[6])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    for i in range(3):
        nt.links.new(mul2.outputs[0], comb.inputs[i])
    nt.links.new(comb.outputs[0], add.inputs[7])
    nt.links.new(add.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    # moonlight
    sd = bpy.data.lights.new("moon", "SUN")
    sd.energy = 0.35
    sd.color = (0.6, 0.7, 1.0)
    sd.angle = math.radians(1.0)
    moon = bpy.data.objects.new("moon", sd)
    link(moon)
    moon.rotation_euler = (math.radians(50), math.radians(-25), math.radians(30))


def plane(name, x0, x1, y0, y1, z, m, sub=0):
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    bm.faces.new(vs)
    ob = mesh_obj(name, bm, m, smooth=False)
    return ob


def hump_mesh(name, y, x0, x1, m, segs=24):
    bm = bmesh.new()
    rows = []
    for i in range(segs + 1):
        u = -HUMP_W / 2 + HUMP_W * i / segs
        z = hump_height(u)
        rows.append((bm.verts.new((x0, y + u, z + 0.002)), bm.verts.new((x1, y + u, z + 0.002))))
    for i in range(segs):
        a, b = rows[i], rows[i + 1]
        bm.faces.new((a[0], a[1], b[1], b[0]))
    # end caps
    for side in (0, 1):
        vs = [r[side] for r in rows]
        if len(vs) > 2:
            try:
                bm.faces.new(vs if side else vs[::-1])
            except ValueError:
                pass
    return mesh_obj(name, bm, m)


def road():
    ma = asphalt()
    m_paint = mat("paint_white", (0.75, 0.75, 0.72), 0.45)
    m_shoulder = mat("shoulder", (0.12, 0.1, 0.08), 0.95)
    noise_color(m_shoulder, (0.06, 0.05, 0.04), (0.16, 0.13, 0.1), scale=2, bump=0.5, bump_scale=60)
    m_grass = mat("grass", (0.02, 0.035, 0.015), 0.95)
    noise_color(m_grass, (0.012, 0.02, 0.008), (0.04, 0.06, 0.025), scale=0.6, bump=0.4, bump_scale=30)
    plane("road", -3.5, 3.5, -80, 200, 0, ma)
    plane("side_road", -60, -3.5, JUNC[0], JUNC[1], 0, ma)
    plane("shoulderL", -6.5, -3.5, -80, 200, -0.01, m_shoulder)
    plane("shoulderR", 3.5, 6.5, -80, 200, -0.01, m_shoulder)
    plane("ground", -300, 300, -300, 400, -0.03, m_grass)
    # markings
    y = -80
    while y < 200:
        if not (JUNC[0] - 2 < y < JUNC[1] + 1):
            plane("dash", -0.07, 0.07, y, y + 3.0, 0.004, m_paint)
        y += 7.5
    plane("edgeR", 3.2, 3.32, -80, 200, 0.004, m_paint)
    plane("edgeL1", -3.32, -3.2, -80, JUNC[0] - 0.5, 0.004, m_paint)
    plane("edgeL2", -3.32, -3.2, JUNC[1] + 0.5, 200, 0.004, m_paint)
    y = -50
    while y > -60.5:
        y -= 1
    x = -10
    while x > -60:
        plane("sdash", x - 3, x, (JUNC[0] + JUNC[1]) / 2 - 0.06, (JUNC[0] + JUNC[1]) / 2 + 0.06, 0.004, m_paint)
        x -= 7.5
    # humps: hidden one is plain asphalt (same material => same colour as the road)
    hump_mesh("hump_hidden", HUMP_Y, -3.5, 3.5, ma)
    m_yb = stripes_mat("yellowblack", (0.9, 0.62, 0.03), (0.03, 0.03, 0.03), period=1.0, rough=0.55)
    hump_mesh("hump_yellow", YELLOW_Y, -3.5, 3.5, m_yb)


def streetlight(x, y, side=1, arm=2.4, energy=1700):
    m_pole = mat("pole", (0.25, 0.26, 0.27), 0.45, metal=0.7)
    m_lamp = emissive("lampface", (1.0, 0.93, 0.82), 30)
    cyl("pole", 0.07, 8.0, (x, y, 4.0), m_pole, r2=0.05, verts=12)
    cyl("arm", 0.04, arm, (x - side * arm / 2, y, 7.9), m_pole, rot=(0, math.pi / 2, 0), verts=8)
    box("lamphead", (0.55, 0.22, 0.08), (x - side * arm, y, 7.86), m_pole, bevel=0.02)
    box("lampface", (0.45, 0.16, 0.01), (x - side * arm, y, 7.815), m_lamp)
    ld = bpy.data.lights.new("streetlamp", "SPOT")
    ld.energy = energy
    ld.spot_size = math.radians(125)
    ld.spot_blend = 0.75
    ld.color = (1.0, 0.9, 0.76)
    ld.shadow_soft_size = 0.25
    ob = bpy.data.objects.new("streetlamp", ld)
    link(ob)
    ob.location = (x - side * arm, y, 7.75)


def make_tree_variants():
    coll = bpy.data.collections.new("tree_variants")
    bpy.context.scene.collection.children.link(coll)
    coll.hide_render = False
    m_bark = mat("bark", (0.06, 0.045, 0.03), 0.9)
    m_leaf = mat("leaf", (0.03, 0.06, 0.02), 0.7)
    noise_color(m_leaf, (0.04, 0.09, 0.025), (0.12, 0.2, 0.06), scale=1.2, bump=0.6, bump_scale=14)
    p = m_leaf.node_tree.nodes["Principled BSDF"]
    p.inputs["Subsurface Weight"].default_value = 0.0
    tex = bpy.data.textures.new("leafnoise", "CLOUDS")
    tex.noise_scale = 0.35
    variants = []
    for v in range(4):
        random.seed(10 + v)
        root = bpy.data.objects.new(f"treeV{v}", None)
        coll.objects.link(root)
        h = random.uniform(4.5, 7.5)
        t = cyl(f"trunk{v}", 0.22, h, (0, 0, h / 2), m_bark, r2=0.12, verts=10)
        for ob in [t]:
            bpy.context.scene.collection.objects.unlink(ob)
            coll.objects.link(ob)
            ob.parent = root
        for k in range(random.randint(4, 6)):
            r = random.uniform(1.4, 2.4)
            pos = (random.uniform(-1.4, 1.4), random.uniform(-1.4, 1.4), h + random.uniform(-0.8, 1.6))
            bm = bmesh.new()
            bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
            c = mesh_obj(f"canopy{v}_{k}", bm, m_leaf, loc=pos)
            c.scale = (1, 1, random.uniform(0.7, 0.95))
            d = c.modifiers.new("disp", "DISPLACE")
            d.texture = tex
            d.strength = 0.9
            d.mid_level = 0.5
            bpy.context.scene.collection.objects.unlink(c)
            coll.objects.link(c)
            c.parent = root
        variants.append(coll)
    # hide source collection at origin offset (move far away)
    for ob in coll.objects:
        if ob.parent is None:
            ob.location = (0, 0, 0)
    return coll


def tree_instances(coll):
    # split variants into separate collections for instancing
    subs = []
    for v in range(4):
        c = bpy.data.collections.new(f"tree{v}")
        for ob in list(coll.objects):
            if ob.name.startswith(f"treeV{v}") or ob.name.startswith(f"trunk{v}") or ob.name.startswith(f"canopy{v}_"):
                c.objects.link(ob)
        subs.append(c)
    bpy.context.scene.collection.children.unlink(coll)
    random.seed(3)

    def inst(x, y, s):
        e = bpy.data.objects.new("tree", None)
        e.instance_type = "COLLECTION"
        e.instance_collection = random.choice(subs)
        e.location = (x, y, 0)
        e.scale = (s, s, s)
        e.rotation_euler = (0, 0, random.uniform(0, 6.28))
        link(e)

    def free(x, y):
        if ROOM["x0"] - 3 < x < ROOM["x1"] + 3 and ROOM["y0"] - 3 < y < ROOM["y1"] + 3:
            return False
        if x < -4 and JUNC[0] - 4 < y < JUNC[1] + 4:
            return False
        if -14 < x < -4 and -28 < y < -16:   # tea stall
            return False
        return True

    y = -90
    while y < 210:
        for side in (-1, 1):
            for row, (xa, xb) in enumerate(((8.0, 11.0), (12.5, 18), (20, 30), (32, 45))):
                if random.random() < (0.9 if row < 3 else 0.7):
                    x = side * random.uniform(xa, xb)
                    yy = y + random.uniform(-2.5, 2.5)
                    if free(x, yy):
                        inst(x, yy, random.uniform(0.9, 1.5) * (1.3 if row >= 2 else 1))
        y += random.uniform(5.5, 8)


def house(x, y, w, d, h, color, lit=0.4, sign=None, rot=0):
    m_wall = mat(f"wall_{color}", color, 0.85)
    noise_color(m_wall, tuple(c * 0.75 for c in color), color, scale=1.5, bump=0.3, bump_scale=20)
    m_win = emissive("win_lit", (1.0, 0.75, 0.45), 3.0)
    m_dark = mat("win_dark", (0.02, 0.02, 0.025), 0.3)
    root = empty("house", (x, y, 0), rot=(0, 0, rot))
    box("hbody", (w, d, h), (0, 0, h / 2), m_wall, root)
    box("hroof", (w + 0.3, d + 0.3, 0.15), (0, 0, h + 0.07), m_wall, root)
    box("tank", (1.0, 1.0, 1.0), (w / 3, 0, h + 0.65), mat("tank", (0.05, 0.05, 0.05), 0.6), root)
    random.seed(int(x * 7 + y))
    floors = max(1, int(h // 3))
    for fl in range(floors):
        for k in range(max(1, int(w // 2.5))):
            wx = -w / 2 + (k + 0.5) * w / max(1, int(w // 2.5))
            box("hwin", (1.0, 0.05, 1.1), (wx, -d / 2 - 0.02, 1.4 + fl * 3), m_win if random.random() < lit else m_dark, root)
    if sign:
        m_s = image_mat(f"sign_{os.path.basename(sign)}", sign, emit=4.0)
        bm = bmesh.new()
        vs = [bm.verts.new(c) for c in ((-w / 2 + 0.3, -d / 2 - 0.06, 2.3), (w / 2 - 0.3, -d / 2 - 0.06, 2.3), (w / 2 - 0.3, -d / 2 - 0.06, 2.9), (-w / 2 + 0.3, -d / 2 - 0.06, 2.9))]
        f = bm.faces.new(vs)
        uv = bm.loops.layers.uv.new()
        for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            l[uv].uv = c
        mesh_obj("sign", bm, m_s, root, smooth=False)
        box("shutter", (w * 0.7, 0.05, 2.1), (0, -d / 2 - 0.03, 1.05), stripes_mat("shutter", (0.35, 0.36, 0.38), (0.28, 0.29, 0.3), 0.08, 0.5), root, rot=(0, math.pi / 2, 0) if False else (0, 0, 0))
        ld = bpy.data.lights.new("shoplight", "POINT")
        ld.energy = 120
        ld.color = (1.0, 0.85, 0.65)
        ob = bpy.data.objects.new("shoplight", ld)
        link(ob)
        ob.parent = root
        ob.location = (0, -d / 2 - 0.8, 2.6)
    return root


def environment():
    build_world_shader()
    road()
    coll = make_tree_variants()
    tree_instances(coll)
    # streetlights on the right side, arms over the road. Gap centred on the hidden hump (y=55).
    for y in (-58, -27, -2, 20, 36, 61, 87, 114, 142):
        streetlight(4.4, y, side=1)
    # Indian urban structures
    house(-9.0, -22.0, 6, 5, 3.4, (0.55, 0.52, 0.46), sign=os.path.join(A, "shop_sign.png"), rot=-math.pi / 2)
    house(-24, 10, 9, 8, 6.4, (0.6, 0.55, 0.45), lit=0.5, rot=-math.pi / 2)
    house(-22, 34, 7, 7, 9.4, (0.5, 0.48, 0.5), lit=0.45, rot=-math.pi / 2)
    house(24, 25, 8, 7, 6.4, (0.62, 0.5, 0.4), lit=0.4, rot=math.pi / 2)
    house(-16, 85, 8, 7, 6.4, (0.58, 0.56, 0.5), lit=0.5, sign=os.path.join(A, "shop_sign2.png"), rot=-math.pi / 2)
    house(28, 110, 12, 9, 12.4, (0.55, 0.52, 0.5), lit=0.55, rot=math.pi / 2)
    house(-30, 125, 10, 9, 15.4, (0.5, 0.5, 0.52), lit=0.5, rot=-math.pi / 2)
    # electric poles with wires on the left
    m_pole = mat("cpole", (0.4, 0.4, 0.38), 0.8)
    for y in range(-60, 200, 35):
        cyl("epole", 0.1, 9, (-7.2, y, 4.5), m_pole, verts=8)
        box("crossarm", (1.6, 0.08, 0.08), (-7.2, y, 8.6), m_pole)


# --------------------------------------------------------------------------- party house + officers

def party_house():
    R = ROOM
    fl, ce = R["floor"], R["ceil"]
    m_ext = mat("party_ext", (0.62, 0.58, 0.5), 0.85)
    noise_color(m_ext, (0.45, 0.42, 0.36), (0.66, 0.62, 0.54), scale=1.2, bump=0.3, bump_scale=18)
    m_int = mat("party_int", (0.74, 0.66, 0.52), 0.8)
    noise_color(m_int, (0.66, 0.58, 0.45), (0.78, 0.7, 0.56), scale=3, bump=0.05, bump_scale=40)
    m_wains = mat("wainscot", (0.22, 0.11, 0.05), 0.4)
    m_floor = mat("floor", (0.3, 0.16, 0.07), 0.45, coat=0.1)
    noise_color(m_floor, (0.2, 0.1, 0.04), (0.38, 0.2, 0.09), scale=4, bump=0.1, bump_scale=60)
    m_ceil = mat("ceil", (0.75, 0.72, 0.66), 0.9)
    t = 0.25
    x0, x1, y0, y1 = R["x0"], R["x1"], R["y0"], R["y1"]
    # plinth + floor + ceiling/roof
    box("plinth", (x1 - x0 + 0.4, y1 - y0 + 0.4, fl), ((x0 + x1) / 2, (y0 + y1) / 2, fl / 2), m_ext)
    plane("pfloor", x0, x1, y0, y1, fl + 0.001, m_floor)
    box("roof", (x1 - x0 + 0.6, y1 - y0 + 0.6, 0.25), ((x0 + x1) / 2, (y0 + y1) / 2, ce + 0.125), m_ext)
    plane("pceil", x0, x1, y0, y1, ce - 0.001, m_ceil).rotation_euler = (math.pi, 0, 0)
    pc = bpy.data.objects["pceil"]
    pc.rotation_euler = (0, 0, 0)
    pc.data.flip_normals() if hasattr(pc.data, "flip_normals") else None
    # front wall (facing road, x=x0) with a big window opening y 67..72.5, z fl+0.9..fl+2.6
    wy0, wy1, wz0, wz1 = 67.0, 72.5, fl + 0.9, fl + 2.7
    H = ce - fl

    def wall_x(name, x, m_out, m_in, openings=()):
        # build from boxes around openings
        segs = [(y0, y1, fl, ce)]
        for (oy0, oy1, oz0, oz1) in openings:
            new = []
            for (a, b, c, d) in segs:
                if oy1 <= a or oy0 >= b:
                    new.append((a, b, c, d))
                    continue
                if oy0 > a:
                    new.append((a, oy0, c, d))
                if oy1 < b:
                    new.append((oy1, b, c, d))
                new.append((max(a, oy0), min(b, oy1), c, oz0))
                new.append((max(a, oy0), min(b, oy1), oz1, d))
            segs = new
        for (a, b, c, d) in segs:
            if b - a > 0.01 and d - c > 0.01:
                o = box(name, (t, b - a, d - c), (x, (a + b) / 2, (c + d) / 2), m_ext)
                o.data.materials.append(m_int)

    wall_x("wall_front", x0, m_ext, m_int, [(wy0, wy1, wz0, wz1), (64.6, 65.8, fl, fl + 2.3)])
    wall_x("wall_back", x1, m_ext, m_int, [(66.5, 69.0, fl + 1.0, fl + 2.6), (71.0, 73.5, fl + 1.0, fl + 2.6)])
    # side walls (y = y0 / y1) — solid
    for yy in (y0, y1):
        box("wall_side", (x1 - x0, t, H), ((x0 + x1) / 2, yy, (fl + ce) / 2), m_int)
    # interior wainscot band
    for yy, s in ((y0 + t / 2 + 0.01, 1), (y1 - t / 2 - 0.01, -1)):
        box("wains", (x1 - x0 - 0.3, 0.02, 0.9), ((x0 + x1) / 2, yy, fl + 0.45), m_wains)
    box("wains_back", (0.02, y1 - y0 - 0.3, 0.9), (x1 - t / 2 - 0.01, (y0 + y1) / 2, fl + 0.45), m_wains)
    # window frames
    m_frame = mat("frame", (0.85, 0.83, 0.78), 0.4)
    for (yy0, yy1, xx) in ((wy0, wy1, x0), (66.5, 69.0, x1), (71.0, 73.5, x1)):
        z0_, z1_ = (wz0, wz1) if xx == x0 else (fl + 1.0, fl + 2.6)
        box("wframe", (t + 0.06, yy1 - yy0 + 0.12, 0.08), (xx, (yy0 + yy1) / 2, z0_), m_frame)
        box("wframe", (t + 0.06, yy1 - yy0 + 0.12, 0.08), (xx, (yy0 + yy1) / 2, z1_), m_frame)
        box("mullion", (0.06, 0.05, z1_ - z0_), (xx, (yy0 + yy1) / 2, (z0_ + z1_) / 2), m_frame)
    # night skyline behind the back windows
    m_sky = image_mat("skyline", os.path.join(A, "skyline.png"), emit=1.2)
    bm = bmesh.new()
    vs = [bm.verts.new(c) for c in ((x1 + 6, y0 - 6, fl - 1), (x1 + 6, y1 + 6, fl - 1), (x1 + 6, y1 + 6, ce + 4), (x1 + 6, y0 - 6, ce + 4))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new()
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uv].uv = c
    mesh_obj("skyline", bm, m_sky, smooth=False)
    # curtains at front window
    m_cur = mat("curtain", (0.55, 0.12, 0.1), 0.85)
    for yy in (wy0 + 0.35, wy1 - 0.35):
        c = box("curtain", (0.05, 0.6, wz1 - wz0 + 0.4), (x0 + t / 2 + 0.05, yy, (wz0 + wz1) / 2 + 0.1), m_cur)
        w = c.modifiers.new("wave", "WAVE")
        w.use_x = False
        w.height = 0.03
        w.width = 0.12
        w.narrowness = 1.0
    # porch light outside door
    ld = bpy.data.lights.new("porch", "POINT")
    ld.energy = 60
    ld.color = (1, 0.8, 0.55)
    o = bpy.data.objects.new("porch", ld)
    link(o)
    o.location = (x0 - 0.5, 65.2, fl + 2.6)

    # ---- interior: pendant lights
    m_shade = mat("shade", (0.05, 0.12, 0.07), 0.4)
    m_bulb = emissive("bulb", (1.0, 0.8, 0.5), 25)
    for (px, py) in ((TABLE.x, 69.0), (TABLE.x, 71.0), (16.3, 67.0), (11.2, 73.8)):
        cyl("cord", 0.006, 1.2, (px, py, ce - 0.6), mat("cordm", (0.02, 0.02, 0.02), 0.5), verts=6)
        cyl("shade", 0.28, 0.25, (px, py, ce - 1.3), m_shade, r2=0.06, verts=24)
        sphere("bulbm", 0.06, (px, py, ce - 1.42), m_bulb)
        ld = bpy.data.lights.new("pendant", "POINT")
        ld.energy = 160
        ld.color = (1.0, 0.78, 0.5)
        ld.shadow_soft_size = 0.12
        o = bpy.data.objects.new("pendant", ld)
        link(o)
        o.location = (px, py, ce - 1.48)
    # soft fill (area) so faces read
    ld = bpy.data.lights.new("roomfill", "AREA")
    ld.energy = 140
    ld.size = 4.0
    ld.color = (1.0, 0.85, 0.65)
    o = bpy.data.objects.new("roomfill", ld)
    link(o)
    o.location = (TABLE.x, 70.0, ce - 0.05)

    # ---- furniture
    m_wood = mat("tablewood", (0.28, 0.13, 0.05), 0.35, coat=0.5)
    noise_color(m_wood, (0.2, 0.09, 0.03), (0.33, 0.16, 0.07), scale=6, bump=0.05, bump_scale=80)
    box("tabletop", (1.2, 2.6, 0.06), (TABLE.x, TABLE.y, TABLE.z - 0.03), m_wood, bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("tleg", (0.07, 0.07, 0.73), (TABLE.x + sx * 0.5, TABLE.y + sy * 1.2, fl + 0.365), m_wood)
    # blueprint sheet
    m_bp = image_mat("blueprint", os.path.join(A, "blueprint.png"), rough=0.6)
    bm = bmesh.new()
    w2, h2 = SHEET["w"] / 2, SHEET["h"] / 2
    cx, cy, cz = TABLE.x, TABLE.y, TABLE.z + 0.002
    vs = [bm.verts.new(c) for c in ((cx - w2, cy - h2, cz), (cx + w2, cy - h2, cz), (cx + w2, cy + h2, cz), (cx - w2, cy + h2, cz))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new()
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uv].uv = c
    sheet = mesh_obj("sheet", bm, m_bp, smooth=False)
    sheet.rotation_euler = (0, 0, 0)
    # rolled blueprint + pencils
    cyl("roll", 0.035, 0.7, (TABLE.x + 0.4, TABLE.y - 0.9, TABLE.z + 0.035), mat("rollm", (0.75, 0.8, 0.9), 0.6), rot=(math.pi / 2, 0, 0.3))
    cyl("pencil", 0.004, 0.17, (TABLE.x - 0.18, TABLE.y + 0.5, TABLE.z + 0.005), mat("pencilm", (0.9, 0.7, 0.1), 0.4), rot=(math.pi / 2, 0, 1.1), verts=6)
    # snacks: plates with samosas + bowls, glasses
    m_plate = mat("plate", (0.85, 0.85, 0.82), 0.2)
    m_samosa = mat("samosa", (0.55, 0.3, 0.07), 0.55)
    noise_color(m_samosa, (0.45, 0.22, 0.05), (0.7, 0.42, 0.12), scale=30, bump=0.4, bump_scale=60)
    m_glass = mat("glassm", (0.8, 0.85, 0.9), 0.05, alpha=1.0)
    _p(m_glass).inputs["Transmission Weight"].default_value = 0.9
    m_cola = mat("cola", (0.12, 0.03, 0.01), 0.1)
    m_juice = mat("juice", (0.9, 0.4, 0.02), 0.2)
    m_tea = mat("tea", (0.45, 0.25, 0.12), 0.25)

    def samosa(loc, parent=None, s=1.0):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=3, radius1=0.045 * s, radius2=0.0, depth=0.06 * s)
        o = mesh_obj("samosa", bm, m_samosa, parent, loc)
        o.rotation_euler = (math.pi / 2, 0, random.uniform(0, 6))
        b = o.modifiers.new("bev", "BEVEL")
        b.width = 0.008
        b.segments = 2
        return o

    random.seed(9)
    for i, (px, py) in enumerate(((TABLE.x - 0.25, TABLE.y - 0.85), (TABLE.x + 0.3, TABLE.y + 0.75))):
        pl = cyl("boss_plate" if i == 0 else "plate", 0.13, 0.012, (px, py, TABLE.z + 0.006), m_plate, verts=32)
        for k in range(5):
            samosa((random.uniform(-0.06, 0.06), random.uniform(-0.06, 0.06), 0.034 + (0.02 if k > 3 else 0)), parent=pl)
    bowls = ((TABLE.x + 0.35, TABLE.y - 0.35), (TABLE.x - 0.35, TABLE.y + 0.95))
    m_namkeen = mat("namkeen", (0.75, 0.55, 0.15), 0.7)
    noise_color(m_namkeen, (0.6, 0.4, 0.08), (0.85, 0.65, 0.2), scale=80, bump=1.0, bump_scale=200)
    for (px, py) in bowls:
        cyl("bowl", 0.08, 0.05, (px, py, TABLE.z + 0.025), m_plate, r2=0.06, verts=24)
        sphere("namk", 0.072, (px, py, TABLE.z + 0.045), m_namkeen, scale=(1, 1, 0.35))
    for k, (px, py, liq) in enumerate(((TABLE.x - 0.45, TABLE.y - 0.4, m_cola), (TABLE.x + 0.45, TABLE.y + 0.3, m_juice), (TABLE.x - 0.4, TABLE.y + 0.55, m_tea),
                                       (TABLE.x + 0.48, TABLE.y - 0.75, m_cola), (TABLE.x - 0.1, TABLE.y - 1.15, m_juice))):
        glass_obj((px, py, TABLE.z), m_glass, liq)
    # side snack table near O5
    box("sidetable", (0.6, 1.2, 0.04), (10.4, 74.6, fl + 0.72), m_wood)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("stleg", (0.04, 0.04, 0.7), (10.4 + sx * 0.25, 74.6 + sy * 0.55, fl + 0.36), m_wood)
    cyl("splate", 0.15, 0.012, (10.4, 74.4, fl + 0.746), m_plate, verts=32)
    for k in range(6):
        samosa((10.4 + random.uniform(-0.07, 0.07), 74.4 + random.uniform(-0.07, 0.07), fl + 0.78))
    cyl("kettle", 0.09, 0.22, (10.4, 75.0, fl + 0.85), mat("steel", (0.8, 0.8, 0.82), 0.15, metal=1), r2=0.06, verts=24)
    # sofa along back wall
    m_sofa = mat("sofa", (0.35, 0.05, 0.06), 0.8)
    noise_color(m_sofa, (0.28, 0.03, 0.04), (0.4, 0.07, 0.07), scale=40, bump=0.15, bump_scale=200)
    sx_ = x1 - 0.65
    box("sofa_seat", (0.85, 2.4, 0.42), (sx_, 70.0, fl + 0.21), m_sofa, bevel=0.06)
    box("sofa_back", (0.25, 2.4, 0.85), (x1 - 0.32, 70.0, fl + 0.6), m_sofa, bevel=0.08)
    for yy in (68.7, 71.3):
        box("sofa_arm", (0.85, 0.22, 0.62), (sx_, yy, fl + 0.31), m_sofa, bevel=0.07)
    for yy in (69.4, 70.6):
        box("cushion", (0.7, 1.1, 0.14), (sx_, yy, fl + 0.48), m_sofa, bevel=0.06)
    # chairs
    m_chair = mat("chair", (0.2, 0.1, 0.05), 0.5)
    for (cx_, cy_, rz) in ((12.6, 69.0, -math.pi / 2), (14.7, 71.2, math.pi / 2), (14.7, 68.8, math.pi / 2)):
        chair((cx_, cy_), rz, m_chair, m_sofa)
    # decorations: bunting + balloons + banner + chart
    random.seed(5)
    cols = [(0.9, 0.7, 0.05), (0.05, 0.45, 0.2), (0.85, 0.85, 0.85), (0.7, 0.05, 0.1), (0.1, 0.3, 0.7)]
    for (a, b) in (((x0 + 0.3, y0 + 0.3), (x1 - 0.3, y1 - 0.3)), ((x0 + 0.3, y1 - 0.3), (x1 - 0.3, y0 + 0.3))):
        n = 28
        for k in range(n):
            u = (k + 0.5) / n
            px = a[0] + (b[0] - a[0]) * u
            py = a[1] + (b[1] - a[1]) * u
            pz = ce - 0.15 - 0.45 * math.sin(math.pi * u)
            bm = bmesh.new()
            vs = [bm.verts.new(c) for c in ((-0.12, 0, 0), (0.12, 0, 0), (0, 0, -0.22))]
            bm.faces.new(vs)
            o = mesh_obj("flag", bm, mat(f"flag{k % 5}", cols[k % 5], 0.7), loc=(px, py, pz), smooth=False)
            o.rotation_euler = (0, 0, math.atan2(b[1] - a[1], b[0] - a[0]))
    for (bx, by) in ((x0 + 0.5, y1 - 0.5), (x1 - 0.5, y1 - 0.5), (x1 - 0.5, y0 + 0.5), (x0 + 0.6, y0 + 0.8)):
        for k in range(5):
            c = cols[(k + int(bx)) % 5]
            sphere("balloon", 0.16, (bx + random.uniform(-0.25, 0.25), by + random.uniform(-0.25, 0.25), ce - 0.5 - random.uniform(0, 0.5)),
                   mat(f"balloon{k}", c, 0.15, coat=1.0), scale=(1, 1, 1.2))
    m_ban = image_mat("banner", os.path.join(A, "banner.png"), rough=0.7, emit=0.15)
    bm = bmesh.new()
    vs = [bm.verts.new(c) for c in ((x1 - 0.14, 72.9, ce - 0.85), (x1 - 0.14, 67.1, ce - 0.85), (x1 - 0.14, 67.1, ce - 0.12), (x1 - 0.14, 72.9, ce - 0.12))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new()
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uv].uv = c
    mesh_obj("banner", bm, m_ban, smooth=False)
    m_ch = image_mat("chart", os.path.join(A, "chart.png"), rough=0.6, emit=0.05)
    bm = bmesh.new()
    vs = [bm.verts.new(c) for c in ((11.0, y1 - 0.14, fl + 1.5), (12.4, y1 - 0.14, fl + 1.5), (12.4, y1 - 0.14, fl + 2.62), (11.0, y1 - 0.14, fl + 2.62))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new()
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uv].uv = c
    mesh_obj("chart", bm, m_ch, smooth=False)
    # potted plant
    cyl("pot", 0.2, 0.4, (x1 - 0.45, y0 + 0.5, fl + 0.2), mat("pot", (0.4, 0.15, 0.06), 0.8), r2=0.15)
    sphere("plant", 0.4, (x1 - 0.45, y0 + 0.5, fl + 0.8), _MATS["leaf"], scale=(1, 1, 1.3))


def glass_obj(loc, m_glass, liq, parent=None):
    x, y, z = loc
    g = cyl("glass", 0.035, 0.11, (x, y, z + 0.055), m_glass, parent, r2=0.04, verts=20)
    l = cyl("liquid", 0.031, 0.07, (x, y, z + 0.037), liq, parent, r2=0.034, verts=20)
    return g


def chair(loc, rz, m_wood, m_seat):
    root = empty("chair", (loc[0], loc[1], ROOM["floor"]), rot=(0, 0, rz))
    box("cseat", (0.48, 0.46, 0.06), (0, 0, 0.45), m_seat, root, bevel=0.02)
    box("cback", (0.48, 0.05, 0.5), (0, -0.22, 0.75), m_wood, root, bevel=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box("cleg", (0.04, 0.04, 0.45), (sx * 0.2, sy * 0.2, 0.225), m_wood, root)
    return root


def place(person, x, y, face_deg):
    person.root.location = (x, y, ROOM["floor"])
    person.root.rotation_euler = (0, 0, math.radians(face_deg))


def officers():
    """Six fictional officers. Returns dict name->Person. Animated over frames 200..380."""
    P = {}
    P["pointer"] = Person("off1", SKINS[0], (0.9, 0.9, 0.88), (0.12, 0.12, 0.14), jacket=(0.1, 0.12, 0.2), hair=(0.06, 0.06, 0.06),
                          hair_style="receding", mustache=True, glasses=True, belly=1.15)
    P["laugh1"] = Person("off2", SKINS[1], (0.6, 0.72, 0.85), (0.15, 0.14, 0.13), hair=(0.02, 0.02, 0.02), mustache=True, belly=1.25)
    P["laugh2"] = Person("off3", SKINS[2], (0.92, 0.88, 0.78), (0.3, 0.26, 0.2), jacket=(0.45, 0.33, 0.18), hair=(0.35, 0.35, 0.35),
                         hair_style="receding", glasses=True, belly=1.1)
    P["glass"] = Person("off4", SKINS[3], (0.95, 0.95, 0.95), (0.08, 0.08, 0.1), jacket=(0.3, 0.05, 0.08), hair=(0.03, 0.03, 0.03),
                        mustache=True, belly=1.2)
    P["snack"] = Person("off5", SKINS[4], (0.78, 0.7, 0.85), (0.1, 0.1, 0.12), hair=(0.25, 0.25, 0.25), hair_style="short", glasses=True, belly=1.3)
    P["sofa"] = Person("off6", SKINS[5], (0.85, 0.9, 0.8), (0.18, 0.17, 0.16), jacket=(0.12, 0.2, 0.15), hair=(0.05, 0.05, 0.05),
                       mustache=True, belly=1.35)
    P["junior"] = Person("off7", (0.5, 0.33, 0.23), (0.96, 0.85, 0.35), (0.12, 0.13, 0.2), hair=(0.02, 0.02, 0.02), belly=0.95)
    fl = ROOM["floor"]
    place(P["junior"], 14.45, 71.35, 135)
    place(P["pointer"], 12.95, 69.95, -90)
    place(P["laugh1"], 15.3, 73.65, 200)
    place(P["laugh2"], 15.85, 72.9, 95)
    place(P["glass"], 12.2, 72.7, 210)
    place(P["snack"], 10.95, 74.2, -100)
    place(P["sofa"], ROOM["x1"] - 0.8, 70.4, 90)

    F0, F1 = 200, 400
    m_glass = _MATS["glassm"]
    # ---- sofa officer: seated, reclined, glass in hand, slow head nod
    so = P["sofa"]
    for f in (F0, F1):
        so.sit(f, seat_h=0.44, recline=0.25)
        so.key(f, sh_L=(0.3, 0.1, -0.25), el_L=(0.6, 0, 0), sh_R=(0.5, 0, 0.2), el_R=(1.3, 0, 0))
    glass_obj((0, 0.02, -0.08), m_glass, _MATS["cola"], so.J["wr_R"]).rotation_euler = (math.pi / 2 - 0.4, 0, 0)
    for f in range(F0, F1, 15):
        so.key(f, head=(0.1 + 0.08 * math.sin(f / 9.0), 0, 0.25 + 0.1 * math.sin(f / 23)), neck=(0.05, 0, 0))
    # ---- laughing pair
    for k, nm in enumerate(("laugh1", "laugh2")):
        pp = P[nm]
        pp.stand(F0)
        for f in range(F0, F1, 3):
            ph = f / 30.0 * 2 * math.pi * 2.2 + k
            lift = 0.5 + 0.5 * math.sin(ph)
            pp.key(f, spine=(-0.06 - 0.1 * lift, 0, 0.04 * math.sin(ph / 2)), head=(-0.18 - 0.2 * lift, 0, 0.1 * k), neck=(-0.05, 0, 0))
            pp.mouth.scale = (1.1, 1, 1.5 + 2.5 * lift)
            pp.mouth.keyframe_insert("scale", frame=f)
        pp.key(F0, sh_L=(0.35, 0, -0.15), el_L=(1.6, 0, 0.2), sh_R=(0.1, 0, 0.15), el_R=(0.3, 0, 0))
        if k == 0:  # hand on belly + other hand slapping friend's shoulder
            for f in range(F0, F1, 10):
                pp.key(f, sh_R=(0.9 + 0.25 * math.sin(f / 4.0), 0, 0.5), el_R=(0.6, 0, 0))
    # ---- raising glass (cheers) officer
    go = P["glass"]
    go.stand(F0)
    glass_obj((0, 0.02, -0.08), m_glass, _MATS["juice"], go.J["wr_R"]).rotation_euler = (math.pi / 2, 0, 0)
    go.key(F0, sh_R=(0.3, 0, 0.1), el_R=(1.4, 0, 0), sh_L=(0.1, 0, -0.1), el_L=(0.2, 0, 0), head=(0, 0, 0))
    go.key(268, sh_R=(0.3, 0, 0.1), el_R=(1.4, 0, 0))
    go.key(290, sh_R=(2.5, 0, 0.25), el_R=(0.4, 0, 0), head=(-0.15, 0, 0.1))
    go.key(330, sh_R=(2.55, 0, 0.2), el_R=(0.35, 0, 0), head=(-0.18, 0, 0.12))
    go.key(360, sh_R=(1.2, 0, 0.1), el_R=(1.2, 0, 0))
    for f in range(F0, F1, 6):
        go.mouth.scale = (1.2, 1, 1.5 + 1.5 * (0.5 + 0.5 * math.sin(f / 3.0)))
        go.mouth.keyframe_insert("scale", frame=f)
    # ---- snack officer: hand to mouth loop
    sn = P["snack"]
    sn.stand(F0)
    sam = bpy.data.objects.new("held_samosa", None)
    s_m = _MATS["samosa"]
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=3, radius1=0.045, radius2=0.0, depth=0.06)
    so_ = mesh_obj("held_samosa", bm, s_m, sn.J["wr_R"], (0, 0.03, -0.1))
    so_.rotation_euler = (0.3, 0, 0)
    for f in range(F0, F1, 3):
        ph = (f / 30.0) / 1.6 * 2 * math.pi
        up = 0.5 - 0.5 * math.cos(ph)
        sn.key(f, sh_R=(0.35 + 0.55 * up, 0, 0.15 - 0.15 * up), el_R=(1.0 + 1.25 * up, 0, 0.1), head=(0.05 * up, 0, 0.05),
               sh_L=(0.6, 0, -0.1), el_L=(1.2, 0, 0))
        sn.mouth.scale = (1.2, 1, 1 + 1.5 * (0.5 + 0.5 * math.sin(f / 2.5)) * (1 - up))
        sn.mouth.keyframe_insert("scale", frame=f)
    # ---- pointer: leaning over the table, examining then pointing at the hump (IK later)
    po = P["pointer"]
    po.stand(F0)
    finger = cyl("finger", 0.008, 0.075, (0, 0.0, -0.16), po.m_skin, po.J["wr_R"], verts=8)
    for f in range(F0, F1, 3):
        po.key(f, spine=(-0.42 - 0.03 * math.sin(f / 7.0), 0, 0), neck=(-0.05, 0, 0), head=(-0.12, 0, 0.05 * math.sin(f / 11.0)),
               hip_L=(-0.2, 0, 0.05), hip_R=(-0.25, 0, -0.05), kn_L=(0.15, 0, 0), kn_R=(0.2, 0, 0))
        po.mouth.scale = (1, 1, 1 + 1.2 * max(0, math.sin(f / 2.2)))
        po.mouth.keyframe_insert("scale", frame=f)
    # ---- junior: "Sir, paint?" -- lifts a yellow paint bucket towards the boss, gets a samosa plate instead
    ju = P["junior"]
    ju.stand(F0)
    m_y = mat("paint_yellow", (0.95, 0.72, 0.03), 0.35)
    m_tin = mat("tin", (0.7, 0.7, 0.72), 0.3, metal=1.0)
    # held in front of the palm, upright while the forearm is horizontal (presenting it)
    bucket = cyl("paint_bucket", 0.085, 0.2, (0, 0.105, -0.1), m_tin, ju.J["wr_R"], verts=28)
    cyl("paint_label", 0.087, 0.1, (0, 0, 0), m_y, bucket, verts=28)
    cyl("paint_spill", 0.075, 0.006, (0, 0, 0.098), m_y, bucket, verts=28)
    torus("paint_handle", 0.08, 0.004, (0, 0, 0.1), m_tin, bucket, rot=(0, math.pi / 2, 0), seg=24, rseg=6)
    bucket.rotation_euler = (-1.5, 0, 0)
    ju.key(F0, sh_R=(0.85, 0, 0.1), el_R=(0.65, 0, 0), sh_L=(0.05, 0, -0.05), el_L=(0.15, 0, 0), head=(0, 0, 0))
    ju.key(282, sh_R=(0.85, 0, 0.1), el_R=(0.65, 0, 0), head=(0, 0, 0))
    ju.key(296, sh_R=(1.25, 0, 0.05), el_R=(0.35, 0, 0), sh_L=(0.6, 0, -0.2), el_L=(1.2, 0, 0), head=(0.05, 0, -0.1), spine=(-0.08, 0, 0))
    for f in range(300, 330, 6):   # hopeful little shakes of the bucket
        ju.key(f, sh_R=(1.25 + 0.06 * ((f // 6) % 2), 0, 0.05), el_R=(0.35, 0, 0))
    ju.key(338, sh_R=(1.1, 0, 0.05), el_R=(0.4, 0, 0), head=(0.25, 0, -0.25), spine=(0.0, 0, 0))   # looks down at the plate
    ju.key(360, sh_R=(0.9, 0, 0.1), el_R=(0.6, 0, 0), sh_L=(0.2, 0, -0.1), el_L=(0.5, 0, 0), head=(0.2, 0, -0.3))
    # boss slides the samosa plate across instead of answering
    plate = bpy.data.objects["boss_plate"]
    p0 = plate.location.copy()
    p1 = Vector((TABLE.x + 0.25, TABLE.y + 0.3, p0.z))
    for f, u in ((F0, 0.0), (322, 0.0), (330, 0.45), (340, 0.95), (346, 1.0), (F1, 1.0)):
        plate.location = p0.lerp(p1, u)
        plate.keyframe_insert("location", frame=f)
    return P


def pointer_ik(P, sheet_hump):
    po = P["pointer"]
    sc = bpy.context.scene
    tableL = Vector((TABLE.x - 0.45, TABLE.y - 0.32, TABLE.z + 0.03))
    for f in range(200, 400, 2):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        u = (f - 300) / 30.0
        # first examining (hand hovering), then jabbing the hump spot from ~frame 320
        if f < 318:
            tgt = Vector((TABLE.x - 0.08, TABLE.y - 0.2 + 0.08 * math.sin(f / 9.0), TABLE.z + 0.12))
        else:
            jab = 0.5 + 0.5 * math.cos((f - 318) / 30.0 * 2 * math.pi * 2.0)
            tgt = sheet_hump + Vector((0, 0, 0.17 + 0.05 * jab))
        plate = bpy.data.objects["boss_plate"]
        lt = tableL
        if 314 <= f <= 350:
            pe = plate.matrix_world.translation + Vector((-0.14, -0.04, 0.03))
            w = smoothstep((f - 314) / 8.0) * (1 - smoothstep((f - 342) / 8.0))
            lt = tableL.lerp(pe, w)
        for side, target, a, b in (("R", tgt, 0.29, 0.265 + 0.11), ("L", lt, 0.29, 0.265 + 0.07)):
            sh = po.J[f"sh_{side}"]
            pole = Vector((1.0 if side == "R" else -1.0, -0.2, -1.0))
            pole = po.root.matrix_world.to_3x3() @ Vector((1.0 if side == "R" else -1.0, -0.5, -0.5))
            eul, el = ik2(sh.matrix_world.translation, target, sh.parent.matrix_world, a, b, pole)
            keyrot(sh, f, eul)
            keyrot(po.J[f"el_{side}"], f, (el, 0, 0))
            keyrot(po.J[f"wr_{side}"], f, (0.25 if side == "L" else -0.1, 0, 0))


# --------------------------------------------------------------------------- officers: dressed rigs driven by the Person rigs
OFFICER_LOOKS = {
    "pointer": dict(skin=SKINS[0], shirt=(0.9, 0.9, 0.88), trousers=(0.12, 0.12, 0.14), jacket=(0.1, 0.12, 0.2), hair=(0.06, 0.06, 0.06),
                    hair_style="receding", mustache=True, glasses=True, belly=1.15),
    "laugh1": dict(skin=SKINS[1], shirt=(0.6, 0.72, 0.85), trousers=(0.15, 0.14, 0.13), hair=(0.02, 0.02, 0.02), mustache=True, belly=1.25),
    "laugh2": dict(skin=SKINS[2], shirt=(0.92, 0.88, 0.78), trousers=(0.3, 0.26, 0.2), jacket=(0.45, 0.33, 0.18), hair=(0.35, 0.35, 0.35),
                   hair_style="receding", glasses=True, belly=1.1),
    "glass": dict(skin=SKINS[3], shirt=(0.95, 0.95, 0.95), trousers=(0.08, 0.08, 0.1), jacket=(0.3, 0.05, 0.08), hair=(0.03, 0.03, 0.03),
                  mustache=True, belly=1.2),
    "snack": dict(skin=SKINS[4], shirt=(0.78, 0.7, 0.85), trousers=(0.1, 0.1, 0.12), hair=(0.25, 0.25, 0.25), hair_style="short", glasses=True,
                  belly=1.3),
    "junior": dict(skin=(0.5, 0.33, 0.23), shirt=(0.96, 0.85, 0.35), trousers=(0.12, 0.13, 0.2), hair=(0.02, 0.02, 0.02), hair_style="short",
                   belly=0.95),
    "sofa": dict(skin=SKINS[5], shirt=(0.85, 0.9, 0.8), trousers=(0.18, 0.17, 0.16), jacket=(0.12, 0.2, 0.15), hair=(0.05, 0.05, 0.05),
                 mustache=True, belly=1.35),
}
# rig FK bone <- Person joint (child joint gives the limb direction used to align the rest poses)
RETARGET = [("torso", "pelvis", None), ("hips", "pelvis", None), ("spine", "spine", None), ("ribs", "spine", None),
            ("neck", "neck", None), ("head", "head", None),
            ("upper_arm.L", "sh_L", "el_L"), ("forearm.L", "el_L", "wr_L"), ("hand.L", "wr_L", None),
            ("upper_arm.R", "sh_R", "el_R"), ("forearm.R", "el_R", "wr_R"), ("hand.R", "wr_R", None),
            ("thigh.L", "hip_L", "kn_L"), ("shin.L", "kn_L", "an_L"), ("foot.L", "an_L", None),
            ("thigh.R", "hip_R", "kn_R"), ("shin.R", "kn_R", "an_R"), ("foot.R", "an_R", None)]


def _person_ref(person):
    """World matrices of the Person joints in the neutral standing pose (all rotations zero)."""
    ref = {}
    J = person.J
    parent_of = {}
    for nm, ob in J.items():
        parent_of[nm] = next((k for k, v in J.items() if v == ob.parent), None)
    def mref(nm):
        if nm in ref:
            return ref[nm]
        ob = J[nm]
        loc = Vector((0, 0, 0.95 * person.s)) if nm == "pelvis" else ob.location.copy()
        pm = mref(parent_of[nm]) if parent_of[nm] else person.root.matrix_world
        ref[nm] = pm @ Matrix.Translation(loc)
        return ref[nm]
    for nm in J:
        mref(nm)
    return ref


def retarget_officers(P, f0=200, f1=400, step=2):
    from assets import RigMan
    sc = bpy.context.scene
    men = {}
    for name, person in P.items():
        lk = OFFICER_LOOKS[name]
        man = RigMan(f"om_{name}", **lk)
        rig = man.rig
        pb = rig.pose.bones
        sc.frame_set(f0)
        bpy.context.view_layer.update()
        pref = _person_ref(person)
        # place + scale: man pelvis height = person pelvis height
        man.root.matrix_world = person.root.matrix_world.copy()
        bpy.context.view_layer.update()
        hips_z = (rig.matrix_world @ pb["hips"].head).z - man.root.matrix_world.translation.z
        k = (0.95 * person.s) / hips_z
        man.root.scale = (k, k, k)
        bpy.context.view_layer.update()
        rmw = rig.matrix_world
        rrot = rmw.to_quaternion()
        # rest-pose world rotations of the FK bones, then align limbs to the Person's hanging limbs
        bref = {}
        acc = {}
        for bn, jn, cj in RETARGET:
            pbn = pb[bn]
            par = pbn.parent
            # accumulated alignment of the nearest mapped ancestor
            anc = par
            Ra = Quaternion()
            while anc is not None:
                if anc.name in acc:
                    Ra = acc[anc.name]
                    break
                anc = anc.parent
            q = Ra @ (rrot @ pbn.bone.matrix_local.to_quaternion())
            if cj:
                d_b = (q @ Vector((0, 1, 0))).normalized()
                d_p = (pref[cj].translation - pref[jn].translation).normalized()
                Rd = d_b.rotation_difference(d_p)
                q = Rd @ q
                Ra = Rd @ Ra
            acc[bn] = Ra
            bref[bn] = q
        jref = {jn: pref[jn].to_quaternion() for _, jn, _ in RETARGET}
        torso_off = (rmw @ pb["torso"].head) - pref["pelvis"].translation
        for f in range(f0, f1 + 1, step):
            sc.frame_set(f)
            for bn, jn, _ in RETARGET:
                bpy.context.view_layer.update()
                qj = person.J[jn].matrix_world.to_quaternion()
                qw = (qj @ jref[jn].inverted()) @ bref[bn]
                pbn = pb[bn]
                if bn == "torso":
                    head_w = person.J["pelvis"].matrix_world.translation + torso_off
                else:
                    head_w = rig.matrix_world @ pbn.head
                m = (rrot.inverted() @ qw).to_matrix().to_4x4()
                m.translation = rig.matrix_world.inverted() @ head_w
                pbn.matrix = m
                pbn.keyframe_insert("rotation_quaternion", frame=f)
                if bn == "torso":
                    pbn.keyframe_insert("location", frame=f)
        # hand props follow the new hands; hide the stand-in Person meshes
        sc.frame_set(300)
        bpy.context.view_layer.update()
        for side in ("L", "R"):
            for ch in list(person.J[f"wr_{side}"].children):
                if ch.type != "MESH" or ch.name.startswith(person.name):
                    continue
                if ch.name.startswith("finger"):
                    ch.hide_render = ch.hide_viewport = True
                    continue
                # same offset from the wrist, but measured from the man's own wrist (limb lengths differ)
                mw_j = person.J[f"wr_{side}"].matrix_world.copy()
                rel = mw_j.inverted() @ ch.matrix_world
                mw_j.translation = rig.matrix_world @ pb[f"hand.{side}"].head
                mw = mw_j @ rel
                ch.parent = rig
                ch.parent_type = "BONE"
                ch.parent_bone = f"hand.{side}"
                bpy.context.view_layer.update()
                ch.matrix_world = mw
        for ob in person.root.children_recursive:
            if ob.type == "MESH" and ob.parent and ob.parent.name.startswith(person.name):
                ob.hide_render = ob.hide_viewport = True
        men[name] = man
    return men


# --------------------------------------------------------------------------- scooter + rider action

def smoothstep(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def simulate_scooter():
    """Returns per-frame list of dicts for action frames (global ACT0..N_FRAMES-1)."""
    dt = 1.0 / FPS / 8
    g = 9.81
    T_HIT_GUESS = 3.2
    states = []
    x, y, yaw = -1.75, 35.2, 0.0
    dist = 0.0
    t = 0.0
    hit_t = None
    fall = None
    v = 6.3
    while t <= (N_FRAMES - ACT0) / FPS + 1e-6:
        st = {}
        if hit_t is None:
            v = 6.3 - 0.5 * t
            ty = 0.33 * smoothstep((t - 2.3) / 1.4)
            yawrate = (0.33 * (smoothstep((t + dt - 2.3) / 1.4) - smoothstep((t - 2.3) / 1.4))) / dt
            yaw = ty
            lean = -math.atan(v * yawrate / g) * 1.6
            pitch = 0.0
            steer = yawrate * 0.35
            lift = 0.0
            # front wheel position
            fy = y + 0.64 * math.cos(yaw)
            if fy >= HUMP_Y - HUMP_W / 2 - 0.05 and t > 1.0:
                hit_t = t
                hit = dict(v=v, lean=lean, yaw=yaw)
        if hit_t is not None:
            tau = t - hit_t
            # front wheel climbs: pitch from front wheel height vs rear
            fy = y + 0.64 * math.cos(yaw)
            ry = y - 0.64 * math.cos(yaw)
            hf, hr = hump_height(fy - HUMP_Y), hump_height(ry - HUMP_Y)
            # speed: hump scrubs speed, then sliding friction once on its side
            if fall is None:
                v = max(0.0, hit["v"] - 3.2 * tau)
            else:
                v = max(0.0, fall["v"] - 9.0 * (t - fall["t"]))
            # roll: unstable inverted pendulum, kicked by the hump
            T0 = 0.12
            if tau < T0:
                lean = hit["lean"] - 0.05 * tau / T0
            else:
                tt = tau - T0
                lean = hit["lean"] - 0.05 - 0.9 * tt - 0.5 * 7.5 * tt * tt
            if lean <= -1.42:
                if fall is None:
                    fall = dict(t=t, v=v)
                tt = t - fall["t"]
                lean = -1.42 + 0.06 * math.exp(-tt * 6) * math.sin(tt * 30)
            yaw = hit["yaw"] + 0.35 * smoothstep(tau / 1.2)
            steer = 0.25 * math.sin(min(tau, 0.6) * 18) * math.exp(-tau * 2) + 0.45 * smoothstep(tau / 0.5)
            pitch = math.atan2(hf - hr, 1.28) if fall is None else 0.0
            lift = (hf + hr) / 2 if fall is None else 0.0
        # integrate
        x += -v * math.sin(yaw) * dt
        y += v * math.cos(yaw) * dt
        dist += v * dt
        st.update(t=t, x=x, y=y, yaw=yaw, lean=lean, pitch=pitch, steer=steer, lift=lift, v=v, dist=dist, hit=hit_t, fall=fall)
        states.append(st)
        t += dt
    per_frame = states[::8]
    # shift so the front wheel meets the hump leading edge exactly at hit
    return per_frame, hit_t


RIDE_IK = ("hand.ik.L", "hand.ik.R", "foot.ik.L", "foot.ik.R", "elbow_target.ik.L", "elbow_target.ik.R",
           "knee_target.ik.L", "knee_target.ik.R")
RIDE_ROT = ("chest", "neck", "head", "torso")
# IK targets in rider-root space (pelvis origin, +Y forward, +Z up) for the lying pose
LIE_LOCAL = {"hand.ik.L": (-0.30, 0.38, 0.28), "hand.ik.R": (0.26, 0.30, 0.12), "foot.ik.L": (-0.16, 0.18, -0.72),
             "foot.ik.R": (0.12, 0.0, -0.86), "elbow_target.ik.L": (-0.7, 0.1, 0.2), "elbow_target.ik.R": (0.7, -0.1, 0.2),
             "knee_target.ik.L": (-0.2, 0.9, -0.3), "knee_target.ik.R": (0.2, 0.8, -0.3)}


def scooter_and_rider():
    from assets import BSScooter, BRider, scooter_lift_for_roll
    sc = bpy.context.scene
    S = BSScooter()
    rider = BRider()
    frames, hit_t = simulate_scooter()
    S.root.rotation_mode = "XYZ"
    S.lean.rotation_mode = "QUATERNION"
    m_ind = S.m_ind_L
    detach_tau = 0.28
    spin_r = spin_f = last_d = 0.0
    for i, st in enumerate(frames):
        f = ACT0 + i
        if f >= N_FRAMES:
            break
        t = st["t"]
        yaw, roll, pitch = st["yaw"], st["lean"], st["pitch"]
        lift = st["lift"] + scooter_lift_for_roll(roll)
        S.root.location = (st["x"], st["y"], 0.0)
        S.root.rotation_euler = (0, 0, yaw)
        S.root.keyframe_insert("location", frame=f)
        S.root.keyframe_insert("rotation_euler", frame=f)
        q = (Matrix.Translation((0, 0, lift)) @ Matrix.Rotation(pitch, 4, "X") @ Matrix.Rotation(roll, 4, "Y"))
        S.lean.location = q.to_translation()
        S.lean.rotation_quaternion = q.to_quaternion()
        S.lean.keyframe_insert("location", frame=f)
        S.lean.keyframe_insert("rotation_quaternion", frame=f)
        S.steer.rotation_euler = (0, 0, st["steer"])
        S.steer.keyframe_insert("rotation_euler", frame=f)
        dd = st["dist"] - last_d
        last_d = st["dist"]
        spin_f += dd / S.R
        if st["fall"] is not None:
            spin_r += max(0.0, 0.5 - (t - st["fall"]["t"]) * 0.25) * 0.6
        else:
            spin_r += dd / S.R
        S.rw.rotation_euler = (spin_r, 0, 0)
        S.fw.rotation_euler = (spin_f, 0, 0)
        S.rw.keyframe_insert("rotation_euler", frame=f)
        S.fw.keyframe_insert("rotation_euler", frame=f)
        # LEFT indicator blink 1.5 Hz from t=0.3 -- keeps blinking after the fall ("left on read")
        on = 1.0 if (t > 0.3 and ((t - 0.3) * 1.5) % 1.0 < 0.5) else 0.0
        p = m_ind.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        p.default_value = 14.0 * on
        p.keyframe_insert("default_value", frame=f)
        S.ind_light.data.energy = 3.0 * on
        S.ind_light.data.keyframe_insert("energy", frame=f)
        S.ind_light_r.data.energy = 2.0 * on
        S.ind_light_r.data.keyframe_insert("energy", frame=f)
    for idb in (m_ind.node_tree, S.ind_light.data, S.ind_light_r.data):
        ad = idb.animation_data
        if ad and ad.action:
            for fc in _fcurves(ad.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
    # ---------------------------------------------------------------- rider
    seat = Matrix.Translation(S.seat_pt + Vector((0, 0.14, 0.03)))
    R = rider
    det_frame = p_det = q_det = vel_det = yaw_det = None
    local_det = {}
    for i, st in enumerate(frames):
        f = ACT0 + i
        if f >= N_FRAMES:
            break
        sc.frame_set(f)
        lean_mw = S.lean.matrix_world.copy()
        tau = None if st["hit"] is None else st["t"] - st["hit"]
        if tau is None or tau < detach_tau:
            M = lean_mw @ seat
            R.root.location = M.to_translation()
            R.root.rotation_quaternion = M.to_quaternion()
            R.root.keyframe_insert("location", frame=f)
            R.root.keyframe_insert("rotation_quaternion", frame=f)
            look = 0.0 if st["t"] < 1.8 else 0.45 * smoothstep((st["t"] - 1.8) / 0.8)
            chest, head_x, head_z = 0.12, 0.08, look
            if tau is not None:  # startled: head snaps back, chest jolts
                k = smoothstep(tau / detach_tau)
                chest = 0.12 - 0.35 * k
                head_x = 0.08 - 0.4 * k
                head_z = look * (1 - k)
            R.rot_bone("chest", (chest, 0, 0))
            R.rot_bone("torso", (0, 0, 0))
            R.rot_bone("neck", (0.0, 0, 0))
            R.rot_bone("head", (head_x, head_z, 0))
            bpy.context.view_layer.update()
            rmw = R.root.matrix_world
            for side, (g, off) in (("L", S.grip_L), ("R", S.grip_R)):
                sx = -1 if side == "L" else 1
                wpos, wrot = R.grip_world(side, g.matrix_world @ off, rmw)
                R.set_bone_world(f"hand.ik.{side}", wpos, wrot)
                R.set_bone_world(f"elbow_target.ik.{side}", rmw @ Vector((sx * 0.6, -0.1, 0.25)))
                foot = S.foot_L if side == "L" else S.foot_R
                if tau is not None:
                    foot = foot + Vector((sx * 0.25, 0.1, 0.25)) * smoothstep(tau / detach_tau)
                R.set_bone_world(f"foot.ik.{side}", lean_mw @ foot)
                R.set_bone_world(f"knee_target.ik.{side}", rmw @ Vector((sx * 0.25, 0.8, 0.2)))
            R.key_bones(f, RIDE_IK + RIDE_ROT)
            if tau is not None and det_frame is None and tau + 1.0 / FPS >= detach_tau:
                det_frame = f
                p_det = M.to_translation()
                q_det = M.to_quaternion()
                hv = Vector((-math.sin(st["yaw"]), math.cos(st["yaw"]), 0)) * max(st["v"] + 0.9, 3.0)
                vel_det = hv + Vector((-math.cos(st["yaw"]), -math.sin(st["yaw"]), 0)) * 1.7
                yaw_det = st["yaw"]
                bpy.context.view_layer.update()
                inv = R.root.matrix_world.inverted()
                for b in RIDE_IK:
                    local_det[b] = inv @ (R.rig.matrix_world @ R.rig.pose.bones[b].head)
                    local_det[b + "#rot"] = (inv @ R.rig.matrix_world @ R.rig.pose.bones[b].matrix).to_3x3().normalized()
        else:
            tf = (f - det_frame) / FPS
            z0 = p_det.z
            zg = 0.15
            Tf = math.sqrt(2 * (z0 - zg) / 9.81)
            if tf < Tf:
                pos = p_det + vel_det * tf
                pos.z = z0 - 0.5 * 9.81 * tf * tf
                s = (tf / Tf) ** 1.6
                slide_extra = 0.0
            else:
                ts = tf - Tf
                vh = vel_det.copy(); vh.z = 0
                spd = vh.length
                dec = 4.5
                tt = min(ts, spd / dec)
                d = spd * tt - 0.5 * dec * tt * tt
                pos = p_det + vel_det * Tf + vh.normalized() * d
                pos.z = zg + 0.03 * math.exp(-ts * 10) * abs(math.sin(ts * 25))
                s = 1.0
                slide_extra = smoothstep(ts / 0.6)
            # lying: spine horizontal pointing left-back of travel, chest turned up/forward
            ya = yaw_det + 0.25
            zdir = Vector((-math.cos(ya), -math.sin(ya), 0.06)).normalized()
            fwd = Vector((-math.sin(ya), math.cos(ya), 0))
            a = 0.75 - 0.25 * slide_extra
            ydir = (Vector((0, 0, 1)) * math.cos(a) + fwd * math.sin(a))
            ydir = (ydir - zdir * ydir.dot(zdir)).normalized()
            xdir = ydir.cross(zdir)
            q_lie = Matrix((xdir, ydir, zdir)).transposed().to_quaternion()
            q_mid = q_det.slerp(q_lie, 0.9 + 0.1 * slide_extra if tf >= Tf else s * 0.9)
            R.root.location = pos
            R.root.rotation_quaternion = q_mid
            R.root.keyframe_insert("location", frame=f)
            R.root.keyframe_insert("rotation_quaternion", frame=f)
            k = smoothstep(tf / (Tf + 0.2))
            R.rot_bone("chest", (-0.23 + 0.2 * k, 0, 0.15 * k))
            R.rot_bone("head", (-0.32 + 0.5 * k, 0.0, 0.25 * k))
            bpy.context.view_layer.update()
            rmw = R.root.matrix_world
            for b in RIDE_IK:
                loc = local_det[b].lerp(Vector(LIE_LOCAL[b]), k)
                R.set_bone_world(b, rmw @ loc, rmw.to_3x3().normalized() @ local_det[b + "#rot"])
            R.key_bones(f, RIDE_IK + RIDE_ROT)
    return S, rider, frames, hit_t


def _fcurves(action):
    try:
        return list(action.fcurves)
    except AttributeError:
        out = []
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out.extend(cb.fcurves)
        return out


def highlight_ring():
    meta = json.load(open(os.path.join(A, "blueprint.json")))
    u, v = meta["hump_uv"]
    cx = TABLE.x - SHEET["w"] / 2 + u * SHEET["w"]
    cy = TABLE.y - SHEET["h"] / 2 + v * SHEET["h"]
    rx = meta["hump_w_frac"] * SHEET["w"] * 0.62
    ry = meta["hump_h_frac"] * SHEET["h"] * 1.35
    cu = bpy.data.curves.new("ring", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    n = 64
    sp.points.add(n)
    for i in range(n + 1):
        a = 2 * math.pi * i / n * 1.08 + 0.4
        sp.points[i].co = (cx + rx * math.cos(a) * (1 + 0.04 * math.sin(3 * a)), cy + ry * math.sin(a), TABLE.z + 0.004, 1)
    cu.bevel_depth = 0.0028
    cu.bevel_resolution = 2
    ob = bpy.data.objects.new("ring", cu)
    link(ob)
    ob.data.materials.append(emissive("ringred", (1.0, 0.05, 0.03), 6.0))
    cu.bevel_factor_end = 0.0
    cu.keyframe_insert("bevel_factor_end", frame=372)
    cu.bevel_factor_end = 1.0
    cu.keyframe_insert("bevel_factor_end", frame=394)
    return Vector((cx, cy, TABLE.z))


def _drive(car, f_show, f_hide, x, direction, y_of_t, wb, R):
    """Key a car along the road: visible between f_show..f_hide (parked far away otherwise). Hump response on both axles."""
    far = Vector((0, -900, -50))
    car.root.rotation_euler = (0, 0, 0 if direction > 0 else math.pi)
    car.root.location = far
    car.root.keyframe_insert("location", frame=f_show - 1)
    spin = 0.0
    last = None
    for f in range(f_show, f_hide + 1):
        t = (f - f_show) / FPS
        y = y_of_t(t)
        car.root.location = (x, y, 0)
        car.root.keyframe_insert("location", frame=f)
        yf, yr = y + direction * wb / 2, y - direction * wb / 2
        hf = max(hump_height(yf - YELLOW_Y), hump_height(yf - HUMP_Y))
        hr = max(hump_height(yr - YELLOW_Y), hump_height(yr - HUMP_Y))
        car.body.location = (0, 0, (hf + hr) / 2)
        car.body.rotation_euler = (math.atan2(hf - hr, wb), 0, 0)
        car.body.keyframe_insert("location", frame=f)
        car.body.keyframe_insert("rotation_euler", frame=f)
        if last is not None:
            spin += abs(y - last) / R
        last = y
        for w in car.wheels:
            w.rotation_euler = (spin, 0, 0)
            w.keyframe_insert("rotation_euler", frame=f)
    car.root.location = far
    car.root.keyframe_insert("location", frame=f_hide + 1)
    ad = car.root.animation_data
    for fc in _fcurves(ad.action):
        for kp in fc.keyframe_points:
            if kp.co.x in (f_show - 1, f_hide):
                kp.interpolation = "CONSTANT"


def traffic():
    """User-provided cars: Honda City slows for the visible yellow breaker (S02, 'green flag');
    oncoming SUV + a car pulling away up the road in the opening shot (S01)."""
    from assets import CityCar, LowPolyCar
    cars = {}
    # Honda City, oncoming lane (x=+1.75), moving -Y; brakes for the yellow hump at y=-30 around frame 118
    city = CityCar("city", paint=(0.78, 0.78, 0.8))
    v0, v_h, a_dec, a_acc = 7.5, 2.0, 3.6, 1.6
    t_brake = (v0 - v_h) / a_dec
    d_brake = (v0 + v_h) / 2 * t_brake
    # front axle reaches hump front edge (y = -30 + 1.85) at t_h; choose start so t_h = (118-80)/30
    t_h = (118 - 80) / FPS
    def city_y(t, y0=None):
        # distance travelled
        if t < t_h - t_brake:
            d = v0 * t
        elif t < t_h + 0.9:
            tt = t - (t_h - t_brake)
            if tt < t_brake:
                d = v0 * (t_h - t_brake) + v0 * tt - 0.5 * a_dec * tt * tt
            else:
                d = v0 * (t_h - t_brake) + d_brake + v_h * (tt - t_brake)
        else:
            d0 = v0 * (t_h - t_brake) + d_brake + v_h * 0.9
            tt = t - (t_h + 0.9)
            d = d0 + v_h * tt + 0.5 * a_acc * tt * tt
        return city_y.y0 - d
    d_at_h = v0 * (t_h - t_brake) + d_brake
    city_y.y0 = (YELLOW_Y + 1.85 + city.wb / 2) + d_at_h
    _drive(city, 80, 160, 1.75, -1, city_y, city.wb, city.R)
    cars["city"] = city
    # S01: oncoming SUV passes the camera; a hatch pulls away ahead in our lane
    suv = LowPolyCar("Terra", "suv")
    _drive(suv, 0, 92, 1.8, -1, lambda t: 24.0 - 9.0 * t, 2.9, suv.R)
    cars["suv"] = suv
    ahead = LowPolyCar("Cubara", "ahead", head_on=False)
    _drive(ahead, 0, 92, -1.7, 1, lambda t: 16.0 + 6.5 * t, 2.9, ahead.R)
    cars["ahead"] = ahead
    return cars


def build():
    sc = reset()
    sc.frame_start = 0
    sc.frame_end = N_FRAMES - 1
    environment()
    party_house()
    P = officers()
    hump_pt = highlight_ring()
    pointer_ik(P, hump_pt)
    men = retarget_officers(P)
    S, rider, frames, hit_t = scooter_and_rider()
    cars = traffic()
    return dict(scene=sc, officers=P, scooter=S, rider=rider, frames=frames, hit_t=hit_t, hump_pt=hump_pt, cars=cars, men=men)
