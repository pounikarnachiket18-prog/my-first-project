"""Phase 2 (00:06-00:12): inside the ATM -> cash box -> X-ray -> crowbar -> open.

Frame 0 of this file = 00:06.000 of the full 25 s film. 180 frames @ 30 fps.

python phase2.py build                       # build + save atm_heist_phase2.blend
python phase2.py render OUT START END [noink] [pct=50] [samples=16]
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector, Euler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assets as A  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
NFRAMES = 180


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def lerp(a, b, t):
    return a + (b - a) * t


# ------------------------------------------------------------------ camera
# (frame, location, look-at target, lens mm)
CAM_KEYS = [
    (0,   Vector((0.000, -0.84, 0.41)), Vector((0.0, 0.02, 0.16)), 24.0),
    (100, Vector((0.004, -0.72, 0.42)), Vector((0.0, 0.02, 0.16)), 24.0),
    (114, Vector((0.000, -0.80, 0.74)), Vector((0.0, 0.02, 0.10)), 24.0),
    (179, Vector((0.000, -0.27, 0.62)), Vector((0.0, 0.035, 0.17)), 24.0),
]


def cam_at(f):
    for (f0, l0, t0, z0), (f1, l1, t1, z1) in zip(CAM_KEYS, CAM_KEYS[1:]):
        if f0 <= f <= f1:
            u = (f - f0) / (f1 - f0)
            if f0 == 100:      # quick pull-back as the lid flies open
                u = ease_out(u)
            elif f0 == 114:    # steady accelerating push-in
                u = 1 - (1 - u) ** 1.5
            else:
                u = smooth(u)
            return l0.lerp(l1, u), t0.lerp(t1, u), lerp(z0, z1, u)
    k = CAM_KEYS[-1]
    return k[1], k[2], k[3]


# ------------------------------------------------------------------ lid + crowbar
PRY_START, PRY_END, FLING_END, SETTLE_END = 85, 101, 105, 113
LID_PRY = 20.0
LID_OPEN = 104.0


def lid_angle(f):
    if f < PRY_START:
        return 0.0
    if f < PRY_END:
        return LID_PRY * smooth((f - PRY_START) / (PRY_END - PRY_START)) ** 1.3
    if f < FLING_END:
        return lerp(LID_PRY, LID_OPEN + 6, ease_out((f - PRY_END) / (FLING_END - PRY_END)))
    if f < SETTLE_END:
        u = (f - FLING_END) / (SETTLE_END - FLING_END)
        return LID_OPEN + 6 * math.cos(u * math.pi * 1.5) * (1 - u)
    return LID_OPEN


def lid_front_point(angle_deg):
    """World position of the lid's front-bottom edge centre."""
    piv = Vector((0, A.BOX_D / 2 + 0.006, A.BOX_H + 0.002))
    d = A.BOX_D + 0.012 - 0.006
    a = math.radians(angle_deg)
    return piv + Vector((0, -d * math.cos(a), d * math.sin(a))) + Vector((0, -0.006, -0.006))


BAR_IN, BAR_OUT = 68, 122


def crowbar_pose(f):
    """(tip location, rotation) of the crowbar."""
    rot_in = Euler((0, math.radians(-8), math.radians(-35)))
    far = Vector((0.55, -0.45, 0.70))
    if f < BAR_IN or f > BAR_OUT:
        return far, rot_in, False
    contact = lid_front_point(0) + Vector((0.004, -0.004, -0.004))
    if f < PRY_START:
        u = ease_out((f - BAR_IN) / (PRY_START - BAR_IN))
        return far.lerp(contact, u), rot_in, True
    if f < PRY_END:
        tip = lid_front_point(lid_angle(f)) + Vector((0.004, -0.004, -0.004))
        lev = smooth((f - PRY_START) / (PRY_END - PRY_START))
        rot = Euler((0, math.radians(-8 + 10 * lev), math.radians(-35)))
        return tip, rot, True
    # flick + pull out to the upper right
    u = smooth((f - PRY_END) / (BAR_OUT - PRY_END))
    tip0 = lid_front_point(LID_PRY) + Vector((0.004, -0.004, -0.004))
    rot = Euler((0, math.radians(2 - 6 * u), math.radians(-35)))
    return tip0.lerp(far + Vector((0.1, 0, 0.2)), u), rot, True


# ------------------------------------------------------------------ X-ray wipe
XR_IN0, XR_IN1, XR_OUT0, XR_OUT1 = 4, 14, 45, 56
XMIN, XMAX = -A.BOX_W / 2 - 0.02, A.BOX_W / 2 + 0.02


def xray_threshold(f):
    if f < XR_IN0 or f >= XR_OUT1:
        return -1.0
    if f < XR_IN1:
        return lerp(XMIN, XMAX, smooth((f - XR_IN0) / (XR_IN1 - XR_IN0)))
    if f < XR_OUT0:
        return 1.0
    return lerp(XMAX, XMIN, smooth((f - XR_OUT0) / (XR_OUT1 - XR_OUT0)))


# ------------------------------------------------------------------ purple ink
INK_START = 137  # 00:10.57, first purple puffs as in the reference
GRAV = Vector((0, 0, -1.6))


def make_ink_emitters(heap_z):
    rnd = random.Random(11)
    em = []
    spots = [(-0.13, -0.06), (0.12, -0.07), (-0.05, 0.05), (0.15, 0.06),
             (0.02, -0.08), (-0.16, 0.06), (0.07, 0.02)]
    for i, (x, y) in enumerate(spots):
        t0 = INK_START + [0, 2, 9, 11, 16, 20, 24][i]
        v = Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.06, 0.06), rnd.uniform(0.38, 0.55)))
        em.append(dict(p=Vector((x, y, heap_z(x, y))), t0=t0, v=v, n=26, dur=rnd.randint(18, 26), swirl=rnd.uniform(-1, 1)))
    return em


def ink_state(e, f, heap_z):
    """Return list of (pos, radius, stiffness) blobs for an emitter at frame f."""
    out = []
    if f < e["t0"]:
        return out
    for k in range(e["n"]):
        te = e["t0"] + k * e["dur"] / e["n"]  # blob emission frame
        if f < te:
            break
        dt = (f - te) / FPS
        fade = 1.0 - k / e["n"]
        v = e["v"] * (0.65 + 0.35 * fade)
        sw = Vector((math.sin(k * 0.5 + e["swirl"] * 3) * 0.05, math.cos(k * 0.4) * 0.03, 0)) * e["swirl"]
        p = e["p"] + (v + sw) * dt + 0.5 * GRAV * dt * dt
        floor = heap_z(p.x, p.y) + 0.002
        r = 0.012 * (0.55 + 0.6 * fade)
        if p.z < floor:  # landed: splat flat on the notes
            p.z = floor
            r *= 1.25
        grow = min(1.0, (f - te) / 2.0 + 0.3)
        out.append((p, r * grow))
    # small puff at the source while spraying
    if f - e["t0"] < e["dur"] + 6:
        out.append((e["p"] + Vector((0, 0, 0.004)), 0.014 * min(1, (f - e["t0"]) / 3)))
    return out


# ------------------------------------------------------------------ build
def build():
    A.clear_scene()
    scene = bpy.context.scene
    A.render_settings(scene)
    scene.frame_start, scene.frame_end = 0, NFRAMES - 1
    A.build_atm_interior()
    body, pivot = A.build_cash_box()
    _, notes = A.fill_box_with_cash()
    bar = A.build_crowbar()
    A.build_lighting()

    cam_data = bpy.data.cameras.new("Camera")
    cam_data.sensor_fit = "HORIZONTAL"
    cam_data.sensor_width = 24.0
    cam_data.clip_start = 0.01
    cam = bpy.data.objects.new("Camera", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    tgt = bpy.data.objects.new("CamTarget", None)
    scene.collection.objects.link(tgt)
    tc = cam.constraints.new("TRACK_TO")
    tc.target = tgt
    tc.track_axis = "TRACK_NEGATIVE_Z"
    tc.up_axis = "UP_Y"

    # heap height lookup for the ink
    base = A.WALL + A.BUNDLE_T * 16

    def heap_z(x, y):
        m = max(0.0, (1 - (x / 0.2) ** 2)) * max(0.0, (1 - (y / 0.13) ** 2))
        return min(A.A_MAXZ, base + 0.025 + 0.03 * m)

    ink_mat = A.ink_material()
    mb = bpy.data.metaballs.new("PurpleInk")
    mb.resolution = 0.004
    mb.render_resolution = 0.0025
    mb.threshold = 0.6
    ink = bpy.data.objects.new("PurpleInk", mb)
    ink.data.materials.append(ink_mat)
    A.collection("Ink").objects.link(ink)
    emitters = make_ink_emitters(heap_z)
    max_el = sum(e["n"] + 1 for e in emitters)
    for _ in range(max_el):
        el = mb.elements.new()
        el.radius = 0.0001
        el.co = (0, 0, -2)

    # ---- bake every frame as keyframes (so the .blend replays the shot)
    for f in range(NFRAMES):
        loc, look, lens = cam_at(f)
        cam.location = loc
        cam.keyframe_insert("location", frame=f)
        tgt.location = look
        tgt.keyframe_insert("location", frame=f)
        cam_data.lens = lens
        cam_data.keyframe_insert("lens", frame=f)
        pivot.rotation_euler.x = -math.radians(lid_angle(f))
        pivot.keyframe_insert("rotation_euler", index=0, frame=f)
        tip, rot, vis = crowbar_pose(f)
        bar.location = tip
        bar.rotation_euler = rot
        bar.keyframe_insert("location", frame=f)
        bar.keyframe_insert("rotation_euler", frame=f)
        A.key_xray(xray_threshold(f), f)
        blobs = []
        for e in emitters:
            blobs += ink_state(e, f, heap_z)
        for i, el in enumerate(mb.elements):
            if i < len(blobs):
                el.co, el.radius = blobs[i]
            else:
                el.co, el.radius = (0, 0, -2), 0.0001
        for i, el in enumerate(mb.elements):
            mb.keyframe_insert(f'elements[{i}].co', frame=f)
            mb.keyframe_insert(f'elements[{i}].radius', frame=f)
    # constant interpolation where we baked per frame
    for ob in (cam, tgt, pivot, bar):
        for fc in ob.animation_data.action.fcurves if hasattr(ob.animation_data.action, "fcurves") else []:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    path = os.path.join(HERE, "atm_heist_phase2.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print("saved", path)


def render(out_dir, start, end, noink=False, pct=100, samples=None):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "atm_heist_phase2.blend"))
    scene = bpy.context.scene
    scene.render.resolution_percentage = pct
    if samples:
        scene.cycles.samples = samples
    ink = bpy.data.objects["PurpleInk"]
    ink.hide_render = noink
    os.makedirs(out_dir, exist_ok=True)
    for f in range(start, end + 1):
        p = os.path.join(out_dir, f"f{f:04d}.png")
        if os.path.exists(p):
            continue
        scene.frame_set(f)
        scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        print("frame", f, flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "build":
        build()
    elif a[0] == "render":
        kw = dict(x.split("=") for x in a[4:] if "=" in x)
        render(a[1], int(a[2]), int(a[3]), noink=("noink" in a[4:]),
               pct=int(kw.get("pct", 100)), samples=int(kw["samples"]) if "samples" in kw else None)
