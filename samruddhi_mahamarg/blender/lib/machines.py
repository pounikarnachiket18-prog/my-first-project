"""Original low-poly construction machines: bulldozer, road roller, paver, mobile crane."""
import bpy, bmesh, math
from mathutils import Vector, Matrix

YELLOW = (0.95, 0.62, 0.02)


def _mat(name, rgb, rough=0.5, metal=0.0, emit=None, es=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = es
    return m


def _cube(bm, c, s, mi):
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        v.co = Vector((v.co.x * s[0] + c[0], v.co.y * s[1] + c[1], v.co.z * s[2] + c[2]))
    for f in {f for v in r["verts"] for f in v.link_faces}:
        f.material_index = mi


def _cyl(bm, c, r, depth, axis, mi, seg=14):
    rotm = {"X": Matrix.Rotation(math.pi / 2, 4, "Y"), "Y": Matrix.Rotation(math.pi / 2, 4, "X"), "Z": Matrix.Identity(4)}[axis]
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth,
                                matrix=Matrix.Translation(c) @ rotm)
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mi


def _finish(bm, name, mats, col):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def mats():
    return [_mat("mach_yellow", YELLOW, 0.45), _mat("mach_dark", (0.03, 0.03, 0.03), 0.7),
            _mat("mach_glass", (0.05, 0.08, 0.1), 0.05), _mat("mach_steel", (0.5, 0.5, 0.52), 0.3, 0.9),
            _mat("mach_beacon", (1, 0.5, 0.0), 0.3, emit=(1, 0.45, 0.0), es=3.0)]


def bulldozer(name, col):
    bm = bmesh.new()
    for x in (-1.2, 1.2):
        _cube(bm, (x, 0, 0.55), (0.7, 4.2, 1.1), 1)               # tracks
    _cube(bm, (0, -0.3, 1.45), (2.2, 3.2, 1.0), 0)                # body
    _cube(bm, (0, -0.9, 2.55), (1.6, 1.5, 1.2), 0)                # cab
    _cube(bm, (0, -0.15, 2.6), (1.4, 0.02, 0.8), 2)               # cab glass
    _cube(bm, (0, 2.7, 0.75), (3.4, 0.35, 1.3), 0)                # blade
    _cube(bm, (0, 1.9, 1.1), (0.3, 1.5, 0.25), 3)                 # push arm
    _cyl(bm, (0, -0.9, 3.25), 0.12, 0.2, "Z", 4)                  # beacon
    return _finish(bm, name, mats(), col)


def roller(name, col):
    bm = bmesh.new()
    _cyl(bm, (0, 1.6, 0.75), 0.75, 2.0, "X", 3, 20)               # front drum
    _cyl(bm, (0, -1.6, 0.75), 0.75, 2.0, "X", 3, 20)              # rear drum
    _cube(bm, (0, 0, 1.4), (1.9, 2.4, 0.8), 0)                    # chassis
    _cube(bm, (0, 1.6, 1.55), (2.2, 1.0, 0.25), 0)                # drum frame
    _cube(bm, (0, -1.6, 1.55), (2.2, 1.0, 0.25), 0)
    _cube(bm, (0, -0.2, 2.35), (1.4, 1.3, 1.1), 0)                # cab roof frame
    _cube(bm, (0, -0.2, 2.25), (1.3, 1.2, 0.8), 2)
    _cyl(bm, (0, -0.2, 2.98), 0.12, 0.2, "Z", 4)
    return _finish(bm, name, mats(), col)


def paver(name, col):
    bm = bmesh.new()
    for x in (-1.1, 1.1):
        _cube(bm, (x, 0, 0.45), (0.6, 3.6, 0.9), 1)
    _cube(bm, (0, 0.2, 1.35), (2.6, 3.4, 1.0), 0)
    _cube(bm, (0, 1.6, 1.6), (2.8, 1.0, 0.7), 1)                  # hopper
    _cube(bm, (0, -2.1, 0.45), (3.8, 0.8, 0.45), 0)               # screed
    _cube(bm, (0, -0.8, 2.3), (1.4, 1.0, 0.9), 0)
    _cyl(bm, (0, -0.8, 2.85), 0.12, 0.2, "Z", 4)
    return _finish(bm, name, mats(), col)


class Crane:
    """Mobile crane: carrier + slewing superstructure + boom + hook cable.
    aim(target_world) slews and luffs the boom so the hook hangs at target."""

    def __init__(self, name, col, boom_len=34.0):
        self.boom_len = boom_len
        bm = bmesh.new()
        _cube(bm, (0, 0, 1.0), (2.8, 11.0, 1.2), 0)
        for y in (-3.8, -2.2, 2.4, 4.0):
            for x in (-1.25, 1.25):
                _cyl(bm, (x, y, 0.6), 0.6, 0.5, "X", 1)
        _cube(bm, (0, 4.6, 2.2), (2.6, 1.6, 1.4), 0)
        for x in (-2.6, 2.6):                                     # outriggers
            for y in (-4.0, 3.5):
                _cube(bm, (x * 0.75, y, 0.55), (2.2, 0.35, 0.3), 1)
                _cube(bm, (x, y, 0.2), (0.6, 0.6, 0.4), 1)
        self.base = _finish(bm, name + "_base", mats(), col)
        bm = bmesh.new()
        _cube(bm, (0, -1.0, 0.9), (2.6, 4.2, 1.4), 0)              # superstructure
        _cube(bm, (-0.9, 1.3, 1.2), (0.9, 1.4, 1.8), 0)            # operator cab
        _cube(bm, (-0.9, 2.0, 1.4), (0.8, 0.02, 1.0), 2)
        _cube(bm, (0, -3.2, 0.9), (2.4, 1.2, 1.4), 1)              # counterweight
        self.turret = _finish(bm, name + "_turret", mats(), col)
        self.turret.parent = self.base
        self.turret.location = (0, -2.0, 1.6)
        bm = bmesh.new()
        _cube(bm, (0, boom_len / 2, 0), (0.9, boom_len, 0.9), 0)   # boom along local +Y
        _cube(bm, (0, boom_len * 0.25, 0.47), (0.95, boom_len * 0.5, 0.06), 1)
        self.boom = _finish(bm, name + "_boom", mats(), col)
        self.boom.parent = self.turret
        self.boom.location = (0, 0.5, 1.4)
        bm = bmesh.new()
        _cyl(bm, (0, 0, -0.5), 0.04, 1.0, "Z", 3, 6)               # unit-length cable (scaled in z)
        self.cable = _finish(bm, name + "_cable", mats(), col)
        bm = bmesh.new()
        _cube(bm, (0, 0, -0.4), (0.5, 0.5, 0.8), 0)
        self.hook = _finish(bm, name + "_hook", mats(), col)

    def place(self, loc, yaw_deg):
        self.base.location = loc
        self.base.rotation_euler = (0, 0, math.radians(yaw_deg))

    def aim(self, target):
        """slew + luff so the boom tip is above target; cable hangs to target"""
        bpy.context.view_layer.update()
        piv = self.boom.matrix_world.translation.copy()
        d = Vector(target) - piv
        horiz = math.hypot(d.x, d.y)
        horiz = min(horiz, self.boom_len * 0.95)
        luff = math.acos(horiz / self.boom_len)
        base_yaw = self.base.rotation_euler.z
        yaw = math.atan2(d.y, d.x) - math.pi / 2 - base_yaw
        self.turret.rotation_euler = (0, 0, yaw)
        self.boom.rotation_euler = (luff, 0, 0)
        bpy.context.view_layer.update()
        tip = self.boom.matrix_world @ Vector((0, self.boom_len, 0))
        top_z = tip.z
        hang = max(top_z - target[2], 0.5)
        self.cable.location = tip
        self.cable.scale = (1, 1, hang)
        self.hook.location = (tip.x, tip.y, tip.z - hang + 0.2)
        return tip
