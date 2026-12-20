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


TRUCK_ART = os.path.join(HERE, "..", "assets", "textures", "truck")


def _art_mat(part, idx, fallback_rgb):
    name = f"truck_{part}_{idx}"
    m = bpy.data.materials.get(name)
    if m:
        return m
    path = os.path.normpath(os.path.join(TRUCK_ART, f"{part}_{idx}.png"))
    if not os.path.exists(path):
        return _mat(name, fallback_rgb, 0.6)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.55
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = "Smart"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    return m


def _hull(bm, pts, mi):
    vs = [bm.verts.new(p) for p in pts]
    res = bmesh.ops.convex_hull(bm, input=vs)
    for g in res["geom"]:
        if isinstance(g, bmesh.types.BMFace):
            g.material_index = mi
    for g in res.get("geom_interior", []) + res.get("geom_unused", []):
        if isinstance(g, bmesh.types.BMVert) and not g.link_faces:
            bm.verts.remove(g)


def _quad(bm, uvl, corners, mi, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    """textured quad; corners counter-clockwise seen from the outside, starting bottom-left"""
    f = bm.faces.new([bm.verts.new(c) for c in corners])
    f.material_index = mi
    for loop, t in zip(f.loops, uv):
        loop[uvl].uv = t
    return f


def _cyl(bm, c, r, depth, axis, mi, seg=16):
    rot = {"x": Matrix.Rotation(math.pi / 2, 4, "Y"), "y": Matrix.Rotation(math.pi / 2, 4, "X"),
           "z": Matrix.Identity(4)}[axis]
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth,
                                matrix=Matrix.Translation(c) @ rot)
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mi


def _scheme(cargo_rgb, cab_rgb):
    for i, (cg, cb) in enumerate(TRUCK_COLOURS):
        if (tuple(cg), tuple(cb)) in ((tuple(cargo_rgb), tuple(cab_rgb)), (tuple(cab_rgb), tuple(cargo_rgb))):
            return i
    return 0


def make_truck(name, cargo_rgb, cab_rgb, col):
    """detailed Indian goods truck (original design, front = +Y): sloped cab with painted visor,
    grille, round headlamps, mirrors, steps, fuel tank, 6 wheels (dual rear), decorated wooden
    body with 'NATIONAL PERMIT' boards, 'HORN OK PLEASE' tailgate, roped tarpaulin load."""
    idx = _scheme(cargo_rgb, cab_rgb)
    cargo_rgb, cab_rgb = TRUCK_COLOURS[idx]
    head = bpy.data.materials.get("veh_head") or _mat("veh_head", (1, 1, 0.9), 0.2, emit=(1, 0.95, 0.85), es=0.3)
    tail = bpy.data.materials.get("veh_tail") or _mat("veh_tail", (0.6, 0, 0), 0.2, emit=(1, 0.05, 0.02), es=0.3)
    tarp_cols = [(0.08, 0.22, 0.55), (0.75, 0.55, 0.05), (0.08, 0.35, 0.18), (0.55, 0.08, 0.06)]
    mats = [
        _mat(f"truckcab_{idx}", cab_rgb, 0.35, coat=0.6),                 # 0 cab paint
        _mat("truck_glass", (0.03, 0.05, 0.07), 0.05),                     # 1 glass
        _mat("tyre_dark", (0.02, 0.02, 0.02), 0.9),                         # 2 tyres
        _mat("chassis", (0.06, 0.06, 0.06), 0.6),                           # 3 chassis / black
        _mat("truck_chrome", (0.8, 0.8, 0.82), 0.15, metal=1.0),           # 4 chrome
        _mat(f"truck_tarp_{idx}", tarp_cols[idx % 4], 0.85),                # 5 tarpaulin
        _art_mat("side", idx, cargo_rgb),                                   # 6 side boards
        _art_mat("rear", idx, cargo_rgb),                                   # 7 tailgate
        _art_mat("visor", idx, cab_rgb),                                    # 8 visor / headboard
        _mat(f"truckbody_{idx}", cargo_rgb, 0.6),                           # 9 body paint (edges)
        head,                                                               # 10
        tail,                                                               # 11
        _mat("lamp_amber", (1, 0.6, 0.1), 0.3, emit=(1, 0.5, 0.05), es=1.0),  # 12
        _mat("truck_rope", (0.65, 0.55, 0.35), 0.9),                        # 13
        _mat("truck_hub", (0.7, 0.68, 0.6), 0.35, metal=0.6),               # 14 painted hubs
    ]
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new()
    hw = 1.25                                    # half width of cab / body
    # chassis rails + cross members
    for x in (-0.48, 0.48):
        _cube(bm, (x, -0.2, 0.86), (0.2, 9.4, 0.28), 3)
    # ---- cab: sloped front, rounded-ish roof (convex hull)
    y0, y1 = 2.55, 4.75
    _hull(bm, [(sx * hw, y, z) for sx in (-1, 1) for (y, z) in
               ((y0, 1.05), (y0, 3.05), (y1, 1.05), (y1, 1.85), (y1 - 0.32, 2.95), (y1 - 0.5, 3.08))], 0)
    # windscreen (split) + side windows + door seams
    for sx in (-1, 1):
        a, b = 0.06 * sx, 1.1 * sx
        lo = (y1 + 0.012 - 0.02, 2.0)
        _quad(bm, uvl, [(min(a, b), y1 - 0.05 + 0.01, 2.0), (max(a, b), y1 - 0.05 + 0.01, 2.0),
                        (max(a, b), y1 - 0.31 + 0.01, 2.85), (min(a, b), y1 - 0.31 + 0.01, 2.85)], 1)
        xs = sx * (hw + 0.012)
        win = [(xs, 3.55, 2.05), (xs, 4.45, 2.05), (xs, 4.3, 2.8), (xs, 3.55, 2.8)]
        _quad(bm, uvl, win if sx > 0 else list(reversed(win)), 1)
        _cube(bm, (xs, 3.45, 1.55), (0.02, 0.04, 1.0), 3)                 # door seam
        _cube(bm, (xs, 4.25, 1.75), (0.06, 0.25, 0.05), 4)                # door handle
        _cube(bm, (sx * 1.0, 3.7, 0.78), (0.5, 0.55, 0.06), 4)            # step
        _cube(bm, (sx * 1.0, 3.7, 0.5), (0.5, 0.55, 0.06), 4)
        _cube(bm, (sx * 1.38, 4.45, 2.35), (0.35, 0.05, 0.05), 3)         # mirror arm
        _cube(bm, (sx * 1.58, 4.45, 2.25), (0.08, 0.22, 0.48), 3)         # mirror
    # painted visor above the windscreen + roof marker lamps
    _cube(bm, (0, y1 - 0.15, 3.12), (2.6, 0.5, 0.06), 0)
    _quad(bm, uvl, [(-1.3, y1 + 0.11, 2.92), (1.3, y1 + 0.11, 2.92), (1.3, y1 + 0.11, 3.15), (-1.3, y1 + 0.11, 3.15)], 8)
    for x in (-1.0, -0.35, 0.35, 1.0):
        _cube(bm, (x, y1 - 0.1, 3.2), (0.18, 0.1, 0.08), 12)
    # front: grille, headlamps, indicators, bumper, tow hooks, number-plate blank
    _cube(bm, (0, y1 + 0.03, 1.45), (1.35, 0.06, 0.62), 3)
    for z in (1.25, 1.4, 1.55, 1.7):
        _cube(bm, (0, y1 + 0.07, z), (1.3, 0.03, 0.04), 4)
    for sx in (-1, 1):
        _cyl(bm, (sx * 0.92, y1 + 0.04, 1.42), 0.17, 0.1, "y", 4)
        _cyl(bm, (sx * 0.92, y1 + 0.1, 1.42), 0.13, 0.03, "y", 10)
        _cube(bm, (sx * 1.12, y1 + 0.05, 1.12), (0.2, 0.06, 0.1), 12)
    _cube(bm, (0, y1 + 0.18, 0.9), (2.55, 0.18, 0.26), 4)
    _cube(bm, (0, y1 + 0.28, 0.9), (0.55, 0.02, 0.16), 9)
    # ---- headboard behind cab (painted strip) + fuel tank + battery box + air tank
    _cube(bm, (0, 2.42, 2.1), (2.5, 0.12, 2.3), 0)
    for x in (-1.15, 1.15):
        _cube(bm, (x, 2.42, 3.3), (0.08, 0.08, 0.5), 4)               # headboard rails
    _cube(bm, (0, 2.42, 3.52), (2.38, 0.08, 0.06), 4)
    _cyl(bm, (1.02, 1.6, 0.7), 0.3, 1.2, "y", 4)
    _cube(bm, (-1.02, 1.6, 0.72), (0.45, 0.8, 0.5), 3)
    _cyl(bm, (-0.7, -0.6, 0.62), 0.16, 1.0, "y", 3, seg=10)
    # ---- cargo body: floor, decorated side boards, tailgate, corner posts
    by0, by1, bz0, bz1 = -4.85, 2.3, 1.12, 2.42
    _cube(bm, (0, (by0 + by1) / 2, bz0 - 0.08), (2.5, by1 - by0, 0.16), 3)
    for sx in (-1, 1):
        xs = sx * (hw + 0.005)
        _cube(bm, (sx * (hw - 0.04), (by0 + by1) / 2, (bz0 + bz1) / 2), (0.08, by1 - by0, bz1 - bz0), 9)
        xs = sx * (hw + 0.012)
        if sx > 0:
            q = [(xs, by0, bz0), (xs, by1, bz0), (xs, by1, bz1), (xs, by0, bz1)]
        else:
            q = [(xs, by1, bz0), (xs, by0, bz0), (xs, by0, bz1), (xs, by1, bz1)]
        _quad(bm, uvl, q, 6)
        for y in (by0, by1):
            _cube(bm, (sx * hw, y, (bz0 + bz1) / 2 + 0.05), (0.1, 0.1, bz1 - bz0 + 0.12), 9)
    _cube(bm, (0, by0 + 0.04, (bz0 + bz1) / 2), (2.5, 0.08, bz1 - bz0), 9)
    _quad(bm, uvl, [(-hw, by0 - 0.012, bz0), (hw, by0 - 0.012, bz0), (hw, by0 - 0.012, bz1), (-hw, by0 - 0.012, bz1)], 7)
    # ---- roped tarpaulin load hump
    hump = []
    for y in (by0 + 0.15, by1 - 0.15):
        for (x, z) in ((-1.2, bz1), (-1.1, bz1 + 0.55), (-0.7, bz1 + 0.95), (0, bz1 + 1.1),
                       (0.7, bz1 + 0.95), (1.1, bz1 + 0.55), (1.2, bz1)):
            hump.append((x, y, z))
    _hull(bm, hump, 5)
    prof = [(-1.2, bz1), (-1.1, bz1 + 0.55), (-0.7, bz1 + 0.95), (0, bz1 + 1.1),
            (0.7, bz1 + 0.95), (1.1, bz1 + 0.55), (1.2, bz1)]
    for y in (by0 + 0.6, -2.4, -0.9, 0.6, by1 - 0.6):
        for (xa, za), (xb, zb) in zip(prof, prof[1:]):
            mx, mz = (xa + xb) / 2, (za + zb) / 2
            nx, nz = mx, mz - (bz1 + 0.1)
            ln = math.hypot(nx, nz) or 1.0
            o = 0.035
            _hull(bm, [(x + nx / ln * d, y + dy, z + nz / ln * d) for (x, z) in ((xa, za), (xb, zb))
                       for d in (0.0, o) for dy in (-0.03, 0.03)], 13)
    # ---- rear: bumper, tail lamps, reflectors, mud flaps
    _cube(bm, (0, by0 - 0.12, 0.85), (2.4, 0.12, 0.18), 3)
    for sx in (-1, 1):
        _cube(bm, (sx * 0.95, by0 - 0.19, 0.95), (0.32, 0.04, 0.14), 11)
        _cube(bm, (sx * 0.95, by0 - 0.19, 0.8), (0.32, 0.04, 0.08), 12)
        _cube(bm, (sx * 1.05, -4.25, 0.5), (0.48, 0.03, 0.62), 3)       # mud flaps
        _cube(bm, (sx * 1.05, -4.27, 0.3), (0.3, 0.02, 0.08), 11)
        _cube(bm, (sx * 1.1, 3.75 - 0.75, 0.95), (0.4, 0.06, 0.4), 3)   # front mudguard tail
    # mudguards over rear tandem
    for sx in (-1, 1):
        _cube(bm, (sx * 1.05, -2.9, 1.15), (0.6, 2.7, 0.05), 3)
    # ---- wheels: single front, dual rear tandem; chrome/painted hubs
    R_ = 0.52
    for y in (3.75,):
        for sx in (-1, 1):
            _cyl(bm, (sx * 1.03, y, R_), R_, 0.34, "x", 2)
            _cyl(bm, (sx * 1.21, y, R_), 0.28, 0.03, "x", 14)
            _cyl(bm, (sx * 1.23, y, R_), 0.1, 0.04, "x", 4, seg=8)
    for y in (-2.25, -3.55):
        for sx in (-1, 1):
            for xo in (0.83, 1.12):
                _cyl(bm, (sx * xo, y, R_), R_, 0.27, "x", 2)
            _cyl(bm, (sx * 1.26, y, R_), 0.28, 0.03, "x", 14)
            _cyl(bm, (sx * 1.28, y, R_), 0.1, 0.04, "x", 4, seg=8)
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index not in (1, 6, 7, 8)])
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
