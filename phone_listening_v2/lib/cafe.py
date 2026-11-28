"""An old Bombay Irani cafe: checkered floor, bentwood chairs, marble-top tables on cast-iron bases,
teak wall panelling, bevelled mirrors, a glass-jar counter, a slow ceiling fan and late-afternoon sun
through tall wooden windows. Built at real scale (metres). Hero table at the origin, top at z=0.76.
"""
import math
import random

import bpy
from mathutils import Vector

from lib import core as C

TOP_Z = 0.76
WIN_X = 1.6


def M():
    return {
        "marble": _marble(),
        "iron": C.mat("cf_iron", "#151413", rough=0.45, metal=0.85, rough_var=0.15, bump=0.15, bump_scale=60),
        "bentwood": C.mat("cf_bentwood", "#3A1E10", rough=0.32, coat=0.5, coat_rough=0.2, rough_var=0.08,
                          bump=0.05, bump_scale=200),
        "cane": _cane(),
        "teak": C.tex_mat("cf_teak", "textures/pbr/hardwood2_diffuse.jpg", rough_map="textures/pbr/hardwood2_roughness.jpg",
                          bump_map="textures/pbr/hardwood2_bump.jpg", scale=(0.6, 0.6, 0.6), tint="#6B3A1E",
                          coat=0.35, coat_rough=0.25, coords="Object", bump=0.25),
        "floor": C.tex_mat("cf_floor", "textures/pbr/FloorsCheckerboard_S_Diffuse.jpg",
                           normal_map="textures/pbr/FloorsCheckerboard_S_Normal.jpg", scale=(0.42, 0.42, 0.42),
                           tint="#F2E6D3", rough=0.45, coat=0.15, coat_rough=0.3, coords="Object", bump=0.5),
        "plaster": C.mat("cf_plaster", "#C9C4A2", rough=0.9, rough_var=0.05, bump=0.12, bump_scale=8),
        "plaster_hi": C.mat("cf_plaster_hi", "#E7DCC0", rough=0.9, bump=0.1, bump_scale=6),
        "mirror": C.mat("cf_mirror", "#D8D8D8", rough=0.03, metal=1.0, rough_var=0.02, bump=0.004, bump_scale=40),
        "glass": C.mat("cf_glass", "#FFFFFF", rough=0.02, trans=1.0, ior=1.5),
        "winglass": shadow_glass("cf_winglass"),
        "brass": C.mat("cf_brass", "#B58A3C", rough=0.3, metal=1.0, rough_var=0.12, bump=0.03, bump_scale=300),
        "chai": C.mat("cf_chai", "#A8683A", rough=0.15, sss=0.6, sss_radius=(0.9, 0.5, 0.25), sss_scale=0.01),
        "steel": C.mat("cf_steel", "#C9CCCF", rough=0.22, metal=1.0, aniso=0.4),
        "bun": C.mat("cf_bun", "#C27A35", rough=0.6, sss=0.15, sss_radius=(1, 0.6, 0.3), sss_scale=0.004,
                     bump=0.3, bump_scale=120),
        "butter": C.mat("cf_butter", "#F2D98A", rough=0.35, sss=0.4, sss_radius=(1, 0.8, 0.4), sss_scale=0.004),
        "ceramic": C.mat("cf_ceramic", "#F3EFE6", rough=0.12, coat=0.6),
        "blackboard": C.mat("cf_board", "#1D2420", rough=0.85),
        "ceiling": C.mat("cf_ceiling", "#D9D2BE", rough=0.95),
        "fanwood": C.mat("cf_fanwood", "#4A2A16", rough=0.4, coat=0.3),
        "napkin": C.mat("cf_napkin", "#EEEAE0", rough=0.95, sheen=0.4),
    }


def shadow_glass(name, tint="#FFFFFF"):
    """Window glass that lets sunlight through (shadow rays see it as transparent)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    gl = nt.nodes.new("ShaderNodeBsdfGlass")
    gl.inputs["Roughness"].default_value = 0.0
    gl.inputs["IOR"].default_value = 1.45
    gl.inputs["Color"].default_value = C.lin(tint)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx2 = nt.nodes.new("ShaderNodeMixShader")
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.45
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Roughness"].default_value = 0.0
    nt.links.new(fr.outputs[0], mx2.inputs[0])
    nt.links.new(tr.outputs[0], mx2.inputs[1])
    nt.links.new(gloss.outputs[0], mx2.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], mx.inputs[0])
    nt.links.new(mx2.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def _marble():
    m = bpy.data.materials.new("cf_marble")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 3.0
    n1.inputs["Detail"].default_value = 12
    n1.inputs["Distortion"].default_value = 2.5
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 2.2
    wv.inputs["Distortion"].default_value = 9.0
    wv.inputs["Detail"].default_value = 6
    wv.inputs["Detail Scale"].default_value = 1.5
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    nt.links.new(n1.outputs["Color"], wv.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = C.lin("#6E6A66")
    ramp.color_ramp.elements[1].position = 0.12
    ramp.color_ramp.elements[1].color = C.lin("#ECE8E1")
    e = ramp.color_ramp.elements.new(1.0)
    e.color = C.lin("#F4F1EC")
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.12
    p.inputs["Coat Weight"].default_value = 0.4
    p.inputs["Coat Roughness"].default_value = 0.06
    p.inputs["Subsurface Weight"].default_value = 0.15
    p.inputs["Subsurface Scale"].default_value = 0.01
    rv = nt.nodes.new("ShaderNodeTexNoise")
    rv.inputs["Scale"].default_value = 40
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.06
    mr.inputs["To Max"].default_value = 0.22
    nt.links.new(tc.outputs["Object"], rv.inputs["Vector"])
    nt.links.new(rv.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], p.inputs["Roughness"])
    return m


def _cane():
    m = bpy.data.materials.new("cf_cane")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = 140
    ck.inputs["Color1"].default_value = C.lin("#C9A066")
    ck.inputs["Color2"].default_value = C.lin("#8F6A3C")
    nt.links.new(tc.outputs["Object"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.4
    nt.links.new(ck.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = 0.55
    p.inputs["Sheen Weight"].default_value = 0.3
    return m


# ------------------------------------------------------------------ furniture
def marble_table(name, loc, mt, r=0.36):
    root = C.empty(name, loc)
    top = C.cyl(name + "_top", r, 0.028, (0, 0, TOP_Z - 0.014), mt["marble"], verts=96, bevel=0.004, segs=4)
    top.parent = root
    rim = C.lathe(name + "_rim", [(r - 0.01, -0.03), (r + 0.004, -0.03), (r + 0.004, -0.018), (r - 0.01, -0.018)],
                  mt["iron"], steps=96)
    rim.location = (0, 0, TOP_Z)
    rim.parent = root
    base = C.lathe(name + "_base", [(0.0, 0.0), (0.22, 0.0), (0.22, 0.012), (0.17, 0.03), (0.06, 0.05), (0.035, 0.08),
                                     (0.03, 0.3), (0.042, 0.33), (0.028, 0.36), (0.026, 0.6), (0.04, 0.63), (0.09, 0.69),
                                     (0.12, 0.71), (0.12, 0.72), (0.0, 0.72)], mt["iron"], steps=64)
    base.parent = root
    return root


def bentwood_chair(name, loc, yaw, mt):
    """Classic No.14-style bentwood chair: steamed-wood hoops and legs, caned seat."""
    root = C.empty(name, loc)
    sh = 0.46
    seat_r = 0.205
    ring = C.tube(name + "_ring", [(seat_r * math.cos(a), seat_r * math.sin(a), sh) for a in
                                   [i * math.tau / 12 for i in range(12)]], 0.014, mt["bentwood"], closed=True)
    ring.parent = root
    seat = C.cyl(name + "_seat", seat_r - 0.006, 0.008, (0, 0, sh + 0.004), mt["cane"], verts=64)
    seat.parent = root
    for i, a in enumerate((45, 135, 225, 315)):
        a = math.radians(a)
        top = (0.17 * math.cos(a), 0.17 * math.sin(a), sh)
        bot = (0.24 * math.cos(a), 0.24 * math.sin(a), 0.0)
        mid = ((top[0] + bot[0]) / 2 * 1.02, (top[1] + bot[1]) / 2 * 1.02, sh / 2)
        C.tube(name + f"_leg{i}", [top, mid, bot], 0.013, mt["bentwood"]).parent = root
    lr = C.tube(name + "_legring", [(0.205 * math.cos(a), 0.205 * math.sin(a), 0.17) for a in
                                     [i * math.tau / 12 for i in range(12)]], 0.008, mt["bentwood"], closed=True)
    lr.parent = root
    # back: two rear posts that sweep up into a hoop, and an inner loop
    bx = -0.17
    pts = [(bx, -0.13, sh), (bx - 0.035, -0.15, sh + 0.25), (bx - 0.06, -0.12, sh + 0.45), (bx - 0.07, 0.0, sh + 0.5),
           (bx - 0.06, 0.12, sh + 0.45), (bx - 0.035, 0.15, sh + 0.25), (bx, 0.13, sh)]
    C.tube(name + "_back", pts, 0.013, mt["bentwood"]).parent = root
    inner = [(bx - 0.02, -0.075, sh + 0.12), (bx - 0.045, -0.085, sh + 0.3), (bx - 0.055, 0.0, sh + 0.37),
             (bx - 0.045, 0.085, sh + 0.3), (bx - 0.02, 0.075, sh + 0.12)]
    C.tube(name + "_inner", inner, 0.01, mt["bentwood"]).parent = root
    root.rotation_euler = (0, 0, yaw)
    return root


def chai_glass(name, loc, mt, fill=0.75):
    """Fluted 'cutting chai' glass with chai inside."""
    root = C.empty(name, loc)
    prof = [(0.0, 0.0), (0.024, 0.0), (0.026, 0.004), (0.0285, 0.075), (0.0295, 0.082), (0.0275, 0.082),
            (0.0265, 0.075), (0.0245, 0.006), (0.0, 0.006)]
    g = C.lathe(name + "_glass", prof, mt["glass"], steps=96)
    # vertical flutes: displace by angle
    me = g.data
    for v in me.vertices:
        a = math.atan2(v.co.y, v.co.x)
        rr = math.hypot(v.co.x, v.co.y)
        if rr > 0.02 and 0.008 < v.co.z < 0.07:
            k = 1 + 0.035 * abs(math.cos(a * 8))
            v.co.x *= k
            v.co.y *= k
    g.parent = root
    h = 0.006 + 0.066 * fill
    liq = C.lathe(name + "_chai", [(0.0, 0.0065), (0.0242, 0.0065), (0.0262 * (0.96 + 0.04 * fill), h), (0.0, h)],
                  mt["chai"], steps=64)
    liq.parent = root
    return root


def steam(name, loc, f0=1, f1=400, height=0.12):
    """Thin rising steam: a small volume with animated noise density."""
    o = C.cyl(name, 0.03, height, (loc[0], loc[1], loc[2] + height / 2), None, verts=24)
    m = bpy.data.materials.new(name + "_vol")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 3.5
    nz.inputs["Detail"].default_value = 6
    nz.inputs["Distortion"].default_value = 1.5
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    # density: noise shaped into wisps, fading with height and radius
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.52
    ramp.color_ramp.elements[1].position = 0.75
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    fade = nt.nodes.new("ShaderNodeMapRange")
    fade.inputs["From Min"].default_value = -height / 2
    fade.inputs["From Max"].default_value = height / 2
    fade.inputs["To Min"].default_value = 1.0
    fade.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], fade.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(ramp.outputs["Color"], mul.inputs[0])
    nt.links.new(fade.outputs["Result"], mul.inputs[1])
    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"
    mul2.inputs[1].default_value = 60.0
    nt.links.new(mul.outputs[0], mul2.inputs[0])
    nt.links.new(mul2.outputs[0], vol.inputs["Density"])
    vol.inputs["Color"].default_value = (0.95, 0.95, 0.95, 1)
    vol.inputs["Anisotropy"].default_value = 0.4
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    C.assign(o, m)
    # rise: animate mapping location and 4D w
    for f in (f0, f1):
        t = (f - f0) / 24.0
        mp.inputs["Location"].default_value = (0, 0, -0.09 * t)
        mp.inputs["Location"].keyframe_insert("default_value", frame=f)
        nz.inputs["W"].default_value = 0.35 * t
        nz.inputs["W"].keyframe_insert("default_value", frame=f)
    for fc in C.fcurves(nt.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    return o


def bun_plate(name, loc, mt):
    root = C.empty(name, loc)
    plate = C.lathe(name + "_plate", [(0, 0.0), (0.07, 0.0), (0.085, 0.006), (0.095, 0.014), (0.092, 0.016),
                                      (0.082, 0.009), (0.0, 0.004)], mt["ceramic"], steps=96)
    plate.parent = root
    for i, (dx, dy, rz) in enumerate(((-0.018, 0.01, 0.3), (0.022, -0.012, 2.0))):
        b = C.sphere(name + f"_bun{i}", 0.038, (dx, dy, 0.024), mt["bun"], seg=40, scale=(1.0, 0.92, 0.5))
        b.rotation_euler = (0, 0, rz)
        b.parent = root
        bt = C.box(name + f"_butter{i}", (0.026, 0.018, 0.006), (dx + 0.004, dy, 0.043), mt["butter"], bevel=0.002)
        bt.rotation_euler = (0.1, 0.05, rz)
        bt.parent = root
    return root


def ceiling_fan(name, loc, mt, f0=1, f1=400, rpm=55):
    root = C.empty(name, loc)
    C.cyl(name + "_rod", 0.012, 0.55, (0, 0, 0.27), mt["brass"]).parent = root
    hub = C.lathe(name + "_hub", [(0, -0.05), (0.09, -0.04), (0.1, 0.0), (0.06, 0.04), (0.0, 0.045)], mt["brass"])
    hub.parent = root
    rot = C.empty(name + "_rot", (0, 0, 0), parent=root)
    for i in range(3):
        a = i * math.tau / 3
        arm = C.box(name + f"_arm{i}", (0.16, 0.025, 0.006), (0.15 * math.cos(a), 0.15 * math.sin(a), -0.02), mt["brass"])
        arm.rotation_euler = (0, 0, a)
        arm.parent = rot
        bl = C.box(name + f"_blade{i}", (0.62, 0.13, 0.008), (0.52 * math.cos(a), 0.52 * math.sin(a), -0.025),
                   mt["fanwood"], bevel=0.003)
        bl.rotation_euler = (math.radians(9), 0, a)
        bl.parent = rot
    omega = rpm / 60 * math.tau / 24
    C.key(rot, "rotation_euler", f0, (0, 0, 0), "LINEAR")
    C.key(rot, "rotation_euler", f1, (0, 0, omega * (f1 - f0)), "LINEAR")
    return root


def jar(name, loc, mt, h=0.26, r=0.09, fill="#C9893F"):
    root = C.empty(name, loc)
    g = C.lathe(name + "_g", [(0, 0), (r, 0), (r + 0.004, 0.01), (r + 0.004, h * 0.8), (r * 0.7, h * 0.9), (r * 0.62, h),
                              (r * 0.58, h), (r * 0.58, h * 0.92), (r * 0.66, h * 0.88), (r - 0.004, h * 0.78),
                              (r - 0.004, 0.012), (0, 0.006)], mt["glass"], steps=64)
    g.parent = root
    lid = C.cyl(name + "_lid", r * 0.66, 0.025, (0, 0, h + 0.012), mt["steel"], verts=48, bevel=0.004)
    lid.parent = root
    # contents: stacked biscuits
    bm = C.mat("cf_biscuit_" + fill, fill, rough=0.7, bump=0.4, bump_scale=200)
    rnd = random.Random(hash(name) & 0xFFFF)
    for i in range(26):
        z = 0.02 + (i // 4) * 0.022
        if z > h * 0.68:
            break
        a = rnd.random() * math.tau
        rr = rnd.random() * (r - 0.045)
        b = C.cyl(name + f"_b{i}", 0.032, 0.012, (rr * math.cos(a), rr * math.sin(a), z), bm, verts=24)
        b.rotation_euler = (rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 0)
        b.parent = root
    return root


# ------------------------------------------------------------------ room
def room(mt, sun_strength=4.0, sun_color="#FFC98A", sun_rot=(78, 0, 112), window_glow=1.0):
    objs = {}
    fl = C.plane("cf_floorplane", 12, 12, (-1.5, 1.0, 0), mt["floor"])
    objs["floor"] = fl
    C.plane("cf_ceilingplane", 12, 12, (-1.5, 1.0, 3.6), mt["ceiling"], rot=(math.pi, 0, 0))
    # back wall (y=5) and left wall (x=-4.5), panelled to 1.3 m, plaster above
    for nm, loc, rot, w in (("back", (-1.45, 5.0, 0), (math.pi / 2, 0, 0), 6.1),
                            ("left", (-4.5, 1.0, 0), (math.pi / 2, 0, math.pi / 2), 8.0),
                            ("front", (-1.45, -3.0, 0), (math.pi / 2, 0, math.pi), 6.1)):
        p = C.plane(f"cf_{nm}_plaster", w, 2.3, (loc[0], loc[1], 2.45), mt["plaster"], rot=rot)
        pn = C.plane(f"cf_{nm}_panel", w, 1.3, (loc[0], loc[1], 0.65), mt["teak"], rot=rot)
        n = Vector((0, -1, 0)) if nm == "back" else Vector((1, 0, 0)) if nm == "left" else Vector((0, 1, 0))
        pn.location += n * 0.02
        rail = C.box(f"cf_{nm}_rail", (w if nm != "left" else 0.05, 0.05 if nm != "left" else w, 0.06),
                     (loc[0] + n.x * 0.04, loc[1] + n.y * 0.04, 1.32), mt["teak"], bevel=0.008)
        if nm == "left":
            rail.dimensions = (0.05, w, 0.06)
        # skirting
        sk = C.box(f"cf_{nm}_skirt", (w if nm != "left" else 0.03, 0.03 if nm != "left" else w, 0.12),
                   (loc[0] + n.x * 0.035, loc[1] + n.y * 0.035, 0.06), mt["teak"], bevel=0.004)
    # window wall (x = WIN_X): plaster with three tall arched-look windows
    wall_m = mt["plaster_hi"]
    for y0, y1 in ((-3.0, -2.3), (-1.3, -0.95), (0.95, 1.3), (2.3, 2.65), (3.65, 5.0)):
        C.box("cf_winwall", (0.25, y1 - y0, 3.6), (WIN_X + 0.125, (y0 + y1) / 2, 1.8), wall_m)
    for yc in (-1.8, 0.0, 3.15):
        hw = 0.5 if yc != 0.0 else 0.95
        C.box("cf_sill", (0.32, hw * 2 + 0.1, 0.06), (WIN_X + 0.06, yc, 0.86), mt["teak"], bevel=0.01)
        C.box("cf_winlow", (0.25, hw * 2, 0.86), (WIN_X + 0.125, yc, 0.43), wall_m)
        C.box("cf_winhigh", (0.25, hw * 2, 0.5), (WIN_X + 0.125, yc, 3.35), wall_m)
        # mullions + transom
        for k in range(-2, 3):
            yy = yc + k * hw / 2
            C.box("cf_mull", (0.06, 0.04, 2.24), (WIN_X + 0.1, yy, 1.98), mt["teak"], bevel=0.006)
        for zz in (0.92, 2.35, 3.08):
            C.box("cf_tran", (0.06, hw * 2, 0.045), (WIN_X + 0.1, yc, zz), mt["teak"], bevel=0.006)
        C.plane("cf_pane", hw * 2, 2.2, (WIN_X + 0.13, yc, 1.98), mt["winglass"], rot=(math.pi / 2, 0, math.pi / 2))
    # street outside: facade across the road, catching the sun
    brick = C.tex_mat("cf_brick", "textures/pbr/brick_diffuse.jpg", rough_map="textures/pbr/brick_roughness.jpg",
                      bump_map="textures/pbr/brick_bump.jpg", scale=(0.5, 0.5, 0.5), tint="#E8C9A8", coords="Object")
    C.box("cf_facade", (0.3, 20, 12), (11.0, 1.0, 5.0), brick)
    C.plane("cf_street", 12, 20, (6.0, 1.0, -0.05), C.mat("cf_road", "#5A544C", rough=0.85, bump=0.2, bump_scale=30))
    s = C.sun("cf_sun", sun_rot, sun_strength, sun_color, angle=0.6)
    objs["sun"] = s
    return objs


def counter(mt, x0=-3.6, y=4.55):
    root = C.empty("cf_counter", (x0, y, 0))
    C.box("cf_counter_body", (2.6, 0.62, 0.98), (1.3, 0, 0.49), mt["teak"], bevel=0.01).parent = root
    C.box("cf_counter_top", (2.68, 0.7, 0.04), (1.3, 0, 1.0), mt["marble"], bevel=0.006).parent = root
    for i, fill in enumerate(("#C9893F", "#E0B56A", "#9A5A2A", "#D9A055", "#C07840", "#EAC27A")):
        jr = jar(f"cf_jar{i}", (0.25 + i * 0.42, -0.08, 1.02), mt, fill=fill)
        jr.parent = root
    # mirror with a teak frame above the counter
    C.box("cf_mirror_frame", (2.2, 0.04, 1.1), (1.3, 0.28, 2.05), mt["teak"], bevel=0.01).parent = root
    mr = C.plane("cf_mirror", 2.06, 0.96, (1.3, 0.255, 2.05), mt["mirror"], rot=(math.pi / 2, 0, math.pi))
    mr.parent = root
    return root


def menu_board(mt, path, loc=(-4.47, 2.2, 2.0)):
    fr = C.box("cf_menu_frame", (0.04, 1.06, 0.76), loc, mt["teak"], bevel=0.008)
    bm = C.tex_mat("cf_menu", path, rough=0.85)
    p = C.plane("cf_menu", 0.98, 0.68, (loc[0] + 0.025, loc[1], loc[2]), bm, rot=(math.pi / 2, 0, math.pi / 2))
    return p


def wall_mirror(mt, loc, w=1.1, h=0.8, rot_z=math.pi / 2):
    C.box("cf_wm_frame", (w + 0.1, 0.04, h + 0.1), loc, mt["teak"], bevel=0.01).rotation_euler = (0, 0, rot_z)
    p = C.plane("cf_wm", w, h, loc, mt["mirror"], rot=(math.pi / 2, 0, rot_z + math.pi))
    p.location += Vector((math.cos(rot_z - math.pi / 2), math.sin(rot_z - math.pi / 2), 0)) * -0.025
    return p


def clock(mt, loc, rot_z=math.pi / 2, face="textures/clock_face.png"):
    root = C.empty("cf_clock", loc)
    rim = C.cyl("cf_clock_rim", 0.2, 0.05, (0, 0, 0), mt["teak"], verts=64, bevel=0.01)
    rim.rotation_euler = (math.pi / 2, 0, 0)
    rim.parent = root
    fm = C.tex_mat("cf_clockface", face, rough=0.3, coat=0.8)
    f = C.cyl("cf_clock_face", 0.175, 0.002, (0, -0.026, 0), fm, verts=64)
    f.rotation_euler = (math.pi / 2, 0, 0)
    f.parent = root
    # planar UV for face
    me = f.data
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (v.x / 0.35 + 0.5, v.y / 0.35 + 0.5)
    root.rotation_euler = (0, 0, rot_z)
    return root


def pendant(loc, cord=1.0, strength=25.0):
    root, objs = C.import_glb("../../../khronosgroup/gltf-sample-assets/Models/AnisotropyBarnLamp/glTF-Binary/AnisotropyBarnLamp.glb",
                              loc=loc, scale=1.6, name="cf_pendant")
    C.cyl("cf_cord", 0.004, cord, (loc[0], loc[1], loc[2] + cord / 2 + 0.25), C.mat("cf_cordm", "#111111", rough=0.6))
    b = C.point("cf_bulb", (loc[0], loc[1], loc[2] + 0.05), strength, "#FFB866", radius=0.03)
    return root


def plant(loc, scale=1.0, which="DiffuseTransmissionPlant"):
    root, _ = C.import_glb(f"../../../khronosgroup/gltf-sample-assets/Models/{which}/glTF-Binary/{which}.glb",
                           loc=loc, scale=scale, name="cf_plant")
    return root


def set_dressing(mt, f1=400):
    tables = {}
    tables["hero"] = marble_table("cf_table0", (0, 0, 0), mt)
    for i, (x, y) in enumerate(((-2.3, 1.7), (-2.4, -1.3), (-0.4, 3.0), (0.6, -2.2))):
        tables[i] = marble_table(f"cf_table{i + 1}", (x, y, 0), mt)
        bentwood_chair(f"cf_bgchair{i}a", (x - 0.55, y + 0.05, 0), math.radians(5), mt)
        bentwood_chair(f"cf_bgchair{i}b", (x + 0.52, y - 0.05, 0), math.radians(185), mt)
    ceiling_fan("cf_fan", (0.3, 0.9, 3.0), mt, 1, f1)
    ceiling_fan("cf_fan2", (-2.4, 0.2, 3.0), mt, 1, f1, rpm=48)
    counter(mt)
    return tables
