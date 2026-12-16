"""Shot list (matches the reference cut points) + render / anchor export.

Usage:
  python shots.py --shot C [--still] [--res 720x1280] [--samples 8] [--out DIR]
                  [--frames a-b]  (global 0-based frame numbers, inclusive)

Global timeline: 30 fps, 1060 frames (35.333 s).
"""
import json
import math
import os
import sys
import time

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402
from scene import AXLES_X, AXLE_Z, DUAL_SPACING, FLOOR_Z, HALF_W, OUTER_Y, RAIL_H, TIRE_R  # noqa: E402

FPS = 30
TOTAL = 1060

# start/end are global frames (inclusive). cam keys: (u in 0..1, location, target, lens)
SHOTS = {
    "A": dict(start=0, end=109, keys=[
        (0.0, (0.5216, -3.4002, 0.8253), (-2.5144, -0.8118, 0.5373), 39.93),
        (1.0, (0.158, -3.090, 0.791), (-2.5144, -0.8118, 0.5373), 39.93)]),
    "B": dict(start=110, end=214, keys=[
        (0.0, (-1.05, -1.85, 0.42), (-2.05, -0.93, 0.50), 36.0),
        (1.0, (-1.12, -1.79, 0.42), (-2.05, -0.93, 0.50), 36.0)]),
    "C": dict(start=215, end=509, keys=[
        (0.0, (-2.5312, -5.9769, 0.4206), (-2.5678, -1.9799, 0.5717), 57.86),
        (1.0, (-2.536, -5.360, 0.400), (-2.5678, -1.9799, 0.5717), 57.86)]),
    "D": dict(start=510, end=660, keys=[
        (0.0, (14.5244, 0.0, 0.502), (10.5244, 0.0, 0.5044), 201.3),
        (1.0, (14.5244, 0.0, 0.502), (10.5244, 0.0, 0.5044), 212.0)]),
    "E": dict(start=661, end=862, cutaway=True, keys=[
        (0.0, (-2.575, 0.0, -4.15), (-2.575, 0.0, 0.0), 40.0),
        (1.0, (-2.575, 0.0, -4.05), (-2.575, 0.0, 0.0), 40.0)]),
    "F": dict(start=863, end=937, keys=[
        (0.0, (-1.4529, -3.1355, 0.6054), (-3.0616, 0.5212, 0.404), 30.31),
        (1.0, (-1.4529, -3.1355, 0.6054), (-3.0616, 0.5212, 0.404), 30.31)]),
    "G": dict(start=925, end=1059, wide=True, keys=[
        (0.0, (-1.527, -3.027, 0.544), (-3.328, 0.544, 0.471), 30.31),
        (1.0, (-1.797, -2.491, 0.533), (-3.598, 1.080, 0.460), 30.31)]),
}
# Frames to render per shot, timed to the user's Hindi VO (vo/vo_final.wav, 41.2 s). Camera keys above
# keep the reference speed (u runs over start..end); a longer shot just continues the same move.
RENDER_END = {"A": 153, "B": 233, "C": 534, "D": 661, "E": 880, "F": 921, "G": 1132}

# F and G share one continuous camera move from 863 to 1059
_F0, _F1 = SHOTS["F"]["keys"][0], SHOTS["G"]["keys"][1]


def smooth(u):
    return u * u * (3 - 2 * u)


def cam_at(shot, f):
    s = SHOTS[shot]
    if shot in ("F", "G"):
        a, b, start, end = _F0, _F1, 863, 1059
    else:
        a, b, start, end = s["keys"][0], s["keys"][1], s["start"], s["end"]
    # linear in time and allowed to run past the reference length, so a longer
    # VO can extend a shot by rendering only the extra frames
    u = (f - start) / max(1, end - start)
    lerp = lambda p, q: tuple(p[i] + (q[i] - p[i]) * u for i in range(3))
    return lerp(a[1], b[1]), lerp(a[2], b[2]), a[3] + (b[3] - a[3]) * u


def look_at(cam, target):
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def arg(name, default=None):
    if name in sys.argv:
        return sys.argv[sys.argv.index(name) + 1]
    return default


def setup_cutaway(S, on):
    sc = bpy.context.scene
    S["colls"]["cut"].hide_render = not on
    S["colls"]["env"].hide_render = on
    S["sun"].hide_render = on
    S["fill"].hide_render = on
    w = sc.world
    bgn = [n for n in w.node_tree.nodes if n.type == "BACKGROUND"][0]
    bgn.inputs["Strength"].default_value = 0.0 if on else 0.10
    if on:
        # soft overhead pool of light on the floor panel (seen from below)
        ld = bpy.data.lights.new("CutSpot", "SPOT")
        ld.energy = 3600
        ld.spot_size = math.radians(72)
        ld.spot_blend = 1.0
        ld.shadow_soft_size = 1.2
        lo = bpy.data.objects.new("CutSpot", ld)
        lo.location = (-2.6, 0.0, -3.2)
        lo.rotation_euler = (math.pi, 0, 0)   # point up at the floor panel
        sc.collection.objects.link(lo)
        kd = bpy.data.lights.new("CutKey", "AREA")
        kd.energy = 35
        kd.size = 3
        ko = bpy.data.objects.new("CutKey", kd)
        ko.location = (-2.6, 0, -2.0)
        ko.rotation_euler = (math.pi, 0, 0)
        sc.collection.objects.link(ko)
        # hide the trailer sides/roof so only the underside reads
        for ob in S["colls"]["trailer"].objects:
            if ob.name.startswith(("skin", "post", "rivets", "toprail", "toptape", "roof", "tata_side")):
                ob.hide_render = True


def set_wide(S, on):
    S["colls"]["wide"].hide_render = not on
    for (root, parts) in S["duals"].values():
        for t, w in parts.values():
            t.hide_render = on
            for ch in t.children:
                ch.hide_render = on
            for ch in [w] + list(w.children_recursive):
                ch.hide_render = on
        for ch in root.children:
            if "drum" in ch.name:
                ch.hide_render = False


# ------------------------------------------------------------------ anchors
def proj(cam, p):
    sc = bpy.context.scene
    v = world_to_camera_view(sc, cam, Vector(p))
    return [round(v.x, 5), round(1 - v.y, 5), round(v.z, 4)]


def dual_circle(cam, axle_i, side=-1, wide=False):
    x = AXLES_X[axle_i]
    yc = side * (OUTER_Y - DUAL_SPACING / 2)
    half = (0.445 / 2) if wide else (DUAL_SPACING / 2 + 0.141)
    pts = []
    for yy in (yc - half, yc + half):
        for k in range(16):
            a = 2 * math.pi * k / 16
            pts.append(proj(cam, (x + TIRE_R * math.cos(a), yy, AXLE_Z + TIRE_R * math.sin(a))))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    c = proj(cam, (x, side * OUTER_Y, AXLE_Z))
    return dict(cx=(min(xs) + max(xs)) / 2, cy=(min(ys) + max(ys)) / 2,
                rx=(max(xs) - min(xs)) / 2, ry=(max(ys) - min(ys)) / 2, hub=c[:2])


def anchors_for(shot, cam):
    a = {}
    if shot in ("A", "F", "G"):
        a["c_rear"] = dual_circle(cam, 0, wide=(shot == "G"))
        a["c_front"] = dual_circle(cam, 1, wide=(shot == "G"))
    if shot == "B":
        x = AXLES_X[0]
        a["outer_hub"] = proj(cam, (x, -OUTER_Y - 0.10, AXLE_Z))[:2]
        a["inner_tread"] = proj(cam, (x + TIRE_R - 0.04, -OUTER_Y + DUAL_SPACING, AXLE_Z + 0.12))[:2]
    if shot == "C":
        y = -HALF_W - 0.03
        zr = FLOOR_Z + RAIL_H
        a["bracket_l"] = proj(cam, (AXLES_X[1] - 0.62, y, zr))[:2]
        a["bracket_r"] = proj(cam, (AXLES_X[0] + 0.62, y, zr))[:2]
        a["axle_front_rail"] = proj(cam, (AXLES_X[1], y, zr))[:2]
        a["axle_rear_rail"] = proj(cam, (AXLES_X[0], y, zr))[:2]
    if shot == "D":
        x = AXLES_X[0]
        for side in (-1, 1):
            for k, off in (("outer", OUTER_Y), ("inner", OUTER_Y - DUAL_SPACING)):
                a[f"tire_{side}_{k}"] = proj(cam, (x, side * off, AXLE_Z))[:2]
    if shot == "E":
        x = AXLES_X[0]
        a["patch_target"] = proj(cam, (x, OUTER_Y, 0.0))[:2]
        a["patch_other"] = proj(cam, (AXLES_X[1], OUTER_Y, 0.0))[:2]
    return a


# ------------------------------------------------------------------ main
def main():
    shot = arg("--shot")
    S = scene.build(engine="CYCLES")
    sc = bpy.context.scene
    res = arg("--res", "720x1280").split("x")
    sc.render.resolution_x, sc.render.resolution_y = int(res[0]), int(res[1])
    sc.cycles.samples = int(arg("--samples", "8"))
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 4
    sc.cycles.sample_clamp_indirect = 3.0
    sc.cycles.blur_glossy = 1.0
    sc.render.use_persistent_data = True
    sc.view_settings.exposure = float(arg("--exposure", "-0.9"))
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 95

    cd = bpy.data.cameras.new("Cam")
    cd.sensor_fit = "HORIZONTAL"
    cd.sensor_width = 36
    cd.clip_start = 0.05
    cam = bpy.data.objects.new("Cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam

    info = SHOTS[shot]
    setup_cutaway(S, bool(info.get("cutaway")))
    set_wide(S, bool(info.get("wide")))
    if shot == "E":
        S["colls"]["trailer"].hide_render = False
    lines = S["lines"]
    lines["center"].hide_render = shot != "D"
    lines["near"].hide_render = shot not in ("C",)
    lines["far"].hide_render = shot not in ("A", "C", "F", "G")
    for ob in S["colls"]["trailer"].objects:
        if ob.name.startswith(("mudflap", "flapbar")):
            ob.hide_render = shot in ("B", "D", "E")
        if shot == "E" and ob.name.startswith(("xm_", "slider_", "hanger_", "arm_", "airbag_", "brake_", "floor", "rail_", "tape_")):
            ob.hide_render = True

    if arg("--frames"):
        f0, f1 = [int(v) for v in arg("--frames").split("-")]
    else:
        f0, f1 = info["start"], RENDER_END[shot]
    frames = [f0, f1] if "--still" in sys.argv else list(range(f0, f1 + 1))
    out = arg("--out", os.path.join(os.path.dirname(__file__), "..", "renders", shot))
    os.makedirs(out, exist_ok=True)

    # keyframe the camera for every frame (so the export is exact)
    span = range(min(info["start"], f0), max(RENDER_END[shot], f1) + 1)
    for f in span:
        loc, tgt, lens = cam_at(shot, f)
        cam.location = loc
        look_at(cam, tgt)
        cd.lens = lens
        cam.keyframe_insert("location", frame=f + 1)
        cam.keyframe_insert("rotation_euler", frame=f + 1)
        cd.keyframe_insert("lens", frame=f + 1)

    anchors = {}
    for f in span:
        sc.frame_set(f + 1)
        anchors[f] = anchors_for(shot, cam)
    with open(os.path.join(out, "anchors.json"), "w") as fh:
        json.dump(anchors, fh)
    if "--anchors-only" in sys.argv:
        return

    for f in frames:
        path = os.path.join(out, f"f{f:04d}.jpg")
        if os.path.exists(path) and "--force" not in sys.argv:
            continue
        sc.frame_set(f + 1)
        sc.render.filepath = path
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"FRAME {shot} {f} {time.time() - t:.1f}s", flush=True)


if __name__ == "__main__":
    main()
