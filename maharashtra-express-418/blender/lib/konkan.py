"""Traditional Konkan house (Jadhav family home near milestone 418) and village props.

House local axes: front faces -Y, +X to the right when facing the house, +Z up, origin at
ground level in the middle of the front wall.
"""
import math
import os

import bpy
import numpy as np

from . import core
from .terrain import laterite_mat, leaf_mat, leafcard_collection, bark_mat


# ----------------------------------------------------------------------------- materials
def terracotta_mat():
    m, n = core.new_mat("mangalore_tile")
    if n is None:
        return m
    b = core.bsdf_of(m)
    attr = n.add("ShaderNodeAttribute", attribute_name="tile_rand")
    tc = n.add("ShaderNodeTexCoord")
    ramp = n.add("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.20, 0.045, 0.018, 1)
    ramp.color_ramp.elements[1].color = (0.36, 0.10, 0.035, 1)
    e = ramp.color_ramp.elements.new(0.5)
    e.color = (0.28, 0.07, 0.025, 1)
    n.link(attr.outputs["Fac"], ramp.inputs["Fac"])
    # monsoon algae / soot streaks running down the slope + moss patches
    noise = n.add("ShaderNodeTexNoise", in_Scale=1.2, in_Detail=8.0)
    n.link(tc.outputs["Object"], noise.inputs["Vector"])
    streak_map = n.add("ShaderNodeMapping", in_Scale=(6.0, 0.6, 0.6))
    n.link(tc.outputs["Object"], streak_map.inputs["Vector"])
    streak = n.add("ShaderNodeTexNoise", in_Scale=2.0, in_Detail=5.0)
    n.link(streak_map.outputs[0], streak.inputs["Vector"])
    dirt = n.add("ShaderNodeMapRange", in_From_Min=0.45, in_From_Max=0.75)
    sm = n.add("ShaderNodeMath", operation="MULTIPLY")
    n.link(noise.outputs["Fac"], sm.inputs[0])
    n.link(streak.outputs["Fac"], sm.inputs[1])
    sm2 = n.add("ShaderNodeMath", operation="MULTIPLY", in_Value=1.6)
    n.link(sm.outputs[0], sm2.inputs[0])
    sm2.inputs[1].default_value = 1.8
    n.link(sm2.outputs[0], dirt.inputs["Value"])
    mix = n.add("ShaderNodeMix", data_type="RGBA")
    n.link(dirt.outputs[0], mix.inputs["Factor"])
    n.link(ramp.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = (0.03, 0.028, 0.02, 1)
    moss = n.add("ShaderNodeTexNoise", in_Scale=3.5, in_Detail=6.0)
    n.link(tc.outputs["Object"], moss.inputs["Vector"])
    mm = n.add("ShaderNodeMapRange", in_From_Min=0.62, in_From_Max=0.7)
    n.link(moss.outputs["Fac"], mm.inputs["Value"])
    mix2 = n.add("ShaderNodeMix", data_type="RGBA")
    n.link(mm.outputs[0], mix2.inputs["Factor"])
    n.link(mix.outputs["Result"], mix2.inputs["A"])
    mix2.inputs["B"].default_value = (0.03, 0.05, 0.012, 1)
    n.link(mix2.outputs["Result"], b.inputs["Base Color"])
    rr = n.add("ShaderNodeMapRange", in_To_Min=0.45, in_To_Max=0.85)
    n.link(dirt.outputs[0], rr.inputs["Value"])
    n.link(rr.outputs[0], b.inputs["Roughness"])
    fine = n.add("ShaderNodeTexNoise", in_Scale=90.0, in_Detail=4.0)
    n.link(tc.outputs["Object"], fine.inputs["Vector"])
    bump = n.add("ShaderNodeBump", in_Strength=0.15)
    n.link(fine.outputs["Fac"], bump.inputs["Height"])
    n.link(bump.outputs[0], b.inputs["Normal"])
    return m


def wood_mat(name="wood_teak", base=(0.11, 0.05, 0.02), dark=(0.04, 0.02, 0.01), grain_scale=(1.0, 1.0, 18.0)):
    m, n = core.new_mat(name)
    if n is None:
        return m
    b = core.bsdf_of(m)
    tc = n.add("ShaderNodeTexCoord")
    mp = n.add("ShaderNodeMapping", in_Scale=grain_scale)
    n.link(tc.outputs["Object"], mp.inputs["Vector"])
    w = n.add("ShaderNodeTexWave", wave_type="RINGS", in_Scale=2.0, in_Distortion=8.0, in_Detail=4.0)
    n.link(mp.outputs[0], w.inputs["Vector"])
    ramp = n.add("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*dark, 1)
    ramp.color_ramp.elements[1].color = (*base, 1)
    n.link(w.outputs["Fac"], ramp.inputs["Fac"])
    n.link(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6
    bump = n.add("ShaderNodeBump", in_Strength=0.2)
    n.link(w.outputs["Fac"], bump.inputs["Height"])
    n.link(bump.outputs[0], b.inputs["Normal"])
    return m


def painted_wood_mat(name="door_blue", color=(0.035, 0.11, 0.20)):
    """Old blue paint on wood, chipped and faded."""
    m, n = core.new_mat(name)
    if n is None:
        return m
    b = core.bsdf_of(m)
    tc = n.add("ShaderNodeTexCoord")
    noise = n.add("ShaderNodeTexNoise", in_Scale=14.0, in_Detail=10.0, in_Roughness=0.7)
    n.link(tc.outputs["Object"], noise.inputs["Vector"])
    chip = n.add("ShaderNodeMapRange", in_From_Min=0.62, in_From_Max=0.66)
    n.link(noise.outputs["Fac"], chip.inputs["Value"])
    fade = n.add("ShaderNodeTexNoise", in_Scale=2.0, in_Detail=4.0)
    n.link(tc.outputs["Object"], fade.inputs["Vector"])
    paint = n.add("ShaderNodeMix", data_type="RGBA")
    n.link(fade.outputs["Fac"], paint.inputs["Factor"])
    paint.inputs["A"].default_value = (*color, 1)
    paint.inputs["B"].default_value = (color[0] * 1.6 + 0.04, color[1] * 1.4 + 0.04, color[2] * 1.2 + 0.04, 1)
    col = n.add("ShaderNodeMix", data_type="RGBA")
    n.link(chip.outputs[0], col.inputs["Factor"])
    n.link(paint.outputs["Result"], col.inputs["A"])
    col.inputs["B"].default_value = (0.07, 0.04, 0.02, 1)
    n.link(col.outputs["Result"], b.inputs["Base Color"])
    rr = n.add("ShaderNodeMapRange", in_To_Min=0.5, in_To_Max=0.8)
    n.link(chip.outputs[0], rr.inputs["Value"])
    n.link(rr.outputs[0], b.inputs["Roughness"])
    w = n.add("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X", in_Scale=6.0, in_Distortion=4.0)
    n.link(tc.outputs["Object"], w.inputs["Vector"])
    hsum = n.add("ShaderNodeMath", operation="MULTIPLY_ADD", in_Value=0.3)
    n.link(w.outputs["Fac"], hsum.inputs[0])
    hsum.inputs[1].default_value = 0.3
    n.link(chip.outputs[0], hsum.inputs[2])
    bump = n.add("ShaderNodeBump", in_Strength=0.3)
    n.link(hsum.outputs[0], bump.inputs["Height"])
    n.link(bump.outputs[0], b.inputs["Normal"])
    return m


def earth_floor_mat(name="courtyard_earth"):
    """Red-earth courtyard, smoothed and swept, darker where wet."""
    m, n = core.new_mat(name)
    if n is None:
        return m
    b = core.bsdf_of(m)
    tc = n.add("ShaderNodeTexCoord")
    noise = n.add("ShaderNodeTexNoise", in_Scale=0.6, in_Detail=8.0)
    n.link(tc.outputs["Object"], noise.inputs["Vector"])
    fine = n.add("ShaderNodeTexNoise", in_Scale=25.0, in_Detail=8.0)
    n.link(tc.outputs["Object"], fine.inputs["Vector"])
    ramp = n.add("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.07, 0.025, 0.012, 1)
    ramp.color_ramp.elements[1].color = (0.20, 0.065, 0.028, 1)
    n.link(noise.outputs["Fac"], ramp.inputs["Fac"])
    n.link(ramp.outputs["Color"], b.inputs["Base Color"])
    rr = n.add("ShaderNodeMapRange", in_To_Min=0.72, in_To_Max=1.0)
    n.link(noise.outputs["Fac"], rr.inputs["Value"])
    n.link(rr.outputs[0], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.25
    peb = n.add("ShaderNodeTexVoronoi", in_Scale=60.0)
    n.link(tc.outputs["Object"], peb.inputs["Vector"])
    pm = n.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    n.link(peb.outputs["Distance"], pm.inputs[0])
    pm.inputs[1].default_value = -0.6
    n.link(fine.outputs["Fac"], pm.inputs[2])
    fine = pm
    bump = n.add("ShaderNodeBump", in_Strength=0.45)
    n.link(fine.outputs[0], bump.inputs["Height"])
    n.link(bump.outputs[0], b.inputs["Normal"])
    return m


def whitewash_mat():
    m, n = core.new_mat("lime_whitewash")
    if n is None:
        return m
    b = core.bsdf_of(m)
    core.grime_layer(n, b, (0.42, 0.41, 0.37), (0.10, 0.085, 0.06), scale=4.0, amount=0.5, zmin=0.0, zmax=1.4, rough=(0.8, 0.95))
    return m


# ----------------------------------------------------------------------------- tiles
def tile_roof(name, origin, u_dir, v_dir, length, slope_len, mat, period=0.27, row=0.34, amp=0.028, coll=None, seed=0):
    """Mangalore-tile roof surface: corrugated profile + overlap step per row.
    origin = eave corner, u_dir along the eave, v_dir up the slope (unit vectors)."""
    u_dir, v_dir = np.asarray(u_dir, float), np.asarray(v_dir, float)
    nrm = np.cross(v_dir, u_dir)  # outward (up) for both slopes
    nrm /= np.linalg.norm(nrm)
    nu = int(length / (period / 8)) + 1
    nv = int(slope_len / (row / 10)) + 1
    us = np.linspace(0, length, nu)
    vs = np.linspace(0, slope_len, nv)
    U, Vv = np.meshgrid(us, vs)
    prof = amp * (0.5 - 0.5 * np.cos(2 * np.pi * U / (period / 2)))  # two channels per tile
    ridge = amp * 0.6 * np.exp(-(((U % period) - period / 2) / (period * 0.08)) ** 2)
    frac = (Vv % row) / row
    step = 0.022 * (1 - frac)  # each row's lower edge sits proud of the row below
    H = prof + ridge + step
    rng = np.random.default_rng(seed)
    col_i = (U // period).astype(int)
    row_i = (Vv // row).astype(int)
    rnd_tab = rng.random((col_i.max() + 2, row_i.max() + 2))
    tile_rand = rnd_tab[col_i, row_i]
    H += (tile_rand - 0.5) * 0.006
    P = np.asarray(origin, float)[None, None, :] + U[..., None] * u_dir + Vv[..., None] * v_dir + H[..., None] * nrm
    V = P.reshape(-1, 3)
    F = core.mesh_grid_faces(nv, nu)
    ob = core.mesh_object(name, V, F, mat, coll, smooth=True)
    a = ob.data.attributes.new("tile_rand", "FLOAT", "POINT")
    a.data.foreach_set("value", tile_rand.ravel().astype(np.float32))
    # underside (dark battens) so the roof is opaque from below
    sol = ob.modifiers.new("solid", "SOLIDIFY")
    sol.thickness = 0.03
    return ob


def ridge_cap(name, a, b, mat, coll=None, r=0.12):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = np.linalg.norm(d)
    mid = (a + b) / 2
    ob = core.prim("cyl", name, loc=tuple(mid), scale=(r, r * 0.8, L / 2), mat=mat, coll=coll, vertices=16)
    from mathutils import Vector

    ob.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler()
    return ob


# ----------------------------------------------------------------------------- house
def build_house(loc=(0, 0, 0), yaw=0.0, name="jadhav_house", diya_lit=True, door_open=0.0):
    coll = core.collection(name)
    lat = laterite_mat()
    plinth_m = laterite_mat("laterite_plinth", (0.5, 0.25))
    tile = terracotta_mat()
    wood = wood_mat()
    door_m = painted_wood_mat()
    shutter_m = painted_wood_mat("shutter_blue", (0.03, 0.09, 0.16))
    floor_m = earth_floor_mat("ota_floor")
    dark = core.simple("house_interior_dark", (0.025, 0.018, 0.012), rough=0.9)
    root = bpy.data.objects.new(name + "_root", None)
    core.link(root, coll)
    obs = []
    W, D, PL, H = 10.0, 7.5, 0.6, 2.7  # width, depth, plinth, wall height above plinth
    # plinth (house + verandah) and steps
    pl = core.prim("cube", "plinth", loc=(0, D / 2 - 1.4, PL / 2), scale=(W / 2 + 0.3, D / 2 + 1.7, PL / 2), mat=plinth_m, coll=coll)
    core.bevel(pl, 0.03, 2)
    obs.append(pl)
    otaf = core.prim("plane", "ota_floor", loc=(0, -1.6, PL + 0.005), scale=(W / 2 + 0.25, 1.55, 1), mat=floor_m, coll=coll)
    obs.append(otaf)
    for k in range(3):
        st = core.prim("cube", f"step{k}", loc=(0, -3.35 - 0.3 * k, PL * (2 - k) / 3 / 2 + 0.0), scale=(0.9, 0.16, PL * (3 - k) / 6), mat=plinth_m, coll=coll)
        core.bevel(st, 0.02, 2)
        obs.append(st)
    # walls (boolean openings)
    t = 0.32
    walls = []
    for nm, loc_, sc in (
        ("wall_front", (0, t / 2, PL + H / 2), (W / 2, t / 2, H / 2)),
        ("wall_back", (0, D - t / 2, PL + H / 2), (W / 2, t / 2, H / 2)),
        ("wall_left", (-W / 2 + t / 2, D / 2, PL + H / 2), (t / 2, D / 2 - t - 0.002, H / 2)),
        ("wall_right", (W / 2 - t / 2, D / 2, PL + H / 2), (t / 2, D / 2 - t - 0.002, H / 2)),
    ):
        w = core.prim("cube", nm, loc=loc_, scale=sc, mat=lat, coll=coll)
        walls.append(w)
    # interior: dark box so openings show depth, warm when lit
    inner = core.prim("plane", "interior_floor", loc=(0, D / 2, PL + 0.01), scale=(W / 2 - t, D / 2 - t, 1), mat=dark, coll=coll)
    ceil = core.prim("plane", "interior_ceiling", loc=(0, D / 2, PL + H - 0.02), rot=(math.pi, 0, 0), scale=(W / 2 - t, D / 2 - t, 1), mat=wood, coll=coll)
    obs.append(ceil)
    openings = []
    door_w, door_h = 1.2, 2.05
    openings.append(("door", (0, t / 2, PL + door_h / 2), (door_w / 2, 0.4, door_h / 2), walls[0], (0, -1)))
    win = (0.95, 1.05)
    for x in (-2.9, 2.9):
        openings.append((f"win_f{x}", (x, t / 2, PL + 1.0 + win[1] / 2), (win[0] / 2, 0.4, win[1] / 2), walls[0], (0, -1)))
    for y in (2.2, 5.2):
        openings.append((f"win_l{y}", (-W / 2 + t / 2, y, PL + 1.0 + win[1] / 2), (0.4, win[0] / 2, win[1] / 2), walls[2], (-1, 0)))
        openings.append((f"win_r{y}", (W / 2 - t / 2, y, PL + 1.0 + win[1] / 2), (0.4, win[0] / 2, win[1] / 2), walls[3], (1, 0)))
    cutters = []
    for nm, l, s, wall, _n in openings:
        c = core.prim("cube", "cut_" + nm, loc=l, scale=s, coll=coll)
        c.hide_render = True
        c.hide_viewport = True
        m = wall.modifiers.new("cut_" + nm, "BOOLEAN")
        m.object = c
        m.operation = "DIFFERENCE"
        m.solver = "EXACT"
        cutters.append(c)
    obs += walls + [inner]
    # door frame + double doors (hinged at outer edges)
    fr_m = wood
    for x in (-door_w / 2 - 0.06, door_w / 2 + 0.06):
        obs.append(core.prim("cube", f"doorjamb{x}", loc=(x, -0.02, PL + door_h / 2), scale=(0.07, 0.1, door_h / 2 + 0.07), mat=fr_m, coll=coll))
    obs.append(core.prim("cube", "doorlintel", loc=(0, -0.02, PL + door_h + 0.1), scale=(door_w / 2 + 0.25, 0.12, 0.1), mat=fr_m, coll=coll))
    obs.append(core.prim("cube", "threshold", loc=(0, 0.0, PL + 0.04), scale=(door_w / 2 + 0.1, 0.16, 0.04), mat=fr_m, coll=coll))
    doors = []
    for side in (-1, 1):
        hinge = bpy.data.objects.new(f"door_hinge{side}", None)
        core.link(hinge, coll)
        hinge.location = (side * door_w / 2, 0.06, PL + 0.02)
        leaf = core.prim("cube", f"door_leaf{side}", loc=(-side * door_w / 4, 0, door_h / 2 - 0.02), scale=(door_w / 4 - 0.005, 0.03, door_h / 2 - 0.03), mat=door_m, coll=coll)
        core.bevel(leaf, 0.008, 2)
        leaf.parent = hinge
        # panel mouldings + iron ring
        for zz in (0.55, 1.45):
            p = core.prim("cube", f"door_panel{side}{zz}", loc=(-side * door_w / 4, -0.035, zz), scale=(door_w / 4 - 0.08, 0.008, 0.33), mat=door_m, coll=coll)
            p.parent = hinge
        ring = core.prim("torus", f"door_ring{side}", loc=(-side * (door_w / 2 - 0.1), -0.05, 1.05), rot=(math.pi / 2, 0, 0), mat=core.simple("iron", (0.03, 0.03, 0.03), rough=0.5, metal=1.0), coll=coll, major_radius=0.05, minor_radius=0.008)
        ring.parent = hinge
        hinge.rotation_euler = (0, 0, -side * door_open * math.radians(95))
        doors.append(hinge)
    # windows: sill, lintel, wooden bars, open shutters (built in wall-local frame)
    for nm, l, _s, wall, nrm2 in openings[1:]:
        x, y, z = l
        ox, oy = nrm2
        ax, ay = -oy, ox  # in-plane axis along the wall
        wyaw = math.atan2(ay, ax)
        cx, cy = x + ox * (t / 2), y + oy * (t / 2)  # outer face centre

        def P(u, w):  # u along wall, w outward
            return (cx + ax * u + ox * w, cy + ay * u + oy * w)

        for k in range(5):
            off = -win[0] / 2 + win[0] * (k + 0.5) / 5
            bx, by = P(off, -t / 2)
            obs.append(core.prim("cyl", f"bar_{nm}{k}", loc=(bx, by, z), scale=(0.022, 0.022, win[1] / 2), mat=wood, coll=coll, vertices=8))
        sx, sy = P(0, 0.04)
        obs.append(core.prim("cube", f"sill_{nm}", loc=(sx, sy, z - win[1] / 2 - 0.04), rot=(0, 0, wyaw), scale=(win[0] / 2 + 0.12, 0.1, 0.04), mat=wood, coll=coll))
        obs.append(core.prim("cube", f"lintel_{nm}", loc=(sx, sy, z + win[1] / 2 + 0.06), rot=(0, 0, wyaw), scale=(win[0] / 2 + 0.18, 0.08, 0.06), mat=wood, coll=coll))
        for side in (-1, 1):
            th = math.radians(150)  # opening angle from closed
            hu = side * win[0] / 2  # hinge at the jamb
            leaf_w = win[0] / 2
            mu = hu - side * math.cos(th) * leaf_w / 2
            mw = 0.04 + math.sin(th) * leaf_w / 2
            px, py = P(mu, mw)
            rz = wyaw + math.atan2(-math.sin(th), -side * math.cos(th))
            sh = core.prim("cube", f"shutter_{nm}{side}", loc=(px, py, z), rot=(0, 0, rz), scale=(leaf_w / 2, 0.022, win[1] / 2), mat=shutter_m, coll=coll)
            core.bevel(sh, 0.006, 2)
            obs.append(sh)
    # roof: main gable (ridge along X) + front lean-to over the ota
    pitch = math.radians(27)
    eave_z = PL + H + 0.05
    half = D / 2 + 0.75  # horizontal run incl. back overhang
    slope_len = half / math.cos(pitch)
    ridge_z = eave_z + (D / 2) * math.tan(pitch)
    Lr = W + 1.4
    back_eave = (-Lr / 2, D + 0.75, eave_z - 0.75 * math.tan(pitch))
    obs.append(tile_roof("roof_back", back_eave, (1, 0, 0), (0, -math.cos(pitch), math.sin(pitch)), Lr, slope_len, tile, coll=coll, seed=1))
    front_eave = (Lr / 2, -0.25, eave_z - 0.25 * math.tan(pitch))
    obs.append(tile_roof("roof_front", front_eave, (-1, 0, 0), (0, math.cos(pitch), math.sin(pitch)), Lr, (D / 2 + 0.25) / math.cos(pitch), tile, coll=coll, seed=2))
    obs.append(ridge_cap("roof_ridge", (-Lr / 2, D / 2, ridge_z + 0.04), (Lr / 2, D / 2, ridge_z + 0.04), tile, coll))
    lean = math.radians(14)
    lt_top = PL + H - 0.15
    run = 3.25
    obs.append(tile_roof("roof_ota", (Lr / 2 - 0.2, -run, lt_top - run * math.tan(lean)), (-1, 0, 0), (0, math.cos(lean), math.sin(lean)), Lr - 0.4, run / math.cos(lean) + 0.05, tile, coll=coll, seed=3))
    # gable triangles (laterite) + eave fascia boards + rafters ends
    for x in (-W / 2 + t / 2, W / 2 - t / 2):
        V = [(x, 0.0, eave_z), (x, D, eave_z), (x, D / 2, ridge_z - 0.02)]
        g = core.mesh_object(f"gable{x}", V, [(0, 1, 2)], lat, coll)
        s_ = g.modifiers.new("solid", "SOLIDIFY")
        s_.thickness = t
        obs.append(g)
    obs.append(core.prim("cube", "fascia_back", loc=(0, D + 0.76, back_eave[2] - 0.06), scale=(Lr / 2, 0.025, 0.09), mat=wood, coll=coll))
    obs.append(core.prim("cube", "fascia_ota", loc=(0, -run - 0.01, lt_top - run * math.tan(lean) - 0.06), scale=(Lr / 2 - 0.2, 0.025, 0.09), mat=wood, coll=coll))
    # verandah posts on stone bases + beam
    beam_z = lt_top - (run - 0.35) * math.tan(lean) - 0.12
    for x in (-4.6, -1.6, 1.6, 4.6):
        obs.append(core.prim("cube", f"post_base{x}", loc=(x, -run + 0.35, PL + 0.1), scale=(0.16, 0.16, 0.1), mat=plinth_m, coll=coll))
        p = core.prim("cube", f"post{x}", loc=(x, -run + 0.35, PL + 0.2 + (beam_z - PL - 0.2) / 2), scale=(0.08, 0.08, (beam_z - PL - 0.2) / 2), mat=wood, coll=coll)
        core.bevel(p, 0.01, 2)
        obs.append(p)
    obs.append(core.prim("cube", "ota_beam", loc=(0, -run + 0.35, beam_z + 0.06), scale=(W / 2 + 0.3, 0.09, 0.08), mat=wood, coll=coll))
    # a wooden bench (bakda) on the ota and a hanging brass bell/lamp hook
    obs.append(core.prim("cube", "bench", loc=(-3.0, -1.0, PL + 0.42), scale=(0.9, 0.25, 0.03), mat=wood, coll=coll))
    for dx in (-0.8, 0.8):
        for dy in (-0.18, 0.18):
            obs.append(core.prim("cube", f"benchleg{dx}{dy}", loc=(-3.0 + dx, -1.0 + dy, PL + 0.2), scale=(0.03, 0.03, 0.2), mat=wood, coll=coll))
    # diya on the right front window sill (shot 1.4 / 4.4)
    d_obs, d_light = diya(coll, (3.12, -0.04, PL + 1.0), lit=diya_lit)
    obs += d_obs
    # warm interior glow behind the windows when the diya is lit
    if diya_lit:
        ld = bpy.data.lights.new("interior_glow", "POINT")
        ld.energy = 70
        ld.color = (1.0, 0.55, 0.22)
        ld.shadow_soft_size = 0.3
        lo = bpy.data.objects.new("interior_glow", ld)
        core.link(lo, coll)
        lo.location = (1.5, 2.0, PL + 1.2)
        obs.append(lo)
    for o in obs + doors + cutters + [d_light]:
        if o is not None and o.parent is None:
            o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, yaw)
    return {"root": root, "doors": doors, "diya_light": d_light, "coll": coll, "plinth": PL}


def diya(coll, loc, lit=True, scale=1.0):
    """Clay diya (lathe profile) with oil, wick and a flame + small point light."""
    clay = core.simple("diya_clay", (0.24, 0.08, 0.03), rough=0.75)
    oil = core.simple("diya_oil", (0.15, 0.09, 0.02), rough=0.05, spec=0.8)
    prof = [(0.0, 0.0), (0.025, 0.0), (0.04, 0.008), (0.05, 0.03), (0.046, 0.032), (0.035, 0.012), (0.0, 0.012)]
    V, F = [], []
    seg = 32
    for k in range(seg):
        a = 2 * math.pi * k / seg
        spout = 1.0 + 0.45 * max(0.0, math.cos(a)) ** 8
        for (r, z) in prof:
            V.append((r * spout * math.cos(a) * scale, r * math.sin(a) * scale, z * scale))
    n = len(prof)
    for k in range(seg):
        k2 = (k + 1) % seg
        for j in range(n - 1):
            F.append((k * n + j, k2 * n + j, k2 * n + j + 1, k * n + j + 1))
    ob = core.mesh_object("diya", V, F, clay, coll, smooth=True)
    ob.location = loc
    obs = [ob]
    o2 = core.prim("cyl", "diya_oil", loc=(loc[0], loc[1], loc[2] + 0.02 * scale), scale=(0.034 * scale, 0.034 * scale, 0.002), mat=oil, coll=coll, vertices=24)
    obs.append(o2)
    wick = core.prim("cyl", "diya_wick", loc=(loc[0] + 0.05 * scale, loc[1], loc[2] + 0.03 * scale), rot=(0, math.radians(35), 0), scale=(0.003, 0.003, 0.015), mat=core.simple("wick", (0.05, 0.04, 0.03), rough=0.9), coll=coll, vertices=6)
    obs.append(wick)
    light = None
    if lit:
        fm = flame_mat()
        fl = core.prim("sphere", "diya_flame", loc=(loc[0] + 0.058 * scale, loc[1], loc[2] + 0.055 * scale), scale=(0.007 * scale, 0.007 * scale, 0.022 * scale), mat=fm, coll=coll, segments=16, ring_count=12)
        obs.append(fl)
        ld = bpy.data.lights.new("diya_light", "POINT")
        ld.energy = 5.0
        ld.color = (1.0, 0.62, 0.25)
        ld.shadow_soft_size = 0.008
        light = bpy.data.objects.new("diya_light", ld)
        core.link(light, coll)
        light.location = (loc[0] + 0.058 * scale, loc[1], loc[2] + 0.06 * scale)
    return obs, light


def flame_mat():
    m, n = core.new_mat("flame")
    if n is None:
        return m
    nt = m.node_tree
    nt.nodes.remove(core.bsdf_of(m))
    tc = n.add("ShaderNodeTexCoord")
    sep = n.add("ShaderNodeSeparateXYZ")
    n.link(tc.outputs["Generated"], sep.inputs[0])
    ramp = n.add("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.25, 0.35, 1.0, 1)
    ramp.color_ramp.elements[0].position = 0.08
    ramp.color_ramp.elements[1].color = (1.0, 0.85, 0.5, 1)
    ramp.color_ramp.elements[1].position = 0.35
    e = ramp.color_ramp.elements.new(0.85)
    e.color = (1.0, 0.45, 0.08, 1)
    n.link(sep.outputs["Z"], ramp.inputs["Fac"])
    em = n.add("ShaderNodeEmission", in_Strength=40.0)
    n.link(ramp.outputs["Color"], em.inputs["Color"])
    tp = n.add("ShaderNodeBsdfTransparent")
    lw = n.add("ShaderNodeLayerWeight", in_Blend=0.4)
    mix = n.add("ShaderNodeMixShader")
    n.link(lw.outputs["Facing"], mix.inputs["Fac"])
    n.link(em.outputs[0], mix.inputs[1])
    n.link(tp.outputs[0], mix.inputs[2])
    n.link(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def tulsi_vrindavan(coll, loc):
    ww = whitewash_mat()
    obs = []
    base = core.prim("cube", "vrindavan_base", loc=(loc[0], loc[1], loc[2] + 0.12), scale=(0.42, 0.42, 0.12), mat=ww, coll=coll)
    body = core.prim("cube", "vrindavan_body", loc=(loc[0], loc[1], loc[2] + 0.6), scale=(0.3, 0.3, 0.38), mat=ww, coll=coll)
    top = core.prim("cube", "vrindavan_top", loc=(loc[0], loc[1], loc[2] + 1.02), scale=(0.36, 0.36, 0.05), mat=ww, coll=coll)
    for o in (base, body, top):
        core.bevel(o, 0.02, 2)
    obs += [base, body, top]
    # niche with a small diya on the front face (lit in night shots)
    niche = core.prim("cube", "vrindavan_niche", loc=(loc[0], loc[1] - 0.296, loc[2] + 0.57), scale=(0.1, 0.008, 0.12), mat=core.simple("niche_dark", (0.03, 0.02, 0.015), rough=0.9), coll=coll)
    obs.append(niche)
    obs.append(core.prim("cube", "vrindavan_ledge", loc=(loc[0], loc[1] - 0.34, loc[2] + 0.43), scale=(0.14, 0.05, 0.015), mat=ww, coll=coll))
    d_obs, d_l = diya(coll, (loc[0] - 0.04, loc[1] - 0.35, loc[2] + 0.445), lit=True, scale=0.8)
    obs += d_obs
    # tulsi bush: leaf-card cluster
    from .terrain import _blob, foliage_gn, bake_modifiers

    hull = bpy.data.materials.get("crown_hull") or core.simple("crown_hull", (0.03, 0.06, 0.015), rough=0.8)
    parts = [_blob(f"tulsi{k}", (loc[0] + dx, loc[1] + dy, loc[2] + 1.28 + dz), 0.16, hull, 70 + k, None) for k, (dx, dy, dz) in enumerate(((0, 0, 0), (0.09, 0.05, 0.1), (-0.07, -0.06, 0.07), (0.02, -0.08, 0.17)))]
    stem = core.prim("cyl", "tulsi_stem", loc=(loc[0], loc[1], loc[2] + 1.12), scale=(0.015, 0.015, 0.1), mat=bark_mat())
    t = core.join(parts + [stem], "tulsi")
    foliage_gn(t, density=140.0, card=(0.06, 0.1), seed=5)
    bake_modifiers(t)
    if coll is not None:
        for c in t.users_collection:
            c.objects.unlink(t)
        coll.objects.link(t)
    obs.append(t)
    return obs


def compound_wall(coll, pts, h=0.95, t=0.35, gap=None):
    lat = laterite_mat()
    obs = []
    for i in range(len(pts) - 1):
        a, b = np.array(pts[i], float), np.array(pts[i + 1], float)
        d = b - a
        L = np.linalg.norm(d)
        mid = (a + b) / 2
        yaw = math.atan2(d[1], d[0])
        w = core.prim("cube", f"cwall{i}", loc=(mid[0], mid[1], h / 2), rot=(0, 0, yaw), scale=(L / 2 + t / 2, t / 2, h / 2), mat=lat, coll=coll)
        core.bevel(w, 0.02, 2)
        obs.append(w)
        cap = core.prim("cube", f"cwallcap{i}", loc=(mid[0], mid[1], h + 0.04), rot=(0, 0, yaw), scale=(L / 2 + t / 2 + 0.02, t / 2 + 0.03, 0.04), mat=laterite_mat("laterite_cap", (0.6, 0.3)), coll=coll)
        obs.append(cap)
    return obs


def milestone(coll, loc, yaw=0.0, number_png=None):
    """Indian railway kilometre stone: white body, laterite-red rounded cap, black '418'."""
    white = whitewash_mat()
    red = core.simple("milestone_cap", (0.32, 0.05, 0.03), rough=0.6)
    obs = []
    body = core.prim("cube", "ms_body", loc=(0, 0, 0.32), scale=(0.2, 0.1, 0.32), mat=white, coll=coll)
    core.bevel(body, 0.015, 2)
    cap = core.prim("cyl", "ms_cap", loc=(0, 0, 0.64), rot=(math.pi / 2, 0, 0), scale=(0.2, 0.2, 0.1), mat=red, coll=coll, vertices=32)
    core.bevel(cap, 0.01, 2)
    capcut = core.prim("cube", "ms_capcut", loc=(0, 0, 0.44), scale=(0.3, 0.3, 0.2), coll=coll)
    capcut.hide_render = True
    capcut.hide_viewport = True
    bm = cap.modifiers.new("half", "BOOLEAN")
    bm.object = capcut
    bm.operation = "DIFFERENCE"
    obs += [body, cap, capcut]
    png = number_png or os.path.join(core.ASSETS, "decals", "milestone_418.png")
    face = core.image_mat("milestone_face", png, rough=0.7, alpha=False)
    pl = core.prim("plane", "ms_face", loc=(0, -0.101, 0.36), rot=(math.pi / 2, 0, 0), scale=(0.19, 0.22, 1), mat=face, coll=coll)
    obs.append(pl)
    root = bpy.data.objects.new("milestone_root", None)
    core.link(root, coll)
    for o in obs:
        o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, yaw)
    return root


def leaf_litter(target, density=6.0, seed=3, name="leaf_litter"):
    """Dry fallen leaves (mango / coconut bits) scattered on a surface."""
    from .track import scatter_gn

    coll = bpy.data.collections.get("LITTER")
    if coll is None:
        coll = bpy.data.collections.new("LITTER")
        rng = np.random.default_rng(seed)
        cols = [(0.09, 0.045, 0.018), (0.13, 0.075, 0.03), (0.06, 0.04, 0.022), (0.08, 0.065, 0.025)]
        for i in range(6):
            m = core.simple(f"dry_leaf{i}", cols[i % 4], rough=0.8)
            L, W = rng.uniform(0.08, 0.18), rng.uniform(0.025, 0.05)
            V, F = [], []
            for q in range(5):
                u = q / 4
                w = W * math.sin(math.pi * u) + 0.002
                z = 0.01 * math.sin(math.pi * u) + rng.uniform(0, 0.004)
                V += [(L * (u - 0.5), -w, z + 0.006), (L * (u - 0.5), 0, z), (L * (u - 0.5), w, z + 0.006)]
            for q in range(4):
                a = 3 * q
                F += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
            ob = core.mesh_object(f"leaf{i}", V, F, m, coll)
        _ = ob
    return scatter_gn(target, coll, density, scale=(0.8, 1.3), seed=seed, name=name, align_normal=True)


def brass_pot(coll, loc, r=0.16):
    """Brass kalshi/handa (water pot), lathe profile."""
    m = core.simple("brass", (0.55, 0.36, 0.12), rough=0.32, metal=1.0)
    prof = [(0.0, 0.0), (0.55, 0.0), (0.85, 0.15), (1.0, 0.45), (0.9, 0.75), (0.55, 0.95), (0.42, 1.05), (0.5, 1.15), (0.46, 1.17), (0.38, 1.08), (0.0, 1.08)]
    V, F = [], []
    seg = 32
    for k in range(seg):
        a = 2 * math.pi * k / seg
        for (pr, pz) in prof:
            V.append((loc[0] + pr * r * math.cos(a), loc[1] + pr * r * math.sin(a), loc[2] + pz * r * 1.4))
    n = len(prof)
    for k in range(seg):
        k2 = (k + 1) % seg
        for j in range(n - 1):
            F.append((k * n + j, k2 * n + j, k2 * n + j + 1, k * n + j + 1))
    return core.mesh_object("brass_pot", V, F, m, coll, smooth=True)
