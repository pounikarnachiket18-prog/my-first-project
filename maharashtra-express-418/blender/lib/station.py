"""Keshavwadi Halt: platform, station-master cabin, shelter, bilingual board, 4:12 clock,
colour-light signal, sodium lamps, memorial plaque, benches. Fictional, no railway logos."""
import math
import os

import bpy
import numpy as np

from . import core, track, konkan
from .terrain import laterite_mat

PLAT_H = 0.84      # platform top above path z (rail top is ~0.18)
PLAT_EDGE = 1.676  # edge distance from track centre
PLAT_W = 5.5


# ----------------------------------------------------------------------------- materials
def wet_concrete_mat(name="platform_concrete"):
    """Monsoon-wet concrete: dark, with glossy puddles in the low spots."""
    m, n = core.new_mat(name)
    if n is None:
        return m
    b = core.bsdf_of(m)
    tc = n.add("ShaderNodeTexCoord")
    noise = n.add("ShaderNodeTexNoise", in_Scale=0.35, in_Detail=6.0)
    n.link(tc.outputs["Object"], noise.inputs["Vector"])
    fine = n.add("ShaderNodeTexNoise", in_Scale=30.0, in_Detail=10.0)
    n.link(tc.outputs["Object"], fine.inputs["Vector"])
    ramp = n.add("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.05, 0.048, 0.045, 1)
    ramp.color_ramp.elements[1].color = (0.16, 0.15, 0.14, 1)
    n.link(fine.outputs["Fac"], ramp.inputs["Fac"])
    puddle = n.add("ShaderNodeMapRange", in_From_Min=0.56, in_From_Max=0.6)
    n.link(noise.outputs["Fac"], puddle.inputs["Value"])
    dark = n.add("ShaderNodeMix", data_type="RGBA")
    n.link(puddle.outputs[0], dark.inputs["Factor"])
    n.link(ramp.outputs["Color"], dark.inputs["A"])
    dark.inputs["B"].default_value = (0.025, 0.024, 0.024, 1)
    n.link(dark.outputs["Result"], b.inputs["Base Color"])
    rr = n.add("ShaderNodeMapRange", in_To_Min=0.55, in_To_Max=0.03)
    n.link(puddle.outputs[0], rr.inputs["Value"])
    n.link(rr.outputs[0], b.inputs["Roughness"])
    bmp = n.add("ShaderNodeMath", operation="MULTIPLY")
    n.link(fine.outputs["Fac"], bmp.inputs[0])
    inv = n.add("ShaderNodeMath", operation="SUBTRACT")
    inv.inputs[0].default_value = 1.0
    n.link(puddle.outputs[0], inv.inputs[1])
    n.link(inv.outputs[0], bmp.inputs[1])
    bump = n.add("ShaderNodeBump", in_Strength=0.25)
    n.link(bmp.outputs[0], bump.inputs["Height"])
    n.link(bump.outputs[0], b.inputs["Normal"])
    return m


def paint_mat(name, color, rough=0.55):
    m, n = core.new_mat(name)
    if n is None:
        return m
    b = core.bsdf_of(m)
    core.grime_layer(n, b, color, tuple(c * 0.35 for c in color), scale=5.0, amount=0.35, zmin=0.0, zmax=1.2, rough=(rough, 0.9))
    return m


# ----------------------------------------------------------------------------- pieces
def platform(path, s0, s1, side=1, coll=None):
    e, h, w = PLAT_EDGE, PLAT_H, PLAT_W
    prof = [(e + w, -0.9), (e + w, h), (e + 0.45, h), (e + 0.02, h), (e, h - 0.06), (e + 0.12, -0.2), (e + 0.12, -0.9)]
    prof = [(side * a, z) for a, z in prof]
    if side < 0:
        prof = prof[::-1]
    top = track.sweep(path, prof, s0, s1, step=1.0, name="platform", mat=wet_concrete_mat(), coll=coll)
    # yellow safety line + dressed coping stone
    line = [(side * (e + 0.42), h + 0.004), (side * (e + 0.42), h + 0.008), (side * (e + 0.27), h + 0.008), (side * (e + 0.27), h + 0.004)]
    if side < 0:
        line = line[::-1]
    yl = track.sweep(path, line, s0 + 0.3, s1 - 0.3, step=1.0, name="platform_line", mat=paint_mat("yellow_line", (0.62, 0.45, 0.04), 0.5), coll=coll)
    cop = [(side * (e - 0.01), h - 0.07), (side * (e - 0.01), h + 0.012), (side * (e + 0.26), h + 0.012), (side * (e + 0.26), h - 0.07)]
    if side < 0:
        cop = cop[::-1]
    cp = track.sweep(path, cop, s0, s1, step=1.0, name="platform_coping", mat=laterite_mat("coping_stone", (0.6, 0.3)), coll=coll)
    # ramps at both ends
    return [top, yl, cp]


def frame_at(path, s, lateral, side=1):
    """Position + yaw for an object standing on the platform at arc s, `lateral` m from the edge."""
    p, t, l = path.at(s)
    q = p + l * side * (PLAT_EDGE + lateral)
    yaw = math.atan2(t[1], t[0])
    return np.array([q[0], q[1], p[2] + PLAT_H]), yaw


def _group(name, obs, loc, yaw, coll):
    root = bpy.data.objects.new(name, None)
    core.link(root, coll)
    for o in obs:
        if o.parent is None:
            o.parent = root
    root.location = tuple(loc)
    root.rotation_euler = (0, 0, yaw)
    return root


def sm_cabin(coll, loc, yaw, lit=True):
    """Small station-master cabin: whitewash over a laterite dado, Mangalore tiles, front window."""
    wash = paint_mat("cabin_wash", (0.58, 0.52, 0.40), 0.85)
    lat = laterite_mat()
    tile = konkan.terracotta_mat()
    wood = konkan.wood_mat()
    door_m = konkan.painted_wood_mat("cabin_door", (0.18, 0.05, 0.04))
    W, D, H = 5.0, 3.6, 2.9
    obs = []
    walls = []
    t = 0.25
    for nm, l_, sc in (("cab_wf", (0, -D / 2 + t / 2, H / 2), (W / 2, t / 2, H / 2)),
                       ("cab_wb", (0, D / 2 - t / 2, H / 2), (W / 2, t / 2, H / 2)),
                       ("cab_wl", (-W / 2 + t / 2, 0, H / 2), (t / 2, D / 2 - t, H / 2)),
                       ("cab_wr", (W / 2 - t / 2, 0, H / 2), (t / 2, D / 2 - t, H / 2))):
        walls.append(core.prim("cube", nm, loc=l_, scale=sc, mat=wash, coll=coll))
    # front faces -Y (towards the track): door at left, big window at right
    cuts = [((-1.4, -D / 2 + t / 2, 1.05), (0.5, 0.3, 1.05)), ((0.9, -D / 2 + t / 2, 1.55), (0.95, 0.3, 0.6))]
    for i, (cl, cs) in enumerate(cuts):
        c = core.prim("cube", f"cab_cut{i}", loc=cl, scale=cs, coll=coll)
        c.hide_render = c.hide_viewport = True
        m = walls[0].modifiers.new(f"cut{i}", "BOOLEAN")
        m.object, m.operation, m.solver = c, "DIFFERENCE", "EXACT"
        obs.append(c)
    obs += walls
    obs.append(core.prim("cube", "cab_dado", loc=(0, -D / 2 - 0.005, 0.45), scale=(W / 2 + 0.01, 0.02, 0.45), mat=lat, coll=coll))
    obs.append(core.prim("plane", "cab_floor", loc=(0, 0, 0.01), scale=(W / 2 - t, D / 2 - t, 1), mat=konkan.earth_floor_mat("cab_floor_m"), coll=coll))
    obs.append(core.prim("plane", "cab_ceiling", loc=(0, 0, H - 0.01), rot=(math.pi, 0, 0), scale=(W / 2 - t, D / 2 - t, 1), mat=wash, coll=coll))
    # window frame + bars, door leaf ajar
    for k in range(6):
        obs.append(core.prim("cyl", f"cab_bar{k}", loc=(0.9 - 0.95 + 1.9 * (k + 0.5) / 6, -D / 2 + 0.12, 1.55), scale=(0.015, 0.015, 0.6), mat=core.simple("iron_bar", (0.04, 0.04, 0.04), rough=0.5, metal=1.0), coll=coll, vertices=8))
    obs.append(core.prim("cube", "cab_sill", loc=(0.9, -D / 2 - 0.02, 0.92), scale=(1.05, 0.12, 0.04), mat=wood, coll=coll))
    leaf = core.prim("cube", "cab_door", loc=(-1.4 - 0.5 + 0.48 * math.cos(0.5), -D / 2 + 0.02 - 0.48 * math.sin(0.5) * -1, 1.04), rot=(0, 0, -0.5), scale=(0.48, 0.03, 1.02), mat=door_m, coll=coll)
    obs.append(leaf)
    # roof: gable along X, generous eaves, tiles
    pitch = math.radians(24)
    ov = 0.7
    half = D / 2 + ov
    sl = half / math.cos(pitch)
    eave = H - ov * math.tan(pitch)
    Lr = W + 1.0
    obs.append(konkan.tile_roof("cab_roof_f", (Lr / 2, -half, eave), (-1, 0, 0), (0, math.cos(pitch), math.sin(pitch)), Lr, sl, tile, coll=coll, seed=7))
    obs.append(konkan.tile_roof("cab_roof_b", (-Lr / 2, half, eave), (1, 0, 0), (0, -math.cos(pitch), math.sin(pitch)), Lr, sl, tile, coll=coll, seed=8))
    rz = H + (D / 2) * math.tan(pitch)
    obs.append(konkan.ridge_cap("cab_ridge", (-Lr / 2, 0, rz + 0.04), (Lr / 2, 0, rz + 0.04), tile, coll))
    for x in (-W / 2 + t / 2, W / 2 - t / 2):
        g = core.mesh_object(f"cab_gable{x}", [(x, -D / 2, H), (x, D / 2, H), (x, 0, rz - 0.02)], [(0, 1, 2)], wash, coll)
        sg = g.modifiers.new("solid", "SOLIDIFY")
        sg.thickness = t
        obs.append(g)
    # interior: desk with register + lamp (shot 2.2 has its own close-up set)
    obs.append(core.prim("cube", "cab_desk", loc=(0.9, -D / 2 + 0.75, 0.78), scale=(1.0, 0.4, 0.03), mat=wood, coll=coll))
    if lit:
        ld = bpy.data.lights.new("cab_tube", "AREA")
        ld.shape, ld.size, ld.size_y = "RECTANGLE", 1.2, 0.05
        ld.energy, ld.color = 90, (0.85, 0.95, 1.0)
        lo = bpy.data.objects.new("cab_tube", ld)
        core.link(lo, coll)
        lo.location = (0.5, 0.2, H - 0.08)
        obs.append(lo)
    return _group("sm_cabin", obs, loc, yaw, coll), {"W": W, "D": D, "H": H, "eave": eave}


def station_board(coll, loc, yaw):
    wood_post = paint_mat("board_post", (0.04, 0.04, 0.04), 0.6)
    png = os.path.join(core.ASSETS, "decals", "station_board.png")
    face = core.image_mat("station_board_face", png, rough=0.55, alpha=False)
    obs = []
    for x in (-1.25, 1.25):
        obs.append(core.prim("cube", f"sb_post{x}", loc=(x, 0, 1.25), scale=(0.05, 0.05, 1.25), mat=wood_post, coll=coll))
    obs.append(core.prim("cube", "sb_back", loc=(0, 0, 2.2), scale=(1.42, 0.03, 0.5), mat=wood_post, coll=coll))
    for sgn in (-1, 1):
        obs.append(core.prim("plane", f"sb_face{sgn}", loc=(0, sgn * 0.032, 2.2), rot=(math.pi / 2, 0, 0 if sgn < 0 else math.pi), scale=(1.38, 0.46, 1), mat=face, coll=coll))
    return _group("station_board", obs, loc, yaw, coll)


def clock(coll, loc, yaw, hh=4, mm=12, ss=0, name="station_clock", scale=1.0):
    """Wall/bracket clock: brass rim, ivory dial, black hands. Returns (root, hands dict)."""
    brass = core.simple("clock_brass", (0.55, 0.38, 0.14), rough=0.28, metal=1.0)
    black = core.simple("clock_hand", (0.015, 0.015, 0.015), rough=0.4)
    glass = core.simple("clock_glass", (1, 1, 1), rough=0.02, spec=0.6, alpha=0.08)
    face = core.image_mat("clock_face_m", os.path.join(core.ASSETS, "decals", "clock_face.png"), rough=0.5, alpha=True)
    R = 0.3 * scale
    obs = []
    rim = core.prim("torus", f"{name}_rim", loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), mat=brass, coll=coll, major_radius=R, minor_radius=0.035 * scale, major_segments=64, minor_segments=16)
    case = core.prim("cyl", f"{name}_case", loc=(0, 0.06 * scale, 0), rot=(math.pi / 2, 0, 0), scale=(R, R, 0.06 * scale), mat=brass, coll=coll, vertices=64)
    dial = core.prim("plane", f"{name}_dial", loc=(0, -0.002, 0), rot=(math.pi / 2, 0, 0), scale=(R * 0.97, R * 0.97, 1), mat=face, coll=coll)
    gl = core.prim("sphere", f"{name}_glass", loc=(0, -0.01 * scale, 0), scale=(R * 0.98, 0.04 * scale, R * 0.98), mat=glass, coll=coll, segments=48, ring_count=16)
    for o in (rim, case, gl):
        o.data.shade_smooth()
    obs += [rim, case, dial, gl]
    hands = {}
    for nm, length, width, dz in (("hour", 0.55, 0.035, -0.012), ("minute", 0.8, 0.024, -0.018), ("second", 0.86, 0.008, -0.024)):
        piv = bpy.data.objects.new(f"{name}_{nm}_pivot", None)
        core.link(piv, coll)
        piv.location = (0, dz * scale, 0)
        mat = black if nm != "second" else core.simple("clock_second", (0.45, 0.04, 0.03), rough=0.4)
        tail = 0.2 if nm == "second" else 0.07
        hnd = core.prim("cube", f"{name}_{nm}", loc=(0, 0, R * length / 2 - R * tail / 2), scale=(R * width, 0.002 * scale, R * length / 2 + R * tail / 2), mat=mat, coll=coll)
        if nm != "second":  # taper towards the tip
            tp = hnd.modifiers.new("taper", "SIMPLE_DEFORM")
            tp.deform_method, tp.deform_axis, tp.factor = "TAPER", "Z", -0.9
        hnd.parent = piv
        obs.append(piv)
        hands[nm] = piv
    cap = core.prim("cyl", f"{name}_cap", loc=(0, -0.03 * scale, 0), rot=(math.pi / 2, 0, 0), scale=(0.018 * scale, 0.018 * scale, 0.008), mat=brass, coll=coll, vertices=24)
    obs.append(cap)
    root = _group(name, obs, loc, yaw, coll)
    set_clock(hands, hh, mm, ss)
    return root, hands


def set_clock(hands, hh, mm, ss=0.0, frame=None):
    """Hands rotate about the dial normal (local -Y faces the viewer, so clockwise = +Y rotation)."""
    sec = ss
    mins = mm + sec / 60.0
    hours = (hh % 12) + mins / 60.0
    for nm, ang in (("hour", hours * 30), ("minute", mins * 6), ("second", sec * 6)):
        hands[nm].rotation_euler = (0, math.radians(ang), 0)
        if frame is not None:
            hands[nm].keyframe_insert("rotation_euler", frame=frame)


def signal(coll, loc, yaw, aspect="green"):
    """Colour-light signal: banded mast, hooded 3-lamp head facing -Y."""
    band_w = core.simple("sig_white", (0.7, 0.7, 0.68), rough=0.5)
    band_b = core.simple("sig_black", (0.02, 0.02, 0.02), rough=0.5)
    head_m = core.simple("sig_head", (0.015, 0.015, 0.015), rough=0.45)
    obs = []
    for k in range(10):
        obs.append(core.prim("cyl", f"sig_mast{k}", loc=(0, 0, 0.25 + k * 0.5), scale=(0.09, 0.09, 0.25), mat=band_w if k % 2 else band_b, coll=coll, vertices=16))
    obs.append(core.prim("cube", "sig_head", loc=(0, -0.12, 5.6), scale=(0.28, 0.12, 0.75), mat=head_m, coll=coll))
    obs.append(core.prim("cube", "sig_back", loc=(0, -0.25, 5.6), scale=(0.5, 0.01, 0.95), mat=head_m, coll=coll))
    lamps = {"red": (6.05, (1.0, 0.04, 0.02)), "yellow": (5.6, (1.0, 0.5, 0.0)), "green": (5.15, (0.1, 1.0, 0.45))}
    lights = {}
    for nm, (z, col) in lamps.items():
        on = nm == aspect
        lm = core.emission(f"sig_lamp_{nm}_{'on' if on else 'off'}", col if on else tuple(c * 0.05 for c in col), 60.0 if on else 0.3)
        obs.append(core.prim("cyl", f"sig_lamp_{nm}", loc=(0, -0.245, z), rot=(math.pi / 2, 0, 0), scale=(0.11, 0.11, 0.01), mat=lm, coll=coll, vertices=24))
        hood = core.prim("cyl", f"sig_hood_{nm}", loc=(0, -0.34, z + 0.02), rot=(math.pi / 2, 0, 0), scale=(0.15, 0.15, 0.1), mat=head_m, coll=coll, vertices=24, end_fill_type="NOTHING")   # open tube, not a lid
        hood.modifiers.new("hollow", "SOLIDIFY").thickness = 0.01
        obs.append(hood)
        if on:
            ld = bpy.data.lights.new(f"sig_glow_{nm}", "SPOT")
            ld.energy, ld.color, ld.spot_size, ld.shadow_soft_size = 120, col, math.radians(30), 0.1
            lo = bpy.data.objects.new(f"sig_glow_{nm}", ld)
            core.link(lo, coll)
            lo.location = (0, -0.3, z)
            lo.rotation_euler = (math.radians(90), 0, 0)
            obs.append(lo)
            lights[nm] = lo
    return _group("signal", obs, loc, yaw, coll), lights


def sodium_lamp(coll, loc, yaw, name="sodium_lamp", energy=2400):
    pole_m = core.simple("lamp_pole", (0.18, 0.18, 0.17), rough=0.6, metal=0.6)
    obs = [core.prim("cyl", f"{name}_pole", loc=(0, 0, 3.0), scale=(0.06, 0.06, 3.0), mat=pole_m, coll=coll, vertices=12)]
    obs.append(core.prim("cyl", f"{name}_arm", loc=(0, -0.55, 6.05), rot=(math.pi / 2, 0, 0), scale=(0.03, 0.03, 0.6), mat=pole_m, coll=coll, vertices=8))
    obs.append(core.prim("cube", f"{name}_housing", loc=(0, -1.1, 6.02), scale=(0.16, 0.3, 0.07), mat=pole_m, coll=coll))
    obs.append(core.prim("cube", f"{name}_lens", loc=(0, -1.1, 5.94), scale=(0.13, 0.25, 0.012), mat=core.emission("sodium_glow", (1.0, 0.42, 0.06), 9.0), coll=coll))
    ld = bpy.data.lights.new(name + "_light", "SPOT")
    ld.energy, ld.color, ld.spot_size, ld.spot_blend, ld.shadow_soft_size = energy, (1.0, 0.45, 0.1), math.radians(120), 0.6, 0.15
    lo = bpy.data.objects.new(name + "_light", ld)
    core.link(lo, coll)
    lo.location = (0, -1.1, 5.9)
    obs.append(lo)
    return _group(name, obs, loc, yaw, coll)


def memorial(coll, loc, yaw):
    lat = laterite_mat("laterite_plinth", (0.5, 0.25))
    granite = core.simple("granite_black", (0.015, 0.015, 0.016), rough=0.18, spec=0.6)
    face = core.image_mat("plaque_face", os.path.join(core.ASSETS, "decals", "memorial_plaque.png"), rough=0.2, alpha=False)
    obs = [core.prim("cube", "mem_plinth", loc=(0, 0, 0.35), scale=(0.55, 0.3, 0.35), mat=lat, coll=coll)]
    slab = core.prim("cube", "mem_slab", loc=(0, 0.05, 1.05), rot=(math.radians(-8), 0, 0), scale=(0.5, 0.06, 0.34), mat=granite, coll=coll)
    core.bevel(slab, 0.01, 2)
    obs.append(slab)
    obs.append(core.prim("plane", "mem_face", loc=(0, -0.016, 1.05), rot=(math.radians(90 - 8), 0, 0), scale=(0.46, 0.29, 1), mat=face, coll=coll))
    return _group("memorial", obs, loc, yaw, coll)


def bench(coll, loc, yaw, name="bench"):
    conc = wet_concrete_mat()
    wood = konkan.wood_mat()
    obs = []
    for x in (-0.75, 0.75):
        obs.append(core.prim("cube", f"{name}_leg{x}", loc=(x, 0, 0.22), scale=(0.06, 0.22, 0.22), mat=conc, coll=coll))
    for k in range(3):
        obs.append(core.prim("cube", f"{name}_slat{k}", loc=(0, -0.14 + k * 0.14, 0.46), scale=(0.95, 0.055, 0.02), mat=wood, coll=coll))
    return _group(name, obs, loc, yaw, coll)


def shelter(coll, loc, yaw, length=9.0, depth=3.2):
    """Open platform shelter: steel posts, tiled lean-to roof sloping away from the track."""
    pole_m = paint_mat("shelter_post", (0.12, 0.03, 0.03), 0.5)
    tile = konkan.terracotta_mat()
    obs = []
    for x in np.linspace(-length / 2 + 0.3, length / 2 - 0.3, 4):
        for y, h in ((-depth / 2 + 0.3, 3.1), (depth / 2 - 0.3, 2.7)):
            obs.append(core.prim("cyl", f"sh_post{x:.1f}{y:.1f}", loc=(x, y, h / 2), scale=(0.06, 0.06, h / 2), mat=pole_m, coll=coll, vertices=12))
    slope = math.atan2(0.5, depth)
    obs.append(konkan.tile_roof("shelter_roof", (length / 2 + 0.3, -depth / 2 - 0.5, 3.2), (-1, 0, 0), (0, math.cos(-slope), math.sin(-slope)), length + 0.6, depth + 1.0, tile, coll=coll, seed=11))
    return _group("shelter", obs, loc, yaw, coll)
