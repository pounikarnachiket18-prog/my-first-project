"""Faceless cinematic people built on the CC0 MakeHuman base mesh (assets/mh, see tools/fetch_makehuman.sh).

    p = person("ganpatrao", kind="old_man", loc=(x, y, z), yaw=deg, pose={...}, outfit="dhoti")

Everything is procedural: body shape = base + MakeHuman macro targets, armature from default.mhskel joints,
skin weights from default_weights.mhw, clothes are offset shells of the body / MakeHuman helper meshes.
Faces are never shown sharp in this film, so heads get no facial detail beyond the base mesh.

Coordinates: MakeHuman (x, y, z) in decimetres, Y up, facing +Z  ->  Blender (x, -z, y) * 0.1, facing -Y.
Character's left (.L bones) is +X.
"""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

from . import core

MH = os.path.join(core.ASSETS, "mh")
_CACHE = {}


# ----------------------------------------------------------------------------- base data
def _base():
    if "base" in _CACHE:
        return _CACHE["base"]
    V, VT, groups = [], [], {}
    g = None
    for line in open(os.path.join(MH, "base.obj")):
        if line.startswith("v "):
            V.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("vt "):
            VT.append([float(x) for x in line.split()[1:3]])
        elif line.startswith("g "):
            g = line.split()[1]
        elif line.startswith("f "):
            f = [t.split("/") for t in line.split()[1:]]
            groups.setdefault(g, []).append(([int(a[0]) - 1 for a in f], [int(a[1]) - 1 for a in f]))
    skel = json.load(open(os.path.join(MH, "default.mhskel")))
    w = json.load(open(os.path.join(MH, "default_weights.mhw")))["weights"]
    _CACHE["base"] = (np.array(V), np.array(VT), groups, skel, w)
    return _CACHE["base"]


def _target(name):
    key = "t:" + name
    if key not in _CACHE:
        p = os.path.join(MH, name + ".target")
        d = np.loadtxt(p, comments="#", ndmin=2) if os.path.exists(p) else np.zeros((0, 4))
        _CACHE[key] = (d[:, 0].astype(int), d[:, 1:4])
    return _CACHE[key]


RACE = {"asian": 0.25, "caucasian": 0.45, "african": 0.30}  # rough South-Asian blend of the three MH sets

KINDS = {
    #            male  old   extra targets (name, weight)                       height scale
    "old_woman": (0.0, 0.62, [("universal-female-old-averagemuscle-maxweight", 0.35)], 0.93),
    "old_man":   (1.0, 0.60, [("universal-male-old-averagemuscle-minweight", 0.55)], 0.97),
    "man":       (1.0, 0.15, [("universal-male-young-averagemuscle-minweight", 0.15)], 1.0),
    "lean_man":  (1.0, 0.18, [("universal-male-young-averagemuscle-minweight", 0.5)], 1.0),
    "stout_man": (1.0, 0.45, [("universal-male-old-averagemuscle-maxweight", 0.45)], 0.98),
    "young_man": (1.0, 0.0,  [("universal-male-young-averagemuscle-minweight", 0.3)], 1.0),
}


def body_verts(kind):
    V, _, _, _, _ = _base()
    male, old, extra, hscale = KINDS[kind]
    P = V.copy()
    for race, rw in RACE.items():
        for g, gw in (("male", male), ("female", 1 - male)):
            for a, aw in (("old", old), ("young", 1 - old)):
                wgt = rw * gw * aw
                if wgt > 1e-4:
                    idx, d = _target(f"{race}-{g}-{a}")
                    P[idx] += d * wgt
    for name, wgt in extra:
        idx, d = _target(name)
        P[idx] += d * wgt
    # MH -> Blender metres, feet on z = 0
    B = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1) * 0.1 * hscale
    body_idx = np.unique(np.concatenate([np.array(f) for f, _ in _base()[2]["body"]]))
    B[:, 2] -= B[body_idx, 2].min()
    return B


# ----------------------------------------------------------------------------- mesh pieces
def _piece(name, B, group_names, mat, coll, offset=0.0, smooth=True, uv=True):
    V, VT, groups, _, W = _base()
    faces, uvf = [], []
    for gname in group_names:
        for f, t in groups[gname]:
            faces.append(f)
            uvf.append(t)
    used = np.unique(np.concatenate([np.array(f) for f in faces]))
    remap = -np.ones(len(B), int)
    remap[used] = np.arange(len(used))
    verts = B[used].copy()
    fl = [list(remap[np.array(f)]) for f in faces]
    ob = core.mesh_object(name, verts, fl, mat, coll, smooth=smooth)
    me = ob.data
    if uv:
        uvl = me.uv_layers.new(name="UVMap")
        flat = np.concatenate([np.array(t) for t in uvf])
        uvl.data.foreach_set("uv", VT[flat].ravel())
    if offset:
        _push_normals(ob, offset)
    # skin weights
    for bone, lst in W.items():
        vg = None
        for i, wt in lst:
            j = remap[i]
            if j >= 0:
                if vg is None:
                    vg = ob.vertex_groups.new(name=bone)
                vg.add([int(j)], wt, "REPLACE")
    ob["mh_index"] = used.tolist()
    return ob


def _push_normals(ob, d):
    me = ob.data
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    me.update()
    nor = np.array([v.normal[:] for v in me.vertices])
    co = co.reshape(-1, 3) + nor * (d if np.ndim(d) == 0 else np.asarray(d)[:, None])
    me.vertices.foreach_set("co", co.ravel())
    me.update()


def _relax(ob, iters=10, lam=0.5, mu=-0.53):
    """Taubin smoothing (shrink-free) with the open boundary held in place."""
    me = ob.data
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    e = np.empty(len(me.edges) * 2, int)
    me.edges.foreach_get("vertices", e)
    e = e.reshape(-1, 2)
    # boundary verts: edges used by exactly one face
    import collections
    cnt = collections.Counter()
    for poly in me.polygons:
        vs = list(poly.vertices)
        for k in range(len(vs)):
            cnt[tuple(sorted((vs[k], vs[(k + 1) % len(vs)])))] += 1
    fixed = np.zeros(n, bool)
    for (i, j), c in cnt.items():
        if c == 1:
            fixed[i] = fixed[j] = True
    deg = np.bincount(e.ravel(), minlength=n).astype(float)
    deg[deg == 0] = 1
    for _ in range(iters):
        for f in (lam, mu):
            acc = np.zeros_like(co)
            np.add.at(acc, e[:, 0], co[e[:, 1]])
            np.add.at(acc, e[:, 1], co[e[:, 0]])
            d = acc / deg[:, None] - co
            d[fixed] = 0
            co = co + f * d
    me.vertices.foreach_set("co", co.ravel())
    me.update()


def _bone_ids(prefixes, thresh=0.3):
    W = _base()[4]
    acc = collections_defaultdict()
    for bone, lst in W.items():
        if any(bone.startswith(p) for p in prefixes):
            for i, w in lst:
                acc[i] = acc.get(i, 0.0) + w
    return np.array([i for i, w in acc.items() if w > thresh], int)


def collections_defaultdict():
    return {}


def _vertex_mask(ob, bones, thresh=0.25):
    """Per-vertex summed weight of the given bone groups."""
    n = len(ob.data.vertices)
    m = np.zeros(n)
    ids = {vg.index for vg in ob.vertex_groups if any(vg.name.startswith(b) for b in bones)}
    for v in ob.data.vertices:
        for g in v.groups:
            if g.group in ids:
                m[v.index] += g.weight
    return m


def _keep_faces(ob, keep_v):
    """Delete faces whose vertices are not all in keep_v (bool array)."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    dead = [f for f in bm.faces if not all(keep_v[v.index] for v in f.verts)]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()


# ----------------------------------------------------------------------------- armature
def build_rig(name, B, coll):
    _, _, _, skel, _ = _base()
    J = {k: B[np.array(v)].mean(0) for k, v in skel["joints"].items()}
    arm = bpy.data.armatures.new(name + "_rig")
    rig = bpy.data.objects.new(name + "_rig", arm)
    core.link(rig, coll)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = {}
    for bname, b in skel["bones"].items():
        e = arm.edit_bones.new(bname)
        e.head = Vector(J[b["head"]])
        e.tail = Vector(J[b["tail"]])
        if (e.tail - e.head).length < 1e-4:
            e.tail = e.head + Vector((0, 0, 0.01))
        pl = skel["planes"].get(b.get("rotation_plane") or "")
        if pl:
            a, b2, c = (Vector(J[x]) for x in pl)
            nrm = (b2 - a).cross(c - b2)
            if nrm.length > 1e-6:
                e.align_roll(nrm.normalized())
        eb[bname] = e
    for bname, b in skel["bones"].items():
        if b["parent"]:
            eb[bname].parent = eb[b["parent"]]
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


def _order(rig):
    out, todo = [], [b for b in rig.data.bones if b.parent is None]
    while todo:
        b = todo.pop(0)
        out.append(b)
        todo.extend(b.children)
    return out


def pose(rig, spec, frame=None):
    """spec: {bone: [op, ...]} with ops in armature space, applied in hierarchy order
        ("aim", (x, y, z))           point the bone along a direction (minimal rotation)
        ("rot", "X"|"Y"|"Z"|vec, deg) rotate about an armature axis through the bone head (+X = tip forward/down)
        ("twist", deg)                roll about the bone's own (posed) axis
    Bones not in spec simply follow their parent.  Keys rotation if frame is given.
    """
    posed = {}
    for b in _order(rig):
        rest = b.matrix_local.copy()
        if b.parent:
            M = posed[b.parent.name] @ b.parent.matrix_local.inverted() @ rest
        else:
            M = rest.copy()
        for op in spec.get(b.name, []):
            h = M.to_translation()
            if op[0] == "aim":
                cur = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
                q = cur.rotation_difference(Vector(op[1]).normalized())
            elif op[0] == "rot":
                ax = {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}.get(op[1], op[1])
                q = Quaternion(Vector(ax).normalized(), math.radians(op[2]))
            elif op[0] == "twist":
                q = Quaternion((M.to_3x3() @ Vector((0, 1, 0))).normalized(), math.radians(op[1]))
            elif op[0] == "palm":  # roll about the bone axis so local palm axis faces op[1]
                axis = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
                loc_ax = Vector(op[2]) if len(op) > 2 else Vector((0, 0, 1))
                cur = M.to_3x3() @ loc_ax
                want = Vector(op[1])
                cur = (cur - axis * cur.dot(axis)).normalized()
                want = (want - axis * want.dot(axis)).normalized()
                ang = math.atan2(axis.dot(cur.cross(want)), cur.dot(want))
                q = Quaternion(axis, ang)
            elif op[0] == "local":  # rotate about the bone's own posed X / Z axis (finger curl, spread)
                ax = {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[op[1]]
                q = Quaternion((M.to_3x3() @ Vector(ax)).normalized(), math.radians(op[2]))
            else:
                continue
            R = q.to_matrix().to_4x4()
            M = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ M
        posed[b.name] = M
        pb = rig.pose.bones[b.name]
        pb.rotation_mode = "QUATERNION"
        if b.parent:
            rest_rel = b.parent.matrix_local.inverted() @ rest
            basis = rest_rel.inverted() @ posed[b.parent.name].inverted() @ M
        else:
            basis = rest.inverted() @ M
        loc, rot, _ = basis.decompose()
        pb.rotation_quaternion = rot
        pb.location = loc if b.parent is None else Vector()
        if frame is not None:
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            if b.parent is None:
                pb.keyframe_insert("location", frame=frame)
    return posed


# ----------------------------------------------------------------------------- materials
def skin_mat(name="skin_brown", tone=(0.30, 0.15, 0.085), aged=False):
    m, n = core.new_mat(name)
    if n is None:
        return m
    b = core.bsdf_of(m)
    tex = n.add("ShaderNodeTexNoise", in_Scale=60.0, in_Detail=6.0)
    ramp = n.add("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*[c * 0.8 for c in tone], 1)
    ramp.color_ramp.elements[1].color = (*[c * 1.12 for c in tone], 1)
    n.link(tex.outputs["Fac"], ramp.inputs["Fac"])
    n.link(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.52
    b.inputs["Subsurface Weight"].default_value = 0.25
    b.inputs["Subsurface Radius"].default_value = (0.9, 0.35, 0.2)
    b.inputs["Subsurface Scale"].default_value = 0.012
    wr = n.add("ShaderNodeTexWave", wave_type="BANDS", in_Scale=180.0, in_Distortion=14.0, in_Detail=4.0)
    mixh = n.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    mixh.inputs[1].default_value = 0.6 if aged else 0.15
    n.link(wr.outputs["Fac"], mixh.inputs[0])
    n.link(tex.outputs["Fac"], mixh.inputs[2])
    bump = n.add("ShaderNodeBump", in_Strength=0.18 if aged else 0.08, in_Distance=0.002)
    n.link(mixh.outputs[0], bump.inputs["Height"])
    n.link(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def cloth_mat(name, color, rough=0.85, sheen=0.4, pattern=None, color2=None, scale=40.0, wrinkle=0.25, folds=0.0):
    """Cotton-like fabric.  pattern: None | 'check' | 'border' (saree border along low z) | 'stripe'."""
    m, n = core.new_mat(name)
    if n is None:
        return m
    b = core.bsdf_of(m)
    col = (*color, 1)
    if pattern and color2:
        tc = n.add("ShaderNodeTexCoord")
        if pattern == "check":
            t = n.add("ShaderNodeTexChecker", in_Scale=scale)
            t.inputs["Color1"].default_value = col
            t.inputs["Color2"].default_value = (*color2, 1)
            n.link(tc.outputs["Object"], t.inputs["Vector"])
            src = t.outputs["Color"]
        else:
            sep = n.add("ShaderNodeSeparateXYZ")
            n.link(tc.outputs["Object"], sep.inputs["Vector"])
            mx = n.add("ShaderNodeMix", data_type="RGBA")
            mx.inputs["A"].default_value = col
            mx.inputs["B"].default_value = (*color2, 1)
            if pattern == "border":  # band near the hem (object z small)
                r = n.add("ShaderNodeMapRange", in_From_Min=0.16, in_From_Max=0.15, in_To_Min=0.0, in_To_Max=1.0)
                n.link(sep.outputs["Z"], r.inputs["Value"])
            else:
                w = n.add("ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", in_Scale=scale)
                n.link(tc.outputs["Object"], w.inputs["Vector"])
                r = n.add("ShaderNodeMath", operation="GREATER_THAN")
                r.inputs[1].default_value = 0.8
                n.link(w.outputs["Fac"], r.inputs[0])
            n.link(r.outputs[0], mx.inputs["Factor"])
            src = mx.outputs["Result"]
        n.link(src, b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Tint"].default_value = (1, 1, 1, 1)
    b.inputs["Specular IOR Level"].default_value = 0.25
    # weave + soft wrinkles
    weave = n.add("ShaderNodeTexNoise", in_Scale=900.0, in_Detail=2.0)
    wr = n.add("ShaderNodeTexNoise", in_Scale=9.0, in_Detail=3.0, in_Distortion=1.5)
    mix = n.add("ShaderNodeMath", operation="MULTIPLY_ADD")
    mix.inputs[1].default_value = 0.25
    n.link(weave.outputs["Fac"], mix.inputs[0])
    n.link(wr.outputs["Fac"], mix.inputs[2])
    height = mix.outputs[0]
    if folds:   # long soft folds that run down the fabric (draped cotton: dhoti, pyjama)
        tc2 = n.add("ShaderNodeTexCoord")
        mp2 = n.add("ShaderNodeMapping")
        mp2.inputs["Scale"].default_value = (16.0, 16.0, 2.2)
        n.link(tc2.outputs["Object"], mp2.inputs["Vector"])
        fz = n.add("ShaderNodeTexNoise", in_Scale=1.0, in_Detail=2.0, in_Distortion=0.6)
        n.link(mp2.outputs["Vector"], fz.inputs["Vector"])
        add = n.add("ShaderNodeMath", operation="MULTIPLY_ADD")
        add.inputs[1].default_value = folds
        n.link(fz.outputs["Fac"], add.inputs[0])
        n.link(height, add.inputs[2])
        height = add.outputs[0]
    bump = n.add("ShaderNodeBump", in_Strength=wrinkle, in_Distance=0.01)
    n.link(height, bump.inputs["Height"])
    n.link(bump.outputs["Normal"], b.inputs["Normal"])
    return m


# ----------------------------------------------------------------------------- outfits
TORSO = ("spine", "pelvis", "clavicle", "shoulder", "breast", "neck01", "root")
ARM_UP = ("upperarm",)
ARM_LO = ("lowerarm",)
LEG_UP = ("upperleg",)
LEG_LO = ("lowerleg",)


def _shell(name, B, rig, mat, coll, bones, offset, thresh=0.5, extra=None):
    ob = _piece(name, B, ["body"], mat, coll)
    m = _vertex_mask(ob, bones)
    if extra is not None:
        m = np.maximum(m, extra(ob))
    _keep_faces(ob, m > thresh)
    _push_normals(ob, offset)
    _finish_cloth(ob, rig)
    return ob


def _finish_cloth(ob, rig, solid=0.006, subd=1):
    mod = ob.modifiers.new("arm", "ARMATURE")
    mod.object = rig
    if solid:
        s = ob.modifiers.new("solid", "SOLIDIFY")
        s.thickness = solid
        s.offset = 1.0
    if subd:
        s = ob.modifiers.new("subd", "SUBSURF")
        s.levels = s.render_levels = subd


def _z_below(z):
    def f(ob):
        co = np.array([v.co.z for v in ob.data.vertices])
        return (co < z).astype(float)
    return f


def _flare(name, rig, coll, mat, top_z, bot_z, r_top, r_bot, center=(0, 0), squash=0.8, bone="pelvis.L",
           n=40, rows=10, sway=0.0, wrap_gap=0.0, B=None, margin=0.035, flare=0.06):
    """Loose tube (kurta skirt / saree pleats) rigidly weighted to the pelvis, wavy hem.  With B (rest body
    verts) the radius at each angle hugs the body's own outline at the top and falls straight/flared below,
    so legs and hips never poke through."""
    prof = None
    if B is not None:
        body_ids = np.unique(np.concatenate([np.array(f) for f, _ in _base()[2]["body"]]))
        ids = np.intersect1d(_bone_ids(("pelvis", "upperleg", "lowerleg", "spine01", "spine02", "root")), body_ids)
        Bs = B[ids]
        ang = np.arctan2(Bs[:, 1] - center[1], Bs[:, 0] - center[0])
        rad_v = np.hypot(Bs[:, 0] - center[0], Bs[:, 1] - center[1])
        bins = (((ang + math.pi) / (2 * math.pi) * n).astype(int) + n // 2) % n  # match loop angle 2*pi*i/n
        prof = np.zeros((rows + 1, n))
        for r in range(rows + 1):
            z = top_z + (bot_z - top_z) * r / rows
            band = np.abs(Bs[:, 2] - z) < 0.035
            for k in range(n):
                rr = rad_v[band & (bins == k)]
                prof[r, k] = rr.max() if len(rr) else 0.0
            # fill empty bins (between the legs) from neighbours
            if (prof[r] == 0).any():
                good = prof[r] > 0
                idx = np.arange(n)
                prof[r] = np.interp(idx, idx[good], prof[r][good], period=n) if good.any() else 0.15
        prof = np.maximum.accumulate(prof, axis=0)          # cloth falls straight down, never inward
        for r in range(rows + 1):                           # convex-ish hull around the angle
            prof[r] = np.maximum(prof[r], np.convolve(np.r_[prof[r][-3:], prof[r], prof[r][:3]], np.ones(7) / 7, "valid"))
    vs, fs = [], []
    for r in range(rows + 1):
        t = r / rows
        z = top_z + (bot_z - top_z) * t
        for i in range(n):
            a = 2 * math.pi * i / n
            fold = 1 + (0.06 * math.sin(a * 9) + 0.03 * math.sin(a * 17 + 1.3)) * t
            if prof is not None:
                rad = prof[r, i] + margin + flare * t ** 1.2
                x = center[0] + rad * fold * math.cos(a)
                y = center[1] + rad * fold * math.sin(a) + sway * t * t
            else:
                rad = r_top + (r_bot - r_top) * (t ** 0.8)
                x = center[0] + rad * fold * math.cos(a)
                y = center[1] + rad * squash * fold * math.sin(a) + sway * t * t
            vs.append((x, y, z - 0.012 * math.sin(a * 5) * t))
    for r in range(rows):
        for i in range(n):
            a, b = r * n + i, r * n + (i + 1) % n
            fs.append((a, b, b + n, a + n))
    ob = core.mesh_object(name, vs, fs, mat, coll, smooth=True)
    for bn, w in (("pelvis.L", 0.5), ("pelvis.R", 0.5)):
        vg = ob.vertex_groups.new(name=bn)
        vg.add(list(range(len(vs))), w, "REPLACE")
    _finish_cloth(ob, rig, solid=0.005, subd=1)
    return ob


def _bones_center(rig, names):
    return np.mean([rig.data.bones[nm].head_local[:] for nm in names], 0)


def _region(name, B, rig, mat, coll, bones, offset, zmin=-9.0, zmax=9.0, thresh=0.4, solid=0.006, ymin=-9.0,
            smooth=40):
    """Body faces weighted to `bones` and between zmin..zmax (rest pose), pushed out by `offset`, then relaxed
    (laplacian, volume preserving) so muscles/toes vanish under the fabric."""
    ob = _piece(name, B, ["body"], mat, coll)
    if bones == "LOWER":  # everything but arms/hands/head in the z band (closes the crotch)
        m = 1.0 - _vertex_mask(ob, ("upperarm", "lowerarm", "wrist", "finger", "metacarpal", "head", "neck",
                                    "jaw", "eye", "clavicle", "shoulder"))
    else:
        m = _vertex_mask(ob, bones)
    co = np.array([v.co[:] for v in ob.data.vertices])
    keep = (m > thresh) & (co[:, 2] > zmin) & (co[:, 2] < zmax) & (co[:, 1] > ymin)
    _keep_faces(ob, keep)
    _smooth_boundary(ob, 8)           # straight hems and necklines, not stair-steps
    if callable(offset):
        offset = offset(np.array([v.co[:] for v in ob.data.vertices]))
    _push_normals(ob, offset)
    if smooth:
        _relax(ob, smooth)
    _finish_cloth(ob, rig, solid=solid)
    return ob


ALL = ("spine", "pelvis", "clavicle", "shoulder", "breast", "neck", "root", "upperarm", "lowerarm",
       "upperleg", "lowerleg", "foot", "toe")


def outfit(kind, B, rig, coll, style, colors):
    obs = []
    c = colors
    bn = rig.data.bones
    z_hip = bn["upperleg01.L"].head_local.z
    z_knee = bn["lowerleg01.L"].head_local.z
    z_ank = bn["foot.L"].head_local.z
    z_neck = bn["neck01"].head_local.z
    z_elb = bn["lowerarm01.L"].head_local.z
    cx, cy, _ = _bones_center(rig, ["upperleg01.L", "upperleg01.R"])
    torso = ("spine", "pelvis", "clavicle", "shoulder", "breast", "neck01", "root", "upperarm")
    shoe = cloth_mat("leather_black", (0.012, 0.011, 0.01), rough=0.35, sheen=0.0, wrinkle=0.05)
    chappal = cloth_mat("chappal_brown", (0.09, 0.045, 0.02), rough=0.6, sheen=0.0, wrinkle=0.05)
    if style in ("kurta_dhoti", "kurta_pyjama", "shirt_trousers", "uniform", "khaki"):
        long_sleeve = style in ("uniform", "khaki", "shirt_trousers")
        bones = torso + (("lowerarm",) if long_sleeve else ())
        zlo = z_hip + 0.03 if style not in ("kurta_dhoti", "kurta_pyjama") else z_hip - 0.06
        # sleeves end above the wrist / at the elbow
        top = _region("top", B, rig, c["top"], coll, bones + ("upperleg",), 0.022,
                      zmin=zlo, zmax=z_neck + 0.03, thresh=0.35)
        if not long_sleeve:
            _trim_arms(top, rig, "lowerarm01", 0.35)
        else:
            _trim_arms(top, rig, "wrist", 0.0, keep_frac=0.82)
        obs.append(top)
        if style in ("kurta_dhoti", "kurta_pyjama"):
            obs.append(_flare("kurta_skirt", rig, coll, c["top"], z_hip + 0.12, z_knee + 0.0,
                              0.215, 0.26, center=(cx, cy + 0.01), squash=0.8, B=B, margin=0.024, flare=0.05))
        if style == "kurta_dhoti":  # wrapped between the legs: loose leg shell to mid-calf
            def _loose(co, z0=z_hip - 0.05, z1=z_knee - 0.05):
                return 0.03 + 0.028 * np.clip((z0 - co[:, 2]) / (z0 - z1), 0, 1)
            dh = _region("dhoti", B, rig, c["bottom"], coll, "LOWER",
                         _loose, zmin=z_ank + 0.12, zmax=z_hip + 0.0, thresh=0.5, smooth=60)
            # real folds in the silhouette: long soft ridges running down the leg, deeper below the knee
            from mathutils import noise as _nz, Vector as _V
            co = np.array([v.co[:] for v in dh.data.vertices])
            deep = 0.4 + 0.6 * np.clip((z_hip - co[:, 2]) / (z_hip - z_knee), 0, 1.4)
            fold = np.array([_nz.noise(_V((x * 22.0, y * 22.0, z * 2.6))) for x, y, z in co])
            _push_normals(dh, 0.011 * fold * deep)
            obs.append(dh)
            pl = _pleats(rig, coll, c["bottom"], (cx, cy), z_hip - 0.02, z_knee - 0.06, B, width=0.17, rows=14, n=36)
            pl.name = "dhoti_pleats"
            _legs_weight(pl, rig, z_hip - 0.02, z_knee - 0.06)
            obs.append(pl)
            obs.append(_region("chappal", B, rig, chappal, coll, ("foot", "toe"), 0.004,
                               zmax=0.035, thresh=0.3, solid=0.012))
        else:
            loose = 0.018 if style == "kurta_pyjama" else (0.036 if style == "khaki" else 0.028)
            obs.append(_region("trousers", B, rig, c["bottom"], coll, "LOWER", loose,
                               zmin=z_ank + 0.03, zmax=z_hip + (0.0 if style == "kurta_pyjama" else 0.16),
                               thresh=0.5))
            if style == "kurta_pyjama":
                obs.append(_region("chappal", B, rig, chappal, coll, ("foot", "toe"), 0.004,
                                   zmax=0.035, thresh=0.3, solid=0.012))
            else:
                obs.append(_region("shoes", B, rig, shoe, coll, ("foot", "toe", "lowerleg"), 0.012,
                                   zmax=z_ank + 0.05, thresh=0.3, solid=0.004))
    if style == "nauvari":
        blouse = _region("blouse", B, rig, c["blouse"], coll, torso, 0.012,
                         zmin=z_hip + 0.2, zmax=z_neck + 0.01, thresh=0.4)
        _trim_arms(blouse, rig, "upperarm02", 0.5)
        obs.append(blouse)
        # nauvari: nine-yard saree tucked between the legs (loose leg shell) + pleats in front + pallu
        obs.append(_region("saree_lower", B, rig, c["saree"], coll, "LOWER",
                           0.04, zmin=z_ank + 0.1, zmax=z_hip + 0.24, thresh=0.5))
        obs.append(_pleats(rig, coll, c["saree"], (cx, cy), z_hip + 0.2, z_knee - 0.12, B))
        obs.append(_pallu(rig, coll, c["saree"], B))
        obs.append(_region("chappal", B, rig, chappal, coll, ("foot", "toe"), 0.004,
                           zmax=0.035, thresh=0.3, solid=0.012))
    if style == "kurta_dhoti" and c.get("cap"):
        obs.append(_topi(rig, coll, c["cap"]))
    if style == "uniform" and c.get("cap"):
        obs.append(_peak_cap(rig, coll, c["cap"]))
    return obs


def _pleats(rig, coll, mat, center, top_z, bot_z, B, width=0.24, rows=12, n=40):
    """Front pleat fan of a nauvari: a corrugated panel hanging from the navel between the legs."""
    sel = B[(B[:, 2] > bot_z) & (B[:, 2] < top_z) & (np.abs(B[:, 0] - center[0]) < width / 2)]
    front = sel[:, 1].min() if len(sel) else center[1] - 0.15
    vs, fs = [], []
    for r in range(rows + 1):
        t = r / rows
        z = top_z + (bot_z - top_z) * t
        w = width * (0.55 + 0.45 * t)
        for i in range(n + 1):
            u = i / n - 0.5
            y = front - 0.05 - 0.008 * math.cos(u * math.pi * 10) * (0.5 + t) - 0.03 * t
            vs.append((center[0] + u * w, y, z))
    for r in range(rows):
        for i in range(n):
            a = r * (n + 1) + i
            fs.append((a, a + 1, a + n + 2, a + n + 1))
    ob = core.mesh_object("saree_pleats", vs, fs, mat, coll, smooth=True)
    for bn in ("pelvis.L", "pelvis.R"):
        ob.vertex_groups.new(name=bn).add(list(range(len(vs))), 0.5, "REPLACE")
    _finish_cloth(ob, rig, solid=0.004, subd=1)
    return ob


def _legs_weight(ob, rig, top_z, bot_z):
    for vg in list(ob.vertex_groups):
        ob.vertex_groups.remove(vg)
    g = {k: ob.vertex_groups.new(name=k) for k in ("pelvis.L", "pelvis.R", "upperleg01.L", "upperleg01.R")}
    for v in ob.data.vertices:
        t = min(1.0, max(0.0, (top_z - v.co.z) / (top_z - bot_z)))
        for k in ("pelvis.L", "pelvis.R"):
            g[k].add([v.index], 0.5 * (1 - t) + 1e-4, "REPLACE")
        for k in ("upperleg01.L", "upperleg01.R"):
            g[k].add([v.index], 0.5 * t + 1e-4, "REPLACE")


def _trim_arms(ob, rig, bone_prefix, thresh, keep_frac=None):
    """Remove sleeve faces beyond a bone: weight of bone_prefix* > thresh, or (keep_frac) past a fraction
    of the forearm length."""
    co = np.array([v.co[:] for v in ob.data.vertices])
    kill = np.zeros(len(co), bool)
    if keep_frac is None:
        kill = _vertex_mask(ob, (bone_prefix,)) > thresh
    else:
        for sd in ("L", "R"):
            b = rig.data.bones["lowerarm01." + sd]
            h = np.array(b.head_local[:])
            t = np.array(rig.data.bones["wrist." + sd].head_local[:])
            d = t - h
            u = ((co - h) @ d) / (d @ d)
            near = np.linalg.norm(co - (h + np.clip(u, 0, 1)[:, None] * d), axis=1) < 0.09
            kill |= near & (u > keep_frac)
    _keep_faces(ob, ~kill)


def _head_frame(rig):
    hb = rig.data.bones["head"]
    h, t = hb.head_local, hb.tail_local
    return h, t


def _attach(ob, rig, bone):
    ob.parent = rig
    ob.parent_type = "BONE"
    ob.parent_bone = bone
    # keep world placement: bone parenting puts origin at bone tail
    # child is built in armature (rest) space; this inverse makes it ride the posed bone wherever the rig is
    pb = rig.data.bones[bone]
    M = pb.matrix_local @ Matrix.Translation((0, pb.length, 0))
    ob.matrix_parent_inverse = M.inverted()


def _topi(rig, coll, mat):
    """White Gandhi topi: boat-shaped cap, long axis front-back."""
    h, t = _head_frame(rig)
    top = t.z
    cz = top - 0.05
    vs, fs = [], []
    n, rows = 32, 6
    for r in range(rows + 1):
        u = r / rows
        for i in range(n):
            a = 2 * math.pi * i / n
            rx, ry = 0.084 * (1 - 0.7 * u ** 1.5), 0.104 * (1 - 0.12 * u)
            x = t.x + rx * math.cos(a)
            y = t.y + 0.005 + ry * math.sin(a)
            vs.append((x, y, cz + (0.058 + 0.008 * math.sin(a) ** 2) * u))
    for r in range(rows):
        for i in range(n):
            a, b = r * n + i, r * n + (i + 1) % n
            fs.append((a, b, b + n, a + n))
    ob = core.mesh_object("topi", vs, fs, mat, coll, smooth=True)
    s = ob.modifiers.new("solid", "SOLIDIFY")
    s.thickness = 0.004
    _attach(ob, rig, "head")
    return ob


def _peak_cap(rig, coll, mat):
    """Peaked uniform cap: dark band, wider white crown with a soft top, black visor (no badge or logo)."""
    h, t = _head_frame(rig)
    band_m = core.simple("cap_band_navy", (0.012, 0.014, 0.03), 0.6)
    visor_m = core.simple("cap_peak_black", (0.008, 0.008, 0.01), 0.18, coat=0.6)
    z0 = t.z - 0.055
    band = core.prim("cyl", "cap_band", loc=(t.x, t.y + 0.008, z0), scale=(0.096, 0.104, 0.024), mat=band_m,
                     coll=coll, vertices=40)
    crown = core.prim("sphere", "cap_crown", loc=(t.x, t.y + 0.018, z0 + 0.042), scale=(0.118, 0.13, 0.03),
                      mat=mat, coll=coll, segments=40, ring_count=16)
    crown.data.shade_smooth()
    band.data.shade_smooth()
    visor = core.prim("sphere", "cap_visor", loc=(t.x, t.y - 0.098, z0 - 0.018), rot=(math.radians(-18), 0, 0),
                      scale=(0.085, 0.05, 0.006), mat=visor_m, coll=coll, segments=32, ring_count=12)
    visor.data.shade_smooth()
    for o in (band, crown, visor):
        _attach(o, rig, "head")
    return crown


def loose_cap(coll, loc, yaw_deg=0.0, tilt_deg=0.0, mat=None):
    """The same peaked cap as _peak_cap, as a free prop (resting on a desk): loc = bottom centre of the band."""
    mat = mat or cloth_mat("cap_white_prop", (0.65, 0.65, 0.63))
    band_m = core.simple("cap_band_navy", (0.012, 0.014, 0.03), 0.6)
    visor_m = core.simple("cap_peak_black", (0.008, 0.008, 0.01), 0.18, coat=0.6)
    root = bpy.data.objects.new("cap_prop", None)
    core.link(root, coll)
    band = core.prim("cyl", "capP_band", loc=(0, 0.008, 0.024), scale=(0.096, 0.104, 0.024), mat=band_m,
                     coll=coll, vertices=40)
    crown = core.prim("sphere", "capP_crown", loc=(0, 0.018, 0.066), scale=(0.118, 0.13, 0.03), mat=mat,
                      coll=coll, segments=40, ring_count=16)
    visor = core.prim("sphere", "capP_visor", loc=(0, -0.098, 0.006), rot=(math.radians(-12), 0, 0),
                      scale=(0.085, 0.05, 0.006), mat=visor_m, coll=coll, segments=32, ring_count=12)
    for o in (band, crown, visor):
        o.data.shade_smooth()
        o.parent = root
    root.location = loc
    root.rotation_euler = (math.radians(tilt_deg), 0, math.radians(yaw_deg))
    return root


def _pallu(rig, coll, mat, B=None):
    """Saree end worn the elderly Marathi way: over the head like a shawl (face left open), down over the
    shoulders and upper back, with a diagonal band across the chest from the left shoulder to the right waist.
    Cut from the body surface so it always fits, pushed out over the blouse and relaxed."""
    h, t = _head_frame(rig)
    L = t.z - h.z
    bn = rig.data.bones
    sh_l, hip_r = bn["upperarm01.L"].head_local, bn["upperleg01.R"].head_local
    sh_z = sh_l.z
    ob = _piece("pallu", B, ["body"], mat, coll)
    co = np.array([v.co[:] for v in ob.data.vertices])
    FACE = ("head", "jaw", "oris", "levator", "risorius", "orbicularis", "oculi", "temporalis", "special",
            "eye", "tongue")
    mh = _vertex_mask(ob, ("head",))
    mface = _vertex_mask(ob, FACE)
    marm = _vertex_mask(ob, ("lowerarm", "wrist", "finger", "metacarpal"))
    back = np.clip((co[:, 1] - (t.y - 0.06)) / 0.1, 0, 1)
    # head: crown + back of head, forehead hairline a little lower than hair would be
    head_keep = (mface > 0.5) & (co[:, 2] > h.z + L * (0.62 - 0.62 * back)) & ((back > 0.05) | (co[:, 2] > h.z + 0.6 * L))
    # shoulders / upper back shawl
    shawl = (mface <= 0.3) & (marm < 0.3) & (co[:, 2] > sh_z - 0.05 - 0.22 * back) & (co[:, 2] < h.z + 0.03)
    # front band: distance to the line left shoulder -> right waist in the x-z plane, front half only
    p0 = np.array([sh_l.x - 0.03, sh_z + 0.03])
    p1 = np.array([hip_r.x - 0.02, hip_r.z + 0.16])
    d = p1 - p0
    q = co[:, [0, 2]] - p0
    u = np.clip(q @ d / (d @ d), 0, 1)
    dist = np.linalg.norm(q - u[:, None] * d, axis=1)
    yc = 0.5 * (co[:, 1].min() + co[:, 1].max())
    band = (dist < 0.06 + 0.04 * u) & (marm < 0.3) & (co[:, 2] > hip_r.z + 0.08) & (co[:, 1] < yc) \
        & (mface <= 0.3)
    _keep_faces(ob, head_keep | shawl | band)
    _push_normals(ob, 0.022)
    _relax(ob, 25)
    _finish_cloth(ob, rig, solid=0.004, subd=1)
    return ob


def hair_mat(name, color):
    m, n = core.new_mat(name)
    if n is None:
        return m
    b = core.bsdf_of(m)
    tc = n.add("ShaderNodeTexCoord")
    mp = n.add("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (260.0, 260.0, 8.0)  # strands run roughly vertical / back
    n.link(tc.outputs["Object"], mp.inputs["Vector"])
    nz = n.add("ShaderNodeTexNoise", in_Scale=1.0, in_Detail=4.0)
    n.link(mp.outputs["Vector"], nz.inputs["Vector"])
    ramp = n.add("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*[x * 0.6 for x in color], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, x * 1.5) for x in color], 1)
    n.link(nz.outputs["Fac"], ramp.inputs["Fac"])
    n.link(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.58
    b.inputs["Specular IOR Level"].default_value = 0.4
    bump = n.add("ShaderNodeBump", in_Strength=0.85, in_Distance=0.003)
    n.link(nz.outputs["Fac"], bump.inputs["Height"])
    n.link(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def _smooth_boundary(ob, iters=30, center=None):
    """Straighten the stair-stepped open edge left by a face cut: smooth the boundary loop along itself,
    keeping each vertex at its distance from `center` so it stays on the surface."""
    import collections
    me = ob.data
    cnt = collections.Counter()
    for poly in me.polygons:
        vs = list(poly.vertices)
        for k in range(len(vs)):
            cnt[tuple(sorted((vs[k], vs[(k + 1) % len(vs)])))] += 1
    nb = collections.defaultdict(list)
    for (i, j), c in cnt.items():
        if c == 1:
            nb[i].append(j)
            nb[j].append(i)
    idx = [i for i, l in nb.items() if len(l) == 2]
    if not idx:
        return
    co = np.array([v.co[:] for v in me.vertices])
    a = np.array([nb[i][0] for i in idx]); b = np.array([nb[i][1] for i in idx]); idx = np.array(idx)
    if center is not None:
        c0 = np.asarray(center)
        r0 = np.linalg.norm(co[idx] - c0, axis=1)
    for k in range(2 * iters):          # Taubin: alternate shrink/inflate so the outline keeps its shape
        lam = 0.5 if k % 2 == 0 else -0.53
        new = co[idx] + lam * (0.5 * (co[a] + co[b]) - co[idx])
        if center is None:
            co[idx] = new
        else:
            d = new - c0
            co[idx] = c0 + d * (r0 / np.linalg.norm(d, axis=1))[:, None]
    me.vertices.foreach_set("co", co.ravel())
    me.update()


def hair(rig, B, coll, style="short", color=(0.012, 0.01, 0.009)):
    """Scalp cap cut from the head with a hairline; 'bun' adds a knot at the back (women)."""
    mat = hair_mat("hair_" + style, color)
    h, t = _head_frame(rig)
    L = t.z - h.z
    ob = _piece("hair", B, ["body"], mat, coll, uv=False)
    m = _vertex_mask(ob, ("head",))
    co = np.array([v.co[:] for v in ob.data.vertices])
    # hairline by direction around the head: forehead high, curving up over the ears, down to the nape
    hv = co[m > 0.6]
    cy = 0.5 * (hv[:, 1].min() + hv[:, 1].max())
    az = np.degrees(np.arctan2(np.abs(co[:, 0] - t.x), -(co[:, 1] - cy)))     # 0 = front, 180 = back
    f = 0.5 * (1 + np.cos(np.radians(az)))
    ear = np.exp(-((az - 98.0) / 22.0) ** 2)
    zline = h.z + L * (0.06 + 0.6 * f ** 1.6 + 0.28 * ear)
    back = az > 110
    mn = _vertex_mask(ob, ("neck",))      # the lower back of the skull is weighted to the neck bones
    _keep_faces(ob, ((m > 0.6) | ((mn > 0.25) & back)) & (co[:, 2] > zline))
    _smooth_boundary(ob, 10, center=(t.x, t.y, h.z + 0.55 * L))
    thick = 0.006 if style != "bun" else 0.004
    _push_normals(ob, thick)
    ob.modifiers.new("arm", "ARMATURE").object = rig
    s = ob.modifiers.new("subd", "SUBSURF")
    s.levels = s.render_levels = 1
    if style == "bun":
        bun = core.prim("sphere", "hair_bun", loc=(t.x, t.y + 0.095, h.z + 0.45 * L), scale=(0.042, 0.036, 0.036),
                        mat=mat, coll=coll)
        _attach(bun, rig, "head")
    return ob


def bangles(rig, coll, side="R", n=6, color=(0.02, 0.25, 0.06)):
    """Glass bangles on the wrist (worn by married Marathi women): thin tori parented to the forearm."""
    glass = core.new_mat("bangle_glass_green")[0]
    b = core.bsdf_of(glass)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.8
    gold = core.simple("bangle_gold", (0.8, 0.55, 0.2), 0.25, metal=1.0)
    la = rig.data.bones[f"lowerarm02.{side}"]
    w = rig.data.bones[f"wrist.{side}"].head_local
    ax = (w - la.head_local).normalized()
    out = []
    for i in range(n):
        p = w - ax * (0.008 + 0.007 * i)
        t = core.prim("torus", f"bangle_{side}{i}", loc=p, mat=gold if i in (0, n - 1) else glass, coll=coll,
                      major_radius=0.036, minor_radius=0.0028, major_segments=32, minor_segments=8)
        t.rotation_mode = "QUATERNION"
        t.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(ax)
        _attach(t, rig, f"lowerarm02.{side}")
        out.append(t)
    return out


# ----------------------------------------------------------------------------- props
def cane(rig, coll, side="R", length=1.0):
    """Blind person's walking stick held in the hand; parented to the hand bone."""
    hand = rig.data.bones["wrist." + side]
    p = hand.tail_local
    mat = core.simple("cane_bamboo", (0.25, 0.16, 0.07), 0.55)
    st = core.prim("cyl", "cane", loc=(p.x, p.y - 0.02, p.z - length / 2 + 0.03), scale=(0.011, 0.011, length / 2),
                   mat=mat, coll=coll, vertices=12)
    _attach(st, rig, "wrist." + side)
    return st


# ----------------------------------------------------------------------------- poses
def _side(spec, side):
    out = {}
    for k, v in spec.items():
        k2 = k.replace("_S", "." + side)
        ops = []
        for op in v:
            if side == "R" and op[0] in ("aim",):
                ops.append(("aim", (-op[1][0], op[1][1], op[1][2])))
            elif side == "R" and op[0] == "rot" and op[1] in ("Y", "Z"):
                ops.append(("rot", op[1], -op[2]))
            elif side == "R" and op[0] == "twist":
                ops.append(("twist", -op[1]))
            else:
                ops.append(op)
        out[k2] = ops
    return out


def hand(side="R", curl=0.35, thumb=0.3, spread=0.0, axis="Z"):
    """Finger pose: curl 0 = flat, 1 = fist (per joint ~ 30/45/40 deg).  Returns a spec dict.
    The finger bones' local Z runs along the knuckle line, so flexion is a negative local-Z turn (measured:
    fingertips then move toward the palm on both hands); local X is the sideways splay."""
    sg = -1.0 if axis == "Z" else 1.0
    out = {}
    for f in range(2, 6):
        k = curl * (1.0 + 0.12 * (f - 2))
        for j, base in ((1, 32), (2, 48), (3, 38)):
            ops = [("local", axis, sg * base * k)]
            if j == 1 and spread:
                ops.append(("local", "X", spread * (f - 3.5) * 6))
            out[f"finger{f}-{j}.{side}"] = ops
    for j, base in ((1, 18), (2, 25), (3, 25)):
        out[f"finger1-{j}.{side}"] = [("local", axis, sg * base * thumb)]
    return out


ARM_DOWN = {"upperarm01_S": [("aim", (0.18, 0.02, -1))], "lowerarm01_S": [("aim", (0.08, -0.12, -1))]}


def preset(name, **kw):
    """Named poses (armature space; character faces -Y)."""
    P = {}
    P.update(_side(ARM_DOWN, "L"))
    P.update(_side(ARM_DOWN, "R"))
    if name == "stand":
        pass
    elif name == "stoop":  # elderly standing, slight forward bend
        P["spine04"] = [("rot", "X", 6)]      # +X about an armature axis tips forward/down (faces -Y)
        P["spine02"] = [("rot", "X", 5)]
        P["neck01"] = [("rot", "X", 8)]
    elif name == "cane_walk":  # step + cane in right hand forward
        st = kw.get("phase", 0.0)
        s = math.sin(st * 2 * math.pi)
        P["spine04"] = [("rot", "X", 7)]
        P["neck01"] = [("rot", "X", 6)]
        for sd, sg in (("L", 1), ("R", -1)):
            a = math.radians(14 * s * sg)
            P[f"upperleg02.{sd}"] = [("aim", (0.04 * sg, -math.tan(a), -1))]
            P[f"lowerleg01.{sd}"] = [("aim", (0.01 * sg, -math.tan(a) + max(0.0, -a) * 1.4 + 0.08, -1))]
        P["upperarm01.R"] = [("aim", (-0.15, -0.45, -1))]
        P["lowerarm01.R"] = [("aim", (-0.05, -0.9, -0.6))]
        P["upperarm01.L"] = [("aim", (0.2, 0.08 * s, -1))]
    elif name == "walk":  # plain walk cycle pose at phase 0..1
        st = kw.get("phase", 0.0)
        sw = math.sin(st * 2 * math.pi)
        for sd, sg in (("L", 1), ("R", -1)):
            a = math.radians(20 * sw * sg)          # >0: leg forward (-Y)
            P[f"upperleg02.{sd}"] = [("aim", (0.035 * sg, -math.tan(a), -1))]
            trail = max(0.0, -a) * 1.6 + 0.06
            P[f"lowerleg01.{sd}"] = [("aim", (0.01 * sg, -math.tan(a) + trail, -1))]
            P[f"foot.{sd}"] = [("aim", (0.08 * sg, -1, -0.25 - 0.5 * max(0.0, -a)))]
        P["upperarm01.L"] = [("aim", (0.15, 0.3 * sw, -1))]
        P["upperarm01.R"] = [("aim", (-0.15, -0.3 * sw, -1))]
        P["spine04"] = [("rot", "Z", 4 * sw)]
        if kw.get("torch"):
            P["upperarm01.R"] = [("aim", (-0.12, -0.45, -1))]
            P["lowerarm01.R"] = [("aim", (-0.02, -1, -0.35))]
            P["wrist.R"] = [("aim", (0.0, -0.8, -0.6))]
            P["head"] = [("rot", "X", 12)]
    elif name == "reach_hand":  # arm forward, palm open, searching (blind) — side given by kw
        sd = kw.get("side", "R")
        sg = -1 if sd == "R" else 1
        P[f"upperarm01.{sd}"] = [("aim", (0.15 * sg, -0.85, -0.45))]
        P[f"lowerarm01.{sd}"] = [("aim", (0.05 * sg, -1, -0.12))]
        P["spine04"] = [("rot", "X", 5)]
    elif name == "sit_bench":
        P["upperleg02.L"] = [("aim", (0.05, -1, 0.02))]
        P["upperleg02.R"] = [("aim", (-0.05, -1, 0.02))]
        P["lowerleg01.L"] = [("aim", (0.02, -0.12, -1))]
        P["lowerleg01.R"] = [("aim", (-0.02, -0.12, -1))]
        P["upperarm01.L"] = [("aim", (0.12, -0.35, -1))]
        P["upperarm01.R"] = [("aim", (-0.12, -0.35, -1))]
        P["lowerarm01.L"] = [("aim", (-0.1, -1, -0.25))]
        P["lowerarm01.R"] = [("aim", (0.1, -1, -0.25))]
        P["spine04"] = [("rot", "X", 4)]
    elif name == "kneel":  # right knee down, left foot planted forward (use with person(seat=ground + 0.30))
        P["upperleg02.L"] = [("aim", (0.06, -1, 0.22))]
        P["lowerleg01.L"] = [("aim", (0.0, 0.08, -1))]
        P["foot.L"] = [("aim", (0.0, -1, -0.2))]
        P["upperleg02.R"] = [("aim", (-0.05, 0.12, -1))]
        P["lowerleg01.R"] = [("aim", (0.0, 1, -0.12))]
        P["foot.R"] = [("aim", (0.0, 0.3, -1))]
        P["spine04"] = [("rot", "X", 8)]
    elif name == "salute_wave":  # lantern/flag raise for station staff
        P["upperarm01.R"] = [("aim", (-0.6, -0.15, 0.75))]
        P["lowerarm01.R"] = [("aim", (-0.2, -0.1, 1))]
    elif name == "arm_round_shoulder":  # friends side by side, arm on next one's shoulder (left arm)
        P["upperarm01.L"] = [("aim", (0.85, 0.15, 0.25))]
        P["lowerarm01.L"] = [("aim", (1, 0.3, -0.25))]
    elif name == "hold_lantern":
        P["upperarm01.R"] = [("aim", (-0.25, -0.3, -1))]
        P["lowerarm01.R"] = [("aim", (-0.05, -1, 0.15))]
    for sd in ("L", "R"):
        P.update(hand(sd, kw.get("curl_" + sd, 0.28), 0.25))
    for k, v in kw.get("extra", {}).items():
        P[k] = v
    return P


# ----------------------------------------------------------------------------- top level
STYLE = {
    "vatsalabai": ("old_woman", "nauvari", "bun"),
    "ganpatrao": ("old_man", "kurta_dhoti", "grey"),
    "aditya": ("man", "uniform", "short"),
    "bapurao": ("stout_man", "khaki", "grey"),
    "madhav": ("man", "uniform", "short"),
    "nilesh": ("young_man", "shirt_trousers", "short"),
    "prakash": ("lean_man", "shirt_trousers", "short"),
    "sameer": ("young_man", "kurta_pyjama", "short"),
    "postman": ("lean_man", "khaki", "short"),
}


def default_colors(who):
    W = cloth_mat
    if who == "vatsalabai":
        return {"saree": W("saree_green", (0.03, 0.12, 0.05), pattern="border", color2=(0.35, 0.06, 0.02)),
                "blouse": W("blouse_maroon", (0.18, 0.02, 0.03))}
    if who == "ganpatrao":
        return {"top": W("kurta_white", (0.5, 0.48, 0.43), folds=0.25), "bottom": W("dhoti_offwhite", (0.44, 0.41, 0.34), wrinkle=0.5, folds=0.6),
                "cap": W("topi_white", (0.72, 0.71, 0.68), sheen=0.2)}
    if who in ("aditya", "madhav"):
        return {"top": W("uniform_white", (0.55, 0.55, 0.53)), "bottom": W("uniform_navy", (0.02, 0.025, 0.05)),
                "cap": W("cap_white", (0.65, 0.65, 0.63))}
    if who == "bapurao":
        return {"top": W("khaki", (0.27, 0.21, 0.115)), "bottom": W("khaki_dark", (0.12, 0.095, 0.055))}
    if who == "postman":   # lighter, greener khaki than Bapurao's railway issue
        return {"top": W("khaki_post", (0.2, 0.16, 0.075)), "bottom": W("khaki_post_dark", (0.11, 0.09, 0.05))}
    if who == "nilesh":
        return {"top": W("shirt_check", (0.05, 0.09, 0.2), pattern="check", color2=(0.13, 0.15, 0.2), scale=170),
                "bottom": W("jeans", (0.03, 0.04, 0.07))}
    if who == "prakash":
        return {"top": W("shirt_ochre", (0.32, 0.17, 0.04)), "bottom": W("trouser_grey", (0.06, 0.06, 0.06))}
    if who == "sameer":
        return {"top": W("kurta_saffron", (0.55, 0.18, 0.03)), "bottom": W("pyjama_white", (0.6, 0.58, 0.52))}
    return {}


def person(who, loc=(0, 0, 0), yaw=0.0, pose_spec=None, coll=None, skin_tone=None, with_cane=False, frame=None,
           ik=None, seat=None):
    """ik: list of (side, target_world, pole, hand_dir) arm targets solved after placement.
    seat: world z of a seat top; the rig is lowered so the hip joints sit just above it (use with sit poses)."""
    kind, style, hair_style = STYLE[who]
    coll = coll or core.collection("PEOPLE")
    cname, k = "person_" + who, 1
    while bpy.data.collections.get(cname):
        k += 1
        cname = f"person_{who}_{k}"
    pc = core.collection(cname, coll)
    B = body_verts(kind)
    rig = build_rig(who, B, pc)
    tone = skin_tone or {"old_woman": (0.26, 0.13, 0.075), "old_man": (0.24, 0.12, 0.07)}.get(kind, (0.30, 0.15, 0.085))
    aged = kind.startswith("old") or who == "bapurao"     # the pointsman's hands are weathered too
    body = _piece(who + "_body", B, ["body"], skin_mat("skin_" + kind + ("_aged" if aged else ""), tone, aged=aged), pc)
    body.modifiers.new("arm", "ARMATURE").object = rig
    sub = body.modifiers.new("subd", "SUBSURF")
    sub.levels, sub.render_levels = 0, 1
    for ob in outfit(kind, B, rig, pc, style, default_colors(who)):
        if ob.parent is None:
            ob.parent = rig
    if style != "nauvari":
        h = hair(rig, B, pc, hair_style, (0.2, 0.19, 0.18) if hair_style == "grey" else (0.012, 0.01, 0.009))
        h.parent = rig
    else:
        hair(rig, B, pc, "bun").parent = rig
    if with_cane:
        cane(rig, pc, "R")
    if style == "nauvari":
        for sd in ("L", "R"):
            bangles(rig, pc, sd)
    for ob in pc.objects:
        if ob.parent is None and ob is not rig:
            ob.parent = rig
    if seat is not None:
        hipz = rig.data.bones["upperleg02.L"].head_local.z
        loc = (loc[0], loc[1], seat - hipz + 0.085)
    rig.location = loc
    rig.rotation_euler = (0, 0, math.radians(yaw))
    bpy.context.view_layer.update()
    spec = dict(pose_spec or {})
    for item in (ik or []):
        side, tgt, pole_, hdir = item[:4]
        kw = item[4] if len(item) > 4 else {}
        spec = ik_arm(rig, spec, side, tgt, pole_ or (0.0, 1.0, -0.4), hdir, **kw)
    if spec:
        pose(rig, spec, frame)
    return {"rig": rig, "body": body, "coll": pc, "B": B}


# ----------------------------------------------------------------------------- IK helpers
def palm_dir(side, hand_dir, want):
    """The `palm` argument for ik_arm (with the default palm_axis) that turns the palm to face `want` (world).
    Measured from the knuckle line: the right palm faces the vector passed, the left faces its opposite."""
    d = Vector(hand_dir).normalized()
    w = Vector(want)
    w = (w - d * w.dot(d)).normalized()
    return tuple(w if side == "R" else -w)


def ik_arm(rig, spec, side, target_world, pole=(0.0, 1.0, -0.4), hand_dir=None, palm=None, palm_axis=(0, 0, 1),
           palm_target=True):
    """Two-bone IK for the arm: returns spec with upperarm01/lowerarm01 aims so that the wrist reaches
    target_world (clamped to arm length).  pole: armature-space direction the elbow bends toward
    (default: back and down).  hand_dir: optional armature-space direction for the hand bone."""
    posed = pose(rig, spec)  # current spine/clavicle state
    Mi = rig.matrix_world.inverted()
    T = Mi @ Vector(target_world)
    R3 = Mi.to_3x3().normalized()  # world -> armature directions (pole, hand_dir and palm are world space)
    pole = tuple(R3 @ Vector(pole))
    if hand_dir is not None:
        hand_dir = tuple(R3 @ Vector(hand_dir))
    if palm is not None:
        palm = tuple(R3 @ Vector(palm))
    bn = rig.data.bones
    if palm_target and hand_dir is not None:  # target is the palm centre: back off along the hand
        palm_len = (bn[f"finger3-1.{side}"].head_local - bn[f"wrist.{side}"].head_local).length * 0.55
        T = T - Vector(hand_dir).normalized() * palm_len
    S = posed[f"upperarm01.{side}"].to_translation()
    l1 = (bn[f"lowerarm01.{side}"].head_local - bn[f"upperarm01.{side}"].head_local).length
    l2 = (bn[f"wrist.{side}"].head_local - bn[f"lowerarm01.{side}"].head_local).length
    d = T - S
    dist = min(d.length, (l1 + l2) * 0.999)
    dn = d.normalized()
    # elbow angle at shoulder (law of cosines)
    cos_a = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)
    a = math.acos(max(-1.0, min(1.0, cos_a)))
    p = Vector(pole)
    p = (p - dn * p.dot(dn)).normalized()
    E = S + (dn * math.cos(a) + p * math.sin(a)) * l1
    W = S + dn * dist
    out = dict(spec)
    out[f"upperarm01.{side}"] = [("aim", tuple(E - S))]
    out[f"upperarm02.{side}"] = []
    out[f"lowerarm01.{side}"] = [("aim", tuple(W - E))]
    if hand_dir is not None:
        out[f"wrist.{side}"] = [("aim", tuple(hand_dir))] + ([("palm", tuple(palm), palm_axis)] if palm else [])
    return out


def lantern(rig, coll, side="R", lit=False):
    """Railway hand lamp (kerosene type) hanging from the hand by its bail."""
    w = rig.data.bones[f"wrist.{side}"]
    p = Vector(w.tail_local) + Vector((0, 0, -0.03))
    tin = core.simple("lamp_tin", (0.05, 0.05, 0.045), 0.45, metal=0.8)
    glass = core.new_mat("lamp_glass")[0]
    gb = core.bsdf_of(glass)
    gb.inputs["Transmission Weight"].default_value = 1.0
    gb.inputs["Roughness"].default_value = 0.05
    if lit:
        gb.inputs["Emission Color"].default_value = (1.0, 0.6, 0.25, 1)
        gb.inputs["Emission Strength"].default_value = 6.0
    parts = [
        core.prim("cyl", "lamp_base", loc=(p.x, p.y, p.z - 0.22), scale=(0.055, 0.055, 0.035), mat=tin, coll=coll, vertices=20),
        core.prim("cyl", "lamp_glass", loc=(p.x, p.y, p.z - 0.15), scale=(0.045, 0.045, 0.045), mat=glass, coll=coll, vertices=20),
        core.prim("cone", "lamp_top", loc=(p.x, p.y, p.z - 0.085), scale=(0.055, 0.055, 0.03), mat=tin, coll=coll, vertices=20),
        core.prim("torus", "lamp_bail", loc=(p.x, p.y, p.z - 0.04), rot=(math.pi / 2, 0, 0), mat=tin, coll=coll,
                  major_radius=0.045, minor_radius=0.003),
    ]
    for o in parts:
        _attach(o, rig, f"wrist.{side}")
    if lit:
        ld = bpy.data.lights.new("lamp_flame", "POINT")
        ld.energy, ld.color, ld.shadow_soft_size = 4.0, (1.0, 0.55, 0.2), 0.02
        lo = bpy.data.objects.new("lamp_flame", ld)
        core.link(lo, coll)
        lo.location = (p.x, p.y, p.z - 0.15)
        _attach(lo, rig, f"wrist.{side}")
    return parts[0]


def flags(rig, coll, side="L"):
    """Rolled red and green hand-signal flags held in the hand."""
    w = rig.data.bones[f"wrist.{side}"]
    p = Vector(w.tail_local)
    out = []
    for k, col in enumerate(((0.45, 0.02, 0.02), (0.02, 0.25, 0.05))):
        o = core.prim("cyl", f"flag_{k}", loc=(p.x + (k - 0.5) * 0.03, p.y, p.z - 0.05), scale=(0.016, 0.016, 0.24),
                      mat=cloth_mat(f"flag_cloth_{k}", col, sheen=0.1), coll=coll, vertices=10)
        _attach(o, rig, f"wrist.{side}")
        out.append(o)
    return out


def torch(rig, coll, side="R", on=True, energy=40.0):
    """Hand torch: small metal tube with a spot light along the hand direction."""
    w = rig.data.bones[f"wrist.{side}"]
    p, d = Vector(w.tail_local), (Vector(w.tail_local) - Vector(w.head_local)).normalized()
    body = core.prim("cyl", "torch_body", loc=p + d * 0.04, scale=(0.017, 0.017, 0.09),
                     mat=core.simple("torch_metal", (0.2, 0.2, 0.2), 0.3, metal=0.9), coll=coll, vertices=16)
    body.rotation_mode = "QUATERNION"
    body.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    _attach(body, rig, f"wrist.{side}")
    if on:
        ld = bpy.data.lights.new("torch_beam", "SPOT")
        ld.energy, ld.spot_size, ld.spot_blend, ld.shadow_soft_size = energy, math.radians(28), 0.35, 0.01
        ld.color = (1.0, 0.93, 0.8)
        lo = bpy.data.objects.new("torch_beam", ld)
        core.link(lo, coll)
        lo.location = p + d * 0.14
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(d)
        _attach(lo, rig, f"wrist.{side}")
    return body


def chai_glass(rig, coll, side="R"):
    """Small 'cutting chai' glass held in the fingers."""
    w = rig.data.bones[f"wrist.{side}"]
    p = Vector(w.tail_local) + (Vector(w.tail_local) - Vector(w.head_local)).normalized() * 0.01
    g = core.new_mat("chai_glass_mat")[0]
    gb = core.bsdf_of(g)
    gb.inputs["Transmission Weight"].default_value = 1.0
    gb.inputs["Roughness"].default_value = 0.03
    tea = core.simple("chai_tea", (0.22, 0.1, 0.03), 0.2)
    glass = core.prim("cone", "chai_glass", loc=(p.x, p.y, p.z), scale=(0.026, 0.026, 0.04), mat=g, coll=coll,
                      vertices=20, radius1=0.8, radius2=1.0, depth=2.0)
    liquid = core.prim("cone", "chai_tea", loc=(p.x, p.y, p.z - 0.006), scale=(0.023, 0.023, 0.03), mat=tea,
                       coll=coll, vertices=20, radius1=0.82, radius2=1.0, depth=2.0)
    for o in (glass, liquid):
        _attach(o, rig, f"wrist.{side}")
    return glass
