"""Imported assets: BlendSwap scooter (CC-BY, MajorNightmare #26525), Breanna rider (CC0, daren #12450),
user-provided Honda City (Sketchfab Standard) and low-poly traffic.

Each loader exposes the same interface the procedural versions in lib.py had, so world.py can swap them in.
"""
import math
import os

import bpy  # noqa
import bmesh  # noqa
from mathutils import Matrix, Vector

from lib import empty, sphere, torus, mat, link

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(ROOT, "assets", "models")


def append_objects(path, keep):
    """Append objects whose name passes keep(name, obj_type). Returns list of new objects (linked to scene)."""
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = list(src.objects)
    out = []
    for o in dst.objects:
        if o is None:
            continue
        if keep(o.name, o.type):
            link(o)
            out.append(o)
        else:
            bpy.data.objects.remove(o)
    return out


def reparent(obj, parent):
    """Parent keeping world transform (parent matrices must be up to date)."""
    mw = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_parent_inverse = parent.matrix_world.inverted()
    obj.matrix_world = mw


# --------------------------------------------------------------------------------------------- scooter
SC_S = 0.228          # BlendSwap units -> metres (wheelbase 5.61 -> 1.28 m)
SC_MID = 0.375        # BS y of the wheelbase midpoint
STEER_PARTS = ("Mirror", "Stearing", "Brake.Lever.FR", "Light.FR", "Spedo", "Grips", "Handle.Bars", "Brake.Lines.FR",
               "Shock.Cylinder.FR", "Brake.Assm.FR", "Spring.Shock.FR", "Fender.FR", "Brake.Hose.FR")


class BSScooter:
    """Same interface as lib.Scooter: root, lean, steer, fw, rw, R, wb, m_ind_L, ind_light, ind_light_r, seat_pt,
    grip_L/R (obj, offset), foot_L/R, beam."""

    def __init__(self, n="sc"):
        objs = append_objects(os.path.join(MODELS, "bs_scooter", "scooter.blend"),
                              lambda nm, t: t == "MESH" and not nm.startswith(("ShadowCaster", "Sphere", "Emblem")))
        self.root = empty(f"{n}_root")
        self.lean = empty(f"{n}_lean", parent=self.root)
        self.R = 1.0 * SC_S
        self.wb = 5.61 * SC_S
        # BS-space frame: front is -Y in the file, so rotate 180 deg and scale
        self.bs = empty(f"{n}_bs", (0, SC_MID * SC_S, 0), self.lean, (0, 0, math.pi))
        self.bs.scale = (SC_S,) * 3
        self.steer_base = empty(f"{n}_steerbase", (-0.01, -1.09, 4.22), self.bs, (-0.31, 0, 0))
        self.steer = empty(f"{n}_steer", parent=self.steer_base)
        self.steer.rotation_mode = "XYZ"
        bpy.context.view_layer.update()
        self.fw = empty(f"{n}_fw", parent=self.steer)
        self.fw.matrix_world = self.bs.matrix_world @ Matrix.Translation((0, -2.43, 1.02))
        self.rw = empty(f"{n}_rw", (0, 3.18, 1.02), self.bs)
        bpy.context.view_layer.update()
        self.objs = objs
        for o in objs:
            if o.parent is not None and o.parent in objs:
                continue
            nm = o.name
            if nm.startswith(("Tire.FR", "Rim.FR")):
                tgt = self.fw
            elif nm.startswith(("Tire.BK", "Rim.BK", "Axel.Rear")):
                tgt = self.rw
            elif nm.startswith(STEER_PARTS):
                tgt = self.steer
            else:
                tgt = self.bs
            # object world matrix in the file was identity-rooted: express it in bs space first
            local = o.matrix_world.copy()
            o.parent = tgt
            o.matrix_parent_inverse = Matrix.Identity(4)
            o.matrix_world = self.bs.matrix_world @ local
        bpy.context.view_layer.update()
        # ---- indicators (amber), headlight, tail light
        self.m_ind_L = mat("ind_L", (0.7, 0.3, 0.02), 0.2, emit=(1.0, 0.38, 0.0), emit_strength=0.0)
        m_ind_off = mat("ind_R", (0.7, 0.3, 0.02), 0.2)
        r = 0.17
        self.ind_FL = sphere(f"{n}_ind_FL", r, (1.28, -1.12, 4.52), self.m_ind_L, self.steer_base, scale=(1.4, 1.0, 0.8))
        self.ind_FR = sphere(f"{n}_ind_FR", r, (-1.28, -1.12, 4.52), m_ind_off, self.steer_base, scale=(1.4, 1.0, 0.8))
        self._fix_child(self.ind_FL, self.steer, (1.28, -1.12, 4.52))
        self._fix_child(self.ind_FR, self.steer, (-1.28, -1.12, 4.52))
        self.ind_RL = sphere(f"{n}_ind_RL", r, (0.30, 3.88, 2.57), self.m_ind_L, self.bs, scale=(1.3, 1.0, 0.8))
        self.ind_RR = sphere(f"{n}_ind_RR", r, (-0.30, 3.88, 2.57), m_ind_off, self.bs, scale=(1.3, 1.0, 0.8))
        # point lights that throw amber on the road / rider
        ld = bpy.data.lights.new(f"{n}_indlight", "POINT")
        ld.color = (1.0, 0.45, 0.05)
        ld.energy = 0.0
        ld.shadow_soft_size = 0.03
        self.ind_light = bpy.data.objects.new(f"{n}_indlight", ld)
        link(self.ind_light)
        self.ind_light.parent = self.ind_FL
        self.ind_light.location = (0.0, -0.3, 0)
        ld2 = bpy.data.lights.new(f"{n}_indlight_r", "POINT")
        ld2.color = (1.0, 0.45, 0.05)
        ld2.energy = 0.0
        ld2.shadow_soft_size = 0.03
        self.ind_light_r = bpy.data.objects.new(f"{n}_indlight_r", ld2)
        link(self.ind_light_r)
        self.ind_light_r.parent = self.ind_RL
        self.ind_light_r.location = (0, 0.3, 0)
        # headlight spot (points forward = -Y in bs space, slightly down)
        sd = bpy.data.lights.new(f"{n}_beam", "SPOT")
        sd.energy = 260
        sd.spot_size = math.radians(55)
        sd.spot_blend = 0.6
        sd.color = (1.0, 0.95, 0.85)
        sd.shadow_soft_size = 0.05
        self.beam = bpy.data.objects.new(f"{n}_beam", sd)
        link(self.beam)
        self.beam.parent = self.steer
        bpy.context.view_layer.update()
        hp = self.bs.matrix_world @ Vector((0, -1.75, 4.6))
        fwd = (self.bs.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
        dirv = (fwd + Vector((0, 0, -0.18))).normalized()
        self.beam.matrix_world = Matrix.Translation(hp) @ dirv.to_track_quat("-Z", "Y").to_matrix().to_4x4()
        # glowing headlight lens + tail light
        m_head = mat("sc_headglow", (1, 1, 0.95), 0.1, emit=(1.0, 0.96, 0.88), emit_strength=6.0)
        m_tail = mat("sc_tailglow", (0.6, 0.02, 0.02), 0.2, emit=(1.0, 0.03, 0.02), emit_strength=4.0)
        for o in objs:
            if o.name.startswith("Light.FR.running") and o.data.materials and "Glass" in o.data.materials[0].name:
                o.data.materials[0] = m_head
            if o.name.startswith("Light.Rear.Break") and o.data.materials and "Glass" in o.data.materials[0].name:
                o.data.materials[0] = m_tail
        # rider attach points (in lean space)
        self.seat_pt = Vector((0, -0.36, 0.86))
        g_l = empty(f"{n}_grip_L", parent=self.steer)
        g_r = empty(f"{n}_grip_R", parent=self.steer)
        bpy.context.view_layer.update()
        g_l.matrix_world = self.bs.matrix_world @ Matrix.Translation((1.66, -0.8, 4.83))
        g_r.matrix_world = self.bs.matrix_world @ Matrix.Translation((-1.66, -0.8, 4.83))
        self.grip_L = (g_l, Vector((0, 0, 0)))
        self.grip_R = (g_r, Vector((0, 0, 0)))
        # metre-scale, +Y-forward frame that follows the handlebar (for cameras mounted on the bars)
        self.steer_m = empty(f"{n}_steer_m", parent=self.steer)
        bpy.context.view_layer.update()
        self.steer_m.matrix_world = self.lean.matrix_world @ Matrix.Translation((0, 0.26, 0))
        self.foot_L = Vector((-0.12, 0.16, 0.34))
        self.foot_R = Vector((0.12, 0.16, 0.34))

    def _fix_child(self, ob, parent, bs_loc):
        bpy.context.view_layer.update()
        mw = self.bs.matrix_world @ Matrix.Translation(bs_loc)
        ob.parent = parent
        ob.matrix_parent_inverse = Matrix.Identity(4)
        bpy.context.view_layer.update()
        ob.matrix_world = mw


def scooter_lift_for_roll(roll):
    """Lift so the lowest point of the leaning scooter stays at/above the road (lean-space x,z points)."""
    pts = [(-0.49, 1.33), (-0.41, 1.10), (-0.28, 0.55), (-0.28, 0.92), (-0.14, 0.87), (-0.1, 0.2)]
    best = 0.0
    for x, z in pts:
        zz = -x * math.sin(roll) + z * math.cos(roll)
        best = max(best, -zz)
    return best


# --------------------------------------------------------------------------------------------- rider
BR_S = 0.288          # Breanna 5.56 units -> 1.60 m
BR_KEEP = ("rig", "BriannaMesh", "StrandHair", "Circle", "belt", "Cylinder", "Torus")


def _dominant_group(me_obj):
    names = {g.index: g.name for g in me_obj.vertex_groups}
    dom = []
    for v in me_obj.data.vertices:
        best, bw = "", 0.0
        for g in v.groups:
            if g.weight > bw:
                best, bw = names[g.group], g.weight
        dom.append(best)
    return dom


def _part(gname):
    g = gname
    if any(k in g for k in ("head", "neck", "jaw", "eye", "hand", "palm", "f_", "thumb")):
        return "skin"
    if any(k in g for k in ("foot", "toe")):
        return "shoe"
    if any(k in g for k in ("thigh", "shin", "hips")):
        return "jeans"
    return "jacket"


class BRider:
    """Breanna re-dressed: black biker jacket, dark denim, white sneakers, white helmet with smoked visor.
    root: empty at the pelvis, facing +Y. Pose through Rigify IK controls (hand.ik / foot.ik) + torso/neck/head."""

    def __init__(self, n="rider"):
        objs = append_objects(os.path.join(MODELS, "bs_breanna", "Breanna_2.blend"),
                              lambda nm, t: nm.startswith(BR_KEEP))
        self.objs = objs
        self.rig = next(o for o in objs if o.name.startswith("rig") and o.type == "ARMATURE")
        self.body = next(o for o in objs if o.name.startswith("BriannaMesh"))
        self.hair = next(o for o in objs if o.name.startswith("StrandHair"))
        rig = self.rig
        bpy.context.view_layer.update()
        pb = rig.pose.bones
        hips_w = rig.matrix_world @ pb["hips"].head
        # root empty; rig child so that hips sit at root origin. Model faces -Y in file -> rotate 180.
        self.root = empty(f"{n}_root")
        self.root.rotation_mode = "QUATERNION"
        self.rig_off = Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Scale(BR_S, 4) @ Matrix.Translation(-hips_w)
        for o in objs:
            if o.parent is None:
                mw = o.matrix_world.copy()
                o.parent = self.root
                o.matrix_parent_inverse = Matrix.Identity(4)
                o.matrix_basis = self.rig_off @ mw
        # IK mode for arms & legs
        for b in ("hand.ik.L", "hand.ik.R", "foot.ik.L", "foot.ik.R"):
            if "ikfk_switch" in pb[b]:
                pb[b]["ikfk_switch"] = 1.0  # 1 = IK in this rig
                pb[b]["auto_stretch"] = 0.0
        for o in objs:
            o.modifiers.foreach_set if False else None
            for m in o.modifiers:
                if m.type == "SUBSURF":
                    m.levels = 1
                    m.render_levels = 1
        # curl fingers around the grips (old-Rigify finger masters curl when scaled down on Y)
        for side in ("L", "R"):
            for fn, sy in (("f_index", 0.45), ("f_middle", 0.42), ("f_ring", 0.42), ("f_pinky", 0.45), ("thumb", 0.7)):
                b = pb.get(f"{fn}.{side}")
                if b:
                    for k in ("bend_01", "bend_02", "bend_03"):
                        if k in b:
                            b[k] = 0.8
                    b.scale = (1.0, sy, 1.0)
        self._materials()
        self._helmet(n)
        bpy.context.view_layer.update()
        self.rest = {b.name: b.matrix.copy() for b in pb}

    # ------------------------------------------------------------------ look
    def _materials(self):
        skin = mat("br_skin", (0.52, 0.33, 0.23), 0.45, sss=0.15)
        jacket = mat("br_jacket", (0.03, 0.03, 0.033), 0.55, coat=0.15)
        jeans = mat("br_jeans", (0.06, 0.09, 0.16), 0.8)
        shoe = mat("br_shoe", (0.88, 0.88, 0.86), 0.55)
        hairm = mat("br_hair", (0.018, 0.012, 0.009), 0.35)
        lips = mat("br_lips", (0.42, 0.12, 0.12), 0.35)
        lash = mat("br_lash", (0.01, 0.01, 0.01), 0.6)
        me = self.body.data
        me.materials.clear()
        for m in (skin, lash, skin, shoe, lips, jacket, jeans):
            me.materials.append(m)
        dom = _dominant_group(self.body)
        slot = {"skin": 0, "shoe": 3, "jacket": 5, "jeans": 6}
        for p in me.polygons:
            if p.material_index in (1, 4):
                continue
            from collections import Counter
            c = Counter(_part(dom[v]) for v in p.vertices).most_common(1)[0][0]
            p.material_index = slot[c]
        self.hair.data.materials.clear()
        self.hair.data.materials.append(hairm)
        eye_mats = {"IRIS": mat("br_iris", (0.09, 0.05, 0.025), 0.2), "pupil": mat("br_pupil", (0.05, 0.028, 0.015), 0.15),
                    "Eyeball": mat("br_eyeball", (0.85, 0.83, 0.8), 0.15)}
        for o in self.objs:
            if o.name.startswith("Circle") and o.type == "MESH":
                o.hide_render = False
                o.hide_viewport = False
                for i, m in enumerate(o.data.materials):
                    if m and m.name.split(".")[0] in eye_mats:
                        o.data.materials[i] = eye_mats[m.name.split(".")[0]]
        for o in self.objs:
            if o.name.startswith(("Cylinder", "Torus", "belt")):
                o.hide_render = True
                o.hide_viewport = True

    def _helmet(self, n):
        """Open-face white helmet with smoked visor flipped half up, child of the head bone."""
        rig = self.rig
        bpy.context.view_layer.update()
        pbh = rig.pose.bones["head"]
        m_helm = mat("br_helmet", (0.93, 0.93, 0.91), 0.22, coat=1.0)
        m_visor = mat("br_visor", (0.02, 0.02, 0.025), 0.04, metal=0.6)
        m_stripe = mat("br_hstripe", (0.95, 0.75, 0.05), 0.3)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.0)
        # cut the face opening and the lower half
        kill = [v for v in bm.verts if v.co.z < -0.25 or (v.co.y < -0.35 and v.co.z < 0.38)]
        bmesh.ops.delete(bm, geom=kill, context="VERTS")
        me = bpy.data.meshes.new(f"{n}_helmet")
        bm.to_mesh(me)
        bm.free()
        hel = bpy.data.objects.new(f"{n}_helmet", me)
        link(hel)
        me.materials.append(m_helm)
        for p in me.polygons:
            p.use_smooth = True
        sol = hel.modifiers.new("solid", "SOLIDIFY")
        sol.thickness = 0.06
        # visor: a sphere band in front
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.04)
        keep = [v for v in bm.verts if v.co.y < -0.25 and -0.05 < v.co.z < 0.55]
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in keep], context="VERTS")
        me2 = bpy.data.meshes.new(f"{n}_visor")
        bm.to_mesh(me2)
        bm.free()
        vis = bpy.data.objects.new(f"{n}_visor", me2)
        link(vis)
        me2.materials.append(m_visor)
        for p in me2.polygons:
            p.use_smooth = True
        self.helmet, self.visor = hel, vis
        # place in bone space: head bone (file units) -> helmet centre slightly above/behind the head bone head
        for ob in (hel, vis):
            ob.parent = rig
            ob.parent_type = "BONE"
            ob.parent_bone = "head"
        self.helmet_fit(0.47, 0.10, 0.0, 0.49, 10)
        self._tuck_hair()

    def _tuck_hair(self):
        """Pull hair vertices that would poke through the helmet shell back inside it (rest pose)."""
        bpy.context.view_layer.update()
        hm = self.helmet.matrix_world
        hinv = hm.inverted()
        hw = self.hair.matrix_world
        hwinv = hw.inverted()
        n = 0
        for v in self.hair.data.vertices:
            pl = hinv @ (hw @ v.co)
            if pl.z > -0.3 and pl.length > 0.9:
                pl = pl * (0.88 / pl.length)
                v.co = hwinv @ (hm @ pl)
                n += 1
        return n

    def helmet_fit(self, up, fwd, side, scale, tilt=0.0):
        """Position in head-bone space (bone y axis = up the head, file units). Tunable from tests."""
        L = self.rig.data.bones["head"].length
        for ob in (self.helmet, self.visor):
            ob.matrix_parent_inverse = Matrix.Identity(4)
            # parent_bone space origin is the bone TAIL; bone y points up the head; -z ~ forward? set by test
            ob.location = (side, -L + up, fwd)
            ob.rotation_euler = (math.radians(-90 + tilt), 0, 0)
            ob.scale = (scale,) * 3
        self.visor.rotation_euler = (math.radians(-90 + tilt - 25), 0, 0)

    # ------------------------------------------------------------------ posing helpers
    def set_bone_world(self, name, world_loc, world_rot=None):
        """Place an IK control at a world position (keeps its rest orientation unless world_rot (3x3) given)."""
        rig = self.rig
        pb = rig.pose.bones[name]
        inv = rig.matrix_world.inverted()
        rest = self.rest[name]
        if world_rot is None:
            rot = rest.to_3x3().normalized()
        else:
            rot = (inv.to_3x3().normalized() @ world_rot)
        m = rot.to_4x4()
        m.translation = inv @ Vector(world_loc)
        pb.matrix = m

    def grip_world(self, side, grip_pos, root_mw):
        """World matrix for hand.ik so the palm wraps a handlebar grip at grip_pos (palm down, fingers forward-out)."""
        sx = -1 if side == "L" else 1
        r3 = root_mw.to_3x3().normalized()
        y = (r3 @ Vector((sx * 0.25, 1, -0.35))).normalized()
        z = (r3 @ Vector((0, 0.3, 1))).normalized()
        x = y.cross(z).normalized()
        z = x.cross(y)
        rot = Matrix((x, y, z)).transposed()
        wrist = Vector(grip_pos) - y * 0.075 + z * 0.025
        return wrist, rot

    def key_bones(self, frame, names):
        for nm in names:
            pb = self.rig.pose.bones[nm]
            pb.keyframe_insert("location", frame=frame)
            if pb.rotation_mode == "QUATERNION":
                pb.keyframe_insert("rotation_quaternion", frame=frame)
            else:
                pb.keyframe_insert("rotation_euler", frame=frame)

    def rot_bone(self, name, euler):
        from mathutils import Euler
        pb = self.rig.pose.bones[name]
        q = Euler(euler).to_quaternion()
        if pb.rotation_mode == "QUATERNION":
            pb.rotation_quaternion = q
        else:
            pb.rotation_euler = Euler(euler, pb.rotation_mode)


# --------------------------------------------------------------------------------------------- traffic
def _new_objects(before):
    return [o for o in bpy.context.scene.objects if o.name not in before]


def _car_lights(n, parent, front_y, half_w, z, rear_y, tail_z, head_on=True):
    """Spot headlights + small emissive lamps (in the car root frame: +Y forward)."""
    m_h = mat("car_head", (1, 1, 0.95), 0.1, emit=(1.0, 0.95, 0.82), emit_strength=8.0 if head_on else 0.0)
    m_t = mat("car_tail", (0.5, 0.02, 0.02), 0.2, emit=(1.0, 0.03, 0.02), emit_strength=5.0)
    out = []
    for sx in (-1, 1):
        sphere(f"{n}_hl{sx}", 0.06, (sx * half_w, front_y, z), m_h, parent, scale=(1.0, 0.4, 0.8))
        sphere(f"{n}_tl{sx}", 0.05, (sx * half_w, rear_y, tail_z), m_t, parent, scale=(1.2, 0.4, 0.8))
        if head_on:
            sd = bpy.data.lights.new(f"{n}_beam{sx}", "SPOT")
            sd.energy = 350
            sd.spot_size = math.radians(60)
            sd.spot_blend = 0.7
            sd.color = (1.0, 0.94, 0.82)
            sd.shadow_soft_size = 0.05
            b = bpy.data.objects.new(f"{n}_beam{sx}", sd)
            link(b)
            b.parent = parent
            b.location = (sx * half_w, front_y + 0.05, z)
            b.rotation_euler = (math.radians(82), 0, 0)   # -Z (light dir) -> +Y, tipped slightly down
            out.append(b)
    rl = bpy.data.lights.new(f"{n}_tailglow", "POINT")
    rl.energy = 6
    rl.color = (1.0, 0.05, 0.03)
    ro = bpy.data.objects.new(f"{n}_tailglow", rl)
    link(ro)
    ro.parent = parent
    ro.location = (0, rear_y - 0.3, tail_z)
    return out


class CityCar:
    """User's Honda City E II 1984 (glTF, Sketchfab Standard licence). Badges hidden. root: +Y forward, z=0 ground.
    body: child that gets pitch/lift; wheels: 4 empties spun about X."""

    def __init__(self, n="city", paint=None):
        before = {o.name for o in bpy.context.scene.objects}
        bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, "c1d7c937-honda_city_e_ii_1984", "scene.gltf"))
        new = _new_objects(before)
        for o in new:   # the game model ships door/bonnet animations: drop them
            o.animation_data_clear()
        for a in list(bpy.data.actions):
            if a.users == 0:
                bpy.data.actions.remove(a)
        top = [o for o in new if o.parent is None]
        self.root = empty(f"{n}_root")
        self.body = empty(f"{n}_body", parent=self.root)
        self.model = empty(f"{n}_model", (0, 0, 0.22), self.body, (0, 0, math.pi))
        bpy.context.view_layer.update()
        for o in top:
            mw = o.matrix_world.copy()
            o.parent = self.model
            o.matrix_parent_inverse = Matrix.Identity(4)
            o.matrix_world = self.model.matrix_world @ mw
        bpy.context.view_layer.update()
        self.R = 0.27
        self.wb = 2.22
        self.wheels = []
        for tag, (x, y) in {"LF": (0.7, -1.11), "RF": (-0.7, -1.11), "LR": (0.7, 1.11), "RR": (-0.7, 1.11)}.items():
            w = empty(f"{n}_w{tag}", (x, y, 0.05), self.model)
            bpy.context.view_layer.update()
            for o in new:
                pn = o.parent.name if o.parent else ""
                if o.type == "MESH" and (pn.startswith((f"tyre_{tag}", f"rim_{tag}", f"HON_rotor{tag}"))):
                    reparent(o, w)
            self.wheels.append(w)
        hide_keys = ("Badge", "steeringWheel_a_0_[label")
        for o in new:
            pn = o.parent.name if o.parent else ""
            if o.type == "MESH" and any(k in pn for k in hide_keys):
                o.hide_render = True
                o.hide_viewport = True
            if o.type == "MESH":
                for i, m in enumerate(o.data.materials):
                    if m and m.name.startswith("LIGHT_Headlights") or (m and "Headlights" in m.name):
                        o.data.materials[i] = mat("city_headglow", (1, 1, 0.95), 0.1, emit=(1.0, 0.95, 0.85), emit_strength=10.0)
                    elif m and ("Tail_Lights" in m.name or "Brake_Lights" in m.name):
                        o.data.materials[i] = mat("city_tailglow", (0.5, 0.02, 0.02), 0.2, emit=(1.0, 0.03, 0.02), emit_strength=6.0)
        if paint:
            for o in new:
                if o.type == "MESH":
                    for i, m in enumerate(o.data.materials):
                        if m and m.name.startswith("SF_carpaint"):
                            o.data.materials[i] = mat(f"{n}_paint", paint, 0.25, coat=1.0)
        self.objs = new
        # headlight beams (front is +Y in root frame after the 180 deg turn)
        _car_lights(n, self.body, 1.62, 0.57, 0.62, -1.55, 0.76, head_on=True)


_AI_CACHE = {}


class LowPolyCar:
    """One vehicle from the user's low-poly traffic pack (Ai.fbx). kind: Cubara | Liga | Terra."""

    def __init__(self, kind, n=None, head_on=True):
        n = n or f"lp_{kind}"
        before = {o.name for o in bpy.context.scene.objects}
        bpy.ops.import_scene.fbx(filepath=os.path.join(MODELS, "6f93ec72-traffic-ai-vehicles-lowpoly", "source", "Ai.fbx"))
        new = _new_objects(before)
        body = next(o for o in new if o.name.startswith(f"Body{kind}") or o.name == kind or o.name.startswith(kind + "."))
        bb = [body.matrix_world @ Vector(c) for c in body.bound_box]
        mn = Vector([min(p[i] for p in bb) for i in range(3)])
        mx = Vector([max(p[i] for p in bb) for i in range(3)])
        keep = [body]
        for o in new:
            if o is body or o.type != "MESH":
                continue
            pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
            c = sum(pts, Vector()) / 8
            if mn.x - 0.3 < c.x < mx.x + 0.3 and mn.y - 0.3 < c.y < mx.y + 0.3 and (o.name.startswith("Graphic")):
                keep.append(o)
        ground = min(min((o.matrix_world @ Vector(c)).z for c in o.bound_box) for o in keep)
        centre = (mn + mx) / 2
        for o in new:
            if o not in keep:
                bpy.data.objects.remove(o, do_unlink=True)
        self.root = empty(f"{n}_root")
        self.body = empty(f"{n}_body", parent=self.root)
        self.model = empty(f"{n}_model", (0, 0, 0), self.body, (0, 0, math.pi))   # pack faces -Y
        bpy.context.view_layer.update()
        for o in keep:
            mw = Matrix.Translation(-Vector((centre.x, centre.y, ground))) @ o.matrix_world
            o.parent = self.model
            o.matrix_parent_inverse = Matrix.Identity(4)
            o.matrix_world = self.model.matrix_world @ mw
        self.length = mx.y - mn.y
        self.half_w = (mx.x - mn.x) / 2
        self.objs = keep
        self.R = 0.35
        self.wheels = []
        L = self.length / 2
        _car_lights(n, self.body, L - 0.05, self.half_w - 0.22, 0.62, -L + 0.05, 0.8, head_on=head_on)


# --------------------------------------------------------------------------------------------- officers
MAN_FILE = os.path.join(MODELS, "bs_man", "man_rigged.blend")   # "Rigged Man basemesh", abdoubouam, CC0


def _man_part(g):
    if any(k in g for k in ("head", "neck", "jaw", "eye", "hand", "palm", "finger", "thumb")):
        return "skin"
    if any(k in g for k in ("foot", "toe")):
        return "shoe"
    if any(k in g for k in ("thigh", "shin", "hips", "pelvis")):
        return "trousers"
    if any(k in g for k in ("forearm", "upper_arm")):
        return "sleeve"
    return "torso"


class RigMan:
    """CC0 Rigify basemesh dressed as a middle-aged officer (shirt / Nehru jacket / trousers / shoes, hair, mustache,
    belly). root faces +Y like lib.Person; posed through FK controls by world-rotation retargeting."""

    FK = ("torso", "hips", "spine", "ribs", "neck", "head", "upper_arm.L", "forearm.L", "hand.L", "upper_arm.R", "forearm.R",
          "hand.R", "thigh.L", "shin.L", "foot.L", "thigh.R", "shin.R", "foot.R")

    def __init__(self, n, skin, shirt, trousers, shoes=(0.03, 0.025, 0.02), jacket=None, hair=(0.03, 0.03, 0.03),
                 hair_style="short", mustache=False, glasses=False, belly=1.0):
        objs = append_objects(MAN_FILE, lambda nm, t: (nm == "rig" or nm.startswith("rig.") or nm.startswith("Basemesh_FullbodyMale")))
        self.rig = next(o for o in objs if o.type == "ARMATURE")
        self.body = next(o for o in objs if o.type == "MESH")
        self.root = empty(f"{n}_root")
        rig, body = self.rig, self.body
        pb = rig.pose.bones
        for b in pb:
            b.location = (0, 0, 0)
            b.rotation_quaternion = (1, 0, 0, 0)
            b.rotation_euler = (0, 0, 0)
            b.scale = (1, 1, 1)
        for b in ("hand_ik.L", "hand_ik.R", "foot_ik.L", "foot_ik.R"):
            if b in pb and "ikfk_switch" in pb[b]:
                pb[b]["ikfk_switch"] = 1.0   # this Rigify version: 1 = FK
        # the IK/FK switch drivers are scripted (blocked without auto-run): hard-wire FK instead
        if rig.animation_data:
            for d in list(rig.animation_data.drivers):
                if d.data_path.endswith(('constraints["ik"].influence', 'constraints["fk"].influence')):
                    rig.animation_data.drivers.remove(d)
            rig.animation_data.action = None
        for b in pb:
            for c in b.constraints:
                if c.name == "ik":
                    c.influence = 0.0
                elif c.name == "fk":
                    c.influence = 1.0
        bpy.context.view_layer.update()
        # rig faces -Y: turn it to face +Y under root
        mw = rig.matrix_world.copy()
        rig.parent = self.root
        rig.matrix_parent_inverse = Matrix.Identity(4)
        rig.matrix_basis = Matrix.Rotation(math.pi, 4, "Z") @ mw
        bmw = body.matrix_world.copy()
        for m in list(body.modifiers):
            if m.type == "PARTICLE_SYSTEM":
                body.modifiers.remove(m)
            elif m.type == "MULTIRES":   # its sculpt data spikes at the mouth corners: use plain subsurf instead
                m.show_render = m.show_viewport = False
            elif m.type == "CORRECTIVE_SMOOTH":
                m.show_render = m.show_viewport = False
        body.parent = rig
        body.matrix_parent_inverse = Matrix.Identity(4)
        bpy.context.view_layer.update()
        body.matrix_world = Matrix.Rotation(math.pi, 4, "Z") @ bmw
        self.hair_style = hair_style
        self._dress(n, skin, shirt, trousers, shoes, jacket, hair, "bald", belly)
        ss = body.modifiers.new("subsurf", "SUBSURF")
        ss.levels = 1
        ss.render_levels = 1
        self._extras(n, hair, mustache, glasses)
        bpy.context.view_layer.update()

    def _dress(self, n, skin, shirt, trousers, shoes, jacket, hair, hair_style, belly):
        body = self.body
        me = body.data
        m_skin = mat(f"{n}_skin", skin, 0.5, sss=0.12)
        m_shirt = mat(f"{n}_shirt", shirt, 0.75)
        m_jacket = mat(f"{n}_jacket", jacket, 0.7) if jacket else m_shirt
        m_trou = mat(f"{n}_trousers", trousers, 0.7)
        m_shoe = mat(f"{n}_shoes", shoes, 0.35, coat=0.4)
        m_hair = mat(f"{n}_hairm", hair, 0.6)
        me.materials.clear()
        for m in (m_skin, m_shirt, m_jacket, m_trou, m_shoe, m_hair):
            me.materials.append(m)
        dom = _dominant_group(body)
        # rest-space helpers (mesh local coords; model faces -Y, z up)
        zs = [v.co.z for v in me.vertices]
        ztop, zbot = max(zs), min(zs)
        H = ztop - zbot
        cloth = body.vertex_groups.new(name="cloth")
        bel = body.vertex_groups.new(name="belly")
        head_vs = [v for v in me.vertices if _man_part(dom[v.index]) == "skin" and "head" in dom[v.index]]
        hz = max(v.co.z for v in head_vs) if head_vs else ztop
        cloth_idx = []
        from collections import Counter
        hips_g = [v.co.z for v in me.vertices if "hips" in dom[v.index]]
        belt_z = (max(hips_g) if hips_g else zbot + 0.55 * H) - 0.02 * H / 1.75
        for p in me.polygons:
            parts = Counter(_man_part(dom[v]) for v in p.vertices).most_common(1)[0][0]
            c = p.center
            if parts == "skin":
                idx = 0
                if "head" in dom[p.vertices[0]]:
                    scalp = c.z > hz - 0.085 * H / 1.75 and c.y > -0.02
                    if hair_style == "short":
                        scalp = scalp or (c.z > hz - 0.13 * H / 1.75 and c.y > 0.04)
                    elif hair_style == "receding":
                        scalp = c.z > hz - 0.13 * H / 1.75 and c.y > 0.06 and c.z < hz - 0.03 * H / 1.75
                    elif hair_style == "bald":
                        scalp = False
                    if scalp:
                        idx = 5
            elif parts in ("torso", "trousers") and c.z > belt_z:
                idx = 2
            elif parts == "torso":
                idx = 3
            elif parts == "sleeve":
                idx = 1
            elif parts == "trousers":
                idx = 3
            else:
                idx = 4
            p.material_index = idx
            if idx in (1, 2, 3, 4):
                cloth_idx.extend(p.vertices)
        cloth.add(list(set(cloth_idx)), 1.0, "REPLACE")
        # pot belly: gaussian bump on the lower front torso
        bc = None
        hips = [v.co for v in me.vertices if "hips" in dom[v.index] or "spine" in dom[v.index]]
        if hips:
            cx = sum(h.x for h in hips) / len(hips)
            cz = sum(h.z for h in hips) / len(hips) + 0.06 * H / 1.75
            front = min(h.y for h in hips)
            bc = Vector((cx, front, cz))
            for v in me.vertices:
                d = (v.co - bc)
                w = math.exp(-((d.x / 0.17) ** 2 + (d.z / 0.15) ** 2)) * (1.0 if v.co.y < front + 0.15 else 0.0)
                if w > 0.02:
                    bel.add([v.index], w, "REPLACE")
        # modifiers before multires: soften muscles under clothes, add cloth thickness and belly
        mods = body.modifiers
        sm = mods.new("cloth_smooth", "SMOOTH")
        sm.factor = 0.9
        sm.iterations = 12
        sm.vertex_group = "cloth"
        dp = mods.new("cloth_thick", "DISPLACE")
        dp.strength = 0.012
        dp.mid_level = 0.0
        dp.vertex_group = "cloth"
        bd = mods.new("belly", "DISPLACE")
        bd.strength = 0.14 * max(0.0, belly - 0.95) / 0.35
        self._dbg_belly = (bc, sum(1 for v in me.vertices if any(g.group == bel.index for g in v.groups)))
        bd.mid_level = 0.0
        bd.vertex_group = "belly"
        # move the three new ones right after CorrectiveSmooth (before Multires)
        for nm in ("cloth_smooth", "cloth_thick", "belly"):
            with bpy.context.temp_override(object=body):
                bpy.ops.object.modifier_move_to_index(modifier=nm, index=[m.name for m in mods].index("Multires"))

    def _extras(self, n, hair, mustache, glasses):
        """Mustache / spectacles placed from the rest-pose face geometry, then bone-parented to the head."""
        rig, body = self.rig, self.body
        bpy.context.view_layer.update()
        mw = body.matrix_world
        me = body.data
        dom = _dominant_group(body)
        head = [mw @ v.co for v in me.vertices if "head" in dom[v.index]]
        self.props = []
        if not head:
            return
        hz = max(p.z for p in head)
        H = hz - min((mw @ v.co).z for v in me.vertices)
        k = H / 1.75
        band = [p for p in head if hz - 0.20 * k < p.z < hz - 0.10 * k and abs(p.x - mw.translation.x) < 0.03 * k]
        nose = max(band, key=lambda p: p.y)          # root faces +Y
        def attach(ob, world_loc, scl, rot=Matrix.Identity(4)):
            ob.parent = rig
            ob.parent_type = "BONE"
            ob.parent_bone = "head"
            bpy.context.view_layer.update()
            ob.matrix_world = Matrix.Translation(world_loc) @ rot @ Matrix.Scale(scl, 4)
            self.props.append(ob)
        # the basemesh has no eyeballs: add them (white + dark iris), sitting in the sockets
        m_w = mat("om_eyewhite", (0.78, 0.76, 0.72), 0.2)
        m_i = mat("om_iris", (0.04, 0.025, 0.015), 0.15)
        for sx in (-1, 1):
            e = sphere(f"{n}_eye{sx}", 0.0115, (0, 0, 0), m_w, None)
            attach(e, nose + Vector((sx * 0.031, -0.044, 0.024)) * k, k)
            ir = sphere(f"{n}_iris{sx}", 0.0058, (0, 0, 0), m_i, None, scale=(1, 0.5, 1))
            attach(ir, nose + Vector((sx * 0.031, -0.0335, 0.024)) * k, k)
        # hair cap fitted over the skull
        if self.hair_style != "bald":
            upper = [p for p in head if p.z > nose.z + 0.03 * k]
            cx = sum(p.x for p in upper) / len(upper)
            cy = sum(p.y for p in upper) / len(upper)
            r = max(((p.x - cx) ** 2 + (p.y - cy) ** 2) ** 0.5 for p in upper if p.z > hz - 0.06 * k) + 0.006 * k
            cz = hz - r * 1.02
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0)
            fy = cy  # +Y is the face side
            def keep(v):
                x, y, z = v.co
                if self.hair_style == "receding":
                    return y < 0.25 and -0.35 < z < 0.55 and not (y > -0.2 and z > 0.45)
                front = y > 0.3
                return (z > 0.25) if front else (z > -0.45)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(v)], context="VERTS")
            hme = bpy.data.meshes.new(f"{n}_haircap")
            bm.to_mesh(hme)
            bm.free()
            cap = bpy.data.objects.new(f"{n}_haircap", hme)
            link(cap)
            hme.materials.append(mat(f"{n}_hairc", hair, 0.55))
            for pp in hme.polygons:
                pp.use_smooth = True
            cap.modifiers.new("t", "SOLIDIFY").thickness = 0.01
            attach(cap, Vector((cx, cy - 0.004 * k, cz)), 1.0, Matrix.Diagonal((r * 1.02, r * 1.08, r * 1.05, 1.0)))
        if mustache:
            m = mat(f"{n}_must", tuple(c * 0.8 for c in hair), 0.7)
            ob = sphere(f"{n}_mustache", 0.021, (0, 0, 0), m, None, scale=(1.7, 0.5, 0.42))
            attach(ob, nose + Vector((0, -0.014, -0.024)) * k, k)
        if glasses:
            m = mat("specs", (0.02, 0.02, 0.02), 0.3, metal=0.5)
            for sx in (-1, 1):
                ob = torus(f"{n}_glass{sx}", 0.019, 0.0022, (0, 0, 0), m, None)
                attach(ob, nose + Vector((sx * 0.032, -0.02, 0.022)) * k, k, Matrix.Rotation(math.pi / 2, 4, "X"))

    def head_top(self):
        bpy.context.view_layer.update()
        return max((self.body.matrix_world @ v.co).z for v in self.body.data.vertices)
