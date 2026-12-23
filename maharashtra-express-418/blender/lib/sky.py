"""Lighting / atmosphere presets for the film's four grades.

night   : cool blue-grey moonlit pre-dawn (4:12 AM), warm practicals carry the frame
blue    : blue hour just before sunrise
monsoon : grey overcast rain / fog (flashback)
gold    : golden sunrise over the Sahyadris (finale)
"""
import math

import bpy

from . import core


def _world(color_top, color_horizon, strength=1.0):
    w = bpy.context.scene.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.5
    ramp.color_ramp.elements[0].color = (*color_horizon, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (*color_top, 1)
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    return nt


def _sky_texture(elev, rot, strength, air=1.0, dust=1.0, ozone=1.0):
    w = bpy.context.scene.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(elev)
    sky.sun_rotation = math.radians(rot)
    for attr, v in (("air_density", air), ("aerosol_density", dust), ("dust_density", dust), ("ozone_density", ozone)):
        if hasattr(sky, attr):
            setattr(sky, attr, v)
    nt.links.new(sky.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    return nt


def sun(name, energy, rot_deg, elev_deg, color=(1, 1, 1), angle=1.0):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = energy
    ld.color = color
    ld.angle = math.radians(angle)
    ob = bpy.data.objects.new(name, ld)
    core.link(ob)
    ob.rotation_euler = (math.radians(90 - elev_deg), 0, math.radians(rot_deg + 90))
    return ob


def fog_volume(density=0.01, color=(0.6, 0.65, 0.75), size=(600, 600, 60), loc=(0, 0, 20), anisotropy=0.6, falloff_height=None,
               feather=False):
    """Homogeneous (or height-falloff) volumetric mist box: gives real headlight beams."""
    m, n = core.new_mat("fog_volume")
    if n:
        nt = m.node_tree
        nt.nodes.remove(core.bsdf_of(m))
        pv = n.add("ShaderNodeVolumePrincipled")
        pv.inputs["Color"].default_value = (*color, 1)
        pv.inputs["Anisotropy"].default_value = anisotropy
        if falloff_height:
            tc = n.add("ShaderNodeTexCoord")
            sep = n.add("ShaderNodeSeparateXYZ")
            n.link(tc.outputs["Object"], sep.inputs[0])
            # object coords of the default cube run -1..1 → map to density falloff
            mr = n.add("ShaderNodeMapRange", in_From_Min=-1.0, in_From_Max=falloff_height, in_To_Min=density, in_To_Max=density * 0.08)
            n.link(sep.outputs["Z"], mr.inputs["Value"])
            noise = n.add("ShaderNodeTexNoise", in_Scale=1.6, in_Detail=3.0)
            n.link(tc.outputs["Object"], noise.inputs["Vector"])
            mul = n.add("ShaderNodeMath", operation="MULTIPLY")
            n.link(mr.outputs[0], mul.inputs[0])
            nm = n.add("ShaderNodeMapRange", in_From_Min=0.3, in_From_Max=0.7, in_To_Min=0.35, in_To_Max=1.4)
            n.link(noise.outputs["Fac"], nm.inputs["Value"])
            n.link(nm.outputs[0], mul.inputs[1])
            dens = mul.outputs[0]
            if feather:   # thin out towards the side walls so the box never shows as a hard line in the distance
                ax = n.add("ShaderNodeMath", operation="ABSOLUTE")
                ay = n.add("ShaderNodeMath", operation="ABSOLUTE")
                n.link(sep.outputs["X"], ax.inputs[0])
                n.link(sep.outputs["Y"], ay.inputs[0])
                mx = n.add("ShaderNodeMath", operation="MAXIMUM")
                n.link(ax.outputs[0], mx.inputs[0])
                n.link(ay.outputs[0], mx.inputs[1])
                ed = n.add("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP", in_From_Min=0.35, in_From_Max=1.0,
                           in_To_Min=1.0, in_To_Max=0.0)
                n.link(mx.outputs[0], ed.inputs["Value"])
                m2 = n.add("ShaderNodeMath", operation="MULTIPLY")
                n.link(dens, m2.inputs[0])
                n.link(ed.outputs[0], m2.inputs[1])
                dens = m2.outputs[0]
            n.link(dens, pv.inputs["Density"])
        else:
            pv.inputs["Density"].default_value = density
        n.link(pv.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    ob = core.prim("cube", "fog", loc=loc, scale=(size[0] / 2, size[1] / 2, size[2] / 2), mat=m)
    ob.visible_shadow = False
    sc = bpy.context.scene
    ob.hide_viewport = False
    sc.cycles.volume_bounces = 0
    sc.cycles.volume_step_rate = 4.0
    sc.cycles.volume_max_steps = 256
    return ob


def night(moon_energy=0.9, sky=0.07, moon_az=45, moon_elev=30):
    _world((0.012, 0.022, 0.050), (0.045, 0.060, 0.090), strength=sky / 0.02)
    return sun("moon", moon_energy, moon_az, moon_elev, color=(0.62, 0.72, 1.0), angle=0.6)


def blue_hour():
    _world((0.03, 0.06, 0.14), (0.20, 0.17, 0.20), strength=1.0)
    return sun("skyfill", 0.25, 60, 4, color=(0.7, 0.75, 1.0), angle=8)


def monsoon():
    _world((0.30, 0.33, 0.36), (0.42, 0.44, 0.45), strength=0.55)
    return sun("overcast", 0.6, 120, 50, color=(0.85, 0.9, 1.0), angle=40)


def gold(elev=9.0, azimuth=20.0, sun_energy=3.2):
    """Golden sunrise. azimuth: direction (deg from +X, CCW) where the sun sits.
    Sky = warm horizon / blue zenith gradient + a soft glow toward the sun; one sun lamp."""
    w = bpy.context.scene.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.70, 0.40, 0.18, 1)
    ramp.color_ramp.elements[1].position = 0.45
    ramp.color_ramp.elements[1].color = (0.08, 0.15, 0.32, 1)
    mid = ramp.color_ramp.elements.new(0.12)
    mid.color = (0.45, 0.36, 0.32, 1)
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    # glow toward the sun: dot(view dir, sun dir)
    sd = (math.cos(math.radians(elev)) * math.cos(math.radians(azimuth)), math.cos(math.radians(elev)) * math.sin(math.radians(azimuth)), math.sin(math.radians(elev)))
    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = sd
    nt.links.new(tc.outputs["Generated"], dot.inputs[0])
    # Generated coords for world = view direction
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 24.0
    cl = nt.nodes.new("ShaderNodeMath")
    cl.operation = "MAXIMUM"
    cl.inputs[1].default_value = 0.0
    nt.links.new(dot.outputs["Value"], cl.inputs[0])
    nt.links.new(cl.outputs[0], pw.inputs[0])
    glow = nt.nodes.new("ShaderNodeMix")
    glow.data_type = "RGBA"
    glow.blend_type = "ADD"
    nt.links.new(pw.outputs[0], glow.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], glow.inputs["A"])
    glow.inputs["B"].default_value = (2.4, 1.3, 0.55, 1)
    nt.links.new(glow.outputs["Result"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.55
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    return sun("sun", sun_energy, azimuth, elev, color=(1.0, 0.68, 0.40), angle=1.0)
