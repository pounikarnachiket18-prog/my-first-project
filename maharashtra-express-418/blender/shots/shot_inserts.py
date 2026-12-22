"""Insert shots around milestone 418 beside the line near the Jadhav house.
  3.4  milestone 418 on wet laterite in the monsoon rain, macro push (drops beading on the cap)
  4.3  night: Aditya's torch finds the milestone (POV, beam swinging onto the number)
usage: python3 shot_inserts.py -- <shot> <out.png> [w h samples]"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from lib import core, sky  # noqa: E402
import scene_konkan_house as K  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shot = args[0] if args else "3.4"
out = args[1] if len(args) > 1 else "/tmp/ins.png"
res = (int(args[2]), int(args[3])) if len(args) > 3 else (540, 960)
samples = int(args[4]) if len(args) > 4 else 32
core.reset(res=res, samples=samples)
t0 = time.time()

mx, my = K.milestone_xy()
tod = {"3.4": "monsoon", "4.3": "night"}[shot]
S = K.build(time_of_day=tod, cam_xy=(mx, my), with_train=False, door_open=0.3, diya_lit=(shot == "4.3"),
            fog=False, stone_range=(K.MILESTONE_S - 40, K.MILESTONE_S + 40))
root = bpy.data.objects["milestone_root"]
bpy.context.view_layer.update()
M = root.matrix_world
FACE_N = (M.to_3x3() @ Vector((0, -1, 0))).normalized()      # the side with the number
SIDE = (M.to_3x3() @ Vector((1, 0, 0))).normalized()
BASE = M.translation.copy()
NUM = BASE + Vector((0, 0, 0.36)) + FACE_N * 0.1             # centre of the painted number
coll = core.collection("INSERTS")


def cam(loc, tgt, lens, fstop, focus=None):
    c = core.camera(loc=tuple(loc), target=tuple(tgt), lens=lens, fstop=fstop)
    bpy.context.scene.camera.data.dof.focus_distance = focus or (Vector(tgt) - Vector(loc)).length
    return c


def soft(name, loc, target, energy, size, color):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = energy, size, color
    lo = bpy.data.objects.new(name, ld)
    core.link(lo)
    lo.location = loc
    core.look_at(lo, tuple(target))
    return lo


def grime(m, amount=0.45, seed=0.0, tint=1.0):
    """Multiply the base colour by vertical rain streaks and blotchy dirt (object space)."""
    nt = m.node_tree
    b = core.bsdf_of(m)
    if b is None:
        return
    inp = b.inputs["Base Color"]
    src = inp.links[0].from_socket if inp.links else None
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (3.5, 3.5, 1.2)        # long vertical streaks
    mp.inputs["Location"].default_value = (seed, seed, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 8.0
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 14.0
    nz2.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
    mx_ = nt.nodes.new("ShaderNodeMix")
    mx_.data_type = "FLOAT"
    mx_.inputs[0].default_value = 0.5
    nt.links.new(nz.outputs["Fac"], mx_.inputs[2])
    nt.links.new(nz2.outputs["Fac"], mx_.inputs[3])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.38
    rp.color_ramp.elements[0].color = (tint * (1 - amount * 0.9), tint * (1 - amount), tint * (1 - amount * 1.1), 1)   # brown-grey dirt
    rp.color_ramp.elements[1].position = 0.62
    rp.color_ramp.elements[1].color = (tint, tint * 0.99, tint * 0.95, 1)
    nt.links.new(mx_.outputs[0], rp.inputs["Fac"])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    if src is not None:
        nt.links.new(src, mul.inputs[6])
    else:
        mul.inputs[6].default_value = inp.default_value
    nt.links.new(rp.outputs["Color"], mul.inputs[7])
    nt.links.new(mul.outputs[2], inp)


def wet(names, rough=0.34):
    """Rain-soaked stone: lower roughness, a little darker, weathered."""
    for ob in root.children:
        for slot in ob.material_slots:
            m = slot.material
            if m is None or m.name.endswith("_wet"):
                continue
            w = m.copy()
            w.name = m.name + "_wet"
            b = core.bsdf_of(w)
            if b is not None:
                b.inputs["Roughness"].default_value = rough
                b.inputs["Coat Weight"].default_value = 0.3
                b.inputs["Coat Roughness"].default_value = 0.05
            grime(w, 0.5 if "face" in w.name else 0.42, seed=len(w.name) * 0.37, tint=0.6 if "face" in w.name else 1.0)
            slot.material = w


def drops(n=160, seed=4):
    """Water beads on the cap and the top of the body (small clear half-spheres)."""
    rng = np.random.default_rng(seed)
    water = core.new_mat("drop_water")[0]
    b = core.bsdf_of(water)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.02
    b.inputs["IOR"].default_value = 1.33
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    placed = 0
    for _ in range(n * 4):
        if placed >= n:
            break
        u, v = rng.uniform(-0.19, 0.19), rng.uniform(-0.09, 0.09)
        o = M @ Vector((u, v, 1.0))
        hit, loc, nrm, i, ob, mm = bpy.context.scene.ray_cast(dg, o, Vector((0, 0, -1)))
        if not hit or not ob.name.startswith("ms_"):
            continue
        r = rng.uniform(0.0025, 0.007)
        d = core.prim("sphere", "drop", loc=tuple(loc + nrm * r * 0.25), scale=(r, r, r * 0.6), mat=water, coll=coll,
                      segments=10, ring_count=6)
        d.rotation_mode = "QUATERNION"
        d.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(nrm)
        placed += 1
    # a few beads running down the face beside the number
    for _ in range(8):
        u, z = rng.uniform(-0.18, 0.18), rng.uniform(0.08, 0.62)
        p = BASE + SIDE * u + Vector((0, 0, z)) + FACE_N * 0.101
        r = rng.uniform(0.002, 0.005)
        d = core.prim("sphere", "drop_f", loc=tuple(p + FACE_N * r * 0.2), scale=(r, r, r * 0.55), mat=water, coll=coll,
                      segments=10, ring_count=6)
        d.rotation_mode = "QUATERNION"
        d.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(FACE_N)


if shot == "3.4":
    wet(None)
    drops()
    sky.fog_volume(density=0.02, color=(0.85, 0.87, 0.9), size=(200, 200, 30), loc=(mx, my, 5))
    bpy.context.scene.view_settings.exposure = 0.3
    soft("sky_bounce", NUM + FACE_N * 1.6 + Vector((0, 0, 1.2)), NUM, 60, 2.0, (0.8, 0.86, 0.95))
    # low, close and a little off-axis: the number fills the lower frame, the cap beads catch the sky
    gz0 = BASE.z + 0.12
    eye = BASE + FACE_N * 1.35 + SIDE * 0.35 + Vector((0, 0, 0.0))
    eye.z = gz0 + 0.42
    cam(eye, BASE + Vector((0, 0, 0.38)) + FACE_N * 0.1, 50, 2.8)
elif shot == "4.3":
    wet(None, rough=0.6)   # same weathered paint as 3.4 (night dew)
    # standing on the cess a few steps away; the torch is held just below and right of the eye
    eye = BASE + FACE_N * 3.0 + SIDE * 0.7 + Vector((0, 0, 1.55))
    ld = bpy.data.lights.new("torch_beam", "SPOT")
    ld.energy, ld.spot_size, ld.spot_blend, ld.shadow_soft_size = 700, math.radians(16), 0.55, 0.02
    ld.color = (1.0, 0.9, 0.75)
    tb = bpy.data.objects.new("torch_beam", ld)
    core.link(tb)
    tb.location = eye + SIDE * 0.22 + Vector((0, 0, -0.35))
    core.look_at(tb, tuple(NUM + SIDE * float(os.environ.get("BEAM_OFF", "0.0"))))
    cam(eye, NUM + Vector((0, 0, 0.15)), 35, 2.8)
print("BUILD_S", round(time.time() - t0, 1))
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1))
