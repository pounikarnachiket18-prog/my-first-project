"""Exterior sets and props: karst terrain, forest, football field, bicycles, camp (tents, floodlights,
hoses, crowds), cave mouth, ambulances, stretchers, masks, clouds, birds."""
import bpy, bmesh, math, os, random
from mathutils import Vector, noise, Matrix
from . import materials as M, core


def _ob(name, me, mat=None, loc=(0, 0, 0)):
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    ob.location = loc
    if mat is not None and not me.materials: me.materials.append(mat)
    return ob


def _bm_to(name, bm, mat=None, smooth=True, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return _ob(name, me, mat, loc)


def _cyl(bm, a, b, r, seg=10):
    """Add a cylinder between points a and b into bmesh bm."""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    if L < 1e-6: return
    m = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    m.translation = (a + b) / 2
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=L, matrix=m)


# ---------------------------------------------------------------- terrain
def karst_height_fn(towers, seed=1, base=6.0, rough=1.0, valley=None):
    """Return h(x, y): steep-sided limestone towers on a rolling base.
    towers: list of (x, y, height, radius). valley: (x, y, r) flattened area."""
    off = Vector((seed * 13.1, seed * 7.7, seed * 3.3))
    def h(x, y):
        p = Vector((x, y, 0))
        z = noise.fractal(p * 0.004 + off, 0.55, 2.0, 5) * base * rough
        for tx, ty, th, tr in towers:
            d = math.hypot(x - tx, y - ty)
            w = noise.noise(Vector((x, y, 0)) * 0.01 + off + Vector((tx, ty, 0)) * 0.001) * 0.35
            k = d / (tr * (1 + w))
            z += th / (1 + k ** 4)            # plateau with steep flanks
        z += noise.ridged_multi_fractal(p * 0.012 + off, 0.9, 2.0, 4, 1.0, 2.0) * 6.0 * rough * min(1.0, z / 60.0 + 0.1)
        if valley:
            vx, vy, vr = valley; d = math.hypot(x - vx, y - vy)
            f = max(0.0, min(1.0, (d - vr) / (vr * 1.5)))
            f = f * f * (3 - 2 * f)
            z = z * f + (noise.noise(p * 0.02 + off) * 0.4) * (1 - f)
        return z
    return h


def terrain(hfn, size=(1600, 1600), center=(0, 0), res=220, mat=None, name="Terrain"):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=res, y_segments=res, size=0.5)
    for v in bm.verts:
        x = center[0] + v.co.x * size[0]; y = center[1] + v.co.y * size[1]
        v.co = Vector((x, y, hfn(x, y)))
    ob = _bm_to(name, bm, mat or M.terrain_mat())
    return ob


# ---------------------------------------------------------------- vegetation
def _tree_mesh(kind, seed, sub=2):
    rnd = random.Random(seed)
    name = f"Tree_{kind}_{seed}_{sub}"
    if name in bpy.data.meshes: return bpy.data.meshes[name]
    bm = bmesh.new()
    if kind == "broad":
        H = rnd.uniform(0.35, 0.5)
        _cyl(bm, (0, 0, 0), (0, 0, H + 0.1), 0.04, 7)
        # a crown of many small, flattened leaf clumps (not a few big balls): broken silhouette, sky gaps, layered depth
        for k in range(rnd.randint(13, 18)):
            a = rnd.random() * 6.28; rr = rnd.uniform(0.0, 0.36) ** 0.8
            c = Vector((math.cos(a) * rr, math.sin(a) * rr, H + 0.16 + rnd.uniform(-0.1, 0.24) - rr * 0.35))
            r = rnd.uniform(0.12, 0.22)
            m = Matrix.Translation(c) @ Matrix.Rotation(rnd.uniform(-0.4, 0.4), 4, 'X') @ Matrix.Diagonal((1.15, 1.0, 0.62, 1))
            bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r, matrix=m)
    elif kind == "tall":
        H = rnd.uniform(0.9, 1.2)
        _cyl(bm, (0, 0, 0), (0, 0, H), 0.03, 7)
        for k in range(3):
            c = Vector((rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), H - k * 0.17))
            m = Matrix.Translation(c) @ Matrix.Diagonal((1, 1, 0.5, 1))
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.26 - k * 0.03, matrix=m)
    else:  # palm-ish / bamboo clump
        for k in range(5):
            a = rnd.random() * 6.28; lean = Vector((math.cos(a) * 0.15, math.sin(a) * 0.15, 0))
            top = Vector((0, 0, rnd.uniform(0.7, 1.0))) + lean
            _cyl(bm, (0, 0, 0), top, 0.012, 5)
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.12, matrix=Matrix.Translation(top) @ Matrix.Diagonal((1.3, 1.3, 0.5, 1)))
    off = Vector((seed, seed * 2, 0)); bm.normal_update()
    for v in bm.verts:
        if v.co.z > 0.25:
            v.co += Vector((noise.noise(v.co * 6 + off), noise.noise(v.co * 6 + off + Vector((3, 0, 0))), noise.noise(v.co * 6 + off + Vector((0, 3, 0))))) * 0.06
            if kind == "broad": v.co += v.normal * (noise.noise(v.co * 22 + off) * 0.045 + noise.noise(v.co * 55 + off) * 0.018 * (sub - 1))   # leafy lumps on each clump
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
        p.material_index = 0 if p.center.z > 0.3 or kind == "bamboo" and p.center.z > 0.5 else 1
    lc = [(0.03, 0.085, 0.018), (0.045, 0.11, 0.022), (0.055, 0.1, 0.02), (0.035, 0.095, 0.03)][seed % 4]
    me.materials.append(M.leaves(lc if kind != "bamboo" else (0.08, 0.15, 0.035)))
    me.materials.append(M.plain((0.07, 0.05, 0.035), rough=0.9, name="Bark"))
    return me


def forest(hfn, count, region, seed=1, scale=(8, 16), max_slope=0.9, avoid=None, kinds=("broad", "broad", "broad", "broad", "broad"), name="Tree", sub=2):
    """Scatter linked-duplicate trees over terrain height fn within region (x0, x1, y0, y1)."""
    rnd = random.Random(seed)
    meshes = [_tree_mesh(k, seed * 10 + i, sub) for i, k in enumerate(kinds)]
    obs = []
    tries = 0
    while len(obs) < count and tries < count * 6:
        tries += 1
        x = rnd.uniform(region[0], region[1]); y = rnd.uniform(region[2], region[3])
        if avoid and avoid(x, y): continue
        z = hfn(x, y)
        e = 1.0
        if abs(hfn(x + e, y) - z) > max_slope * 1.5 or abs(hfn(x, y + e) - z) > max_slope * 1.5: continue
        me = rnd.choice(meshes)
        o = _ob(f"{name}{len(obs)}", me, loc=(x, y, z - 0.3))
        s = rnd.uniform(*scale); o.scale = (s, s, s * rnd.uniform(0.85, 1.2)); o.rotation_euler.z = rnd.random() * 6.28
        obs.append(o)
    return obs


def jungle(hfn, region, seed=1, trees=14, shrubs=60, ferns=80, grass=0, rocks=10, avoid=None, focus=None, radius=None,
           tree_scale=(2.2, 3.4), name="PH", far=False):
    """Photoreal Poly Haven vegetation scattered over hfn inside region (x0, x1, y0, y1).
    focus/radius: keep items within `radius` of focus (x, y) (the part of the set the camera sees closely).
    Returns list of tree objects (for sway)."""
    from . import ph
    if not ph.available(): return []
    rnd = random.Random(seed)
    col = bpy.data.collections.new(name + "Veg"); bpy.context.scene.collection.children.link(col)
    T = [o for a in ("island_tree_01", "island_tree_02", "island_tree_03") for o in ph.pick(a, ("LOD1",))] if trees else []
    if (far or os.environ.get("R_FARTREES", "1") == "1") and T: T = [ph.far_lod(o) for o in T]  # full trees cost ~20 s per sample on CPU
    S = ph.pick("shrub_02", ("LOD0",)) + ph.pick("shrub_04", ("LOD0", "LOD1"))[:4]
    Fn = ph.pick("fern_02", ())
    Gr = ph.pick("grass_medium_01", ("large_", "mid_"), ("LOD0", "LOD2", "tiny_"))
    R = ph.pick("rock_moss_set_01", ()) + ph.pick("rock_moss_set_02", ())
    def spot(tries=40):
        for _ in range(tries):
            if focus is not None and radius:
                a = rnd.random() * 6.283; d = radius * math.sqrt(rnd.random())
                x, y = focus[0] + math.cos(a) * d, focus[1] + math.sin(a) * d
            else:
                x, y = rnd.uniform(region[0], region[1]), rnd.uniform(region[2], region[3])
            if not (region[0] <= x <= region[1] and region[2] <= y <= region[3]): continue
            if avoid and avoid(x, y): continue
            return x, y, hfn(x, y)
        return None
    trees_out = []
    for lst, n, sc, sink, tilt in ((T, trees, tree_scale, 0.15, 0.06), (S, shrubs, (0.9, 2.2), 0.1, 0.1), (Fn, ferns, (1.6, 3.2), 0.05, 0.15),
                                   (Gr, grass, (2.5, 4.0), 0.02, 0.1), (R, rocks, (0.25, 0.9), 0.0, 0.2)):
        if not lst: continue
        for i in range(n):
            p = spot()
            if p is None: continue
            x, y, z = p; s_ = rnd.uniform(*sc)
            o = ph.place(rnd.choice(lst), (x, y, z - sink * s_), rnd.random() * 6.283, s_, col=col,
                         tilt=(rnd.uniform(-tilt, tilt), rnd.uniform(-tilt, tilt)))
            if lst is T: trees_out.append(o)
            elif lst is not R:
                try: o.visible_shadow = False        # ground cover: shadow casting costs more than it shows
                except Exception: pass
    return trees_out


def rock_face_wall(cliff, x_range=(-36, 36), z_range=(-1, 30), step=(11, 9), scale=(2.4, 3.4), avoid=None, seed=9,
                   tint=(0.78, 0.8, 0.76), sat=0.35, name="RockFace"):
    """Clad a procedural cliff with scanned rock-face meshes (real relief, real texture), placed by ray-casting onto the cliff.
    avoid(x, zmin, zmax, half_width) -> True to skip a placement (e.g. the cave mouth)."""
    from . import ph
    if not ph.available(): return []
    rnd = random.Random(seed)
    col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(col)
    src = ph.pick("rock_face_01", ()) + ph.pick("rock_face_02", ())
    for o in src:
        o.data.materials[0] = ph.tinted(o.data.materials[0], sat=sat, mult=tint) if o.data.materials[0] and "_t" not in o.data.materials[0].name else o.data.materials[0]
    if os.environ.get("R_FARROCKS") == "1": src = [ph.far_lod(o, 0.3) for o in src]  # 30k-poly scans x ~40 cost ~25 s a frame in wide camp shots
    inv = cliff.matrix_world.inverted(); out = []
    z = z_range[0]
    while z < z_range[1]:
        x = x_range[0] + rnd.uniform(0, step[0] * 0.5)
        while x < x_range[1]:
            s_ = rnd.uniform(*scale); so = rnd.choice(src)
            bb = [Vector(c) for c in so.bound_box]; w = (max(c.x for c in bb) - min(c.x for c in bb)) * s_ / 2
            zmin = z + min(c.z for c in bb) * s_; zmax = z + max(c.z for c in bb) * s_
            xx = x + rnd.uniform(-1.5, 1.5); zz = z + rnd.uniform(-1.0, 1.0)
            if not (avoid and avoid(xx, zmin, zmax, w)):
                o_l = inv @ Vector((xx, -80, zz + 2)); d = (inv.to_3x3() @ Vector((0, 1, 0))).normalized()
                hit, loc, nrm, _ = cliff.ray_cast(o_l, d)
                if hit:
                    wl = cliff.matrix_world @ loc
                    depth = (max(c.y for c in bb) - min(c.y for c in bb)) * s_
                    o = ph.place(so, (xx, wl.y - depth * 0.25, zz), math.radians(rnd.uniform(-20, 20)), s_, col=col,
                                 tilt=(math.radians(rnd.uniform(-6, 6)), math.radians(rnd.uniform(-8, 8))))
                    o.scale = (s_, s_ * 0.7, s_ * rnd.uniform(0.9, 1.15))
                    if rnd.random() < 0.5: o.scale.x *= -1
                    out.append(o)
            x += step[0] * rnd.uniform(0.75, 1.0)
        z += step[1] * rnd.uniform(0.8, 1.0)
    return out


def ledge_plants(ob, count=120, seed=5, min_z=0.8, up=0.45, scale=(0.8, 2.0), name="LedgeVeg"):
    """Ferns and shrubs growing on the upward-facing ledges of a cliff mesh."""
    from . import ph
    if not ph.available(): return []
    rnd = random.Random(seed)
    col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(col)
    src = ph.pick("shrub_02", ("LOD0",)) + ph.pick("fern_02", ()) + ph.pick("grass_medium_01", ("large_", "mid_"), ("LOD0", "LOD2", "tiny_"))
    mw = ob.matrix_world; cands = [p for p in ob.data.polygons if p.normal.z > up and (mw @ p.center).z > min_z]
    out = []
    for i in range(min(count, len(cands))):
        p = rnd.choice(cands); c = mw @ p.center
        out.append(ph.place(rnd.choice(src), c - Vector((0, 0, 0.05)), rnd.random() * 6.283, rnd.uniform(*scale), col=col,
                            tilt=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3))))
    return out


def sway(objs, amp=1.5, rate=0.4, seed=0):
    """Gentle wind sway via noise modifiers on rotation."""
    for i, o in enumerate(objs):
        o.rotation_euler.x = 0.0
        o.keyframe_insert("rotation_euler", index=0, frame=1)
        o.keyframe_insert("rotation_euler", index=1, frame=1)
        for fc in core.fcurves_of(o.animation_data.action):
            if fc.data_path == "rotation_euler" and fc.array_index in (0, 1):
                m = fc.modifiers.new('NOISE'); m.scale = 12 / rate; m.strength = math.radians(amp); m.phase = seed + i * 3.7


# ---------------------------------------------------------------- field / road / bikes
def football_field(center=(0, 0, 0), size=(64, 42), name="Field"):
    cx, cy, cz = center
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=40, y_segments=30, size=0.5)
    for v in bm.verts:
        v.co.x *= size[0] * 1.6; v.co.y *= size[1] * 1.6
        v.co.z = noise.noise(v.co * 0.05) * 0.15
    P = M._photo()
    g = _bm_to(name, bm, P.grass_ground() if P else M.grass((0.11, 0.21, 0.045)), loc=center)
    line = M.plain((0.75, 0.75, 0.72), rough=0.8, name="Chalk")
    bm = bmesh.new()
    W, Hh = size[0] / 2, size[1] / 2; t = 0.06
    def strip(a, b):
        a, b = Vector(a), Vector(b); d = (b - a); n = Vector((-d.y, d.x, 0)).normalized() * t
        vs = [bm.verts.new(p) for p in (a - n, b - n, b + n, a + n)]; bm.faces.new(vs)
    z = 0.17
    for a, b in (((-W, -Hh, z), (W, -Hh, z)), ((W, -Hh, z), (W, Hh, z)), ((W, Hh, z), (-W, Hh, z)), ((-W, Hh, z), (-W, -Hh, z)), ((0, -Hh, z), (0, Hh, z))):
        strip(a, b)
    for k in range(32):
        a0, a1 = k / 32 * 6.283, (k + 1) / 32 * 6.283
        strip((math.cos(a0) * 7, math.sin(a0) * 7, z), (math.cos(a1) * 7, math.sin(a1) * 7, z))
    lines = _bm_to(name + "Lines", bm, line, smooth=False, loc=center)
    post = M.plain((0.85, 0.85, 0.82), rough=0.4, name="GoalPost")
    for sx in (-1, 1):
        bm = bmesh.new()
        x = sx * W
        for y in (-3.66, 3.66): _cyl(bm, (x, y, 0), (x, y, 2.44), 0.06)
        _cyl(bm, (x, -3.66, 2.44), (x, 3.66, 2.44), 0.06)
        _bm_to(f"Goal{sx}", bm, post, loc=center)
    return g


def dirt_road(pts, width=4.0, name="Road", z_fn=None):
    """Flat ribbon along a polyline, dusty laterite colour."""
    from .cave import resample
    P = resample([Vector(p) for p in pts], 1.0)
    bm = bmesh.new(); prev = None
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        n = Vector((-d.y, d.x, 0)) * width / 2
        a, b = p - n, p + n
        if z_fn: a.z = z_fn(a.x, a.y) + 0.05; b.z = z_fn(b.x, b.y) + 0.05
        va, vb = bm.verts.new(a), bm.verts.new(b)
        if prev: bm.faces.new((prev[0], va, vb, prev[1]))
        prev = (va, vb)
    g = M.G(name + "Mat"); co = g.coord("Object")
    col = g.ramp(g.noise(0.4, 6, 0.6, co).outputs['Fac'], [(0.35, (0.24, 0.12, 0.06)), (0.65, (0.36, 0.2, 0.1))])
    b = g.bsdf(Roughness=0.95); g.l(col.outputs[0], b.inputs['Base Color'])
    bump = g.n("ShaderNodeBump", i_Strength=0.4); g.l(g.noise(8, 6, 0.7, co).outputs['Fac'], bump.inputs['Height']); g.l(bump.outputs[0], b.inputs['Normal'])
    return _bm_to(name, bm, g.done(b))


def bicycle(loc=(0, 0, 0), rot_z=0.0, color=(0.6, 0.05, 0.04), name="Bike", lying=False):
    """Simple kid's mountain bike. Returns (root_empty, [wheel_front, wheel_rear])."""
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
    root.location = loc; root.rotation_euler.z = rot_z
    R = 0.31
    frame = M.plain(color, rough=0.35, coat=0.6, name=f"BikePaint{color}")
    black = M.plain((0.015, 0.015, 0.015), rough=0.7, name="Rubber")
    metal = M.plain((0.6, 0.6, 0.62), rough=0.3, metal=1.0, name="Chrome")
    rear, front = Vector((-0.5, 0, R)), Vector((0.5, 0, R))
    bb = Vector((-0.05, 0, R - 0.02)); seat = Vector((-0.17, 0, 0.82)); head = Vector((0.36, 0, 0.84))
    bm = bmesh.new()
    for a, b in ((bb, seat), (bb, head), (seat, head + Vector((0, 0, -0.06))), (rear, bb), (rear, seat + Vector((0.02, 0, -0.1))), (head, front)):
        for sy in ((0,) if (a, b) not in ((rear, bb), (rear, seat + Vector((0.02, 0, -0.1)))) else (-0.04, 0.04)):
            _cyl(bm, a + Vector((0, sy, 0)), b + Vector((0, sy, 0)), 0.018, 8)
    fr = _bm_to(name + "Frame", bm, frame); fr.parent = root
    bm = bmesh.new()
    _cyl(bm, head, head + Vector((-0.04, 0, 0.12)), 0.014, 8)
    _cyl(bm, head + Vector((-0.04, -0.28, 0.12)), head + Vector((-0.04, 0.28, 0.12)), 0.012, 8)
    _cyl(bm, seat, seat + Vector((0, 0, 0.07)), 0.012, 8)
    mt = _bm_to(name + "Bars", bm, metal); mt.parent = root
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(seat + Vector((0, 0, 0.09))) @ Matrix.Diagonal((0.24, 0.1, 0.04, 1)))
    for sy in (-0.3, 0.3):
        _cyl(bm, head + Vector((-0.04, sy, 0.12)), head + Vector((-0.04, sy * 0.8, 0.12)), 0.02, 8)
    sd = _bm_to(name + "Seat", bm, black); sd.parent = root
    wheels = []
    for c, nm in ((front, "F"), (rear, "R")):
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, segments=1, radius=0.01)  # placeholder (cleared below)
        bm.clear()
        # tyre
        tm = Matrix.Rotation(math.pi / 2, 4, 'X')
        tor = bpy.data.meshes.get("TyreMesh")
        if tor is None:
            bm2 = bmesh.new()
            segs, ring = 32, 8
            verts = []
            for i in range(segs):
                a = i / segs * 6.283
                row = []
                for j in range(ring):
                    b_ = j / ring * 6.283
                    rr = R - 0.025 + 0.025 * math.cos(b_)
                    row.append(bm2.verts.new((rr * math.cos(a), 0.025 * math.sin(b_), rr * math.sin(a))))
                verts.append(row)
            for i in range(segs):
                for j in range(ring):
                    bm2.faces.new((verts[i][j], verts[(i + 1) % segs][j], verts[(i + 1) % segs][(j + 1) % ring], verts[i][(j + 1) % ring]))
            # spokes + hub
            for k in range(12):
                a = k / 12 * 6.283
                _cyl(bm2, (0, 0, 0), (math.cos(a) * (R - 0.04), 0, math.sin(a) * (R - 0.04)), 0.0025, 4)
            _cyl(bm2, (0, -0.04, 0), (0, 0.04, 0), 0.02, 8)
            tor = bpy.data.meshes.new("TyreMesh"); bm2.to_mesh(tor); bm2.free()
            for p in tor.polygons: p.use_smooth = True
            tor.materials.append(black)
        bm.free()
        w = _ob(name + "Wheel" + nm, tor, loc=c); w.parent = root
        wheels.append(w)
    if lying:
        root.rotation_euler = (math.radians(84), 0, rot_z)
    return root, wheels


def spin_wheels(wheels, t0, t1, speed):
    """speed in m/s -> wheel rotation about local Y."""
    F = core.secs
    for w in wheels:
        w.rotation_euler.y = 0; w.keyframe_insert("rotation_euler", index=1, frame=F(t0))
        w.rotation_euler.y = speed * (t1 - t0) / 0.31; w.keyframe_insert("rotation_euler", index=1, frame=F(t1))
        core.smooth_all(w, 'LINEAR')


# ---------------------------------------------------------------- camp
def canopy_tent(loc, size=(3.0, 3.0), height=2.4, color=(0.85, 0.85, 0.82), rot_z=0.0, name="Tent", walls=False):
    bm = bmesh.new(); w, d = size[0] / 2, size[1] / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            _cyl(bm, (sx * w, sy * d, 0), (sx * w, sy * d, height), 0.025, 6)
    poles = _bm_to(name + "Poles", bm, M.plain((0.55, 0.55, 0.57), rough=0.35, metal=0.8, name="TentPole"), loc=loc)
    bm = bmesh.new()
    v = [bm.verts.new((sx * w * 1.04, sy * d * 1.04, height)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    top = bm.verts.new((0, 0, height + 0.7))
    for i in range(4): bm.faces.new((v[i], v[(i + 1) % 4], top))
    for i in range(4):   # valance
        a, b = v[i], v[(i + 1) % 4]
        a2 = bm.verts.new(a.co - Vector((0, 0, 0.22))); b2 = bm.verts.new(b.co - Vector((0, 0, 0.22)))
        bm.faces.new((a, a2, b2, b))
    if walls:
        for i in (1, 2, 3):
            a, b = v[i], v[(i + 1) % 4]
            a2 = bm.verts.new(Vector((a.co.x, a.co.y, 0))); b2 = bm.verts.new(Vector((b.co.x, b.co.y, 0)))
            bm.faces.new((a, a2, b2, b))
    cl = M.cloth(color, name=f"Tarp{color}", rough=0.7, sheen=0.1, weave=40)
    roof = _bm_to(name, bm, cl, smooth=False, loc=loc)
    for o in (poles, roof): o.rotation_euler.z = rot_z
    roof.data.materials[0].use_backface_culling = False
    return roof


def floodlight(loc, target, energy=4000, color=(1.0, 0.93, 0.82), spot=60, name="Flood", pole=True):
    bm = bmesh.new()
    if pole: _cyl(bm, (0, 0, -loc[2]), (0, 0, 0), 0.04, 6)
    _bm_to(name + "Pole", bm, M.plain((0.2, 0.2, 0.2), rough=0.5, name="FloodPole"), loc=loc)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((0.5, 0.12, 0.35, 1)))
    head = _bm_to(name + "Head", bm, M.plain((0.1, 0.1, 0.1), rough=0.4, name="FloodBody"), smooth=False, loc=loc)
    core.aim(head, target)
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.21, matrix=Matrix.Diagonal((1.0, 0.7, 1, 1)))
    face = _bm_to(name + "Face", bm, M.emission(color, 60, name="FloodGlow"), loc=loc)
    face.parent = head; face.location = (0, 0, -0.065); face.rotation_euler = (math.pi, 0, 0)
    sp = core.light('SPOT', loc, energy, color=color, spot=spot, blend=0.5, size=0.3, target=target, name=name + "Light")
    return sp


def hose(pts, radius=0.05, color=(0.06, 0.06, 0.07), name="Hose"):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 3
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    ob = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(ob)
    cu.materials.append(M.plain(color, rough=0.45, name=f"HoseMat{color}"))
    return ob


_PONCHO = [(0.02, 0.2, 0.55), (0.75, 0.55, 0.05), (0.8, 0.25, 0.05), (0.1, 0.35, 0.12), (0.5, 0.05, 0.06),
           (0.04, 0.04, 0.05), (0.55, 0.55, 0.52), (0.05, 0.12, 0.3), (0.35, 0.28, 0.18)]


def _figure_mesh(variant):
    nm = f"Fig{variant}"
    if nm in bpy.data.meshes: return bpy.data.meshes[nm]
    rnd = random.Random(variant)
    bm = bmesh.new()
    # legs, body (poncho cone), head, helmet/hat
    for sy in (-0.09, 0.09): _cyl(bm, (0, sy, 0), (0, sy, 0.8), 0.07, 6)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.3, radius2=0.14, depth=0.75,
                          matrix=Matrix.Translation((0, 0, 1.12)))
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=7, radius=0.11, matrix=Matrix.Translation((0, 0, 1.6)))
    if rnd.random() < 0.6:
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=5, radius=0.13, matrix=Matrix.Translation((0, 0, 1.66)) @ Matrix.Diagonal((1, 1, 0.65, 1)))
    me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
        z = p.center.z
        p.material_index = 0 if z < 0.78 else (1 if z < 1.5 else (2 if z < 1.64 else 3))
    return me


def crowd(center, region, count, seed=1, colors=None, skin=(0.30, 0.17, 0.09), helmets=False, scale=(0.95, 1.05), hfn=None, name="Crowd"):
    """Cheap far-distance people. region: (half_w, half_d). Returns objects."""
    import os
    if os.environ.get("CHAR_STYLE", "mh") != "proc":
        from . import crowd_mh
        lib = crowd_mh.library(n=min(8, max(3, count // 2)), seed=seed, helmets=helmets, colors=colors)
        rnd = random.Random(seed); obs = []
        for i in range(count):
            x = center[0] + rnd.uniform(-region[0], region[0]); y = center[1] + rnd.uniform(-region[1], region[1])
            z = hfn(x, y) if hfn else center[2]
            o = _ob(f"{name}{i}", lib[i % len(lib)], loc=(x, y, z))
            s = rnd.uniform(*scale); o.scale = (s, s, s); o.rotation_euler.z = rnd.random() * 6.28
            obs.append(o)
        return obs
    rnd = random.Random(seed); obs = []
    pants = M.plain((0.04, 0.04, 0.05), rough=0.8, name="FigPants")
    sk = M.plain(skin, rough=0.5, name="FigSkin")
    for i in range(count):
        x = center[0] + rnd.uniform(-region[0], region[0]); y = center[1] + rnd.uniform(-region[1], region[1])
        z = hfn(x, y) if hfn else center[2]
        base = _figure_mesh(rnd.randint(0, 5))
        me = base.copy()
        col = rnd.choice(colors or _PONCHO)
        me.materials.append(pants); me.materials.append(M.cloth(col, name=f"Poncho{col}", rough=0.6, sheen=0.1, weave=30))
        me.materials.append(sk)
        hat = (0.9, 0.75, 0.05) if helmets and rnd.random() < 0.7 else (0.85, 0.85, 0.82) if helmets else rnd.choice([(0.03, 0.03, 0.03), (0.8, 0.8, 0.78), col])
        me.materials.append(M.plain(hat, rough=0.4, name=f"Hat{hat}"))
        o = _ob(f"{name}{i}", me, loc=(x, y, z))
        s = rnd.uniform(*scale); o.scale = (s, s, s); o.rotation_euler.z = rnd.random() * 6.28
        obs.append(o)
    return obs


def crowd_mill(obs, t0, t1, step=0.6, seed=0):
    """Small random drifts/turns so a crowd is never frozen."""
    rnd = random.Random(seed); F = core.secs
    for o in obs:
        p0 = o.location.copy(); r0 = o.rotation_euler.z
        n = max(2, int((t1 - t0) / 2.0) + 1)
        for k in range(n):
            t = t0 + (t1 - t0) * k / (n - 1)
            o.location = p0 + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * step * (k > 0)
            o.rotation_euler.z = r0 + rnd.uniform(-0.6, 0.6) * (k > 0)
            o.keyframe_insert("location", frame=F(t)); o.keyframe_insert("rotation_euler", index=2, frame=F(t))
        o.location = p0


def walker_path(o, t0, t1, pts, bob=0.04):
    F = core.secs; n = len(pts)
    for k, p in enumerate(pts):
        t = t0 + (t1 - t0) * k / (n - 1)
        o.location = p; o.keyframe_insert("location", frame=F(t))
        if k < n - 1:
            d = Vector(pts[k + 1]) - Vector(p); o.rotation_euler.z = math.atan2(d.y, d.x) - math.pi / 2
            o.keyframe_insert("rotation_euler", index=2, frame=F(t))
    core.smooth_all(o, 'LINEAR')


# ---------------------------------------------------------------- cave mouth
def cliff_with_mouth(center=(0, 0, 0), size=(60, 34), opening=(5.0, 4.0), depth=3.0, seed=7, res=150, name="Cliff"):
    """Vertical limestone face (normal -Y) with a funnelled opening at local (0, 0, opening_h/2).
    The opening leads +Y into a tunnel the caller adds starting at y = depth."""
    rnd = random.Random(seed); off = Vector((rnd.random() * 40, rnd.random() * 40, rnd.random() * 40))
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=res, y_segments=res // 2, size=0.5)
    ow, oh = opening
    kill = []
    for v in bm.verts:
        x = v.co.x * size[0]; z = (v.co.y + 0.5) * size[1] - 2.0
        e = math.hypot(x / ow, (z - oh * 0.5) / (oh * 0.55)) if z > 0 else abs(x / ow)
        y = noise.fractal(Vector((x, z, 0)) * 0.08 + off, 0.6, 2.0, 6) * 2.2 + noise.ridged_multi_fractal(Vector((x, z, 0)) * 0.2 + off, 0.8, 2.0, 3, 1.0, 2.0) * 0.6
        y += (x / size[0]) ** 2 * 18 + max(0, z - size[1] * 0.6) * 0.5     # wraps back at the sides / slopes back up top
        if e < 2.2:
            f = (2.2 - max(e, 1.0)) / 1.2
            y += depth * f * f
        v.co = Vector((x, y, z))
        if e < 0.92 and z > -0.5: kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    P = M._photo()
    ob = _bm_to(name, bm, P.cliff_rock() if P else M.limestone((0.34, 0.32, 0.28), wet=0.4, scale=0.5, name="CliffRock"), loc=center)
    sm = ob.modifiers.new("ss", 'SUBSURF'); sm.levels = sm.render_levels = 1
    return ob


# ---------------------------------------------------------------- vehicles & rescue props
def ambulance(loc, rot_z=0.0, name="Ambulance", strobe=(0.0, 30.0)):
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
    root.location = loc; root.rotation_euler.z = rot_z
    white = M.plain((0.8, 0.8, 0.78), rough=0.3, coat=0.5, name="AmbWhite")
    glass = M.plain((0.015, 0.02, 0.025), rough=0.04, coat=1.0, name="AmbGlass")
    frost = M.plain((0.55, 0.57, 0.58), rough=0.25, coat=0.5, name="AmbFrost")
    black = M.plain((0.015, 0.015, 0.015), rough=0.7, name="Rubber")
    trim = M.plain((0.05, 0.05, 0.055), rough=0.5, name="AmbTrim")
    chrome = M.plain((0.6, 0.6, 0.62), rough=0.2, metal=1.0, name="AmbRim")
    def part(nm, bm, mat, smooth=False):
        o = _bm_to(name + nm, bm, mat, smooth=smooth); o.parent = root; return o
    def box(bm, c, d):
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal((d[0], d[1], d[2], 1)))
    def quad(bm, pts, y):
        bm.faces.new([bm.verts.new((x, y, z)) for x, z in pts])
    # high-roof van body: side profile extruded across the width, edges rounded
    prof = [(-2.6, 0.32), (2.6, 0.32), (2.6, 0.95), (2.5, 1.22), (1.95, 1.45), (1.25, 2.38), (1.05, 2.45), (-2.6, 2.45)]
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, -0.95, z)) for x, z in prof])
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)], vec=(0, 1.9, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.07, segments=3, affect='EDGES')
    part("Body", bm, white)
    # windscreen (follows the sloped front), cab side windows, frosted rear windows
    n = Vector((0.93, 0, 0.7)).normalized() * 0.012
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(Vector(v) + n) for v in ((1.3, -0.82, 2.3), (1.9, -0.82, 1.52), (1.9, 0.82, 1.52), (1.3, 0.82, 2.3))])
    for sy in (-1, 1):
        y = sy * 0.962
        quad(bm, [(0.95, 1.52), (1.85, 1.52), (1.3, 2.25), (0.95, 2.25)][::sy], y)
    part("Glass", bm, glass)
    bm = bmesh.new()
    for sy in (-1, 1):
        quad(bm, [(-1.6, 1.75), (-0.3, 1.75), (-0.3, 2.22), (-1.6, 2.22)][::sy], sy * 0.962)
    for sy in (-1, 1):   # rear door windows
        bm.faces.new([bm.verts.new((-2.612, sy * y0, z)) for y0, z in ((0.1, 1.75), (0.75, 1.75), (0.75, 2.2), (0.1, 2.2))][::-sy])
    part("Frost", bm, frost)
    # red/orange livery band and door seams
    bm = bmesh.new(); box(bm, (-0.02, 0, 1.06), (5.2, 1.94, 0.2)); box(bm, (-0.6, 0, 1.3), (4.0, 1.935, 0.06))
    part("Stripe", bm, M.plain((0.62, 0.05, 0.03), rough=0.35, coat=0.4, name="AmbRed"))
    bm = bmesh.new()
    for x in (0.9, -0.15, -1.0): box(bm, (x, 0, 1.35), (0.012, 1.928, 1.9))
    box(bm, (-2.6, 0, 1.38), (0.03, 0.012, 1.95))
    part("Seams", bm, trim)
    # bumpers, grille, lamps, mirrors
    bm = bmesh.new(); box(bm, (2.62, 0, 0.45), (0.14, 1.96, 0.22)); box(bm, (-2.63, 0, 0.45), (0.14, 1.96, 0.22))
    box(bm, (2.6, 0, 0.75), (0.04, 1.1, 0.26))
    for sy in (-1, 1): box(bm, (1.62, sy * 1.06, 1.72), (0.06, 0.16, 0.22)); box(bm, (1.6, sy * 0.99, 1.62), (0.03, 0.1, 0.03))
    part("Trim", bm, trim)
    bm = bmesh.new()
    for sy in (-1, 1): box(bm, (2.605, sy * 0.72, 0.95), (0.04, 0.3, 0.14))
    part("Head", bm, M.plain((0.9, 0.9, 0.85), emit=(1.0, 0.95, 0.85), estr=2.0, name="AmbHeadlamp"))
    bm = bmesh.new()
    for sy in (-1, 1): box(bm, (-2.615, sy * 0.86, 1.1), (0.03, 0.12, 0.45))
    part("Tail", bm, M.plain((0.5, 0.02, 0.02), emit=(1.0, 0.05, 0.03), estr=0.6, name="AmbTail"))
    # wheels: arch shadow, tyre, rim, hub
    for x in (-1.65, 1.75):
        for sy in (-1, 1):
            bm = bmesh.new(); _cyl(bm, (x, sy * 0.955, 0.38), (x, sy * 0.965, 0.38), 0.47, 24); part("Arch", bm, trim)
            bm = bmesh.new(); _cyl(bm, (x, sy * 0.76, 0.37), (x, sy * 0.99, 0.37), 0.37, 24)
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.04, segments=2, affect='EDGES'); part("Wheel", bm, black, smooth=True)
            bm = bmesh.new(); _cyl(bm, (x, sy * 0.99, 0.37), (x, sy * 1.0, 0.37), 0.21, 20); part("Rim", bm, chrome)
    bars = []
    for y, col in ((-0.4, (1.0, 0.05, 0.03)), (0.4, (0.1, 0.25, 1.0))):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0.85, y, 2.56)) @ Matrix.Diagonal((0.28, 0.7, 0.13, 1)))
        mat = M.emission(col, 30.0, name=f"Strobe{col}")
        o = _bm_to(name + "Bar", bm, mat.copy(), smooth=False); o.parent = root; bars.append(o)
        lt = core.light('POINT', (0.85, y, 2.85), 300, color=col, size=0.2, name=name + "Strobe"); lt.parent = root
        # flash: alternate on/off
        F = core.secs; ph = 0 if y < 0 else 0.25
        t = strobe[0]
        em = o.data.materials[0].node_tree.nodes["Emission"].inputs[1]
        while t < strobe[1]:
            for tt, on in ((t + ph, 1), (t + ph + 0.2, 0)):
                lt.data.energy = 300 * on; lt.data.keyframe_insert("energy", frame=F(tt))
                em.default_value = 30 * on + 0.5; em.keyframe_insert("default_value", frame=F(tt))
            t += 0.5
        for a in (lt.data.animation_data.action, o.data.materials[0].node_tree.animation_data.action):
            for fc in core.fcurves_of(a):
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    return root


def sked_stretcher(loc, rot_z=0.0, name="Sked"):
    """Orange plastic rescue stretcher wrapped around a small body."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=1.0, matrix=Matrix.Diagonal((0.85, 0.24, 0.17, 1)))
    for v in bm.verts:
        if v.co.z > 0.1: v.co.z = 0.1 + (v.co.z - 0.1) * 0.4
    ob = _bm_to(name, bm, M.plain((0.8, 0.25, 0.03), rough=0.4, coat=0.3, name="SkedOrange"), loc=loc)
    ob.rotation_euler.z = rot_z
    bm = bmesh.new()
    for x in (-0.5, -0.15, 0.2, 0.5):
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((x, 0, 0.12)) @ Matrix.Diagonal((0.05, 0.52, 0.03, 1)))
    st = _bm_to(name + "Straps", bm, M.plain((0.05, 0.05, 0.06), rough=0.7, name="Webbing"), smooth=False)
    st.parent = ob
    return ob


def scuba_tank(loc, rot=(0, 0, 0), color=(0.75, 0.75, 0.72), name="Tank"):
    bm = bmesh.new(); _cyl(bm, (0, 0, 0), (0, 0, 0.62), 0.09, 14)
    bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=7, radius=0.09, matrix=Matrix.Translation((0, 0, 0.62)))
    _cyl(bm, (0, 0, 0.7), (0, 0, 0.78), 0.02, 8)
    ob = _bm_to(name, bm, M.plain(color, rough=0.35, coat=0.4, name=f"TankPaint{color}"), loc=loc)
    ob.rotation_euler = rot
    return ob


def full_face_mask(name="Mask"):
    """Positive-pressure full-face mask: clear visor + black rubber skirt + head straps. Origin at face centre, facing -Y."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.0, matrix=Matrix.Diagonal((0.085, 0.07, 0.115, 1)))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 0.01], context='VERTS')
    for v in bm.verts: v.co.y -= 0.03
    visor = _bm_to(name + "Visor", bm, M.plain((0.85, 0.9, 0.95), rough=0.08, alpha=0.1, name="FFMGlass"))
    bm = bmesh.new()
    segs = 28; rows = []
    for k in range(3):
        row = []
        for i in range(segs):
            a = i / segs * 6.283
            s = 1.0 + 0.12 * k
            row.append(bm.verts.new((math.cos(a) * 0.088 * s, -0.03 + k * 0.012, math.sin(a) * 0.118 * s)))
        rows.append(row)
    for k in range(2):
        for i in range(segs):
            bm.faces.new((rows[k][i], rows[k][(i + 1) % segs], rows[k + 1][(i + 1) % segs], rows[k + 1][i]))
    _cyl(bm, (0, -0.1, -0.06), (0, -0.13, -0.06), 0.025, 10)   # regulator
    skirt = _bm_to(name + "Skirt", bm, M.plain((0.015, 0.015, 0.018), rough=0.5, name="MaskRubber"))
    skirt.parent = visor
    bm = bmesh.new()
    for z in (0.06, -0.04):
        segs = 20; prev = None
        pts = [Vector((math.cos(a) * 0.1, 0.02 + math.sin(a) * 0.1, z)) for a in [i / segs * math.pi for i in range(segs + 1)]]
        for a, b in zip(pts, pts[1:]): _cyl(bm, a, b, 0.006, 5)
    st = _bm_to(name + "Straps", bm, M.plain((0.02, 0.02, 0.025), rough=0.6, name="MaskStrap")); st.parent = visor
    return visor


def foil_blanket(loc, size=(0.9, 0.7), seed=1, rot=(0, 0, 0), name="Foil"):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=24, y_segments=18, size=0.5)
    off = Vector((seed, seed, seed))
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]
        v.co.z = noise.fractal(v.co * 9 + off, 0.6, 2.0, 3) * 0.05 - (v.co.x ** 2 + v.co.y ** 2) * 0.6
    ob = _bm_to(name, bm, M.plain((0.95, 0.72, 0.3), rough=0.6, metal=0.85, name="FoilGold"), smooth=False, loc=loc)
    ob.rotation_euler = rot
    return ob


def drill_rig(loc, height=9.0, name="Rig"):
    bm = bmesh.new(); s = 1.2
    for sx in (-1, 1):
        for sy in (-1, 1):
            _cyl(bm, (sx * s, sy * s, 0), (sx * 0.25, sy * 0.25, height), 0.06, 6)
    for k in range(1, 6):
        z = height * k / 6; f = 1 - (1 - 0.25 / s) * k / 6
        c = [(sx * s * f, sy * s * f, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4): _cyl(bm, c[i], c[(i + 1) % 4], 0.035, 5)
    _cyl(bm, (0, 0, 0), (0, 0, height + 0.5), 0.1, 8)
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((2.4, 0, 0.8)) @ Matrix.Diagonal((2.4, 1.6, 1.6, 1)))
    return _bm_to(name, bm, M.plain((0.75, 0.5, 0.05), rough=0.5, name="RigYellow"), smooth=False, loc=loc)


def string_lights(pts, count=20, color=(1.0, 0.85, 0.6), strength=40, lights_every=5, energy=60, name="Bulb"):
    from .cave import resample
    P = [Vector(p) for p in pts]
    L = sum((b - a).length for a, b in zip(P, P[1:])); Q = resample(P, max(0.1, L / count))
    mat = M.emission(color, strength, name=f"BulbGlow{color}")
    cu = hose([tuple(p) for p in P], radius=0.006, color=(0.02, 0.02, 0.02), name=name + "Wire")
    for i, p in enumerate(Q):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=0.035)
        _bm_to(f"{name}{i}", bm, mat, loc=p - Vector((0, 0, 0.04)))
        if i % lights_every == 0:
            core.light('POINT', p - Vector((0, 0, 0.1)), energy, color=color, size=0.05, name=f"{name}L{i}")


# ---------------------------------------------------------------- sky / weather
def cloud_layer(z, size=4000, color=(0.45, 0.47, 0.5), cover=0.55, scale=0.0016, speed=(30.0, 6.0), dur=10.0, darkness=0.0, name="Clouds"):
    """Alpha cloud deck: noise threshold, scrolled over time."""
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2)
    ob = _bm_to(name, bm, None, smooth=False, loc=(0, 0, z))
    g = M.G(name + "Mat", blend='BLENDED')
    geo = g.n("ShaderNodeNewGeometry")
    mp = g.n("ShaderNodeMapping"); g.l(geo.outputs['Position'], mp.inputs['Vector']); mp.name = "CLOUD_MAP"
    nz = g.noise(1.0, 8, 0.62, mp.outputs[0]); mp.inputs['Scale'].default_value = (scale, scale, scale)
    a = g.ramp(nz.outputs['Fac'], [(1 - cover - 0.05, (0.0,) * 3), (1 - cover + 0.18, (1.0,) * 3)])
    sh = g.ramp(g.noise(3.0, 4, 0.6, mp.outputs[0]).outputs['Fac'], [(0.3, tuple(c * (0.55 - darkness * 0.3) for c in color)), (0.75, color)])
    b = g.bsdf(Roughness=1.0); g.l(sh.outputs[0], b.inputs['Base Color']); b.inputs['Emission Strength'].default_value = 0.0
    tr = g.n("ShaderNodeBsdfTransparent")
    mix = g.n("ShaderNodeMixShader"); g.l(a.outputs[0], mix.inputs[0]); g.l(tr.outputs[0], mix.inputs[1]); g.l(b.outputs[0], mix.inputs[2])
    m = g.done(mix); ob.data.materials.append(m)
    try: m.use_backface_culling = False
    except Exception: pass
    F = core.secs; loc = mp.inputs['Location']
    loc.default_value = (0, 0, 0); loc.keyframe_insert("default_value", frame=F(0))
    loc.default_value = (speed[0] * dur * scale * 0 + speed[0] * dur, speed[1] * dur, dur * 0.8); loc.keyframe_insert("default_value", frame=F(dur))
    for fc in core.fcurves_of(m.node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    ob.visible_shadow = True
    return ob


def birds(count, start, end, t0, t1, seed=1, spread=8.0, size=0.35, name="Bird"):
    rnd = random.Random(seed); F = core.secs
    me = bpy.data.meshes.get("BirdMesh")
    if me is None:
        bm = bmesh.new()
        vs = [bm.verts.new(p) for p in ((0, 0, 0), (-1, 0.3, 0.15), (0, 0.15, 0), (1, 0.3, 0.15))]
        bm.faces.new((vs[0], vs[1], vs[2])); bm.faces.new((vs[0], vs[2], vs[3]))
        me = bpy.data.meshes.new("BirdMesh"); bm.to_mesh(me); bm.free()
        me.materials.append(M.plain((0.02, 0.02, 0.02), rough=0.8, name="BirdMat"))
    obs = []
    S, E = Vector(start), Vector(end)
    for i in range(count):
        o = _ob(f"{name}{i}", me); s = size * rnd.uniform(0.8, 1.2); o.scale = (s, s, s)
        off = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 0.3))) * spread
        d = (E - S); o.rotation_euler.z = math.atan2(d.y, d.x) - math.pi / 2
        o.location = S + off; o.keyframe_insert("location", frame=F(t0))
        o.location = E + off; o.keyframe_insert("location", frame=F(t1))
        core.smooth_all(o, 'LINEAR')
        # flap: z-scale oscillation
        t = t0; ph = rnd.random() * 0.3
        while t < t1:
            o.scale.z = s * 2.5; o.keyframe_insert("scale", index=2, frame=F(t + ph))
            o.scale.z = -s * 2.0; o.keyframe_insert("scale", index=2, frame=F(t + ph + 0.15))
            t += 0.3
        obs.append(o)
    return obs


def rain_sheet(loc, size=(400, 300), rot_z=0.0, dur=10.0, density=0.35, color=(0.55, 0.58, 0.62), name="RainSheet", fine=1.0, glow=0.6):
    """Distant curtain of rain: vertical plane with streaky alpha scrolling downward."""
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], 0, (v.co.y + 0.5) * size[1]))
    ob = _bm_to(name, bm, None, smooth=False, loc=loc); ob.rotation_euler.z = rot_z
    g = M.G(name + "Mat", blend='BLENDED')
    tc = g.n("ShaderNodeTexCoord"); mp = g.n("ShaderNodeMapping"); g.l(tc.outputs['Object'], mp.inputs['Vector'])
    mp.inputs['Scale'].default_value = (0.9 * fine, 1.0 * fine, 0.011 * fine)
    nz = g.noise(3.0, 3, 0.5, mp.outputs[0])
    streak = g.ramp(nz.outputs['Fac'], [(0.6, (0.0,) * 3), (0.74, (1.0,) * 3)])
    # fade at the top and bottom and the sides, and overall density
    gen = g.n("ShaderNodeSeparateXYZ"); g.l(tc.outputs['Generated'], gen.inputs[0])
    vz = g.ramp(gen.outputs['Z'], [(0.0, (0.3,) * 3), (0.25, (1.0,) * 3), (0.85, (1.0,) * 3), (1.0, (0.0,) * 3)])
    hx = g.ramp(gen.outputs['X'], [(0.0, (0.0,) * 3), (0.25, (1.0,) * 3), (0.75, (1.0,) * 3), (1.0, (0.0,) * 3)])
    m1 = g.n("ShaderNodeMath", operation='MULTIPLY'); g.l(streak.outputs[0], m1.inputs[0]); g.l(vz.outputs[0], m1.inputs[1])
    m2 = g.n("ShaderNodeMath", operation='MULTIPLY'); g.l(m1.outputs[0], m2.inputs[0]); g.l(hx.outputs[0], m2.inputs[1])
    m3 = g.n("ShaderNodeMath", operation='MULTIPLY'); g.l(m2.outputs[0], m3.inputs[0]); m3.inputs[1].default_value = density
    em = g.n("ShaderNodeEmission"); em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = glow
    tr = g.n("ShaderNodeBsdfTransparent")
    mix = g.n("ShaderNodeMixShader"); g.l(m3.outputs[0], mix.inputs[0]); g.l(tr.outputs[0], mix.inputs[1]); g.l(em.outputs[0], mix.inputs[2])
    m = g.done(mix); ob.data.materials.append(m)
    try: m.use_backface_culling = False
    except Exception: pass
    F = core.secs; L = mp.inputs['Location']
    L.default_value = (0, 0, 0); L.keyframe_insert("default_value", frame=F(0))
    L.default_value = (0, 0, dur * 0.165 * fine); L.keyframe_insert("default_value", frame=F(dur))
    for fc in core.fcurves_of(m.node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    ob.visible_shadow = False
    return ob
