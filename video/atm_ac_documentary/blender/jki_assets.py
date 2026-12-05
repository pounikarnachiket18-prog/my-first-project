"""JUST KNOW IT - "Why is there an AC in an ATM room?"
Shared procedural assets: bright ATM room, graphite ATM, graphite split AC
and airflow ribbons (the character lives in jki_character.py). Every scene file imports this module so
the ATM, AC and character stay identical across the whole documentary.

Blender 5.x (bpy). Run a scene with:  python scene1.py
"""
import bpy, math
from mathutils import Vector

ORANGE = (0.947, 0.162, 0.019)   # #F97316 linear
RED    = (0.863, 0.052, 0.052)   # #EF4444 linear
YELLOW = (0.955, 0.604, 0.010)   # #FACC15 linear
GRAPH  = (0.0080, 0.0098, 0.0170)  # #171923 linear
CYAN   = (0.10, 0.62, 1.0)

# ---------------------------------------------------------------- basics
def reset(fps=30, frames=150, res=(1920, 1080)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = 48
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 6
    s.cycles.diffuse_bounces = 3
    s.cycles.glossy_bounces = 3
    s.cycles.transparent_max_bounces = 8
    s.render.resolution_x, s.render.resolution_y = res
    s.render.fps = fps
    s.frame_start, s.frame_end = 1, frames
    # Khronos PBR Neutral keeps brand colours bright and saturated
    s.view_settings.view_transform = 'Khronos PBR Neutral'
    s.view_settings.exposure = 0.0
    s.render.film_transparent = False
    w = bpy.data.worlds.new('World'); s.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.85, 0.92, 1.0, 1)
    bg.inputs[1].default_value = 0.12
    return s


def mat(name, color, metal=0.0, rough=0.5, emit=0.0, emit_col=None,
        coat=0.0, aniso=0.0, alpha=1.0, transmission=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough
    p.inputs['Coat Weight'].default_value = coat
    p.inputs['Anisotropic'].default_value = aniso
    p.inputs['Alpha'].default_value = alpha
    p.inputs['Transmission Weight'].default_value = transmission
    if emit:
        p.inputs['Emission Color'].default_value = (*(emit_col or color), 1)
        p.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*color, 1)
    return m


def brushed(name, color, rough=0.28, scale=(1, 260, 1)):
    """Brushed aluminium: anisotropic metal with streak noise in roughness."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = mat(name, color, metal=1.0, rough=rough, aniso=0.6)
    nt = m.node_tree; p = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 8
    nz.inputs['Detail'].default_value = 6
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs[3].default_value = rough * 0.6; mr.inputs[4].default_value = rough * 1.4
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], mr.inputs[0])
    nt.links.new(mr.outputs[0], p.inputs['Roughness'])
    return m


def link(o, coll):
    for c in o.users_collection:
        c.objects.unlink(o)
    coll.objects.link(o)


def box(name, size, loc, material, bevel=0.01, segs=3, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bevel; b.segments = segs
        b.limit_method = 'ANGLE'
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    if parent:
        o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def cyl(name, r, depth, loc, material, rot=(0, 0, 0), verts=48, parent=None, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    o.data.materials.append(material)
    if bevel:
        b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    bpy.ops.object.shade_smooth()
    if parent:
        o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def text(name, body, loc, size, material, rot=(math.radians(90), 0, 0), align='CENTER',
         parent=None, extrude=0.0, bold=False):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    o.data.body = body; o.data.size = size; o.data.extrude = extrude
    o.data.align_x = align; o.data.align_y = 'CENTER'
    if bold:
        o.data.space_character = 1.08
    o.data.materials.append(material)
    if parent:
        o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o


# ---------------------------------------------------------------- room
def build_room():
    """Bright, modern Indian ATM kiosk: 4.2 m wide, 3.6 m deep, 3 m high.
    Back wall at y=+1.8, floor z=0. Glass door in the left wall."""
    W, D, H = 4.2, 3.6, 3.0
    wall = mat('Wall warm white', (0.80, 0.78, 0.74), rough=0.75)
    wall_lo = mat('Wall wainscot sky', (0.30, 0.55, 0.85), rough=0.45, coat=0.3)
    floor = mat('Floor polished terrazzo', (0.72, 0.70, 0.66), rough=0.18, coat=0.6)
    # terrazzo speckle
    nt = floor.node_tree; p = nt.nodes['Principled BSDF']
    vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 90
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.45, 0.43, 0.40, 1)
    ramp.color_ramp.elements[1].position = 0.12
    ramp.color_ramp.elements[1].color = (0.78, 0.76, 0.72, 1)
    nt.links.new(vor.outputs['Distance'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], p.inputs['Base Color'])
    ceil = mat('Ceiling white', (0.85, 0.85, 0.85), rough=0.8)
    stripe_o = mat('Brand stripe orange', ORANGE, rough=0.35, coat=0.5)
    stripe_y = mat('Brand stripe yellow', YELLOW, rough=0.35, coat=0.5)
    alu = brushed('Trim aluminium', (0.85, 0.86, 0.88), rough=0.22)

    box('Floor', (W, D, 0.04), (0, 0, -0.02), floor, bevel=0)
    box('Ceiling', (W, D, 0.04), (0, 0, H + 0.02), ceil, bevel=0)
    box('Back wall', (W, 0.1, H), (0, D / 2 + 0.05, H / 2), wall, bevel=0)
    box('Right wall', (0.1, D, H), (W / 2 + 0.05, 0, H / 2), wall, bevel=0)
    # left wall with door opening (door: y -0.2..1.0 , height 2.3)
    box('Left wall A', (0.1, 1.6, H), (-W / 2 - 0.05, -1.0, H / 2), wall, bevel=0)
    box('Left wall B', (0.1, 0.8, H), (-W / 2 - 0.05, 1.4, H / 2), wall, bevel=0)
    box('Left wall head', (0.1, 1.2, 0.7), (-W / 2 - 0.05, 0.4, 2.65), wall, bevel=0)
    # wainscot + brand stripes on back and right walls
    box('Wainscot back', (W, 0.02, 1.0), (0, D / 2 - 0.005, 0.5), wall_lo, bevel=0)
    box('Wainscot right', (0.02, D, 1.0), (W / 2 - 0.005, 0, 0.5), wall_lo, bevel=0)
    box('Stripe back O', (W, 0.025, 0.07), (0, D / 2 - 0.01, 1.08), stripe_o, bevel=0.004)
    box('Stripe back Y', (W, 0.025, 0.025), (0, D / 2 - 0.01, 1.15), stripe_y, bevel=0.003)
    box('Stripe right O', (0.025, D, 0.07), (W / 2 - 0.01, 0, 1.08), stripe_o, bevel=0.004)
    box('Stripe right Y', (0.025, D, 0.025), (W / 2 - 0.01, 0, 1.15), stripe_y, bevel=0.003)
    box('Skirting', (W, 0.03, 0.08), (0, D / 2 - 0.02, 0.04), alu, bevel=0.004)
    # glass door + aluminium frame
    glass = mat('Door glass', (0.75, 0.92, 1.0), rough=0.04, alpha=0.18, coat=1.0)
    box('Door glass', (0.02, 1.16, 2.26), (-W / 2 - 0.05, 0.4, 1.15), glass, bevel=0)
    for y in (-0.2, 1.0):
        box('Door frame', (0.06, 0.05, 2.3), (-W / 2 - 0.05, y, 1.15), alu, bevel=0.005)
    box('Door frame top', (0.06, 1.25, 0.05), (-W / 2 - 0.05, 0.4, 2.3), alu, bevel=0.005)
    box('Door handle', (0.04, 0.03, 0.5), (-W / 2 + 0.0, 0.85, 1.05), alu, bevel=0.01)
    # sunny exterior seen through the door
    sky = mat('Exterior daylight', (1.0, 0.93, 0.78), emit=2.0)
    box('Exterior card', (0.02, 8.0, 5.0), (-W / 2 - 2.5, 0.4, 2.0), sky, bevel=0)
    box('Exterior pavement', (2.6, 8.0, 0.04), (-W / 2 - 1.25, 0.4, -0.03),
        mat('Pavement sunlit', (0.75, 0.70, 0.62), rough=0.7, emit=0.6, emit_col=(1.0, 0.9, 0.75)), bevel=0)

    # ceiling LED panels (real emitters + visible panels)
    led = mat('LED panel', (1, 1, 1), emit=4.0, emit_col=(1.0, 0.97, 0.92))
    for x in (-1.0, 1.0):
        for y in (-0.6, 0.9):
            box('LED panel', (0.6, 0.6, 0.02), (x, y, H - 0.01), led, bevel=0.003)
            bpy.ops.object.light_add(type='AREA', location=(x, y, H - 0.06))
            L = bpy.context.object; L.data.shape = 'SQUARE'; L.data.size = 0.6
            L.data.energy = 70; L.data.color = (1.0, 0.96, 0.9)
    # daylight spilling through the door
    bpy.ops.object.light_add(type='AREA', location=(-W / 2 - 0.4, 0.4, 1.4),
                             rotation=(0, math.radians(-90), 0))
    L = bpy.context.object; L.data.size = 1.6; L.data.energy = 220; L.data.color = (1.0, 0.88, 0.7)

    # wall sign "JUST KNOW IT 24x7"
    sign_bg = mat('Sign graphite', GRAPH, metal=0.4, rough=0.3, coat=1.0)
    box('Wall sign', (1.1, 0.04, 0.26), (-1.35, D / 2 - 0.03, 2.35), sign_bg, bevel=0.01)
    t_o = mat('Sign orange glow', ORANGE, emit=4.0)
    t_w = mat('Sign white glow', (1, 1, 1), emit=3.0)
    text('Sign JKI', 'JUST KNOW IT', (-1.35, D / 2 - 0.06, 2.38), 0.11, t_w, extrude=0.004)
    text('Sign 24x7', '24 x 7  ATM', (-1.35, D / 2 - 0.06, 2.27), 0.065, t_o, extrude=0.003)
    # potted plant for scale & warmth
    pot = mat('Planter terracotta', (0.55, 0.16, 0.06), rough=0.6)
    leaf = mat('Leaf green', (0.05, 0.35, 0.06), rough=0.45)
    cyl('Planter', 0.17, 0.45, (1.75, 1.45, 0.225), pot, bevel=0.01)
    import random; random.seed(4)
    for i in range(11):
        a = i / 11 * math.tau
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, location=(1.75 + math.cos(a) * 0.1, 1.45 + math.sin(a) * 0.1, 0.62 + random.random() * 0.35))
        o = bpy.context.object; o.scale = (0.45, 1.0, 0.18); o.rotation_euler = (random.random(), 0.4, a)
        o.data.materials.append(leaf); bpy.ops.object.shade_smooth()
    # dustbin
    cyl('Dustbin', 0.14, 0.42, (-1.75, 1.5, 0.21), brushed('Bin steel', (0.7, 0.7, 0.72)), bevel=0.01)


# ---------------------------------------------------------------- ATM
ATM_LOC = (0.35, 1.38, 0.0)

def build_atm(loc=ATM_LOC):
    """Graphite + brushed aluminium free-standing ATM, ~0.78 x 0.72 x 1.72 m.
    Returns root empty. Front faces -Y. Named parts are used by later scenes
    (front panel opens, side panel opens, screen states)."""
    root = empty('ATM', loc)
    gr = mat('ATM graphite metallic', (0.035, 0.038, 0.048), metal=0.85, rough=0.32, coat=0.6)
    gr_dark = mat('ATM graphite satin', (0.02, 0.022, 0.028), metal=0.6, rough=0.45)
    alu = brushed('ATM brushed aluminium', (0.80, 0.81, 0.83), rough=0.24)
    chrome = mat('ATM chrome', (0.95, 0.95, 0.96), metal=1.0, rough=0.06)
    black_gl = mat('ATM black glass', (0.005, 0.005, 0.007), rough=0.04, coat=1.0)
    rub = mat('ATM rubber', (0.01, 0.01, 0.012), rough=0.8)
    def P(x, y, z):
        return (loc[0] + x, loc[1] + y, loc[2] + z)
    # plinth + safe body (lower) + head unit (upper)
    box('ATM plinth', (0.80, 0.74, 0.06), P(0, 0, 0.03), rub, 0.008, parent=root)
    box('ATM safe body', (0.78, 0.72, 0.86), P(0, 0, 0.49), gr, 0.012, parent=root)
    box('ATM side panel R', (0.012, 0.70, 1.62), P(0.395, 0, 0.88), alu, 0.004, parent=root)
    box('ATM side panel L', (0.012, 0.70, 1.62), P(-0.395, 0, 0.88), alu, 0.004, parent=root)
    box('ATM head body', (0.78, 0.60, 0.82), P(0, 0.06, 1.33), gr, 0.012, parent=root)
    box('ATM top cap', (0.80, 0.70, 0.05), P(0, 0.02, 1.765), alu, 0.01, parent=root)
    # header with backlit logo strip
    box('ATM header', (0.74, 0.06, 0.14), P(0, -0.27, 1.66), black_gl, 0.01, parent=root)
    logo_w = mat('ATM logo white', (1, 1, 1), emit=4.0)
    logo_o = mat('ATM logo orange', ORANGE, emit=5.0)
    text('ATM logo', 'JUST KNOW IT', P(0.03, -0.305, 1.672), 0.045, logo_w, parent=root, extrude=0.002)
    # little brand mark: three bars in brand colours
    for i, c in enumerate((ORANGE, RED, YELLOW)):
        box('ATM logo bar', (0.012, 0.006, 0.05 - i * 0.008), P(-0.24 + i * 0.018, -0.304, 1.668), mat(f'ATM logo bar {i}', c, emit=5.0), 0.002, parent=root)
    text('ATM sub', 'BANKING  •  24x7', P(0.03, -0.305, 1.622), 0.018, logo_o, parent=root)
    # front fascia (aluminium), slightly proud; this is what opens in Scene 3
    front = empty('ATM front door', P(-0.37, -0.30, 0.9), parent=root)
    front.location = (-0.37, -0.30, 0.9)
    def F(name, size, xyz, m, bev=0.006):
        o = box(name, size, P(*xyz), m, bev)
        o.parent = front; o.matrix_parent_inverse = front.matrix_world.inverted()
        return o
    # recessed screen bezel with privacy hood
    F('ATM fascia upper', (0.74, 0.03, 0.58), (0, -0.30, 1.28), alu)
    F('ATM hood top', (0.56, 0.16, 0.02), (0, -0.39, 1.53), gr_dark, 0.006)
    F('ATM hood L', (0.02, 0.16, 0.36), (-0.27, -0.39, 1.36), gr_dark, 0.006)
    F('ATM hood R', (0.02, 0.16, 0.36), (0.27, -0.39, 1.36), gr_dark, 0.006)
    F('ATM bezel', (0.50, 0.012, 0.33), (0, -0.317, 1.35), black_gl, 0.008)
    # screen (emissive, swapped per scene)
    scr = mat('ATM screen', (0.02, 0.12, 0.35), emit=2.2, emit_col=(0.05, 0.30, 0.95), rough=0.05)
    F('ATM screen', (0.42, 0.004, 0.26), (0, -0.324, 1.355), scr, 0.002)
    sw = mat('Screen text white', (1, 1, 1), emit=6.0)
    so = mat('Screen text orange', ORANGE, emit=7.0)
    sy = mat('Screen text yellow', YELLOW, emit=6.0)
    t1 = text('Screen title', 'Welcome', P(0, -0.3275, 1.43), 0.042, sw); t1.parent = front; t1.matrix_parent_inverse = front.matrix_world.inverted()
    t2 = text('Screen sub', 'Please insert your card', P(0, -0.3275, 1.385), 0.020, sw); t2.parent = front; t2.matrix_parent_inverse = front.matrix_world.inverted()
    btn = mat('Screen button', ORANGE, emit=3.5)
    for i, lbl in enumerate(('हिन्दी', 'English')):
        F(f'Screen btn {i}', (0.14, 0.003, 0.035), (-0.09 + i * 0.18, -0.3265, 1.30), btn, 0.004)
    t3 = text('Screen lang', 'HINDI          ENGLISH', P(0, -0.329, 1.30), 0.014, sw); t3.parent = front; t3.matrix_parent_inverse = front.matrix_world.inverted()
    # side function keys
    for s in (-1, 1):
        for k in range(4):
            F('ATM fkey', (0.03, 0.02, 0.022), (s * 0.235, -0.32, 1.27 + k * 0.045), chrome, 0.004)
    # shelf / keypad deck (sloped)
    F('ATM deck', (0.74, 0.22, 0.04), (0, -0.40, 1.06), gr_dark, 0.01)
    kp = empty('ATM keypad', P(-0.07, -0.42, 1.085), parent=None)
    kp.parent = front; kp.matrix_parent_inverse = front.matrix_world.inverted()
    key = mat('Keypad steel key', (0.78, 0.79, 0.8), metal=1.0, rough=0.18)
    kred = mat('Key red', RED, rough=0.3, coat=0.6)
    kyel = mat('Key yellow', YELLOW, rough=0.3, coat=0.6)
    kgrn = mat('Key green', (0.03, 0.45, 0.08), rough=0.3, coat=0.6)
    box('Keypad base', (0.20, 0.15, 0.012), P(-0.07, -0.42, 1.082), gr_dark, 0.004, parent=kp)
    for r in range(4):
        for c in range(3):
            box('Key', (0.042, 0.026, 0.012), P(-0.13 + c * 0.05, -0.47 + r * 0.032, 1.094), key, 0.004, parent=kp)
    for r, m_ in enumerate((kred, kyel, kgrn)):
        box('Key fn', (0.042, 0.026, 0.012), P(0.0 + 0.012, -0.47 + r * 0.032, 1.094), m_, 0.004, parent=kp)
    # card reader with green LED throat
    F('Card reader', (0.12, 0.06, 0.09), (0.21, -0.43, 1.13), chrome, 0.012)
    F('Card slot', (0.08, 0.02, 0.008), (0.21, -0.461, 1.14), black_gl, 0.002)
    F('Card LED', (0.09, 0.012, 0.006), (0.21, -0.461, 1.125), mat('Card LED green', (0.1, 1.0, 0.25), emit=8.0), 0.002)
    # receipt slot
    F('Receipt slot', (0.1, 0.02, 0.012), (0.21, -0.31, 1.0), black_gl, 0.002)
    # lower fascia + cash dispenser
    F('ATM fascia lower', (0.74, 0.03, 0.30), (0, -0.375, 0.84), alu)
    F('Cash bezel', (0.34, 0.04, 0.08), (0, -0.39, 0.86), gr_dark, 0.012)
    F('Cash shutter', (0.28, 0.01, 0.024), (0, -0.412, 0.86), black_gl, 0.003)
    F('Cash LED', (0.30, 0.008, 0.005), (0, -0.412, 0.835), mat('Cash LED amber', YELLOW, emit=6.0), 0.002)
    # safe door on lower body
    F('Safe door', (0.72, 0.02, 0.66), (0, -0.37, 0.4), gr, 0.01)
    F('Safe handle', (0.04, 0.04, 0.2), (0.27, -0.39, 0.42), chrome, 0.01)
    F('Safe accent', (0.72, 0.006, 0.01), (0, -0.383, 0.72), mat('ATM accent orange', ORANGE, emit=2.5), 0.001)
    # security camera dome + mirror
    F('Cam housing', (0.06, 0.02, 0.03), (0, -0.33, 1.585), black_gl, 0.006)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.012, location=P(0, -0.34, 1.585))
    o = bpy.context.object; o.data.materials.append(black_gl); bpy.ops.object.shade_smooth()
    o.parent = front; o.matrix_parent_inverse = front.matrix_world.inverted()
    # vent slots on sides (seen in orbit)
    vent = mat('Vent dark', (0.01, 0.01, 0.01), rough=0.6)
    for side in (-1, 1):
        for k in range(8):
            box('ATM vent', (0.004, 0.36, 0.012), P(side * 0.402, 0.05, 1.20 + k * 0.03), vent, 0.002, parent=root)
    return root


# ---------------------------------------------------------------- AC
AC_LOC = (0.35, 1.67, 2.48)

def build_ac(loc=AC_LOC):
    """Original split AC: graphite top shell, satin silver front, aluminium
    louver, cyan LED read-out. ~1.02 x 0.24 x 0.31 m. Returns (root, louver)."""
    root = empty('AC', loc)
    shell = mat('AC graphite shell', (0.03, 0.033, 0.042), metal=0.5, rough=0.3, coat=0.8)
    face = mat('AC satin silver', (0.72, 0.73, 0.75), metal=0.9, rough=0.22, coat=0.6)
    alu = brushed('AC brushed alu', (0.85, 0.86, 0.88), rough=0.2, scale=(260, 1, 1))
    dark = mat('AC outlet dark', (0.01, 0.01, 0.012), rough=0.7)
    def P(x, y, z):
        return (loc[0] + x, loc[1] + y, loc[2] + z)
    box('AC body', (1.02, 0.22, 0.30), P(0, 0, 0), shell, 0.04, 5, parent=root)
    box('AC front panel', (0.98, 0.02, 0.20), P(0, -0.115, 0.035), face, 0.012, 3, parent=root)
    box('AC accent line', (0.96, 0.006, 0.006), P(0, -0.126, -0.07), mat('AC accent orange', ORANGE, emit=3.0), 0.002, parent=root)
    box('AC outlet', (0.90, 0.12, 0.045), P(0, -0.05, -0.135), dark, 0.01, parent=root)
    # louver pivots at the outlet front edge
    louver = empty('AC louver', P(0, -0.105, -0.13), parent=None)
    louver.parent = root; louver.matrix_parent_inverse = root.matrix_world.inverted()
    box('AC louver blade', (0.88, 0.09, 0.008), P(0, -0.06, -0.135), alu, 0.003, parent=louver)
    # vertical vanes inside outlet
    for i in range(14):
        box('AC vane', (0.004, 0.08, 0.035), P(-0.40 + i * 0.0615, -0.04, -0.13), alu, 0.001, parent=root)
    # LED read-out
    disp = mat('AC display glass', (0.005, 0.005, 0.008), rough=0.05, coat=1)
    box('AC display', (0.11, 0.004, 0.04), P(0.36, -0.127, 0.02), disp, 0.004, parent=root)
    ledc = mat('AC LED cyan', CYAN, emit=10.0)
    t = text('AC temp', '22°', P(0.36, -0.1305, 0.02), 0.03, ledc, parent=root)
    box('AC power LED', (0.008, 0.004, 0.008), P(0.43, -0.13, 0.02), mat('AC power LED', (0.2, 1.0, 0.3), emit=12.0), 0.002, parent=root)
    text('AC brand', 'JUST KNOW IT  •  COOL', P(-0.33, -0.1265, 0.09), 0.016, mat('AC brand text', (0.08, 0.08, 0.09), metal=0.5, rough=0.3), parent=root)
    # copper pipe cover running to the side
    box('AC pipe cover', (0.06, 0.06, 0.5), P(0.6, 0.06, -0.35), mat('Pipe cover white', (0.8, 0.8, 0.8), rough=0.5), 0.01, parent=root)
    return root, louver


# ---------------------------------------------------------------- airflow
def build_airflow(src=AC_LOC, n=13, spread=0.7, reach=2.3, drop=1.25, start=1, period=60, name='Air'):
    """Cool-air ribbons leaving the AC outlet, falling toward the ATM and
    floor. Each ribbon is a bevelled curve whose emissive, alpha-masked
    gradient slides along it (keyframed mapping offset) to read as flow."""
    import random; random.seed(11)
    coll = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(coll)
    m = bpy.data.materials.new(name + ' ribbon')
    m.use_nodes = True
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        pass
    nt = m.node_tree; nt.nodes.clear()
    sx, sy, sz = src[0], src[1] - 0.14, src[2] - 0.16
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    mix = nt.nodes.new('ShaderNodeMixShader')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.25, 0.75, 1.0, 1); em.inputs[1].default_value = 4.0
    # distance from the outlet = how far along the stream this point is
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    dist = nt.nodes.new('ShaderNodeVectorMath'); dist.operation = 'DISTANCE'
    dist.inputs[1].default_value = (sx, sy, sz)
    nt.links.new(geo.outputs['Position'], dist.inputs[0])
    # travelling pulses: fract(d * 2.5 - t)
    t = nt.nodes.new('ShaderNodeValue'); t.name = 'flow'
    mulk = nt.nodes.new('ShaderNodeMath'); mulk.operation = 'MULTIPLY'; mulk.inputs[1].default_value = 2.5
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'
    nt.links.new(dist.outputs['Value'], mulk.inputs[0]); nt.links.new(mulk.outputs[0], sub.inputs[0])
    nt.links.new(t.outputs[0], sub.inputs[1]); nt.links.new(sub.outputs[0], fr.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.15, 0.15, 0.15, 1)
    ramp.color_ramp.elements[1].position = 0.35; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    e = ramp.color_ramp.elements.new(0.7); e.color = (0.15, 0.15, 0.15, 1)
    nt.links.new(fr.outputs[0], ramp.inputs[0])
    # fade out with distance: strong at the AC, gone by ~2 m
    fade = nt.nodes.new('ShaderNodeMapRange'); fade.inputs[1].default_value = 0.0; fade.inputs[2].default_value = 2.6
    fade.inputs[3].default_value = 0.75; fade.inputs[4].default_value = 0.0
    nt.links.new(dist.outputs['Value'], fade.inputs[0])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    gm = nt.nodes.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; gm.name = 'gain'; gm.inputs[1].default_value = 1.0
    nt.links.new(ramp.outputs[0], mul.inputs[0]); nt.links.new(fade.outputs[0], mul.inputs[1])
    nt.links.new(mul.outputs[0], gm.inputs[0])
    nt.links.new(gm.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    t.outputs[0].default_value = 0.0
    t.outputs[0].keyframe_insert('default_value', frame=start)
    t.outputs[0].default_value = 3.0
    t.outputs[0].keyframe_insert('default_value', frame=start + period * 3)
    for fc in _fcurves(nt):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
        fc.modifiers.new('CYCLES')
    for i in range(n):
        u = (i / (n - 1) - 0.5)
        x0 = sx + u * 0.82
        cu = bpy.data.curves.new(f'{name}{i}', 'CURVE'); cu.dimensions = '3D'
        cu.bevel_depth = 0.010 + random.random() * 0.006; cu.bevel_resolution = 2
        cu.extrude = 0.0
        sp = cu.splines.new('BEZIER'); sp.bezier_points.add(3)
        r = reach * (0.8 + random.random() * 0.4)
        dr = drop * (0.75 + random.random() * 0.4)
        w = (random.random() - 0.5) * 0.12
        pts = [(x0, sy, sz),
               (x0 + u * spread * 0.3 + w, sy - r * 0.35, sz - dr * 0.10),
               (x0 + u * spread * 0.8 - w, sy - r * 0.70, sz - dr * 0.38),
               (x0 + u * spread * 1.2 + w, sy - r * 1.0, sz - dr)]
        for bp, co in zip(sp.bezier_points, pts):
            bp.co = co; bp.handle_left_type = bp.handle_right_type = 'AUTO'
        ob = bpy.data.objects.new(f'{name}{i}', cu); coll.objects.link(ob)
        cu.materials.append(m)
        # per-ribbon phase so they don't pulse in sync
        ob.location.z += 0  # placeholder for clarity
    return coll, m


def _fcurves(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, 'fcurves') and len(getattr(act, 'fcurves', [])):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, 'layers', []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


def ease_all(obj_or_id, interp='BEZIER', easing='AUTO'):
    for fc in _fcurves(obj_or_id):
        for kp in fc.keyframe_points:
            kp.interpolation = interp; kp.easing = easing


def camera(name='Cam', lens=35, fstop=2.8, focus=None):
    bpy.ops.object.camera_add()
    c = bpy.context.object; c.name = name
    c.data.lens = lens; c.data.sensor_width = 36
    c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop
    if focus:
        c.data.dof.focus_object = focus
    bpy.context.scene.camera = c
    return c


def aim(cam, target):
    t = cam.constraints.new('TRACK_TO'); t.target = target
    t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
    return t
