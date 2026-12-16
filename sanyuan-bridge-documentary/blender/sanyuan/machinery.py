"""Construction machinery shared by every shot.

* Carrier (SPMT): 50 m long (from the reference card "50 M LONG EACH"), orange,
  multi-axle, grey steel support frames on top. Wheels are separate objects so
  close-ups can show them turning.
* Crawler crane: orange lattice boom (the reference's orange cranes).
* Mobile crane: big yellow telescopic crane (foreground of 47-53 s).
* Scaffold tower (red), hoarding (blue), floodlight mast, worker figure.
"""
import math
import bmesh
from mathutils import Vector
from . import geo
from .city import DECK_Z, DECK_T

CARRIER_L = 50.0
CARRIER_W = 5.0
CARRIER_DECK_H = 1.6
WHEEL_R = 0.45


def carrier(name, M, c, frame_h=None):
    """Origin at ground centre. Forward = +X (carriers travel along the cross road)."""
    frame_h = frame_h if frame_h is not None else (DECK_Z - DECK_T - 0.9) - CARRIER_DECK_H
    root = geo.box_obj(name, (0, 0, 0), (0.01, 0.01, 0.01), M["steel_dark"], c)
    root.hide_render = True
    bm = bmesh.new()
    geo.add_box(bm, (0, 0, CARRIER_DECK_H - 0.35), (CARRIER_L, CARRIER_W, 0.7), 0)          # platform
    geo.add_box(bm, (0, 0, CARRIER_DECK_H - 0.85), (CARRIER_L - 0.6, CARRIER_W - 1.2, 0.4), 1)  # chassis shadow band
    for k in range(-16, 17, 2):                                                                 # side ribs
        geo.add_box(bm, (k * 1.5, CARRIER_W / 2, CARRIER_DECK_H - 0.4), (0.25, 0.08, 0.55), 1)
        geo.add_box(bm, (k * 1.5, -CARRIER_W / 2, CARRIER_DECK_H - 0.4), (0.25, 0.08, 0.55), 1)
    # power pack / cab at +X end
    geo.add_box(bm, (CARRIER_L / 2 + 1.4, 0, CARRIER_DECK_H + 0.6), (2.8, CARRIER_W - 0.4, 2.2), 0)
    geo.add_box(bm, (CARRIER_L / 2 + 2.82, 0, CARRIER_DECK_H + 0.9), (0.05, CARRIER_W - 1.2, 1.0), 2)
    geo.add_box(bm, (CARRIER_L / 2 + 2.82, 1.9, CARRIER_DECK_H + 0.2), (0.06, 0.4, 0.2), 3)
    geo.add_box(bm, (CARRIER_L / 2 + 2.82, -1.9, CARRIER_DECK_H + 0.2), (0.06, 0.4, 0.2), 3)
    body = geo.obj_from_bm(name + "_Body", bm, [M["orange"], M["steel_dark"], M["car_glass"], M["headlight"]], c)
    body.parent = root
    # support frames (steel towers carrying the deck), 6 along the length
    if frame_h > 0:
        bm = bmesh.new()
        for k in range(6):
            x = -CARRIER_L / 2 + 4 + k * (CARRIER_L - 8) / 5
            for sy in (-1, 1):
                for sx in (-1, 1):
                    geo.add_box(bm, (x + sx * 1.2, sy * 1.6, CARRIER_DECK_H + frame_h / 2), (0.35, 0.35, frame_h), 0)
                for zz in range(1, int(frame_h // 1.2) + 1):          # bracing
                    geo.add_box(bm, (x, sy * 1.6, CARRIER_DECK_H + zz * 1.2), (2.4, 0.15, 0.15), 0)
            geo.add_box(bm, (x, 0, CARRIER_DECK_H + frame_h - 0.2), (3.0, 4.0, 0.4), 0)       # head beam
            geo.add_box(bm, (x, 0, CARRIER_DECK_H + frame_h + 0.05), (2.0, 3.0, 0.1), 1)       # hydraulic pad
        fr = geo.obj_from_bm(name + "_Frames", bm, [M["steel"], M["steel_dark"]], c)
        fr.parent = root
    # wheels: 16 axle lines x 4 wheels, separate objects (rotation in close-ups)
    wheels = []
    wbm = bmesh.new()
    geo.add_cyl(wbm, (0, 0, 0), WHEEL_R, 0.32, 16, 0, axis="Y")
    geo.add_cyl(wbm, (0, 0, 0), WHEEL_R * 0.55, 0.34, 8, 1, axis="Y")
    for k in range(6):   # tread blocks so rotation reads in macro shots
        a = k * math.pi / 3
        geo.add_box(wbm, (math.cos(a) * WHEEL_R * 0.98, 0, math.sin(a) * WHEEL_R * 0.98), (0.08, 0.34, 0.08), 0)
    wsrc = geo.obj_from_bm(name + "_WheelSrc", wbm, [M["tire"], M["hub"]], c, loc=(0, 0, -500))
    for i in range(16):
        x = -CARRIER_L / 2 + 2 + i * (CARRIER_L - 4) / 15
        for y in (-1.9, -1.45, 1.45, 1.9):
            w = geo.link_copy(wsrc, f"{name}_W{i}_{y:+.2f}", (x, y, WHEEL_R), 0, c)
            w.parent = root
            wheels.append(w)
    root["wheels"] = [w.name for w in wheels]
    return root


def spin_wheels(root, distance, steer=0.0):
    """Rotate wheels for a travelled distance. ``steer`` = pi/2 for crab (sideways) travel."""
    import bpy
    ang = -distance / WHEEL_R
    for n in root["wheels"]:
        bpy.data.objects[n].rotation_euler = (0, ang, steer)


def lattice(bm, p0, p1, w, mat_index=0, bays=None, chord=0.25):
    """Square lattice boom from p0 to p1 (box chords + zig-zag lacing)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    bays = bays or max(2, int(L / w))
    rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    from mathutils import Matrix
    T = Matrix.Translation(p0) @ rot
    start = len(bm.verts)
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.add_box(bm, (sx * w / 2, sy * w / 2, L / 2), (chord, chord, L), mat_index)
    for b in range(bays):
        z0 = b * L / bays
        z1 = (b + 1) * L / bays
        for (ax, sx) in (("x", 1), ("x", -1), ("y", 1), ("y", -1)):
            zc, dz = (z0 + z1) / 2, (z1 - z0)
            ang = math.atan2(dz, w)
            # diagonal approximated by a rotated thin box in the face plane
            if ax == "x":
                c = (sx * w / 2, 0, zc)
                r = bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(-ang * sx, 4, "X") @ Matrix.Diagonal((chord * 0.6, math.hypot(w, dz), chord * 0.6, 1)))
            else:
                c = (0, sx * w / 2, zc)
                r = bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Rotation(ang * sx, 4, "Y") @ Matrix.Diagonal((math.hypot(w, dz), chord * 0.6, chord * 0.6, 1)))
            for f in {f for v in r["verts"] for f in v.link_faces}:
                f.material_index = mat_index
    new = bm.verts[start:] if hasattr(bm.verts, "__getitem__") else None
    bm.verts.ensure_lookup_table()
    bmesh.ops.transform(bm, matrix=T, verts=bm.verts[start:])


def crawler_crane(name, M, c, boom_len=60.0, boom_angle=62.0):
    """Orange lattice crawler crane. Hierarchy: root (yaw) > boom pivot (pitch) > hook (cable)."""
    root = geo.box_obj(name, (0, 0, 0), (0.01, 0.01, 0.01), M["steel_dark"], c)
    root.hide_render = True
    bm = bmesh.new()
    for sy in (-1, 1):
        geo.add_box(bm, (0, sy * 2.6, 0.7), (9.0, 1.3, 1.4), 1)
    geo.add_box(bm, (0, 0, 1.6), (5.0, 4.0, 0.6), 1)
    geo.add_box(bm, (-1.2, 0, 3.1), (6.5, 4.2, 2.6), 0)       # house
    geo.add_box(bm, (-4.2, 0, 3.0), (1.6, 4.2, 2.4), 2)       # counterweight
    geo.add_box(bm, (1.6, 1.6, 3.2), (2.0, 1.0, 2.0), 3)      # cab glass
    body = geo.obj_from_bm(name + "_Body", bm, [M["crane_yellow"], M["steel_dark"], M["steel_dark"], M["car_glass"]], c)
    body.parent = root
    pivot = geo.box_obj(name + "_Pivot", (2.0, 0, 3.2), (0.01, 0.01, 0.01), M["steel_dark"], c)
    pivot.hide_render = True
    pivot.parent = root
    bm = bmesh.new()
    lattice(bm, (0, 0, 0), (boom_len, 0, 0), 1.4, 0, bays=int(boom_len / 2.2))
    geo.add_box(bm, (boom_len, 0, 0), (1.6, 1.8, 1.4), 1)
    boom = geo.obj_from_bm(name + "_Boom", bm, [M["orange"], M["steel_dark"]], c)
    boom.parent = pivot
    pivot.rotation_euler = (0, -math.radians(boom_angle), 0)
    # hook block hangs from the boom tip in world space (separate, animated by shots)
    tip = Vector((2.0 + boom_len * math.cos(math.radians(boom_angle)), 0, 3.2 + boom_len * math.sin(math.radians(boom_angle))))
    hook = geo.box_obj(name + "_Hook", (tip.x, 0, tip.z - 25), (1.0, 1.0, 1.4), M["crane_yellow"], c)
    hook.parent = root
    cable = geo.box_obj(name + "_Cable", (tip.x, 0, tip.z - 12.5), (0.06, 0.06, 25.0), M["steel_dark"], c)
    cable.parent = root
    root["tip"] = tuple(tip)
    return root


def mobile_crane(name, M, c, boom_len=38.0, boom_angle=70.0):
    """Big yellow telescopic truck crane (foreground hero crane, 47-53 s)."""
    root = geo.box_obj(name, (0, 0, 0), (0.01, 0.01, 0.01), M["steel_dark"], c)
    root.hide_render = True
    bm = bmesh.new()
    geo.add_box(bm, (0, 0, 1.4), (14.0, 3.0, 1.2), 0)          # carrier
    geo.add_box(bm, (6.4, 0, 2.6), (2.2, 3.0, 1.6), 0)          # cab
    geo.add_box(bm, (7.45, 0, 2.8), (0.1, 2.6, 1.0), 2)
    for sx in (-5, 5):
        for sy in (-1, 1):
            geo.add_box(bm, (sx, sy * 3.2, 1.2), (0.5, 3.6, 0.5), 0)          # outriggers
            geo.add_box(bm, (sx, sy * 4.9, 0.3), (0.9, 0.9, 0.6), 1)
    for i in range(5):
        for sy in (-1, 1):
            geo.add_cyl(bm, (-5 + i * 2.3, sy * 1.35, 0.6), 0.6, 0.45, 14, 3, axis="Y")
    geo.add_box(bm, (-1.5, 0, 3.0), (5.5, 2.8, 2.0), 0)          # superstructure
    geo.add_box(bm, (-4.6, 0, 3.2), (1.4, 2.8, 2.4), 1)          # counterweight (black)
    body = geo.obj_from_bm(name + "_Body", bm, [M["crane_yellow"], M["steel_dark"], M["car_glass"], M["tire"]], c)
    body.parent = root
    pivot = geo.box_obj(name + "_Pivot", (-0.5, 0, 4.0), (0.01, 0.01, 0.01), M["steel_dark"], c)
    pivot.hide_render = True
    pivot.parent = root
    bm = bmesh.new()
    for k, (w, h) in enumerate(((1.6, 1.4), (1.35, 1.2), (1.1, 1.0), (0.9, 0.8))):
        seg = boom_len / 4
        geo.add_box(bm, (seg * k + seg / 2 + 0.5, 0, 0), (seg + 1.0, w, h), 0)
        for j in range(4):   # black square markings like the reference boom
            geo.add_box(bm, (seg * k + 1.5 + j * seg / 4, w / 2 + 0.01, 0), (0.5, 0.02, 0.5), 1)
            geo.add_box(bm, (seg * k + 1.5 + j * seg / 4, -w / 2 - 0.01, 0), (0.5, 0.02, 0.5), 1)
    boom = geo.obj_from_bm(name + "_Boom", bm, [M["crane_yellow"], M["steel_dark"]], c)
    boom.parent = pivot
    pivot.rotation_euler = (0, -math.radians(boom_angle), 0)
    return root


def scaffold_tower(name, M, c, h=6.0, w=2.4):
    bm = bmesh.new()
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.add_box(bm, (sx * w / 2, sy * w / 2, h / 2), (0.14, 0.14, h))
    lv = 0.0
    while lv <= h:
        for s in (-1, 1):
            geo.add_box(bm, (0, s * w / 2, lv), (w, 0.1, 0.1))
            geo.add_box(bm, (s * w / 2, 0, lv), (0.1, w, 0.1))
        lv += 1.5
    return geo.obj_from_bm(name, bm, [M["scaffold_red"]], c)


def hoarding(name, M, c, p0, p1, h=2.4):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    ob = geo.box_obj(name, ((p0 + p1) / 2).to_tuple(), (d.length, 0.15, h), M["hoarding"], c, rot_z=0)
    ob.location.z = h / 2
    ob.rotation_euler.z = math.atan2(d.y, d.x)
    return ob


def flood_mast(name, M, c, h=14.0):
    bm = bmesh.new()
    geo.add_cyl(bm, (0, 0, h / 2), 0.18, h, 8, 0)
    geo.add_box(bm, (0, 0, 0.4), (1.6, 1.6, 0.8), 2)
    for i in range(4):
        geo.add_box(bm, ((i - 1.5) * 0.7, 0.3, h), (0.6, 0.15, 0.5), 1)
    return geo.obj_from_bm(name, bm, [M["steel_dark"], M["flood"], M["crane_yellow"]], c)


def worker(name, M, c, vest=(1.0, 0.45, 0.02)):
    bm = bmesh.new()
    geo.add_box(bm, (0, 0, 0.45), (0.35, 0.25, 0.9), 0)          # legs
    geo.add_box(bm, (0, 0, 1.2), (0.5, 0.3, 0.65), 1)            # hi-vis vest
    geo.add_ico(bm, (0, 0, 1.68), 0.15, 1, 2)                    # head
    geo.add_ico(bm, (0, 0, 1.78), 0.17, 1, 3, (1, 1, 0.55))      # hard hat
    return geo.obj_from_bm(name, bm, [M["steel_dark"], M["beacon"], M["pavement"], M["crane_yellow"]], c)
