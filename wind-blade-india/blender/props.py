"""Indian roadside props: village houses, chai stall, ghat-road signs and
barriers, electricity poles, wind turbines, motorcycles, pilot jeep, crane."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
import road as R
import world as W
from common import (mat, noise_mat, stripe_mat, box, cyl, sphere, empty,
                    mesh_obj, bm_obj, join, text_obj, FONT_BOLD)

WALLS = [(0.30, 0.16, 0.08), (0.40, 0.25, 0.13), (0.26, 0.15, 0.09),
         (0.48, 0.34, 0.21), (0.36, 0.21, 0.11)]   # timber cabins, as in the reference


def _m():
    return dict(
        tile=stripe_mat("RoofTile", (0.10, 0.085, 0.075), (0.16, 0.135, 0.11), freq=3.5, axis="Z", rough=0.85),
        plinth=mat("Plinth", (0.42, 0.40, 0.38), rough=0.9),
        door=mat("DoorWood", (0.30, 0.16, 0.08), rough=0.7),
        win=mat("WinBlue", (0.08, 0.30, 0.55), rough=0.5),
        winglass=mat("WinDark", (0.04, 0.05, 0.06), rough=0.2),
        tin=noise_mat("Tin", (0.45, 0.47, 0.50), (0.60, 0.62, 0.64), scale=4, rough=0.45, metal=0.6),
        tarp=mat("TarpBlue", (0.05, 0.28, 0.70), rough=0.7),
        wood=mat("Wood", (0.40, 0.26, 0.14), rough=0.8),
        alu=mat("Alu", (0.75, 0.76, 0.78), rough=0.3, metal=0.9),
        concrete=mat("Concrete", (0.62, 0.61, 0.58), rough=0.9),
        white=mat("PaintWhite", (0.92, 0.92, 0.90), rough=0.6),
        black=mat("PaintBlack", (0.02, 0.02, 0.02), rough=0.6),
        red=mat("SignRed", (0.80, 0.04, 0.03), rough=0.5),
        yellow=mat("SignYellow", (0.97, 0.75, 0.04), rough=0.5),
        steel=mat("PoleSteel", (0.55, 0.56, 0.58), rough=0.4, metal=0.8),
        turb=mat("TurbineWhite", (0.90, 0.91, 0.92), rough=0.4),
        wire=mat("Wire", (0.03, 0.03, 0.03), rough=0.6),
    )


M = {}


def init():
    M.update(_m())
    for k in ("tile", "turb", "concrete"):
        if not M[k].get("hazed"):
            W.add_haze(M[k]); M[k]["hazed"] = True


def place(ob, x, y, rot=0.0, z=None):
    ob.location = (x, y, W.tz(x, y) if z is None else z)
    ob.rotation_euler = (0, 0, rot)
    return ob


# ------------------------------------------------------------------ houses
def village_house(name, c, w=7.0, d=6.0, h=3.2, wall=0, roof_h=2.0, verandah=True):
    wm = mat(f"Wall{wall}", WALLS[wall % len(WALLS)], rough=0.85)
    root = empty(name, c=c)
    parts = []
    parts.append(box(name + "Plinth", (w + 0.4, d + 0.4, 0.5), (0, 0, 0.0), M["plinth"], c))
    parts.append(box(name + "Walls", (w, d, h), (0, 0, h / 2 + 0.2), wm, c))
    parts.append(box(name + "Door", (1.0, 0.06, 2.0), (0, -d / 2 - 0.01, 1.2), M["door"], c))
    for sx in (-1, 1):
        parts.append(box(name + f"Win{sx}", (1.0, 0.06, 1.0), (sx * w * 0.3, -d / 2 - 0.01, 1.9), M["win"], c))
        parts.append(box(name + f"WinG{sx}", (0.8, 0.07, 0.8), (sx * w * 0.3, -d / 2 - 0.015, 1.9), M["winglass"], c))
        parts.append(box(name + f"SWin{sx}", (0.06, 0.9, 0.9), (sx * (w / 2 + 0.01), 0, 1.9), M["win"], c))
    # gable roof of mangalore tiles
    bm = bmesh.new()
    ov = 0.5
    hw, hd = w / 2 + ov, d / 2 + ov
    z0 = h + 0.2
    v = [bm.verts.new(p) for p in ((-hw, -hd, z0 - 0.15), (hw, -hd, z0 - 0.15), (hw, 0, z0 + roof_h),
                                    (-hw, 0, z0 + roof_h), (-hw, hd, z0 - 0.15), (hw, hd, z0 - 0.15))]
    bm.faces.new([v[0], v[1], v[2], v[3]]); bm.faces.new([v[3], v[2], v[5], v[4]])
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.12)
    parts.append(bm_obj(name + "Roof", bm, M["tile"], c))
    # gable triangles
    gm = bmesh.new()
    for sx in (-1, 1):
        a = gm.verts.new((sx * w / 2, -d / 2, z0)); b = gm.verts.new((sx * w / 2, d / 2, z0))
        t = gm.verts.new((sx * w / 2, 0, z0 + roof_h - 0.1))
        gm.faces.new([a, b, t])
    parts.append(bm_obj(name + "Gable", gm, wm, c))
    if verandah:
        parts.append(box(name + "VerRoof", (w, 1.8, 0.08), (0, -d / 2 - 0.9, h - 0.1), M["tin"], c,
                         rot=(math.radians(-8), 0, 0)))
        for sx in (-1, 1):
            parts.append(cyl(name + f"Post{sx}", 0.07, h - 0.2, (sx * (w / 2 - 0.3), -d / 2 - 1.6, (h - 0.2) / 2 + 0.2),
                             material=M["wood"], c=c, verts=8))
    j = join(parts, name + "Mesh")
    j.parent = root
    return root


def smash_house(name, c, w=7.2, d=6.2, h=4.0, roof_h=2.0, block=0.9):
    """House built from loose chunks so the blade tip can break it apart."""
    wm = mat("Wall0", WALLS[0], rough=0.85)
    wm2 = stripe_mat("WallSmash", (0.22, 0.11, 0.05), (0.33, 0.18, 0.09), freq=3.2, axis="Z", rough=0.8)
    root = empty(name, c=c)
    chunks = []
    nx, ny, nz = int(round(w / block)), int(round(d / block)), int(round(h / block))
    bx, by, bz = w / nx, d / ny, h / nz
    k = 0
    for iz in range(nz):
        for side in range(4):
            n = nx if side in (0, 2) else ny
            for i in range(n):
                if side == 0:
                    x, y, rz = -w / 2 + (i + 0.5) * bx, -d / 2, 0
                elif side == 2:
                    x, y, rz = -w / 2 + (i + 0.5) * bx, d / 2, 0
                elif side == 1:
                    x, y, rz = w / 2, -d / 2 + (i + 0.5) * by, math.pi / 2
                else:
                    x, y, rz = -w / 2, -d / 2 + (i + 0.5) * by, math.pi / 2
                L = bx if side in (0, 2) else by
                z = 0.25 + (iz + 0.5) * bz
                m = wm2
                # windows / door holes painted
                ob = box(f"{name}_c{k}", (L * 0.995, 0.24, bz * 0.995), (x, y, z), m, c, root, rot=(0, 0, rz))
                if side == 0 and iz in (1, 2) and i in (1, nx - 2):
                    ob.data = ob.data.copy(); ob.data.materials[0] = M["win"]
                if side == 0 and iz in (0, 1) and i == nx // 2:
                    ob.data = ob.data.copy(); ob.data.materials[0] = M["door"]
                chunks.append(ob); k += 1
    # roof tiles as chunks
    ov = 0.45
    hw, hd = w / 2 + ov, d / 2 + ov
    z0 = h + 0.25
    rx, ry = 6, 3
    for sgn in (-1, 1):
        for i in range(rx):
            for j in range(ry):
                u0 = -hw + 2 * hw * i / rx; u1 = -hw + 2 * hw * (i + 1) / rx
                t0 = j / ry; t1 = (j + 1) / ry
                y0 = sgn * hd * (1 - t0); y1 = sgn * hd * (1 - t1)
                za = z0 + roof_h * t0; zb = z0 + roof_h * t1
                cxx, cyy, czz = (u0 + u1) / 2, (y0 + y1) / 2, (za + zb) / 2
                bm = bmesh.new()
                vs = [bm.verts.new((u0 - cxx, y0 - cyy, za - czz)), bm.verts.new((u1 - cxx, y0 - cyy, za - czz)),
                      bm.verts.new((u1 - cxx, y1 - cyy, zb - czz)), bm.verts.new((u0 - cxx, y1 - cyy, zb - czz))]
                bm.faces.new(vs if sgn < 0 else vs[::-1])
                bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.14)
                ob = bm_obj(f"{name}_r{k}", bm, M["tile"], c)
                ob.parent = root
                ob.location = (cxx, cyy, czz)
                chunks.append(ob); k += 1
    # gables as a few chunks
    for sx in (-1, 1):
        for j in range(3):
            t0, t1 = j / 3, (j + 1) / 3
            gm = bmesh.new()
            zc = z0 + roof_h * (t0 + t1) / 2
            a = gm.verts.new((0, -hd * (1 - t0) * 0.9, z0 + roof_h * t0 - zc))
            b = gm.verts.new((0, hd * (1 - t0) * 0.9, z0 + roof_h * t0 - zc))
            cc = gm.verts.new((0, hd * (1 - t1) * 0.9, z0 + roof_h * t1 - zc))
            dd = gm.verts.new((0, -hd * (1 - t1) * 0.9, z0 + roof_h * t1 - zc))
            gm.faces.new([a, b, cc, dd])
            bmesh.ops.solidify(gm, geom=gm.faces[:], thickness=0.22)
            ob = bm_obj(f"{name}_g{k}", gm, wm2, c)
            ob.parent = root; ob.location = (sx * w / 2, 0, zc)
            chunks.append(ob); k += 1
    box(name + "Plinth", (w + 0.5, d + 0.5, 0.5), (0, 0, 0.0), M["plinth"], c, root)
    return root, chunks


# --------------------------------------------------------------- chai stall
def chai_stall(name, c):
    root = empty(name, c=c)
    p = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(cyl(f"{name}Pole{sx}{sy}", 0.05, 2.6, (sx * 1.6, sy * 1.2, 1.3), material=M["wood"], c=c, verts=6))
    p.append(box(name + "Roof", (3.8, 3.0, 0.05), (0, 0, 2.65), M["tin"], c, rot=(math.radians(6), 0, 0)))
    p.append(box(name + "Tarp", (3.6, 0.05, 1.2), (0, 1.25, 2.0), M["tarp"], c))
    p.append(box(name + "Counter", (2.6, 0.8, 1.0), (0, -0.6, 0.5), M["wood"], c))
    p.append(box(name + "CounterTop", (2.7, 0.9, 0.05), (0, -0.6, 1.02), M["alu"], c))
    p.append(cyl(name + "Kettle", 0.16, 0.28, (-0.6, -0.6, 1.2), material=M["alu"], c=c, verts=16, r2=0.1))
    p.append(cyl(name + "Stove", 0.2, 0.12, (-0.6, -0.6, 1.1), material=M["black"], c=c, verts=16))
    for k in range(6):
        p.append(cyl(f"{name}Glass{k}", 0.035, 0.09, (0.2 + k * 0.1, -0.75, 1.09), material=M["winglass"], c=c, verts=8))
    for k in range(3):
        p.append(box(f"{name}Jar{k}", (0.18, 0.18, 0.25), (0.5 + k * 0.22, -0.4, 1.17), M["winglass"], c))
    p.append(box(name + "Bench", (2.0, 0.4, 0.06), (0.3, -2.2, 0.45), M["wood"], c))
    for sx in (-1, 1):
        p.append(box(f"{name}BenchLeg{sx}", (0.06, 0.35, 0.45), (0.3 + sx * 0.9, -2.2, 0.22), M["wood"], c))
    j = join(p, name + "Mesh")
    j.parent = root
    return root


# ---------------------------------------------------------- ghat road kit
def hairpin_sign(name, c, left=True):
    root = empty(name, c=c)
    p = [cyl(name + "Post", 0.04, 2.4, (0, 0, 1.2), material=M["steel"], c=c, verts=8)]
    # red-bordered triangle (Indian cautionary sign)
    bm = bmesh.new()
    for r, z in ((0.55, 0.0),):
        pass
    tri = [(0, 0, 3.05), (-0.52, 0, 2.15), (0.52, 0, 2.15)]
    v = [bm.verts.new(x) for x in tri]
    bm.faces.new(v)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.03)
    p.append(bm_obj(name + "Tri", bm, M["red"], c))
    bm = bmesh.new()
    tri2 = [(0, -0.02, 2.9), (-0.38, -0.02, 2.25), (0.38, -0.02, 2.25)]
    v = [bm.verts.new(x) for x in tri2]
    bm.faces.new(v[::-1])
    p.append(bm_obj(name + "TriW", bm, M["white"], c))
    # hairpin glyph: U shape
    sx = -1 if left else 1
    p.append(box(name + "G1", (0.05, 0.02, 0.35), (sx * -0.08, -0.04, 2.45), M["black"], c))
    p.append(box(name + "G2", (0.05, 0.02, 0.25), (sx * 0.08, -0.04, 2.42), M["black"], c))
    p.append(box(name + "G3", (0.21, 0.02, 0.05), (0.0, -0.04, 2.62), M["black"], c))
    j = join(p, name + "Mesh"); j.parent = root
    return root


def chevron(name, c):
    root = empty(name, c=c)
    p = [cyl(name + "Post", 0.035, 1.6, (0, 0, 0.8), material=M["steel"], c=c, verts=8),
         box(name + "Board", (0.6, 0.03, 0.6), (0, 0, 1.75), M["yellow"], c),
         box(name + "Ch1", (0.08, 0.02, 0.36), (0.07, -0.02, 1.84), M["black"], c, rot=(0, math.radians(-40), 0)),
         box(name + "Ch2", (0.08, 0.02, 0.36), (0.07, -0.02, 1.66), M["black"], c, rot=(0, math.radians(40), 0))]
    j = join(p, name + "Mesh"); j.parent = root
    return root


def guardrail_along(name, c, s0, s1, side=-1, off=None):
    """Indian ghat parapet: W-beam on posts + alternate black/yellow blocks."""
    off = off if off is not None else side * (R.LANE_HALF + R.SHOULDER - 0.3)
    rail_v, rail_f = [], []
    posts = []
    ss = np.arange(s0, s1, 0.5)
    for k, s in enumerate(ss):
        p, h, n = R.at(s)
        q = (p[0] + n[0] * off, p[1] + n[1] * off, p[2])
        for dz in (0.55, 0.85):
            rail_v.append((q[0], q[1], q[2] + dz))
        if k > 0:
            a = 2 * (k - 1)
            rail_f.append((a, a + 2, a + 3, a + 1))
    rail = mesh_obj(name + "Rail", rail_v, rail_f, M["steel"], c)
    md = rail.modifiers.new("s", "SOLIDIFY"); md.thickness = 0.05
    blocks = []
    for k, s in enumerate(np.arange(s0, s1, 2.0)):
        p, h, n = R.at(s)
        q = (p[0] + n[0] * off, p[1] + n[1] * off, p[2])
        m = M["yellow"] if k % 2 == 0 else M["black"]
        blocks.append(box(f"{name}Post{k}", (0.12, 0.12, 0.95), (q[0], q[1], q[2] + 0.45), M["steel"], c,
                          rot=(0, 0, h)))
        if k % 3 == 0:
            blocks.append(box(f"{name}Blk{k}", (0.5, 0.35, 0.55), (q[0] - n[0] * side * 0.0, q[1], q[2] + 0.27), m, c,
                              rot=(0, 0, h)))
    j = join(blocks, name + "Posts")
    return rail, j


def milestone(name, c):
    root = empty(name, c=c)
    p = [box(name + "Body", (0.45, 0.2, 0.55), (0, 0, 0.27), M["white"], c),
         cyl(name + "Top", 0.225, 0.2, (0, 0, 0.55), (math.radians(90), 0, 0), M["yellow"], c, verts=16)]
    j = join(p, name + "Mesh"); j.parent = root
    return root


def electric_poles(name, c, pts):
    """Concrete PCC poles with three sagging wires along a polyline of (x,y)."""
    poles = []
    tops = []
    for i, (x, y) in enumerate(pts):
        z = W.tz(x, y)
        poles.append(box(f"{name}P{i}", (0.22, 0.16, 9.0), (x, y, z + 4.5), M["concrete"], c))
        poles.append(box(f"{name}X{i}", (1.6, 0.1, 0.1), (x, y, z + 8.6), M["steel"], c))
        tops.append([(x + dx, y, z + 8.7) for dx in (-0.7, 0.0, 0.7)])
    j = join(poles, name + "Poles")
    for w_i in range(3):
        cu = bpy.data.curves.new(f"{name}W{w_i}", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.012
        sp = cu.splines.new("POLY")
        pts3 = []
        for i in range(len(tops) - 1):
            a = np.array(tops[i][w_i]); b = np.array(tops[i + 1][w_i])
            for t in np.linspace(0, 1, 12, endpoint=False):
                q = a * (1 - t) + b * t
                q[2] -= 1.2 * 4 * t * (1 - t)
                pts3.append(q)
        pts3.append(np.array(tops[-1][w_i]))
        sp.points.add(len(pts3) - 1)
        for k, q in enumerate(pts3):
            sp.points[k].co = (q[0], q[1], q[2], 1)
        ob = bpy.data.objects.new(f"{name}W{w_i}", cu)
        ob.data.materials.append(M["wire"])
        c.objects.link(ob)
    return j


def wind_turbine(name, c, x, y, scale=1.0, phase=0.0, speed=0.06, z=None, yaw=0.0):
    zb = W.tz(x, y) if z is None else z
    root = empty(name, (x, y, zb), c=c, rot=(0, 0, yaw))
    root.scale = (scale,) * 3
    cyl(name + "Tower", 2.0, 80, (0, 0, 40), material=M["turb"], c=c, parent=root, verts=16, r2=1.2)
    box(name + "Nacelle", (2.6, 8.0, 2.8), (0, 1.5, 81.5), M["turb"], c, root, bevel=0.4)
    hub = empty(name + "Hub", (0, -3.0, 81.5), root, c, rot=(math.radians(90), 0, 0))
    sphere(name + "Spinner", 1.6, (0, 0, -0.8), M["turb"], c, hub, 16, 10, (1, 1, 1.4))
    for k in range(3):
        a = 2 * math.pi * k / 3
        bl = box(name + f"B{k}", (2.2, 0.5, 46), (math.sin(a) * 23.5, math.cos(a) * 23.5, 0), M["turb"], c, hub,
                 rot=(0, 0, 0))
        bl.rotation_euler = (math.radians(90), -a, 0)
        bl.location = (math.sin(a) * 23.5, math.cos(a) * 23.5, 0)
        # taper
        for v in bl.data.vertices:
            if v.co.z > 0:
                v.co.x *= 0.35
    hub.rotation_mode = "XYZ"
    hub.rotation_euler = (math.radians(90), 0, phase)
    hub.keyframe_insert("rotation_euler", index=2, frame=0)
    hub.rotation_euler = (math.radians(90), 0, phase + speed * 100)
    hub.keyframe_insert("rotation_euler", index=2, frame=100)
    fc = _fcurve(hub, "rotation_euler", 2)
    if fc:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
        fc.extrapolation = "LINEAR"
    return root


def _fcurve(ob, path, index):
    ad = ob.animation_data
    if not ad or not ad.action:
        return None
    act = ad.action
    try:
        for fc in act.fcurves:
            if fc.data_path == path and fc.array_index == index:
                return fc
    except AttributeError:
        pass
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in cb.fcurves:
                        if fc.data_path == path and fc.array_index == index:
                            return fc
    except AttributeError:
        pass
    return None


def motorcycle(name, c, colour=(0.6, 0.02, 0.02), shirt=(0.9, 0.85, 0.75)):
    body = mat(name + "Body", colour, rough=0.3, coat=0.5)
    rubber = mat("Rubber", (0.022, 0.022, 0.024), rough=0.85)
    skin = mat("Skin", (0.50, 0.29, 0.17), rough=0.55)
    sh = mat(name + "Shirt", shirt, rough=0.8)
    helmet = mat("Helmet", (0.05, 0.05, 0.06), rough=0.25)
    root = empty(name, c=c)
    p = []
    for y in (0.65, -0.65):
        p.append(cyl(name + f"W{y}", 0.33, 0.1, (0, y, 0.33), (0, math.radians(90), 0), rubber, c, verts=16))
    p.append(box(name + "Tank", (0.3, 0.6, 0.25), (0, 0.15, 0.78), body, c, bevel=0.06))
    p.append(box(name + "Seat", (0.28, 0.7, 0.1), (0, -0.35, 0.8), M["black"], c, bevel=0.03))
    p.append(box(name + "Engine", (0.28, 0.45, 0.3), (0, 0.0, 0.48), M["steel"], c))
    p.append(cyl(name + "Fork", 0.03, 0.7, (0, 0.6, 0.65), (math.radians(-25), 0, 0), M["steel"], c, verts=6))
    p.append(box(name + "Bar", (0.7, 0.04, 0.04), (0, 0.48, 1.0), M["steel"], c))
    p.append(box(name + "Torso", (0.38, 0.25, 0.55), (0, -0.25, 1.15), sh, c, bevel=0.08, rot=(math.radians(15), 0, 0)))
    p.append(sphere(name + "Head", 0.14, (0, -0.15, 1.6), helmet, c))
    for sx in (-1, 1):
        p.append(cyl(name + f"Arm{sx}", 0.04, 0.6, (sx * 0.22, 0.12, 1.15), (math.radians(-65), 0, 0), sh, c, verts=6))
        p.append(cyl(name + f"Leg{sx}", 0.06, 0.55, (sx * 0.16, -0.1, 0.65), (math.radians(40), 0, 0), M["black"], c, verts=6))
    j = join(p, name + "Mesh"); j.parent = root
    return root


def pilot_jeep(name, c):
    whitej = mat("JeepWhite", (0.86, 0.87, 0.88), rough=0.3, coat=0.5)
    rubber = mat("Rubber", (0.022, 0.022, 0.024), rough=0.85)
    glass = mat("GlassDark", (0.02, 0.03, 0.04), rough=0.05, spec=0.9)
    amber = mat("Beacon", (1.0, 0.5, 0.02), rough=0.2, emit=(1.0, 0.45, 0.02), emit_strength=3.0)
    root = empty(name, c=c)
    p = [box(name + "Body", (1.75, 4.2, 1.0), (0, 0, 0.95), whitej, c, bevel=0.08),
         box(name + "Cabin", (1.7, 2.6, 0.85), (0, -0.4, 1.85), whitej, c, bevel=0.06),
         box(name + "Wind", (1.6, 0.05, 0.7), (0, 0.9, 1.85), glass, c, rot=(math.radians(-12), 0, 0)),
         box(name + "SideG", (1.72, 2.2, 0.55), (0, -0.5, 1.95), glass, c),
         box(name + "Grille", (1.3, 0.05, 0.35), (0, 2.11, 1.0), M["black"], c),
         box(name + "Bar", (1.6, 0.18, 0.12), (0, -0.4, 2.35), M["black"], c),
         box(name + "Beacon", (0.9, 0.25, 0.14), (0, -0.4, 2.48), amber, c, bevel=0.04),
         box(name + "Sign", (1.6, 0.04, 0.35), (0, 2.18, 1.45), M["yellow"], c)]
    for x in (-0.82, 0.82):
        for y in (1.35, -1.35):
            p.append(cyl(name + f"W{x}{y}", 0.38, 0.28, (x, y, 0.38), (0, math.radians(90), 0), rubber, c, verts=16))
    for sx in (-1, 1):
        p.append(box(name + f"Flag{sx}", (0.02, 0.35, 0.25), (sx * 0.8, -2.0, 2.5), M["red"], c))
        p.append(cyl(name + f"FlagPole{sx}", 0.01, 0.8, (sx * 0.8, -2.0, 2.2), material=M["steel"], c=c, verts=4))
    j = join(p, name + "Mesh"); j.parent = root
    text_obj(name + "Txt", "ESCORT", 0.2, (0, 2.205, 1.45), (math.radians(90), 0, math.radians(180)),
             M["black"], c, root, FONT_BOLD)
    return root


def mobile_crane(name, c, yellow):
    """Yellow all-terrain crane; returns (root, boom_pivot, hook)."""
    rubber = mat("Rubber", (0.022, 0.022, 0.024), rough=0.85)
    glass = mat("GlassDark", (0.02, 0.03, 0.04), rough=0.05, spec=0.9)
    root = empty(name, c=c)
    p = [box(name + "Carrier", (2.7, 12.0, 1.3), (0, 0, 1.5), yellow, c, bevel=0.08),
         box(name + "Cab", (2.5, 2.0, 1.7), (0, 6.6, 2.4), yellow, c, bevel=0.15),
         box(name + "CabG", (2.4, 0.05, 1.0), (0, 7.61, 2.6), glass, c),
         box(name + "Super", (2.6, 4.2, 1.4), (0, -2.2, 2.85), yellow, c, bevel=0.1),
         box(name + "OpCab", (1.0, 1.8, 1.6), (-1.6, -0.5, 3.0), yellow, c, bevel=0.1),
         box(name + "Counterweight", (2.6, 1.4, 1.6), (0, -4.6, 3.1), M["black"], c, bevel=0.1)]
    for k in range(4):
        y = 4.0 - k * 2.2
        for x in (-1.25, 1.25):
            p.append(cyl(name + f"W{k}{x}", 0.65, 0.55, (x, y, 0.65), (0, math.radians(90), 0), rubber, c, verts=20))
    for sx in (-1, 1):
        for y in (4.5, -4.8):
            p.append(box(name + f"Out{sx}{y}", (3.2, 0.3, 0.3), (sx * 2.3, y, 1.0), yellow, c))
            p.append(box(name + f"Pad{sx}{y}", (0.6, 0.6, 0.9), (sx * 3.8, y, 0.45), M["black"], c))
    j = join(p, name + "Mesh"); j.parent = root
    piv = empty(name + "BoomPivot", (0, -1.0, 3.6), root, c)
    piv.rotation_mode = "XYZ"
    for k, (w, L) in enumerate(((1.4, 16), (1.15, 15), (0.9, 14))):
        box(name + f"Boom{k}", (w, L, w), (0, L / 2 + k * 13.0, 0), yellow, c, piv, bevel=0.06)
    tip = empty(name + "BoomTip", (0, 40.0, 0.0), piv, c)
    hook = empty(name + "Hook", (0, 0, 0), c=c)
    box(name + "HookBlock", (0.6, 0.4, 0.9), (0, 0, 0.6), yellow, c, hook)
    box(name + "HookTip", (0.15, 0.15, 0.4), (0, 0, 0.0), M["black"], c, hook)
    return root, piv, tip, hook


# ------------------------------------------------------- channel billboard
LOGO_PNG = __import__("os").path.join(__import__("os").path.dirname(__file__), "textures", "justknowit_logo.png")


def _logo_mat():
    m = bpy.data.materials.get("JKILogo")
    if m:
        return m
    m = bpy.data.materials.new("JKILogo"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(LOGO_PNG, check_existing=True)
    tex.image.pack()
    tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55
    # a touch of self-light so the hoarding reads like a printed flex board in sun and shade
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.12
    return m


def _logo_face(name, c, w, h, z0, y, flip, material=None):
    """UV-mapped quad, front facing -Y (flip=False) or +Y (flip=True), reading left-to-right."""
    x0, x1 = -w / 2, w / 2
    if flip:
        verts = [(x1, y, z0), (x0, y, z0), (x0, y, z0 + h), (x1, y, z0 + h)]
    else:
        verts = [(x0, y, z0), (x1, y, z0), (x1, y, z0 + h), (x0, y, z0 + h)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, co in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = co
    me.materials.append(material or _logo_mat())
    ob = bpy.data.objects.new(name, me); c.objects.link(ob)
    return ob


def logo_billboard(name, c, size=8.0, clear=3.0, aspect=0.5):
    """Roadside hoarding with the JUST KNOW IT logo printed on both faces."""
    root = empty(name, c=c)
    frame = M["steel"]
    p = []
    hh = size * aspect
    for sx in (-size * 0.32, size * 0.32):
        p.append(cyl(name + f"Leg{sx:.0f}", 0.14, clear + hh, (sx, 0, (clear + hh) / 2), material=frame, c=c, verts=10))
    p.append(box(name + "Back", (size + 0.3, 0.18, hh + 0.3), (0, 0, clear + hh / 2), M["black"], c))
    p.append(box(name + "Walk", (size + 0.4, 0.9, 0.08), (0, -0.5, clear - 0.15), frame, c))
    j = join(p, name + "Frame"); j.parent = root
    for flip, y in ((False, -0.1), (True, 0.1)):
        f = _logo_face(name + ("FaceB" if flip else "FaceA"), c, size, hh, clear, y, flip)
        f.parent = root
    return root


# ------------------------------------------------- NH green direction boards
def _sign_mat(png):
    key = "Sign_" + png
    m = bpy.data.materials.get(key)
    if m:
        return m
    m = bpy.data.materials.new(key); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(__import__("os").path.join(__import__("os").path.dirname(__file__), "textures", "signs", png))
    tex.image.pack(); tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.35          # retro-reflective sheeting
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.10
    return m


def direction_sign(name, c, png, px=(1600, 950), width=5.2, clear=2.6):
    """Indian NH-style green destination board on two galvanised posts; face toward local -Y."""
    root = empty(name, c=c)
    hh = width * px[1] / px[0]
    p = []
    for sx in (-width * 0.3, width * 0.3):
        p.append(cyl(name + f"Post{sx:.0f}", 0.08, clear + hh, (sx, 0.06, (clear + hh) / 2), material=M["steel"], c=c, verts=10))
    p.append(box(name + "Back", (width, 0.05, hh), (0, 0.03, clear + hh / 2), M["steel"], c))
    j = join(p, name + "Frame"); j.parent = root
    f = _logo_face(name + "Face", c, width, hh, clear, -0.005, False, material=_sign_mat(png)); f.parent = root
    return root
