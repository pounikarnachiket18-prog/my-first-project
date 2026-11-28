"""The two friends: CC0 MakeHuman-based avatars (exported by tools/make_avatars.mjs), seated and talking.

Posing is done in world terms ("swing this bone N degrees about world X"), then keyed as
quaternions, so poses read the same whatever the rig's local bone axes are.
The avatar faces -Y at import (yaw +90 deg faces +X); `place()` turns it to face any direction.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector, Quaternion

from lib import core as C


def load(name, tint_top=None, tint_bottom=None, loc=(0, 0, 0), yaw=0.0):
    root, objs = C.import_glb(f"models/{name}.glb", name=name + "_root")
    arm = next(o for o in objs if o.type == "ARMATURE")
    for o in objs:
        if o.type == "MESH" and o.parent is None:          # importer's bone-shape icosphere
            o.hide_render = o.hide_viewport = True
    for o in objs:
        if o.type != "MESH":
            continue
        for m in o.data.materials:
            if not m or not m.use_nodes:
                continue
            p = m.node_tree.nodes.get("Principled BSDF")
            if not p:
                continue
            nm = o.name
            if nm == "body":                    # living skin: subsurface, soft sheen
                p.inputs["Subsurface Weight"].default_value = 0.22
                p.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
                p.inputs["Subsurface Scale"].default_value = 0.006
                p.inputs["Roughness"].default_value = 0.48
                p.inputs["Specular IOR Level"].default_value = 0.45
            elif nm in ("eyes",):
                p.inputs["Roughness"].default_value = 0.05
                p.inputs["Coat Weight"].default_value = 1.0
            elif "polo" in nm or "t-shirt" in nm or "tee" in nm:
                _tint(m, p, tint_top)
                p.inputs["Sheen Weight"].default_value = 0.6
                p.inputs["Roughness"].default_value = 0.8
            elif "pants" in nm:
                _tint(m, p, tint_bottom)
                p.inputs["Sheen Weight"].default_value = 0.4
                p.inputs["Roughness"].default_value = 0.85
            elif nm.startswith(("short", "braid", "long", "ponytail", "bob")):
                p.inputs["Roughness"].default_value = 0.42
                p.inputs["Coat Weight"].default_value = 0.0
                m.blend_method = "HASHED" if hasattr(m, "blend_method") else None
    root.location = loc
    root.rotation_euler = (0, 0, yaw)
    bpy.context.view_layer.update()
    return root, arm, objs


def _tint(m, p, hexc):
    if not hexc:
        return
    nt = m.node_tree
    src = p.inputs["Base Color"].links[0].from_socket if p.inputs["Base Color"].links else None
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = 1.0
    if src:
        nt.links.new(src, mx.inputs["A"])
    mx.inputs["B"].default_value = C.lin(hexc)
    nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])


# ------------------------------------------------------------------ posing
def swing(arm, bone, axis, deg):
    """Rotate `bone` about a WORLD axis through its head (applied on top of its current pose)."""
    pb = arm.pose.bones[bone]
    mw = arm.matrix_world
    axis_arm = (mw.to_3x3().inverted() @ Vector(axis)).normalized()
    head = pb.head.copy()
    R = Matrix.Translation(head) @ Quaternion(axis_arm, math.radians(deg)).to_matrix().to_4x4() @ Matrix.Translation(-head)
    pb.matrix = R @ pb.matrix
    bpy.context.view_layer.update()


def rest(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
    bpy.context.view_layer.update()


def key_pose(arm, f, bones=None):
    for pb in arm.pose.bones:
        if bones and pb.name not in bones:
            continue
        pb.keyframe_insert("rotation_quaternion", frame=f)


def fwd(root):
    """World forward of the avatar (the exported avatar faces -Y locally; yaw +90 deg faces +X)."""
    return (root.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()


def side(root):
    """World 'right-hand' axis of the avatar (its local -X)."""
    return (root.matrix_world.to_3x3() @ Vector((-1, 0, 0))).normalized()


CHILD = {"thigh": "calf", "calf": "foot", "foot": "ball", "upperarm": "lowerarm", "lowerarm": "hand",
         "hand": "middle_01", "spine_01": "spine_02", "spine_02": "spine_03", "spine_03": "neck_01", "neck_01": "head",
         "pelvis": "spine_01"}


def _child(bone):
    if bone in CHILD:
        return CHILD[bone]
    base, _, s = bone.rpartition("_")
    if base in CHILD:
        return f"{CHILD[base]}_{s}"
    # fingers: index_01_l -> index_02_l
    parts = bone.split("_")
    if len(parts) == 3 and parts[1] in ("01", "02"):
        return f"{parts[0]}_0{int(parts[1]) + 1}_{parts[2]}"
    return None


def bone_dir(arm, bone):
    """World direction of a bone = from its joint to its child's joint (import tails are arbitrary)."""
    mw = arm.matrix_world
    pb = arm.pose.bones[bone]
    ch = _child(bone)
    if ch and ch in arm.pose.bones:
        return (mw @ arm.pose.bones[ch].head - mw @ pb.head).normalized()
    par = pb.parent
    return (mw @ pb.head - mw @ par.head).normalized()


def aim_bone(arm, bone, direction):
    """Swing `bone` (minimal rotation about its joint) so it points along a world direction."""
    cur = bone_dir(arm, bone)
    want = Vector(direction).normalized()
    q = cur.rotation_difference(want)
    if q.angle < 1e-5:
        return
    swing(arm, bone, q.axis, math.degrees(q.angle))


def seated(arm, root, lean=0.12, l_arm=None, r_arm=None, head_turn=0.0, head_nod=0.0, legs_cross=False):
    """Natural seated pose. Arms: dict(upper=(f, s, z), fore=(f, s, z), hand=(f, s, z)) in the avatar's
    forward / outward / up frame."""
    rest(arm)
    F = fwd(root)
    R = side(root)                 # avatar's right
    U = Vector((0, 0, 1))
    for s, out in (("l", -R), ("r", R)):
        aim_bone(arm, f"thigh_{s}", F * 1.0 + out * 0.10 - U * 0.08)
        aim_bone(arm, f"calf_{s}", -U * 1.0 + F * 0.18 + out * 0.04)
        aim_bone(arm, f"foot_{s}", F * 1.0 - U * 0.55)
        aim_bone(arm, f"ball_{s}", F * 1.0 - U * 0.05)
    aim_bone(arm, "spine_01", U + F * lean * 0.6)
    aim_bone(arm, "spine_02", U + F * lean * 0.9)
    aim_bone(arm, "spine_03", U + F * lean * 1.1)
    aim_bone(arm, "neck_01", U + F * 0.22)
    dl = {"upper": (0.45, 0.16, -1.0), "fore": (1.0, -0.28, 0.12), "hand": (1.0, -0.2, -0.12)}
    for s, out, cfg in (("l", -R, l_arm or {}), ("r", R, r_arm or {})):
        c = {**dl, **cfg}
        for part, bone in (("upper", f"upperarm_{s}"), ("fore", f"lowerarm_{s}"), ("hand", f"hand_{s}")):
            f_, o_, z_ = c[part]
            aim_bone(arm, bone, F * f_ + out * o_ + U * z_)
        hd = F * c["hand"][0] + out * c["hand"][1] + U * c["hand"][2]
        for fn in ("index", "middle", "ring", "pinky"):
            for i, curl in ((1, 0.35), (2, 0.8), (3, 1.0)):
                aim_bone(arm, f"{fn}_0{i}_{s}", hd.normalized() - U * curl * c.get("curl", 0.55))
    if head_turn:
        swing(arm, "head", U, head_turn)
    if head_nod:
        swing(arm, "head", R, head_nod)


def seat_height(arm, root, seat_z):
    """Move the root so the pelvis sits on a seat at height seat_z."""
    bpy.context.view_layer.update()
    pel = arm.matrix_world @ arm.pose.bones["pelvis"].head
    root.location.z += (seat_z + 0.085) - pel.z
    bpy.context.view_layer.update()


# ------------------------------------------------------------------ performance
def shape_objs(objs):
    return [o for o in objs if o.type == "MESH" and o.data.shape_keys]


def talk(objs, f0, f1, seed=1, rate=7.0, amount=0.55):
    """Lip motion: visemes keyed at a syllable rate with natural variation and pauses."""
    rnd = random.Random(seed)
    vis = ["aa_02", "ey_eh_uh_04", "ow_08", "y_iy_ih_ix_06", "w_uw_07"]
    f = f0
    while f < f1:
        burst = rnd.randint(5, 14)
        for _ in range(burst):
            v = rnd.choice(vis)
            a = amount * rnd.uniform(0.5, 1.0)
            for o in shape_objs(objs):
                kb = o.data.shape_keys.key_blocks
                for name in vis + ["jawOpen"]:
                    if name in kb:
                        kb[name].value = 0.0
                        kb[name].keyframe_insert("value", frame=f)
                if v in kb:
                    kb[v].value = a
                    kb[v].keyframe_insert("value", frame=f + 1)
                if "jawOpen" in kb:
                    kb["jawOpen"].value = a * 0.35
                    kb["jawOpen"].keyframe_insert("value", frame=f + 1)
            f += max(2, int(24 / rate + rnd.uniform(-1, 1.5)))
            if f >= f1:
                break
        for o in shape_objs(objs):
            kb = o.data.shape_keys.key_blocks
            for name in vis + ["jawOpen"]:
                if name in kb:
                    kb[name].value = 0.0
                    kb[name].keyframe_insert("value", frame=f + 2)
        f += rnd.randint(6, 16)


def blink(objs, f0, f1, seed=3):
    rnd = random.Random(seed)
    f = f0 + rnd.randint(4, 30)
    while f < f1:
        for o in shape_objs(objs):
            kb = o.data.shape_keys.key_blocks
            for nm in ("eyeBlinkLeft", "eyeBlinkRight"):
                if nm in kb:
                    for df, v in ((0, 0.0), (2, 1.0), (4, 0.0)):
                        kb[nm].value = v
                        kb[nm].keyframe_insert("value", frame=f + df)
        f += rnd.randint(40, 110)


def smile(objs, f, amount=0.35):
    for o in shape_objs(objs):
        kb = o.data.shape_keys.key_blocks
        for nm in ("mouthSmileLeft", "mouthSmileRight", "cheekSquintLeft", "cheekSquintRight"):
            if nm in kb:
                kb[nm].value = amount if "mouth" in nm else amount * 0.5
                kb[nm].keyframe_insert("value", frame=f)
