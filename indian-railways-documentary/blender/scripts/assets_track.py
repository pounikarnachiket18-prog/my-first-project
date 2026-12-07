"""Track, ballast, OHE, axle-counter cabinet, rail-mounted axle detector, cable, signal."""
import math
import random
import bpy
from mathutils import Vector
from lib_core import (M, GAUGE, RAIL_H, RAIL_TOP, RAIL_Y, SLEEPER_TOP, box, cyl, mesh_obj,
                      extrude_profile, join, link, principled, empty)

SLEEPER_PITCH = 0.60


# ---------------------------------------------------------------- rail
def rail_profile():
    """Approximate UIC-60 cross-section (y, z) with z = 0 at rail foot."""
    h = RAIL_H
    pts = [(-0.075, 0.0), (0.075, 0.0), (0.075, 0.010), (0.030, 0.022), (0.0085, 0.040),
           (0.0085, h - 0.052), (0.020, h - 0.044), (0.036, h - 0.036), (0.036, h - 0.006),
           (0.030, h), (-0.030, h), (-0.036, h - 0.006), (-0.036, h - 0.036), (-0.020, h - 0.044),
           (-0.0085, h - 0.052), (-0.0085, 0.040), (-0.030, 0.022), (-0.075, 0.010)]
    return pts


def rails(x0, x1, y=0.0, coll=None, name="rail"):
    objs = []
    base = RAIL_TOP - RAIL_H
    for side in (-1, 1):
        yc = y + side * RAIL_Y
        pts = [(yc + py, base + pz) for py, pz in rail_profile()]
        r = extrude_profile(f"{name}_{side}", pts, x0, x1, M.rail, coll)
        # bright worn running band on the head
        hb = box(f"{name}_head_{side}", (x1 - x0, 0.046, 0.004), ((x0 + x1) / 2, yc - side * 0.006, RAIL_TOP - 0.0015),
                 M.railhead, coll=coll)
        objs += [r, hb]
    return objs


# ---------------------------------------------------------------- sleepers
def sleeper_unit(name="sleeper", coll=None):
    """One PSC broad-gauge sleeper (2.75 m) with pads and elastic rail clips, origin at x=0."""
    L, wb, wt, h = 2.75, 0.25, 0.16, 0.21
    z0, z1 = SLEEPER_TOP - h, SLEEPER_TOP
    v = [(-wb / 2, -L / 2, z0), (wb / 2, -L / 2, z0), (wb / 2, L / 2, z0), (-wb / 2, L / 2, z0),
         (-wt / 2, -L / 2, z1), (wt / 2, -L / 2, z1), (wt / 2, L / 2, z1), (-wt / 2, L / 2, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    s = mesh_obj(name, v, f, M.concrete, coll=coll)
    bv = s.modifiers.new("bev", "BEVEL")
    bv.width = 0.012
    bv.segments = 2
    parts = [s]
    for side in (-1, 1):
        yc = side * RAIL_Y
        parts.append(box(name + "_pad", (0.16, 0.17, 0.01), (0, yc, SLEEPER_TOP + 0.005), M.pad, coll=coll))
        for dy in (-1, 1):
            # ERC clip: a bent steel bar approximated by two short cylinders + insert
            yy = yc + dy * 0.095
            parts.append(box(name + "_insert", (0.06, 0.05, 0.05), (0, yy, SLEEPER_TOP + 0.02), M.clip,
                             bevel=0.008, coll=coll))
            parts.append(cyl(name + "_clipA", 0.0105, 0.13, (0, yy - dy * 0.015, SLEEPER_TOP + 0.045),
                             (0, math.radians(90), 0), M.clip, 10, coll))
            parts.append(cyl(name + "_clipB", 0.0105, 0.07, (0.055, yy - dy * 0.03, SLEEPER_TOP + 0.035),
                             (math.radians(90), 0, 0), M.clip, 10, coll))
            parts.append(cyl(name + "_clipC", 0.0105, 0.07, (-0.055, yy - dy * 0.03, SLEEPER_TOP + 0.035),
                             (math.radians(90), 0, 0), M.clip, 10, coll))
    o = join(parts, name)
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def sleepers(x0, x1, y=0.0, coll=None, name="sleepers"):
    u = sleeper_unit(name, coll)
    n = int((x1 - x0) / SLEEPER_PITCH)
    u.location = (x0 + SLEEPER_PITCH / 2, y, 0)
    a = u.modifiers.new("arr", "ARRAY")
    a.count = n
    a.use_relative_offset = False
    a.use_constant_offset = True
    a.constant_offset_displace = (SLEEPER_PITCH, 0, 0)
    return u


# ---------------------------------------------------------------- ballast
def ballast_bed(x0, x1, y=0.0, coll=None, name="ballast", top=-0.06):
    pts = [(-4.6, -0.75), (-1.85, top), (1.85, top), (4.6, -0.75)]
    pts = [(y + a, b) for a, b in pts] + [(y + 4.6, -0.8), (y - 4.6, -0.8)]
    return extrude_profile(name, pts, x0, x1, M.ballast, coll)


_ROCKS = None


def rock_collection(n=8, seed=3):
    global _ROCKS
    if _ROCKS:
        return _ROCKS
    rc = bpy.data.collections.new("rocks")
    bpy.context.scene.collection.children.link(rc)
    rnd = random.Random(seed)
    import bmesh
    for i in range(n):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.5)
        for v in bm.verts:
            v.co.x *= rnd.uniform(0.7, 1.25)
            v.co.y *= rnd.uniform(0.7, 1.2)
            v.co.z *= rnd.uniform(0.45, 0.8)
            v.co += Vector((rnd.uniform(-.12, .12), rnd.uniform(-.12, .12), rnd.uniform(-.08, .08)))
        me = bpy.data.meshes.new(f"rock{i}")
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(f"rock{i}", me)
        me.materials.append(M.rock)
        rc.objects.link(o)
    lc = bpy.context.view_layer.layer_collection.children.get("rocks")
    if lc:
        lc.exclude = True
    _ROCKS = rc
    return rc


def rock_scatter(x0, x1, y=0.0, count=40000, size=0.065, coll=None, name="rockscatter", top=-0.06,
                 width=4.2, seed=1):
    """Instance rocks over the ballast top + shoulders between x0 and x1."""
    rc = rock_collection()
    # emitter follows the ballast surface
    prof = [(-width, -0.75 + (4.6 - width) * 0.25), (-1.85, top), (1.85, top), (width, -0.75 + (4.6 - width) * 0.25)]
    nx = max(2, int((x1 - x0) / 0.5))
    verts, faces = [], []
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        for py, pz in prof:
            verts.append((x, y + py, pz + 0.01))
    np_ = len(prof)
    for i in range(nx):
        for k in range(np_ - 1):
            a = i * np_ + k
            faces.append((a, a + np_, a + np_ + 1, a + 1))
    em = mesh_obj(name, verts, faces, M.ballast, coll=coll)
    ps = em.modifiers.new("ps", "PARTICLE_SYSTEM").particle_system
    st = ps.settings
    st.type = "HAIR"
    st.use_advanced_hair = True
    st.count = count
    st.hair_length = 1.0
    st.render_type = "COLLECTION"
    st.instance_collection = rc
    st.use_collection_pick_random = True
    st.particle_size = size
    st.size_random = 0.6
    st.use_rotations = True
    st.rotation_mode = "OB_Z"
    st.phase_factor_random = 2.0
    st.rotation_factor_random = 1.0
    st.use_emit_random = True
    st.emit_from = "FACE"
    ps.seed = seed
    em.show_instancer_for_render = True
    return em


def track_section(x0, x1, y=0.0, coll=None, rocks=True, rock_x=None, rock_count=40000, name="trk"):
    objs = rails(x0, x1, y, coll, name + "_rail")
    objs.append(sleepers(x0, x1, y, coll, name + "_slp"))
    objs.append(ballast_bed(x0, x1, y, coll, name + "_bal"))
    if rocks:
        rx0, rx1 = rock_x or (x0, x1)
        objs.append(rock_scatter(rx0, rx1, y, rock_count, coll=coll, name=name + "_rocks"))
    return objs


# ---------------------------------------------------------------- OHE
def ohe_mast(x, y_mast, track_y=0.0, coll=None, name="mast", side=1):
    """Cantilever OHE mast standing at y_mast; bracket reaches over track at track_y."""
    parts = []
    H = 9.0
    # BFB mast: two flanges + web
    parts.append(box(name + "_f1", (0.15, 0.012, H), (x, y_mast - 0.075, H / 2 - 0.8), M.mast))
    parts.append(box(name + "_f2", (0.15, 0.012, H), (x, y_mast + 0.075, H / 2 - 0.8), M.mast))
    parts.append(box(name + "_w", (0.012, 0.15, H), (x, y_mast, H / 2 - 0.8), M.mast))
    parts.append(box(name + "_base", (0.6, 0.6, 0.5), (x, y_mast, -0.55), M.concrete))
    dy = track_y - y_mast
    L = abs(dy) + 0.8
    sgn = 1 if dy > 0 else -1
    zc, zm = RAIL_TOP + 5.6, RAIL_TOP + 7.0
    # stay tube (upper) and bracket tube (lower)
    for z, nm in ((zm, "_stay"), (zc + 0.3, "_brk")):
        c = cyl(name + nm, 0.03, L, (x, y_mast + sgn * L / 2, z), (math.radians(90), 0, 0), M.mast, 12)
        parts.append(c)
    # diagonal
    d = Vector((0, sgn * (L - 0.4), zm - zc - 0.3))
    c = cyl(name + "_diag", 0.025, d.length, (x, y_mast + d.y / 2, zc + 0.3 + d.z / 2),
            (math.atan2(d.y, d.z) * -1, 0, 0), M.mast, 12)
    parts.append(c)
    for z in (zm, zc + 0.3):
        parts.append(cyl(name + "_ins", 0.07, 0.5, (x, y_mast + sgn * 0.45, z), (math.radians(90), 0, 0),
                         M.insulator, 16))
    # registration arm drop + dropper
    parts.append(cyl(name + "_drop", 0.012, 1.4, (x, track_y, zc + 0.7), (0, 0, 0), M.wire, 8))
    o = join(parts, name)
    if coll:
        for c in o.users_collection:
            c.objects.unlink(o)
        coll.objects.link(o)
    return o


def ohe_wires(x0, x1, track_y=0.0, coll=None, name="ohe"):
    zc, zm = RAIL_TOP + 5.6, RAIL_TOP + 7.0
    L = x1 - x0
    a = cyl(name + "_contact", 0.0075, L, ((x0 + x1) / 2, track_y, zc), (0, math.radians(90), 0), M.wire, 8, coll)
    b = cyl(name + "_messenger", 0.0065, L, ((x0 + x1) / 2, track_y, zc + 1.4), (0, math.radians(90), 0), M.wire, 8, coll)
    return [a, b]


def ohe_line(x0, x1, track_y=0.0, mast_y=-4.2, spacing=54.0, coll=None, name="ohe"):
    objs = ohe_wires(x0, x1, track_y, coll, name)
    x = x0 + 10
    i = 0
    while x < x1:
        objs.append(ohe_mast(x, mast_y, track_y, coll, f"{name}_mast{i}"))
        x += spacing
        i += 1
    return objs


# ---------------------------------------------------------------- cabinet
def axle_cabinet(loc=(0, 0, 0), coll=None, name="cabinet", rot_z=0.0):
    """Stainless trackside junction/electronics box on a post and concrete plinth."""
    root = empty(name, loc, coll)
    root.rotation_euler = (0, 0, rot_z)
    W, D, H = 0.46, 0.34, 0.56
    zb = 0.62               # box bottom
    parts = []
    parts.append(box(name + "_plinth", (0.62, 0.62, 0.95), (0, 0, -0.395), M.concrete, bevel=0.02))
    parts.append(box(name + "_post", (0.20, 0.20, zb - 0.06), (0, 0, 0.08 + (zb - 0.08) / 2 - 0.02), M.steel,
                     bevel=0.006))
    parts.append(box(name + "_flange", (0.30, 0.30, 0.012), (0, 0, 0.086), M.steel, bevel=0.003))
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(cyl(name + "_bolt", 0.012, 0.03, (sx * 0.12, sy * 0.12, 0.1), mat=M.steel_dark, verts=6))
    parts.append(box(name + "_body", (W, D, H), (0, 0, zb + H / 2), M.steel, bevel=0.008))
    # sloped hood roof (gable along x)
    hw, hd, hz = W / 2 + 0.03, D / 2 + 0.05, zb + H
    v = [(-hw, -hd, hz), (hw, -hd, hz), (hw, hd, hz), (-hw, hd, hz), (-hw, 0, hz + 0.09), (hw, 0, hz + 0.09)]
    f = [(0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]
    roof = mesh_obj(name + "_roof", v, f, M.steel)
    sol = roof.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.006
    parts.append(roof)
    # door on -y face (front), with seam, hinge, latch, louvres
    fy = -D / 2 - 0.004
    parts.append(box(name + "_door", (W - 0.04, 0.006, H - 0.05), (0, fy, zb + H / 2), M.steel, bevel=0.003))
    parts.append(box(name + "_hinge", (0.018, 0.02, H - 0.1), (-W / 2 + 0.01, fy - 0.004, zb + H / 2), M.steel_dark))
    parts.append(box(name + "_latch", (0.05, 0.03, 0.09), (W / 2 - 0.06, fy - 0.012, zb + H * 0.45), M.steel_dark,
                     bevel=0.004))
    parts.append(cyl(name + "_latchring", 0.012, 0.03, (W / 2 - 0.06, fy - 0.03, zb + H * 0.45 - 0.04),
                     (math.radians(90), 0, 0), M.steel_dark, 12))
    for i in range(3):
        z = zb + H * 0.78 - i * 0.03
        parts.append(box(name + "_louvre", (0.09, 0.012, 0.012), (-0.08, fy - 0.006, z), M.steel_dark, bevel=0.003))
        z2 = zb + H * 0.22 - i * 0.03
        parts.append(box(name + "_louvre", (0.09, 0.012, 0.012), (-0.08, fy - 0.006, z2), M.steel_dark, bevel=0.003))
    # side louvres (+x)
    for i in range(3):
        parts.append(box(name + "_slouvre", (0.012, 0.09, 0.012), (W / 2 + 0.006, 0, zb + H * 0.7 - i * 0.03),
                         M.steel_dark, bevel=0.003))
    # small ID plate
    parts.append(box(name + "_plate", (0.10, 0.004, 0.05), (0.07, fy - 0.004, zb + H * 0.83), M.label))
    # cable gland under the box
    parts.append(cyl(name + "_gland", 0.028, 0.06, (0.0, -0.13, 0.32), mat=M.black_plastic, verts=16))
    body = join(parts, name + "_geo")
    for p in body.data.polygons:
        p.use_smooth = False
    body.parent = root
    return root


# ---------------------------------------------------------------- axle detector
def axle_detector(x, y_track=0.0, side=-1, coll=None, name="detector"):
    """Rail-mounted wheel sensor: field-side head + gauge-side head clamped through the rail web.

    side=-1 mounts on the rail at y = y_track - RAIL_Y (near rail for a camera at -y).
    Returns (root, field_head_world_position).
    """
    yr = y_track + side * RAIL_Y
    root = empty(name, (x, yr, 0), coll)
    parts = []
    zt = RAIL_TOP - 0.045           # heads stay 45 mm below the running surface
    for s, L, nm in ((side, 0.24, "_field"), (-side, 0.20, "_gauge")):
        yc = s * (0.036 + 0.004 + 0.035)
        parts.append(box(name + nm, (L, 0.07, 0.10), (0, yc, zt - 0.05), M.black_plastic, bevel=0.01))
        # sensing face (slightly different shade) + label
        parts.append(box(name + nm + "_face", (L * 0.8, 0.072, 0.02), (0, yc, zt - 0.01), M.steel_dark, bevel=0.004))
    parts.append(box(name + "_label", (0.06, 0.002, 0.025), (0.05, side * (0.036 + 0.004 + 0.071), zt - 0.07), M.label))
    # clamp yoke under rail foot
    zf = RAIL_TOP - RAIL_H - 0.012
    parts.append(box(name + "_yoke", (0.07, 0.26, 0.016), (0, 0, zf), M.steel_dark, bevel=0.003))
    for s in (-1, 1):
        parts.append(box(name + "_arm", (0.07, 0.016, 0.12), (0, s * 0.125, zf + 0.06), M.steel_dark, bevel=0.003))
        parts.append(cyl(name + "_bolt", 0.009, 0.25, (0.0, 0, RAIL_TOP - 0.11), (math.radians(90), 0, 0), M.steel_dark,
                         10))
    # cable gland on the field head end
    parts.append(cyl(name + "_gland", 0.018, 0.05, (-0.13, side * 0.075, zt - 0.06), (0, math.radians(90), 0),
                     M.steel_dark, 14))
    geo = join(parts, name + "_geo")
    for p in geo.data.polygons:
        p.use_smooth = False
    geo.parent = root
    gland = Vector((x - 0.16, yr + side * 0.075, zt - 0.06))
    return root, gland


def cable(points, r=0.011, mat=None, coll=None, name="cable"):
    cd = bpy.data.curves.new(name, "CURVE")
    cd.dimensions = "3D"
    cd.bevel_depth = r
    cd.bevel_resolution = 4
    cd.resolution_u = 16
    sp = cd.splines.new("NURBS")
    sp.points.add(len(points) - 1)
    for p, c in zip(sp.points, points):
        p.co = (*c, 1)
    sp.use_endpoint_u = True
    sp.order_u = 4
    o = bpy.data.objects.new(name, cd)
    o.data.materials.append(mat or M.rubber)
    link(o, coll)
    return o


# ---------------------------------------------------------------- signal
def colour_light_signal(loc, aspect="green", coll=None, name="signal", facing=0.0):
    """Indian 3-aspect colour-light signal: green (top), yellow, red (bottom)."""
    root = empty(name, loc, coll)
    root.rotation_euler = (0, 0, facing)
    parts = []
    parts.append(cyl(name + "_post", 0.07, 4.6, (0, 0, 2.3), mat=M.mast, verts=20))
    parts.append(box(name + "_base", (0.6, 0.6, 0.4), (0, 0, -0.1), M.concrete, bevel=0.02))
    # ladder
    for s in (-1, 1):
        parts.append(box(name + "_rail", (0.03, 0.03, 4.0), (0.22, s * 0.18, 2.0), M.mast))
    for i in range(12):
        parts.append(cyl(name + "_rung", 0.012, 0.36, (0.22, 0, 0.3 + i * 0.3), (math.radians(90), 0, 0), M.mast, 8))
    # head: backplate faces -X (toward approaching driver at -x)
    zH = 4.4
    parts.append(box(name + "_head", (0.22, 0.42, 1.25), (-0.05, 0, zH), principled("sig_black", (0.012, 0.012, 0.013), 0.4),
                     bevel=0.03))
    parts.append(box(name + "_plate", (0.02, 0.62, 1.5), (-0.17, 0, zH), principled("sig_plate", (0.01, 0.01, 0.01), 0.7),
                     bevel=0.04))
    parts.append(box(name + "_border", (0.015, 0.66, 1.54), (-0.16, 0, zH), principled("sig_white", (0.8, 0.8, 0.78), 0.5)))
    geo = join(parts, name + "_geo")
    geo.parent = root
    lamps = {}
    cols = {"green": (0.0, 1.0, 0.35), "yellow": (1.0, 0.6, 0.02), "red": (1.0, 0.04, 0.02)}
    for i, c in enumerate(("green", "yellow", "red")):
        z = zH + 0.4 - i * 0.4
        on = (c == aspect)
        lens = principled(f"lens_{c}_{on}", tuple(v * (0.9 if on else 0.025) for v in cols[c]), 0.15,
                          emit=cols[c] if on else None, emit_str=3.0 if on else 0.0, coat=1.0)
        l = cyl(name + "_lens_" + c, 0.11, 0.03, (-0.19, 0, z), (0, math.radians(90), 0), lens, 32)
        l.parent = root
        hood = cyl(name + "_hood_" + c, 0.135, 0.22, (-0.29, 0, z + 0.01), (0, math.radians(90), 0),
                   principled("sig_hood", (0.01, 0.01, 0.01), 0.45), 32, cap=False)
        sol = hood.modifiers.new("s", "SOLIDIFY")
        sol.thickness = 0.008
        # cut the lower half of the hood (visor) by scaling a bisect: approximated with a box mask
        hood.parent = root
        lamps[c] = l
        if on:
            ld = bpy.data.lights.new(name + "_glow", "POINT")
            ld.energy = 25
            ld.color = cols[c]
            ld.shadow_soft_size = 0.1
            lo = bpy.data.objects.new(name + "_glow", ld)
            link(lo, coll)
            lo.parent = root
            lo.location = (-0.35, 0, z)
    return root
