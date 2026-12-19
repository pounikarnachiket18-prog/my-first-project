"""Hero car linking + traffic: the user's low-poly traffic pack (blender/traffic.blend, built by
build_traffic.py) mixed with original procedural Indian goods trucks.

Traffic vehicles are root objects in the "Traffic" collection, named truck_* (heavy, slow lane) or car_*.
Pack vehicles are empties with body + wheel children; procedural trucks are single meshes."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def link_hero(scene):
    if "HeroCar" not in bpy.data.collections:
        with bpy.data.libraries.load(os.path.join(HERE, "car.blend"), link=False) as (src, dst):
            dst.collections = ["HeroCar"]
        scene.collection.children.link(dst.collections[0])
    return bpy.data.objects["CAR_ROOT"]


PACK = {"ambulance": "heavy", "schoolbus": "heavy", "citybus": "heavy", "garbage": "heavy",
        "cubara": "car", "liga": "car", "police": "car", "postvan": "car", "servicetruck": "car",
        "sedan": "car", "terra": "car"}


def load_traffic_library():
    """append the pack's TV_* collections once, into a hidden TrafficTemplates collection"""
    tl = bpy.data.collections.get("TrafficTemplates")
    if tl:
        return tl
    tl = bpy.data.collections.new("TrafficTemplates")
    bpy.context.scene.collection.children.link(tl)
    names = ["TV_" + k for k in PACK]
    with bpy.data.libraries.load(os.path.join(HERE, "traffic.blend"), link=False) as (src, dst):
        dst.collections = [n for n in src.collections if n in names]
    for c in dst.collections:
        tl.children.link(c)
    # share one veh_head / veh_tail with the procedural traffic so time-of-day drives them all
    for m in list(bpy.data.materials):
        for base in ("veh_head", "veh_tail"):
            if m.name.startswith(base + ".") and bpy.data.materials.get(base):
                m.user_remap(bpy.data.materials[base])
    tl.hide_render = True
    tl.hide_viewport = True
    return tl


def spawn(key, name, col):
    """copy pack vehicle `key` (mesh data shared). Root goes into `col`, parts into col's _parts child."""
    load_traffic_library()
    parts = bpy.data.collections.get(col.name + "_parts")
    if not parts:
        parts = bpy.data.collections.new(col.name + "_parts")
        col.children.link(parts)
    src_root = bpy.data.objects["TV_" + key]
    root = src_root.copy()
    root.name = name
    col.objects.link(root)
    for ch in src_root.children:
        c = ch.copy()
        c.name = f"{name}_{ch.name.split('_', 2)[-1]}"
        parts.objects.link(c)
        c.parent = root
        c.matrix_parent_inverse = ch.matrix_parent_inverse.copy()
    return root


def set_visible(obj, on):
    obj.hide_render = not on
    for c in obj.children:
        c.hide_render = not on


def spin_wheels(obj, odo):
    """roll a pack vehicle's wheels for odometer distance odo (metres)"""
    for c in obj.children:
        r = c.get("wheel_r")
        if r:
            c.rotation_euler.x = -odo / r


def is_heavy(obj):
    return obj.name.startswith("truck")


def place_on_path(obj, path, s, lateral=0.0, z_extra=0.0):
    p, t = path.at(s)
    L = Vector((-t.y, t.x, 0))
    pos = p + L * lateral + Vector((0, 0, z_extra))
    # pitch from height change
    p2, _ = path.at(s + 2.0)
    p1, _ = path.at(s - 2.0)
    pitch = math.atan2(p2.z - p1.z, 4.0)
    obj.location = pos
    obj.rotation_mode = "XYZ"
    obj.rotation_euler = (pitch, 0, math.atan2(t.y, t.x) - math.pi / 2)
    return pos


def _mat(name, rgb, rough=0.5, metal=0.0, coat=0.0, emit=None, es=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = es
    return m


def _cube(bm, c, s, mat_index=0, bevel=0.0):
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        v.co = Vector((v.co.x * s[0] + c[0], v.co.y * s[1] + c[1], v.co.z * s[2] + c[2]))
    for f in {f for v in r["verts"] for f in v.link_faces}:
        f.material_index = mat_index
    return r


def _wheels(bm, xs, ys, r, w, mi):
    for x in xs:
        for y in ys:
            res = bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=r, radius2=r, depth=w,
                                        matrix=Matrix.Translation((x, y, r)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
            for f in {f for v in res["verts"] for f in v.link_faces}:
                f.material_index = mi


def make_truck(name, cargo_rgb, cab_rgb, col):
    """generic Indian goods truck: tall cab, open cargo body with tarpaulin hump (front = +Y)"""
    bm = bmesh.new()
    mats = [_mat(f"{name}_cab", cab_rgb, 0.4, coat=0.5), _mat(f"{name}_cargo", cargo_rgb, 0.6),
            _mat("tyre_dark", (0.02, 0.02, 0.02), 0.9), _mat("truck_glass", (0.05, 0.07, 0.09), 0.05),
            _mat("chassis", (0.08, 0.08, 0.08), 0.6), _mat("tarp", (0.10, 0.25, 0.55), 0.8),
            _mat("lamp_amber", (1, 0.6, 0.1), 0.3, emit=(1, 0.5, 0.05), es=1.0)]
    _cube(bm, (0, 0, 0.75), (2.3, 9.2, 0.35), 4)                      # chassis
    _cube(bm, (0, 3.55, 1.95), (2.4, 2.0, 2.2), 0)                    # cab
    _cube(bm, (0, 4.56, 2.25), (2.1, 0.02, 0.95), 3)                  # windscreen
    _cube(bm, (0, -1.15, 1.85), (2.5, 6.6, 1.9), 1)                   # cargo body
    _cube(bm, (0, -1.15, 3.05), (2.4, 6.4, 0.6), 5)                   # tarpaulin
    for x in (-0.95, 0.95):
        _cube(bm, (x, 4.57, 1.2), (0.3, 0.02, 0.15), 6)               # indicators
    _wheels(bm, (-1.05, 1.05), (3.4, -2.4, -3.6), 0.52, 0.4, 2)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def make_car(name, rgb, col, kind="hatch"):
    bm = bmesh.new()
    mats = [_mat(f"{name}_paint", rgb, 0.3, coat=0.8), _mat("car_glass", (0.04, 0.05, 0.06), 0.05),
            _mat("tyre_dark", (0.02, 0.02, 0.02), 0.9), _mat("car_trim", (0.03, 0.03, 0.03), 0.5)]
    L = 3.9 if kind == "hatch" else 4.6
    H = 1.55 if kind == "hatch" else 1.75
    _cube(bm, (0, 0, 0.62), (1.72, L, 0.6), 0)
    _cube(bm, (0, -0.25 if kind == "hatch" else -0.1, 0.62 + 0.3 + (H - 0.92) / 2), (1.6, L * 0.55, H - 0.92), 1)
    _cube(bm, (0, L / 2, 0.45), (1.74, 0.05, 0.25), 3)
    _wheels(bm, (-0.78, 0.78), (L * 0.33, -L * 0.33), 0.32, 0.22, 2)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


TRUCK_COLOURS = [((0.85, 0.35, 0.05), (0.9, 0.75, 0.1)), ((0.1, 0.35, 0.7), (0.85, 0.85, 0.85)),
                 ((0.75, 0.1, 0.08), (0.95, 0.6, 0.1)), ((0.15, 0.5, 0.2), (0.9, 0.9, 0.8))]
CAR_COLOURS = [(0.85, 0.85, 0.85), (0.6, 0.62, 0.65), (0.05, 0.05, 0.06), (0.55, 0.05, 0.05), (0.75, 0.72, 0.65)]


def traffic_fleet(col, seed=11, n_trucks=4, n_cars=0, pack=True):
    """one of every pack vehicle + n_trucks procedural goods trucks (+ n_cars procedural cars)"""
    rnd = random.Random(seed)
    tc = bpy.data.collections.get("Traffic") or bpy.data.collections.new("Traffic")
    if tc.name not in col.children:
        col.children.link(tc)
    out = []
    for i in range(n_trucks):
        cg, cb = TRUCK_COLOURS[i % len(TRUCK_COLOURS)]
        out.append(("truck", make_truck(f"truck{i}", cg, cb, tc)))
    if pack:
        for key, kind in PACK.items():
            pre = "truck" if kind == "heavy" else "car"
            out.append((pre, spawn(key, f"{pre}_{key}", tc)))
    for i in range(n_cars):
        out.append(("car", make_car(f"car{i}", CAR_COLOURS[i % len(CAR_COLOURS)], tc, rnd.choice(["hatch", "suv"]))))
    return out
