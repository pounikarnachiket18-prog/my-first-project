"""Blade-lifter rig: Indian-styled white tractor + yellow lowbed + hydraulic
blade lifter with turning ring + 62 m wind-turbine blade.

Local frames: X right, Y forward, Z up.  TRACTOR origin = centre of the rear
tandem on the ground.  TRAILER origin = on the ground under the kingpin.
"""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion
import road as R
from common import (coll, mat, noise_mat, stripe_mat, box, cyl, sphere, torus,
                    empty, mesh_obj, bm_obj, text_obj, FONT_BOLD)

BLADE_LEN = 62.0
WHEEL_R_T = 0.53
WHEEL_R_TR = 0.45
FRONT_AXLE = 4.25
KINGPIN_Y = 0.25
TRAILER_REAR = 17.3          # kingpin -> rear bogie centre
PIVOT = Vector((0.0, -19.2, 2.95))      # trailer-local pivot of the cradle
SPIN_OFF = Vector((0.0, -1.05, 1.65))   # pivot-local origin of the blade root
CYL_A = Vector((0.0, -4.3, -1.05))      # pivot-local anchor on the base (fixed)
CYL_B = Vector((0.0, -1.55, 1.15))      # pivot-local lug on the cradle
CYL_X = 1.55

M = {}


def materials():
    M["white"] = mat("CabWhite", (0.84, 0.85, 0.86), rough=0.28, coat=0.6)
    M["yellow"] = mat("LifterYellow", (0.95, 0.60, 0.015), rough=0.38, coat=0.3)
    M["yellow_dirty"] = noise_mat("TrailerYellow", (0.80, 0.50, 0.02), (0.96, 0.63, 0.02),
                                  scale=1.2, rough=0.5, bump=0.15, scale2=12)
    M["deck"] = noise_mat("Deck", (0.12, 0.09, 0.07), (0.24, 0.18, 0.12),
                          scale=2.5, rough=0.85, bump=0.4, scale2=25)
    M["steel"] = mat("DarkSteel", (0.045, 0.045, 0.05), rough=0.5, metal=0.4)
    M["chrome"] = mat("Chrome", (0.92, 0.92, 0.92), rough=0.12, metal=1.0)
    M["alu"] = mat("Alu", (0.75, 0.76, 0.78), rough=0.3, metal=0.9)
    M["rubber"] = mat("Rubber", (0.022, 0.022, 0.024), rough=0.85)
    M["rim"] = mat("RimWhite", (0.80, 0.80, 0.78), rough=0.35, metal=0.2)
    M["glass"] = mat("Glass", (0.015, 0.025, 0.035), rough=0.03, alpha=0.62, spec=1.0)
    M["glass_dark"] = mat("GlassDark", (0.02, 0.03, 0.04), rough=0.05, spec=0.9)
    M["blade"] = mat("Blade", (0.88, 0.89, 0.89), rough=0.22, coat=0.6)
    M["blade_root"] = mat("BladeRoot", (0.78, 0.79, 0.80), rough=0.4)
    M["ring"] = noise_mat("RingSteel", (0.48, 0.49, 0.50), (0.70, 0.71, 0.72),
                          scale=6, rough=0.32, metal=0.95, bump=0.2, scale2=40)
    M["hazard"] = stripe_mat("Hazard", (0.95, 0.60, 0.015), (0.03, 0.03, 0.03), freq=1.6)
    M["orange"] = mat("Orange", (0.98, 0.32, 0.03), rough=0.45)
    M["red"] = mat("RedLamp", (0.75, 0.03, 0.02), rough=0.3, emit=(1, 0.05, 0.02), emit_strength=0.4)
    M["amber"] = mat("Amber", (1.0, 0.55, 0.05), rough=0.3, emit=(1, 0.5, 0.05), emit_strength=0.6)
    M["lamp"] = mat("HeadLamp", (0.9, 0.92, 0.95), rough=0.05, metal=0.3, emit=(1, 1, 0.95), emit_strength=0.3)
    M["stripe_red"] = mat("StripeRed", (0.72, 0.06, 0.04), rough=0.35, coat=0.5)
    M["stripe_blue"] = mat("StripeBlue", (0.02, 0.10, 0.35), rough=0.35, coat=0.5)
    M["plate"] = mat("PlateYellow", (0.98, 0.80, 0.05), rough=0.4)
    M["black"] = mat("PlateText", (0.01, 0.01, 0.01), rough=0.5)
    M["seat"] = mat("SeatFabric", (0.25, 0.10, 0.07), rough=0.9)
    M["interior"] = mat("CabInterior", (0.78, 0.70, 0.58), rough=0.7)
    M["dash"] = mat("Dash", (0.10, 0.10, 0.11), rough=0.6)
    M["marigold"] = mat("Marigold", (1.0, 0.45, 0.0), rough=0.7)
    M["lemon"] = mat("Lemon", (0.85, 0.80, 0.05), rough=0.5)
    M["chilli"] = mat("Chilli", (0.10, 0.40, 0.04), rough=0.5)
    M["gauge"] = mat("GaugeFace", (0.95, 0.95, 0.93), rough=0.4)
    M["needle"] = mat("Needle", (0.85, 0.05, 0.03), rough=0.4)
    M["cone"] = stripe_mat("Cone", (0.98, 0.30, 0.03), (0.95, 0.95, 0.95), freq=3.0)
    return M


# ------------------------------------------------------------------ wheels
_WHEEL_MESH = {}


def wheel_mesh(r, w, key):
    if key in _WHEEL_MESH:
        return _WHEEL_MESH[key]
    c = bpy.context.scene.collection
    tyre = cyl("tyre_" + key, r, w, rot=(0, math.radians(90), 0), material=M["rubber"], verts=28)
    bev = tyre.modifiers.new("b", "BEVEL"); bev.width = 0.07; bev.segments = 3
    rim = cyl("rim_" + key, r * 0.62, w + 0.02, rot=(0, math.radians(90), 0), material=M["rim"], verts=24)
    hub = cyl("hub_" + key, r * 0.22, w + 0.08, rot=(0, math.radians(90), 0), material=M["steel"], verts=12)
    side_a = torus("sw_a" + key, r * 0.80, r * 0.06, (w / 2 + 0.005, 0, 0), (0, math.radians(90), 0),
                   M["steel"], None, None, 28, 6)
    side_b = torus("sw_b" + key, r * 0.80, r * 0.06, (-w / 2 - 0.005, 0, 0), (0, math.radians(90), 0),
                   M["steel"], None, None, 28, 6)
    parts = [tyre, rim, hub, side_a, side_b]
    for k in range(6):
        a = 2 * math.pi * k / 6
        parts.append(cyl(f"hole_{key}{k}", r * 0.08, w + 0.05,
                         loc=(0, math.cos(a) * r * 0.40, math.sin(a) * r * 0.40),
                         rot=(0, math.radians(90), 0), material=M["steel"], verts=8))
    for p in parts:
        with bpy.context.temp_override(object=p, active_object=p, selected_objects=[p], selected_editable_objects=[p]):
            bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
            for md in list(p.modifiers):
                bpy.ops.object.modifier_apply(modifier=md.name)
    for p in parts[1:]:
        for v in p.data.vertices:
            v.co += p.location
        p.location = (0, 0, 0)
    from common import join
    j = join(parts, "WheelProto_" + key)
    me = j.data
    bpy.data.objects.remove(j)
    _WHEEL_MESH[key] = me
    return me


def add_wheel(name, parent, loc, r, w, key, spin_src, c, flip=False):
    me = wheel_mesh(r, w, key)
    ob = bpy.data.objects.new(name, me)
    c.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    if flip:
        ob.scale = (-1, 1, 1)
    d = ob.driver_add("rotation_euler", 0).driver
    d.type = "AVERAGE"
    v = d.variables.new()
    v.type = "TRANSFORMS"
    v.targets[0].id = spin_src
    v.targets[0].transform_type = "ROT_X"
    v.targets[0].transform_space = "LOCAL_SPACE"
    return ob


# ------------------------------------------------------------------ tractor
def build_tractor(c):
    T = empty("TRACTOR", c=c)
    T.rotation_mode = "QUATERNION"
    spin = empty("SPIN_T", c=c, parent=T)
    W = M["white"]
    # chassis
    for x in (-0.45, 0.45):
        box("TrChassis", (0.18, 7.8, 0.32), (x, 1.4, 0.98), M["steel"], c, T)
    box("TrFifth", (1.9, 1.6, 0.18), (0, KINGPIN_Y, 1.22), M["steel"], c, T)
    # fuel tanks + toolbox + mudguards
    cyl("TrTankL", 0.32, 1.4, (-1.0, 2.55, 0.95), (math.radians(90), 0, 0), M["alu"], c, T)
    box("TrBattery", (0.5, 1.0, 0.5), (1.0, 2.55, 0.95), M["steel"], c, T, bevel=0.03)
    for y in (0.68, -0.68):
        pass
    box("TrMudguard", (2.5, 2.9, 0.08), (0, 0.0, 1.25), M["steel"], c, T)
    for x in (-1.24, 1.24):
        box("TrFlap", (0.04, 0.05, 0.6), (x, -1.55, 0.75), M["rubber"], c, T)
    # cab shell (hollow; interior visible through glass)
    cx0, cx1, cy0, cy1, cz0, cz1 = -1.24, 1.24, 3.70, 6.05, 1.30, 4.00
    t = 0.06
    box("CabFloor", (2.48, 2.35, 0.12), (0, 4.875, cz0 + 0.06), W, c, T)
    box("CabBack", (2.48, t, 2.7), (0, cy0, 2.65), W, c, T, bevel=0.02)
    box("CabRoof", (2.48, 2.35, 0.14), (0, 4.875, cz1 - 0.07), W, c, T, bevel=0.06)
    box("CabRoofCap", (2.40, 2.2, 0.30), (0, 4.80, cz1 + 0.12), W, c, T, bevel=0.12)
    # sides: lower door panel + pillars, window glass
    for sx, side in ((-1, "L"), (1, "R")):
        x = sx * (1.24 - t / 2)
        box(f"CabDoor{side}", (t, 2.35, 1.25), (x, 4.875, 1.95), W, c, T, bevel=0.02)
        box(f"CabPillarF{side}", (t, 0.16, 1.4), (x, 5.95, 3.30), W, c, T)
        box(f"CabPillarB{side}", (t, 0.5, 1.4), (x, 3.95, 3.30), W, c, T)
        box(f"CabWin{side}", (0.02, 1.6, 1.3), (x, 4.95, 3.25), M["glass"], c, T)
        box(f"CabStripeR{side}", (0.012, 2.3, 0.10), (x + sx * 0.035, 4.875, 2.38), M["stripe_red"], c, T)
        box(f"CabStripeB{side}", (0.012, 2.3, 0.05), (x + sx * 0.035, 4.875, 2.25), M["stripe_blue"], c, T)
        # mirror arm + mirror
        box(f"MirArm{side}", (0.5, 0.05, 0.05), (sx * 1.48, 5.85, 3.25), M["steel"], c, T)
        box(f"Mirror{side}", (0.10, 0.22, 0.62), (sx * 1.72, 5.85, 3.10), M["steel"], c, T, bevel=0.03)
        # steps
        for k, z in enumerate((0.75, 1.10)):
            box(f"Step{side}{k}", (0.35, 0.55, 0.05), (sx * 1.05, 5.30, z), M["alu"], c, T)
    # front face
    box("CabFrontLow", (2.48, 0.12, 1.35), (0, cy1 - 0.03, 2.0), W, c, T, bevel=0.05)
    box("Windshield", (2.36, 0.03, 1.32), (0, cy1 - 0.02, 3.32), M["glass"], c, T)
    box("WSFrame", (2.48, 0.08, 0.10), (0, cy1, 3.98), W, c, T)
    box("Visor", (2.40, 0.45, 0.07), (0, cy1 + 0.18, 4.02), W, c, T, rot=(math.radians(-8), 0, 0))
    # grille: black with chrome slats (generic, no brand)
    box("Grille", (1.9, 0.06, 1.05), (0, cy1 + 0.04, 2.08), M["steel"], c, T, bevel=0.03)
    for k in range(6):
        box(f"Slat{k}", (1.84, 0.03, 0.05), (0, cy1 + 0.08, 1.66 + k * 0.17), M["dash"], c, T)
    box("BadgeBar", (1.92, 0.04, 0.26), (0, cy1 + 0.09, 2.70), M["chrome"], c, T, bevel=0.02)
    text_obj("TataBadge", "TATA", 0.20, (0, cy1 + 0.115, 2.70), (math.radians(90), 0, math.radians(180)),
             M["stripe_blue"], c, T, FONT_BOLD)
    for sx in (-1, 1):
        box(f"HeadLamp{sx}", (0.42, 0.05, 0.22), (sx * 0.95, cy1 + 0.04, 1.62), M["lamp"], c, T)
        box(f"Ind{sx}", (0.14, 0.05, 0.16), (sx * 1.12, cy1 + 0.045, 1.95), M["amber"], c, T)
    box("Bumper", (2.50, 0.32, 0.42), (0, cy1 + 0.10, 1.02), M["steel"], c, T, bevel=0.04)
    box("BumperTrim", (2.52, 0.05, 0.06), (0, cy1 + 0.27, 1.12), M["chrome"], c, T)
    # Indian commercial yellow number plate
    box("PlateF", (0.62, 0.02, 0.17), (0, cy1 + 0.27, 0.95), M["plate"], c, T)
    text_obj("PlateFText", "MH 12 KT 4521", 0.085, (0, cy1 + 0.283, 0.948),
             (math.radians(90), 0, math.radians(180)), M["black"], c, T, FONT_BOLD)
    # nimbu-mirchi charm on the grille + black tassels on bumper
    charm = empty("Charm", (-0.55, cy1 + 0.12, 1.55), T, c)
    cyl("CharmThread", 0.004, 0.36, (0, 0, -0.18), material=M["black"], c=c, parent=charm, verts=4)
    sphere("Lemon", 0.045, (0, 0, -0.38), M["lemon"], c, charm, 10, 6, (1, 1, 1.25))
    for k in range(5):
        cyl(f"Chilli{k}", 0.012, 0.12, (0.01 * k - 0.02, 0, -0.06 - k * 0.055),
            (0, math.radians(70), 0), M["chilli"], c, charm, 6)
    for sx in (-1, 1):
        sphere(f"Tassel{sx}", 0.07, (sx * 1.0, cy1 + 0.28, 0.72), M["black"], c, T, 8, 6, (0.6, 0.6, 1.5))
    # exhaust stack + air filter
    cyl("Exhaust", 0.07, 2.2, (1.05, 3.45, 2.6), material=M["chrome"], c=c, parent=T, verts=12)
    cyl("AirFilter", 0.22, 0.9, (-1.0, 3.45, 2.2), material=M["steel"], c=c, parent=T)
    # roof horns (hidden until "Add a big horn")
    horns = empty("HORNS", (0, 4.6, cz1 + 0.28), T, c)
    for sx, L in ((-0.35, 1.25), (0.0, 1.0), (0.35, 0.8)):
        cyl(f"Horn{sx}", 0.06, L, (sx, 0.0, 0.12), (math.radians(-90), 0, 0), M["chrome"], c, horns, 14, r2=0.18)
        box(f"HornBase{sx}", (0.12, 0.3, 0.12), (sx, -0.25, 0.05), M["chrome"], c, horns)
    # ODC sign (hidden until "an oversize sign")
    odc = empty("ODC_SIGN", (0, cy1 + 0.33, 1.45), T, c)
    box("ODCBoard", (2.3, 0.04, 0.42), (0, 0, 0), M["plate"], c, odc)
    box("ODCBorder", (2.36, 0.03, 0.48), (0, -0.012, 0), M["black"], c, odc)
    text_obj("ODCText", "OVER DIMENSIONAL CONSIGNMENT", 0.13, (0, 0.03, 0.0),
             (math.radians(90), 0, math.radians(180)), M["black"], c, odc, FONT_BOLD)
    for sx in (-1, 1):
        box(f"ODCFlag{sx}", (0.05, 0.3, 0.25), (sx * 1.3, -0.1, 0.25), M["stripe_red"], c, odc)
    # roof air deflector (sloped fairing) + roof marker lamps
    box("RoofFairing", (2.30, 1.2, 0.08), (0, 4.45, cz1 + 0.42), W, c, T, bevel=0.03,
        rot=(math.radians(-14), 0, 0))
    for sx in (-1, 1):
        box(f"FairingSide{sx}", (0.05, 1.1, 0.30), (sx * 1.12, 4.40, cz1 + 0.38), W, c, T)
    for k in range(5):
        box(f"RoofLamp{k}", (0.12, 0.06, 0.06), (-0.5 + k * 0.25, cy1 - 0.05, cz1 + 0.30), M["amber"], c, T)
    for sx, side in ((-1, "L"), (1, "R")):
        x = sx * 1.24
        # front corner deflector, door seam + handle, side skirt over tanks
        box(f"CornerDefl{side}", (0.06, 0.55, 2.1), (x + sx * 0.06, cy1 - 0.25, 2.55), W, c, T,
            bevel=0.02, rot=(0, 0, sx * math.radians(18)))
        box(f"DoorSeam{side}", (0.012, 0.025, 2.4), (x + sx * 0.032, 3.78 + 2.0, 2.6), M["dash"], c, T)
        box(f"DoorSeamB{side}", (0.012, 0.025, 2.4), (x + sx * 0.032, 3.95, 2.6), M["dash"], c, T)
        box(f"DoorHandle{side}", (0.03, 0.28, 0.05), (x + sx * 0.04, 4.25, 2.62), M["chrome"], c, T)
        box(f"Skirt{side}", (0.05, 2.3, 0.62), (sx * 1.27, 2.45, 1.05), W, c, T, bevel=0.02)
        text_obj(f"JKIDoor{side}", "JUST KNOW IT", 0.11, (x + sx * 0.035, 4.95, 2.05),
                 (math.radians(90), 0, math.radians(90 if sx > 0 else -90)), M["stripe_red"], c, T, FONT_BOLD)
    # rear cab: air lines coil + headboard behind cab
    box("Headboard", (2.3, 0.08, 0.9), (0, 3.25, 1.85), M["steel"], c, T)
    torus("AirCoil", 0.22, 0.02, (0.3, 3.4, 1.7), (math.radians(90), 0, 0), M["stripe_red"], c, T, 16, 6)
    # wheels
    wl = []
    for side, x in (("L", -1.08), ("R", 1.08)):
        st = empty(f"STEER_{side}", (x, FRONT_AXLE, WHEEL_R_T), T, c)
        wl.append(add_wheel(f"WF{side}", st, (0, 0, 0), WHEEL_R_T, 0.32, "T", spin, c, flip=(side == "L")))
    for y in (0.68, -0.68):
        for side, x in (("L", -0.92), ("R", 0.92)):
            for dx in (-0.17, 0.17):
                wl.append(add_wheel(f"WR{side}{y}{dx}", T, (x + dx * (1 if x > 0 else 1), y, WHEEL_R_T),
                                    WHEEL_R_T, 0.30, "T", spin, c, flip=(x < 0)))
    build_cab_interior(T, c)
    return T


def build_cab_interior(T, c):
    I = empty("CAB_INTERIOR", (0, 0, 0), T, c)
    for sx in (-1, 1):
        box(f"DoorIn{sx}", (0.04, 2.25, 1.2), (sx * 1.17, 4.875, 1.95), M["interior"], c, I)
        box(f"PillarIn{sx}", (0.04, 0.45, 1.4), (sx * 1.17, 3.98, 3.3), M["interior"], c, I)
    box("FloorMat", (2.3, 2.2, 0.03), (0, 4.88, 1.38), M["dash"], c, I)
    box("FrontIn", (2.3, 0.04, 0.9), (0, 5.98, 1.8), M["dash"], c, I)
    box("Ceiling", (2.3, 2.2, 0.04), (0, 4.88, 3.86), M["interior"], c, I)
    box("Hatch", (0.6, 0.5, 0.03), (0, 4.6, 3.84), M["glass_dark"], c, I)
    box("BackWallIn", (2.3, 0.04, 2.4), (0, 3.78, 2.6), M["interior"], c, I)
    box("Bunk", (2.3, 0.6, 0.35), (0, 4.05, 1.7), M["seat"], c, I, bevel=0.05)
    box("Dashboard", (2.3, 0.45, 0.55), (0, 5.72, 2.25), M["dash"], c, I, bevel=0.05)
    box("DashTop", (2.3, 0.35, 0.06), (0, 5.82, 2.53), M["dash"], c, I)
    box("Console", (0.45, 0.6, 0.45), (0, 5.3, 1.6), M["dash"], c, I, bevel=0.04)
    # right-hand drive: driver seat on the right
    for sx, nm in ((0.58, "Drv"), (-0.6, "Co")):
        box(f"Seat{nm}", (0.62, 0.6, 0.18), (sx, 4.75, 1.95), M["seat"], c, I, bevel=0.06)
        box(f"SeatBack{nm}", (0.62, 0.16, 0.85), (sx, 4.42, 2.45), M["seat"], c, I, bevel=0.06,
            rot=(math.radians(-12), 0, 0))
        box(f"SeatBase{nm}", (0.4, 0.4, 0.5), (sx, 4.75, 1.6), M["dash"], c, I)
    sw = empty("STEERING", (0.58, 5.42, 2.62), I, c, rot=(math.radians(-55), 0, 0))
    torus("SteerRim", 0.24, 0.028, (0, 0, 0), (0, 0, 0), M["dash"], c, sw, 32, 8)
    cyl("SteerHub", 0.07, 0.08, (0, 0, 0), material=M["dash"], c=c, parent=sw)
    for k in range(3):
        a = k * 2 * math.pi / 3 - math.pi / 2
        box(f"Spoke{k}", (0.24, 0.035, 0.02), (math.cos(a) * 0.12, math.sin(a) * 0.12, 0), M["dash"], c, sw,
            rot=(0, 0, a))
    cyl("SteerColumn", 0.04, 0.6, (0.58, 5.62, 2.38), (math.radians(35), 0, 0), M["dash"], c, I)
    # instrument cluster + big wind gauge (anemometer read-out)
    box("Cluster", (0.55, 0.06, 0.22), (0.58, 5.55, 2.62), M["glass_dark"], c, I)
    g = empty("WIND_GAUGE", (0.05, 5.62, 2.78), I, c, rot=(math.radians(75), 0, 0))
    cyl("GaugeBody", 0.16, 0.08, (0, 0, -0.02), material=M["chrome"], c=c, parent=g, verts=32)
    cyl("GaugeFace", 0.145, 0.02, (0, 0, 0.025), material=M["gauge"], c=c, parent=g, verts=32)
    for k in range(9):
        a = math.radians(-120 + 30 * k)
        box(f"Tick{k}", (0.008, 0.03, 0.005), (math.sin(a) * 0.115, math.cos(a) * 0.115, 0.037),
            M["black"], c, g, rot=(0, 0, -a))
    box("GaugeRed", (0.06, 0.012, 0.006), (0.09, 0.07, 0.037), M["needle"], c, g, rot=(0, 0, math.radians(-50)))
    ndl = empty("GAUGE_NEEDLE", (0, 0, 0.04), g, c)
    box("NeedleBar", (0.012, 0.12, 0.006), (0, 0.055, 0), M["needle"], c, ndl)
    cyl("NeedleCap", 0.018, 0.012, (0, 0, 0.003), material=M["black"], c=c, parent=ndl, verts=12)
    # marigold garland across the windshield top
    for k in range(26):
        u = k / 25
        x = -1.1 + 2.2 * u
        z = 3.88 - 0.18 * math.sin(math.pi * u)
        sphere(f"Marigold{k}", 0.045, (x, 5.93, z), M["marigold"], c, I, 8, 6)
    # nimbu-mirchi hanging from the ceiling hatch area
    box("Dangler", (0.006, 0.006, 0.3), (-0.2, 5.75, 3.7), M["black"], c, I)
    sphere("DLemon", 0.04, (-0.2, 5.75, 3.52), M["lemon"], c, I, 10, 6, (1, 1, 1.2))
    return I


# ------------------------------------------------------------------ trailer
def build_trailer(c):
    TR = empty("TRAILER", c=c)
    TR.rotation_mode = "QUATERNION"
    spin = empty("SPIN_TR", c=c, parent=TR)
    Y = M["yellow_dirty"]
    # gooseneck
    box("Gooseneck", (2.6, 3.2, 0.5), (0, -0.6, 1.62), Y, c, TR, bevel=0.05)
    box("GNDrop", (2.6, 1.2, 1.2), (0, -2.6, 1.27), Y, c, TR, bevel=0.05)
    box("KingpinPlate", (1.0, 1.0, 0.1), (0, 0.0, 1.32), M["steel"], c, TR)
    # lowbed deck
    box("DeckFrame", (3.0, 11.0, 0.32), (0, -8.6, 0.88), Y, c, TR, bevel=0.04)
    box("DeckTop", (2.8, 10.8, 0.04), (0, -8.6, 1.06), M["deck"], c, TR)
    for sx in (-1, 1):
        box(f"DeckRail{sx}", (0.10, 11.0, 0.14), (sx * 1.48, -8.6, 1.10), Y, c, TR)
        for k in range(10):
            box(f"Stake{sx}{k}", (0.12, 0.12, 0.10), (sx * 1.48, -3.6 - k * 1.1, 0.70), M["steel"], c, TR)
    # rear raised section that carries the lifter
    box("RearFrame", (3.0, 9.8, 0.55), (0, -19.0, 1.30), Y, c, TR, bevel=0.05)
    box("RearRamp", (3.0, 1.4, 0.45), (0, -13.9, 1.05), Y, c, TR, rot=(math.radians(10), 0, 0))
    box("RearBeam", (3.1, 0.3, 0.5), (0, -23.85, 1.2), M["hazard"], c, TR)
    for sx in (-1, 1):
        box(f"TailLamp{sx}", (0.3, 0.04, 0.14), (sx * 1.25, -24.02, 1.2), M["red"], c, TR)
    box("PlateR", (0.62, 0.02, 0.17), (0, -24.02, 0.98), M["plate"], c, TR)
    text_obj("PlateRText", "MH 12 KT 4521", 0.085, (0, -24.035, 0.978), (math.radians(90), 0, 0),
             M["black"], c, TR, FONT_BOLD)
    text_obj("HornOK", "HORN OK PLEASE", 0.16, (0, -24.02, 1.42), (math.radians(90), 0, 0),
             M["black"], c, TR, FONT_BOLD)
    # bogie: 5 axle lines x 4 tyres
    for k in range(5):
        y = -14.5 - k * 1.4 - 0.4
        box(f"Axle{k}", (2.6, 0.16, 0.16), (0, y, WHEEL_R_TR), M["steel"], c, TR)
        for x in (-1.25, -0.85, 0.85, 1.25):
            add_wheel(f"WT{k}{x}", TR, (x, y, WHEEL_R_TR), WHEEL_R_TR, 0.30, "TR", spin, c, flip=(x < 0))
    # cones + chains on the deck (props from the reference)
    for k, (x, y) in enumerate(((-0.8, -10.5), (0.9, -6.8))):
        cyl(f"Cone{k}", 0.2, 0.75, (x, y, 1.45), material=M["cone"], c=c, parent=TR, verts=16, r2=0.035)
        box(f"ConeBase{k}", (0.45, 0.45, 0.05), (x, y, 1.1), M["black"], c, TR)
    box("Toolbox", (1.2, 0.7, 0.6), (0.6, -4.3, 1.38), M["steel"], c, TR, bevel=0.04)
    lifter = build_lifter(TR, c)
    return TR


def build_lifter(TR, c):
    Y = M["yellow"]
    # base pedestal & bearing blocks
    box("LiftBase", (2.9, 6.0, 0.8), (0, -18.6, 1.95), Y, c, TR, bevel=0.06)
    box("LiftBaseHaz", (2.92, 0.5, 0.6), (0, -15.7, 1.95), M["hazard"], c, TR)
    box("CounterW", (2.6, 1.8, 1.2), (0, -16.4, 2.9), Y, c, TR, bevel=0.08)
    box("CounterWHaz", (2.62, 0.2, 0.5), (0, -15.45, 2.9), M["hazard"], c, TR)
    box("PowerPack", (1.1, 1.0, 0.8), (-0.55, -16.6, 3.9), M["steel"], c, TR, bevel=0.05)
    for sx in (-1, 1):
        box(f"Bearing{sx}", (0.35, 1.0, 1.2), (sx * 1.25, PIVOT.y, PIVOT.z - 0.45), Y, c, TR, bevel=0.05)
        cyl(f"PivotPin{sx}", 0.22, 0.45, (sx * 1.3, PIVOT.y, PIVOT.z), (0, math.radians(90), 0),
            M["chrome"], c, TR, 16)
        # cylinder anchor lugs at the rear
        a = PIVOT + CYL_A
        box(f"CylAnchor{sx}", (0.3, 0.6, 0.9), (sx * CYL_X, a.y, a.z - 0.25), Y, c, TR, bevel=0.04)
    # pivoting cradle
    P = empty("PIVOT", tuple(PIVOT), TR, c)
    box("Cradle", (2.5, 1.6, 2.6), (0, 0.15, 1.1), Y, c, P, bevel=0.08)
    box("CradleTop", (2.7, 1.2, 0.35), (0, -0.2, 3.1), Y, c, P, bevel=0.06)
    box("CradleHaz", (2.52, 0.12, 0.7), (0, 0.96, 1.6), M["hazard"], c, P)
    box("CradleArm", (2.7, 2.4, 0.4), (0, -0.85, -0.05), Y, c, P, bevel=0.05)
    for sx in (-1, 1):
        box(f"CradleCheek{sx}", (0.25, 1.9, 2.4), (sx * 1.38, -0.8, 1.5), Y, c, P, bevel=0.05)
        box(f"CylLug{sx}", (0.3, 0.5, 0.5), (sx * CYL_X, CYL_B.y, CYL_B.z), Y, c, P, bevel=0.04)
    # hydraulic cylinders (barrel anchored at A, rod attached at B)
    for sx in (-1, 1):
        cb = empty(f"CYLBARREL{sx}", (0, 0, 0), TR, c)
        cyl(f"Barrel{sx}", 0.2, 3.0, (0, 0, 1.5), material=M["yellow"], c=c, parent=cb, verts=20)
        cyl(f"BarrelCap{sx}", 0.24, 0.25, (0, 0, 0.1), material=M["steel"], c=c, parent=cb, verts=20)
        cyl(f"BarrelGland{sx}", 0.23, 0.18, (0, 0, 2.95), material=M["steel"], c=c, parent=cb, verts=20)
        cr = empty(f"CYLROD{sx}", (0, 0, 0), TR, c)
        cyl(f"Rod{sx}", 0.11, 3.4, (0, 0, 1.7), material=M["chrome"], c=c, parent=cr, verts=20)
    # spinning root assembly (turning ring + blade)
    S = empty("BLADE_SPIN", tuple(SPIN_OFF), P, c)
    S.rotation_mode = "XYZ"
    cyl("RootFlange", 1.52, 0.35, (0, 0.05, 0), (math.radians(90), 0, 0), M["ring"], c, S, 48)
    ring = empty("TURNING_RING", (0, 0.0, 0), S, c)
    build_turning_ring(ring, c)
    build_blade(S, c)
    return P


def build_turning_ring(parent, c):
    """Geared slewing ring made of two hinged halves (clamshell, hinge at the
    bottom) so it can be shown closing around the blade root."""
    R0, R1, W = 1.62, 1.98, 0.62
    HZ = -1.85
    halves = []
    for hname, a0, a1 in (("A", -math.pi / 2, math.pi / 2), ("B", math.pi / 2, 3 * math.pi / 2)):
        hinge = empty(f"RING_HALF_{hname}", (0, 0, HZ), parent, c)
        bm = bmesh.new()
        seg = 48
        rings = []
        for (r, y) in ((R0, W / 2), (R1, W / 2), (R1, -W / 2), (R0, -W / 2)):
            rr = []
            for k in range(seg + 1):
                a = a0 + (a1 - a0) * k / seg
                tooth = 0.10 if (r == R1 and (k % 2 == 0)) else 0.0
                rr.append(bm.verts.new(((r + tooth) * math.sin(a), y, (r + tooth) * math.cos(a) - HZ)))
            rings.append(rr)
        for i in range(4):
            p, q = rings[i], rings[(i + 1) % 4]
            for k in range(seg):
                bm.faces.new([p[k], p[k + 1], q[k + 1], q[k]])
        for k in (0, seg):
            bm.faces.new([rings[0][k], rings[1][k], rings[2][k], rings[3][k]])
        ob = bm_obj(f"TurningRing{hname}", bm, M["ring"], c)
        ob.parent = hinge
        for k in range(12):
            a = a0 + (a1 - a0) * (k + 0.5) / 12
            cyl(f"Bolt{hname}{k}", 0.05, 0.08, (math.sin(a) * 1.8, -0.34, math.cos(a) * 1.8 - HZ),
                (math.radians(90), 0, 0), M["steel"], c, hinge, 8)
        halves.append(hinge)
    box("RingMotor", (0.6, 0.7, 0.6), (0, 0.0, -2.2), M["yellow"], c, parent, bevel=0.05)
    return halves


def blade_section(y):
    """(chord, thickness, roundness 1=circle) at distance y from root.
    Smooth round root, widest at ~12 m, then a long, even taper to a rounded tip."""
    L = BLADE_LEN
    if y < 1.8:
        return 3.0, 3.0, 1.0
    if y < 12.0:
        k = (y - 1.8) / 10.2
        k = k * k * (3 - 2 * k)
        return 3.0 + (3.9 - 3.0) * k, 3.0 - (3.0 - 2.1) * k, 1.0 - 0.75 * k
    k = (y - 12.0) / (L - 12.0)
    chord = 3.9 * (1 - k) ** 1.05 + 1.25 * k
    thick = 2.1 * (1 - k) ** 1.05 + 0.75 * k
    return chord, thick, 0.25 * (1 - k)


def spinner_h(spin):
    """Height of the blade surface above the tip axis, in the world-up direction, for a blade spin."""
    return 0.66 * math.cos(spin) ** 2 + 0.43 * math.sin(spin) ** 2


def build_blade(parent, c):
    n_sec = 48
    ys = np.concatenate([np.linspace(0, 12, 34), np.linspace(12.6, BLADE_LEN - 1.2, 70)])
    verts, faces = [], []
    for y in ys:
        chord, thick, rnd = blade_section(y)
        for k in range(n_sec):
            a = 2 * math.pi * k / n_sec
            cu, su = math.cos(a), math.sin(a)
            # smooth, slightly cambered ellipse (rounded leading and trailing edges)
            u_e = cu * chord * 0.5
            w_e = su * thick * 0.5 * (1.08 if su > 0 else 0.92) * (1 - 0.18 * max(0.0, cu) ** 3)
            u_c, w_c = cu * 1.5, su * 1.5
            u = u_c * rnd + u_e * (1 - rnd)
            w = w_c * rnd + w_e * (1 - rnd)
            verts.append((w, -y, u))      # chord maps to Z at spin=0
    # rounded tip cap: shrinking rings over the last 1.2 m
    ch, th, _ = blade_section(BLADE_LEN - 1.2)
    for j in range(1, 7):
        q = j / 7
        sc = math.cos(q * math.pi / 2)
        y = BLADE_LEN - 1.2 + 1.2 * math.sin(q * math.pi / 2)
        ys = np.append(ys, y)
        for k in range(n_sec):
            a = 2 * math.pi * k / n_sec
            cu, su = math.cos(a), math.sin(a)
            verts.append((su * th * 0.5 * sc * (1.08 if su > 0 else 0.92), -y, cu * ch * 0.5 * sc))
    for i in range(len(ys) - 1):
        for k in range(n_sec):
            a = i * n_sec + k
            b = i * n_sec + (k + 1) % n_sec
            faces.append((a, b, b + n_sec, a + n_sec))
    tipc = len(verts)
    verts.append((0, -BLADE_LEN, 0))
    last = (len(ys) - 1) * n_sec
    for k in range(n_sec):
        faces.append((last + k, last + (k + 1) % n_sec, tipc))
    ob = mesh_obj("Blade", verts, faces, M["blade"], c, smooth=True)
    ob.parent = parent
    # root band (darker) + bolt ring
    cyl("RootBand", 1.53, 1.0, (0, -0.6, 0), (math.radians(90), 0, 0), M["blade_root"], c, parent, 48)
    # anemometer "spinner" on the tip
    tip = empty("TIP", (0, -BLADE_LEN + 1.5, 0.0), parent, c)
    up = empty("TIP_UP", (0, 0, 0), tip, c)  # counter-rotates the blade spin: spinner mast stays upright
    sp = empty("SPINNER_MOUNT", (0, 0, spinner_h(0.0)), up, c)
    cyl("SpMast", 0.025, 0.9, (0, 0, 0.45), material=M["steel"], c=c, parent=sp, verts=8)
    rot = empty("SPINNER", (0, 0, 0.9), sp, c)
    for k in range(3):
        a = 2 * math.pi * k / 3
        box(f"SpArm{k}", (0.42, 0.02, 0.02), (math.cos(a) * 0.21, math.sin(a) * 0.21, 0), M["steel"], c, rot,
            rot=(0, 0, a))
        sphere(f"SpCup{k}", 0.09, (math.cos(a) * 0.42, math.sin(a) * 0.42, 0), M["orange"], c, rot, 12, 8)
    box("SpVane", (0.03, 0.4, 0.22), (0, -0.25, 0.75), M["orange"], c, sp)
    return ob


# ------------------------------------------------------------- rig + pose
def build_rig(c):
    materials()
    T = build_tractor(c)
    TR = build_trailer(c)
    return T, TR


def _frame(origin, fwd, up_hint=Vector((0, 0, 1))):
    f = fwd.normalized()
    r = f.cross(up_hint).normalized()
    u = r.cross(f).normalized()
    m = Matrix((r, f, u)).transposed()
    M4 = m.to_4x4()
    M4.translation = origin
    return M4


def lane_point(s, off):
    p, h, n = R.at(s)
    return Vector((p[0] + n[0] * off, p[1] + n[1] * off, p[2]))


def rig_matrices(s, lane=1.3, roll=0.0, roll_side=1, roll_drop=0.0):
    """World matrices for tractor and trailer when the tractor rear tandem is
    at arc length s (lane: lateral offset to the left, Indian left-hand traffic)."""
    rear = lane_point(s, lane)
    front = lane_point(s + FRONT_AXLE, lane)
    Mt = _frame(rear, front - rear)
    king = Mt @ Vector((0, KINGPIN_Y, 0))
    s_k = s + KINGPIN_Y
    s_r = R.point_at_distance_behind(s_k, TRAILER_REAR)
    rp = lane_point(s_r, lane)
    Mtr = _frame(king, king - rp)
    if roll:
        axis_pt = Mtr @ Vector((roll_side * 1.55, -TRAILER_REAR * 0.55, 0))
        axis = (Mtr.to_3x3() @ Vector((0, 1, 0))).normalized()
        Rm = (Matrix.Translation(axis_pt) @ Matrix.Rotation(roll * roll_side, 4, axis)
              @ Matrix.Translation(-axis_pt))
        Mt = Rm @ Mt
        Mtr = Rm @ Mtr
        if roll_drop:
            Mt = Matrix.Translation((0, 0, -roll_drop)) @ Mt
            Mtr = Matrix.Translation((0, 0, -roll_drop)) @ Mtr
    return Mt, Mtr


def pivot_local(tilt):
    return Matrix.Translation(PIVOT) @ Matrix.Rotation(-tilt, 4, "X")


def spin_local(spin):
    return Matrix.Translation(SPIN_OFF) @ Matrix.Rotation(spin, 4, "Y")


def blade_point(Mtr, tilt, spin, d):
    """World position of the blade axis point at distance d from the root."""
    return Mtr @ pivot_local(tilt) @ spin_local(spin) @ Vector((0, -d, 0))


def blade_matrix(Mtr, tilt, spin):
    return Mtr @ pivot_local(tilt) @ spin_local(spin)


def steer_angle(s):
    h0 = R.at(s)[1]
    h1 = R.at(s + 2.0)[1]
    dh = (h1 - h0 + math.pi) % (2 * math.pi) - math.pi
    curv = dh / 2.0
    return math.atan(FRONT_AXLE * curv)


class Rig:
    def __init__(self):
        o = bpy.data.objects
        self.T = o["TRACTOR"]; self.TR = o["TRAILER"]
        self.P = o["PIVOT"]; self.S = o["BLADE_SPIN"]
        self.spinT = o["SPIN_T"]; self.spinTR = o["SPIN_TR"]
        self.steer = [o["STEER_L"], o["STEER_R"]]
        self.cyl = [(o["CYLBARREL-1"], o["CYLROD-1"], -1), (o["CYLBARREL1"], o["CYLROD1"], 1)]
        self.spinner = o["SPINNER"]
        self.tip_up = o["TIP_UP"]; self.sp_mount = o["SPINNER_MOUNT"]
        self.needle = o["GAUGE_NEEDLE"]
        self.steering = o["STEERING"]

    def key(self, f, s, tilt=0.0, spin=0.0, lane=1.3, roll=0.0, roll_side=1,
            roll_drop=0.0, spinner=None, Mt=None, Mtr=None):
        if Mt is None:
            Mt, Mtr = rig_matrices(s, lane, roll, roll_side, roll_drop)
        for ob, Mx in ((self.T, Mt), (self.TR, Mtr)):
            loc, q, _ = Mx.decompose()
            prev = ob.get("_q")
            if prev is not None:
                q.make_compatible(Quaternion(prev))
            ob["_q"] = list(q)
            ob.location = loc
            ob.rotation_quaternion = q
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_quaternion", frame=f)
        st = steer_angle(s)
        for e in self.steer:
            e.rotation_euler = (0, 0, st)
            e.keyframe_insert("rotation_euler", frame=f)
        self.steering.rotation_euler = (math.radians(-55), 0, 0)
        self.steering.rotation_euler.rotate_axis("Z", -st * 6)
        self.steering.keyframe_insert("rotation_euler", frame=f)
        self.spinT.rotation_euler = (-s / WHEEL_R_T, 0, 0)
        self.spinTR.rotation_euler = (-s / WHEEL_R_TR, 0, 0)
        self.spinT.keyframe_insert("rotation_euler", frame=f)
        self.spinTR.keyframe_insert("rotation_euler", frame=f)
        self.P.rotation_euler = (-tilt, 0, 0)
        self.P.keyframe_insert("rotation_euler", frame=f)
        self.S.rotation_euler = (0, spin, 0)
        self.S.keyframe_insert("rotation_euler", frame=f)
        self.tip_up.rotation_euler = (0, -spin, 0)
        self.tip_up.keyframe_insert("rotation_euler", frame=f)
        self.sp_mount.location = (0, 0, spinner_h(spin))
        self.sp_mount.keyframe_insert("location", frame=f)
        # hydraulic cylinders: aim barrel at the lug and rod back at the anchor
        Pm = pivot_local(tilt)
        for barrel, rod, sx in self.cyl:
            A = Vector((sx * CYL_X, 0, 0)) + PIVOT + CYL_A
            B = Pm @ (Vector((sx * CYL_X, 0, 0)) + CYL_B)
            d = (B - A)
            q = d.to_track_quat("Z", "Y")
            barrel.location = A; barrel.rotation_mode = "QUATERNION"; barrel.rotation_quaternion = q
            rod.location = B; rod.rotation_mode = "QUATERNION"
            rod.rotation_quaternion = (-d).to_track_quat("Z", "Y")
            for ob in (barrel, rod):
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("rotation_quaternion", frame=f)
        if spinner is not None:
            self.spinner.rotation_euler = (0, 0, spinner)
            self.spinner.keyframe_insert("rotation_euler", frame=f)
        return Mt, Mtr


def set_visible(ob_name, visible, frame=None):
    ob = bpy.data.objects[ob_name]
    stack = [ob]
    while stack:
        o = stack.pop()
        o.hide_render = not visible
        o.hide_viewport = not visible
        if frame is not None:
            o.keyframe_insert("hide_render", frame=frame)
        stack.extend(o.children)
