"""Shared asset library for the ATM security-ink documentary.

Every phase imports this module so the bank facade, currency, purple ink,
lighting, colour management and render settings stay identical between phases.
"""
import math
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "textures")

# ---- project-wide palette -------------------------------------------------
PURPLE_INK = (0.235, 0.012, 0.56, 1.0)       # linear of sRGB (132, 28, 196)
BANK_BLUE = (0.028, 0.105, 0.36, 1.0)        # fascia blue
STONE_BAND = (0.36, 0.20, 0.11, 1.0)
GLASS_TEAL = (0.42, 0.68, 0.70, 1.0)
PAVEMENT = (0.42, 0.27, 0.15, 1.0)
CROSS_RED = (0.85, 0.08, 0.10, 1.0)
MUSTARD = (0.80, 0.55, 0.05, 1.0)            # ATM body (phases 1-4)
CHARCOAL = (0.035, 0.037, 0.04, 1.0)         # ATM trim / cash box

NOTE_W, NOTE_H = 0.42, 0.185                  # Rs 500 aspect 150:66, scaled for the stylised shot


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def render_settings(scene, frames, res=(1080, 1920), samples=64):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.frame_start, scene.frame_end = frames
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.render.film_transparent = False


def img_tex(name):
    path = os.path.join(TEX, name)
    img = bpy.data.images.get(name) or bpy.data.images.load(path)
    return img


def mat_principled(name, color, rough=0.6, metal=0.0, emission=None, estrength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emission:
        b.inputs["Emission Color"].default_value = emission
        b.inputs["Emission Strength"].default_value = estrength
    return m


def mat_image(name, image_name, rough=0.55, scale=(1, 1), emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img_tex(image_name)
    t.extension = "REPEAT"
    if scale != (1, 1):
        uv = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale[0], scale[1], 1)
        nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emission:
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emission
    return m


def box(name, size, loc, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 3
    o.data.materials.append(mat)
    return o


def plane(name, w, h, loc, rot, mat):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat)
    return o


# ---- Indian bank facade ----------------------------------------------------
def bank_facade(wall_y=6.0):
    """Brick facade facing -Y at y=wall_y with blue fascia, window, lamp, pavement."""
    brick = mat_image("Brick", "brick_wall.png", rough=0.85, scale=(3.0, 3.0))
    plane("Wall", 14, 9, (0, wall_y, 4.5 - 0.0), (math.radians(90), 0, 0), brick)
    band = mat_principled("StoneBand", STONE_BAND, rough=0.8)
    for z in (1.33, 2.37, 3.10):
        box("Band", (14, 0.04, 0.08), (0, wall_y - 0.02, z), band)
    blue = mat_principled("BankBlue", BANK_BLUE, rough=0.35)
    box("Fascia", (14, 0.25, 1.3), (0, wall_y - 0.13, 3.92), blue, bevel=0.02)
    trim = mat_principled("FasciaTrim", (0.75, 0.75, 0.78, 1), rough=0.3, metal=0.6)
    box("FasciaTrim", (14, 0.27, 0.05), (0, wall_y - 0.14, 3.29), trim)
    # sign lettering (the reference's existing sign, kept partly out of frame)
    bpy.ops.object.text_add(location=(0.13, wall_y - 0.27, 3.52), rotation=(math.radians(90), 0, 0))
    t = bpy.context.object
    t.name = "SignText"
    t.data.body = "BANK"
    t.data.size = 0.52
    t.data.extrude = 0.02
    t.data.align_x = "LEFT"
    t.data.materials.append(mat_principled("SignWhite", (0.9, 0.9, 0.9, 1), rough=0.3,
                                           emission=(1, 1, 1, 1), estrength=0.4))
    # window (left)
    frame_m = mat_principled("WinFrame", (0.06, 0.07, 0.08, 1), rough=0.4, metal=0.5)
    box("WinFrame", (0.86, 0.10, 2.58), (-0.98, wall_y - 0.03, 1.87), frame_m)
    glass = mat_principled("Glass", GLASS_TEAL, rough=0.08, emission=GLASS_TEAL, estrength=0.18)
    box("WinGlass", (0.74, 0.08, 2.46), (-0.98, wall_y - 0.07, 1.87), glass)
    dark = mat_principled("GlassReflect", (0.05, 0.08, 0.09, 1), rough=0.2)
    box("WinReflect", (0.74, 0.085, 1.30), (-0.98, wall_y - 0.075, 1.25), dark)
    box("WinMullion", (0.74, 0.10, 0.06), (-0.98, wall_y - 0.08, 2.56), frame_m)
    # wall lamp
    lamp_m = mat_principled("LampGlass", (1, 0.95, 0.85, 1), rough=0.3,
                            emission=(1, 0.93, 0.8, 1), estrength=0.9)
    box("LampBack", (0.16, 0.05, 0.32), (-0.32, wall_y - 0.03, 2.62), frame_m)
    box("Lamp", (0.11, 0.09, 0.26), (-0.32, wall_y - 0.09, 2.62), lamp_m, bevel=0.03)
    # small blue plate at right edge
    box("SidePlate", (0.30, 0.05, 0.34), (1.36, wall_y - 0.03, 1.72), blue, bevel=0.01)
    # pavement
    pave = mat_principled("Pavement", PAVEMENT, rough=0.9)
    plane("Pavement", 14, 14, (0, wall_y - 7, 0), (0, 0, 0), pave)


def daylight(world_strength=0.75):
    w = bpy.data.worlds.new("Sky")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.55, 0.70, 0.95, 1)
    bg.inputs["Strength"].default_value = world_strength
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 10),
                             rotation=(math.radians(52), math.radians(-18), math.radians(-25)))
    sun = bpy.context.object
    sun.data.energy = 2.6
    sun.data.angle = math.radians(6)
    sun.data.color = (1.0, 0.95, 0.88)
    bpy.ops.object.light_add(type="AREA", location=(0, -1.5, 2.6), rotation=(math.radians(80), 0, 0))
    fill = bpy.context.object
    fill.data.energy = 70
    fill.data.size = 3.0


# ---- currency --------------------------------------------------------------
def note(name, face_tex, loc, rot=(0, 0, 0), wave=0.012, scale=1.0, segments=48):
    """A currency note as a subdivided, gently waved plane with paper thickness.
    Built standing up, facing -Y (towards the camera)."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=segments, y_subdivisions=12,
                                    size=1, location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    me = o.data
    for v in me.vertices:
        x, y = v.co.x, v.co.y
        v.co.x = x * NOTE_W * scale
        v.co.y = y * NOTE_H * scale
        v.co.z = wave * scale * (math.sin((x + 0.5) * math.pi * 2.0 + 0.4) + 0.25 * math.sin((y + 0.5) * math.pi)) + 0.25 * wave * scale * math.cos((x + 0.5) * math.pi * 2.0) * (y + 0.5)
    o.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.transform_apply(rotation=True)
    o.location = loc
    o.rotation_euler = rot
    m = bpy.data.materials.get("Mat_" + face_tex) or mat_image("Mat_" + face_tex, face_tex, rough=0.7)
    me.materials.append(m)
    sol = o.modifiers.new("paper", "SOLIDIFY")
    sol.thickness = 0.0025 * scale
    sub = o.modifiers.new("smooth", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 1
    bpy.ops.object.shade_smooth()
    return o


def red_cross(name, size, parent=None, offset=(0, -0.02, 0)):
    """Flat graphic red X with white rim, facing -Y."""
    red = bpy.data.materials.get("CrossRed") or mat_principled(
        "CrossRed", CROSS_RED, rough=0.4, emission=(0.92, 0.13, 0.16, 1), estrength=0.45)
    white = bpy.data.materials.get("CrossWhite") or mat_principled(
        "CrossWhite", (1, 1, 1, 1), rough=0.4, emission=(1, 1, 1, 1), estrength=0.5)
    bpy.ops.object.empty_add(location=(0, 0, 0))
    root = bpy.context.object
    root.name = name
    bar_l, bar_w = size, size * 0.21
    for i, ang in enumerate((45, -45)):
        for mat, pad, dy in ((white, size * 0.07, 0.0), (red, 0.0, -0.004)):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, dy, 0))
            b = bpy.context.object
            b.name = f"{name}_{i}_{mat.name}"
            b.scale = (bar_l + pad, 0.004, bar_w + pad)
            bpy.ops.object.transform_apply(scale=True)
            bev = b.modifiers.new("round", "BEVEL")
            bev.width = (bar_w + pad) * 0.45
            bev.segments = 6
            bev.affect = "EDGES"
            b.rotation_euler = (0, math.radians(ang), 0)
            b.data.materials.append(mat)
            b.parent = root
            if mat is red:
                b.location.y = -0.004 - 0.002 * i
            else:
                b.location.y = 0.0 - 0.001 * i
    if parent:
        root.parent = parent
        root.location = offset
    return root


def camera(loc, rot, lens=45.6, focus_obj=None, fstop=1.0):
    bpy.ops.object.camera_add(location=loc, rotation=rot)
    cam = bpy.context.object
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height = 36.0
    cam.data.sensor_width = 20.25
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    cam.data.dof.aperture_blades = 7
    if focus_obj:
        cam.data.dof.focus_object = focus_obj
    bpy.context.scene.camera = cam
    return cam


def key(obj, path, frame, value, interp="BEZIER"):
    setattr(obj, path, value) if not isinstance(value, tuple) else setattr(obj, path, value)
    obj.keyframe_insert(data_path=path, frame=frame)
    if obj.animation_data and obj.animation_data.action:
        act = obj.animation_data.action
        curves = getattr(act, "fcurves", None)
        if curves is None:
            return
        for fc in curves:
            if fc.data_path == path:
                for kp in fc.keyframe_points:
                    if kp.co.x == frame:
                        kp.interpolation = interp
