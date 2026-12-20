"""Cave geometry: noisy limestone tunnels, chambers, stalactites, water, particles."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
from . import materials as M

def _frame_along(pts):
    """Parallel-transport frames along a polyline: returns (point, tangent, normal(up-ish), binormal)."""
    out = []
    up = Vector((0, 0, 1))
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]
        t = (b - a).normalized()
        side = t.cross(up).normalized()
        if side.length < 0.1: side = Vector((1, 0, 0))
        n = side.cross(t).normalized()
        out.append((p, t, n, side))
    return out

def resample(pts, step):
    pts = [Vector(p) for p in pts]
    # Catmull-Rom smooth then resample by arc length
    dense = []
    for i in range(len(pts) - 1):
        p0 = pts[max(0, i - 1)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(len(pts) - 1, i + 2)]
        for k in range(20):
            t = k / 20
            t2, t3 = t * t, t * t * t
            dense.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    dense.append(pts[-1])
    out = [dense[0]]; acc = 0
    for i in range(1, len(dense)):
        d = (dense[i] - dense[i - 1]).length; acc += d
        if acc >= step: out.append(dense[i]); acc = 0
    if (out[-1] - dense[-1]).length > step * 0.3: out.append(dense[-1])
    return out

def tunnel(pts, radius=2.0, width=1.0, height=1.0, seg=40, step=0.25, rough=1.0, floor=0.55, seed=1,
           radius_fn=None, wall_mat=None, floor_mat=None, name="Tunnel", stalactites=0, cap_ends=False):
    """Hollow rock tube along pts (normals point inward). radius_fn(s_norm) -> multiplier."""
    rnd = random.Random(seed)
    P = resample(pts, step)
    fr = _frame_along(P)
    bm = bmesh.new(); rings = []; floor_verts = set()
    off = Vector((rnd.random() * 100, rnd.random() * 100, rnd.random() * 100))
    total = len(fr)
    for i, (p, t, n, b) in enumerate(fr):
        s = i / max(1, total - 1)
        rm = radius * (radius_fn(s) if radius_fn else 1.0)
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            d = n * math.sin(a) * height + b * math.cos(a) * width
            q = p + d * rm
            # rock noise along the radial direction
            np_ = q * 0.55 + off
            h = noise.fractal(np_, 0.6, 2.1, 5) * 0.32 + noise.ridged_multi_fractal(q * 1.6 + off, 0.8, 2.0, 3, 1.0, 2.0) * 0.06
            r = rm * (1 + rough * h)
            q = p + d * r
            # flatten the floor (mud)
            zf = p.z - rm * floor
            isf = q.z < zf + 0.05
            if q.z < zf:
                q.z = zf + (q.z - zf) * 0.08 + noise.noise(q * 2.0 + off) * 0.03
            nv = bm.verts.new(q); ring.append(nv)
            if isf: floor_verts.add(nv)
        rings.append(ring)
    for i in range(len(rings) - 1):
        for j in range(seg):
            a, b_ = rings[i][j], rings[i][(j + 1) % seg]
            c, d = rings[i + 1][(j + 1) % seg], rings[i + 1][j]
            bm.faces.new((a, d, c, b_))   # inward-facing winding
    if cap_ends:
        bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))
    for f in bm.faces:
        if sum(1 for v in f.verts if v in floor_verts) >= 3: f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # make normals face inward (toward path)
    f0 = bm.faces[0]; c0 = f0.calc_center_median()
    if (fr[0][0] - c0).dot(f0.normal) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    me.materials.append(wall_mat or M.limestone())
    me.materials.append(floor_mat or M.mud())
    sm = ob.modifiers.new("ss", 'SUBSURF'); sm.levels = 1; sm.render_levels = 1
    if stalactites:
        add_stalactites(ob, stalactites, seed=seed + 3)
    ob["path"] = [tuple(p) for p in P]
    return ob

def add_stalactites(cave_ob, count, seed=1, size=(0.05, 0.6), mat=None):
    rnd = random.Random(seed)
    me = cave_ob.data
    ceil = [p for p in me.polygons if p.normal.z < -0.6]
    if not ceil: return []
    base = _cone_mesh()
    obs = []
    for k in range(count):
        p = rnd.choice(ceil)
        L = rnd.uniform(*size) * (rnd.random() ** 2 * 1.5 + 0.3)
        o = bpy.data.objects.new(f"Stal{k}", base); bpy.context.collection.objects.link(o)
        o.location = cave_ob.matrix_world @ p.center + Vector((0, 0, 0.02))
        o.scale = (L * 0.22, L * 0.22, L)
        o.rotation_euler = (rnd.uniform(-0.08, 0.08), rnd.uniform(-0.08, 0.08), rnd.random() * 6.28)
        obs.append(o)
    return obs

def _cone_mesh():
    me = bpy.data.meshes.get("StalMesh")
    if me: return me
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=10, radius1=1.0, radius2=0.02, depth=1.0)
    for v in bm.verts:
        v.co.z = -(v.co.z + 0.5)    # tip down, base at z=0
        v.co.x *= 1 + 0.25 * noise.noise(v.co * 3); v.co.y *= 1 + 0.25 * noise.noise(v.co * 3 + Vector((5, 5, 5)))
    me = bpy.data.meshes.new("StalMesh"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(M.limestone((0.55, 0.5, 0.42), wet=0.8, name="Flowstone"))
    return me

def chamber(center, size=(30, 24, 14), seed=5, rough=1.0, floor=0.35, mat=None, name="Chamber", stalactites=60):
    """Huge hollow rock chamber (inverted deformed sphere)."""
    rnd = random.Random(seed)
    off = Vector((rnd.random() * 50, rnd.random() * 50, rnd.random() * 50))
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
    c = Vector(center)
    for v in bm.verts:
        d = v.co.copy()
        q = Vector((d.x * size[0] / 2, d.y * size[1] / 2, d.z * size[2] / 2))
        h = noise.fractal(q * 0.12 + off, 0.6, 2.1, 6) * 0.22 + noise.ridged_multi_fractal(q * 0.35 + off, 0.8, 2.0, 3, 1.0, 2.0) * 0.05
        q *= (1 + rough * h)
        zf = -size[2] / 2 * floor
        if q.z < zf: q.z = zf + (q.z - zf) * 0.05 + noise.noise(q * 0.4 + off) * 0.25
        v.co = c + q
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    me.materials.append(mat or M.limestone(scale=0.4, name="LimestoneBig")); me.materials.append(M.mud())
    zfloor = c.z - size[2] / 2 * floor
    for p in me.polygons:
        if p.normal.z > 0.8 and p.center.z < zfloor + 1.2: p.material_index = 1
    sm = ob.modifiers.new("ss", 'SUBSURF'); sm.levels = 1; sm.render_levels = 1
    if stalactites: add_stalactites(ob, stalactites, seed=seed + 1, size=(0.3, 2.5))
    return ob

def water_plane(z, size=(40, 40), center=(0, 0), murk=0.0, color=(0.03, 0.05, 0.045), name="WaterSurf", speed=0.25, ripple=3.0):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=60, size=1)
    w = bpy.context.object; w.name = name
    w.scale = (size[0], size[1], 1); w.location = (center[0], center[1], z)
    w.data.materials.append(M.water_surface(color, murk=murk, anim_speed=speed, ripple_scale=ripple, name=name + "_mat"))
    return w

def water_volume(z_top, size=(40, 40, 10), center=(0, 0), kind="clear", name="WaterVol"):
    bpy.ops.mesh.primitive_cube_add(size=1)
    v = bpy.context.object; v.name = name
    v.scale = size; v.location = (center[0], center[1], z_top - size[2] / 2 - 0.005)
    if kind == "clear": v.data.materials.append(M.underwater_volume(name=name + "_m"))
    else: v.data.materials.append(M.murk_volume(name=name + "_m", color=(0.3, 0.2, 0.09), density=0.6 if kind == "murk" else 0.25))
    return v

def particles(center, size, count=500, seed=3, radius=(0.002, 0.008), color=(0.8, 0.8, 0.75), drift=(0.02, 0.03, 0.01), dur=20, name="Particles", glow=0.0):
    """Suspended specks; one object of many tiny islands, drifted as a whole + per-speck noise."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    for k in range(count):
        r = rnd.uniform(*radius)
        p = Vector((rnd.uniform(-0.5, 0.5) * size[0], rnd.uniform(-0.5, 0.5) * size[1], rnd.uniform(-0.5, 0.5) * size[2]))
        res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
        bmesh.ops.translate(bm, verts=res['verts'], vec=p)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    ob.location = center
    me.materials.append(M.plain(color, rough=0.4, emit=color if glow else None, estr=glow, name=f"Speck_{glow}"))
    sc = bpy.context.scene
    ob.keyframe_insert("location", frame=1)
    ob.location = Vector(center) + Vector(drift) * dur; ob.keyframe_insert("location", frame=1 + dur * sc.render.fps)
    from .core import fcurves_of
    for fc in fcurves_of(ob.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        m = fc.modifiers.new('NOISE'); m.scale = 40; m.strength = 0.05
    try: ob.visible_shadow = False
    except Exception: pass
    return ob

def guideline(pts, radius=0.004, name="Guideline", color=(0.85, 0.85, 0.8)):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 1
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    ob = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(ob)
    cu.materials.append(M.plain(color, rough=0.6, name="LineWhite"))
    return ob

def rock(loc, size=1.0, seed=1, mat=None, squash=0.7, name="Rock"):
    rnd = random.Random(seed)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    off = Vector((rnd.random() * 30, rnd.random() * 30, rnd.random() * 30))
    for v in bm.verts:
        h = noise.fractal(v.co * 1.2 + off, 0.6, 2.0, 4) * 0.35
        v.co *= (1 + h); v.co.z *= squash
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    ob.location = loc; ob.scale = (size, size * rnd.uniform(0.7, 1.3), size); ob.rotation_euler.z = rnd.random() * 6.28
    me.materials.append(mat or M.limestone())
    sm = ob.modifiers.new("ss", 'SUBSURF'); sm.levels = 1; sm.render_levels = 1
    return ob
