"""Reusable lighting system: DAY / SUNSET / NIGHT / SUNRISE (+ blends between them).

Geometry never changes between states. Only sky, sun, haze, the LightState
emission scalars (windows, street lamps, vehicle lights, floodlights) and the
practical lights near the camera change.
"""
import math
import bpy
from mathutils import Vector, Euler
from .materials import set_light_state

STATES = {
    #           sun_elev sun_az  sun_col             sun_E  zenith               horizon             sky_E  haze    win   lamps veh   night  exposure
    "DAY":     (27.0,   200.0, (1.0, 0.8, 0.58),   6.0,   (0.16, 0.36, 0.85), (0.8, 0.86, 0.94),  0.62,   0.00055, 0.0, 0.0,  0.03, 0.0,  0.0),
    "SUNSET":  (5.0,    250.0, (1.0, 0.48, 0.2),   4.0,   (0.10, 0.16, 0.42), (1.0, 0.5, 0.25),   0.9,   0.0009,  0.45, 0.6, 0.7,  0.35, 0.15),
    "NIGHT":   (38.0,   140.0, (0.42, 0.55, 1.0),  0.7,   (0.008, 0.016, 0.055), (0.06, 0.1, 0.22),   1.3, 0.0012, 1.0, 1.0,  1.0,  1.0,  0.3),
    "SUNRISE": (6.0,    110.0, (1.0, 0.6, 0.34),   3.4,   (0.14, 0.24, 0.55), (1.0, 0.68, 0.45),  0.9,   0.0010,  0.3, 0.35, 0.5,  0.3,  0.1),
}
KEYS = ("sun_elev", "sun_az", "sun_col", "sun_E", "zenith", "horizon", "sky_E", "haze", "win", "lamps", "veh", "night", "exposure")


def _lerp(a, b, t):
    if isinstance(a, tuple):
        return tuple(x + (y - x) * t for x, y in zip(a, b))
    return a + (b - a) * t


def state_values(a, b=None, t=0.0):
    va = dict(zip(KEYS, STATES[a]))
    if not b:
        return va
    vb = dict(zip(KEYS, STATES[b]))
    return {k: _lerp(va[k], vb[k], t) for k in KEYS}


def setup_render(scene, w=720, h=1280, samples=24, motion_blur=True):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.render.film_transparent = False
    scene.render.use_motion_blur = motion_blur
    if hasattr(scene.render, "motion_blur_shutter"):
        scene.render.motion_blur_shutter = 0.5
    ee = scene.eevee
    ee.taa_render_samples = samples
    for attr, val in (("use_raytracing", True), ("use_shadows", True), ("shadow_ray_count", 2), ("shadow_step_count", 6),
                      ("volumetric_start", 1.0), ("volumetric_end", 1800.0), ("volumetric_tile_size", "8"),
                      ("volumetric_samples", 48), ("use_volumetric_shadows", True), ("fast_gi_resolution", "4"),
                      ("use_fast_gi", True), ("fast_gi_distance", 30.0), ("horizon_quality", 0.5)):
        if hasattr(ee, attr):
            try:
                setattr(ee, attr, val)
            except Exception:
                pass
    if hasattr(ee, "ray_tracing_method"):
        ee.ray_tracing_method = "SCREEN"
    vs = scene.view_settings
    vs.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "AgX - Base Contrast", "None"):
        try:
            vs.look = look
            break
        except TypeError:
            continue
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"


def _world():
    w = bpy.data.worlds.get("SkyWorld") or bpy.data.worlds.new("SkyWorld")
    w.use_nodes = True
    nt = w.node_tree
    if "SkyRamp" in nt.nodes:
        return w
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.02
    mr.inputs["From Max"].default_value = 0.55
    nt.links.new(sep.outputs[2], mr.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.name = "SkyRamp"
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[1].position = 1.0
    nt.links.new(mr.outputs[0], ramp.inputs[0])
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.name = "SkyBG"
    nt.links.new(ramp.outputs[0], bg.inputs[0])
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    vol = nt.nodes.new("ShaderNodeVolumeScatter")
    vol.name = "Haze"
    vol.inputs["Anisotropy"].default_value = 0.55
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    return w


def _sun():
    sun = bpy.data.objects.get("Sun")
    if sun is None:
        ld = bpy.data.lights.new("Sun", "SUN")
        sun = bpy.data.objects.new("Sun", ld)
        bpy.context.scene.collection.objects.link(sun)
    sun.data.angle = math.radians(1.2)
    return sun


def apply_state(scene, a, b=None, t=0.0, haze=False):
    """Apply a lighting state (or a blend a->b at t in [0,1])."""
    v = state_values(a, b, t)
    w = _world()
    scene.world = w
    nt = w.node_tree
    r = nt.nodes["SkyRamp"].color_ramp
    r.elements[0].color = (*v["horizon"], 1)
    r.elements[1].color = (*v["zenith"], 1)
    nt.nodes["SkyBG"].inputs["Strength"].default_value = v["sky_E"]
    hz = nt.nodes["Haze"]
    hz.inputs["Density"].default_value = v["haze"] if haze else 0.0
    hz.inputs["Color"].default_value = (*_lerp(v["horizon"], (1, 1, 1), 0.4), 1)
    sun = _sun()
    sun.data.color = v["sun_col"]
    sun.data.energy = v["sun_E"]
    sun.rotation_euler = Euler((math.radians(90 - v["sun_elev"]), 0, math.radians(v["sun_az"])), "XYZ")
    set_light_state(Night=v["night"], Windows=v["win"], Lamps=v["lamps"], Vehicle=v["veh"])
    scene.view_settings.exposure = v["exposure"]
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and "base_energy" in ob:
            ob.data.energy = ob["base_energy"] * v[ob.get("channel", "night")]
    grade_state(scene, a, b, t)
    return v


def practical(name, kind, loc, energy, color, channel="night", radius=0.3, rot=None, spot_deg=60.0, shadow=False):
    """A real light whose energy follows a light-state channel (night/lamps/veh)."""
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    if hasattr(ld, "use_shadow"):
        ld.use_shadow = shadow
    if kind == "SPOT":
        ld.spot_size = math.radians(spot_deg)
        ld.spot_blend = 0.6
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    if rot:
        ob.rotation_euler = rot
    ob["base_energy"] = energy
    ob["channel"] = channel
    coll = bpy.data.collections.get("Practicals") or bpy.data.collections.new("Practicals")
    if coll.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(coll)
    coll.objects.link(ob)
    return ob


def aim(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def street_lights_near(center, radius=160.0, max_n=40):
    """Real point lights at the lamp heads closest to ``center`` (others glow only)."""
    from .city import LAMP_POSITIONS
    c = Vector(center)
    near = sorted(LAMP_POSITIONS, key=lambda p: (Vector(p[:2]) - c.xy).length)[:max_n]
    out = []
    for i, (x, y, z, rz) in enumerate(near):
        if (Vector((x, y)) - c.xy).length > radius:
            break
        hx = x + 1.7 * math.cos(rz)
        hy = y + 1.7 * math.sin(rz)
        out.append(practical(f"LampLight_{i}", "POINT", (hx, hy, z + 8.4), 2500.0, (1.0, 0.62, 0.3), "lamps", 0.4))
    return out


def floodlight(name, loc, target, energy=60000.0, spot=55.0, color=(1.0, 0.8, 0.52), shadow=True):
    ob = practical(name, "SPOT", loc, energy, color, "night", 0.6, spot_deg=spot, shadow=shadow)
    aim(ob, target)
    return ob


def camera(name="Cam", lens=28.0, sensor=36.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = sensor
    cd.sensor_fit = "VERTICAL"
    cd.clip_start = 0.5
    cd.clip_end = 6000
    ob = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.scene.camera = ob
    return ob


def look(cam, eye, target, roll=0.0):
    cam.location = eye
    d = Vector(target) - Vector(eye)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if roll:
        cam.rotation_euler.rotate_axis("Z", math.radians(roll))


def _set_input(node, names, value):
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return True
        if hasattr(node, n.lower().replace(" ", "_")):
            try:
                setattr(node, n.lower().replace(" ", "_"), value)
                return True
            except Exception:
                pass
    return False


def setup_compositor(scene, mist_start=80.0, mist_depth=1500.0):
    """Aerial-perspective haze from the mist pass + bloom (glare) for lights.

    Values are updated per state by ``grade_state``.
    """
    scene.view_layers[0].use_pass_mist = True
    ms = scene.world.mist_settings
    ms.start, ms.depth, ms.falloff = mist_start, mist_depth, "QUADRATIC"
    tree = bpy.data.node_groups.get("Grade")
    if tree:
        scene.compositing_node_group = tree
        return tree
    tree = bpy.data.node_groups.new("Grade", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = tree.nodes.new("CompositorNodeRLayers")
    out = tree.nodes.new("NodeGroupOutput")
    mul = tree.nodes.new("ShaderNodeMath")
    mul.name = "HazeAmt"
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.6
    tree.links.new(rl.outputs["Mist"], mul.inputs[0])
    mix = tree.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.name = "Haze"
    tree.links.new(mul.outputs[0], mix.inputs["Factor"])
    tree.links.new(rl.outputs["Image"], mix.inputs["A"])
    mix.inputs["B"].default_value = (0.75, 0.82, 0.92, 1)
    gl = tree.nodes.new("CompositorNodeGlare")
    gl.name = "Bloom"
    for attr, val in (("glare_type", "BLOOM"), ("quality", "MEDIUM")):
        try:
            setattr(gl, attr, val)
        except Exception:
            pass
    if "Type" in gl.inputs:
        try:
            gl.inputs["Type"].default_value = "Bloom"
        except Exception:
            pass
    _set_input(gl, ["Threshold"], 1.0)
    _set_input(gl, ["Strength"], 0.6)
    _set_input(gl, ["Size"], 0.6)
    tree.links.new(mix.outputs["Result"], gl.inputs["Image"])
    tree.links.new(gl.outputs["Image"], out.inputs["Image"])
    scene.compositing_node_group = tree
    return tree


GRADE = {
    # haze amount, haze colour, bloom threshold, bloom strength
    "DAY": (0.32, (0.86, 0.84, 0.8), 1.2, 0.3),
    "SUNSET": (0.36, (0.9, 0.62, 0.45), 0.9, 0.5),
    "NIGHT": (0.5, (0.05, 0.08, 0.17), 0.7, 0.9),
    "SUNRISE": (0.42, (0.92, 0.72, 0.56), 0.9, 0.45),
}


def grade_state(scene, a, b=None, t=0.0):
    tree = setup_compositor(scene)
    ga = GRADE[a]
    g = ga if not b else tuple(_lerp(x, y, t) for x, y in zip(ga, GRADE[b]))
    tree.nodes["HazeAmt"].inputs[1].default_value = g[0]
    tree.nodes["Haze"].inputs["B"].default_value = (*g[1], 1)
    _set_input(tree.nodes["Bloom"], ["Threshold"], g[2])
    _set_input(tree.nodes["Bloom"], ["Strength"], g[3])
