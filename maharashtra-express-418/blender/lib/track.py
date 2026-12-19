"""Indian broad-gauge track: rails (UIC60-like profile), PSC sleepers, ballast with scattered
stones, OHE masts with contact wire. Built along a sampled centreline so trains can follow it.
"""
import math

import bpy
import numpy as np

from . import core

GAUGE = 1.676  # broad gauge, metres
RAIL_H = 0.172
SLEEPER_SPACING = 0.60


# ----------------------------------------------------------------------------- centreline
class Path:
    def __init__(self, ctrl, step=0.25):
        ctrl = np.asarray(ctrl, dtype=float)
        pts = [ctrl[0]]
        # Catmull-Rom through control points
        P = np.vstack([ctrl[0] * 2 - ctrl[1], ctrl, ctrl[-1] * 2 - ctrl[-2]])
        for i in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            seg = np.linalg.norm(p2 - p1)
            n = max(2, int(seg / step))
            for t in np.linspace(0, 1, n, endpoint=False)[1:] if i > 1 else np.linspace(0, 1, n, endpoint=False)[1:]:
                t2, t3 = t * t, t * t * t
                pts.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
            pts.append(p2)
        self.p = np.array(pts)
        d = np.linalg.norm(np.diff(self.p, axis=0), axis=1)
        self.s = np.concatenate([[0], np.cumsum(d)])
        self.length = self.s[-1]

    def at(self, s):
        """Position, unit tangent, unit left-normal (horizontal) at arc length s."""
        s = float(np.clip(s, 0, self.length - 1e-6))
        i = int(np.searchsorted(self.s, s) - 1)
        i = max(0, min(i, len(self.p) - 2))
        f = (s - self.s[i]) / max(1e-9, self.s[i + 1] - self.s[i])
        pos = self.p[i] * (1 - f) + self.p[i + 1] * f
        t = self.p[i + 1] - self.p[i]
        t = t / np.linalg.norm(t)
        left = np.array([-t[1], t[0], 0.0])
        left /= np.linalg.norm(left)
        return pos, t, left

    def frames(self, s_arr):
        out = [self.at(s) for s in s_arr]
        return (np.array([o[0] for o in out]), np.array([o[1] for o in out]), np.array([o[2] for o in out]))


def sweep(path, profile, s0, s1, step=0.5, name="sweep", mat=None, coll=None, closed=True, smooth=False):
    """Extrude a 2-D profile [(lateral, up)] along path between s0 and s1."""
    s_arr = np.arange(s0, s1 + 1e-6, step)
    P, T, L = path.frames(s_arr)
    prof = np.asarray(profile, float)
    up = np.array([0, 0, 1.0])
    verts = (P[:, None, :] + L[:, None, :] * prof[None, :, 0:1] + up[None, None, :] * prof[None, :, 1:2]).reshape(-1, 3)
    faces = core.mesh_grid_faces(len(s_arr), len(prof), closed_cols=closed)
    # caps
    n = len(prof)
    if closed:
        faces.append(list(range(n))[::-1])
        last = (len(s_arr) - 1) * n
        faces.append([last + i for i in range(n)])
    return core.mesh_object(name, verts, faces, mat, coll, smooth=smooth)


RAIL_PROFILE = [  # lateral, up (rail-local, centred) — UIC60-like, counter-clockwise
    (-0.075, 0.0), (0.075, 0.0), (0.075, 0.012), (0.030, 0.022), (0.009, 0.035),
    (0.008, 0.118), (0.030, 0.130), (0.036, 0.150), (0.034, 0.168), (0.025, 0.172),
    (-0.025, 0.172), (-0.034, 0.168), (-0.036, 0.150), (-0.030, 0.130), (-0.008, 0.118),
    (-0.009, 0.035), (-0.030, 0.022), (-0.075, 0.012),
]


def materials():
    mats = {}
    # rail: shiny worn head over rusty web
    m, n = core.new_mat("rail_steel")
    if n:
        b = core.bsdf_of(m)
        tc = n.add("ShaderNodeTexCoord")
        geo = n.add("ShaderNodeNewGeometry")
        sep = n.add("ShaderNodeSeparateXYZ")
        n.link(geo.outputs["Position"], sep.inputs[0])
        sepn = n.add("ShaderNodeSeparateXYZ")
        n.link(geo.outputs["Normal"], sepn.inputs[0])
        # railhead (top 9 mm, relative to track base height stored in the object's Z) is polished
        rel = n.add("ShaderNodeMath", operation="SUBTRACT")
        n.link(sep.outputs["Z"], rel.inputs[0])
        rel.inputs[1].default_value = 0.0
        head0 = n.add("ShaderNodeMapRange", in_From_Min=0.170, in_From_Max=0.176)
        n.link(tc.outputs["Object"], sep.inputs[0])
        n.link(sep.outputs["Z"], head0.inputs["Value"])
        absn = n.add("ShaderNodeMath", operation="ABSOLUTE")
        n.link(sepn.outputs["Z"], absn.inputs[0])
        headn = n.add("ShaderNodeMapRange", in_From_Min=0.6, in_From_Max=0.9)
        n.link(absn.outputs[0], headn.inputs["Value"])
        head = n.add("ShaderNodeMath", operation="MULTIPLY")
        n.link(head0.outputs[0], head.inputs[0])
        n.link(headn.outputs[0], head.inputs[1])
        noise = n.add("ShaderNodeTexNoise", in_Scale=30.0, in_Detail=10.0)
        n.link(tc.outputs["Object"], noise.inputs["Vector"])
        rust = n.add("ShaderNodeMix", data_type="RGBA")
        rust.inputs["A"].default_value = (0.075, 0.040, 0.024, 1)
        rust.inputs["B"].default_value = (0.040, 0.030, 0.024, 1)
        n.link(noise.outputs["Fac"], rust.inputs["Factor"])
        col = n.add("ShaderNodeMix", data_type="RGBA")
        n.link(head.outputs[0], col.inputs["Factor"])
        n.link(rust.outputs["Result"], col.inputs["A"])
        col.inputs["B"].default_value = (0.62, 0.62, 0.64, 1)
        n.link(col.outputs["Result"], b.inputs["Base Color"])
        n.link(head.outputs[0], b.inputs["Metallic"])
        r = n.add("ShaderNodeMapRange", in_To_Min=0.85, in_To_Max=0.18)
        n.link(head.outputs[0], r.inputs["Value"])
        n.link(r.outputs[0], b.inputs["Roughness"])
    mats["rail"] = m
    # PSC concrete sleeper
    m, n = core.new_mat("psc_concrete")
    if n:
        b = core.bsdf_of(m)
        core.grime_layer(n, b, (0.22, 0.215, 0.20), (0.10, 0.085, 0.07), scale=6, amount=0.55, zmin=-0.2, zmax=0.05, rough=(0.75, 0.95))
        tex = n.add("ShaderNodeTexNoise", in_Scale=120.0, in_Detail=6.0)
        bump = n.add("ShaderNodeBump", in_Strength=0.25)
        n.link(tex.outputs["Fac"], bump.inputs["Height"])
        n.link(bump.outputs[0], b.inputs["Normal"])
    mats["sleeper"] = m
    # ballast stones
    m, n = core.new_mat("ballast_stone")
    if n:
        b = core.bsdf_of(m)
        info = n.add("ShaderNodeObjectInfo")
        ramp = n.add("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (0.045, 0.043, 0.042, 1)
        ramp.color_ramp.elements[1].color = (0.16, 0.15, 0.14, 1)
        el = ramp.color_ramp.elements.new(0.6)
        el.color = (0.10, 0.085, 0.07, 1)
        n.link(info.outputs["Random"], ramp.inputs["Fac"])
        tex = n.add("ShaderNodeTexNoise", in_Scale=180.0, in_Detail=8.0)
        mix = n.add("ShaderNodeMix", data_type="RGBA", in_Factor=0.25)
        n.link(ramp.outputs["Color"], mix.inputs["A"])
        n.link(tex.outputs["Color"], mix.inputs["B"])
        n.link(mix.outputs["Result"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.8
        bump = n.add("ShaderNodeBump", in_Strength=0.4)
        n.link(tex.outputs["Fac"], bump.inputs["Height"])
        n.link(bump.outputs[0], b.inputs["Normal"])
    mats["stone"] = m
    # ballast bed (under the stones, also visible from far)
    m, n = core.new_mat("ballast_bed")
    if n:
        b = core.bsdf_of(m)
        v = n.add("ShaderNodeTexVoronoi", in_Scale=40.0)
        ramp = n.add("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (0.05, 0.05, 0.05, 1)
        ramp.color_ramp.elements[1].color = (0.12, 0.11, 0.10, 1)
        n.link(v.outputs["Distance"], ramp.inputs["Fac"])
        n.link(ramp.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.9
        bump = n.add("ShaderNodeBump", in_Strength=0.8)
        n.link(v.outputs["Distance"], bump.inputs["Height"])
        n.link(bump.outputs[0], b.inputs["Normal"])
    mats["bed"] = m
    mats["mast"] = core.simple("ohe_galv", (0.32, 0.33, 0.33), rough=0.55, metal=0.8)
    mats["wire"] = core.simple("ohe_copper", (0.35, 0.22, 0.13), rough=0.4, metal=1.0)
    mats["insulator"] = core.simple("ohe_insulator", (0.45, 0.25, 0.12), rough=0.15, coat=0.6)
    return mats


def rock_collection(n=8, seed=3):
    coll = bpy.data.collections.get("ROCKS") or bpy.data.collections.new("ROCKS")
    if len(coll.objects):
        return coll
    rng = np.random.default_rng(seed)
    mat = materials()["stone"]
    for i in range(n):
        ob = core.prim("ico", f"rock{i}", subdivisions=2, radius=1.0)
        me = ob.data
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        # angular crushed stone: planar cuts
        for _ in range(5):
            nrm = rng.normal(size=3)
            nrm /= np.linalg.norm(nrm)
            d = rng.uniform(0.45, 0.8)
            proj = co @ nrm
            over = proj > d
            co[over] -= np.outer(proj[over] - d, nrm)
        co *= rng.uniform([0.8, 0.7, 0.45], [1.2, 1.1, 0.75])
        me.vertices.foreach_set("co", co.ravel())
        me.update()
        me.materials.append(mat)
        for c in ob.users_collection:
            c.objects.unlink(ob)
        coll.objects.link(ob)
    return coll


def _rv_float(rv, lo, hi):
    ins = [i for i in rv.inputs if i.type == "VALUE" and i.name in ("Min", "Max")]
    ins[0].default_value, ins[1].default_value = lo, hi
    return [o for o in rv.outputs if o.type == "VALUE"][0]


def scatter_gn(target, inst_coll, density, scale=(0.025, 0.05), seed=0, name="scatter", align_normal=False, keep_base=True):
    """Geometry-nodes scatter of a collection on a mesh's faces."""
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd = ng.nodes
    gi = nd.new("NodeGroupInput")
    go = nd.new("NodeGroupOutput")
    dist = nd.new("GeometryNodeDistributePointsOnFaces")
    dist.inputs["Density"].default_value = density
    dist.inputs["Seed"].default_value = seed
    ci = nd.new("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = inst_coll
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    iop = nd.new("GeometryNodeInstanceOnPoints")
    iop.inputs["Pick Instance"].default_value = True
    rv = nd.new("FunctionNodeRandomValue")
    rv.data_type = "FLOAT_VECTOR"
    rv.inputs["Min"].default_value = (0, 0, 0)
    rv.inputs["Max"].default_value = (6.283, 6.283, 6.283)
    rv.inputs["Seed"].default_value = seed + 1
    rs = nd.new("FunctionNodeRandomValue")
    rs.data_type = "FLOAT"
    rs_out = _rv_float(rs, scale[0], scale[1])
    rs.inputs["Seed"].default_value = seed + 2
    ng.links.new(gi.outputs[0], dist.inputs["Mesh"])
    ng.links.new(dist.outputs["Points"], iop.inputs["Points"])
    ng.links.new(ci.outputs[0], iop.inputs["Instance"])
    if align_normal:
        rz = nd.new("FunctionNodeRandomValue")
        rz.data_type = "FLOAT"
        rz_out = _rv_float(rz, 0.0, 6.283)
        rz.inputs["Seed"].default_value = seed + 5
        comb = nd.new("ShaderNodeCombineXYZ")
        ng.links.new(rz_out, comb.inputs["Z"])
        ng.links.new(comb.outputs[0], iop.inputs["Rotation"])
    else:
        ng.links.new(rv.outputs[0], iop.inputs["Rotation"])
    ng.links.new(rs_out, iop.inputs["Scale"])
    if keep_base:
        join = nd.new("GeometryNodeJoinGeometry")
        ng.links.new(iop.outputs[0], join.inputs[0])
        ng.links.new(gi.outputs[0], join.inputs[0])
        ng.links.new(join.outputs[0], go.inputs[0])
    else:
        ng.links.new(iop.outputs[0], go.inputs[0])
    mod = target.modifiers.new(name, "NODES")
    mod.node_group = ng
    return mod


def build(path, s0=0.0, s1=None, coll=None, stones=True, stone_range=None, stone_density=2600, ohe=True, ohe_side=1, mast_spacing=55.0, sleepers=True):
    """Build the track along path. stone_range=(sa, sb) limits the dense stones to near camera."""
    s1 = path.length if s1 is None else s1
    coll = coll or core.collection("TRACK")
    M = materials()
    out = {}
    half = GAUGE / 2 + 0.036
    for side in (-1, 1):
        prof = [(x + side * half, z + 0.012) for x, z in RAIL_PROFILE]
        out[f"rail{side}"] = sweep(path, prof, s0, s1, step=0.5, name=f"rail_{side}", mat=M["rail"], coll=coll)
        bpy.context.view_layer.objects.active = out[f"rail{side}"]
        out[f"rail{side}"].data.shade_smooth()
        out[f"rail{side}"].data.set_sharp_from_angle(angle=math.radians(35))
    # sleepers: one merged mesh
    if sleepers:
        s_arr = np.arange(s0 + 0.3, s1, SLEEPER_SPACING)
        P, T, L = path.frames(s_arr)
        # template: trapezoid cross-section along lateral axis, slightly narrower at ends
        Lh, wt, wb, h = 1.375, 0.075, 0.125, 0.21
        tmpl = []
        for lx in (-Lh, -0.55, 0.55, Lh):
            taper = 0.85 if abs(lx) > 1 else 1.0
            for (t, z) in ((-wb, -h), (wb, -h), (wt * taper, 0.0), (-wt * taper, 0.0)):
                tmpl.append((lx, t, z))
        tmpl = np.array(tmpl)
        faces_t = []
        for k in range(3):
            a = k * 4
            for j in range(4):
                j2 = (j + 1) % 4
                faces_t.append((a + j, a + j2, a + 4 + j2, a + 4 + j))
        faces_t.append((3, 2, 1, 0))
        faces_t.append((12, 13, 14, 15))
        V, F = [], []
        up = np.array([0, 0, 1.0])
        rng = np.random.default_rng(7)
        for i in range(len(s_arr)):
            jitter = rng.normal(0, 0.004)
            ang = rng.normal(0, 0.006)
            Ld = L[i] * math.cos(ang) + T[i] * math.sin(ang)
            v = P[i] + np.outer(tmpl[:, 0], Ld) + np.outer(tmpl[:, 1] + jitter, T[i]) + np.outer(tmpl[:, 2], up)
            base = len(V)
            V.extend(v)
            F.extend([[base + x for x in f] for f in faces_t])
        out["sleepers"] = core.mesh_object("sleepers", V, F, M["sleeper"], coll)
        core.bevel(out["sleepers"], 0.012, 1, 50)
    # ballast bed
    bed_prof = [(-3.1, -0.58), (-2.15, -0.13), (-1.45, -0.12), (1.45, -0.12), (2.15, -0.13), (3.1, -0.58)]
    out["bed"] = sweep(path, bed_prof, s0, s1, step=1.0, name="ballast_bed", mat=M["bed"], coll=coll, closed=False)
    if stones:
        sa, sb = stone_range or (s0, s1)
        top_prof = [(-2.9, -0.47), (-2.1, -0.09), (-1.5, -0.06), (-1.2, -0.085), (1.2, -0.085), (1.5, -0.06), (2.1, -0.09), (2.9, -0.47)]
        st = sweep(path, top_prof, max(s0, sa), min(s1, sb), step=1.0, name="ballast_stones", mat=M["stone"], coll=coll, closed=False)
        scatter_gn(st, rock_collection(), stone_density, scale=(0.02, 0.042), name="stones_gn", keep_base=False)
        out["stones"] = st
    if ohe:
        out["ohe"] = build_ohe(path, s0, s1, side=ohe_side, spacing=mast_spacing, coll=coll, mats=M)
    return out


def build_ohe(path, s0, s1, side=1, spacing=55.0, coll=None, mats=None):
    """Overhead equipment: H-beam masts on one side, cantilever, messenger + contact wire."""
    coll = coll or core.collection("OHE")
    M = mats or materials()
    obs = []
    mast_s = np.arange(s0 + 10, s1 - 5, spacing)
    wire_h, mess_h = 5.6, 6.9
    for k, s in enumerate(mast_s):
        P, T, L = path.at(s)
        base = P + L * side * 3.4
        rot = math.atan2(T[1], T[0])
        mast = core.prim("cube", f"mast{k}", loc=(base[0], base[1], base[2] + 4.0), rot=(0, 0, rot), scale=(0.11, 0.09, 4.4), mat=M["mast"], coll=coll)
        obs.append(mast)
        # foundation
        obs.append(core.prim("cube", f"mastfdn{k}", loc=(base[0], base[1], base[2] - 0.1), rot=(0, 0, rot), scale=(0.35, 0.35, 0.35), mat=materials()["sleeper"], coll=coll))
        for h, ln in ((mess_h + 0.3, 3.6), (wire_h + 0.25, 3.5)):
            mid = P + L * side * (3.4 - ln / 2)
            arm = core.prim("cyl", f"arm{k}_{h}", loc=(mid[0], mid[1], P[2] + h), rot=(0, math.pi / 2, rot + math.pi / 2), scale=(0.035, 0.035, ln / 2), mat=M["mast"], coll=coll, vertices=10)
            obs.append(arm)
        # diagonal stay + insulator
        ins = P + L * side * 3.15
        obs.append(core.prim("cyl", f"ins{k}", loc=(ins[0], ins[1], P[2] + wire_h + 0.6), rot=(0, math.pi / 2, rot + math.pi / 2), scale=(0.06, 0.06, 0.3), mat=M["insulator"], coll=coll, vertices=12))
        # dropper
        top = P + L * side * 0.2
        obs.append(core.prim("cyl", f"drop{k}", loc=(top[0], top[1], P[2] + (wire_h + mess_h) / 2), scale=(0.008, 0.008, (mess_h - wire_h) / 2), mat=M["wire"], coll=coll, vertices=6))
    # wires (zig-zag stagger on contact wire)
    for h, r, nm in ((wire_h, 0.007, "contact"), (mess_h, 0.006, "messenger")):
        prof = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
        prof = [(x + side * 0.15, z + h) for x, z in prof]
        sweep(path, prof, s0, s1, step=2.0, name=f"wire_{nm}", mat=M["wire"], coll=coll)
    return obs
