"""Maharashtra Express 418 — fictional Indian broad-gauge passenger train.

Locomotive: twin-cab Co-Co electric (Indian electric-loco proportions), coaches: 23.5 m
air-conditioned passenger coaches. Livery: deep maroon body, cream window band, saffron
pin-stripes, weathered grey roof. No official railway marks.

Local axes of every vehicle: +X forward, +Y left, +Z up, origin on rail-top at body centre.
"""
import math
import os

import bpy
import numpy as np

from . import core

RAIL_TOP = 0.184

MAROON = (0.135, 0.014, 0.016)
CREAM = (0.78, 0.66, 0.42)
SAFFRON = (0.86, 0.26, 0.02)
ROOF = (0.20, 0.20, 0.20)


# ----------------------------------------------------------------------------- materials
def livery_mat(name="livery", band=(2.10, 2.42), stripes=((2.46, 2.52), (1.42, 1.47)), roof_z=3.80, grime=0.5):
    m, n = core.new_mat(name)
    if n is None:
        return m
    b = core.bsdf_of(m)
    tc = n.add("ShaderNodeTexCoord")
    sep = n.add("ShaderNodeSeparateXYZ")
    n.link(tc.outputs["Object"], sep.inputs[0])

    def band_mask(z0, z1):
        g1 = n.add("ShaderNodeMath", operation="GREATER_THAN", in_Value=0.0)
        n.link(sep.outputs["Z"], g1.inputs[0])
        g1.inputs[1].default_value = z0
        g2 = n.add("ShaderNodeMath", operation="LESS_THAN")
        n.link(sep.outputs["Z"], g2.inputs[0])
        g2.inputs[1].default_value = z1
        mm = n.add("ShaderNodeMath", operation="MULTIPLY")
        n.link(g1.outputs[0], mm.inputs[0])
        n.link(g2.outputs[0], mm.inputs[1])
        return mm.outputs[0]

    col = n.add("ShaderNodeMix", data_type="RGBA")
    col.inputs["A"].default_value = (*MAROON, 1)
    col.inputs["B"].default_value = (*CREAM, 1)
    n.link(band_mask(*band), col.inputs["Factor"])
    last = col
    for z0, z1 in stripes:
        c2 = n.add("ShaderNodeMix", data_type="RGBA")
        n.link(last.outputs["Result"], c2.inputs["A"])
        c2.inputs["B"].default_value = (*SAFFRON, 1)
        n.link(band_mask(z0, z1), c2.inputs["Factor"])
        last = c2
    c3 = n.add("ShaderNodeMix", data_type="RGBA")
    n.link(last.outputs["Result"], c3.inputs["A"])
    c3.inputs["B"].default_value = (*ROOF, 1)
    n.link(band_mask(roof_z, 99.0), c3.inputs["Factor"])
    # grime: dirt low down + roof soot + fine noise
    noise = n.add("ShaderNodeTexNoise", in_Scale=2.5, in_Detail=10.0, in_Roughness=0.65)
    n.link(tc.outputs["Object"], noise.inputs["Vector"])
    streak_map = n.add("ShaderNodeMapping", in_Scale=(0.6, 0.6, 9.0))
    n.link(tc.outputs["Object"], streak_map.inputs["Vector"])
    streak = n.add("ShaderNodeTexNoise", in_Scale=3.0, in_Detail=6.0)
    n.link(streak_map.outputs[0], streak.inputs["Vector"])
    low = n.add("ShaderNodeMapRange", in_From_Min=1.2, in_From_Max=2.3, in_To_Min=1.0, in_To_Max=0.0)
    n.link(sep.outputs["Z"], low.inputs["Value"])
    top = n.add("ShaderNodeMapRange", in_From_Min=3.6, in_From_Max=4.1, in_To_Min=0.0, in_To_Max=0.8)
    n.link(sep.outputs["Z"], top.inputs["Value"])
    amt = n.add("ShaderNodeMath", operation="ADD")
    n.link(low.outputs[0], amt.inputs[0])
    n.link(top.outputs[0], amt.inputs[1])
    amt2 = n.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    n.link(streak.outputs["Fac"], amt2.inputs[0])
    amt2.inputs[1].default_value = 0.5
    n.link(amt.outputs[0], amt2.inputs[2])
    amt3 = n.add("ShaderNodeMath", operation="MULTIPLY")
    n.link(amt2.outputs[0], amt3.inputs[0])
    n.link(noise.outputs["Fac"], amt3.inputs[1])
    ramp = n.add("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.18
    ramp.color_ramp.elements[1].position = 0.18 + 0.7 * (1.05 - grime)
    n.link(amt3.outputs[0], ramp.inputs["Fac"])
    dirt = n.add("ShaderNodeMix", data_type="RGBA")
    n.link(c3.outputs["Result"], dirt.inputs["A"])
    dirt.inputs["B"].default_value = (0.055, 0.04, 0.03, 1)
    fac = n.add("ShaderNodeMath", operation="MULTIPLY", in_Value=0.85)
    n.link(ramp.outputs["Color"], fac.inputs[0])
    fac.inputs[1].default_value = 0.85
    n.link(fac.outputs[0], dirt.inputs["Factor"])
    n.link(dirt.outputs["Result"], b.inputs["Base Color"])
    rr = n.add("ShaderNodeMapRange", in_To_Min=0.28, in_To_Max=0.75)
    n.link(ramp.outputs["Color"], rr.inputs["Value"])
    n.link(rr.outputs[0], b.inputs["Roughness"])
    # roof: matt weathered, no clear coat
    roofm = band_mask(roof_z, 99.0)
    coat = n.add("ShaderNodeMapRange", in_From_Min=0.0, in_From_Max=1.0, in_To_Min=0.35, in_To_Max=0.0)
    n.link(roofm, coat.inputs["Value"])
    n.link(coat.outputs[0], b.inputs["Coat Weight"])
    rmax = n.add("ShaderNodeMath", operation="MAXIMUM")
    n.link(rr.outputs[0], rmax.inputs[0])
    rf = n.add("ShaderNodeMath", operation="MULTIPLY")
    n.link(roofm, rf.inputs[0])
    rf.inputs[1].default_value = 0.85
    n.link(rf.outputs[0], rmax.inputs[1])
    n.link(rmax.outputs[0], b.inputs["Roughness"])
    b.inputs["Coat Roughness"].default_value = 0.25
    # subtle orange-peel / dents
    bn = n.add("ShaderNodeTexNoise", in_Scale=60.0, in_Detail=4.0)
    n.link(tc.outputs["Object"], bn.inputs["Vector"])
    bump = n.add("ShaderNodeBump", in_Strength=0.04)
    n.link(bn.outputs["Fac"], bump.inputs["Height"])
    n.link(bump.outputs[0], b.inputs["Normal"])
    return m


def mats():
    M = {}
    M["livery"] = livery_mat("loco_livery", band=(2.10, 2.42), stripes=((2.46, 2.52), (1.42, 1.47)), roof_z=3.80)
    M["coach"] = livery_mat("coach_livery", band=(1.95, 2.95), stripes=((3.00, 3.05), (1.86, 1.91)), roof_z=3.62, grime=0.45)
    m, n = core.new_mat("glass_dark")
    if n:
        b = core.bsdf_of(m)
        b.inputs["Base Color"].default_value = (0.01, 0.012, 0.014, 1)
        b.inputs["Roughness"].default_value = 0.04
        b.inputs["Specular IOR Level"].default_value = 0.9
        b.inputs["Coat Weight"].default_value = 1.0
        noise = n.add("ShaderNodeTexNoise", in_Scale=8.0, in_Detail=6.0)
        rr = n.add("ShaderNodeMapRange", in_To_Min=0.02, in_To_Max=0.25)
        n.link(noise.outputs["Fac"], rr.inputs["Value"])
        n.link(rr.outputs[0], b.inputs["Roughness"])
    M["glass"] = m
    M["rubber"] = core.simple("rubber_black", (0.012, 0.012, 0.012), rough=0.7)
    m, n = core.new_mat("under_grey")
    if n:
        b = core.bsdf_of(m)
        core.grime_layer(n, b, (0.06, 0.06, 0.062), (0.06, 0.045, 0.035), scale=4, amount=0.4, zmin=0.0, zmax=1.4, rough=(0.5, 0.9))
        b.inputs["Metallic"].default_value = 0.3
    M["under"] = m
    m, n = core.new_mat("bogie_steel")
    if n:
        b = core.bsdf_of(m)
        core.grime_layer(n, b, (0.045, 0.045, 0.048), (0.07, 0.05, 0.035), scale=6, amount=0.4, zmin=0.0, zmax=1.2, rough=(0.45, 0.9))
        b.inputs["Metallic"].default_value = 0.6
    M["bogie"] = m
    m, n = core.new_mat("wheel_steel")
    if n:
        b = core.bsdf_of(m)
        geo = n.add("ShaderNodeNewGeometry")
        tc = n.add("ShaderNodeTexCoord")
        sep = n.add("ShaderNodeSeparateXYZ")
        n.link(tc.outputs["Object"], sep.inputs[0])
        # tread (outer rim) is bright steel, disc is rusty
        ln = n.add("ShaderNodeVectorMath", operation="LENGTH")
        comb = n.add("ShaderNodeCombineXYZ")
        n.link(sep.outputs["X"], comb.inputs["X"])
        n.link(sep.outputs["Z"], comb.inputs["Z"])
        n.link(comb.outputs[0], ln.inputs[0])
        rim = n.add("ShaderNodeMapRange", in_From_Min=0.93, in_From_Max=0.97)
        n.link(ln.outputs["Value"], rim.inputs["Value"])
        col = n.add("ShaderNodeMix", data_type="RGBA")
        col.inputs["A"].default_value = (0.09, 0.05, 0.03, 1)
        col.inputs["B"].default_value = (0.55, 0.55, 0.56, 1)
        n.link(rim.outputs[0], col.inputs["Factor"])
        n.link(col.outputs["Result"], b.inputs["Base Color"])
        n.link(rim.outputs[0], b.inputs["Metallic"])
        rr = n.add("ShaderNodeMapRange", in_To_Min=0.8, in_To_Max=0.25)
        n.link(rim.outputs[0], rr.inputs["Value"])
        n.link(rr.outputs[0], b.inputs["Roughness"])
        _ = geo
    M["wheel"] = m
    M["chrome"] = core.simple("chrome", (0.8, 0.8, 0.8), rough=0.12, metal=1.0)
    M["yellow"] = core.simple("handrail_yellow", (0.75, 0.48, 0.02), rough=0.4)
    M["roofgear"] = core.simple("roof_gear", (0.28, 0.28, 0.27), rough=0.5, metal=0.4)
    M["insulator"] = core.simple("roof_insulator", (0.42, 0.20, 0.08), rough=0.12, coat=0.7)
    M["lens_off"] = core.simple("lens_off", (0.7, 0.7, 0.72), rough=0.05, spec=1.0)
    M["head_on"] = core.emission("headlight_on", (1.0, 0.92, 0.78), 60.0)
    M["marker_on"] = core.emission("marker_on", (1.0, 0.95, 0.85), 25.0)
    M["tail_red"] = core.emission("tail_red", (1.0, 0.02, 0.01), 18.0)
    M["louver"] = louver_mat()
    M["cabin_dark"] = core.simple("cabin_interior", (0.03, 0.03, 0.035), rough=0.8)
    M["bellows"] = core.simple("bellows", (0.02, 0.02, 0.02), rough=0.85)
    return M


def louver_mat():
    m, n = core.new_mat("louver_grille")
    if n is None:
        return m
    b = core.bsdf_of(m)
    tc = n.add("ShaderNodeTexCoord")
    w = n.add("ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", in_Scale=14.0, in_Distortion=0.0)
    n.link(tc.outputs["Object"], w.inputs["Vector"])
    ramp = n.add("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.012, 0.010, 0.010, 1)
    ramp.color_ramp.elements[1].color = (*[c * 0.8 for c in MAROON], 1)
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[1].position = 0.6
    n.link(w.outputs["Fac"], ramp.inputs["Fac"])
    n.link(ramp.outputs["Color"], b.inputs["Base Color"])
    bump = n.add("ShaderNodeBump", in_Strength=0.6)
    n.link(w.outputs["Fac"], bump.inputs["Height"])
    n.link(bump.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.6
    return m


# ----------------------------------------------------------------------------- cage
def box_cage(xs, ys, zs):
    """Surface quads of a lattice box (shared verts)."""
    nx, ny, nz = len(xs), len(ys), len(zs)
    idx = {}
    verts = []

    def v(i, j, k):
        key = (i, j, k)
        if key not in idx:
            idx[key] = len(verts)
            verts.append((xs[i], ys[j], zs[k]))
        return idx[key]

    faces = []
    for j in range(ny - 1):
        for k in range(nz - 1):
            faces.append((v(0, j, k), v(0, j, k + 1), v(0, j + 1, k + 1), v(0, j + 1, k)))
            faces.append((v(nx - 1, j, k), v(nx - 1, j + 1, k), v(nx - 1, j + 1, k + 1), v(nx - 1, j, k + 1)))
    for i in range(nx - 1):
        for k in range(nz - 1):
            faces.append((v(i, 0, k), v(i + 1, 0, k), v(i + 1, 0, k + 1), v(i, 0, k + 1)))
            faces.append((v(i, ny - 1, k), v(i, ny - 1, k + 1), v(i + 1, ny - 1, k + 1), v(i + 1, ny - 1, k)))
    for i in range(nx - 1):
        for j in range(ny - 1):
            faces.append((v(i, j, 0), v(i, j + 1, 0), v(i + 1, j + 1, 0), v(i + 1, j, 0)))
            faces.append((v(i, j, nz - 1), v(i + 1, j, nz - 1), v(i + 1, j + 1, nz - 1), v(i, j + 1, nz - 1)))
    return np.array(verts, float), faces


def loco_front_x(z, half_len=9.8):
    """x of the cab front surface at height z (before corner rounding)."""
    if z <= 2.35:
        return half_len
    if z <= 3.55:
        return half_len - (z - 2.35) * 0.27
    return half_len - 1.2 * 0.27 - (z - 3.55) * 0.75


def loco_body(M, coll):
    HL, HW = 9.8, 1.575
    xs = [-HL, -HL + 0.06, -HL + 0.25, -8.6, -4.0, 0.0, 4.0, 8.6, HL - 0.25, HL - 0.06, HL]
    ys = [-HW, -HW + 0.05, -1.25, 0.0, 1.25, HW - 0.05, HW]
    zs = [1.30, 1.35, 2.35, 3.0, 3.55, 3.80, 3.97, 4.04]
    V, F = box_cage(xs, ys, zs)
    for i, (x, y, z) in enumerate(V):
        ax = abs(x)
        # roof shoulder
        if z > 3.7:
            yy = abs(y)
            if yy > 1.2:
                V[i, 1] = math.copysign(min(yy, 1.575 - (z - 3.7) * 0.55), y)
        # cab rake + rounded vertical corners
        if ax > 8.5:
            w = (ax - 8.5) / (HL - 8.5)
            fx = loco_front_x(z, HL)
            corner = 0.10 * (abs(y) / HW) ** 4
            target = min(ax, fx - corner)
            nx_ = ax - (HL - target) * w if ax > target else ax
            nx_ = min(nx_, target) if ax > fx - 0.3 else nx_
            V[i, 0] = math.copysign(nx_, x)
    ob = core.mesh_object("loco_body", V, F, M["livery"], coll)
    sub = ob.modifiers.new("sub", "SUBSURF")
    sub.levels = 2
    sub.render_levels = 3
    ob.data.shade_smooth()
    return ob


def plane_at(name, center, size, rot, mat, coll, parent=None):
    ob = core.prim("plane", name, loc=center, rot=rot, scale=(size[0] / 2, size[1] / 2, 1), mat=mat, coll=coll)
    if parent:
        ob.parent = parent
    return ob


def cab_end(M, coll, root, sgn, HL=9.8, lit=True):
    """Windscreens, lights, buffer beam, coupler, pilot, handrails for one end (sgn=+1 front)."""
    obs = []
    rake = math.atan(0.27)
    # windscreens on raked face
    for y0 in (0.66, -0.66):
        zc = 2.95
        xc = loco_front_x(zc, HL) + 0.012
        rot = (0, -(math.pi / 2 - rake) * sgn, 0) if sgn > 0 else (0, (math.pi / 2 - rake), 0)
        # plane normal default +Z; rotate about Y so normal points +X (front) tilted up
        rot = (0, sgn * (math.pi / 2 - rake), 0)
        fr = core.prim("cube", f"wsframe{sgn}{y0}", loc=(sgn * (xc - 0.005), y0, zc), rot=rot, scale=(0.47, 0.60, 0.012), mat=M["rubber"], coll=coll)
        gl = core.prim("cube", f"wsglass{sgn}{y0}", loc=(sgn * (xc + 0.004), y0, zc), rot=rot, scale=(0.42, 0.55, 0.008), mat=M["glass"], coll=coll)
        core.bevel(fr, 0.03, 3, 30)
        core.bevel(gl, 0.03, 3, 30)
        # wiper
        wp = core.prim("cyl", f"wiper{sgn}{y0}", loc=(sgn * (xc + 0.02), y0 + 0.2, 2.75), rot=(math.radians(55), 0, 0), scale=(0.008, 0.008, 0.38), mat=M["rubber"], coll=coll, vertices=6)
        obs += [fr, gl, wp]
    # roof headlight pod (twin)
    zx = 3.72
    xh = loco_front_x(zx, HL)
    pod = core.prim("cube", f"pod{sgn}", loc=(sgn * (xh + 0.05), 0, zx), scale=(0.16, 0.42, 0.14), mat=M["livery"], coll=coll)
    core.bevel(pod, 0.04, 3, 30)
    obs.append(pod)
    for yy in (0.2, -0.2):
        rim = core.prim("cyl", f"hrim{sgn}{yy}", loc=(sgn * (xh + 0.2), yy, zx), rot=(0, math.pi / 2, 0), scale=(0.105, 0.105, 0.03), mat=M["chrome"], coll=coll, vertices=32)
        lens = core.prim("cyl", f"hlens{sgn}{yy}", loc=(sgn * (xh + 0.225), yy, zx), rot=(0, math.pi / 2, 0), scale=(0.088, 0.088, 0.01), mat=M["head_on"] if lit else M["lens_off"], coll=coll, vertices=32)
        obs += [rim, lens]
    # lower marker/flasher lights + tail reds
    for yy in (1.08, -1.08):
        rim = core.prim("cyl", f"mrim{sgn}{yy}", loc=(sgn * (HL + 0.015), yy, 1.95), rot=(0, math.pi / 2, 0), scale=(0.09, 0.09, 0.03), mat=M["chrome"], coll=coll, vertices=24)
        lens = core.prim("cyl", f"mlens{sgn}{yy}", loc=(sgn * (HL + 0.035), yy, 1.95), rot=(0, math.pi / 2, 0), scale=(0.072, 0.072, 0.01), mat=M["marker_on"] if lit else M["tail_red"], coll=coll, vertices=24)
        obs += [rim, lens]
    # sun visor over windscreens + roof horns + rain gutter
    zv = 3.42
    vis = core.prim("cube", f"visor{sgn}", loc=(sgn * (loco_front_x(zv, HL) + 0.08), 0, zv), rot=(0, sgn * math.radians(-12), 0), scale=(0.11, 1.38, 0.018), mat=M["livery"], coll=coll)
    core.bevel(vis, 0.01, 2)
    pil = core.prim("cube", f"pillar{sgn}", loc=(sgn * (loco_front_x(2.95, HL) + 0.01), 0, 2.95), rot=(0, sgn * (math.pi / 2 - rake), 0), scale=(0.56, 0.055, 0.02), mat=M["livery"], coll=coll)
    obs += [vis, pil]
    for yy in (0.55, -0.55):
        hx = sgn * (HL - 1.0)
        bell = core.prim("cone", f"horn{sgn}{yy}", loc=(hx + sgn * 0.12, yy, 4.13), rot=(0, sgn * math.pi / 2, 0), mat=M["chrome"], coll=coll, vertices=20, radius1=0.075, radius2=0.025, depth=0.32)
        tube = core.prim("cyl", f"horntube{sgn}{yy}", loc=(hx - sgn * 0.12, yy, 4.13), rot=(0, math.pi / 2, 0), scale=(0.028, 0.028, 0.14), mat=M["chrome"], coll=coll, vertices=10)
        obs += [bell, tube]
    # buffer beam + pilot + coupler
    beam = core.prim("cube", f"beam{sgn}", loc=(sgn * (HL - 0.05), 0, 1.12), scale=(0.18, 1.52, 0.2), mat=M["under"], coll=coll)
    core.bevel(beam, 0.02, 2)
    # pilot plough: wedge
    pv = [(0, -1.45, 0.98), (0, 1.45, 0.98), (0.0, 1.35, 0.32), (0.0, -1.35, 0.32), (-0.45, -1.45, 0.98), (-0.45, 1.45, 0.98), (-0.45, 1.35, 0.28), (-0.45, -1.35, 0.28)]
    pv = [(sgn * (HL + 0.05 + x * 1.0) + sgn * 0.0, y, z) for x, y, z in pv]
    # tilt pilot forward at bottom
    pv = [(px + (sgn * 0.18 if z < 0.5 else 0), py, z) for px, py, z in pv]
    pilot = core.mesh_object(f"pilot{sgn}", pv, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4), (1, 5, 6, 2), (0, 4, 5, 1), (3, 2, 6, 7)], M["under"], coll)
    core.bevel(pilot, 0.02, 2)
    # yellow/black hazard is NOT used (keep livery clean); coupler
    cp = core.prim("cube", f"coupler{sgn}", loc=(sgn * (HL + 0.32), 0, 1.06), scale=(0.25, 0.14, 0.12), mat=M["bogie"], coll=coll)
    ck = core.prim("cube", f"couplerhead{sgn}", loc=(sgn * (HL + 0.55), 0, 1.06), scale=(0.08, 0.22, 0.16), mat=M["bogie"], coll=coll)
    core.bevel(cp, 0.02, 2)
    core.bevel(ck, 0.02, 2)
    obs += [beam, pilot, cp, ck]
    for yy in (0.45, -0.45, 0.62, -0.62):  # air hoses
        h = core.prim("cyl", f"hose{sgn}{yy}", loc=(sgn * (HL + 0.12), yy, 0.88), rot=(0, math.radians(20 * sgn), 0), scale=(0.025, 0.025, 0.25), mat=M["rubber"], coll=coll, vertices=8)
        obs.append(h)
    # front handrails (chrome) beside windscreens
    for yy in (1.42, -1.42):
        hr = core.prim("cyl", f"fhr{sgn}{yy}", loc=(sgn * (HL + 0.06), yy, 2.0), scale=(0.016, 0.016, 0.45), mat=M["chrome"], coll=coll, vertices=8)
        obs.append(hr)
    # cab side windows + doors
    for side in (1, -1):
        xw = sgn * (HL - 0.65)
        win = core.prim("cube", f"cabwin{sgn}{side}", loc=(xw, side * 1.578, 2.95), scale=(0.33, 0.01, 0.30), mat=M["glass"], coll=coll)
        wfr = core.prim("cube", f"cabwinfr{sgn}{side}", loc=(xw, side * 1.574, 2.95), scale=(0.37, 0.01, 0.34), mat=M["rubber"], coll=coll)
        core.bevel(win, 0.03, 2)
        core.bevel(wfr, 0.03, 2)
        xd = sgn * (HL - 1.45)
        door = core.prim("cube", f"cabdoor{sgn}{side}", loc=(xd, side * 1.577, 2.25), scale=(0.36, 0.006, 0.82), mat=M["livery"], coll=coll)
        dfr = core.prim("cube", f"cabdoorfr{sgn}{side}", loc=(xd, side * 1.574, 2.25), scale=(0.385, 0.006, 0.845), mat=M["rubber"], coll=coll)
        dwin = core.prim("cube", f"cabdoorwin{sgn}{side}", loc=(xd, side * 1.583, 2.72), scale=(0.2, 0.006, 0.22), mat=M["glass"], coll=coll)
        obs += [win, wfr, door, dfr, dwin]
        for dx in (-0.45, 0.45):
            gr = core.prim("cyl", f"grab{sgn}{side}{dx}", loc=(xd + dx, side * 1.62, 2.05), scale=(0.016, 0.016, 0.55), mat=M["yellow"], coll=coll, vertices=8)
            obs.append(gr)
        # steps
        for k, zz in enumerate((0.55, 0.92)):
            st = core.prim("cube", f"step{sgn}{side}{k}", loc=(xd, side * 1.50, zz), scale=(0.3, 0.12, 0.015), mat=M["bogie"], coll=coll)
            obs.append(st)
        hang = core.prim("cube", f"stephang{sgn}{side}", loc=(xd, side * 1.555, 0.95), scale=(0.31, 0.01, 0.42), mat=M["under"], coll=coll)
        obs.append(hang)
    for ob in obs:
        ob.parent = root
    return obs


def side_details(M, coll, root):
    obs = []
    # louvre / filter panels along machine room, both sides
    for side in (1, -1):
        for k, x in enumerate(np.arange(-6.6, 6.7, 1.2)):
            if abs(x) < 0.7:
                continue
            lv = core.prim("cube", f"louver{side}{k}", loc=(x, side * 1.578, 2.95), scale=(0.52, 0.006, 0.42), mat=M["louver"], coll=coll)
            fr = core.prim("cube", f"louverfr{side}{k}", loc=(x, side * 1.574, 2.95), scale=(0.55, 0.006, 0.45), mat=M["rubber"], coll=coll)
            obs += [lv, fr]
        # small machine-room windows
        for k, x in enumerate((-0.0,)):
            w = core.prim("cube", f"mrwin{side}{k}", loc=(x, side * 1.579, 3.05), scale=(0.45, 0.006, 0.22), mat=M["glass"], coll=coll)
            obs.append(w)
        # panel seams
        for k, x in enumerate((-7.6, -4.4, -1.2, 1.2, 4.4, 7.6)):
            obs.append(core.prim("cube", f"seam{side}{k}", loc=(x, side * 1.577, 2.55), scale=(0.006, 0.003, 1.2), mat=M["rubber"], coll=coll))
        # body side skirt / sole bar
        sb = core.prim("cube", f"solebar{side}", loc=(0, side * 1.5, 1.2), scale=(9.6, 0.08, 0.12), mat=M["under"], coll=coll)
        obs.append(sb)
    # underframe between bogies: transformer tank + reservoirs
    tank = core.prim("cube", "transformer", loc=(0, 0, 0.82), scale=(2.6, 1.15, 0.42), mat=M["under"], coll=coll)
    core.bevel(tank, 0.05, 2)
    obs.append(tank)
    for side in (1, -1):
        for x in (-1.6, 1.6):
            r = core.prim("cyl", f"res{side}{x}", loc=(x, side * 1.25, 0.95), rot=(0, math.pi / 2, 0), scale=(0.2, 0.2, 1.3), mat=M["under"], coll=coll, vertices=24)
            obs.append(r)
    # roof: pantographs, insulators, bus bar, equipment
    for x, raised in ((6.1, False), (-6.1, True)):
        obs += pantograph(M, coll, x, raised)
    bus = core.prim("cyl", "busbar", loc=(0, 0, 4.42), rot=(0, math.pi / 2, 0), scale=(0.025, 0.025, 6.2), mat=M["chrome"], coll=coll, vertices=8)
    obs.append(bus)
    for x in (-3.5, -1.5, 1.5, 3.5):
        ins = core.prim("cyl", f"roofins{x}", loc=(x, 0, 4.22), scale=(0.07, 0.07, 0.2), mat=M["insulator"], coll=coll, vertices=16)
        obs.append(ins)
    cb = core.prim("cube", "circuitbreaker", loc=(0, 0.6, 4.18), scale=(0.6, 0.3, 0.15), mat=M["roofgear"], coll=coll)
    core.bevel(cb, 0.03, 2)
    obs.append(cb)
    for ob in obs:
        ob.parent = root
    return obs


def pantograph(M, coll, x, raised):
    obs = []
    base = core.prim("cube", f"pantobase{x}", loc=(x, 0, 4.18), scale=(0.9, 0.7, 0.05), mat=M["roofgear"], coll=coll)
    obs.append(base)
    for dx in (-0.7, 0.7):
        for dy in (-0.55, 0.55):
            obs.append(core.prim("cyl", f"pins{x}{dx}{dy}", loc=(x + dx, dy, 4.12), scale=(0.06, 0.06, 0.12), mat=M["insulator"], coll=coll, vertices=12))
    h = 5.6 - 4.25 if raised else 0.18
    sgn = 1 if x > 0 else -1
    # single-arm: lower arm from hinge toward centre, upper arm back over
    hinge = np.array([x + sgn * 0.6, 0, 4.26])
    knee = np.array([x - sgn * (0.9 if raised else 1.25), 0, 4.26 + h * 0.55 + 0.1])
    head = np.array([x + sgn * 0.1, 0, 4.26 + h])
    for a, b2, r, nm in ((hinge, knee, 0.045, "low"), (knee, head, 0.03, "up")):
        mid = (a + b2) / 2
        d = b2 - a
        L = np.linalg.norm(d)
        ang = math.atan2(d[0], d[2])
        for dy in (-0.25, 0.25) if nm == "low" else (0.0,):
            obs.append(core.prim("cyl", f"arm{nm}{x}{dy}", loc=(mid[0], dy, mid[2]), rot=(0, ang, 0), scale=(r, r, L / 2), mat=M["roofgear"], coll=coll, vertices=10))
    pan = core.prim("cube", f"panhead{x}", loc=(head[0], 0, head[2] + 0.03), scale=(0.06, 0.95, 0.025), mat=M["chrome"], coll=coll)
    obs.append(pan)
    for dy in (-0.95, 0.95):
        obs.append(core.prim("cyl", f"panhorn{x}{dy}", loc=(head[0], dy * 1.03, head[2] - 0.02), rot=(math.radians(60) * (1 if dy > 0 else -1), 0, 0), scale=(0.015, 0.015, 0.12), mat=M["roofgear"], coll=coll, vertices=6))
    return obs


# ----------------------------------------------------------------------------- bogies
def make_wheelset(M, coll, name, r):
    """Axle with two wheels (flange inside). Returns empty that spins about local Y."""
    emp = bpy.data.objects.new(name, None)
    core.link(emp, coll)
    parts = []
    for side in (1, -1):
        w = core.prim("cyl", f"{name}_w{side}", loc=(0, side * 0.80, 0), rot=(math.pi / 2, 0, 0), scale=(r, r, 0.07), mat=M["wheel"], coll=coll, vertices=48)
        core.bevel(w, 0.01, 2)
        fl = core.prim("cyl", f"{name}_f{side}", loc=(0, side * 0.73, 0), rot=(math.pi / 2, 0, 0), scale=(r + 0.028, r + 0.028, 0.012), mat=M["wheel"], coll=coll, vertices=48)
        hub = core.prim("cyl", f"{name}_h{side}", loc=(0, side * 0.88, 0), rot=(math.pi / 2, 0, 0), scale=(0.12, 0.12, 0.05), mat=M["bogie"], coll=coll, vertices=16)
        # spoke-hint bolts so rotation reads
        for a in range(6):
            ang = a * math.pi / 3
            parts.append(core.prim("cyl", f"{name}_b{side}{a}", loc=(0.2 * math.cos(ang), side * 0.875, 0.2 * math.sin(ang)), rot=(math.pi / 2, 0, 0), scale=(0.022, 0.022, 0.02), mat=M["bogie"], coll=coll, vertices=8))
        parts += [w, fl, hub]
    ax = core.prim("cyl", f"{name}_axle", rot=(math.pi / 2, 0, 0), scale=(0.08, 0.08, 0.95), mat=M["bogie"], coll=coll, vertices=12)
    parts.append(ax)
    for p in parts:
        p.parent = emp
    return emp


def make_bogie(M, coll, name, axles, r, frame_len):
    emp = bpy.data.objects.new(name, None)
    core.link(emp, coll)
    parts = []
    for side in (1, -1):
        sf = core.prim("cube", f"{name}_frame{side}", loc=(0, side * 1.06, r + 0.12), scale=(frame_len / 2, 0.09, 0.2), mat=M["bogie"], coll=coll)
        core.bevel(sf, 0.03, 2)
        parts.append(sf)
        for ax in axles:
            box = core.prim("cube", f"{name}_abox{side}{ax}", loc=(ax, side * 1.05, r), scale=(0.2, 0.13, 0.17), mat=M["bogie"], coll=coll)
            core.bevel(box, 0.03, 2)
            spr = core.prim("cyl", f"{name}_spr{side}{ax}", loc=(ax, side * 1.05, r + 0.33), scale=(0.1, 0.1, 0.13), mat=M["yellow"] if False else M["bogie"], coll=coll, vertices=16)
            parts += [box, spr]
            # brake shoe hint
            bs = core.prim("cube", f"{name}_brk{side}{ax}", loc=(ax + r * 0.8, side * 0.8, r * 0.85), scale=(0.05, 0.08, 0.17), mat=M["bogie"], coll=coll)
            parts.append(bs)
    for xx in (-frame_len / 2 + 0.25, 0.0, frame_len / 2 - 0.25) if len(axles) == 3 else (-frame_len / 2 + 0.2, 0.0, frame_len / 2 - 0.2):
        tr = core.prim("cube", f"{name}_trans{xx}", loc=(xx, 0, r + 0.12), scale=(0.12, 1.0, 0.12), mat=M["bogie"], coll=coll)
        parts.append(tr)
    for p in parts:
        p.parent = emp
    wsets = []
    for k, ax in enumerate(axles):
        ws = make_wheelset(M, coll, f"{name}_ws{k}", r)
        ws.parent = emp
        ws.location = (ax, 0, r)
        wsets.append(ws)
    return emp, wsets


# ----------------------------------------------------------------------------- vehicles
class Vehicle:
    def __init__(self, root, bogies, wheelsets, bogie_offset, length, wheel_r):
        self.root, self.bogies, self.wheelsets = root, bogies, wheelsets
        self.bc = bogie_offset
        self.length = length
        self.r = wheel_r

    def place(self, path, s, flip=False, spin_dist=None):
        pf, _, _ = path.at(s + self.bc)
        pb, _, _ = path.at(s - self.bc)
        mid = (pf + pb) / 2
        d = pf - pb
        yaw = math.atan2(d[1], d[0])
        pitch = -math.atan2(d[2], math.hypot(d[0], d[1]))
        if flip:
            yaw += math.pi
            pitch = -pitch
        self.root.location = (mid[0], mid[1], mid[2] + RAIL_TOP)
        self.root.rotation_euler = (0, pitch, yaw)
        # bogies yaw relative to body
        for bg, off in zip(self.bogies, (self.bc, -self.bc)):
            o = off if not flip else -off
            _, t, _ = path.at(s + o)
            byaw = math.atan2(t[1], t[0]) + (math.pi if flip else 0)
            bg.rotation_euler = (0, 0, byaw - yaw)
        if spin_dist is not None:
            ang = spin_dist / self.r * (-1 if flip else 1)
            for ws in self.wheelsets:
                ws.rotation_euler = (0, ang, 0)

    def keyframe(self, frame):
        self.root.keyframe_insert("location", frame=frame)
        self.root.keyframe_insert("rotation_euler", frame=frame)
        for bg in self.bogies:
            bg.keyframe_insert("rotation_euler", frame=frame)
        for ws in self.wheelsets:
            ws.keyframe_insert("rotation_euler", frame=frame)


def build_loco(name="loco", M=None, lit_front=True, lit_rear=False):
    M = M or mats()
    coll = core.collection(name)
    root = bpy.data.objects.new(name + "_root", None)
    core.link(root, coll)
    body = loco_body(M, coll)
    body.parent = root
    cab_end(M, coll, root, +1, lit=lit_front)
    cab_end(M, coll, root, -1, lit=lit_rear)
    side_details(M, coll, root)
    number_plates(M, coll, root)
    bogies, wsets = [], []
    for k, bx in enumerate((5.55, -5.55)):
        bg, ws = make_bogie(M, coll, f"{name}_bogie{k}", (-2.0, 0.0, 2.0), 0.546, 5.4)
        bg.parent = root
        bg.location = (bx, 0, -RAIL_TOP + 0.0)
        bogies.append(bg)
        wsets += ws
    # bogies sit with wheels on rail: wheel centre z = r above rail top -> local z 0 = rail top
    for bg in bogies:
        bg.location.z = 0.0
    lights = add_headlights(root, coll, +1) if lit_front else []
    v = Vehicle(root, bogies, wsets, 5.55, 20.6, 0.546)
    v.lights = lights
    v.body = body
    return v


def number_plates(M, coll, root):
    path = os.path.join(core.ASSETS, "decals", "loco_number.png")
    if not os.path.exists(path):
        return
    mat = core.image_mat("loco_number", path, rough=0.4)
    obs = []
    for side in (1, -1):
        for sgn in (1, -1):
            p = plane_at(f"num{side}{sgn}", (sgn * 8.1, side * 1.583, 1.78), (1.1, 0.26), (math.pi / 2, 0, 0 if side > 0 else math.pi), mat, coll)
            obs.append(p)
    for sgn in (1, -1):
        p = plane_at(f"numfront{sgn}", (sgn * 9.815, 0, 1.62), (0.8, 0.19), (math.pi / 2, 0, sgn * math.pi / 2), mat, coll)
        obs.append(p)
    for o in obs:
        o.parent = root


def add_headlights(root, coll, sgn, power=2500.0):
    lights = []
    for yy in (0.2, -0.2):
        ld = bpy.data.lights.new(f"head{yy}", "SPOT")
        ld.energy = power
        ld.spot_size = math.radians(28)
        ld.spot_blend = 0.6
        ld.color = (1.0, 0.92, 0.8)
        ld.shadow_soft_size = 0.08
        ob = bpy.data.objects.new(f"headlamp{yy}", ld)
        core.link(ob, coll)
        ob.parent = root
        ob.location = (sgn * 9.6, yy, 3.72)
        ob.rotation_euler = (0, math.radians(-87) * sgn, 0 if sgn > 0 else math.pi)
        lights.append(ob)
    for yy in (1.08, -1.08):
        ld = bpy.data.lights.new(f"mark{yy}", "SPOT")
        ld.energy = 500
        ld.spot_size = math.radians(40)
        ld.spot_blend = 0.8
        ld.color = (1.0, 0.95, 0.85)
        ob = bpy.data.objects.new(f"markerlamp{yy}", ld)
        core.link(ob, coll)
        ob.parent = root
        ob.location = (sgn * 10.0, yy, 1.95)
        ob.rotation_euler = (0, math.radians(-84) * sgn, 0 if sgn > 0 else math.pi)
        lights.append(ob)
    return lights


def coach_body(M, coll, name):
    HL, HW = 11.75, 1.62
    xs = [-HL, -HL + 0.05, -HL + 0.2, -10.0, 0.0, 10.0, HL - 0.2, HL - 0.05, HL]
    ys = [-HW, -HW + 0.05, -1.2, 0.0, 1.2, HW - 0.05, HW]
    zs = [1.12, 1.17, 2.0, 3.0, 3.55, 3.80, 3.95, 4.03]
    V, F = box_cage(xs, ys, zs)
    for i, (x, y, z) in enumerate(V):
        if z > 3.4 and abs(y) > 1.1:
            V[i, 1] = math.copysign(min(abs(y), HW - (z - 3.4) ** 1.5 * 0.9), y)
    ob = core.mesh_object(name, V, F, M["coach"], coll)
    sub = ob.modifiers.new("sub", "SUBSURF")
    sub.levels = 2
    sub.render_levels = 2
    ob.data.shade_smooth()
    return ob


def build_coach(name, M=None, lit_windows=0.0, tail=False):
    M = M or mats()
    coll = core.collection(name)
    root = bpy.data.objects.new(name + "_root", None)
    core.link(root, coll)
    body = coach_body(M, coll, name + "_body")
    body.parent = root
    win_mat = M["glass"]
    if lit_windows > 0:
        win_mat = core.simple("coach_window_lit", (0.03, 0.025, 0.02), rough=0.08, emit=(1.0, 0.82, 0.55), emit_strength=lit_windows)
    obs = []
    for side in (1, -1):
        for k, x in enumerate(np.arange(-8.6, 8.7, 1.72)):
            w = core.prim("cube", f"{name}_win{side}{k}", loc=(x, side * 1.623, 2.48), scale=(0.62, 0.006, 0.36), mat=win_mat, coll=coll)
            fr = core.prim("cube", f"{name}_winfr{side}{k}", loc=(x, side * 1.619, 2.48), scale=(0.66, 0.006, 0.40), mat=M["rubber"], coll=coll)
            core.bevel(w, 0.04, 2)
            core.bevel(fr, 0.04, 2)
            obs += [w, fr]
        for dx in (-10.6, 10.6):
            d = core.prim("cube", f"{name}_door{side}{dx}", loc=(dx, side * 1.622, 2.15), scale=(0.42, 0.006, 0.95), mat=M["coach"], coll=coll)
            dfr = core.prim("cube", f"{name}_doorfr{side}{dx}", loc=(dx, side * 1.619, 2.15), scale=(0.45, 0.006, 0.98), mat=M["rubber"], coll=coll)
            dw = core.prim("cube", f"{name}_doorwin{side}{dx}", loc=(dx, side * 1.627, 2.6), scale=(0.2, 0.006, 0.25), mat=win_mat, coll=coll)
            st = core.prim("cube", f"{name}_step{side}{dx}", loc=(dx, side * 1.55, 0.9), scale=(0.4, 0.1, 0.015), mat=M["bogie"], coll=coll)
            obs += [d, dfr, dw, st]
        sb = core.prim("cube", f"{name}_sole{side}", loc=(0, side * 1.52, 1.05), scale=(11.5, 0.07, 0.1), mat=M["under"], coll=coll)
        obs.append(sb)
    # nameboard decal
    nb = os.path.join(core.ASSETS, "decals", "coach_nameboard.png")
    if os.path.exists(nb):
        nm = core.image_mat("coach_nameboard", nb, rough=0.45)
        for side in (1, -1):
            obs.append(plane_at(f"{name}_nb{side}", (0, side * 1.627, 3.22), (3.4, 0.30), (math.pi / 2, 0, 0 if side > 0 else math.pi), nm, coll))
    # underframe boxes
    for x in (-3.5, 0.5, 4.0):
        bx = core.prim("cube", f"{name}_ufbox{x}", loc=(x, 0.4, 0.85), scale=(1.0, 0.6, 0.25), mat=M["under"], coll=coll)
        obs.append(bx)
    # gangway bellows both ends
    for sgn in (1, -1):
        g = core.prim("cube", f"{name}_gang{sgn}", loc=(sgn * (HL_COACH + 0.12), 0, 2.45), scale=(0.15, 0.62, 1.05), mat=M["bellows"], coll=coll)
        core.bevel(g, 0.05, 2)
        obs.append(g)
        cp = core.prim("cube", f"{name}_cpl{sgn}", loc=(sgn * (HL_COACH + 0.2), 0, 0.95), scale=(0.22, 0.14, 0.12), mat=M["bogie"], coll=coll)
        obs.append(cp)
    if tail:
        for yy in (1.2, -1.2):
            obs.append(core.prim("cyl", f"{name}_tail{yy}", loc=(-(HL_COACH + 0.01), yy, 1.6), rot=(0, math.pi / 2, 0), scale=(0.07, 0.07, 0.02), mat=M["tail_red"], coll=coll, vertices=16))
    for o in obs:
        o.parent = root
    bogies, wsets = [], []
    for k, bx in enumerate((7.4, -7.4)):
        bg, ws = make_bogie(M, coll, f"{name}_bogie{k}", (-1.28, 1.28), 0.4575, 3.4)
        bg.parent = root
        bg.location = (bx, 0, 0)
        bogies.append(bg)
        wsets += ws
    v = Vehicle(root, bogies, wsets, 7.4, 24.0, 0.4575)
    v.body = body
    return v


HL_COACH = 11.75


class Train:
    def __init__(self, n_coaches=12, lit_windows=0.0, M=None):
        M = M or mats()
        self.loco = build_loco("loco", M)
        self.vehicles = [self.loco]
        for i in range(n_coaches):
            self.vehicles.append(build_coach(f"coach{i:02d}", M, lit_windows=lit_windows, tail=(i == n_coaches - 1)))
        self.offsets = []
        s = 0.0
        for k, v in enumerate(self.vehicles):
            if k == 0:
                self.offsets.append(0.0)
                s = -v.length / 2
            else:
                s -= v.length / 2
                self.offsets.append(s)
                s -= v.length / 2
        self.offsets[0] = 0.0
        # loco half length + first coach half length handled above

    def place(self, path, s_head):
        for v, off in zip(self.vehicles, self.offsets):
            v.place(path, s_head + off, spin_dist=s_head)

    def animate(self, path, s_of_frame, f0, f1):
        for f in range(f0, f1 + 1):
            s = s_of_frame(f)
            self.place(path, s)
            for v in self.vehicles:
                v.keyframe(f)
        for v in self.vehicles:
            for ob in [v.root] + v.bogies + v.wheelsets:
                if ob.animation_data and ob.animation_data.action:
                    set_linear(ob.animation_data.action)


def set_linear(action):
    try:
        curves = action.fcurves
    except AttributeError:
        curves = []
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    curves.extend(bag.fcurves)
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
