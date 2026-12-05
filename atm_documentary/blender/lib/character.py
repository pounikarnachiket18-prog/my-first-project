"""The customer — keeps the reference character's identity: bald, stocky adult man,
grey crew-neck T-shirt, purple shorts, black ankle boots. Adds the one new accessory:
premium black goggles (worn on the eyes, glossy smoked lenses, strap, tiny orange
hinge accent).

Body: skin-modifier skeleton → subdivided mesh, split into skin / shirt / shorts /
boots meshes. Head: metaball sculpt converted to mesh. Rig: simple humanoid armature
with automatic weights. Posing is done with world-direction aiming + analytic 2-bone
IK so actions are authored as targets (e.g. "right hand on the keypad").

Rest pose faces −Y (towards camera). Character's right side is −X."""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix, Quaternion
from .common import collection, link, mat_basic, mat_glass, sphere, BRAND

# --------------------------------------------------------------------- skeleton
J = {  # name: (pos, radius_x, radius_y)  — stocky, muscular build like the reference
    "pelvis": ((0, 0.0, 0.97), 0.162, 0.115),
    "waist": ((0, 0.0, 1.09), 0.162, 0.112),
    "belly": ((0, -0.014, 1.20), 0.168, 0.12),
    "chest": ((0, -0.01, 1.31), 0.182, 0.122),
    "uchest": ((0, 0.0, 1.415), 0.185, 0.11),
    "neck0": ((0, 0.008, 1.50), 0.078, 0.074),
    "neck1": ((0, 0.004, 1.565), 0.068, 0.066),
}
for side, sx in (("R", -1), ("L", 1)):
    J.update({
        f"shoulder.{side}": ((sx * 0.205, 0.0, 1.44), 0.078, 0.074),
        f"bicep.{side}": ((sx * 0.235, 0.0, 1.30), 0.074, 0.069),
        f"elbow.{side}": ((sx * 0.265, 0.012, 1.165), 0.054, 0.054),
        f"fore.{side}": ((sx * 0.29, -0.005, 1.05), 0.056, 0.050),
        f"wrist.{side}": ((sx * 0.31, -0.01, 0.94), 0.038, 0.031),
        f"palm.{side}": ((sx * 0.32, -0.012, 0.875), 0.048, 0.025),
        f"tip.{side}": ((sx * 0.325, -0.015, 0.80), 0.034, 0.019),
        f"thumb.{side}": ((sx * 0.31, -0.058, 0.895), 0.019, 0.019),
        f"hip.{side}": ((sx * 0.10, 0.0, 0.92), 0.095, 0.095),
        f"thigh.{side}": ((sx * 0.105, -0.005, 0.73), 0.099, 0.099),
        f"knee.{side}": ((sx * 0.11, -0.01, 0.515), 0.069, 0.069),
        f"calf.{side}": ((sx * 0.112, 0.014, 0.36), 0.074, 0.072),
        f"ankle.{side}": ((sx * 0.115, 0.01, 0.11), 0.052, 0.052),
        f"toe.{side}": ((sx * 0.117, -0.13, 0.055), 0.054, 0.047),
    })
E = [("pelvis", "waist"), ("waist", "belly"), ("belly", "chest"), ("chest", "uchest"), ("uchest", "neck0"),
     ("neck0", "neck1")]
for s in ("R", "L"):
    E += [("uchest", f"shoulder.{s}"), (f"shoulder.{s}", f"bicep.{s}"), (f"bicep.{s}", f"elbow.{s}"),
          (f"elbow.{s}", f"fore.{s}"), (f"fore.{s}", f"wrist.{s}"), (f"wrist.{s}", f"palm.{s}"),
          (f"palm.{s}", f"tip.{s}"), (f"wrist.{s}", f"thumb.{s}"),
          ("pelvis", f"hip.{s}"), (f"hip.{s}", f"thigh.{s}"), (f"thigh.{s}", f"knee.{s}"),
          (f"knee.{s}", f"calf.{s}"), (f"calf.{s}", f"ankle.{s}"), (f"ankle.{s}", f"toe.{s}")]

# bones: name -> (head joint, tail joint, parent)
BONES = {
    "hips": ("pelvis", "waist", None),
    "spine": ("waist", "chest", "hips"),
    "chest": ("chest", "uchest", "spine"),
    "neck": ("uchest", "neck1", "chest"),
    "head": ("neck1", None, "neck"),
}
for s in ("R", "L"):
    BONES.update({
        f"clav.{s}": ("uchest", f"shoulder.{s}", "chest"),
        f"upperarm.{s}": (f"shoulder.{s}", f"elbow.{s}", f"clav.{s}"),
        f"forearm.{s}": (f"elbow.{s}", f"wrist.{s}", f"upperarm.{s}"),
        f"hand.{s}": (f"wrist.{s}", f"tip.{s}", f"forearm.{s}"),
        f"thigh.{s}": (f"hip.{s}", f"knee.{s}", "hips"),
        f"shin.{s}": (f"knee.{s}", f"ankle.{s}", f"thigh.{s}"),
        f"foot.{s}": (f"ankle.{s}", f"toe.{s}", f"shin.{s}"),
    })

HEAD_C = Vector((0, -0.004, 1.688))

# clothing as their own skin-modifier skeletons (clean hems instead of jagged face splits)
CLOTH = {
    "shirt": ({
        "hem": ((0, 0.0, 0.925), 0.170, 0.123), "waist": ((0, 0.0, 1.09), 0.163, 0.117),
        "belly": ((0, -0.012, 1.20), 0.170, 0.124), "chest": ((0, -0.01, 1.31), 0.194, 0.134),
        "uchest": ((0, 0.0, 1.415), 0.197, 0.122), "collar": ((0, 0.008, 1.49), 0.080, 0.078),
        "sh.R": ((-0.205, 0.0, 1.44), 0.090, 0.086), "sl.R": ((-0.235, 0.0, 1.30), 0.080, 0.076),
        "sh.L": ((0.205, 0.0, 1.44), 0.090, 0.086), "sl.L": ((0.235, 0.0, 1.30), 0.080, 0.076),
    }, [("hem", "waist"), ("waist", "belly"), ("belly", "chest"), ("chest", "uchest"), ("uchest", "collar"),
        ("uchest", "sh.R"), ("sh.R", "sl.R"), ("uchest", "sh.L"), ("sh.L", "sl.L")], "chest"),
    "shorts": ({
        "band": ((0, 0.0, 1.005), 0.166, 0.120), "pelvis": ((0, 0.0, 0.94), 0.170, 0.124),
        "hip.R": ((-0.10, 0.0, 0.87), 0.108, 0.108), "leg.R": ((-0.106, -0.005, 0.67), 0.098, 0.098),
        "hip.L": ((0.10, 0.0, 0.87), 0.108, 0.108), "leg.L": ((0.106, -0.005, 0.67), 0.098, 0.098),
    }, [("band", "pelvis"), ("pelvis", "hip.R"), ("hip.R", "leg.R"), ("pelvis", "hip.L"), ("hip.L", "leg.L")], "pelvis"),
    "boots": ({
        "cuff.R": ((-0.115, 0.01, 0.17), 0.062, 0.062), "ank.R": ((-0.115, 0.01, 0.09), 0.064, 0.066),
        "toe.R": ((-0.117, -0.14, 0.048), 0.060, 0.050),
        "cuff.L": ((0.115, 0.01, 0.17), 0.062, 0.062), "ank.L": ((0.115, 0.01, 0.09), 0.064, 0.066),
        "toe.L": ((0.117, -0.14, 0.048), 0.060, 0.050),
    }, [("cuff.R", "ank.R"), ("ank.R", "toe.R"), ("cuff.L", "ank.L"), ("ank.L", "toe.L")], None),
}


def materials():
    skin = bpy.data.materials.new("Skin")
    skin.use_nodes = True
    b = skin.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.52, 0.30, 0.21, 1)
    b.inputs["Roughness"].default_value = 0.48
    b.inputs["Subsurface Weight"].default_value = 0.25
    b.inputs["Subsurface Radius"].default_value = (0.9, 0.35, 0.2)
    b.inputs["Subsurface Scale"].default_value = 0.02
    b.inputs["Coat Weight"].default_value = 0.08
    nt = skin.node_tree
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 300
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])

    def fabric(name, col, rough=0.85, scale=900):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bb = m.node_tree.nodes["Principled BSDF"]
        bb.inputs["Base Color"].default_value = (*col, 1)
        bb.inputs["Roughness"].default_value = rough
        bb.inputs["Sheen Weight"].default_value = 0.5
        bb.inputs["Sheen Roughness"].default_value = 0.4
        w = m.node_tree.nodes.new("ShaderNodeTexWave")
        w.inputs["Scale"].default_value = scale
        w.inputs["Distortion"].default_value = 2
        bp = m.node_tree.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.12
        m.node_tree.links.new(w.outputs["Fac"], bp.inputs["Height"])
        m.node_tree.links.new(bp.outputs["Normal"], bb.inputs["Normal"])
        return m

    return {
        "skin": skin,
        "shirt": fabric("Shirt_Grey", (0.075, 0.078, 0.085)),
        "shorts": fabric("Shorts_Purple", (0.22, 0.07, 0.36), rough=0.8),
        "boots": mat_basic("Boots_Black", (0.012, 0.011, 0.011), rough=0.38, coat=0.3),
        "sole": mat_basic("Boots_Sole", (0.03, 0.028, 0.026), rough=0.8),
        "frame": mat_basic("Goggle_Frame", (0.006, 0.006, 0.007), rough=0.22, coat=0.8),
        "lens": _lens_mat(),
        "strap": mat_basic("Goggle_Strap", (0.01, 0.01, 0.011), rough=0.75),
        "accent": mat_basic("Goggle_Accent", BRAND["orange"], rough=0.3, metal=0.6),
        "lip": mat_basic("Lip", (0.35, 0.14, 0.12), rough=0.45),
        "ear": skin,
    }


def _lens_mat():
    """Smoked, slightly reflective lens with a faint warm-to-cool iridescent coat."""
    m = bpy.data.materials.new("Goggle_Lens")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.01, 0.012, 0.015, 1)
    b.inputs["Metallic"].default_value = 0.35
    b.inputs["Roughness"].default_value = 0.04
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.01
    if "Thin Film Thickness" in b.inputs:
        b.inputs["Thin Film Thickness"].default_value = 380.0
        b.inputs["Thin Film IOR"].default_value = 1.45
    return m


# --------------------------------------------------------------------- mesh
def _skin_mesh(coll, joints, edges, root, levels=2, remesh=True):
    joints = dict(joints)
    dense_edges = []
    for a_, b_ in edges:                      # densify: <= 4 cm segments, interpolated radii
        pa, ra1, ra2 = joints[a_]
        pb, rb1, rb2 = joints[b_]
        L_ = (Vector(pb) - Vector(pa)).length
        n_ = max(1, int(math.ceil(L_ / 0.04)))
        prev = a_
        for k in range(1, n_):
            t = k / n_
            nm = f"{a_}>{b_}#{k}"
            joints[nm] = (tuple(Vector(pa).lerp(Vector(pb), t)), ra1 + (rb1 - ra1) * t, ra2 + (rb2 - ra2) * t)
            dense_edges.append((prev, nm))
            prev = nm
        dense_edges.append((prev, b_))
    edges = dense_edges
    names = list(joints)
    idx = {n: i for i, n in enumerate(names)}
    me = bpy.data.meshes.new("BodySkel")
    me.from_pydata([joints[n][0] for n in names], [(idx[a], idx[b]) for a, b in edges], [])
    ob = bpy.data.objects.new("BodySkel", me)
    link(ob, coll)
    sk = ob.modifiers.new("skin", "SKIN")
    sk.branch_smoothing = 0.6
    sk.use_smooth_shade = True
    for i, n in enumerate(names):
        sv = me.skin_vertices[0].data[i]
        sv.radius = (joints[n][1], joints[n][2])
    if root:
        me.skin_vertices[0].data[idx[root]].use_root = True
    else:  # several disconnected islands: mark the first vertex of each
        seen = set()
        for a_, b_ in edges:
            if a_ not in seen and b_ not in seen:
                me.skin_vertices[0].data[idx[a_]].use_root = True
            seen.update((a_, b_))
    ss = ob.modifiers.new("sub", "SUBSURF")
    ss.levels = levels
    ss.render_levels = levels
    # voxel remesh: watertight, no internal sheets/folds from the skin junctions
    if remesh:
        rm = ob.modifiers.new("remesh", "REMESH")
        rm.mode = "VOXEL"
        rm.voxel_size = 0.0065
        sm = ob.modifiers.new("smooth", "SMOOTH")
        sm.factor = 0.5
        sm.iterations = 4
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    mesh = bpy.data.meshes.new_from_object(ev)
    bpy.data.objects.remove(ob)
    bm = bmesh.new()                       # weld the skin-modifier seams (avoid cracks)
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    bm.to_mesh(mesh)
    bm.free()
    return mesh


TORSO = ["pelvis", "waist", "belly", "chest", "uchest", "neck0", "neck1"]


def _body_union(coll):
    """Torso/neck as a metaball volume (smooth, no hull seams) + skin-modifier limbs,
    unioned by voxel remesh into one watertight skin mesh."""
    mb = bpy.data.metaballs.new("TorsoMeta")
    mb.resolution = 0.012
    mb.render_resolution = 0.012
    mb.threshold = 0.6

    def el(co, rx, ry, rz_scale=0.78, stiff=2.0):
        e = mb.elements.new()
        e.type = "ELLIPSOID"
        e.co = co
        e.radius = rx / 0.575 * 0.86
        e.size_x, e.size_y, e.size_z = 1.0, ry / rx, rz_scale
        e.stiffness = stiff
    for n in TORSO:
        p, rx, ry = J[n]
        el(p, rx, ry, 0.62 if n.startswith("neck") else 0.78)
    el((0, 0.012, 1.462), 0.13, 0.085, 0.6)            # trapezius
    for sx in (-1, 1):
        el((sx * 0.185, 0.0, 1.43), 0.08, 0.075, 0.9)  # deltoid caps
        el((sx * 0.085, 0.02, 0.9), 0.1, 0.1, 0.9)     # glutes / hip mass
    ob = bpy.data.objects.new("TorsoMeta", mb)
    link(ob, coll)
    dg = bpy.context.evaluated_depsgraph_get()
    torso = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    limb_edges = [(a_, b_) for a_, b_ in E if a_ not in TORSO]
    # limbs need their own root per island
    limbs = _skin_mesh(coll, J, limb_edges, None, levels=1, remesh=False)
    bm = bmesh.new()
    bm.from_mesh(torso)
    bm.from_mesh(limbs)
    me = bpy.data.meshes.new("BodyUnion")
    bm.to_mesh(me)
    bm.free()
    tmp = bpy.data.objects.new("BodyUnion", me)
    link(tmp, coll)
    rm = tmp.modifiers.new("remesh", "REMESH")
    rm.mode = "VOXEL"
    rm.voxel_size = 0.0065
    sm = tmp.modifiers.new("smooth", "SMOOTH")
    sm.factor = 0.5
    sm.iterations = 5
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    return out


def _cut(bm, co, no, keep_side, where=lambda c: True):
    """Bisect `bm` with plane (co, no) on faces selected by `where`, then delete those
    faces lying on the non-kept side. keep_side=+1 keeps the side the normal points to."""
    co, no = Vector(co), Vector(no).normalized()
    faces = [f for f in bm.faces if where(f.calc_center_median())]
    geom = list({e for f in faces for e in f.edges}) + faces + list({v for f in faces for v in f.verts})
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, dist=1e-5)
    bm.faces.ensure_lookup_table()
    kill = [f for f in bm.faces if where(f.calc_center_median())
            and (f.calc_center_median() - co).dot(no) * keep_side < 0]
    bmesh.ops.delete(bm, geom=kill, context="FACES")


def _garment(body_mesh, name, cuts, keep, offset, mat, coll, thickness=0.006):
    bm = bmesh.new()
    bm.from_mesh(body_mesh)
    for co, no, side, where in cuts:
        _cut(bm, co, no, side, where)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * offset
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.clear()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    link(ob, coll)
    so = ob.modifiers.new("solid", "SOLIDIFY")
    so.thickness = thickness
    so.offset = -1
    so.use_rim = True
    return ob


def _seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length


def _arm_classifier():
    """Face-centre -> True if it belongs to an arm (nearest skeleton segment, radius-normalised)."""
    segs = []
    for a_, b_ in E:
        arm_seg = any(k in a_ + b_ for k in ("bicep", "elbow", "fore", "wrist", "palm", "tip", "thumb")) or \
            (a_.startswith("shoulder") and b_.startswith("bicep"))
        pa, ra, _ = J[a_]
        pb, rb, _ = J[b_]
        segs.append((Vector(pa), Vector(pb), (ra + rb) / 2, arm_seg))

    def is_arm(c):
        best, lab = 1e9, False
        for a_, b_, r, am in segs:
            d = _seg_dist(c, a_, b_) / r
            if d < best:
                best, lab = d, am
        return lab
    return is_arm


def _hide_under_clothes(body_ob):
    """Delete body faces fully covered by the shirt/shorts (after weights are computed)."""
    arm = _arm_classifier()
    torso = lambda c: abs(c.x) < 0.235
    ad = Vector((0.22, 0, -1)).normalized()
    body = body_ob.data
    bm = bmesh.new()
    bm.from_mesh(body)
    kill = []
    for f in bm.faces:
        c = f.calc_center_median()
        if arm(c):
            sx = 1 if c.x > 0 else -1
            co = Vector((sx * 0.232, 0, 1.30))
            no = Vector((-sx * ad.x, 0, -ad.z))
            if (c - co).dot(no) > 0.035:
                kill.append(f)
        elif 0.965 < c.z < 1.455 or (0.70 < c.z <= 0.965 and torso(c)):
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(body)
    bm.free()


def _bodies(mats, coll):
    body = _body_union(coll)
    body.materials.append(mats["skin"])
    ob = bpy.data.objects.new("Char_body", body)
    for p in body.polygons:
        p.use_smooth = True
    link(ob, coll)
    out = {"body": ob}
    arm = _arm_classifier()
    notarm = lambda c: not arm(c)
    torso = lambda c: abs(c.x) < 0.235
    # T-shirt: hem, crew neck, short sleeves cut square to the upper arm
    ad = Vector((0.22, 0, -1)).normalized()
    cuts = [((0, 0, 0.935), (0, 0, 1), +1, notarm),
            ((0, 0, 1.505), (0, 0, -1), +1, lambda c: True)]
    for sx in (-1, 1):
        cuts.append(((sx * 0.232, 0, 1.30), (-sx * ad.x, 0, -ad.z), +1, lambda c, sx=sx: c.x * sx > 0 and arm(c)))
    out["shirt"] = _garment(body, "Char_shirt", cuts, lambda c: c.z > 0.93, 0.016, mats["shirt"], coll)
    # ribbed crew-neck collar closes the neckline cleanly
    bpy.ops.mesh.primitive_torus_add(major_radius=0.074, minor_radius=0.011, major_segments=48, minor_segments=10)
    col = bpy.context.active_object
    col.name = "Char_collar"
    col.location = (0, 0.01, 1.497)
    col.scale = (1.05, 0.98, 0.8)
    col.rotation_euler = (math.radians(-8), 0, 0)
    col.data.materials.append(mats["shirt"])
    for p_ in col.data.polygons:
        p_.use_smooth = True
    for cl in list(col.users_collection):
        cl.objects.unlink(col)
    coll.objects.link(col)
    out["collar"] = col
    # shorts: waistband to just above the knee
    cuts = [((0, 0, 1.0), (0, 0, -1), +1, torso), ((0, 0, 0.665), (0, 0, 1), +1, torso)]
    out["shorts"] = _garment(body, "Char_shorts", cuts, lambda c: torso(c) and 0.66 < c.z < 1.005 and notarm(c),
                             0.016, mats["shorts"], coll)
    # boots: ankle-high
    cuts = [((0, 0, 0.175), (0, 0, -1), +1, lambda c: c.z < 0.4)]
    out["boots"] = _garment(body, "Char_boots", cuts, lambda c: c.z < 0.18, 0.014, mats["boots"], coll, 0.008)
    return out


def _sculpt_head():
    """Bald head: UV sphere deformed analytically (cranium, tapered jaw, chin, brow, cheek
    planes), then subdivided. Returns a mesh in world space centred on HEAD_C."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        X, Y, Z = x * 0.085, y * 0.103, z * 0.118
        if z < 0:                                   # jaw taper + slight forward jaw
            k = (-z) ** 1.4
            X *= 1 - 0.22 * k
            Y *= 1 - 0.10 * k
            if y < 0:
                Y -= 0.010 * (-z)
        if z < -0.55 and y < -0.2:                 # chin
            Z -= 0.012 * (-y)
        if y < 0:                                   # flatter face plane, brow ridge
            br = math.exp(-((z - 0.30) / 0.13) ** 2) * max(0.0, -y) ** 6
            Y -= 0.009 * br
            cheek = math.exp(-((z + 0.15) / 0.25) ** 2) * math.exp(-((abs(x) - 0.55) / 0.25) ** 2)
            Y -= 0.006 * cheek
        if y > 0 and z > -0.2:                      # occipital fullness
            Y += 0.006 * y * (1 - abs(z))
        X *= 1 - 0.05 * abs(y)
        v.co = (X + HEAD_C.x, Y + HEAD_C.y, Z + HEAD_C.z)
    me = bpy.data.meshes.new("Char_head")
    bm.to_mesh(me)
    bm.free()
    return me


def _ray_front(obj, x, z, from_y=-1.0):
    """Hit point + normal on obj's front surface at (x, z) (world, object unparented)."""
    inv = obj.matrix_world.inverted()
    o = inv @ Vector((x, from_y, z))
    d = (inv.to_3x3() @ Vector((0, 1, 0))).normalized()
    ok, loc, nrm, _ = obj.ray_cast(o, d)
    if not ok:
        return Vector((x, HEAD_C.y - 0.09, z)), Vector((0, -1, 0))
    return obj.matrix_world @ loc, (obj.matrix_world.to_3x3() @ nrm).normalized()


def _head(mats, coll):
    me = _sculpt_head()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mats["skin"])
    head = bpy.data.objects.new("Char_head", me)
    link(head, coll)
    sub = head.modifiers.new("sub", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 2
    bpy.context.view_layer.update()
    c = HEAD_C
    parts = [head]
    # nose
    p, n = _ray_front(head, 0, c.z - 0.012)
    nose = sphere("Char_nose", 0.017, p + Vector((0, 0.004, -0.006)), mats["skin"], scale=(0.62, 0.95, 1.2), coll=coll)
    nose.rotation_euler = (math.radians(-18), 0, 0)
    parts.append(nose)
    for sx in (-1, 1):                              # nostrils / alae
        al = sphere(f"Char_ala{sx}", 0.0075, p + Vector((sx * 0.011, 0.006, -0.022)), mats["skin"], coll=coll)
        parts.append(al)
    # mouth: thin lip line set into the surface
    p, n = _ray_front(head, 0, c.z - 0.068)
    m = sphere("Char_mouth", 0.02, p + Vector((0, 0.004, 0)), mats["lip"], scale=(1.15, 0.35, 0.2), coll=coll)
    parts.append(m)
    # ears
    for sx in (-1, 1):
        e = sphere(f"Char_ear{sx}", 0.027, (sx * 0.085, c.y + 0.012, c.z - 0.006), mats["skin"],
                   scale=(0.32, 0.72, 1.12), coll=coll)
        e.rotation_euler = (0, 0, sx * math.radians(-14))
        parts.append(e)
    return head, parts


def _goggles(mats, coll, head):
    """Premium black goggles: two rounded frames seated on the face, smoked reflective
    lenses, bridge, side hinges with a hairline orange accent, strap round the back."""
    c = HEAD_C
    parts = []
    ez = c.z + 0.016
    for sx in (-1, 1):
        cx = sx * 0.036
        p, n = _ray_front(head, cx, ez)
        n = (n + Vector((0, -1.2, 0))).normalized()
        fwd = -n
        ctr = p + n * 0.010
        bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.0058, major_segments=48, minor_segments=12)
        fr = bpy.context.active_object
        fr.name = f"Goggle_Frame{sx}"
        fr.scale = (1.18, 0.88, 1.9)                 # rounded-rect eye cup, deep
        fr.location = ctr
        fr.rotation_euler = fwd.to_track_quat("Z", "Y").to_euler()
        fr.data.materials.append(mats["frame"])
        for pg in fr.data.polygons:
            pg.use_smooth = True
        parts.append(fr)
        ln = sphere(f"Goggle_Lens{sx}", 0.027, ctr + n * 0.004, mats["lens"], scale=(1.12, 0.86, 0.32), coll=coll)
        ln.rotation_euler = fwd.to_track_quat("Z", "Y").to_euler()
        parts.append(ln)
        # side hinge where the strap meets the frame
        hp, hn = _ray_front(head, sx * 0.074, ez)
        hb = sphere(f"Goggle_Hinge{sx}", 0.010, hp + Vector((sx * 0.004, 0.004, 0)), mats["frame"],
                    scale=(0.9, 1.7, 1.25), coll=coll)
        parts.append(hb)
        acc = sphere(f"Goggle_Accent{sx}", 0.0035, hp + Vector((sx * 0.0125, 0.0, 0)), mats["accent"],
                     scale=(0.6, 2.6, 0.5), coll=coll)
        parts.append(acc)
    bp, _ = _ray_front(head, 0, ez + 0.004)
    br = sphere("Goggle_Bridge", 0.008, bp + Vector((0, -0.006, 0)), mats["frame"], scale=(1.7, 0.8, 0.6), coll=coll)
    parts.append(br)
    # strap: ring hugging the head, front section removed (it ends at the hinges)
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=False, segments=96, radius=1.0)
    verts = [v for v in bm.verts if v.co.y < -0.62]
    bmesh.ops.delete(bm, geom=verts, context="VERTS")
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.0895, v.co.y * 0.107, 0)) + Vector((c.x, c.y + 0.003, ez))
    me = bpy.data.meshes.new("Goggle_Strap")
    bm.to_mesh(me)
    bm.free()
    st = bpy.data.objects.new("Goggle_Strap", me)
    link(st, coll)
    sk = st.modifiers.new("skin", "SKIN")
    for sv in me.skin_vertices[0].data:
        sv.radius = (0.004, 0.013)
    me.skin_vertices[0].data[0].use_root = True
    ss = st.modifiers.new("sub", "SUBSURF")
    ss.levels = ss.render_levels = 1
    me.materials.append(mats["strap"])
    parts.append(st)
    for o in parts:
        for cl in list(o.users_collection):
            cl.objects.unlink(o)
        coll.objects.link(o)
    return parts


# --------------------------------------------------------------------- rig
def _armature(coll):
    ad = bpy.data.armatures.new("CharRig")
    rig = bpy.data.objects.new("CharRig", ad)
    link(rig, coll)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    eb = {}
    for name, (h, t, par) in BONES.items():
        b = ad.edit_bones.new(name)
        b.head = J[h][0]
        b.tail = J[t][0] if t else (HEAD_C + Vector((0, 0, 0.12)))
        if par:
            b.parent = eb[par]
            b.use_connect = False
        eb[name] = b
    # consistent rolls: limbs' local Z points forward (-Y)
    for name, b in eb.items():
        b.align_roll(Vector((0, -1, 0)) if not name.startswith(("hips", "spine", "chest", "neck", "head")) else Vector((0, -1, 0)))
    bpy.ops.object.mode_set(mode="OBJECT")
    return rig


def _bone_segments():
    segs = []
    for name, (h, t, par) in BONES.items():
        a_ = Vector(J[h][0])
        b_ = Vector(J[t][0]) if t else HEAD_C + Vector((0, 0, 0.12))
        r = (J[h][1] + (J[t][1] if t else 0.1)) / 2
        if name == "head":
            a_, r = HEAD_C + Vector((0, 0, -0.06)), 0.1
        if name.startswith("clav"):
            r *= 0.8
        if name == "neck":
            r = 0.07
        segs.append((name, a_, b_, r))
    return segs


def _segment_weights(ob, rig, power=8.0):
    segs = _bone_segments()
    groups = {n: ob.vertex_groups.new(name=n) for n, *_ in segs}
    for v in ob.data.vertices:
        ws = []
        for n, a_, b_, r in segs:
            d = _seg_dist(v.co, a_, b_) / r
            ws.append((1.0 / (d ** power + 1e-6), n))
        ws.sort(reverse=True)
        top = ws[:3]
        tot = sum(w for w, _ in top)
        for w, n in top:
            if w / tot > 0.02:
                groups[n].add([v.index], w / tot, "REPLACE")
    ob.parent = rig
    md = ob.modifiers.new("Armature", "ARMATURE")
    md.object = rig
    while ob.modifiers.find("Armature") > 0:
        with bpy.context.temp_override(object=ob):
            bpy.ops.object.modifier_move_up(modifier="Armature")


def _transfer_weights(src, targets, rig):
    from mathutils.kdtree import KDTree
    sv = src.data.vertices
    kd = KDTree(len(sv))
    for v in sv:
        kd.insert(v.co, v.index)
    kd.balance()
    gnames = {g.index: g.name for g in src.vertex_groups}
    table = [[(gnames[g.group], g.weight) for g in v.groups] for v in sv]
    for ob in targets:
        groups = {}
        for v in ob.data.vertices:
            # average the 4 nearest body vertices for smooth weights
            acc = {}
            hits = kd.find_n(v.co, 3)
            tot = 0.0
            for co, idx, dist in hits:
                w = 1.0 / (dist + 1e-4)
                tot += w
                for gname, gw in table[idx]:
                    acc[gname] = acc.get(gname, 0.0) + gw * w
            for gname, val in acc.items():
                if gname not in groups:
                    groups[gname] = ob.vertex_groups.new(name=gname)
                groups[gname].add([v.index], val / tot, "REPLACE")
        ob.parent = rig
        md = ob.modifiers.new("Armature", "ARMATURE")
        md.object = rig
        # armature must evaluate before smooth/solidify
        while ob.modifiers.find("Armature") > 0:
            bpy.context.view_layer.objects.active = ob
            with bpy.context.temp_override(object=ob):
                bpy.ops.object.modifier_move_up(modifier="Armature")


def build(loc=(0, 0, 0), rot_z=0.0, name="Customer"):
    coll = collection(name)
    mats = materials()
    regions = _bodies(mats, coll)
    head, head_parts = _head(mats, coll)
    gog = _goggles(mats, coll, head)
    rig = _armature(coll)
    # skin weights: deterministic radius-normalised distance to each bone segment
    # (predictable, no heat-map pinching); identical rule for body and garments so they
    # deform together.
    body = regions["body"]
    for ob in regions.values():
        _segment_weights(ob, rig)
    _hide_under_clothes(body)
    # head + face + goggles ride the head bone
    hb = rig.data.bones["head"]
    for ob in head_parts + gog:
        mw = ob.matrix_world.copy()
        ob.parent = rig
        ob.parent_type = "BONE"
        ob.parent_bone = "head"
        bpy.context.view_layer.update()
        ob.matrix_world = mw
    rig.location = loc
    rig.rotation_euler = (0, 0, rot_z)
    bpy.context.view_layer.update()
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return rig


# --------------------------------------------------------------------- posing
def _upd():
    bpy.context.view_layer.update()


def aim(rig, bone, direction, twist=None):
    """Rotate pose bone so its Y axis points along `direction` (armature space)."""
    pb = rig.pose.bones[bone]
    pb.rotation_quaternion = Quaternion()
    _upd()
    cur = pb.matrix.to_3x3()
    y0 = cur.col[1].normalized()
    q = y0.rotation_difference(Vector(direction).normalized())
    new = q.to_matrix() @ cur
    basis = cur.inverted() @ new
    pb.rotation_quaternion = basis.to_quaternion()
    if twist:
        pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion((0, 1, 0), twist)
    _upd()


def rotate_local(rig, bone, axis, angle):
    pb = rig.pose.bones[bone]
    pb.rotation_quaternion = Quaternion(axis, angle)
    _upd()


def arm_ik(rig, side, wrist_target, pole=(0, 0.4, -1), hand_dir=None):
    """Analytic two-bone IK. wrist_target / pole in armature space."""
    pbu = rig.pose.bones[f"upperarm.{side}"]
    aim(rig, f"upperarm.{side}", (0, 0, -1))
    S = pbu.head.copy()
    T = Vector(wrist_target)
    a = rig.data.bones[f"upperarm.{side}"].length
    b = rig.data.bones[f"forearm.{side}"].length
    d = min((T - S).length, (a + b) * 0.999)
    dirv = (T - S).normalized()
    cosA = (a * a + d * d - b * b) / (2 * a * d)
    A = math.acos(max(-1, min(1, cosA)))
    pv = Vector(pole)
    pv = (pv - dirv * pv.dot(dirv)).normalized()
    elbow = S + (dirv * math.cos(A) + pv * math.sin(A)) * a
    aim(rig, f"upperarm.{side}", elbow - S)
    aim(rig, f"forearm.{side}", (S + dirv * d) - elbow)
    if hand_dir is not None:
        aim(rig, f"hand.{side}", hand_dir)
    else:
        rig.pose.bones[f"hand.{side}"].rotation_quaternion = Quaternion()
        _upd()


def to_arm_space(rig, world_pt):
    return rig.matrix_world.inverted() @ Vector(world_pt)


def key_pose(rig, frame, bones=None):
    for pb in rig.pose.bones:
        if bones and pb.name not in bones:
            continue
        pb.keyframe_insert("rotation_quaternion", frame=frame)


def rest(rig):
    for pb in rig.pose.bones:
        pb.rotation_quaternion = Quaternion()
        pb.location = (0, 0, 0)
    _upd()
