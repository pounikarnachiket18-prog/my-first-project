"""Locomotive cab interior (front cab of the loco in train.py), built in loco-local space: +X forward,
+Z up, rail top z = 0.  Loco pilot sits on the LEFT (+Y), as on Indian locos.

    C = build_cab(coll=None, rain=True, lit=True)   -> dict of handles (root, seat, brake, horn, eye, ...)
    place(C["root"], path, s)                         -> stand the cab on a track at arc length s

Windscreen positions match train.cab_end: centre z 2.95, y = +/-0.66, raked face x = loco_front_x(z).
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

from . import core
from .train import loco_front_x

HL = 9.8
FLOOR = 1.42
CEIL = 3.72
BACK = 7.55
HW = 1.47  # inner half width


def _mats():
    M = {}
    m, n = core.new_mat("cab_wall")
    if n is not None:
        core.grime_layer(n, core.bsdf_of(m), (0.30, 0.37, 0.35), (0.19, 0.22, 0.2), scale=2.2, amount=0.22,
                         zmin=FLOOR, zmax=CEIL, rough=(0.45, 0.75))
    M["wall"] = m
    M["console"] = core.simple("cab_console", (0.05, 0.055, 0.06), 0.55, metal=0.3)
    M["console_top"] = core.simple("cab_console_top", (0.09, 0.1, 0.1), 0.7)
    M["floor"] = core.simple("cab_floor", (0.04, 0.035, 0.03), 0.8)
    M["seat"] = core.simple("cab_seat_vinyl", (0.035, 0.022, 0.016), 0.38, coat=0.25)
    M["metal"] = core.simple("cab_metal", (0.55, 0.55, 0.52), 0.3, metal=1.0)
    M["black"] = core.simple("cab_black", (0.015, 0.015, 0.015), 0.4)
    M["red"] = core.simple("cab_red_knob", (0.5, 0.02, 0.02), 0.3, coat=0.5)
    M["yellow"] = core.simple("cab_yellow", (0.7, 0.45, 0.02), 0.4)
    M["rubber"] = core.simple("cab_rubber", (0.02, 0.02, 0.02), 0.8)
    M["lamp_green"] = core.emission("cab_lamp_green", (0.1, 1.0, 0.25), 3.0)
    M["lamp_amber"] = core.emission("cab_lamp_amber", (1.0, 0.5, 0.05), 3.0)
    M["lamp_red"] = core.emission("cab_lamp_red", (1.0, 0.05, 0.03), 2.0)
    return M


def rain_glass_mat(name="windscreen_rain", drops=True):
    """Clear glass with procedural rain: round drops (voronoi) + a few streaks, slight smudge roughness."""
    m, n = core.new_mat(name)
    if n is None:
        return m
    b = core.bsdf_of(m)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.02
    b.inputs["IOR"].default_value = 1.45
    b.inputs["Base Color"].default_value = (0.92, 0.95, 0.95, 1)
    if drops:
        tc = n.add("ShaderNodeTexCoord")
        vor = n.add("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE" if False else "F1", in_Scale=55.0)
        vor.inputs["Randomness"].default_value = 1.0
        n.link(tc.outputs["Object"], vor.inputs["Vector"])
        # drop mask: inside small radius
        rng = n.add("ShaderNodeMapRange", in_From_Min=0.33, in_From_Max=0.05, in_To_Min=0.0, in_To_Max=1.0)
        n.link(vor.outputs["Distance"], rng.inputs["Value"])
        sel = n.add("ShaderNodeTexNoise", in_Scale=9.0, in_Detail=2.0)
        n.link(tc.outputs["Object"], sel.inputs["Vector"])
        gate = n.add("ShaderNodeMath", operation="GREATER_THAN")
        gate.inputs[1].default_value = 0.42
        n.link(sel.outputs["Fac"], gate.inputs[0])
        mul = n.add("ShaderNodeMath", operation="MULTIPLY")
        n.link(rng.outputs["Result"], mul.inputs[0])
        n.link(gate.outputs[0], mul.inputs[1])
        # streaks: stretched noise
        mp = n.add("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (5.0, 90.0, 1.0)
        n.link(tc.outputs["Object"], mp.inputs["Vector"])
        st = n.add("ShaderNodeTexNoise", in_Scale=1.0, in_Detail=1.0)
        n.link(mp.outputs["Vector"], st.inputs["Vector"])
        st_r = n.add("ShaderNodeMapRange", in_From_Min=0.66, in_From_Max=0.72, in_To_Min=0.0, in_To_Max=0.35)
        n.link(st.outputs["Fac"], st_r.inputs["Value"])
        h = n.add("ShaderNodeMath", operation="MAXIMUM")
        n.link(mul.outputs[0], h.inputs[0])
        n.link(st_r.outputs["Result"], h.inputs[1])
        bump = n.add("ShaderNodeBump", in_Strength=0.9, in_Distance=0.004)
        n.link(h.outputs[0], bump.inputs["Height"])
        n.link(bump.outputs["Normal"], b.inputs["Normal"])
        smudge = n.add("ShaderNodeTexNoise", in_Scale=4.0, in_Detail=3.0)
        n.link(tc.outputs["Object"], smudge.inputs["Vector"])
        sr = n.add("ShaderNodeMapRange", in_From_Min=0.4, in_From_Max=0.8, in_To_Min=0.0, in_To_Max=0.12)
        n.link(smudge.outputs["Fac"], sr.inputs["Value"])
        n.link(sr.outputs["Result"], b.inputs["Roughness"])
    return m


def _box(name, c, s, mat, coll, rot=(0, 0, 0), bevel=0.0):
    o = core.prim("cube", name, loc=c, rot=rot, scale=(s[0] / 2, s[1] / 2, s[2] / 2), mat=mat, coll=coll)
    if bevel:
        core.bevel(o, bevel, 2, 40)
    return o


def gauge(coll, name, loc, normal, r, png, M):
    """Round gauge: bezel + printed face (decal) + needle.  normal: facing direction."""
    n = Vector(normal).normalized()
    q = n.to_track_quat("Z", "Y")  # face normal = n, image up = world up
    bez = core.prim("cyl", name + "_bezel", loc=loc, scale=(r * 1.15, r * 1.15, 0.012), mat=M["black"], coll=coll, vertices=32)
    bez.rotation_mode = "QUATERNION"
    bez.rotation_quaternion = q
    face_m = core.image_mat(name + "_face", os.path.join(core.ASSETS, "decals", png), rough=0.35, emit=0.15)
    face = core.prim("plane", name + "_face", loc=Vector(loc) + n * 0.0125, scale=(r, r, 1), mat=face_m, coll=coll)
    face.rotation_mode = "QUATERNION"
    face.rotation_quaternion = q
    ndl = core.prim("cube", name + "_needle", loc=Vector(loc) + n * 0.016, scale=(r * 0.04, r * 0.75, 0.002), mat=M["red"], coll=coll)
    ndl.rotation_mode = "QUATERNION"
    ndl.rotation_quaternion = q
    return face, ndl


def build_cab(coll=None, rain=True, lit=True, name="cab"):
    coll = coll or core.collection("CAB")
    M = _mats()
    root = bpy.data.objects.new(name + "_root", None)
    core.link(root, coll)
    obs = []
    rake = math.atan(0.27)
    zc = 2.95
    # ---- shell: floor, ceiling, side walls, back wall, raked front with two window openings
    obs.append(_box("cab_floor", ((BACK + HL) / 2, 0, FLOOR - 0.03), (HL - BACK + 0.2, 2 * HW + 0.1, 0.06), M["floor"], coll))
    obs.append(_box("cab_ceiling", ((BACK + HL) / 2 - 0.2, 0, CEIL + 0.03), (HL - BACK, 2 * HW + 0.1, 0.06), M["wall"], coll))
    for sg in (1, -1):
        w = _box(f"cab_side{sg}", ((BACK + HL) / 2 - 0.15, sg * (HW + 0.03), (FLOOR + CEIL) / 2), (HL - BACK - 0.1, 0.06, CEIL - FLOOR), M["wall"], coll)
        # side window cut
        cut = _box(f"cab_sidewin_cut{sg}", (8.6, sg * (HW + 0.03), 2.75), (0.75, 0.3, 0.62), M["wall"], coll)
        mod = w.modifiers.new("win", "BOOLEAN")
        mod.object = cut
        mod.operation = "DIFFERENCE"
        cut.hide_render = cut.hide_viewport = True
        sgl = _box(f"cab_sideglass{sg}", (8.6, sg * (HW + 0.03), 2.75), (0.75, 0.01, 0.62), rain_glass_mat("side_glass", drops=rain), coll)
        obs += [w, sgl]
    obs.append(_box("cab_back", (BACK, 0, (FLOOR + CEIL) / 2), (0.06, 2 * HW + 0.1, CEIL - FLOOR), M["wall"], coll))
    # back door (to engine room)
    obs.append(_box("cab_back_door", (BACK + 0.035, 0.0, FLOOR + 0.95), (0.02, 0.7, 1.9), M["wall"], coll, bevel=0.01))
    obs.append(_box("cab_back_door_handle", (BACK + 0.06, -0.25, FLOOR + 1.0), (0.03, 0.12, 0.025), M["metal"], coll))
    # front face: thin raked panel from z 2.35 to 3.55 with two openings
    fx = loco_front_x(zc) - 0.06
    front = core.prim("cube", "cab_front", loc=(fx, 0, zc), rot=(0, math.pi / 2 - rake, 0), scale=(0.62, HW + 0.05, 0.03), mat=M["wall"], coll=coll)
    for y0 in (0.66, -0.66):
        cut = core.prim("cube", f"cab_front_cut{y0}", loc=(fx, y0, zc), rot=(0, math.pi / 2 - rake, 0), scale=(0.42, 0.55, 0.2), coll=coll)
        mod = front.modifiers.new(f"cut{y0}", "BOOLEAN")
        mod.object = cut
        mod.operation = "DIFFERENCE"
        cut.hide_render = cut.hide_viewport = True
        gl = core.prim("cube", f"cab_ws_glass{y0}", loc=(fx + 0.03, y0, zc), rot=(0, math.pi / 2 - rake, 0), scale=(0.43, 0.56, 0.004), mat=rain_glass_mat(drops=rain), coll=coll)
        core.bevel(gl, 0.03, 3, 30)
        obs.append(gl)
        # rubber gasket frame
        for dz, sz in ((0.43, (0.02, 0.56, 0.02)), (-0.43, (0.02, 0.56, 0.02))):
            pass
    obs.append(front)
    # lower front wall (below windscreen) and upper (above)
    obs.append(_box("cab_front_low", (HL - 0.08, 0, (FLOOR + 2.35) / 2), (0.06, 2 * HW, 2.35 - FLOOR), M["wall"], coll))
    # ---- console / desk across the front, raked top facing the driver
    desk_h, desk_x = 2.32, 9.05
    obs.append(_box("console_body", (desk_x + 0.25, 0, (FLOOR + desk_h) / 2), (0.75, 2 * HW - 0.1, desk_h - FLOOR), M["console"], coll, bevel=0.015))
    top_rot = (0, math.radians(-18), 0)
    obs.append(_box("console_top", (desk_x + 0.2, 0, desk_h + 0.02), (0.85, 2 * HW - 0.08, 0.04), M["console_top"], coll, rot=top_rot, bevel=0.01))
    # instrument hood in front of the driver
    hood_c = Vector((desk_x + 0.3, 0.66, desk_h + 0.1))
    eye0 = Vector((8.62, 0.62, FLOOR + 1.4))
    nrm = (eye0 - hood_c).normalized()
    panel = _box("instrument_panel", hood_c, (0.95, 0.24, 0.05), M["console"], coll, bevel=0.015)
    panel.rotation_mode = "QUATERNION"
    panel.rotation_quaternion = nrm.to_track_quat("Z", "Y")
    hood = _box("instrument_hood", hood_c + Vector((0.12, 0, 0.0)), (0.22, 0.95, 0.2), M["console"], coll, bevel=0.02)
    obs += [panel, hood]
    gauges = {}
    for k, (dy, png, r) in enumerate(((0.28, "gauge_speed.png", 0.085), (0.0, "gauge_pressure.png", 0.065), (-0.25, "gauge_volts.png", 0.065))):
        loc = hood_c + Vector((0, dy, 0)) + nrm * 0.03
        gauges[png] = gauge(coll, f"gauge{k}", loc, nrm, r, png, M)
    # indicator lamps row
    for k in range(7):
        mat = (M["lamp_green"], M["lamp_amber"], M["lamp_red"], M["black"])[k % 4] if lit else M["black"]
        lp = core.prim("cyl", f"ind_lamp{k}", loc=hood_c + Vector((-0.12, -0.36 + 0.1 * k + 0.05, -0.15)), scale=(0.011, 0.011, 0.006), mat=mat, coll=coll, vertices=12)
        lp.rotation_mode = "QUATERNION"
        lp.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(nrm)
    # switches + buttons on desk top
    rng = np.random.default_rng(4)
    for k in range(10):
        x = desk_x - 0.05 + rng.uniform(0, 0.25)
        y = rng.uniform(-1.2, -0.1)
        sw = _box(f"switch{k}", (x, y, desk_h + 0.06 + (x - desk_x) * 0.3), (0.03, 0.02, 0.025), M["black"], coll)
        sw.rotation_euler = top_rot
    # ---- driver controls (left side, +Y)
    # automatic brake controller: quadrant + handle with red knob, right of the driver
    br_base = Vector((desk_x - 0.05, 0.22, desk_h + 0.05))
    obs.append(_box("brake_quadrant", br_base, (0.18, 0.1, 0.05), M["metal"], coll, rot=top_rot, bevel=0.01))
    brake_pivot = bpy.data.objects.new("brake_pivot", None)
    core.link(brake_pivot, coll)
    brake_pivot.location = br_base + Vector((0, 0, 0.03))
    arm = core.prim("cyl", "brake_arm", loc=(0, 0, 0.11), scale=(0.011, 0.011, 0.11), mat=M["metal"], coll=coll, vertices=12)
    knob = core.prim("sphere", "brake_knob", loc=(0, 0, 0.23), scale=(0.032, 0.032, 0.03), mat=M["red"], coll=coll)
    knob.data.shade_smooth()
    for o in (arm, knob):
        o.parent = brake_pivot
    brake_pivot.rotation_euler = (0, math.radians(-25), 0)  # running position; +angle -> emergency
    # emergency brake valve (red T handle) on the wall left of the driver
    em = core.prim("cyl", "emergency_valve", loc=(9.0, HW - 0.08, 2.05), rot=(math.pi / 2, 0, 0), scale=(0.035, 0.035, 0.04), mat=M["metal"], coll=coll, vertices=16)
    emh = _box("emergency_handle", (9.0, HW - 0.15, 2.05), (0.2, 0.025, 0.035), M["red"], coll, bevel=0.008)
    # horn lever: small lever on the desk left of the gauges
    horn_pivot = bpy.data.objects.new("horn_pivot", None)
    core.link(horn_pivot, coll)
    horn_pivot.location = Vector((desk_x + 0.05, 1.12, desk_h + 0.1))
    hl = core.prim("cyl", "horn_lever", loc=(0, 0, 0.06), scale=(0.008, 0.008, 0.06), mat=M["metal"], coll=coll, vertices=10)
    hk = core.prim("sphere", "horn_knob", loc=(0, 0, 0.125), scale=(0.02, 0.02, 0.02), mat=M["black"], coll=coll)
    hk.data.shade_smooth()
    for o in (hl, hk):
        o.parent = horn_pivot
    horn_pivot.rotation_euler = (0, math.radians(-15), 0)
    # master controller wheel/throttle on the desk right of the brake
    thr = core.prim("cyl", "throttle_wheel", loc=(desk_x - 0.02, -0.05, desk_h + 0.12), rot=(0, math.radians(72), 0), scale=(0.09, 0.09, 0.015), mat=M["black"], coll=coll, vertices=32)
    # ---- driver seat (left), assistant seat (right)
    seats = {}
    for sg, nm in ((1, "driver"), (-1, "assistant")):
        sx, sy = 8.35, sg * 0.66
        cush = _box(f"{nm}_seat", (sx, sy, FLOOR + 0.55), (0.46, 0.46, 0.1), M["seat"], coll)
        back = _box(f"{nm}_back", (sx - 0.24, sy, FLOOR + 0.92), (0.1, 0.44, 0.62), M["seat"], coll)
        head = _box(f"{nm}_headrest", (sx - 0.29, sy, FLOOR + 1.3), (0.09, 0.28, 0.17), M["seat"], coll)
        back.rotation_euler = head.rotation_euler = (0, math.radians(-8), 0)   # headrest sits on the reclined back
        for o in (cush, back, head):
            core.bevel(o, 0.04, 4, 60)
            o.data.shade_smooth()
        for sa in (1, -1):   # padded armrests on short posts
            arm_ = _box(f"{nm}_arm{sa}", (sx - 0.03, sy + sa * 0.26, FLOOR + 0.78), (0.34, 0.06, 0.05), M["seat"], coll)
            core.bevel(arm_, 0.02, 3, 60)
            core.prim("cyl", f"{nm}_armpost{sa}", loc=(sx - 0.15, sy + sa * 0.26, FLOOR + 0.66), scale=(0.012, 0.012, 0.1),
                      mat=M["metal"], coll=coll, vertices=10)
        post = core.prim("cyl", f"{nm}_post", loc=(sx, sy, FLOOR + 0.26), scale=(0.035, 0.035, 0.26), mat=M["metal"], coll=coll, vertices=12)
        seats[nm] = (sx, sy, FLOOR + 0.6)
    # ---- misc: sun visors, fan, grab rails, wiper motor housings, log clipboard
    for y0 in (0.66, -0.66):
        vis = _box(f"sun_visor{y0}", (fx - 0.28, y0, 3.38), (0.32, 0.7, 0.01), core.simple("visor_tint", (0.02, 0.03, 0.03), 0.2, alpha=0.55), coll, rot=(0, math.radians(-15), 0))
    fan = core.prim("cyl", "cab_fan", loc=(8.3, 0.0, CEIL - 0.08), scale=(0.16, 0.16, 0.04), mat=M["black"], coll=coll, vertices=24)
    core.prim("cyl", "cab_fan_guard", loc=(8.3, 0.0, CEIL - 0.13), scale=(0.18, 0.18, 0.01), mat=M["metal"], coll=coll, vertices=24)
    for sg in (1, -1):
        core.prim("cyl", f"grab{sg}", loc=(7.9, sg * (HW - 0.06), 2.5), scale=(0.015, 0.015, 0.45), mat=M["metal"], coll=coll, vertices=10)
    clip = _box("log_clipboard", (desk_x + 0.05, -0.75, desk_h + 0.1), (0.22, 0.3, 0.01), core.simple("clipboard", (0.25, 0.15, 0.06), 0.6), coll, rot=top_rot)
    paper = _box("log_paper", (desk_x + 0.045, -0.75, desk_h + 0.108), (0.2, 0.27, 0.002), core.simple("paper", (0.75, 0.73, 0.68), 0.8), coll, rot=top_rot)
    # cab light (off in daylight; dim warm when lit)
    ld = bpy.data.lights.new("cab_light", "AREA")
    ld.energy, ld.size, ld.color = (6.0 if lit else 0.0), 0.3, (1.0, 0.85, 0.65)
    lo = bpy.data.objects.new("cab_light", ld)
    core.link(lo, coll)
    lo.location = (8.2, 0.0, CEIL - 0.05)
    lo.rotation_euler = (0, 0, 0)
    # instrument glow on the driver's hands/face
    ld2 = bpy.data.lights.new("instrument_glow", "AREA")
    ld2.energy, ld2.size, ld2.color = (1.5 if lit else 0.0), 0.35, (0.6, 0.9, 1.0)
    lo2 = bpy.data.objects.new("instrument_glow", ld2)
    core.link(lo2, coll)
    lo2.location = hood_c + Vector((-0.2, 0, 0.02))
    core.look_at(lo2, (8.4, 0.66, 2.6))
    # parent everything to root
    for o in list(coll.objects):
        if o.parent is None and o is not root:
            o.parent = root
    eye = Vector((8.62, 0.62, FLOOR + 1.4))
    return {"root": root, "coll": coll, "seats": seats, "brake": brake_pivot, "horn": horn_pivot, "eye": eye,
            "gauges": gauges, "emergency": emh, "desk_h": desk_h, "desk_x": desk_x, "fx": fx}


def place(root, path, s, z_off=0.0):
    """Stand the cab (loco-local frame) on the track: front cab at arc length s, facing along +s.
    The loco centre sits HL - 1 m behind the cab front."""
    p, t, l = path.at(s - (HL - 1.0))
    yaw = math.atan2(t[1], t[0])
    root.location = (p[0], p[1], p[2] + z_off)
    root.rotation_euler = (0, 0, yaw)
    bpy.context.view_layer.update()
    return yaw


def world(root, v):
    return root.matrix_world @ Vector(v)
