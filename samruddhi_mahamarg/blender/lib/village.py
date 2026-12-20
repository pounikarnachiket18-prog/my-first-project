"""Indian countryside dressing (original, low-poly): village houses with Mangalore-tile roofs, a small
temple with a saffron flag, a water tower, haystacks, grazing cows, a bullock cart, auto-rickshaws and
a patchwork of farm fields (sugarcane, jowar, ploughed earth, mustard).

    village.countryside(col, M, roads, keep_out, ground_z) -> extra keep_out discs (for tree scattering)
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from .vehicles import _mat

WALLS = [(0.72, 0.36, 0.06), (0.16, 0.42, 0.72), (0.78, 0.26, 0.36), (0.85, 0.84, 0.78), (0.22, 0.55, 0.24),
         (0.88, 0.62, 0.10), (0.45, 0.70, 0.72)]


def _mats():
    return dict(
        tile=_mat("vil_tile", (0.36, 0.07, 0.025), 0.8),
        door=_mat("vil_door", (0.25, 0.12, 0.05), 0.7),
        win=_mat("vil_win", (0.05, 0.08, 0.12), 0.3, emit=(1.0, 0.75, 0.4), es=0.0),
        white=_mat("vil_white", (0.88, 0.87, 0.83), 0.6),
        saffron=_mat("vil_saffron", (0.95, 0.20, 0.005), 0.6),
        straw=_mat("vil_straw", (0.80, 0.66, 0.30), 0.95),
        wood=_mat("dhaba_wood", (0.30, 0.17, 0.07), 0.8),
        tank=_mat("vil_tank", (0.65, 0.65, 0.62), 0.6),
        cow_w=_mat("cow_white", (0.86, 0.84, 0.78), 0.8),
        cow_b=_mat("cow_brown", (0.42, 0.24, 0.12), 0.8),
        cow_k=_mat("cow_black", (0.08, 0.07, 0.07), 0.8),
        horn=_mat("cow_horn", (0.30, 0.25, 0.18), 0.6),
        auto_g=_mat("auto_green", (0.10, 0.50, 0.20), 0.35),
        auto_y=_mat("auto_yellow", (0.95, 0.75, 0.05), 0.35),
        auto_k=_mat("auto_black", (0.05, 0.05, 0.05), 0.6),
        tyre=_mat("tyre_dark", (0.02, 0.02, 0.02), 0.9),
    )


def _cube(bm, c, s, mi):
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        v.co = Vector((v.co.x * s[0] + c[0], v.co.y * s[1] + c[1], v.co.z * s[2] + c[2]))
    for f in {f for v in r["verts"] for f in v.link_faces}:
        f.material_index = mi


def _hull(bm, pts, mi):
    vs = [bm.verts.new(p) for p in pts]
    res = bmesh.ops.convex_hull(bm, input=vs)
    for g in res["geom"]:
        if isinstance(g, bmesh.types.BMFace):
            g.material_index = mi
    for g in res.get("geom_interior", []) + res.get("geom_unused", []):
        if isinstance(g, bmesh.types.BMVert) and not g.link_faces:
            bm.verts.remove(g)


def _cyl(bm, c, r1, r2, depth, mi, seg=12, axis="z"):
    rot = {"x": Matrix.Rotation(math.pi / 2, 4, "Y"), "y": Matrix.Rotation(math.pi / 2, 4, "X"),
           "z": Matrix.Identity(4)}[axis]
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=depth,
                                matrix=Matrix.Translation(c) @ rot)
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mi


def _finish(name, bm, mats, col, loc, yaw):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler.z = yaw
    col.objects.link(ob)
    return ob


def house(col, m, name, loc, yaw, rnd):
    w, d, h = rnd.uniform(6, 9), rnd.uniform(5, 7), rnd.uniform(2.8, 3.4)
    wi = rnd.randrange(len(WALLS))
    wall = _mat(f"vil_wall{wi}", WALLS[wi], 0.85)
    bm = bmesh.new()
    _cube(bm, (0, 0, h / 2), (w, d, h), 0)
    _cube(bm, (0, 0, 0.15), (w + 0.4, d + 0.4, 0.3), 3)                          # plinth
    rh = h + 1.7
    _hull(bm, [(sx * (w / 2 + 0.45), sy * (d / 2 + 0.6), h - 0.1) for sx in (-1, 1) for sy in (-1, 1)] +
          [(sx * (w / 2 + 0.45), 0, rh) for sx in (-1, 1)], 1)                   # gable tile roof
    _cube(bm, (0, -d / 2 - 0.02, 1.0), (1.0, 0.05, 2.0), 2)                     # door
    for x in (-w / 3, w / 3):
        _cube(bm, (x, -d / 2 - 0.02, 1.6), (0.9, 0.05, 0.8), 4)                  # windows
    if rnd.random() < 0.5:                                                       # front verandah on posts
        _hull(bm, [(sx * w / 2, -d / 2, h - 0.4) for sx in (-1, 1)] +
              [(sx * w / 2, -d / 2 - 2.2, h - 0.9) for sx in (-1, 1)] +
              [(sx * w / 2, -d / 2 - 2.2, h - 0.8) for sx in (-1, 1)], 1)
        for x in (-w / 2 + 0.3, w / 2 - 0.3):
            _cube(bm, (x, -d / 2 - 2.0, (h - 0.9) / 2), (0.18, 0.18, h - 0.9), 5)
    return _finish(name, bm, [wall, m["tile"], m["door"], m["white"], m["win"], m["wood"]], col, loc, yaw)


def temple(col, m, name, loc, yaw):
    bm = bmesh.new()
    _cube(bm, (0, 0, 0.5), (7.0, 7.0, 1.0), 0)                                  # plinth + steps
    _cube(bm, (0, -4.0, 0.25), (3.0, 1.2, 0.5), 0)
    _cube(bm, (0, 0, 2.6), (4.6, 4.6, 3.2), 0)                                  # sanctum
    _cube(bm, (0, -2.31, 2.1), (1.4, 0.05, 2.2), 3)                             # doorway
    for k, (r, z) in enumerate(((2.6, 4.2), (2.1, 5.6), (1.6, 6.9), (1.1, 8.0))):   # stepped shikhara
        _hull(bm, [(sx * r, sy * r, z) for sx in (-1, 1) for sy in (-1, 1)] +
              [(sx * r * 0.82, sy * r * 0.82, z + 1.35) for sx in (-1, 1) for sy in (-1, 1)], 1 if k % 2 else 0)
    _cyl(bm, (0, 0, 9.7), 0.7, 0.05, 1.0, 1, seg=10)                            # kalash
    _cyl(bm, (0, 0, 9.05), 0.75, 0.75, 0.35, 1, seg=10)
    _cyl(bm, (1.9, 1.9, 7.5), 0.06, 0.06, 15.0, 2, seg=6)                       # flag pole
    _hull(bm, [(1.9, 1.9, 14.9), (1.9, 1.9, 13.4), (4.3, 1.9, 14.3), (1.9, 1.95, 14.9), (1.9, 1.95, 13.4),
               (4.3, 1.95, 14.3)], 1)                                            # saffron pennant
    return _finish(name, bm, [m["white"], m["saffron"], m["wood"], m["door"]], col, loc, yaw)


def water_tower(col, m, name, loc):
    bm = bmesh.new()
    for sx in (-1, 1):
        for sy in (-1, 1):
            _cube(bm, (sx * 2.0, sy * 2.0, 6.0), (0.45, 0.45, 12.0), 0)
    _cyl(bm, (0, 0, 14.2), 4.2, 4.2, 4.4, 0, seg=20)
    _cyl(bm, (0, 0, 16.9), 4.2, 0.4, 1.2, 0, seg=20)
    return _finish(name, bm, [m["tank"]], col, loc, 0.0)


def haystack(col, m, name, loc, rnd):
    bm = bmesh.new()
    r = rnd.uniform(1.8, 2.6)
    _cyl(bm, (0, 0, 1.0), r, r * 0.95, 2.0, 0, seg=14)
    _cyl(bm, (0, 0, 2.0 + r * 0.55), r * 0.95, 0.15, r * 1.1, 0, seg=14)
    return _finish(name, bm, [m["straw"]], col, loc, rnd.uniform(0, 6.3))


def cow(col, m, name, loc, yaw, rnd, grazing=True):
    coat = rnd.choice(["cow_w", "cow_w", "cow_b", "cow_k"])
    bm = bmesh.new()
    _cube(bm, (0, 0, 1.0), (0.62, 1.6, 0.7), 0)                                 # body
    _cube(bm, (0, 0.55, 1.42), (0.42, 0.35, 0.22), 0)                           # hump (zebu)
    for x in (-0.22, 0.22):
        for y in (-0.6, 0.6):
            _cube(bm, (x, y, 0.33), (0.14, 0.14, 0.66), 0)
    hz, hy = (0.75, 1.0) if grazing else (1.3, 0.95)
    _cube(bm, (0, hy, hz), (0.32, 0.6, 0.34), 0)                                 # head
    for x in (-0.14, 0.14):
        _cube(bm, (x, hy - 0.15, hz + 0.28), (0.05, 0.05, 0.28), 1)              # horns
    _cube(bm, (0, -0.82, 0.85), (0.05, 0.05, 0.6), 0)                            # tail
    ob = _finish(name, bm, [m[coat], m["horn"]], col, loc, yaw)
    return ob


def bullock_cart(col, m, name, loc, yaw, rnd):
    bm = bmesh.new()
    _cube(bm, (0, -1.2, 1.3), (1.6, 2.6, 0.12), 0)                               # deck
    for x in (-0.78, 0.78):
        _cube(bm, (x, -1.2, 1.6), (0.06, 2.6, 0.5), 0)
    _cube(bm, (0, 1.1, 1.25), (0.12, 2.2, 0.1), 0)                               # shaft
    _cube(bm, (0, 2.2, 1.4), (1.6, 0.12, 0.1), 0)                                # yoke
    for x in (-0.92, 0.92):
        _cyl(bm, (x, -1.2, 0.85), 0.85, 0.85, 0.1, 1, seg=16, axis="x")
    _hull(bm, [(sx * 0.7, -1.2 + sy * 1.2, 1.4) for sx in (-1, 1) for sy in (-1, 1)] +
          [(sx * 0.5, -1.2 + sy * 1.1, 2.1) for sx in (-1, 1) for sy in (-1, 1)], 2)   # hay load
    ob = _finish(name, bm, [m["wood"], m["auto_k"], m["straw"]], col, loc, yaw)
    for k, x in enumerate((-0.55, 0.55)):
        c = Vector(loc) + Matrix.Rotation(yaw, 3, "Z") @ Vector((x, 3.1, 0))
        cow(col, m, f"{name}_ox{k}", (c.x, c.y, loc[2]), yaw, rnd, grazing=False)
    return ob


def auto_rickshaw(col, m, name, loc, yaw, scheme=0):
    body = m["auto_g"] if scheme == 0 else m["auto_k"]
    bm = bmesh.new()
    _hull(bm, [(sx * 0.65, y, z) for sx in (-1, 1) for (y, z) in ((-1.1, 0.35), (-1.1, 1.05), (0.9, 0.35),
                                                                  (0.95, 0.9), (1.25, 0.55))], 0)
    _hull(bm, [(sx * 0.7, y, z) for sx in (-1, 1) for (y, z) in ((-1.2, 1.0), (-1.2, 1.85), (0.75, 1.0),
                                                                 (0.85, 1.75), (0.4, 1.9))], 1)   # canopy
    _cube(bm, (0, -0.2, 1.3), (1.32, 1.4, 0.5), 2)                               # open sides (dark)
    _cube(bm, (0, 0.95, 1.45), (1.1, 0.03, 0.45), 2)                             # windscreen
    for x, y in ((0, 1.05), (-0.6, -0.75), (0.6, -0.75)):
        _cyl(bm, (x, y, 0.28), 0.28, 0.28, 0.14, 3, seg=12, axis="x")
    return _finish(name, bm, [body, m["auto_y"], m["auto_k"], m["tyre"]], col, loc, yaw)


def _clear(x, y, kd_roads, keep, r):
    import mathutils
    co, i, dist = kd_roads.find(Vector((x, y, 0)))
    if dist < r:
        return False
    return all((x - kx) ** 2 + (y - ky) ** 2 > (kr + r) ** 2 for kx, ky, kr in keep)


def _crop(name, rgb, rows):
    """crop colour with planted rows (object-space wave bands) so plots read as farmland from the air"""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = rows * 0.05
    wv.inputs["Distortion"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (rgb[0] * 0.55, rgb[1] * 0.55, rgb[2] * 0.55, 1)
    ramp.color_ramp.elements[1].color = (*rgb, 1)
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.65
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def fields(col, M, kd_roads, keep, ground_z, rnd, centre=(0, 0), radius=900, n=160, clear=28.0):
    """rectangular crop plots on flat ground, each with a darker bund; returns their discs"""
    crops = [_crop("crop_cane", (0.05, 0.19, 0.03), 2.2), _crop("crop_jowar", (0.20, 0.30, 0.04), 1.8),
             _crop("crop_ploughed", (0.15, 0.075, 0.035), 1.6), _crop("crop_mustard", (0.60, 0.42, 0.015), 2.4),
             _crop("crop_cotton", (0.13, 0.22, 0.07), 2.0), _crop("crop_wheat", (0.42, 0.30, 0.06), 2.2)]
    bund = _mat("crop_bund", (0.17, 0.11, 0.05), 0.95)
    g = bpy.data.collections.new("Fields")
    col.children.link(g)
    out = []
    tries = 0
    while len(out) < n and tries < n * 25:
        tries += 1
        ang = rnd.uniform(0, math.tau)
        r = math.sqrt(rnd.uniform(0.04, 1.0)) * radius
        x, y = centre[0] + r * math.cos(ang), centre[1] + r * math.sin(ang)
        w, d = rnd.uniform(40, 90), rnd.uniform(30, 70)
        rr = math.hypot(w, d) / 2
        if not _clear(x, y, kd_roads, keep + out, rr + clear):
            continue
        if any(abs(ground_z(x + sx * w / 2, y + sy * d / 2)) > 0.05 for sx in (-1, 0, 1) for sy in (-1, 0, 1)):
            continue
        yaw = rnd.choice([0.0, 0.0, math.pi / 2]) + rnd.uniform(-0.15, 0.15)
        mat = rnd.choice(crops)
        hc = 2.2 if mat.name == "crop_cane" else (0.9 if mat.name == "crop_jowar" else 0.08)   # cane stands tall
        bm = bmesh.new()
        _cube(bm, (0, 0, hc / 2), (w - 1.0, d - 1.0, hc), 0)
        _cube(bm, (0, 0, 0.03), (w + 1.6, d + 1.6, 0.06), 1)
        _finish(f"field{len(out)}", bm, [mat, bund], g, (x, y, 0.0), yaw)
        out.append((x, y, rr * 0.9))
    return out


def countryside(col, M, roads, keep_out, ground_z, seed=21, villages=None, n_fields=230, radius=950,
                cows=40):
    rnd = random.Random(seed)
    m = _mats()
    g = bpy.data.collections.new("Countryside")
    col.children.link(g)
    from mathutils import kdtree
    pts = [v for p in roads for v in p.p[::3]]
    kd = kdtree.KDTree(len(pts))
    for i, v in enumerate(pts):
        kd.insert(Vector((v.x, v.y, 0)), i)
    kd.balance()
    keep = list(keep_out)
    villages = villages if villages is not None else [(-225, -245), (245, 225), (-250, 235), (235, -255)]
    added = []
    for vi, (vx, vy) in enumerate(villages):
        # slide the village centre outwards until it clears every road and amenity
        for _ in range(12):
            if _clear(vx, vy, kd, keep, 70):
                break
            vx, vy = vx * 1.12, vy * 1.12
        else:
            continue
        gz = ground_z(vx, vy)
        temple(g, m, f"temple{vi}", (vx, vy, gz), rnd.uniform(0, 6.3))
        if vi % 2 == 0:
            water_tower(g, m, f"wtower{vi}", (vx + 28, vy - 22, ground_z(vx + 28, vy - 22)))
        placed = [(vx, vy, 6.0)]
        for h in range(rnd.randint(14, 20)):
            for _ in range(20):
                a, r = rnd.uniform(0, math.tau), rnd.uniform(12, 55)
                hx, hy = vx + r * math.cos(a), vy + r * math.sin(a)
                if all((hx - px) ** 2 + (hy - py) ** 2 > (pr + 6.5) ** 2 for px, py, pr in placed) and \
                        _clear(hx, hy, kd, keep, 14):
                    placed.append((hx, hy, 5.0))
                    house(g, m, f"house{vi}_{h}", (hx, hy, ground_z(hx, hy)),
                          math.atan2(vy - hy, vx - hx) + math.pi / 2 + rnd.uniform(-0.3, 0.3), rnd)
                    break
        for k in range(5):
            a, r = rnd.uniform(0, math.tau), rnd.uniform(60, 80)
            hx, hy = vx + r * math.cos(a), vy + r * math.sin(a)
            if _clear(hx, hy, kd, keep, 10):
                haystack(g, m, f"hay{vi}_{k}", (hx, hy, ground_z(hx, hy)), rnd)
        a = rnd.uniform(0, math.tau)
        cx, cy = vx + 75 * math.cos(a), vy + 75 * math.sin(a)
        if _clear(cx, cy, kd, keep, 12):
            bullock_cart(g, m, f"cart{vi}", (cx, cy, ground_z(cx, cy)), a + math.pi / 2, rnd)
        for k in range(rnd.randint(3, 5)):
            a, r = rnd.uniform(0, math.tau), rnd.uniform(25, 60)
            hx, hy = vx + r * math.cos(a), vy + r * math.sin(a)
            if all((hx - px) ** 2 + (hy - py) ** 2 > (pr + 3) ** 2 for px, py, pr in placed):
                cow(g, m, f"vcow{vi}_{k}", (hx, hy, ground_z(hx, hy)), rnd.uniform(0, 6.3), rnd, rnd.random() < 0.6)
        added.append((vx, vy, 75.0))
    keep += added
    fl = fields(g, M, kd, keep, ground_z, rnd, radius=radius, n=n_fields)
    # cows grazing in small herds on grass near the fields
    herds = 0
    tries = 0
    while herds < cows // 4 and tries < 400:
        tries += 1
        a, r = rnd.uniform(0, math.tau), rnd.uniform(70, radius * 0.8)
        hx, hy = r * math.cos(a), r * math.sin(a)
        if not _clear(hx, hy, kd, keep + fl, 30):
            continue
        for k in range(rnd.randint(3, 6)):
            cx, cy = hx + rnd.uniform(-12, 12), hy + rnd.uniform(-12, 12)
            cow(g, m, f"cow{herds}_{k}", (cx, cy, ground_z(cx, cy)), rnd.uniform(0, 6.3), rnd, rnd.random() < 0.7)
        herds += 1
    return added + fl


def dhaba_extras(col, sites, seed=5):
    """auto-rickshaws and a couple of cows by the dhabas. sites = [(origin, face_deg)]"""
    rnd = random.Random(seed)
    m = _mats()
    for i, (o, face) in enumerate(sites):
        f = math.radians(face)
        n = Vector((-math.cos(f), -math.sin(f), 0))
        t = Vector((-n.y, n.x, 0))
        base = Vector((o[0], o[1], 0))
        for k, (a, b) in enumerate(((-12.0, 6.0), (-8.5, 6.5))):
            p = base + t * a + n * b
            auto_rickshaw(col, m, f"auto{i}_{k}", (p.x, p.y, 0.04), math.atan2(n.y, n.x) + math.pi / 2 + 0.3 * k, k % 2)
        p = base + t * 23 + n * 28
        cow(col, m, f"dhabacow{i}", (p.x, p.y, 0.0), rnd.uniform(0, 6.3), rnd, True)
