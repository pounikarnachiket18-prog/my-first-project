"""Camera set-ups per shot (global frames). Each returns the camera object."""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
from world import TABLE, HUMP_Y, YELLOW_Y, ACT0  # noqa

SHOTS = {
    "S01": (0, 89), "S02": (90, 143), "S03": (144, 224), "S04": (225, 269), "S05": (270, 359),
    "S06": (360, 407), "S07": (408, 449), "S08": (450, 509), "S09": (510, 530), "S10": (531, 581), "S11": (582, 642),
}


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def new_cam(name, lens=24):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = "HORIZONTAL"
    cd.sensor_width = 36
    cd.clip_start = 0.02
    cd.clip_end = 600
    cam = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(cam)
    tgt = bpy.data.objects.new(name + "_tgt", None)
    bpy.context.scene.collection.objects.link(tgt)
    c = cam.constraints.new("TRACK_TO")
    c.target = tgt
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    return cam, tgt


def path(cam, tgt, f0, f1, p0, p1, t0, t1, easing=ease, lens=None, shake=None):
    for f in range(f0, f1 + 1):
        u = easing((f - f0) / max(1, f1 - f0))
        p = Vector(p0).lerp(Vector(p1), u)
        t = Vector(t0).lerp(Vector(t1), u)
        if shake:
            amp = shake(f)
            p += Vector((math.sin(f * 1.7) * amp, math.cos(f * 2.3) * amp, math.sin(f * 3.1) * amp * 0.6))
        cam.location = p
        cam.keyframe_insert("location", frame=f)
        tgt.location = t
        tgt.keyframe_insert("location", frame=f)
        if lens:
            cam.data.lens = lens[0] + (lens[1] - lens[0]) * u
            cam.data.keyframe_insert("lens", frame=f)


def dof(cam, focus_obj=None, dist=None, fstop=2.8):
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    if focus_obj is not None:
        cam.data.dof.focus_object = focus_obj
    if dist:
        cam.data.dof.focus_distance = dist


def setup(shot, W):
    f0, f1 = SHOTS[shot]
    S = W["scooter"]
    lin = lambda u: u
    if shot == "S01":
        cam, tgt = new_cam(shot, 22)
        path(cam, tgt, f0, f1, (-0.7, -14, 0.5), (-0.7, -3.5, 0.55), (-0.3, 40, 1.6), (-0.3, 50, 1.4), easing=lin)
    elif shot == "S02":
        cam, tgt = new_cam(shot, 26)
        path(cam, tgt, f0, f1, (-2.2, YELLOW_Y - 5.0, 0.38), (-1.9, YELLOW_Y - 3.6, 0.32), (0.6, YELLOW_Y + 3, 0.6), (0.4, YELLOW_Y + 3, 0.5), easing=lin)
        dof(cam, dist=4.5, fstop=4)
    elif shot == "S03":
        cam, tgt = new_cam(shot, 22)
        path(cam, tgt, f0, f1, (-0.9, 31, 0.6), (-0.9, 43, 0.45), (-0.5, 80, 1.5), (-0.6, 70, 0.6), easing=lin)
    elif shot == "S04":
        cam, tgt = new_cam(shot, 24)
        path(cam, tgt, f0, f1, (2.0, 58.0, 1.4), (8.4, 69.6, 2.15), (12, 70.0, 2.4), (13, 70.2, 1.9), easing=lambda u: u ** 1.6)
    elif shot == "S05":
        cam, tgt = new_cam(shot, 18)
        hump = W["hump_pt"]
        path(cam, tgt, f0, f1, (11.9, 66.9, 1.95), (14.15, 69.0, 1.72), (14.0, 70.6, 1.25), (hump.x - 0.05, hump.y + 0.05, hump.z + 0.12),
             lens=(22, 34), easing=lambda u: ease(u) * 0.7 + u * 0.3)
        dof(cam, dist=None, fstop=3.5)
        cam.data.dof.focus_object = W["officers"]["pointer"].J["wr_R"]
    elif shot == "S06":
        cam, tgt = new_cam(shot, 35)
        hump = W["hump_pt"]
        cam.constraints.clear()
        for f in range(f0, f1 + 1):
            u = ease((f - f0) / (f1 - f0))
            cam.location = (hump.x, hump.y - 0.02, hump.z + 0.6 - (0.6 - 0.434) * u)
            cam.rotation_euler = (0, 0, 0.0 + 0.04 * (1 - u))
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_euler", frame=f)
    elif shot == "S07":
        cam, tgt = new_cam(shot, 35)
        cam.constraints.clear()
        for f in range(f0, f1 + 1):
            u = ease((f - f0) / (f1 - f0))
            ua = ease(min(1, (f - f0) / (f1 - f0) * 1.15))
            z = 19.0 * (1 - u) + 0.32 * u
            cam.location = (-1.2 * u, HUMP_Y - 0.0 - 5.2 * u, z)
            cam.rotation_euler = (math.radians(86) * ua, 0, 0)
            cam.data.lens = 35 - 13 * u
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_euler", frame=f)
            cam.data.keyframe_insert("lens", frame=f)
    elif shot == "S08":
        cam, tgt = new_cam(shot, 30)
        sc = bpy.context.scene
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            p = S.root.matrix_world.translation
            u = (f - f0) / (f1 - f0)
            cam.location = (p.x - 3.6 + 0.4 * u, p.y + 1.2 - 0.8 * u, 0.85)
            tgt.location = (p.x + 0.2, p.y + 0.35, 0.72)
            cam.keyframe_insert("location", frame=f)
            tgt.keyframe_insert("location", frame=f)
        dof(cam, S.lean, fstop=2.8)
    elif shot == "S09":
        cam, tgt = new_cam(shot, 32)
        cam.parent = S.steer_m
        tgt.parent = S.steer_m
        cam.location = (-0.62, 0.42, 1.12)
        tgt.location = (-0.27, 0.10, 1.02)
        for f in range(f0, f1 + 1):
            u = (f - f0) / (f1 - f0)
            cam.location = (-0.66 + 0.04 * u, -0.08 + 0.05 * u, 1.13 + 0.004 * math.sin(f * 2.1))
            cam.keyframe_insert("location", frame=f)
        dof(cam, S.ind_FL, fstop=2.0)
    elif shot == "S10":
        cam, tgt = new_cam(shot, 30)
        hit = ACT0 + int(round(W["hit_t"] * 30)) if W["hit_t"] else 546
        sh = lambda f: 0.0 if f < hit else 0.025 * math.exp(-(f - hit) / 6.0)
        path(cam, tgt, f0, f1, (-5.6, 58.6, 0.3), (-5.6, 58.3, 0.34), (-2.0, 52.5, 0.6), (-3.2, 55.6, 0.35), easing=lin, shake=sh)
        cam.data.lens = 36
        sc = bpy.context.scene
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            p = S.root.matrix_world.translation
            r = W["rider"].root.matrix_world.translation
            m = (p + r) / 2
            tgt.location = (m.x, m.y, 0.35 + 0.25 * max(0, min(1, (r.z - 0.13) / 0.7)))
            tgt.keyframe_insert("location", frame=f)
        dof(cam, dist=4.5, fstop=5.6)
    elif shot == "S11":
        cam, tgt = new_cam(shot, 32)
        path(cam, tgt, f0, f1, (-0.4, 52.6, 1.5), (0.2, 51.6, 2.1), (-3.7, 56.0, 0.25), (-3.7, 56.1, 0.25), easing=lin)
    if shot in ("S08", "S09", "S10", "S11"):
        ld = bpy.data.lights.new(shot + "_fill", "AREA")
        ld.energy = {"S08": 60, "S09": 6, "S10": 45, "S11": 90}[shot]
        ld.size = 2.0
        ld.color = (0.75, 0.82, 1.0)
        fo = bpy.data.objects.new(shot + "_fill", ld)
        bpy.context.scene.collection.objects.link(fo)
        fo.parent = cam
        fo.location = (0.8, 1.0, 0.3)
    bpy.context.scene.camera = cam
    return cam


def render_settings(W_px=720, H_px=1280, samples=40, motion_blur=False):
    sc = bpy.context.scene
    r = sc.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y = W_px, H_px
    r.resolution_percentage = 100
    r.film_transparent = False
    r.use_motion_blur = motion_blur
    r.motion_blur_shutter = 0.4
    c = sc.cycles
    c.device = "CPU"
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.03
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = 4
    c.diffuse_bounces = 2
    c.glossy_bounces = 2
    c.transmission_bounces = 4
    c.transparent_max_bounces = 4
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.blur_glossy = 1.0
    c.use_light_tree = True
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    sc.view_settings.exposure = 0.0
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
