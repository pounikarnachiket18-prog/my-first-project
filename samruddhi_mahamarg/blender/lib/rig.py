"""Shot-time helpers: time of day, traffic movers, hero driving, cameras, blueprint overlay, easing."""
import bpy, math, random
from mathutils import Vector
from . import roads as R, vehicles, env

WHEEL_R = 0.3527


# --------------------------------------------------------------------------- easing / maths
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease_io(x):
    x = clamp(x)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def lerp(a, b, f):
    return a + (b - a) * f


def vlerp(a, b, f):
    return Vector(a).lerp(Vector(b), f)


def seg(t, t0, t1):
    return clamp((t - t0) / (t1 - t0)) if t1 > t0 else 1.0


# --------------------------------------------------------------------------- time of day
TOD = {
    #           sun_elev sun_rot sun_str sun_col              sky_str exposure lamps carlights
    "day":     (42, 150, 2.3, (1.0, 0.96, 0.90), 0.11, -0.85, 0.0, 0.0),
    "golden":  (11, 120, 2.6, (1.0, 0.72, 0.45), 0.13, -0.70, 0.0, 0.4),
    "dusk":    (2.5, 110, 1.0, (1.0, 0.50, 0.30), 0.22, 0.0, 6.0, 2.5),
    "night":   (-5, 110, 0.35, (0.55, 0.65, 1.0), 0.55, 1.5, 14.0, 6.0),
}


def apply_tod(scene, name, blend_to=None, f=0.0):
    a = TOD[name]
    b = TOD[blend_to] if blend_to else a
    v = [lerp(x, y, f) if not isinstance(x, tuple) else tuple(lerp(p, q, f) for p, q in zip(x, y)) for x, y in zip(a, b)]
    sun_elev, sun_rot, sun_str, sun_col, sky_str, expo, lamps, carl = v
    sky, sun = env.sky_and_sun(scene, sun_elev=max(sun_elev, -8), sun_rot=sun_rot, sun_strength=sun_str, sky_strength=sky_str)
    sun.data.color = sun_col
    if sun_elev < 0:
        # moonlight from above so shapes still read at night
        sun.rotation_euler = (math.radians(35), 0, math.radians(sun_rot + 90))
    scene.view_settings.exposure = expo
    for mname, base in (("lamp_head", 1.0), ("reflector", 0.15)):
        m = bpy.data.materials.get(mname)
        if m:
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = (lamps * base) if mname == "lamp_head" else 0.5 + lamps * 0.25
    for l in bpy.data.lights:
        if l.name.startswith("streetlamp"):
            l.energy = lamps * 120.0
        if l.name.startswith("hero_head"):
            l.energy = carl * 250.0
    for m in bpy.data.materials:
        if m.name in ("veh_head", "veh_tail"):
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.3 + carl * (3.0 if m.name == "veh_head" else 2.0)
    for mname, k in (("amen_bulb", 0.45), ("amen_canopy_light", 0.28), ("amen_glass", 0.16)):
        m = bpy.data.materials.get(mname)
        if m:
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = lamps * k
    hm = bpy.data.materials.get("JKI_Headlamp")
    if hm:
        hm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.0 + carl * 6.0
    tm = bpy.data.materials.get("JKI_Tail_LED")
    if tm:
        tm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.5 + carl * 3.0
    return v


def add_lamp_lights(col):
    """a downward spot under every street-lamp head (energy driven by apply_tod)"""
    sl = bpy.data.collections.get("street_lights")
    if not sl:
        return
    for o in list(sl.objects):
        if o.name.startswith("lh"):
            ld = bpy.data.lights.new("streetlamp_" + o.name, "SPOT")
            ld.spot_size = math.radians(110)
            ld.spot_blend = 0.6
            ld.color = (1.0, 0.82, 0.55)
            ld.energy = 0.0
            ld.use_shadow = False
            lo = bpy.data.objects.new("streetlamp_" + o.name, ld)
            lo.location = o.location - Vector((0, 0, 0.3))
            col.objects.link(lo)


def hero_headlights(car):
    for side in (-1, 1):
        ld = bpy.data.lights.new(f"hero_head{side}", "SPOT")
        ld.spot_size = math.radians(55)
        ld.spot_blend = 0.5
        ld.color = (1.0, 0.95, 0.85)
        ld.energy = 0.0
        lo = bpy.data.objects.new(f"hero_head{side}", ld)
        bpy.context.scene.collection.objects.link(lo)
        lo.parent = car
        lo.location = (side * 0.65, 2.3, 0.7)
        lo.rotation_euler = (math.radians(-84), 0, 0)
        lo.rotation_euler = (math.radians(84), 0, math.radians(180))


# --------------------------------------------------------------------------- traffic
def add_vehicle_lights():
    """emissive head/tail patches on every traffic vehicle (uses shared materials)"""
    head = bpy.data.materials.get("veh_head") or vehicles._mat("veh_head", (1, 1, 0.9), 0.2, emit=(1, 0.95, 0.85), es=0.3)
    tail = bpy.data.materials.get("veh_tail") or vehicles._mat("veh_tail", (0.6, 0, 0), 0.2, emit=(1, 0.05, 0.02), es=0.3)
    import bmesh
    tc = bpy.data.collections.get("Traffic")
    for o in tc.objects:
        if o.type != "MESH" or "veh_head" in o.data.materials:
            continue                       # pack vehicles carry their own light patches
        me = o.data
        bm = bmesh.new()
        bm.from_mesh(me)
        ys = [v.co.y for v in bm.verts]
        y0, y1 = min(ys), max(ys)
        zz = 0.75 if o.name.startswith("car") else 1.15
        ni = len(me.materials)
        me.materials.append(head)
        me.materials.append(tail)
        for (y, mi, d) in ((y1 + 0.02, ni, 1), (y0 - 0.02, ni + 1, -1)):
            for x in (-0.65, 0.65):
                r = bmesh.ops.create_cube(bm, size=1.0)
                for v in r["verts"]:
                    v.co = Vector((v.co.x * 0.35 + x, v.co.y * 0.04 + y, v.co.z * 0.16 + zz))
                for f in {f for v in r["verts"] for f in v.link_faces}:
                    f.material_index = mi
        bm.to_mesh(me)
        bm.free()


class Mover:
    """a traffic vehicle driving along a lane at constant speed (m/s); wheels roll with distance"""

    def __init__(self, obj, path, s0, speed, lateral=0.0, wrap=True, s_max=None):
        self.obj, self.path, self.s0, self.v, self.lat, self.wrap = obj, path, s0, speed, lateral, wrap
        self.s_max = s_max

    def update(self, t):
        odo = self.s0 + self.v * t
        s = odo
        L = self.path.length if self.s_max is None else self.s_max
        if self.wrap:
            s = s % L
        if s < 0 or s > self.path.length:
            vehicles.set_visible(self.obj, False)
            return
        vehicles.set_visible(self.obj, True)
        vehicles.place_on_path(self.obj, self.path, s, self.lat)
        vehicles.spin_wheels(self.obj, odo)


HEAVY_MIX = ["goods", "goods", "goods", "ambulance", "schoolbus", "citybus", "garbage", "goods"]
CAR_MIX = ["cubara", "liga", "police", "postvan", "servicetruck", "sedan", "terra"]


def make_fleet(scene, n_trucks=12, n_cars=26, seed=5):
    """moving-traffic pool: heavy = Indian goods trucks + pack buses / ambulance / garbage truck,
    cars = every pack car type. Returns (trucks, cars) lists of root objects."""
    base = vehicles.traffic_fleet(scene.collection, seed=seed, n_trucks=4, n_cars=0)
    add_vehicle_lights()
    tc = bpy.data.collections["Traffic"]
    goods = [o for k, o in base if o.type == "MESH"]
    trucks = [o for k, o in base if k == "truck"]
    cars = [o for k, o in base if k == "car"]
    rnd = random.Random(seed)
    i = 0
    while len(trucks) < n_trucks:
        kind = HEAVY_MIX[i % len(HEAVY_MIX)]
        if kind == "goods":
            o = rnd.choice(goods).copy()
            tc.objects.link(o)
        else:
            o = vehicles.spawn(kind, f"truck_{kind}_{i}", tc)
        trucks.append(o)
        i += 1
    while len(cars) < n_cars:
        kind = CAR_MIX[i % len(CAR_MIX)]
        cars.append(vehicles.spawn(kind, f"car_{kind}_{i}", tc))
        i += 1
    rnd.shuffle(cars)
    return trucks, cars


def populate(paths_lanes, trucks, cars, seed=3, density=1.0):
    """paths_lanes: list of (path, lateral, speed, count). Returns movers spread along each lane.
    Heavy vehicles mostly take the left (slow) lane, lateral > 1."""
    rnd = random.Random(seed)
    pool_t, pool_c = list(trucks), list(cars)
    movers = []
    for path, lat, speed, count in paths_lanes:
        n = max(0, int(round(count * density)))
        for i in range(n):
            use_truck = (lat > 1.0 and rnd.random() < 0.5) or (lat > -1.0 and rnd.random() < 0.12)
            pool = pool_t if (use_truck and pool_t) else pool_c
            if not pool:
                pool = pool_t or pool_c
            if not pool:
                break
            o = pool.pop()
            s0 = path.length * (i + rnd.uniform(0.1, 0.6)) / max(n, 1)
            movers.append(Mover(o, path, s0, speed * rnd.uniform(0.97, 1.0), lat))
    for o in pool_t + pool_c:
        vehicles.set_visible(o, False)
        o.location = (0, 0, -100)
    return movers


# --------------------------------------------------------------------------- hero
class Hero:
    def __init__(self, root):
        self.root = root
        self.spin = [bpy.data.objects[f"WHEEL_SPIN_{t}"] for t in ("LF", "RF", "LB", "RB")]
        self.steer = [bpy.data.objects[f"WHEEL_STEER_{t}"] for t in ("LF", "RF")]

    def on_path(self, path, s, lateral=0.0, steer_from_path=True, extra_yaw=0.0, odo=None):
        pos = vehicles.place_on_path(self.root, path, s, lateral)
        self.root.rotation_euler.z += extra_yaw
        self.wheels(s if odo is None else odo)
        if steer_from_path:
            _, t0 = path.at(s - 1.5)
            _, t1 = path.at(s + 1.5)
            curv = (t0.x * t1.y - t0.y * t1.x) / 3.0
            self.set_steer(math.atan(2.84 * curv) + extra_yaw * 0.6)
        return pos

    def wheels(self, odo):
        for w in self.spin:
            w.rotation_euler.x = -odo / WHEEL_R

    def set_steer(self, a):
        for w in self.steer:
            w.rotation_euler.z = clamp(a, -0.6, 0.6)

    def free(self, loc, yaw, pitch=0.0, roll=0.0, odo=0.0):
        self.root.location = loc
        self.root.rotation_euler = (pitch, roll, yaw)
        self.wheels(odo)


def lane_change(t, t0, t1, a, b):
    return lerp(a, b, ease_io(seg(t, t0, t1)))


def lateral_yaw(t, t0, t1, a, b, speed):
    """approximate heading change during a lane change (for realism)"""
    if not (t0 < t < t1):
        return 0.0
    dt = 1e-3
    d = (lane_change(t + dt, t0, t1, a, b) - lane_change(t - dt, t0, t1, a, b)) / (2 * dt)
    return math.atan2(d, speed)


# --------------------------------------------------------------------------- cameras
def aim(cam, loc, target, roll=0.0):
    cam.location = Vector(loc)
    q = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y")
    e = q.to_euler()
    cam.rotation_euler = e
    if roll:
        cam.rotation_mode = "XYZ"
        from mathutils import Matrix
        m = cam.matrix_world.to_3x3() @ Matrix.Rotation(roll, 3, "Z")
        cam.rotation_euler = m.to_euler()


def chase(cam, path, s, lateral=0.0, back=9.0, height=2.5, ahead=14.0, look_h=0.9, side=0.0, lens=28):
    """camera rides behind on the same path (follows curves naturally)"""
    pc, tc = path.at(s - back)
    Lc = Vector((-tc.y, tc.x, 0))
    pt, tt = path.at(s + ahead)
    Lt = Vector((-tt.y, tt.x, 0))
    loc = pc + Lc * (lateral + side) + Vector((0, 0, height))
    tgt = pt + Lt * lateral + Vector((0, 0, look_h))
    cam.data.lens = lens
    aim(cam, loc, tgt)


def topdown(cam, centre, height, roll_deg=0.0, lens=35):
    cam.data.lens = lens
    cam.location = (centre[0], centre[1], height)
    cam.rotation_euler = (0, 0, math.radians(roll_deg))


# --------------------------------------------------------------------------- blueprint
def blueprint_mat():
    m = bpy.data.materials.get("blueprint_line")
    if m:
        return m
    m = bpy.data.materials.new("blueprint_line")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.25, 0.85, 1.0, 1)
    em.inputs["Strength"].default_value = 4.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.name = "fade"
    mix.inputs["Fac"].default_value = 1.0
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def blueprint_grid_mat():
    m = bpy.data.materials.get("blueprint_grid")
    if m:
        return m
    m = bpy.data.materials.new("blueprint_grid")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / 20, 1 / 20, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Mortar Size"].default_value = 0.035
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Color1"].default_value = (0.02, 0.10, 0.28, 1)
    br.inputs["Color2"].default_value = (0.02, 0.10, 0.28, 1)
    br.inputs["Mortar"].default_value = (0.3, 0.75, 1.0, 1)
    br.inputs["Brick Width"].default_value = 1.0
    br.inputs["Row Height"].default_value = 1.0
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.2
    nt.links.new(br.outputs["Color"], em.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.name = "fade"
    mix.inputs["Fac"].default_value = 0.0
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def set_fade(mat, f):
    mat.node_tree.nodes["fade"].inputs["Fac"].default_value = clamp(f)


def blueprint_outline(path, half_l, half_r, col, name, z=0.25, w=0.5):
    """cyan edge lines + dashed centre line + cross ticks along a path"""
    m = blueprint_mat()
    objs = []
    for off in (half_l, -half_r):
        pp = R.Path([p + Vector((0, 0, z)) for p in path.p])
        objs.append(R.strip(pp, off + w / 2, off - w / 2, 0, 0, m, col, name + "_edge"))
    pp = R.Path([p + Vector((0, 0, z)) for p in path.p])
    objs.append(R.dashes(pp, 0.0, w * 0.6, (6.0, 6.0), m, col, name + "_ctr"))
    # cross ticks every 25 m
    V, F = [], []
    s = 0.0
    while s < pp.length:
        p, t = pp.at(s)
        L = Vector((-t.y, t.x, 0))
        a = len(V)
        for (lo, fw) in ((half_l + 2, -w / 2), (half_l + 2, w / 2), (-half_r - 2, w / 2), (-half_r - 2, -w / 2)):
            V.append(p + L * lo + t * fw + Vector((0, 0, 0.0)))
        F.append((a, a + 1, a + 2, a + 3))
        s += 25.0
    objs.append(R._obj(name + "_ticks", V, F, m, col))
    return objs


def blueprint_ground(col, centre, size, z=0.3):
    m = blueprint_grid_mat()
    h = size / 2
    cx, cy = centre
    me = bpy.data.meshes.new("bp_ground")
    me.from_pydata([(cx - h, cy - h, z), (cx + h, cy - h, z), (cx + h, cy + h, z), (cx - h, cy + h, z)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    o = bpy.data.objects.new("bp_ground", me)
    col.objects.link(o)
    return o


def clear_collection(col):
    for o in list(col.objects):
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0 and isinstance(me, bpy.types.Mesh):
            bpy.data.meshes.remove(me)
