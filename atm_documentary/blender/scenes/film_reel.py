"""REEL — shot-for-shot copy of the reference, vertical 9:16 (1080x1920, 32.4 s, 972 f @ 30 fps).

Same story, same shots, same timing and the same bright look as the reference.
Only the branding (Just KnowIt logo on the wall, ATM topper/screen, AC badge) and the colours
(channel red AC front and accents, graphite ATM) change. Air comes in bursts (1.5 s on / 1 s off).

Reference timing (seconds) -> shots:
  T1  0.0–5.0   front-right, slow orbit right: AC blowing over the ATM
  T2  5.0–6.5   closer, looking up at the AC; ATM bottom-left; 'AC' callout
  T3  6.5–10.0  behind the customer at the keypad, AC above
  T4 10.0–11.5  closer behind him: he raises both arms into the air
  T5 11.5–14.0  pull back + orbit left to a wide: full body, hand on the ATM
  T6 14.0–17.0  high three-quarter front-left: cutaway, safe door open; turns red at 16 s
  T7 17.0–20.0  dark studio hero of the internals
  T8 20.0–23.0  front close-up, red: error screen, smoke, fire in the safe
  T9 23.0–27.0  three-quarter left, pulling back to a high wide; AC comes back on at 26.4 s
  T10 27.0–32.4 front close-up of the hot ATM, smoke, flames flare again
"""
import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from lib import common as C, room, atm, ac, airflow, fx, character as ch  # noqa: E402
import film_full as F  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(PROJ, "renders", "reel")
BLEND = os.path.join(PROJ, "blender", "blend", "film_reel.blend")
TEX = os.path.join(PROJ, "blender", "textures")

FPS = 30
FRAMES = 972
W, H = 1080, 1920
AIR_POWER = [(-3.0, 13.6), (26.4, 1e4)]
AIR_PULSE = (1.5, 1.0)
CUST_IN, CUST_OUT = 196, 420
CUT_START = 421
STUDIO = (511, 600)
ERROR_FRAME = 598

atm.ERROR_FRAME[0] = ERROR_FRAME
atm.HEAT_EXPR[0] = "min(max((frame-470)/40.0, 0.0), 1.0)*2.0 + min(max((frame-600)/90.0, 0.0), 1.0)*4.0"
SMOKE_GATE = "min(max((frame-600)/100.0, 0.0), 1.0)"
FIRE_GATE = "min(max((frame-615)/25.0, 0.0), 1.0) * (0.75 + 0.25*min(max((frame-900)/20.0, 0.0), 1.0))"

# (name, start, end, [(frame, cam_loc, target, lens)])   sensor fits the 1920 px height
SHOTS = [
    ("T01", 1, 150, [(1, (1.05, -3.05, 1.50), (-0.06, -0.30, 1.42), 30), (150, (1.65, -2.75, 1.62), (-0.06, -0.30, 1.48), 30)]),
    ("T02", 151, 195, [(151, (0.95, -1.95, 1.50), (-0.15, -0.20, 2.22), 26), (195, (0.85, -1.80, 1.58), (-0.15, -0.18, 2.28), 26)]),
    ("T03", 196, 300, [(196, (0.40, -2.25, 1.50), (-0.06, -0.30, 2.02), 28), (300, (0.34, -2.05, 1.56), (-0.06, -0.30, 2.05), 28)]),
    ("T04", 301, 345, [(301, (0.16, -2.00, 1.52), (0.0, -0.30, 1.98), 28), (345, (0.12, -1.90, 1.58), (0.0, -0.30, 2.0), 28)]),
    ("T05", 346, 420, [(346, (-0.05, -2.40, 1.55), (0.02, -0.75, 1.40), 28), (420, (-1.35, -3.15, 1.95), (0.0, -0.80, 1.15), 26)]),
    ("T06", 421, 510, [(421, (-1.35, -2.45, 2.30), (-0.05, -0.35, 1.00), 30), (510, (-1.02, -1.95, 2.00), (-0.05, -0.35, 1.00), 30)]),
    ("T07", 511, 600, [(511, (-1.15, -1.95, 1.25), (-0.05, -0.35, 0.95), 30), (600, (-1.02, -1.78, 1.22), (-0.05, -0.35, 0.95), 30)]),
    ("T08", 601, 690, [(601, (0.05, -2.30, 1.45), (0.0, -0.50, 1.18), 28), (690, (0.03, -2.10, 1.42), (0.0, -0.50, 1.16), 28)]),
    ("T09", 691, 810, [(691, (-0.95, -1.50, 1.30), (-0.05, -0.35, 1.00), 30), (810, (-1.55, -3.55, 2.35), (-0.08, -0.30, 1.55), 26)]),
    ("T10", 811, 972, [(811, (0.00, -1.95, 1.48), (0.0, -0.50, 1.25), 28), (972, (0.02, -2.30, 1.42), (0.0, -0.50, 1.15), 28)]),
]


def lights():
    """Bright, even look like the reference: big soft front key + sky fill, gentle shadows."""
    C.area_light("FrontKey", (0.3, -3.6, 2.6), (math.radians(62), 0, math.radians(5)), 3.0, 520,
                 color=(1.0, 0.98, 0.95), size_y=2.0)
    C.area_light("Top", (0.0, -1.4, 3.35), (0, 0, 0), 2.5, 260, color=(1.0, 0.97, 0.93), size_y=2.0)
    C.area_light("SideL", (-1.9, -1.2, 1.6), (math.radians(80), 0, math.radians(-100)), 1.6, 120, color=(0.95, 0.97, 1.0))
    C.area_light("SideR", (2.2, -1.6, 1.6), (math.radians(80), 0, math.radians(110)), 1.6, 110, color=(1.0, 0.97, 0.94))


def pose_customer(rig):
    keypad = [(-0.06, -0.69, 1.19), (-0.02, -0.70, 1.185), (-0.07, -0.715, 1.175)]
    for i, f in enumerate(range(CUST_IN, CUST_OUT + 1, 8)):
        ch.rest(rig)
        breath = 0.025 * math.sin(f / 30.0 * 2.1)
        ch.rotate_local(rig, "spine", (1, 0, 0), math.radians(4) + breath)
        ch.rotate_local(rig, "chest", (1, 0, 0), math.radians(3) - breath * 0.5)
        if f < 300:  # typing, looking at the screen (reference 6.5–10 s)
            ch.rotate_local(rig, "neck", (1, 0, 0), math.radians(-6 + 3 * math.sin(f / 15.0)))
            tgt = ch.to_arm_space(rig, keypad[i % 3])
            tgt.z += 0.018 if i % 2 else 0.0
            ch.arm_ik(rig, "R", tgt, pole=(-1.0, 0.5, -0.6), hand_dir=(0.25, -0.75, -0.45))
            ch.aim(rig, "upperarm.L", (0.22, -0.05, -1))
            ch.aim(rig, "forearm.L", (0.12, -0.35, -1))
            ch.aim(rig, "hand.L", (0.08, -0.2, -1))
        else:  # arms up wide into the cold air (10–11 s), right hand onto the ATM (12 s on)
            k = min(1.0, (f - 300) / 20.0)
            k = k * k * (3 - 2 * k)
            sway = 0.12 * math.sin((f - 300) / 30.0 * 2.4)
            ch.rotate_local(rig, "neck", (1, 0, 0), math.radians(-6 - 16 * k))
            for side, sx in (("L", 1), ("R", -1)):
                down = Vector((0.22 * sx, -0.05, -1)).normalized()
                up = Vector((0.75 * sx, 0.05 + sway * sx * 0.3, 1.0)).normalized()
                d = down.lerp(up, k)
                if side == "R" and f >= 360:
                    tgt = ch.to_arm_space(rig, (0.30, -0.66, 1.55))
                    ch.arm_ik(rig, "R", tgt, pole=(-1.0, 0.0, -0.5), hand_dir=(0.1, -0.2, 1.0))
                    continue
                ch.aim(rig, f"upperarm.{side}", d)
                ch.aim(rig, f"forearm.{side}", (d + Vector((0.1 * sx, 0.1, 0.4)) * k).normalized())
                ch.aim(rig, f"hand.{side}", (d + Vector((0, 0.15, 0.3)) * k).normalized())
        ch.key_pose(rig, f)


def recolour_ac():
    """Reference AC is maroon; ours is the channel red."""
    m = bpy.data.materials["AC_GraphiteGloss"]
    b = m.node_tree.nodes["Principled BSDF"]
    red = (0.40, 0.004, 0.008, 1)
    if b.inputs["Base Color"].is_linked:
        src = b.inputs["Base Color"].links[0].from_node
        for inp in src.inputs:
            if inp.type == "RGBA":
                inp.default_value = red
    b.inputs["Base Color"].default_value = red


def wall_logo():
    """Channel logo on the wall under the AC, where the reference has its watermark."""
    mat = C.mat_image("Wall_Logo", os.path.join(TEX, "jki_logo.png"), emit_strength=0.4, alpha=True, rough=0.6)
    img = bpy.data.images.load(os.path.join(TEX, "jki_logo.png"), check_existing=True)
    w = 0.56
    h = w * img.size[1] / img.size[0]
    C.plane("WallLogo", (w, h), (-0.14, -0.004, 2.30), mat, rot=(math.pi / 2, 0, 0))


def studio_backdrop():
    """Dark grey sweep for the internals hero (T7)."""
    m = C.mat_basic("Studio_Grey", (0.06, 0.062, 0.066), rough=0.8)
    b = C.plane("StudioBackdrop", (8, 5), (1.2, 1.2, 2.0), m, rot=(math.pi / 2, 0, math.radians(-35)))
    f = C.plane("StudioFloor", (8, 8), (0, -1.5, 0.002), m)
    return [b, f]


def make_shots():
    sc = bpy.context.scene
    for name, a, b, keys in SHOTS:
        tgt = C.empty(f"Tgt_{name}", keys[0][2])
        cam = C.camera(f"Cam_{name}", lens=keys[0][3], fstop=16.0, focus_obj=tgt)
        cam.data.dof.use_dof = False
        cam.data.sensor_fit = "VERTICAL"
        cam.data.sensor_height = 36
        con = cam.constraints.new("TRACK_TO")
        con.target = tgt
        con.track_axis = "TRACK_NEGATIVE_Z"
        con.up_axis = "UP_Y"
        for f, cl, tl, lens in keys:
            C.key(cam, "location", f, cl)
            C.key(tgt, "location", f, tl)
            cam.data.lens = lens
            cam.data.keyframe_insert("lens", frame=f)
        for idb in (cam, tgt, cam.data):
            for fc in C.all_fcurves(idb):
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
        sc.timeline_markers.new(name, frame=a).camera = cam
    sc.camera = bpy.data.objects["Cam_T01"]


def build():
    F.FRAMES = FRAMES
    F.CUT_START = CUT_START
    sc = C.reset()
    C.setup_render(sc, w=W, h=H, frame_end=FRAMES, motion_blur=False)
    sc.cycles.volume_step_rate = 8.0
    sc.cycles.volume_max_steps = 96
    sc.view_settings.exposure = -0.6
    sc.view_settings.look = "AgX - Base Contrast"
    C.world(sc, (0.55, 0.58, 0.62), 0.9)
    room.build()
    root = atm.build(loc=(0, -0.33, 0))
    interior = atm.build_interior(root)
    ac.build(loc=(-0.12, 0.0, 2.72))
    recolour_ac()
    wall_logo()
    bpy.context.view_layer.update()
    ac.animate_louver(1, 2, 55)
    airflow.build(bpy.data.objects["AC_Outlet"], on_frame=0, reveal_frames=50, power=AIR_POWER, pulse=AIR_PULSE)
    rig = ch.build(loc=(0.07, -1.02, 0), rot_z=math.pi)
    pose_customer(rig)
    F.vis([o for o in bpy.data.collections["Customer"].all_objects if o.type == "MESH"], [(CUST_IN, CUST_OUT)], FRAMES)
    F.vis(list(interior.all_objects), [(CUT_START, FRAMES)], FRAMES)
    F.cutaway()
    room_objs = [o for o in bpy.data.collections["Room"].all_objects]
    room_objs.append(bpy.data.objects["WallLogo"])
    F.vis(room_objs, [(1, STUDIO[0] - 1), (STUDIO[1] + 1, FRAMES)], FRAMES)
    F.vis(studio_backdrop(), [STUDIO], FRAMES)
    fxc = fx.build(SMOKE_GATE, FIRE_GATE, smoke=False, detail=2.0)  # smoke is layered in Remotion
    F.vis(list(fxc.all_objects), [(ERROR_FRAME - 5, FRAMES)], FRAMES)
    lights()
    make_shots()
    return sc


def export_overlay_track(sc, path):
    acu = bpy.data.objects["AC_Root"].matrix_world.translation + Vector((0.0, -0.12, 0.08))
    track = {}
    for f in range(1, FRAMES + 1):
        sc.frame_set(f)
        cam = sc.camera
        for mk in sorted(sc.timeline_markers, key=lambda m: m.frame):
            if mk.frame <= f:
                cam = mk.camera
        v = world_to_camera_view(sc, cam, acu)
        track[f] = [round(v.x * W, 1), round((1 - v.y) * H, 1)]
    with open(path, "w") as fh:
        json.dump(track, fh)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", default="")
    ap.add_argument("--scale", type=int, default=100)
    ap.add_argument("--samples", type=int, default=0)
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--track", default="")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=0)
    a = ap.parse_args()
    sc = build()
    sc.render.resolution_percentage = a.scale
    if a.samples:
        sc.cycles.samples = a.samples
    os.makedirs(OUT, exist_ok=True)
    if a.render:
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    if a.track:
        export_overlay_track(sc, a.track)
    if a.stills:
        for f in [int(x) for x in a.stills.split(",")]:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(OUT, f"still_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
            print("still", f, flush=True)
    if a.render:
        if a.start:
            sc.frame_start = a.start
        if a.end:
            sc.frame_end = a.end
        sc.render.use_overwrite = False
        sc.render.filepath = os.path.join(OUT, "f_")
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
