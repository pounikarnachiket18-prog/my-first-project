"""Vande Bharat chair-car interior and a seated passenger."""
import math
import bpy
from lib_core import M, box, cyl, mesh_obj, join, principled, noisy, link, empty

IW = 1.45          # inner half width
WIN_Z = (0.82, 1.78)
PITCH = 1.62


def seat(name, x, y, facing=1):
    """Reclining chair-car seat. facing=+1 faces +x."""
    fab = noisy("seat_fabric", (0.035, 0.07, 0.16), (0.06, 0.1, 0.22), 60, (0.85, 1.0), 0, 0.3)
    head = principled("seat_head", (0.62, 0.64, 0.66), 0.7)
    shell = principled("seat_shell", (0.2, 0.21, 0.23), 0.4, 0.2)
    p = []
    p.append(box(name + "_cush", (0.52, 0.48, 0.13), (x, y, 0.47), fab, bevel=0.05))
    back = box(name + "_back", (0.12, 0.48, 0.72), (x - facing * 0.28, y, 0.88), fab, bevel=0.05)
    back.rotation_euler.y = -facing * math.radians(12)
    p.append(back)
    hr = box(name + "_hr", (0.13, 0.36, 0.16), (x - facing * 0.37, y, 1.33), head, bevel=0.05)
    hr.rotation_euler.y = -facing * math.radians(12)
    p.append(hr)
    sh = box(name + "_shell", (0.06, 0.5, 0.78), (x - facing * 0.36, y, 0.84), shell, bevel=0.025)
    sh.rotation_euler.y = -facing * math.radians(12)
    p.append(sh)
    p.append(box(name + "_leg", (0.35, 0.3, 0.4), (x, y, 0.2), shell, bevel=0.02))
    for s in (-1, 1):
        p.append(box(name + "_arm", (0.45, 0.05, 0.05), (x - facing * 0.03, y + s * 0.26, 0.66), shell, bevel=0.02))
    return join(p, name)


def interior(x0=-12.0, x1=12.0, coll=None):
    wall = principled("int_wall", (0.78, 0.79, 0.8), 0.45)
    trim = principled("int_trim", (0.35, 0.37, 0.4), 0.35, 0.4)
    floor = noisy("int_floor", (0.20, 0.22, 0.26), (0.28, 0.30, 0.34), 25, (0.6, 0.8), 0, 0.1)
    glass = principled("int_glass", (0.85, 0.9, 0.92), 0.0, transmission=1.0, spec=0.3)
    led = principled("int_led", (1, 1, 1), 0.2, emit=(1.0, 0.96, 0.9), emit_str=2.0)
    L = x1 - x0
    cx = (x0 + x1) / 2
    objs = []
    objs.append(box("floor", (L, 2 * IW, 0.05), (cx, 0, -0.025), floor))
    objs.append(box("aisle", (L, 0.55, 0.004), (cx, 0.05, 0.002), principled("aisle", (0.12, 0.14, 0.2), 0.8)))
    objs.append(box("ceiling", (L, 2 * IW, 0.05), (cx, 0, 2.32), wall))
    for s in (-1, 1):
        y = s * IW
        objs.append(box(f"wall_low{s}", (L, 0.06, WIN_Z[0]), (cx, y, WIN_Z[0] / 2), wall))
        objs.append(box(f"wall_up{s}", (L, 0.06, 2.32 - WIN_Z[1]), (cx, y, (WIN_Z[1] + 2.32) / 2), wall))
        objs.append(box(f"sill{s}", (L, 0.12, 0.03), (cx, y - s * 0.05, WIN_Z[0]), trim))
        x = x0
        while x < x1:
            objs.append(box(f"pillar{s}", (0.17, 0.08, WIN_Z[1] - WIN_Z[0]), (x, y, sum(WIN_Z) / 2), wall))
            x += PITCH
        objs.append(box(f"glass{s}", (L, 0.01, WIN_Z[1] - WIN_Z[0]), (cx, y + s * 0.03, sum(WIN_Z) / 2), glass))
        # luggage rack + LED cove
        objs.append(box(f"rack{s}", (L, 0.42, 0.03), (cx, y - s * 0.24, 1.98), principled("rack", (0.6, 0.62, 0.64), 0.25, 0.9)))
        objs.append(box(f"rackedge{s}", (L, 0.03, 0.08), (cx, y - s * 0.44, 1.98), trim))
        objs.append(box(f"cove{s}", (L, 0.5, 0.18), (cx, y - s * 0.25, 2.2), wall))
        objs.append(box(f"led{s}", (L, 0.05, 0.01), (cx, y - s * 0.52, 2.12), led))
    objs.append(box("led_mid", (L, 0.08, 0.01), (cx, 0, 2.29), led))
    # seats: 2 on -y side, 3 on +y side
    x = x0 + 0.8
    i = 0
    while x < x1 - 0.5:
        for y in (-1.08, -0.6):
            objs.append(seat(f"seatL{i}", x, y))
        for y in (0.45, 0.93, 1.25 - 0.08):
            objs.append(seat(f"seatR{i}", x, y if y < 1.1 else 1.13))
        x += 1.0
        i += 1
    return objs


def passenger(name, loc, look=0.0):
    """Seated man, light-blue shirt, dark trousers; origin at seat cushion top. look = head yaw (rad)."""
    skin = principled("skin", (0.42, 0.25, 0.16), 0.45)
    shirt = noisy("shirt", (0.55, 0.66, 0.8), (0.62, 0.72, 0.85), 30, (0.7, 0.9), 0, 0.15)
    trousers = principled("trousers", (0.04, 0.045, 0.06), 0.7)
    hair = principled("hair", (0.015, 0.012, 0.01), 0.5)
    root = empty(name, loc)
    p = []
    torso = cyl(name + "_torso", 0.17, 0.58, (0, 0, 0.36), mat=shirt, verts=24)
    torso.scale = (0.78, 1.15, 1)
    p.append(torso)
    p.append(cyl(name + "_shoulders", 0.08, 0.44, (0, 0, 0.62), (math.radians(90), 0, 0), shirt, 16))
    p.append(cyl(name + "_neck", 0.055, 0.12, (0.0, 0, 0.72), mat=skin, verts=16))
    for s in (-1, 1):
        ua = cyl(name + "_ua", 0.055, 0.32, (0.04, s * 0.23, 0.48), (0, math.radians(-15), 0), shirt, 14)
        p.append(ua)
        fa = cyl(name + "_fa", 0.045, 0.3, (0.2, s * 0.2, 0.3), (0, math.radians(75), 0), skin, 14)
        p.append(fa)
        p.append(cyl(name + "_thigh", 0.08, 0.45, (0.2, s * 0.1, 0.06), (0, math.radians(90), 0), trousers, 16))
        p.append(cyl(name + "_shin", 0.065, 0.45, (0.43, s * 0.1, -0.2), (0, 0, 0), trousers, 16))
    body = join(p, name + "_body")
    body.parent = root
    head = empty(name + "_head", (0.02, 0, 0.84))
    head.parent = root
    hp = []
    import bmesh
    for nm, r, mat, off, sc in (("_cranium", 0.105, skin, (0, 0, 0.02), (1.05, 0.9, 1.2)),
                                ("_jaw", 0.075, skin, (0.025, 0, -0.06), (1.05, 0.95, 0.9)),
                                ("_hair", 0.11, hair, (-0.012, 0, 0.06), (1.05, 0.95, 0.9))):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=r)
        me = bpy.data.meshes.new(name + nm)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(name + nm, me)
        link(o)
        o.location = off
        o.scale = sc
        me.materials.append(mat)
        for poly in me.polygons:
            poly.use_smooth = True
        hp.append(o)
    # ear + nose hints
    for s in (-1, 1):
        hp.append(cyl(name + "_ear", 0.03, 0.02, (0, s * 0.105, 0.02), (math.radians(90), 0, 0), skin, 12))
    hp.append(cyl(name + "_nose", 0.018, 0.05, (0.11, 0, 0.0), (0, math.radians(90), 0), skin, 10))
    h = join(hp, name + "_headgeo")
    # hair object was joined after cranium -> keep hair slightly behind/up by construction
    h.parent = head
    head.rotation_euler.z = look
    return root
