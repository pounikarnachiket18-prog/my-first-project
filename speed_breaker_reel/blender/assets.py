"""Imported assets: BlendSwap scooter (CC-BY, MajorNightmare #26525), Breanna rider (CC0, daren #12450),
user-provided Honda City (Sketchfab Standard) and low-poly traffic.

Each loader exposes the same interface the procedural versions in lib.py had, so world.py can swap them in.
"""
import math
import os

import bpy  # noqa
import bmesh  # noqa
from mathutils import Matrix, Vector

from lib import empty, sphere, mat, link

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
