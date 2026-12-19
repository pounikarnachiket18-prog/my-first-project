"""Sahyadri / Konkan environment: heightfield terrain carved for the track, slope-based
monsoon materials, procedural trees and grass, laterite tunnel portal."""
import math

import bpy
import numpy as np

from . import core
from .track import scatter_gn


# ----------------------------------------------------------------------------- noise
def _hash_grid(seed, n=512):
    rng = np.random.default_rng(seed)
    return rng.random((n, n))


def value_noise(x, y, freq, seed=0):
    g = _hash_grid(seed)
    n = g.shape[0]
    xf, yf = x * freq, y * freq
    xi, yi = np.floor(xf).astype(int), np.floor(yf).astype(int)
    tx, ty = xf - xi, yf - yi
    tx = tx * tx * (3 - 2 * tx)
    ty = ty * ty * (3 - 2 * ty)
    a = g[xi % n, yi % n]
    b = g[(xi + 1) % n, yi % n]
    c = g[xi % n, (yi + 1) % n]
    d = g[(xi + 1) % n, (yi + 1) % n]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


def fbm(x, y, freq, octaves=6, seed=0, ridged=False):
    tot, amp, norm = 0.0, 1.0, 0.0
    for o in range(octaves):
        v = value_noise(x, y, freq * (2 ** o), seed + o * 17)
        if ridged:
            v = 1 - abs(v * 2 - 1)
            v = v * v
        tot = tot + v * amp
        norm += amp
        amp *= 0.5
    return tot / norm


# ----------------------------------------------------------------------------- materials
def ground_mat(name="sahyadri_ground", wet=0.5):
    m, n = core.new_mat(name)
    if n is None:
        return m
    b = core.bsdf_of(m)
    geo = n.add("ShaderNodeNewGeometry")
    sepn = n.add("ShaderNodeSeparateXYZ")
    n.link(geo.outputs["Normal"], sepn.inputs[0])
    tc = n.add("ShaderNodeTexCoord")
    # slope mask: steep -> laterite rock / red soil
    slope = n.add("ShaderNodeMapRange", in_From_Min=0.62, in_From_Max=0.82, in_To_Min=1.0, in_To_Max=0.0)
    n.link(sepn.outputs["Z"], slope.inputs["Value"])
    big = n.add("ShaderNodeTexNoise", in_Scale=0.02, in_Detail=6.0)
    n.link(tc.outputs["Object"], big.inputs["Vector"])
    mid = n.add("ShaderNodeTexNoise", in_Scale=0.35, in_Detail=8.0, in_Roughness=0.6)
    n.link(tc.outputs["Object"], mid.inputs["Vector"])
    fine = n.add("ShaderNodeTexNoise", in_Scale=6.0, in_Detail=6.0)
    n.link(tc.outputs["Object"], fine.inputs["Vector"])
    grass = n.add("ShaderNodeValToRGB")
    grass.color_ramp.elements[0].color = (0.008, 0.040, 0.005, 1)
    grass.color_ramp.elements[1].color = (0.030, 0.095, 0.010, 1)
    e = grass.color_ramp.elements.new(0.75)
    e.color = (0.055, 0.105, 0.015, 1)
    n.link(mid.outputs["Fac"], grass.inputs["Fac"])
    soil = n.add("ShaderNodeValToRGB")
    soil.color_ramp.elements[0].color = (0.10, 0.030, 0.012, 1)
    soil.color_ramp.elements[1].color = (0.24, 0.075, 0.028, 1)
    n.link(fine.outputs["Fac"], soil.inputs["Fac"])
    # basalt / laterite strata: horizontal bands distorted by noise, cracks from voronoi
    strata = n.add("ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", in_Scale=0.6, in_Distortion=6.0, in_Detail=6.0)
    n.link(tc.outputs["Object"], strata.inputs["Vector"])
    cracks = n.add("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", in_Scale=0.4, in_Randomness=1.0)
    n.link(tc.outputs["Object"], cracks.inputs["Vector"])
    rock = n.add("ShaderNodeValToRGB")
    rock.color_ramp.elements[0].color = (0.030, 0.026, 0.024, 1)
    rock.color_ramp.elements[1].color = (0.11, 0.07, 0.05, 1)
    e2 = rock.color_ramp.elements.new(0.55)
    e2.color = (0.16, 0.06, 0.03, 1)
    n.link(strata.outputs["Fac"], rock.inputs["Fac"])
    crk = n.add("ShaderNodeMapRange", in_From_Min=0.0, in_From_Max=0.018, in_To_Min=0.35, in_To_Max=1.0)
    n.link(cracks.outputs["Distance"], crk.inputs["Value"])
    rockc = n.add("ShaderNodeMix", data_type="RGBA")
    n.link(crk.outputs[0], rockc.inputs["Factor"])
    rockc.inputs["A"].default_value = (0.01, 0.012, 0.006, 1)
    n.link(rock.outputs["Color"], rockc.inputs["B"])
    # moss in the cracks / on ledges (monsoon)
    mossm = n.add("ShaderNodeMapRange", in_From_Min=0.45, in_From_Max=0.62)
    n.link(mid.outputs["Fac"], mossm.inputs["Value"])
    rockm = n.add("ShaderNodeMix", data_type="RGBA")
    n.link(mossm.outputs[0], rockm.inputs["Factor"])
    n.link(rockc.outputs["Result"], rockm.inputs["A"])
    rockm.inputs["B"].default_value = (0.025, 0.05, 0.012, 1)
    soil_rock = n.add("ShaderNodeMix", data_type="RGBA")
    soilf = n.add("ShaderNodeMapRange", in_From_Min=0.55, in_From_Max=0.65)
    n.link(big.outputs["Fac"], soilf.inputs["Value"])
    n.link(soilf.outputs[0], soil_rock.inputs["Factor"])
    n.link(rockm.outputs["Result"], soil_rock.inputs["A"])
    n.link(soil.outputs["Color"], soil_rock.inputs["B"])
    patch = n.add("ShaderNodeMapRange", in_From_Min=0.48, in_From_Max=0.56)
    n.link(big.outputs["Fac"], patch.inputs["Value"])
    mx = n.add("ShaderNodeMath", operation="MAXIMUM")
    n.link(slope.outputs[0], mx.inputs[0])
    pm = n.add("ShaderNodeMath", operation="MULTIPLY", in_Value=0.0)
    n.link(patch.outputs[0], pm.inputs[0])
    pm.inputs[1].default_value = 0.25
    n.link(pm.outputs[0], mx.inputs[1])
    col = n.add("ShaderNodeMix", data_type="RGBA")
    n.link(mx.outputs[0], col.inputs["Factor"])
    n.link(grass.outputs["Color"], col.inputs["A"])
    n.link(soil_rock.outputs["Result"], col.inputs["B"])
    # distant slopes read as forest canopy (camera distance > ~120 m)
    cam = n.add("ShaderNodeCameraData")
    far = n.add("ShaderNodeMapRange", in_From_Min=90.0, in_From_Max=220.0)
    n.link(cam.outputs["View Distance"], far.inputs["Value"])
    canopy = n.add("ShaderNodeTexVoronoi", in_Scale=0.12)
    n.link(tc.outputs["Object"], canopy.inputs["Vector"])
    cr = n.add("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.006, 0.020, 0.004, 1)
    cr.color_ramp.elements[1].color = (0.040, 0.080, 0.014, 1)
    n.link(canopy.outputs["Distance"], cr.inputs["Fac"])
    notsteep = n.add("ShaderNodeMath", operation="SUBTRACT", in_Value=1.0)
    n.link(slope.outputs[0], notsteep.inputs[1])
    ff = n.add("ShaderNodeMath", operation="MULTIPLY")
    n.link(far.outputs[0], ff.inputs[0])
    n.link(notsteep.outputs[0], ff.inputs[1])
    colf = n.add("ShaderNodeMix", data_type="RGBA")
    n.link(ff.outputs[0], colf.inputs["Factor"])
    n.link(col.outputs["Result"], colf.inputs["A"])
    n.link(cr.outputs["Color"], colf.inputs["B"])
    n.link(colf.outputs["Result"], b.inputs["Base Color"])
    rr = n.add("ShaderNodeMapRange", in_To_Min=0.85, in_To_Max=1.0)
    n.link(fine.outputs["Fac"], rr.inputs["Value"])
    n.link(rr.outputs[0], b.inputs["Roughness"])
    # vegetated ground scatters, it does not mirror: very low specular on grass, more on wet rock
    spec = n.add("ShaderNodeMapRange", in_To_Min=0.06, in_To_Max=0.35 + wet * 0.2)
    n.link(mx.outputs[0], spec.inputs["Value"])
    n.link(spec.outputs[0], b.inputs["Specular IOR Level"])
    b.inputs["Sheen Weight"].default_value = 0.6
    b.inputs["Sheen Tint"].default_value = (0.35, 0.55, 0.15, 1)
    b.inputs["Sheen Roughness"].default_value = 0.6
    hsum = n.add("ShaderNodeMath", operation="MULTIPLY_ADD", in_Value=0.5)
    n.link(crk.outputs[0], hsum.inputs[0])
    n.link(slope.outputs[0], hsum.inputs[1])
    n.link(fine.outputs["Fac"], hsum.inputs[2])
    bump = n.add("ShaderNodeBump", in_Strength=0.6, in_Distance=0.3)
    n.link(hsum.outputs[0], bump.inputs["Height"])
    n.link(bump.outputs[0], b.inputs["Normal"])
    return m


def laterite_mat(name="laterite_blocks", block=(0.42, 0.22)):
    """Konkan laterite: porous red-brown stone, cut in blocks."""
    m, n = core.new_mat(name)
    if n is None:
        return m
    b = core.bsdf_of(m)
    tc = n.add("ShaderNodeTexCoord")
    # brick texture in object space (use XZ + YZ blend via box projection substitute)
    mp = n.add("ShaderNodeMapping")
    n.link(tc.outputs["Object"], mp.inputs["Vector"])
    br = n.add("ShaderNodeTexBrick", offset=0.5, squash=1.0)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = block[0]
    br.inputs["Row Height"].default_value = block[1]
    br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Mortar Smooth"].default_value = 0.3
    br.inputs["Color1"].default_value = (0.20, 0.06, 0.03, 1)
    br.inputs["Color2"].default_value = (0.12, 0.042, 0.024, 1)
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Mortar"].default_value = (0.08, 0.06, 0.05, 1)
    sw = None
    # project on dominant axis: use (x+y, z) so walls along X or Y both get bricks
    sep = n.add("ShaderNodeSeparateXYZ")
    n.link(tc.outputs["Object"], sep.inputs[0])
    add = n.add("ShaderNodeMath", operation="ADD")
    n.link(sep.outputs["X"], add.inputs[0])
    n.link(sep.outputs["Y"], add.inputs[1])
    comb = n.add("ShaderNodeCombineXYZ")
    n.link(add.outputs[0], comb.inputs["X"])
    n.link(sep.outputs["Z"], comb.inputs["Y"])
    n.link(comb.outputs[0], br.inputs["Vector"])
    _ = (sw, mp)
    pores = n.add("ShaderNodeTexVoronoi", in_Scale=55.0)
    n.link(tc.outputs["Object"], pores.inputs["Vector"])
    noise = n.add("ShaderNodeTexNoise", in_Scale=4.0, in_Detail=8.0)
    n.link(tc.outputs["Object"], noise.inputs["Vector"])
    dark = n.add("ShaderNodeMix", data_type="RGBA", in_Factor=0.35)
    n.link(br.outputs["Color"], dark.inputs["A"])
    dark.inputs["B"].default_value = (0.05, 0.03, 0.02, 1)
    pr = n.add("ShaderNodeMapRange", in_From_Min=0.0, in_From_Max=0.15, in_To_Min=1.0, in_To_Max=0.0)
    n.link(pores.outputs["Distance"], pr.inputs["Value"])
    n.link(pr.outputs[0], dark.inputs["Factor"])
    moss = n.add("ShaderNodeMix", data_type="RGBA")
    mm = n.add("ShaderNodeMapRange", in_From_Min=0.55, in_From_Max=0.7)
    n.link(noise.outputs["Fac"], mm.inputs["Value"])
    n.link(mm.outputs[0], moss.inputs["Factor"])
    n.link(dark.outputs["Result"], moss.inputs["A"])
    moss.inputs["B"].default_value = (0.03, 0.05, 0.015, 1)
    # monsoon run-off: dark vertical streaks
    smap = n.add("ShaderNodeMapping", in_Scale=(3.0, 3.0, 0.25))
    n.link(tc.outputs["Object"], smap.inputs["Vector"])
    stn = n.add("ShaderNodeTexNoise", in_Scale=3.0, in_Detail=6.0)
    n.link(smap.outputs[0], stn.inputs["Vector"])
    stm = n.add("ShaderNodeMapRange", in_From_Min=0.5, in_From_Max=0.72, in_To_Max=0.75)
    n.link(stn.outputs["Fac"], stm.inputs["Value"])
    streak = n.add("ShaderNodeMix", data_type="RGBA")
    n.link(stm.outputs[0], streak.inputs["Factor"])
    n.link(moss.outputs["Result"], streak.inputs["A"])
    streak.inputs["B"].default_value = (0.025, 0.02, 0.016, 1)
    n.link(streak.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    h = n.add("ShaderNodeMath", operation="ADD")
    n.link(br.outputs["Fac"], h.inputs[0])
    n.link(pr.outputs[0], h.inputs[1])
    bump = n.add("ShaderNodeBump", in_Strength=0.7, in_Distance=0.02)
    n.link(h.outputs[0], bump.inputs["Height"])
    n.link(bump.outputs[0], b.inputs["Normal"])
    return m


def leaf_mat(name="leaf", base=(0.03, 0.08, 0.015), var=(0.07, 0.11, 0.02)):
    m, n = core.new_mat(name)
    if n is None:
        return m
    b = core.bsdf_of(m)
    info = n.add("ShaderNodeObjectInfo")
    tc = n.add("ShaderNodeTexCoord")
    noise = n.add("ShaderNodeTexNoise", in_Scale=3.0, in_Detail=4.0)
    n.link(tc.outputs["Object"], noise.inputs["Vector"])
    add = n.add("ShaderNodeMath", operation="MULTIPLY_ADD", in_Value=0.5)
    n.link(info.outputs["Random"], add.inputs[0])
    add.inputs[1].default_value = 0.6
    n.link(noise.outputs["Fac"], add.inputs[2])
    ramp = n.add("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*base, 1)
    ramp.color_ramp.elements[1].color = (*var, 1)
    n.link(add.outputs[0], ramp.inputs["Fac"])
    n.link(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55
    b.inputs["Subsurface Weight"].default_value = 0.0
    b.inputs["Transmission Weight"].default_value = 0.15
    vor = n.add("ShaderNodeTexVoronoi", in_Scale=18.0)
    n.link(tc.outputs["Object"], vor.inputs["Vector"])
    bump = n.add("ShaderNodeBump", in_Strength=0.9)
    n.link(vor.outputs["Distance"], bump.inputs["Height"])
    n.link(bump.outputs[0], b.inputs["Normal"])
    return m


def bark_mat():
    m, n = core.new_mat("bark")
    if n is None:
        return m
    b = core.bsdf_of(m)
    core.grime_layer(n, b, (0.05, 0.035, 0.025), (0.025, 0.02, 0.015), scale=12, amount=0.5, zmin=0, zmax=6, rough=(0.8, 0.95))
    return m


# ----------------------------------------------------------------------------- vegetation
def _blob(name, loc, r, mat, seed, coll):
    ob = core.prim("ico", name, loc=loc, subdivisions=3, radius=r, mat=mat, coll=coll)
    me = ob.data
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    rng = np.random.default_rng(seed)
    nrm = co / np.linalg.norm(co, axis=1, keepdims=True)
    lumps = fbm(co[:, 0] * 3 + seed, co[:, 1] * 3 + co[:, 2] * 2, 1.2, octaves=4, seed=seed)
    co = co * (0.72 + 0.5 * lumps)[:, None] + nrm * rng.normal(0, 0.03 * r, (len(co), 1))
    co[:, 2] *= 0.75
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    me.shade_smooth()
    return ob


def leafcard_mat(name, img_path, tint=1.0):
    m, n = core.new_mat(name)
    if n is None:
        return m
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    b = core.bsdf_of(m)
    img = bpy.data.images.load(img_path, check_existing=True)
    t = n.add("ShaderNodeTexImage", image=img)
    info = n.add("ShaderNodeObjectInfo")
    hue = n.add("ShaderNodeHueSaturation")
    hm = n.add("ShaderNodeMapRange", in_To_Min=0.47, in_To_Max=0.53)
    n.link(info.outputs["Random"], hm.inputs["Value"])
    n.link(hm.outputs[0], hue.inputs["Hue"])
    vm = n.add("ShaderNodeMapRange", in_To_Min=0.55 * tint, in_To_Max=1.0 * tint)
    n.link(info.outputs["Random"], vm.inputs["Value"])
    n.link(vm.outputs[0], hue.inputs["Value"])
    n.link(t.outputs["Color"], hue.inputs["Color"])
    n.link(hue.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.5
    b.inputs["Specular IOR Level"].default_value = 0.35
    tr = n.add("ShaderNodeBsdfTranslucent")
    n.link(hue.outputs["Color"], tr.inputs["Color"])
    mix = n.add("ShaderNodeMixShader", in_Fac=0.3)
    n.link(b.outputs[0], mix.inputs[1])
    n.link(tr.outputs[0], mix.inputs[2])
    tp = n.add("ShaderNodeBsdfTransparent")
    mix2 = n.add("ShaderNodeMixShader")
    n.link(t.outputs["Alpha"], mix2.inputs["Fac"])
    n.link(tp.outputs[0], mix2.inputs[1])
    n.link(mix.outputs[0], mix2.inputs[2])
    n.link(mix2.outputs[0], out.inputs["Surface"])
    return m


def leafcard_collection():
    coll = bpy.data.collections.get("LEAFCARDS")
    if coll and len(coll.objects):
        return coll
    coll = bpy.data.collections.new("LEAFCARDS")
    import os
    for i in range(3):
        m = leafcard_mat(f"leafcard{i}", os.path.join(core.ASSETS, "decals", f"leaf_spray_{i}.png"))
        # slightly bent card (2 quads) so it is not paper-flat
        V = [(-0.5, 0, 0), (0.5, 0, 0), (-0.5, 0.5, 0.08), (0.5, 0.5, 0.08), (-0.5, 1.0, 0.0), (0.5, 1.0, 0.0)]
        F = [(0, 1, 3, 2), (2, 3, 5, 4)]
        ob = core.mesh_object(f"leafcard{i}", V, F, m)
        uv = ob.data.uv_layers.new(name="UVMap")
        uvs = [(0, 0), (1, 0), (1, 0.5), (0, 0.5), (0, 0.5), (1, 0.5), (1, 1), (0, 1)]
        for li, (u, v_) in enumerate(uvs):
            uv.data[li].uv = (u, v_)
        for c in ob.users_collection:
            c.objects.unlink(ob)
        coll.objects.link(ob)
    return coll


def foliage_gn(ob, density=7.0, card=(0.45, 0.8), seed=0):
    """Replace crown faces (material index 1) with leaf-card instances; keep trunk."""
    ng = bpy.data.node_groups.new("foliage", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd, lk = ng.nodes, ng.links
    gi, go = nd.new("NodeGroupInput"), nd.new("NodeGroupOutput")
    ms = nd.new("GeometryNodeMaterialSelection")
    ms.inputs["Material"].default_value = bpy.data.materials["crown_hull"]
    sep = nd.new("GeometryNodeSeparateGeometry")
    lk.new(gi.outputs[0], sep.inputs["Geometry"])
    lk.new(ms.outputs[0], sep.inputs["Selection"])
    dist = nd.new("GeometryNodeDistributePointsOnFaces")
    dist.inputs["Density"].default_value = density
    dist.inputs["Seed"].default_value = seed
    lk.new(sep.outputs["Selection"], dist.inputs["Mesh"])
    ci = nd.new("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = leafcard_collection()
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    iop = nd.new("GeometryNodeInstanceOnPoints")
    iop.inputs["Pick Instance"].default_value = True
    lk.new(dist.outputs["Points"], iop.inputs["Points"])
    lk.new(ci.outputs[0], iop.inputs["Instance"])
    # orient cards outward along the hull normal, then random twist
    ae = nd.new("FunctionNodeAlignRotationToVector")
    ae.axis = "Y"
    lk.new(dist.outputs["Normal"], ae.inputs["Vector"])
    rr = nd.new("FunctionNodeRandomValue")
    rr.data_type = "FLOAT_VECTOR"
    rr.inputs["Min"].default_value = (-0.9, -0.9, -3.14)
    rr.inputs["Max"].default_value = (0.9, 0.9, 3.14)
    rr.inputs["Seed"].default_value = seed + 3
    er = nd.new("FunctionNodeEulerToRotation") if hasattr(bpy.types, "FunctionNodeEulerToRotation") else None
    rot = nd.new("FunctionNodeRotateRotation")
    lk.new(ae.outputs[0], rot.inputs["Rotation"])
    if er:
        lk.new(rr.outputs[0], er.inputs[0])
        lk.new(er.outputs[0], rot.inputs["Rotate By"])
    else:
        lk.new(rr.outputs[0], rot.inputs["Rotate By"])
    lk.new(rot.outputs[0], iop.inputs["Rotation"])
    rs = nd.new("FunctionNodeRandomValue")
    rs.data_type = "FLOAT"
    from .track import _rv_float
    o = _rv_float(rs, card[0], card[1])
    rs.inputs["Seed"].default_value = seed + 4
    lk.new(o, iop.inputs["Scale"])
    real = nd.new("GeometryNodeRealizeInstances")
    lk.new(iop.outputs[0], real.inputs[0])
    join = nd.new("GeometryNodeJoinGeometry")
    lk.new(sep.outputs["Inverted"], join.inputs[0])
    lk.new(real.outputs[0], join.inputs[0])
    lk.new(join.outputs[0], go.inputs[0])
    mod = ob.modifiers.new("foliage", "NODES")
    mod.node_group = ng
    return mod


def bake_modifiers(ob):
    """Realize GN instances into one mesh (keeps scatter instancing single-level)."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=False, depsgraph=dg)
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return ob


def tree_collection(n=5, seed=11, name="TREES", kind="broadleaf", shrub=False, cards=True):
    coll = bpy.data.collections.get(name)
    if coll and len(coll.objects):
        return coll
    coll = bpy.data.collections.new(name)
    rng = np.random.default_rng(seed)
    hull = core.simple("crown_hull", (0.03, 0.06, 0.015), rough=0.8) if cards else leaf_mat("leaf_far", (0.012, 0.035, 0.008), (0.035, 0.07, 0.014))
    if cards == "far":
        hull = bpy.data.materials.get("crown_hull") or core.simple("crown_hull", (0.03, 0.06, 0.015), rough=0.8)
    bark = bark_mat()
    for i in range(n):
        h = rng.uniform(2.0, 3.5) if shrub else rng.uniform(7, 14)
        parts = []
        tr = core.prim("cone", f"{name}_trunk{i}", loc=(0, 0, h * 0.3), vertices=8, radius1=0.022 * h + 0.05, radius2=0.05, depth=h * 0.6, mat=bark)
        parts.append(tr)
        nb = rng.integers(3, 6)
        for k in range(nb):
            ang = rng.uniform(0, 2 * math.pi)
            z0 = h * rng.uniform(0.35, 0.55)
            L = h * rng.uniform(0.25, 0.4)
            tilt = rng.uniform(0.6, 1.0)
            br = core.prim("cone", f"{name}_br{i}{k}", loc=(math.cos(ang) * L * 0.35, math.sin(ang) * L * 0.35, z0 + L * 0.4), rot=(0, tilt, ang), vertices=6, radius1=0.05 * h / 8, radius2=0.02, depth=L, mat=bark)
            parts.append(br)
        for k in range(rng.integers(4, 8)):
            ang = rng.uniform(0, 2 * math.pi)
            rr = rng.uniform(0.2, 1.0) * h * 0.25
            z = h * rng.uniform(0.6, 0.92)
            parts.append(_blob(f"{name}_c{i}{k}", (math.cos(ang) * rr, math.sin(ang) * rr, z), h * rng.uniform(0.16, 0.26), hull, seed + i * 31 + k, None))
        ob = core.join(parts, f"{name}_tree{i}")
        if cards == "far":
            foliage_gn(ob, density=1.0, card=(1.4 * h / 9, 2.2 * h / 9), seed=i)
        elif cards:
            foliage_gn(ob, density=3.5 if not shrub else 7.0, card=(0.7 * h / 9, 1.2 * h / 9) if not shrub else (0.35, 0.6), seed=i)
        if cards:
            bake_modifiers(ob)
        for c in ob.users_collection:
            c.objects.unlink(ob)
        coll.objects.link(ob)
    return coll


def palm_collection(n=4, seed=21):
    coll = bpy.data.collections.get("PALMS")
    if coll and len(coll.objects):
        return coll
    coll = bpy.data.collections.new("PALMS")
    rng = np.random.default_rng(seed)
    bark = bark_mat()
    frond_m = leaf_mat("palm_frond", (0.04, 0.08, 0.012), (0.11, 0.14, 0.03))
    for i in range(n):
        h = rng.uniform(9, 15)
        lean = rng.uniform(0.0, 0.12)
        # curved trunk as swept circle
        pts = [(lean * (z / h) ** 2 * h, 0, z) for z in np.linspace(0, h, 14)]
        V, F = [], []
        for k, p in enumerate(pts):
            r = 0.2 - 0.06 * k / 13
            for a in np.linspace(0, 2 * math.pi, 10, endpoint=False):
                V.append((p[0] + r * math.cos(a), p[1] + r * math.sin(a), p[2]))
        F = core.mesh_grid_faces(len(pts), 10, closed_cols=True)
        trunk = core.mesh_object(f"palmtrunk{i}", V, F, bark)
        trunk.data.shade_smooth()
        parts = [trunk]
        top = np.array(pts[-1])
        for k in range(16):
            ang = k / 16 * 2 * math.pi + rng.uniform(-0.1, 0.1)
            L = rng.uniform(3.2, 4.6)
            droop = rng.uniform(0.4, 1.1)
            fv, ff = [], []
            seg = 14
            dirv = np.array([math.cos(ang), math.sin(ang), 0.0])
            side0 = np.array([-math.sin(ang), math.cos(ang), 0.0])
            rach = []
            for j in range(seg + 1):
                t = j / seg
                rach.append(top + dirv * L * t + np.array([0, 0, 0.9 * t - droop * t * t * 2.2]))
            # rachis (thin strip)
            for j, c in enumerate(rach):
                w = 0.035 * (1 - j / seg) + 0.008
                fv += [tuple(c - side0 * w), tuple(c + side0 * w)]
            for j in range(seg):
                ff.append((2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2))
            # leaflets: narrow drooping strips both sides of the rachis
            nl = 34
            for j in range(nl):
                t = 0.1 + 0.88 * j / (nl - 1)
                fi = t * seg
                j0 = min(int(fi), seg - 1)
                c = rach[j0] + (rach[j0 + 1] - rach[j0]) * (fi - j0)
                tang = rach[j0 + 1] - rach[j0]
                tang /= np.linalg.norm(tang)
                lf = (0.25 + 0.75 * math.sin(math.pi * min(1.0, t * 1.1)) ** 0.7) * 0.95
                for sd in (-1, 1):
                    jit = rng.uniform(-0.15, 0.15)
                    out = side0 * sd * math.cos(0.75 + jit) + tang * math.sin(0.75 + jit)
                    drop = rng.uniform(0.35, 0.8) * (0.6 + t)
                    base_i = len(fv)
                    wv = side0 * 0 + np.cross(out, np.array([0, 0, 1.0]))
                    wv = wv / (np.linalg.norm(wv) + 1e-9) * 0.028
                    for q in range(4):
                        u = q / 3
                        pnt = c + out * lf * u + np.array([0, 0, -drop * lf * u * u])
                        ww = wv * (1 - 0.8 * u)
                        fv += [tuple(pnt - ww), tuple(pnt + ww)]
                    for q in range(3):
                        a0 = base_i + 2 * q
                        ff.append((a0, a0 + 1, a0 + 3, a0 + 2))
            fr = core.mesh_object(f"frond{i}_{k}", fv, ff, frond_m)
            parts.append(fr)
        ob = core.join(parts, f"palm{i}")
        for c in ob.users_collection:
            c.objects.unlink(ob)
        coll.objects.link(ob)
    return coll


def grass_collection(n=4, seed=5):
    coll = bpy.data.collections.get("GRASS")
    if coll and len(coll.objects):
        return coll
    coll = bpy.data.collections.new("GRASS")
    rng = np.random.default_rng(seed)
    m = leaf_mat("grass_blade", (0.03, 0.07, 0.012), (0.10, 0.15, 0.03))
    for i in range(n):
        V, F = [], []
        for b in range(40):
            ang = rng.uniform(0, 2 * math.pi)
            r0 = rng.uniform(0, 0.12)
            x0, y0 = r0 * math.cos(ang), r0 * math.sin(ang)
            h = rng.uniform(0.25, 0.6)
            bend = rng.uniform(0.05, 0.25)
            w = rng.uniform(0.006, 0.012)
            dx, dy = math.cos(ang), math.sin(ang)
            px, py = -dy * w, dx * w
            base = len(V)
            for j in range(5):
                t = j / 4
                cx = x0 + dx * bend * t * t
                cy = y0 + dy * bend * t * t
                ww = 1 - t
                V += [(cx - px * ww, cy - py * ww, h * t), (cx + px * ww, cy + py * ww, h * t)]
            for j in range(4):
                a = base + j * 2
                F.append((a, a + 1, a + 3, a + 2))
        ob = core.mesh_object(f"grass{i}", V, F, m)
        for c in ob.users_collection:
            c.objects.unlink(ob)
        coll.objects.link(ob)
    return coll


def scatter_weighted(target, coll, density, group, scale, seed, name):
    """Like scatter_gn but density multiplied by a vertex-group weight."""
    mod = scatter_gn(target, coll, density, scale=scale, seed=seed, name=name, align_normal=True)
    ng = mod.node_group
    dist = [nd for nd in ng.nodes if nd.bl_idname == "GeometryNodeDistributePointsOnFaces"][0]
    na = ng.nodes.new("GeometryNodeInputNamedAttribute")
    na.data_type = "FLOAT"
    na.inputs["Name"].default_value = group
    mul = ng.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = density
    ng.links.new(na.outputs["Attribute"], mul.inputs[0])
    ng.links.new(mul.outputs[0], dist.inputs["Density"])
    return mod


# ----------------------------------------------------------------------------- terrain
def heightfield(name, size, res, height_fn, center=(0, 0), mat=None, coll=None, weights=None):
    nx, ny = res
    xs = np.linspace(center[0] - size[0] / 2, center[0] + size[0] / 2, nx)
    ys = np.linspace(center[1] - size[1] / 2, center[1] + size[1] / 2, ny)
    X, Y = np.meshgrid(xs, ys)
    Z = height_fn(X, Y)
    V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    F = core.mesh_grid_faces(ny, nx)
    ob = core.mesh_object(name, V, F, mat, coll, smooth=True)
    if weights:
        for gname, fn in weights.items():
            w = np.clip(fn(X, Y, Z), 0, 1).ravel()
            attr = ob.data.attributes.new(gname, "FLOAT", "POINT")
            attr.data.foreach_set("value", w.astype(np.float32))
    return ob, (X, Y, Z)


def dist_to_path(X, Y, path, step=2.0):
    """2-D distance from grid points to the path polyline + track height at nearest point."""
    s_arr = np.arange(0, path.length, step)
    P = np.array([path.at(s)[0] for s in s_arr])
    from scipy.spatial import cKDTree  # noqa

    tree = cKDTree(P[:, :2])
    d, idx = tree.query(np.stack([X.ravel(), Y.ravel()], 1))
    return d.reshape(X.shape), P[idx, 2].reshape(X.shape), s_arr[idx].reshape(X.shape)


def carve(Z, d, zt, width=4.0, blend=18.0, depth=0.55, mask=None):
    w = np.clip((d - width) / blend, 0, 1)
    w = w * w * (3 - 2 * w)
    carved = (zt - depth) * (1 - w) + Z * w
    if mask is not None:
        return np.where(mask, carved, Z)
    return carved


def tunnel_portal(path, s, coll=None, width=6.0, height=7.2, wall=(16.0, 11.0), length=120.0):
    """Laterite masonry portal facing +tangent at arc s, with a dark tunnel tube behind."""
    coll = coll or core.collection("TUNNEL")
    P, T, L = path.at(s)
    yaw = math.atan2(T[1], T[0])
    lat = laterite_mat()
    # face wall with an arched opening: build as mesh grid with hole
    pts = []
    r = width / 2
    spring = height - r
    arch = [(r * math.cos(a), spring + r * math.sin(a)) for a in np.linspace(0, math.pi, 25)]
    W, H = wall

    def resample(poly, n):
        poly = np.asarray(poly, float)
        seg = np.linalg.norm(np.diff(poly, axis=0), axis=1)
        cum = np.concatenate([[0], np.cumsum(seg)])
        ts = np.linspace(0, cum[-1], n)
        return np.stack([np.interp(ts, cum, poly[:, 0]), np.interp(ts, cum, poly[:, 1])], 1)

    n_c = 96
    inner = resample([(r, 0.0), (r, spring)] + arch[1:-1] + [(-r, spring), (-r, 0.0)], n_c)
    outer = resample([(W / 2, 0.0), (W / 2, H), (-W / 2, H), (-W / 2, 0.0)], n_c)
    V = []
    F = []
    thick = 1.2
    for face_x in (0.0, -thick):
        base = len(V)
        for (yy, zz) in inner:
            V.append((face_x, yy, zz))
        for (yy, zz) in outer:
            V.append((face_x, yy, zz))
        for k in range(n_c - 1):
            a_, b2 = base + k, base + k + 1
            c, d = base + n_c + k + 1, base + n_c + k
            F.append((a_, b2, c, d) if face_x == 0 else (d, c, b2, a_))
    # side pieces (from inner bottom corners outward) handled by stretching top mapping above
    ob = core.mesh_object("portal_face", V, F, lat, coll)
    sol = ob.modifiers.new("solid", "SOLIDIFY")
    sol.thickness = 0.6
    # parapet / coping
    cop = core.prim("cube", "portal_coping", loc=(0.3, 0, H + 0.25), scale=(0.9, W / 2 + 0.3, 0.25), mat=lat, coll=coll)
    core.bevel(cop, 0.03, 2)
    # arch voussoir ring (raised)
    ring_v, ring_f = [], []
    for k, a in enumerate(np.linspace(0, math.pi, 33)):
        for rr, xx in ((r, 0.25), (r + 0.7, 0.25), (r + 0.7, -0.05), (r, -0.05)):
            ring_v.append((xx, rr * math.cos(a), spring + rr * math.sin(a)))
    for k in range(32):
        for j in range(4):
            a0 = k * 4 + j
            a1 = k * 4 + (j + 1) % 4
            ring_f.append((a0, a1, a1 + 4, a0 + 4))
    ring = core.mesh_object("portal_arch", ring_v, ring_f, laterite_mat("laterite_arch", (0.5, 0.3)), coll)
    # tunnel tube interior (horseshoe), dark wet shotcrete
    tube_m, n = core.new_mat("tunnel_lining")
    if n:
        b = core.bsdf_of(tube_m)
        core.grime_layer(n, b, (0.05, 0.045, 0.04), (0.012, 0.01, 0.009), scale=1.5, amount=0.6, zmin=0, zmax=8, rough=(0.35, 0.85))
    prof = [(r * math.cos(a), spring + r * math.sin(a)) for a in np.linspace(math.pi, 0, 30)]
    prof = [(-r, -0.6)] + prof[::-1][::-1] + [(r, -0.6)]
    tv, tf = [], []
    xs = np.linspace(0.0, -length, 61)
    for x in xs:
        Pq, Tq, Lq = path.at(s + x)  # follow the line inside the hill
        for (yy, zz) in prof:
            q = Pq + Lq * yy
            tv.append((q[0], q[1], Pq[2] + zz))
    tf = core.mesh_grid_faces(len(xs), len(prof))
    tube = core.mesh_object("tunnel_tube", tv, tf, tube_m, coll)
    for o in (ob, cop, ring):
        o.parent = None
        o.location = (P[0] + o.location[0] * math.cos(yaw), P[1] + o.location[0] * math.sin(yaw), P[2] + o.location[2])
        o.rotation_euler = (0, 0, yaw)
    return [ob, cop, ring, tube]


def far_ridges(center=(0, 0), size=12000.0, res=201, inner=1100.0, height=300.0, seed=31, coll=None):
    """Distant Sahyadri ridge lines (low-res), low in the middle so they ring the set."""
    def h(X, Y):
        r = np.hypot(X - center[0], Y - center[1])
        ring = np.clip((r - inner) / 1400.0, 0, 1)
        ridged = fbm(X + 9000, Y + 9000, 0.0009, 6, seed=seed, ridged=True)
        mesas = np.clip((fbm(X, Y, 0.0004, 3, seed=seed + 5) - 0.45) * 6, 0, 1)  # flat-topped Deccan traps
        return ring * (height * (0.25 + 0.75 * ridged) + mesas * 120) - 30

    ob, _ = heightfield("far_ridges", (size, size), (res, res), h, center=center, mat=far_forest_mat(), coll=coll)
    return ob


def far_forest_mat():
    """Distant Sahyadri: mottled forest canopy on gentle slopes, layered basalt scarps on steep ones."""
    m, n = core.new_mat("far_forest")
    if n is None:
        return m
    b = core.bsdf_of(m)
    tc = n.add("ShaderNodeTexCoord")
    geo = n.add("ShaderNodeNewGeometry")
    sepn = n.add("ShaderNodeSeparateXYZ")
    n.link(geo.outputs["Normal"], sepn.inputs[0])
    canopy = n.add("ShaderNodeTexVoronoi", in_Scale=0.09)
    n.link(tc.outputs["Object"], canopy.inputs["Vector"])
    big = n.add("ShaderNodeTexNoise", in_Scale=0.0025, in_Detail=6.0)
    n.link(tc.outputs["Object"], big.inputs["Vector"])
    mott = n.add("ShaderNodeMath", operation="MULTIPLY_ADD", in_Value=0.5)
    n.link(canopy.outputs["Distance"], mott.inputs[0])
    mott.inputs[1].default_value = 0.6
    n.link(big.outputs["Fac"], mott.inputs[2])
    forest = n.add("ShaderNodeValToRGB")
    forest.color_ramp.elements[0].color = (0.008, 0.022, 0.006, 1)
    forest.color_ramp.elements[1].color = (0.05, 0.09, 0.018, 1)
    forest.color_ramp.elements[0].position = 0.3
    forest.color_ramp.elements[1].position = 0.85
    n.link(mott.outputs[0], forest.inputs["Fac"])
    strata = n.add("ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", in_Scale=0.025, in_Distortion=3.0, in_Detail=4.0)
    n.link(tc.outputs["Object"], strata.inputs["Vector"])
    rock = n.add("ShaderNodeValToRGB")
    rock.color_ramp.elements[0].color = (0.03, 0.028, 0.025, 1)
    rock.color_ramp.elements[1].color = (0.12, 0.09, 0.07, 1)
    n.link(strata.outputs["Fac"], rock.inputs["Fac"])
    steep = n.add("ShaderNodeMapRange", in_From_Min=0.55, in_From_Max=0.75, in_To_Min=1.0, in_To_Max=0.0)
    n.link(sepn.outputs["Z"], steep.inputs["Value"])
    col = n.add("ShaderNodeMix", data_type="RGBA")
    n.link(steep.outputs[0], col.inputs["Factor"])
    n.link(forest.outputs["Color"], col.inputs["A"])
    n.link(rock.outputs["Color"], col.inputs["B"])
    n.link(col.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    bump = n.add("ShaderNodeBump", in_Strength=0.6, in_Distance=3.0)
    n.link(canopy.outputs["Distance"], bump.inputs["Height"])
    n.link(bump.outputs[0], b.inputs["Normal"])
    return m
