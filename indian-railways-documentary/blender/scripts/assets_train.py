"""Vande Bharat train set: car bodies (UV-mapped livery), aerodynamic nose, bogies, wheelsets.

Train root moves along +X. Car bodies face +X; the tail driving car's nose points -X.
"""
import math
import os
import bpy
from mathutils import Vector
from lib_core import (M, TEX, RAIL_TOP, RAIL_Y, WHEEL_R, AXLE_Z, box, cyl, lathe, mesh_obj, join, empty, link,
                      image_mat, principled, _nodes)

ZB = RAIL_TOP + 1.02          # body underside (side wall bottom)
BH = 2.85                     # body height (roof crown above ZB)
HW = 1.62                     # half width
CAR_L = 23.0                  # intermediate car body length
DC_BODY = 19.0                # driving car: straight part
NOSE_L = 6.5                  # driving car: nose length
GAP = 0.9                     # between bodies
BOGIE_C = 14.9                # bogie centre spacing
WB = 2.5                      # bogie wheelbase

# half cross-section (y, z-relative), from bottom centre round to roof crown
HALF = [(0.0, 0.0), (1.50, 0.0), (1.58, 0.05), (1.61, 0.15), (1.62, 0.50), (1.62, 1.20), (1.615, 2.05),
        (1.60, 2.25), (1.565, 2.42), (1.45, 2.60), (1.22, 2.72), (0.82, 2.80), (0.40, 2.84), (0.0, 2.85)]
RING = HALF + [(-y, z) for y, z in reversed(HALF[1:-1])]   # closed ring, 26 points


def livery_mat(kind):
    """kind: 'coach' or 'nose'."""
    name = f"vb_{kind}"
    m = image_mat(name, os.path.join(TEX, f"{kind}_livery.png"), rough=0.25, coat=0.7)
    nt, ln = _nodes(m)
    b = nt["Principled BSDF"]
    rt = nt.new("ShaderNodeTexImage")
    rt.image = bpy.data.images.load(os.path.join(TEX, f"{kind}_rough.png"), check_existing=True)
    rt.image.colorspace_settings.name = "Non-Color"
    mr = nt.new("ShaderNodeMapRange")
    mr.inputs["From Max"].default_value = 0.6
    mr.inputs["To Min"].default_value = 0.03
    mr.inputs["To Max"].default_value = 0.32
    ln.new(rt.outputs["Color"], mr.inputs["Value"])
    ln.new(mr.outputs["Result"], b.inputs["Roughness"])
    # glass reads as much glossier coat; body coat a bit less
    mc = nt.new("ShaderNodeMapRange")
    mc.inputs["From Max"].default_value = 0.6
    mc.inputs["To Min"].default_value = 0.45
    mc.inputs["To Max"].default_value = 0.6
    b.inputs["Specular IOR Level"].default_value = 0.35
    ln.new(rt.outputs["Color"], mc.inputs["Value"])
    ln.new(mc.outputs["Result"], b.inputs["Coat Weight"])
    return m


def _set_uv(me, uvs_per_loop):
    uvl = me.uv_layers.new(name="UVMap")
    for i, uv in enumerate(uvs_per_loop):
        uvl.data[i].uv = uv


def _finish(o):
    for p in o.data.polygons:
        p.use_smooth = True
    try:
        es = o.modifiers.new("es", "EDGE_SPLIT")
        es.split_angle = math.radians(35)
    except Exception:
        pass


def straight_body(name, x0, x1):
    """Body tube from x0 to x1 (local), UV u = metres/CAR_L, mirrored on +y side for readable lettering."""
    n = len(RING)
    verts = [(x0, y, ZB + z) for y, z in RING] + [(x1, y, ZB + z) for y, z in RING]
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    faces += [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uvs = []
    for p in me.polygons:
        ny = p.normal.y
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            u = (v.x - x0) / CAR_L if ny <= 0 else (x1 - v.x) / CAR_L
            uvs.append((u, (v.z - ZB) / BH))
    _set_uv(me, uvs)
    o = bpy.data.objects.new(name, me)
    link(o)
    me.materials.append(livery_mat("coach"))
    _finish(o)
    return o


def _smooth(t):
    return t * t * (3 - 2 * t)


def nose_body(name, x0, direction=1, steps=28):
    """Aerodynamic Vande Bharat nose starting at x0, extending NOSE_L in `direction`."""
    rings = []
    ts = [i / steps for i in range(steps + 1)]
    for t in ts:
        top = 0.62 + (BH - 0.62) * (1 - t ** 1.45) ** 0.62          # roof line sweeps down to the nose
        bot = -0.62 * _smooth(min(1.0, t * 1.4))                  # skirt drops toward the rail
        wy = 1.0 - 0.62 * t ** 1.9                                # plan-view taper
        ring = []
        for y, z in RING:
            zn = z / BH
            # round the section toward the tip
            yy = y * wy * (1 - 0.18 * t * zn ** 2)
            zz = bot + zn * (top - bot)
            ring.append((x0 + direction * NOSE_L * t, yy, ZB + zz, t, zn))
        rings.append(ring)
    # rounded tip cap: shrink last ring toward its centre in 3 steps
    last = rings[-1]
    cy = 0.0
    cz = sum(r[2] for r in last) / len(last)
    for k, s in enumerate((0.75, 0.45, 0.12)):
        dx = direction * (0.18, 0.32, 0.40)[k]
        rings.append([(r[0] + dx, cy + (r[1] - cy) * s, cz + (r[2] - cz) * s, 1.0, r[4]) for r in last])
    n = len(RING)
    verts = [(r[0], r[1], r[2]) for ring in rings for r in ring]
    tv = [(r[3], r[4]) for ring in rings for r in ring]
    faces = []
    for a in range(len(rings) - 1):
        for i in range(n):
            q = (a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i)
            faces.append(q if direction > 0 else tuple(reversed(q)))
    tip = tuple(range((len(rings) - 1) * n, len(rings) * n))
    faces.append(tip if direction > 0 else tuple(reversed(tip)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uvs = []
    for p in me.polygons:
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index
            uvs.append(tv[vi])
    _set_uv(me, uvs)
    o = bpy.data.objects.new(name, me)
    link(o)
    me.materials.append(livery_mat("nose"))
    _finish(o)
    return o


# ---------------------------------------------------------------- running gear
WHEEL_PROFILE = [(0.095, -0.085), (0.10, -0.09), (0.16, -0.075), (0.40, -0.055), (0.44, -0.068), (0.488, -0.062),
                 (0.492, -0.050), (0.476, -0.034), (0.463, -0.024), (0.460, 0.0), (0.456, 0.062), (0.43, 0.068),
                 (0.40, 0.062), (0.17, 0.045), (0.11, 0.10), (0.095, 0.10)]


def wheel(name, side):
    prof = [(r, h * side) for r, h in WHEEL_PROFILE]
    if side < 0:
        prof = list(reversed(prof))
    w = lathe(name, prof, 48, M.wheel, "Y")
    # rolled tread band + web holes so rotation reads on camera
    parts = [w]
    for k in range(6):
        a = 2 * math.pi * k / 6
        parts.append(cyl(name + "_hole", 0.045, 0.012, (0.27 * math.cos(a), side * 0.058, 0.27 * math.sin(a)),
                         (math.radians(90), 0, 0), M.under, 16))
    parts.append(cyl(name + "_hub", 0.13, 0.03, (0, side * 0.105, 0), (math.radians(90), 0, 0), M.bogie, 24))
    for k in range(8):
        a = 2 * math.pi * k / 8
        parts.append(cyl(name + "_bolt", 0.012, 0.03, (0.085 * math.cos(a), side * 0.125, 0.085 * math.sin(a)),
                         (math.radians(90), 0, 0), M.steel_dark, 6))
    return join(parts, name)


def wheelset(name):
    parts = [cyl(name + "_axle", 0.085, 2.25, (0, 0, 0), (math.radians(90), 0, 0), M.wheel, 24)]
    for s in (-1, 1):
        w = wheel(f"{name}_w{s}", s)
        w.location = (0, s * RAIL_Y, 0)
        parts.append(w)
        parts.append(cyl(name + "_disc", 0.31, 0.07, (0, s * 0.42, 0), (math.radians(90), 0, 0), M.wheel_tread, 40))
    ws = join(parts, name)
    return ws


def coil(name, r, h, turns, wire, loc, mat):
    cd = bpy.data.curves.new(name, "CURVE")
    cd.dimensions = "3D"
    cd.bevel_depth = wire
    cd.bevel_resolution = 3
    sp = cd.splines.new("POLY")
    n = int(turns * 16)
    sp.points.add(n)
    for i in range(n + 1):
        a = 2 * math.pi * turns * i / n
        sp.points[i].co = (r * math.cos(a), r * math.sin(a), h * i / n, 1)
    o = bpy.data.objects.new(name, cd)
    o.data.materials.append(mat)
    link(o)
    # convert to a mesh so it can be joined into the bogie frame
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    m = bpy.data.objects.new(name, me)
    link(m)
    m.location = loc
    return m


def bogie(name, wheel_driver_target=None):
    """Bogie centred at local (0,0,0); wheelsets at axle height. Returns root empty."""
    root = empty(name)
    parts = []
    zf = AXLE_Z + 0.20
    for s in (-1, 1):
        y = s * 1.06
        parts.append(box(name + "_side", (3.3, 0.22, 0.26), (0, y, zf), M.bogie, bevel=0.03))
        parts.append(box(name + "_sidelow", (1.4, 0.2, 0.22), (0, y, zf - 0.18), M.bogie, bevel=0.03))
        for ax in (-WB / 2, WB / 2):
            parts.append(box(name + "_axlebox", (0.36, 0.26, 0.30), (ax, y, AXLE_Z), M.bogie, bevel=0.03))
            parts.append(cyl(name + "_cover", 0.12, 0.06, (ax, y + s * 0.15, AXLE_Z), (math.radians(90), 0, 0),
                             M.bogie, 24))
            for dx in (-0.21, 0.21):
                parts.append(coil(name + "_pspring", 0.075, 0.24, 5, 0.017, (ax + dx, y, AXLE_Z + 0.02), M.spring))
            # vertical damper
            parts.append(cyl(name + "_damp", 0.035, 0.36, (ax + s * 0.0 + 0.32 * (1 if ax > 0 else -1), y + s * 0.13,
                                                         AXLE_Z + 0.12), (0, 0, 0), M.spring, 12))
        parts.append(cyl(name + "_air", 0.27, 0.26, (0, y * 0.95, zf + 0.26), (0, 0, 0), M.rubber, 32))
        parts.append(cyl(name + "_yaw", 0.04, 0.9, (0.35, y + s * 0.16, zf + 0.05), (0, math.radians(90), 0),
                         M.spring, 12))
        # brake caliper units
        for ax in (-WB / 2, WB / 2):
            parts.append(box(name + "_cal", (0.18, 0.12, 0.2), (ax - math.copysign(0.42, ax), s * 0.42, AXLE_Z + 0.22),
                             M.steel_dark, bevel=0.02))
    for x in (-0.38, 0.38):
        parts.append(box(name + "_transom", (0.26, 2.0, 0.24), (x, 0, zf - 0.02), M.bogie, bevel=0.03))
    frame = join(parts, name + "_frame")
    frame.parent = root
    axles = []
    for i, ax in enumerate((-WB / 2, WB / 2)):
        ws = wheelset(f"{name}_ws{i}")
        ws.parent = root
        ws.location = (ax, 0, AXLE_Z)
        axles.append(ws)
    return root, axles


def add_wheel_driver(ws, train_root):
    fc = ws.driver_add("rotation_euler", 1)
    d = fc.driver
    d.type = "SCRIPTED"
    v = d.variables.new()
    v.name = "x"
    v.type = "SINGLE_PROP"
    v.targets[0].id = train_root
    v.targets[0].data_path = "location.x"
    d.expression = f"x/{WHEEL_R}"


# ---------------------------------------------------------------- car assembly
def underframe(name, x0, x1):
    """Equipment cases, skirts and bits under the body between bogies."""
    parts = []
    L = x1 - x0
    cx = (x0 + x1) / 2
    zt = ZB
    sizes = [(2.6, 0.55), (1.8, 0.45), (3.2, 0.6), (1.4, 0.4), (2.4, 0.5)]
    x = x0 + 0.3
    k = 0
    while x < x1 - 1.2:
        w, h = sizes[k % len(sizes)]
        w = min(w, x1 - 0.2 - x)
        parts.append(box(name + "_eq", (w, 2.3, h), (x + w / 2, 0, zt - h / 2), M.under, bevel=0.02))
        x += w + 0.25
        k += 1
    for s in (-1, 1):
        parts.append(box(name + "_sill", (L, 0.08, 0.12), (cx, s * 1.52, zt - 0.06), M.grey_skirt, bevel=0.01))
    return join(parts, name)


def roof_kit(name, x0, x1, pantograph=False):
    parts = []
    cx = (x0 + x1) / 2
    parts.append(box(name + "_ac1", (3.6, 1.9, 0.32), (x0 + 3.2, 0, ZB + BH + 0.1), M.grey_skirt, bevel=0.12))
    parts.append(box(name + "_ac2", (3.6, 1.9, 0.32), (x1 - 3.2, 0, ZB + BH + 0.1), M.grey_skirt, bevel=0.12))
    o = join(parts, name)
    if pantograph:
        pz = ZB + BH + 0.05
        pp = []
        for sx in (-0.5, 0.5):
            for sy in (-0.45, 0.45):
                pp.append(cyl(name + "_pins", 0.06, 0.32, (cx + sx, sy, pz + 0.16), mat=M.insulator, verts=14))
        pp.append(box(name + "_pbase", (1.3, 1.1, 0.08), (cx, 0, pz + 0.36), M.steel_dark))
        # single-arm pantograph: lower arm + upper arm + pan head
        a = Vector((cx - 0.5, 0, pz + 0.4))
        b = Vector((cx + 0.7, 0, pz + 1.0))
        c = Vector((cx - 0.2, 0, pz + 1.75))
        for p0, p1 in ((a, b), (b, c)):
            d = p1 - p0
            ang = math.atan2(d.x, d.z)
            pp.append(cyl(name + "_arm", 0.03, d.length, tuple((p0 + p1) / 2), (0, ang, 0), M.steel_dark, 10))
        pp.append(box(name + "_head", (0.12, 1.9, 0.05), (c.x, 0, c.z + 0.03), M.steel_dark))
        po = join(pp, name + "_panto")
        po.parent = o
    return o


def gangway(name, x):
    g = box(name, (GAP + 0.1, 2.5, 2.45), (x, 0, ZB + 1.3), principled("bellows", (0.03, 0.03, 0.035), 0.75),
            bevel=0.08)
    return g


def car(name, kind, pantograph=False):
    """kind: 'mid', 'front' (nose at +x), 'tail' (nose at -x). Returns root, length, axle offsets (local x)."""
    root = empty(name)
    objs = []
    if kind == "mid":
        L = CAR_L
        x0, x1 = -L / 2, L / 2
        objs.append(straight_body(name + "_body", x0, x1))
        bc = (-BOGIE_C / 2, BOGIE_C / 2)
        uf = (x0 + 3.2, x1 - 3.2)
    elif kind == "front":
        L = DC_BODY + NOSE_L
        x0 = -L / 2
        xb = x0 + DC_BODY
        objs.append(straight_body(name + "_body", x0, xb))
        objs.append(nose_body(name + "_nose", xb, 1))
        bc = (x0 + 3.6, x0 + 3.6 + BOGIE_C)
        uf = (x0 + 5.3, x0 + 3.6 + BOGIE_C - 1.8)
    else:
        L = DC_BODY + NOSE_L
        x1 = L / 2
        xb = x1 - DC_BODY
        objs.append(straight_body(name + "_body", xb, x1))
        objs.append(nose_body(name + "_nose", xb, -1))
        bc = (x1 - 3.6 - BOGIE_C, x1 - 3.6)
        uf = (x1 - 3.6 - BOGIE_C + 1.8, x1 - 5.3)
    objs.append(underframe(name + "_uf", *uf))
    if kind == "mid":
        objs.append(roof_kit(name + "_roof", -L / 2 + 1, L / 2 - 1, pantograph))
    elif kind == "front":
        objs.append(roof_kit(name + "_roof", -L / 2 + 1, -L / 2 + DC_BODY - 0.5, pantograph))
    else:
        objs.append(roof_kit(name + "_roof", L / 2 - DC_BODY + 0.5, L / 2 - 1, pantograph))
    for o in objs:
        o.parent = root
    axles = []
    for i, bx in enumerate(bc):
        br, ws = bogie(f"{name}_bg{i}")
        br.parent = root
        br.location = (bx, 0, 0)
        for w in ws:
            axles.append((bx + w.location.x, w))
    return root, L, axles


def vande_bharat(n_cars=8, name="VB", panto_cars=(2, 5)):
    """Build the train with the front nose at local x=0, cars trailing toward -x.

    Returns (root, axle_x_list) where axle_x_list holds each axle's local x (front first).
    """
    root = empty(name)
    x = 0.0
    axle_x = []
    wheelsets = []
    for i in range(n_cars):
        kind = "front" if i == 0 else ("tail" if i == n_cars - 1 else "mid")
        cr, L, axles = car(f"{name}_c{i}", kind, i in panto_cars)
        cx = x - L / 2
        cr.parent = root
        cr.location = (cx, 0, 0)
        for ax, ws in axles:
            axle_x.append(cx + ax)
            wheelsets.append(ws)
        if i < n_cars - 1:
            g = gangway(f"{name}_gw{i}", x - L - GAP / 2)
            g.parent = root
        x -= L + GAP
    axle_x.sort(reverse=True)
    for ws in wheelsets:
        add_wheel_driver(ws, root)
    root["axles"] = axle_x
    root["length"] = -x - GAP
    return root, axle_x
