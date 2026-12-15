"""Shared, procedural asset library for the 5-phase ATM heist film.

Phases import build_scene() and get identical models, materials, lighting,
camera body and render settings.  Do not redesign anything here between
phases; add new assets (cash box, notes, ink...) as new functions instead.

World layout (metres, Z up):
  * bank facade face on the plane y = 0, building extends toward +y
  * plaza / pavement in front of it (y < 0)
  * ATM kiosk base centre at ATM_HOME, front faces -y
  * pickup parked parallel to the facade, nose toward -x, rear near the ATM
"""
import math
import bpy
from mathutils import Vector, Matrix

from . import materials as mats

ATM_HOME = Vector((0.0, -0.42, 0.0))
TRUCK_HOME = Vector((-5.15, -2.15, 0.0))      # truck origin (mid wheelbase, ground)
ATM_W, ATM_D, ATM_H = 0.78, 0.66, 1.80
CHAIN_Z = 0.98                                # wrap height on the ATM (local)
HITCH_LOCAL = Vector((2.78, 0.0, 0.44))       # chain shackle on the truck (local)
WHEEL_R = 0.38
LINK_PITCH = 0.094                            # chain link pitch (inner length)

M = {}


# ------------------------------------------------------------ primitives ---
def _link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def box(name, size, loc, mat, bevel=0.0, parent=None, seg=2, rot=None):
    sx, sy, sz = (s / 2 for s in size)
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
         (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    o = bpy.data.objects.new(name, me)
    o.location = loc
    if rot:
        o.rotation_euler = rot
    if mat:
        me.materials.append(mat)
    if bevel > 0:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width = bevel
        b.segments = seg
        b.limit_method = "ANGLE"
        b.harden_normals = False
    _link(o)
    if parent:
        o.parent = parent
    for p in me.polygons:
        p.use_smooth = bevel > 0
    return o


def poly_prism(name, profile_xz, depth, loc, mat, parent=None, bevel=0.0):
    """Extrude a closed XZ profile along Y (depth centred on 0)."""
    n = len(profile_xz)
    d = depth / 2
    v = [(x, -d, z) for x, z in profile_xz] + [(x, d, z) for x, z in profile_xz]
    f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        f.append((i, j, n + j, n + i))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    me.validate()
    o = bpy.data.objects.new(name, me)
    o.location = loc
    if mat:
        me.materials.append(mat)
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width = bevel
        b.segments = 2
        b.limit_method = "ANGLE"
    _link(o)
    if parent:
        o.parent = parent
    return o


def cyl(name, r, depth, loc, mat, axis="Z", verts=32, parent=None, bevel=0.0, smooth=True):
    v, f = [], []
    for i in range(verts):
        a = 2 * math.pi * i / verts
        v.append((r * math.cos(a), r * math.sin(a), -depth / 2))
        v.append((r * math.cos(a), r * math.sin(a), depth / 2))
    for i in range(verts):
        j = (i + 1) % verts
        f.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    f.append(tuple(2 * i for i in range(verts))[::-1])
    f.append(tuple(2 * i + 1 for i in range(verts)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.update()
    o = bpy.data.objects.new(name, me)
    o.location = loc
    if axis == "X":
        o.rotation_euler = (0, math.pi / 2, 0)
    elif axis == "Y":
        o.rotation_euler = (math.pi / 2, 0, 0)
    if mat:
        me.materials.append(mat)
    for p in me.polygons[:verts]:
        p.use_smooth = smooth
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width = bevel
        b.segments = 2
        b.limit_method = "ANGLE"
    _link(o)
    if parent:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    o.location = loc
    o.empty_display_size = 0.2
    _link(o)
    if parent:
        o.parent = parent
    return o


def text(name, body, size, loc, mat, font_path, parent=None, extrude=0.006, rot=(math.pi / 2, 0, 0), spacing=1.0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(font_path, check_existing=True)
    cu.size = size
    cu.extrude = extrude
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.space_character = spacing
    o = bpy.data.objects.new(name, cu)
    o.location = loc
    o.rotation_euler = rot
    cu.materials.append(mat)
    _link(o)
    if parent:
        o.parent = parent
    return o


def boolean_cut(target, cutter):
    """Boolean difference that runs before the target's bevel."""
    bev = target.modifiers.get("bevel")
    bw = bseg = None
    if bev:
        bw, bseg = bev.width, bev.segments
        target.modifiers.remove(bev)
    m = target.modifiers.new("cut_" + cutter.name, "BOOLEAN")
    m.operation = "DIFFERENCE"
    m.object = cutter
    m.solver = "EXACT"
    cutter.hide_render = True
    cutter.hide_viewport = True
    if bw:
        b = target.modifiers.new("bevel", "BEVEL")
        b.width, b.segments, b.limit_method = bw, bseg, "ANGLE"
    return m


SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


# ------------------------------------------------------------------ bank ---
def build_bank():
    root = empty("BANK_ROOT")
    H = 4.25
    X0, X1 = -12.0, 3.2
    # main brick wall (thick slab, front face at y=0)
    wall = box("Bank wall", (X1 - X0, 8.0, H), ((X0 + X1) / 2, 4.0, H / 2), M["brick"], parent=root)
    # openings: windows and the door are inset boxes in front of the wall
    def window(x0, x1, z0, z1, blinds=True, name="Window"):
        w, h = x1 - x0, z1 - z0
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        # dark recess
        box(name + " recess", (w, 0.01, h), (cx, -0.004, cz), M["interior"], parent=root)
        fr = 0.07
        for (sx, sz, px, pz) in ((w + 2 * fr, fr, cx, z1 + fr / 2), (w + 2 * fr, fr, cx, z0 - fr / 2),
                                 (fr, h, x0 - fr / 2, cz), (fr, h, x1 + fr / 2, cz)):
            box(name + " frame", (sx, 0.10, sz), (px, -0.04, pz), M["door_frame"], bevel=0.008, parent=root)
        # mullion + transom
        box(name + " transom", (w, 0.08, 0.05), (cx, -0.035, z1 - h * 0.28), M["door_frame"], parent=root)
        box(name + " mullion", (0.05, 0.08, h), (cx, -0.035, cz), M["door_frame"], parent=root)
        box(name + " glass", (w, 0.006, h), (cx, -0.034, cz), M["win_glass"], parent=root)
        if blinds:
            n = int(h / 0.06)
            for i in range(n):
                z = z1 - 0.04 - i * 0.06
                if z < z1 - h * 0.62:
                    break
                box(name + " slat", (w - 0.04, 0.004, 0.035), (cx, -0.018, z), M["blinds"],
                    parent=root, rot=(0.5, 0, 0))
        # stone sill
        box(name + " sill", (w + 0.32, 0.18, 0.08), (cx, -0.08, z0 - 0.11), M["cream"], bevel=0.01, parent=root)

    def door(x0, x1, name="Door"):
        z0, z1 = 0.0, 2.75
        w, h = x1 - x0, z1 - z0
        cx = (x0 + x1) / 2
        box(name + " recess", (w, 0.01, h), (cx, -0.004, h / 2), M["interior"], parent=root)
        fr = 0.08
        box(name + " head", (w + 2 * fr, 0.12, fr), (cx, -0.05, z1 + fr / 2), M["door_frame"], bevel=0.008, parent=root)
        for px in (x0 - fr / 2, x1 + fr / 2, cx):
            box(name + " jamb", (fr if px != cx else 0.05, 0.12, h), (px, -0.05, h / 2), M["door_frame"], bevel=0.008, parent=root)
        box(name + " transom", (w, 0.1, 0.06), (cx, -0.045, 2.3), M["door_frame"], parent=root)
        box(name + " glass", (w, 0.01, h), (cx, -0.035, h / 2), M["win_glass"], parent=root)
        for hx in (cx - 0.09, cx + 0.09):
            cyl(name + " handle", 0.016, 0.55, (hx, -0.11, 1.1), M["chrome"], parent=root)
        # rolling-shutter housing (common on Indian bank branches)
        box(name + " shutter box", (w + 0.3, 0.22, 0.26), (cx, -0.11, z1 + 0.25), M["cream_dark"], bevel=0.015, parent=root)
        for gx in (x0 - 0.1, x1 + 0.1):
            box(name + " shutter guide", (0.05, 0.07, h), (gx, -0.07, h / 2), M["gunmetal"], parent=root)

    window(0.55, 2.55, 0.62, 2.78, name="Window ATM")
    door(-2.95, -1.05, name="Main door")
    window(-7.3, -3.7, 0.62, 2.78, name="Window W2")
    window(-11.2, -8.3, 0.62, 2.78, name="Window W3")

    # brick piers / pilasters
    for px in (X1 - 0.18, X0 + 0.18, -8.0 + 0.0):
        box("Pilaster", (0.36, 0.14, H - 0.4), (px, -0.07, (H - 0.4) / 2), M["brick"], parent=root)
        box("Pilaster cap", (0.44, 0.2, 0.14), (px, -0.09, H - 0.47), M["cream"], bevel=0.01, parent=root)
    # base plinth band
    box("Plinth", (X1 - X0, 0.08, 0.32), ((X0 + X1) / 2, -0.04, 0.16), M["cream_dark"], parent=root)
    # lintel band above openings
    box("Lintel band", (X1 - X0, 0.1, 0.12), ((X0 + X1) / 2, -0.05, 2.98), M["cream"], bevel=0.01, parent=root)
    # maroon sign band with cream lettering
    sign = box("Sign band", (6.9, 0.16, 0.66), (-4.05, -0.12, 3.43), M["maroon"], bevel=0.02, parent=root)
    box("Sign edge", (6.98, 0.12, 0.74), (-4.05, -0.06, 3.43), M["cream_dark"], bevel=0.01, parent=root)
    text("Sign BANK", "BANK", 0.50, (-4.05, -0.215, 3.43), M["letter_cream"], SERIF, parent=root,
         extrude=0.012, spacing=1.15)
    # sconce lamp between door and ATM
    box("Sconce back", (0.12, 0.05, 0.26), (-0.72, -0.025, 2.25), M["door_frame"], parent=root)
    box("Sconce glass", (0.1, 0.1, 0.2), (-0.72, -0.1, 2.25), M["lamp_glow"], bevel=0.01, parent=root)
    # cornice: frieze, dentils, crown
    box("Frieze", (X1 - X0 + 0.2, 0.14, 0.14), ((X0 + X1) / 2, -0.07, H - 0.05), M["cream"], parent=root)
    nd = int((X1 - X0) / 0.16)
    me = None
    for i in range(nd):
        x = X0 + 0.08 + i * 0.16
        box("Dentil", (0.08, 0.12, 0.1), (x, -0.16, H + 0.07), M["cream"], parent=root)
    box("Cornice mid", (X1 - X0 + 0.3, 0.30, 0.10), ((X0 + X1) / 2, -0.10, H + 0.17), M["cream"], bevel=0.015, parent=root)
    box("Cornice crown", (X1 - X0 + 0.4, 0.40, 0.09), ((X0 + X1) / 2, -0.12, H + 0.26), M["cream_dark"], bevel=0.02, parent=root)
    box("Parapet", (X1 - X0, 0.3, 0.35), ((X0 + X1) / 2, 0.2, H + 0.45), M["brick"], parent=root)
    box("Parapet cap", (X1 - X0 + 0.1, 0.38, 0.06), ((X0 + X1) / 2, 0.2, H + 0.65), M["cream"], parent=root)

    # neighbouring buildings
    nb = box("Neighbour right", (6.0, 8.0, 4.6), (X1 + 3.0, 4.05, 2.3), M["stucco"], parent=root)
    box("Neighbour right band", (6.0, 0.12, 0.25), (X1 + 3.0, -0.06, 4.45), M["cream_dark"], parent=root)
    box("Neighbour right window", (1.6, 0.05, 2.0), (X1 + 1.6, -0.01, 1.6), M["solid_glass"], parent=root)
    box("Neighbour right door", (1.1, 0.05, 2.4), (X1 + 3.6, -0.01, 1.2), M["door_frame"], parent=root)
    nl = box("Neighbour left", (7.0, 8.0, 3.7), (X0 - 3.5, 4.4, 1.85), M["stucco"], parent=root)
    box("Neighbour left parapet", (7.2, 0.3, 0.25), (X0 - 3.5, 0.45, 3.82), M["cream_dark"], parent=root)
    box("Neighbour left glass", (5.5, 0.05, 2.0), (X0 - 3.5, 0.38, 1.4), M["solid_glass"], parent=root)
    awn = poly_prism("Awning", [(-0.0, 0.0), (0.0, 0.12), (0.9, -0.25), (0.9, -0.37)], 5.8,
                     (X0 - 3.5, 0.0, 2.75), M["maroon"], parent=root)
    awn.rotation_euler = (0, 0, -math.pi / 2)
    nl2 = box("Far building", (8, 8, 6.0), (X0 - 11.0, 6.0, 3.0), M["cream_dark"], parent=root)
    # street lamp + palm silhouettes far left (as in the reference)
    cyl("Lamp post", 0.06, 4.2, (X0 - 8.0, -5.5, 2.1), M["sky_dark"], parent=root)
    box("Lamp head", (0.35, 0.2, 0.12), (X0 - 8.0, -5.5, 4.25), M["sky_dark"], parent=root)
    cyl("Palm trunk", 0.12, 5.0, (X0 - 12.0, -2.0, 2.5), M["door_frame"], parent=root)
    for i in range(7):
        a = i * 2 * math.pi / 7
        lf = box("Palm leaf", (1.8, 0.35, 0.03), (X0 - 12.0 + 0.8 * math.cos(a), -2.0 + 0.8 * math.sin(a), 4.85),
                 M["leaf"], parent=root)
        lf.rotation_euler = (0.0, 0.35, a)
    return root


def build_ground():
    me = bpy.data.meshes.new("Plaza")
    s = 70
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new("Plaza", me)
    me.materials.append(M["concrete"])
    _link(o)
    # kerb line where facade meets pavement
    box("Footing", (60, 0.3, 0.03), (-4, -0.15, 0.015), M["cream_dark"])
    return o


# ------------------------------------------------------------------- ATM ---
def build_atm():
    """Free-standing ATM kiosk.  Returns (root, body, door).  root origin is the
    base centre on the ground; body is parented to a pivot so the kiosk can
    tip on any bottom edge.  Front faces -y."""
    root = empty("ATM_ROOT", ATM_HOME)
    pivot = empty("ATM_PIVOT", (0, 0, 0), parent=root)
    body = empty("ATM_BODY", (0, 0, 0), parent=pivot)
    W, D = ATM_W, ATM_D
    hw, hd = W / 2, D / 2
    # plinth
    box("ATM plinth", (W + 0.08, D + 0.06, 0.08), (0, 0, 0.04), M["charcoal_dark"], bevel=0.01, parent=body)
    # main charcoal shell
    box("ATM shell lower", (W, D, 0.92), (0, 0, 0.08 + 0.46), M["charcoal"], bevel=0.012, parent=body)
    box("ATM shell upper", (W, D - 0.06, 0.78), (0, 0.03, 1.0 + 0.39), M["charcoal"], bevel=0.012, parent=body)
    # mustard front frame (two stiles + top header frame)
    for sx in (-hw + 0.03, hw - 0.03):
        box("ATM stile", (0.065, 0.06, 1.70), (sx, -hd + 0.0, 0.08 + 0.85), M["mustard"], bevel=0.012, parent=body)
    box("ATM header frame", (W + 0.01, 0.08, 0.16), (0, -hd + 0.03, 1.70), M["mustard"], bevel=0.012, parent=body)
    # canopy / hood
    box("ATM hood", (W + 0.08, D + 0.12, 0.06), (0, -0.03, 1.80), M["mustard"], bevel=0.015, parent=body)
    # header plate with ATM lettering (original kiosk label from the reference)
    box("ATM header plate", (W - 0.16, 0.02, 0.10), (0, -hd - 0.01, 1.70), M["charcoal_dark"], parent=body)
    text("ATM label", "ATM", 0.065, (0, -hd - 0.024, 1.70), M["letter_cream"], SANS_B, parent=body,
         extrude=0.002, spacing=1.4)
    # side panels: mustard edge strips
    for sx in (-hw - 0.004, hw + 0.004):
        box("ATM side strip", (0.01, 0.05, 1.70), (sx, hd - 0.04, 0.93), M["mustard"], parent=body)
        box("ATM side panel", (0.01, D - 0.16, 1.55), (sx, 0.0, 0.92), M["charcoal_dark"], bevel=0.004, parent=body)
    # upper fascia (recessed, dark)
    box("ATM fascia", (W - 0.13, 0.03, 0.62), (0, -hd + 0.035, 1.30), M["charcoal_dark"], parent=body)
    # screen with bezel
    box("ATM bezel", (0.34, 0.03, 0.27), (-0.04, -hd + 0.01, 1.38), M["slot"], bevel=0.008, parent=body)
    box("ATM screen", (0.29, 0.01, 0.21), (-0.04, -hd - 0.007, 1.38), M["screen"], parent=body)
    # side function keys
    for i in range(4):
        for sx in (-0.235, 0.155):
            box("ATM fkey", (0.03, 0.02, 0.022), (sx, -hd + 0.0, 1.30 + i * 0.045), M["keys"], parent=body)
    # card slot + receipt
    box("ATM card bezel", (0.07, 0.03, 0.05), (0.25, -hd + 0.0, 1.43), M["console"], bevel=0.006, parent=body)
    box("ATM card slot", (0.05, 0.01, 0.006), (0.25, -hd - 0.016, 1.43), M["slot"], parent=body)
    box("ATM receipt", (0.08, 0.03, 0.03), (0.25, -hd + 0.0, 1.30), M["console"], bevel=0.005, parent=body)
    # cash dispenser slot
    box("ATM dispenser bezel", (0.30, 0.04, 0.05), (-0.02, -hd + 0.0, 1.195), M["console"], bevel=0.008, parent=body)
    box("ATM dispenser slot", (0.24, 0.01, 0.012), (-0.02, -hd - 0.021, 1.195), M["slot"], parent=body)
    # keypad console tray (angled, silver)
    tray = poly_prism("ATM console tray", [(-0.0, 0.0), (0.0, 0.10), (0.16, 0.06), (0.16, -0.02)],
                      W - 0.12, (0, -hd + 0.01, 1.03), M["console"], parent=body, bevel=0.008)
    tray.rotation_euler = (0, 0, -math.pi / 2)
    # keypad buttons on the tray (follow tray slope)
    slope = math.atan2(0.04, 0.16)
    for r in range(4):
        for c in range(3):
            k = box("ATM key", (0.035, 0.028, 0.012),
                    (-0.05 + c * 0.045, -hd - 0.035 - r * 0.033, 1.123 - r * 0.0085), M["keys"], parent=body)
            k.rotation_euler = (-slope, 0, 0)
    for r in range(4):
        k = box("ATM cmd key", (0.05, 0.028, 0.012), (0.10, -hd - 0.035 - r * 0.033, 1.123 - r * 0.0085),
                (M["mustard"] if r == 3 else M["keys"]), parent=body)
        k.rotation_euler = (-slope, 0, 0)
    # vent grille between tray and safe door
    for i in range(6):
        box("ATM vent", (0.30, 0.01, 0.008), (0.0, -hd - 0.002, 0.93 - i * 0.018), M["slot"], parent=body)
    # lower safe door (mustard) on a hinge empty so later phases can open it
    hinge = empty("ATM_DOOR_HINGE", (-hw + 0.06, -hd - 0.012, 0.0), parent=body)
    door = box("ATM safe door", (W - 0.13, 0.025, 0.66), (hw - 0.06 - 0.0 - (W - 0.13) / 2 + 0.0 - 0.005, 0.0, 0.47),
               M["mustard"], bevel=0.01, parent=hinge)
    door.location.x = (W - 0.13) / 2 + 0.005
    box("ATM door handle", (0.12, 0.02, 0.018), ((W - 0.13) / 2 + 0.005, -0.02, 0.74), M["slot"], parent=hinge)
    box("ATM door inset", (W - 0.25, 0.006, 0.52), ((W - 0.13) / 2 + 0.005, -0.014, 0.46), M["mustard"],
        bevel=0.004, parent=hinge)
    return root, pivot, body, hinge


# ----------------------------------------------------------------- truck ---
def build_truck():
    """Classic square-body pickup (same model as the reference), matte black.
    Origin: mid wheelbase on the ground; nose toward local -x."""
    root = empty("TRUCK_ROOT", TRUCK_HOME)
    body = empty("TRUCK_BODY", (0, 0, 0), parent=root)
    P, T = M["truck_paint"], M["truck_trim"]
    Wd = 1.96
    FA, RA = -1.62, 1.55         # axle x positions
    # chassis / underbody
    box("Truck frame", (4.6, 1.2, 0.18), (0.2, 0, 0.42), M["gunmetal"], parent=body)
    # front clip: hood + fenders (one block with wheel-arch cut)
    front = box("Truck front", (1.72, Wd, 0.66), (-1.62, 0, 0.84), P, bevel=0.035, seg=3, parent=body)
    hood_top = box("Truck hood crown", (1.6, 1.5, 0.05), (-1.62, 0, 1.18), P, bevel=0.02, parent=body)
    # cab lower + greenhouse
    cab = box("Truck cab", (1.55, Wd, 0.72), (0.03, 0, 0.87), P, bevel=0.035, seg=3, parent=body)
    gh = poly_prism("Truck greenhouse", [(-0.72, 0.0), (0.66, 0.0), (0.62, 0.62), (-0.30, 0.62)], 1.80,
                    (0.06, 0, 1.22), P, parent=body, bevel=0.03)
    # glass: windshield, side windows, rear window
    ws = poly_prism("Truck windshield", [(-0.68, 0.04), (-0.62, 0.04), (-0.26, 0.58), (-0.32, 0.58)], 1.62,
                    (0.06, 0, 1.22), M["car_glass"], parent=body)
    for sy in (-0.905, 0.905):
        poly_prism("Truck side window", [(-0.58, 0.07), (0.50, 0.07), (0.48, 0.55), (-0.25, 0.55)], 0.01,
                   (0.06, sy, 1.22), M["car_glass"], parent=body)
    box("Truck rear window", (0.01, 1.3, 0.42), (0.70, 0, 1.53), M["car_glass"], parent=body)
    # bed: floor + sides + tailgate
    bx0, bx1 = 0.86, 2.58
    box("Truck bed floor", (bx1 - bx0, Wd - 0.1, 0.06), ((bx0 + bx1) / 2, 0, 0.72), T, parent=body)
    for sy in (-(Wd / 2 - 0.04), Wd / 2 - 0.04):
        box("Truck bed side", (bx1 - bx0, 0.08, 0.68), ((bx0 + bx1) / 2, sy, 0.88), P, bevel=0.03, seg=3, parent=body)
        box("Truck bed rail", (bx1 - bx0, 0.12, 0.04), ((bx0 + bx1) / 2, sy, 1.235), T, bevel=0.01, parent=body)
    box("Truck bed front", (0.08, Wd, 0.68), (bx0, 0, 0.88), P, bevel=0.02, parent=body)
    box("Truck tailgate", (0.08, Wd - 0.04, 0.62), (bx1, 0, 0.88), P, bevel=0.025, seg=3, parent=body)
    box("Truck tailgate panel", (0.02, Wd - 0.5, 0.36), (bx1 + 0.04, 0, 0.88), M["truck_stripe"], bevel=0.01, parent=body)
    # wheel arches (cut) — cutters live in body space
    c1 = cyl("Arch cutter front", WHEEL_R + 0.09, Wd + 0.4, (FA, 0, 0.42), None, axis="Y", parent=body)
    boolean_cut(front, c1)
    for o in [ob for ob in body.children if ob.name.startswith("Truck bed side")]:
        c2 = cyl("Arch cutter rear", WHEEL_R + 0.09, Wd + 0.4, (RA, 0, 0.42), None, axis="Y", parent=body)
        boolean_cut(o, c2)
    # flared arch trims
    for x in (FA, RA):
        for sy in (-Wd / 2 - 0.01, Wd / 2 + 0.01):
            pts = []
            for i in range(13):
                a = math.pi * i / 12
                pts.append(((WHEEL_R + 0.12) * math.cos(a), (WHEEL_R + 0.12) * math.sin(a)))
            for i in range(12, -1, -1):
                a = math.pi * i / 12
                pts.append(((WHEEL_R + 0.08) * math.cos(a), (WHEEL_R + 0.08) * math.sin(a)))
            poly_prism("Truck arch lip", pts, 0.05, (x, sy, 0.42), P, parent=body)
    # side stripe (satin) + door seam + handle + mirror
    for sy in (-Wd / 2 - 0.004, Wd / 2 + 0.004):
        box("Truck stripe", (4.85, 0.006, 0.035), (0.05, sy, 0.98), M["truck_stripe"], parent=body)
        box("Truck door seam", (0.008, 0.006, 0.66), (0.66, sy, 0.87), M["slot"], parent=body)
        box("Truck door seam f", (0.008, 0.006, 0.66), (-0.72, sy, 0.87), M["slot"], parent=body)
        box("Truck handle", (0.16, 0.02, 0.035), (0.45, sy * 1.006, 1.12), M["chrome"], bevel=0.005, parent=body)
        box("Truck mirror arm", (0.04, 0.16, 0.03), (-0.62, sy * 1.05, 1.35), M["truck_trim"], parent=body)
        box("Truck mirror", (0.06, 0.12, 0.2), (-0.60, sy * 1.12, 1.42), M["truck_trim"], bevel=0.01, parent=body)
        box("Truck marker", (0.06, 0.01, 0.04), (-2.35, sy, 0.92), M["amber"], parent=body)
        box("Truck rear marker", (0.06, 0.01, 0.04), (2.45, sy, 0.92), M["tail_red"], parent=body)
    # grille, headlamps, front bumper
    box("Truck grille", (0.04, 1.62, 0.36), (-2.49, 0, 0.88), M["truck_trim"], bevel=0.01, parent=body)
    for i in range(5):
        box("Truck grille bar", (0.02, 1.5, 0.018), (-2.515, 0, 0.75 + i * 0.065), M["gunmetal"], parent=body)
    for sy in (-0.62, -0.40, 0.40, 0.62):
        box("Truck headlamp", (0.03, 0.17, 0.14), (-2.52, sy, 0.90), M["headlamp"], bevel=0.01, parent=body)
    box("Truck front bumper", (0.14, Wd + 0.06, 0.18), (-2.55, 0, 0.52), M["chrome"], bevel=0.03, parent=body)
    # rear bumper, tail lamps, hitch
    box("Truck rear bumper", (0.14, Wd + 0.04, 0.17), (2.66, 0, 0.53), M["chrome"], bevel=0.03, parent=body)
    for sy in (-(Wd / 2 - 0.08), Wd / 2 - 0.08):
        box("Truck tail lamp", (0.03, 0.12, 0.30), (2.62, sy, 0.95), M["tail_red"], bevel=0.008, parent=body)
    box("Truck receiver", (0.25, 0.07, 0.07), (2.66, 0, 0.42), M["gunmetal"], parent=body)
    cyl("Truck hitch ball", 0.035, 0.05, (HITCH_LOCAL.x - 0.03, 0, 0.47), M["chrome"], parent=body)
    # shackle the chain hooks into
    sh = bpy.data.objects.new("Truck shackle", _link_mesh(0.035, 0.012))
    _link(sh)
    sh.parent = body
    sh.location = HITCH_LOCAL
    sh.rotation_euler = (math.pi / 2, 0, 0)
    sh.data.materials.append(M["gunmetal"])
    # exhaust tip
    cyl("Truck exhaust", 0.035, 0.18, (2.45, 0.6, 0.38), M["gunmetal"], axis="X", parent=body)
    # wheels
    wheels = []
    for x in (FA, RA):
        for sy in (-0.83, 0.83):
            w = empty("Wheel", (x, sy, WHEEL_R), parent=root)
            tyre = cyl("Tyre", WHEEL_R, 0.25, (0, 0, 0), M["rubber"], axis="Y", verts=40, parent=w, bevel=0.04)
            # tread blocks so spin reads on camera
            for i in range(24):
                a = 2 * math.pi * i / 24
                tb = box("Tread", (0.05, 0.24, 0.025), (math.sin(a) * (WHEEL_R + 0.002), 0, math.cos(a) * (WHEEL_R + 0.002)),
                         M["rubber"], parent=w)
                tb.rotation_euler = (0, a, 0)
            side = -1 if sy < 0 else 1
            cyl("Rim", 0.22, 0.02, (0, side * 0.12, 0), M["chrome"], axis="Y", verts=32, parent=w, bevel=0.01)
            cyl("Hubcap", 0.10, 0.04, (0, side * 0.135, 0), M["chrome"], axis="Y", verts=24, parent=w, bevel=0.01)
            for i in range(6):
                a = 2 * math.pi * i / 6
                cyl("Lug", 0.012, 0.03, (math.cos(a) * 0.15, side * 0.135, math.sin(a) * 0.15), M["gunmetal"],
                    axis="Y", verts=8, parent=w)
            wheels.append(w)
    return root, body, wheels


# ----------------------------------------------------------------- chain ---
def _link_mesh(half_len, wire, inner_w=0.022, segs=10, ring=8):
    """One oval chain link lying in the XY plane, centred at the origin."""
    path = []
    for i in range(segs + 1):
        a = -math.pi / 2 + math.pi * i / segs
        path.append((half_len + inner_w * math.cos(a), inner_w * math.sin(a)))
    for i in range(segs + 1):
        a = math.pi / 2 + math.pi * i / segs
        path.append((-half_len + inner_w * math.cos(a), inner_w * math.sin(a)))
    n = len(path)
    verts, faces = [], []
    for i, (x, y) in enumerate(path):
        px, py = path[(i + 1) % n]
        qx, qy = path[i - 1]
        tx, ty = px - qx, py - qy
        L = math.hypot(tx, ty)
        tx, ty = tx / L, ty / L
        nx, ny = ty, -tx  # outward normal in plane
        for j in range(ring):
            b = 2 * math.pi * j / ring
            verts.append((x + nx * wire * math.cos(b), y + ny * wire * math.cos(b), wire * math.sin(b)))
    for i in range(n):
        for j in range(ring):
            a = i * ring + j
            b = i * ring + (j + 1) % ring
            c = ((i + 1) % n) * ring + (j + 1) % ring
            d = ((i + 1) % n) * ring + j
            faces.append((a, b, c, d))
    me = bpy.data.meshes.new("chain link")
    me.from_pydata(verts, [], faces)
    for p in me.polygons:
        p.use_smooth = True
    me.update()
    return me


def chain_unit_mesh(name):
    """Two interlocked links (flat + upright) = one array unit of length 2*pitch."""
    import bmesh
    p = LINK_PITCH
    half = p / 2
    wire = 0.0115
    me_a = _link_mesh(half, wire)
    bm = bmesh.new()
    bm.from_mesh(me_a)
    bm2 = bmesh.new()
    bm2.from_mesh(me_a)
    bmesh.ops.rotate(bm2, verts=bm2.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"))
    bmesh.ops.translate(bm2, verts=bm2.verts, vec=(p, 0, 0))
    tmp = bpy.data.meshes.new("tmp")
    bm2.to_mesh(tmp)
    bm.from_mesh(tmp)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(half + 0.0, 0, 0))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    bm2.free()
    bpy.data.meshes.remove(tmp)
    bpy.data.meshes.remove(me_a)
    for pg in me.polygons:
        pg.use_smooth = True
    return me


def chain_on_curve(name, curve_obj, length, parent=None):
    """Chain links of a fixed real length deformed along curve_obj."""
    me = chain_unit_mesh(name + " unit")
    o = bpy.data.objects.new(name, me)
    me.materials.append(M["steel"])
    _link(o)
    arr = o.modifiers.new("array", "ARRAY")
    arr.fit_type = "FIXED_COUNT"
    arr.count = max(1, int(round(length / (2 * LINK_PITCH))))
    arr.use_relative_offset = False
    arr.use_constant_offset = True
    arr.constant_offset_displace = (2 * LINK_PITCH, 0, 0)
    arr.use_merge_vertices = False
    cm = o.modifiers.new("curve", "CURVE")
    cm.object = curve_obj
    cm.deform_axis = "POS_X"
    if parent:
        o.parent = parent
    return o


def make_poly_curve(name, pts, cyclic=False, parent=None):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.twist_mode = "Z_UP"
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
    sp.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, cu)
    _link(o)
    if parent:
        o.parent = parent
    return o


def build_atm_wrap(atm_body):
    """Closed loop of chain wrapped around the ATM at CHAIN_Z (local)."""
    hw, hd, r = ATM_W / 2 + 0.018, ATM_D / 2 + 0.03, 0.05
    pts = []
    corners = [(hw - r, -hd + r, -math.pi / 2), (hw - r, hd - r, 0.0), (-hw + r, hd - r, math.pi / 2),
               (-hw + r, -hd + r, math.pi)]
    # start at front-left corner (anchor of the span) and go round
    order = [3, 0, 1, 2]
    for k in order:
        cx, cy, a0 = corners[k]
        for i in range(5):
            a = a0 + (math.pi / 2) * i / 4
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a), CHAIN_Z))
    cv = make_poly_curve("ATM wrap curve", pts, cyclic=True, parent=atm_body)
    cv.hide_render = True
    per = 2 * (2 * hw + 2 * hd) - 8 * r + 2 * math.pi * r
    ch = chain_on_curve("ATM wrap chain", cv, per, parent=atm_body)
    ch.location = (0, 0, 0)
    ch.modifiers["array"].count = int(per / (2 * LINK_PITCH))
    return ch


def atm_anchor_local():
    """Point on the wrap where the span to the truck begins (front-left corner)."""
    return Vector((-ATM_W / 2 - 0.02, -ATM_D / 2 - 0.03, CHAIN_Z))


# --------------------------------------------------------------- lighting ---
def build_world_and_light():
    scn = bpy.context.scene
    w = bpy.data.worlds.get("Heist sky") or bpy.data.worlds.new("Heist sky")
    scn.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_WORLD":
            nt.nodes.remove(n)
    out = [n for n in nt.nodes if n.type == "OUTPUT_WORLD"][0]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    el = ramp.color_ramp.elements
    el[0].position = 0.0
    el[0].color = mats.srgb("#c9d8ea")
    el[1].position = 0.55
    el[1].color = mats.srgb("#5d93dc")
    e2 = el.new(0.12)
    e2.color = mats.srgb("#a9c6ec")
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.0
    nt.links.new(ramp.outputs[0], bg.inputs[0])
    # camera sees the sky slightly brighter than it lights the scene
    lp = nt.nodes.new("ShaderNodeLightPath")
    bg2 = nt.nodes.new("ShaderNodeBackground")
    bg2.inputs["Strength"].default_value = 0.55
    nt.links.new(ramp.outputs[0], bg2.inputs[0])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(bg2.outputs[0], mix.inputs[1])
    nt.links.new(bg.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    # warm late-morning sun from front-left, high enough to light the facade
    sd = bpy.data.lights.new("Sun", "SUN")
    sd.energy = 3.6
    sd.color = (1.0, 0.93, 0.82)
    sd.angle = math.radians(1.6)
    sun = bpy.data.objects.new("Sun", sd)
    sun.rotation_euler = (math.radians(52), 0, math.radians(-38))
    _link(sun)
    # soft fill bouncing from the plaza toward the facade
    fd = bpy.data.lights.new("Fill", "AREA")
    fd.energy = 900
    fd.size = 12
    fd.color = (1.0, 0.9, 0.78)
    fill = bpy.data.objects.new("Fill", fd)
    fill.location = (-3, -12, 2.0)
    fill.rotation_euler = (math.radians(95), 0, 0)
    _link(fill)
    return sun


# ---------------------------------------------------------- camera/render ---
def build_camera():
    cd = bpy.data.cameras.new("HeistCam")
    cd.lens = 15.0
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 36.0
    cd.clip_start = 0.05
    cd.clip_end = 300
    cd.dof.use_dof = False
    cam = bpy.data.objects.new("HeistCam", cd)
    _link(cam)
    bpy.context.scene.camera = cam
    return cam


def render_settings(preview=False):
    scn = bpy.context.scene
    r = scn.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y = 1080, 1920
    r.resolution_percentage = 100
    r.fps = 30
    r.use_motion_blur = True
    r.motion_blur_shutter = 0.5
    r.use_persistent_data = True
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    c = scn.cycles
    c.device = "CPU"
    c.samples = 14
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.05
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = 5
    c.diffuse_bounces = 2
    c.glossy_bounces = 2
    c.transmission_bounces = 2
    c.volume_bounces = 0
    c.transparent_max_bounces = 24
    c.sample_clamp_indirect = 4.0
    c.volume_step_rate = 4.0
    c.volume_max_steps = 128
    c.caustics_reflective = False
    c.caustics_refractive = False
    r.threads_mode = "AUTO"
    vs = scn.view_settings
    vs.view_transform = "AgX"
    try:
        vs.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    vs.exposure = 0.15
    if preview:
        r.resolution_percentage = 30
        c.samples = 12
        r.use_motion_blur = False


# ------------------------------------------------------------------ scene ---
def build_scene(preview=False):
    """Fresh scene with every shared asset.  Returns a dict of handles."""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    global M
    M = mats.build_all()
    H = {}
    H["bank"] = build_bank()
    H["ground"] = build_ground()
    H["atm_root"], H["atm_pivot"], H["atm_body"], H["atm_hinge"] = build_atm()
    H["atm_wrap"] = build_atm_wrap(H["atm_body"])
    H["truck_root"], H["truck_body"], H["wheels"] = build_truck()
    H["sun"] = build_world_and_light()
    H["cam"] = build_camera()
    render_settings(preview)
    H["M"] = M
    return H
