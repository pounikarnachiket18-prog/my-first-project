"""Render settings, world, lights (night / dawn / interior)."""
import math

import bpy

from . import core as C


def render_settings(samples=4, res=(1920, 1080), pct=100):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = samples
    try:
        sc.eevee.use_shadows = True
        sc.eevee.shadow_ray_count = 1
        sc.eevee.shadow_step_count = 4
        sc.eevee.use_raytracing = False
        sc.eevee.fast_gi_method = "GLOBAL_ILLUMINATION"
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = pct
    sc.render.film_transparent = False
    sc.render.filter_size = 1.2
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    sc.view_settings.exposure = 0.35
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.compression = 15
    sc.render.use_overwrite = False
    sc.render.use_placeholder = True
    try:
        sc.eevee.light_threshold = 0.05  # tighter light influence radius = fewer lights shaded per pixel
    except Exception:
        pass
    return sc


def world(kind="night", strength=1.0):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("World")
    sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree
    bg = nt.nodes.get("Background")
    tex = nt.nodes.new("ShaderNodeTexEnvironment")
    tex.image = C.image("sky_night.png" if kind == "night" else "sky_dawn.png")
    nt.links.new(tex.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    return w


def sun(name, rot_deg, energy, color, shadow=True, angle=0.6):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = energy
    ld.color = C.srgb(color)[:3]
    ld.angle = math.radians(angle)
    ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld)
    ob.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    C.link(ob)
    return ob


def point(name, loc, energy, color="ffb35a", radius=0.2, shadow=False):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy = energy
    ld.color = C.srgb(color)[:3]
    ld.shadow_soft_size = radius
    ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    C.link(ob)
    return ob


def spot(name, loc, target, energy, color="ffffff", size_deg=45, blend=0.4, radius=0.1, shadow=True):
    ld = bpy.data.lights.new(name, "SPOT")
    ld.energy = energy
    ld.color = C.srgb(color)[:3]
    ld.spot_size = math.radians(size_deg)
    ld.spot_blend = blend
    ld.shadow_soft_size = radius
    ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = C.look_at_rot(loc, target)
    C.link(ob)
    return ob


def area(name, loc, target, energy, size=4.0, color="ffffff", shadow=False):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.size = size
    ld.color = C.srgb(color)[:3]
    ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = C.look_at_rot(loc, target)
    C.link(ob)
    return ob


def night_rig(moon_energy=1.7, world_strength=1.6):
    world("night", world_strength)
    sun("Moon", (52, 0, 150), moon_energy, "9fb4ff", shadow=True, angle=0.8)
    sun("Bounce", (180 - 60, 0, -20), 0.35, "7b88c0", shadow=False)


def dawn_rig():
    world("dawn", 1.2)
    sun("DawnSun", (78, 0, 60), 1.6, "ffd2a8", shadow=True, angle=4)
    sun("DawnSky", (30, 0, -120), 0.5, "a8bfff", shadow=False)


def compositor(glare=True, haze=None, haze_amt=0.55, haze_start=140.0, haze_depth=2600.0):
    """Bloom-like glow for lamps, torches and beacons; optional distance haze (atmospheric depth) from the
    mist pass: haze = hex colour of the air (night blue-grey, dawn warm)."""
    sc = bpy.context.scene
    if haze and sc.world:
        sc.view_layers[0].use_pass_mist = True
        ms = sc.world.mist_settings
        ms.start, ms.depth, ms.falloff = haze_start, haze_depth, "LINEAR"
    try:
        sc.render.use_compositing = True
        tree = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
        sc.compositing_node_group = tree
        nt = tree
        rl = nt.nodes.new("CompositorNodeRLayers")
        out = nt.nodes.new("NodeGroupOutput")
        nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        if glare:
            g = nt.nodes.new("CompositorNodeGlare")
            try:
                g.inputs["Type"].default_value = "Bloom"
                g.inputs["Threshold"].default_value = 1.0
                g.inputs["Strength"].default_value = 0.5
                g.inputs["Size"].default_value = 0.5
            except Exception:
                g.glare_type = "BLOOM"
            nt.links.new(rl.outputs["Image"], g.inputs["Image"])
            img = g.outputs["Image"]
        else:
            img = rl.outputs["Image"]
        if haze and "Mist" in rl.outputs:
            mul = nt.nodes.new("ShaderNodeMath")
            mul.operation = "MULTIPLY"
            mul.inputs[1].default_value = haze_amt
            nt.links.new(rl.outputs["Mist"], mul.inputs[0])
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.inputs[7].default_value = C.srgb(haze)
            nt.links.new(mul.outputs[0], mix.inputs[0])
            nt.links.new(img, mix.inputs[6])
            img = mix.outputs[2]
        nt.links.new(img, out.inputs[0])
        return True
    except Exception as e:  # older API
        print("compositor setup failed:", e)
        return False
