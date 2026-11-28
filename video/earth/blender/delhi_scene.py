"""Shot helpers for the New Delhi sequence (90 s reel): sets, traffic, joggers, dust walls, heat and frost looks."""
import math, random
import bpy
from mathutils import Vector
from common import reset, new_mat, set_mat, iter_fcurves, space_world, sky_world, sun_light, gradient_world
import india
import character as C
import delhi as DL
from city import fog_all

FULL = (1080, 1920)
V_DELHI = 408.0   # m/s: 1,674 km/h x cos(28.6 deg) ~= 1,470 km/h


def setup(samples=4, blur=False):
    sc = reset(res=FULL, samples=samples, motion_blur=blur)
    sc.cycles.transparent_max_bounces = 64
    return sc


def gate_set(rng, x_min=-900, x_max=-20, far=True, lamps=True, trees=True):
    # one continuous city lawn under everything (no edge of the world east of the Gate)
    bpy.ops.mesh.primitive_plane_add(size=8000, location=(0, 0, -0.12))
    g = bpy.context.active_object; g.name = "DelhiGround"; set_mat(g, DL.dmats()["grass"])
    DL.india_gate()
    DL.canopy()
    kp = DL.kartavya_path(x_min=x_min, x_max=x_max, rng=rng, lamps=lamps, trees=trees)
    if far:
        DL.rashtrapati_far()
    # avenue trees around the hexagon so close shots near the gate have foliage
    ring = []
    if trees:
        for k in range(26):
            a = 2 * math.pi * k / 26 + 0.06
            if abs(math.cos(a)) > 0.93:      # keep the axis of the avenue open
                continue
            ring.append(DL.tree(f"HexTree{k}", (math.cos(a) * 150, math.sin(a) * 150, 0), rng, h=rng.uniform(9, 12)))
    kp["ring_trees"] = ring
    return kp


# ---------------------------------------------------------------- traffic & people
def vehicle(kind, name, loc, heading, rng):
    if kind == "auto":
        return india.auto_rickshaw(name, loc, heading)
    if kind == "bus":
        return india.best_bus(name, loc, heading)          # red low-floor city bus
    if kind == "scooter":
        return india.scooter(name, loc, rng.randint(0, 3), heading)
    return india.hatchback(name, loc, rng.choice(["white", "silver", "black", "white"]), heading)


def road_traffic(rng, y, x_min, x_max, spacing=(12, 20), heading=0.0, kinds=("car", "car", "auto", "auto", "bus", "scooter")):
    out, x, k = [], x_min, 0
    while x < x_max:
        out.append(vehicle(rng.choice(kinds), f"DV{int(y)}_{k}", (x, y + rng.uniform(-1.6, 1.6), 0.05), heading, rng))
        x += rng.uniform(*spacing); k += 1
    return out


def ring_traffic(rng, r=126.5, a0=0.0, a1=2 * math.pi, step=0.11, kinds=("car", "car", "auto", "auto", "bus", "scooter")):
    """Vehicles on the C-Hexagon around India Gate, driving anticlockwise (Indian traffic keeps left)."""
    out, a, k = [], a0, 0
    while a < a1:
        if abs(math.sin(a)) < 0.16 and math.cos(a) < 0:      # keep the avenue axis (view of the Gate) clear
            a += step; continue
        rr = r + rng.uniform(-3, 3)
        out.append(vehicle(rng.choice(kinds), f"HV{k}", (math.cos(a) * rr, math.sin(a) * rr, 0.05), a + math.pi / 2, rng))
        a += step * rng.uniform(0.8, 1.4); k += 1
    return out


def drive_x(vehicles, frames, speed=10.0 / 30):
    for v in vehicles:
        x0 = v.location.x
        d = 1.0 if math.cos(v.rotation_euler.z) > 0 else -1.0
        for f in (frames[0], frames[-1]):
            v.location.x = x0 + d * speed * f
            v.keyframe_insert("location", frame=f)
        for fc in iter_fcurves(v.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def drive_ring(vehicles, frames, speed=9.0 / 30):
    for v in vehicles:
        p = v.location.copy(); r = math.hypot(p.x, p.y); a0 = math.atan2(p.y, p.x)
        for f in frames[::3] + [frames[-1]]:
            a = a0 + speed * f / r
            v.location = (math.cos(a) * r, math.sin(a) * r, p.z)
            v.rotation_euler = (0, 0, a + math.pi / 2)
            v.keyframe_insert("location", frame=f); v.keyframe_insert("rotation_euler", frame=f)


OUTFITS = ["white_kurta", "saffron", "maroon", "green", "sky", "khaki"]


def joggers(rng, n, x_min, x_max, y_band=(-11, 11)):
    ps = []
    for i in range(n):
        d = rng.choice([1, -1])
        p = C.Person(rng.choice(OUTFITS), rng.choice(["wheat", "brown", "dusky"]), rng.random() < 0.4,
                     loc=(rng.uniform(x_min, x_max), rng.uniform(*y_band), 0.08), heading=d * math.pi / 2)
        p.jog_dir = d
        ps.append(p)
    return ps


def animate_joggers(ps, frames, speed=2.6 / 30):
    for i, p in enumerate(ps):
        x0, y0, z0 = p.root.location
        for f in frames:
            if f % 2 == 0 or f == frames[-1]:
                p.key(f, C.run(f * 0.42 + i * 1.7), loc=(x0 + p.jog_dir * speed * f, y0, z0))


def walkers(ps, frames, speed=1.3 / 30):
    for i, p in enumerate(ps):
        x0, y0, z0 = p.root.location
        for f in frames:
            if f % 2 == 0 or f == frames[-1]:
                p.key(f, C.walk(f * 0.28 + i), loc=(x0 + p.jog_dir * speed * f, y0, z0))


# ---------------------------------------------------------------- dust
_DUST = {}


def dust_material(color=(0.74, 0.6, 0.44), alpha=0.9, key="dust", strength=1.4):
    """Billowing dust sprite (animated 4D noise -> alpha), pre-lit emission so dozens of layers stay cheap."""
    if key in _DUST:
        return _DUST[key]
    m, n, l, out = new_mat("Dust_" + key)
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 2.6
    nz.inputs["Detail"].default_value = 4; nz.inputs["Roughness"].default_value = 0.6
    l.new(tc.outputs["Generated"], nz.inputs["Vector"])
    oi = n.new("ShaderNodeObjectInfo")
    at = n.new("ShaderNodeAttribute"); at.attribute_type = "OBJECT"; at.attribute_name = "t"
    w = n.new("ShaderNodeMath"); w.operation = "ADD"; l.new(oi.outputs["Random"], w.inputs[0]); l.new(at.outputs["Fac"], w.inputs[1])
    l.new(w.outputs[0], nz.inputs["W"])
    rad = n.new("ShaderNodeTexGradient"); rad.gradient_type = "SPHERICAL"
    mp = n.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (-0.5, -0.5, -0.5)   # flat card: generated z = 0.5
    l.new(tc.outputs["Generated"], mp.inputs[0])
    sc = n.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; sc.inputs["Scale"].default_value = 2.0
    l.new(mp.outputs[0], sc.inputs[0]); l.new(sc.outputs[0], rad.inputs[0])
    mr = n.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.3 if alpha >= 1.0 else 0.36; mr.inputs[2].default_value = 0.55 if alpha >= 1.0 else 0.7
    l.new(nz.outputs["Fac"], mr.inputs[0])
    a1 = n.new("ShaderNodeMath"); a1.operation = "MULTIPLY"; l.new(mr.outputs[0], a1.inputs[0]); l.new(rad.outputs["Fac"], a1.inputs[1])
    a2 = n.new("ShaderNodeMath"); a2.operation = "MULTIPLY"; a2.inputs[1].default_value = alpha; l.new(a1.outputs[0], a2.inputs[0])
    e = n.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*color, 1); e.inputs["Strength"].default_value = strength
    tr = n.new("ShaderNodeBsdfTransparent"); mix = n.new("ShaderNodeMixShader")
    l.new(a2.outputs[0], mix.inputs[0]); l.new(tr.outputs[0], mix.inputs[1]); l.new(e.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs[0])
    _DUST[key] = m
    return m


def dust_cards(cam, frames, region, n, size, vel, rng, color=(0.74, 0.6, 0.44), alpha=0.9, key="dust", strength=1.4, delay=None):
    """Camera-facing dust sprites scattered in region ((x0,x1),(y0,y1),(z0,z1)) moving at `vel` m/frame."""
    mat = dust_material(color, alpha, key, strength)
    (x0, x1), (y0, y1), (z0, z1) = region
    out = []
    for i in range(n):
        s = rng.uniform(*size)
        bpy.ops.mesh.primitive_plane_add(size=1, location=(rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(z0, z1)))
        c = bpy.context.active_object; c.name = f"{key}{i}"; c.scale = (s, s * rng.uniform(0.6, 1.0), 1)
        set_mat(c, mat)
        c.visible_shadow = c.visible_diffuse = c.visible_glossy = c.visible_transmission = c.visible_volume_scatter = False
        c.cycles.use_motion_blur = False
        tr = c.constraints.new("TRACK_TO"); tr.target = cam; tr.track_axis = "TRACK_Z"; tr.up_axis = "UP_Y"
        p0 = c.location.copy(); sp = rng.uniform(0.8, 1.2)
        for f in (frames[0], frames[-1]):
            c.location = p0 + Vector(vel) * sp * f
            c.keyframe_insert("location", frame=f)
            c["t"] = f * 0.02 * sp
            c.keyframe_insert('["t"]', frame=f)
        for fc in iter_fcurves(c.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
        out.append(c)
    return out


# ---------------------------------------------------------------- looks
def recolor_grass(rgb_lo, rgb_hi):
    m = bpy.data.materials.get("Lawn")
    if not m:
        return
    for nd in m.node_tree.nodes:
        if nd.type == "VALTORGB":
            nd.color_ramp.elements[0].color = (*rgb_lo, 1)
            nd.color_ramp.elements[1].color = (*rgb_hi, 1)


def frost_all(amount=1.0, snow=(0.88, 0.92, 0.98)):
    """Snow on every upward-facing surface: mixes each Principled base colour toward white by normal.z."""
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith(("Dust_", "Tiranga", "LampGlow")):
            continue
        nt = m.node_tree
        for b in [nd for nd in nt.nodes if nd.type == "BSDF_PRINCIPLED"]:
            inp = b.inputs["Base Color"]
            geo = nt.nodes.new("ShaderNodeNewGeometry")
            sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Normal"], sep.inputs[0])
            mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.25; mr.inputs[2].default_value = 0.6
            mr.inputs[4].default_value = amount
            nt.links.new(sep.outputs["Z"], mr.inputs[0])
            mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
            nt.links.new(mr.outputs[0], mix.inputs[0])
            if inp.links:
                nt.links.new(inp.links[0].from_socket, mix.inputs[6])
            else:
                mix.inputs[6].default_value = inp.default_value
            mix.inputs[7].default_value = (*snow, 1)
            nt.links.new(mix.outputs[2], inp)


def night(strength=0.18):
    """Endless night: starfield, faint cold skylight; a dim blue 'moon/starlight' key."""
    space_world(strength=0.9, stars=True)
    sun_light("Starlight", (-0.3, 0.4, -0.85), strength=strength, color=(0.55, 0.68, 1.0), angle_deg=8)


def scorching():
    """Six-month day: sun almost overhead, white-hot hazy sky."""
    gradient_world(top=(0.62, 0.66, 0.72), horizon=(1.0, 0.92, 0.78), strength=1.6)
    sun_light("Sun", (0.12, 0.08, -0.99), strength=7.5, color=(1.0, 0.93, 0.8), angle_deg=1.5)
    fog_all((1.0, 0.9, 0.75), 0.0016, 1.0)


def sunrise(elev=5.0, az_deg=0.0, strength=1.0):
    """Physical sky with the sun just above the eastern horizon (+X), behind India Gate as seen from the avenue."""
    sky_world(sun_elev_deg=elev, sun_rot_deg=az_deg - 90, strength=strength, dust=2.0)
    el, az = math.radians(elev), math.radians(az_deg)
    d = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
    sun_light("Sun", tuple(-d), strength=3.2, color=(1.0, 0.62, 0.32), angle_deg=1.0)
    fog_all((1.0, 0.72, 0.5), 0.0009, 1.0)
