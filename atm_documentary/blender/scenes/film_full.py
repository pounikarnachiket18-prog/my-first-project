"""FULL FILM — 'Why every ATM room has an AC' (32 s, 960 f @ 30 fps).

Shot list follows the reference's angles and timing (R1–R13, see docs/01_reference_breakdown.md):
  S1  f1–165    medium-wide, front-right, slightly low: AC blowing over the ATM (no customer yet)
  S2  f166–210  push toward the AC ('AC' callout added in Remotion)
  S3  f211–300  behind the customer, looking up at ATM + AC; he types, then raises his arms
  S4  f301–360  same axis, slight pull-back: arms up in the cold air
  S5  f361–420  wide, low three-quarter from the left: full body, hand on the ATM, corner revealed
  S6  f421–480  high three-quarter front-left: side panel slides away, safe door opens (cutaway)
  S7  f481–525  closer on the cutaway, machine starts heating (red grade in Remotion)
  S8  f526–600  dark studio hero of the internals
  S9  f601–720  front close-up push-in: error screen, smoke, then fire in the safe
  S10 f721–780  three-quarter left pull-back: smoke + fire inside the cutaway
  S11 f781–840  wide high: the AC is off (no air) ... and switches back on at ~27 s
  S13 f841–960  front close-up: air pours over the hot ATM, smoke clearing

Air comes in bursts: 1.5 s blowing, 1.0 s pause (user note on the first preview).

Usage: python3 film_full.py --stills 100,250,450,560,680,830 --scale 50
       python3 film_full.py --render --scale 67 --samples 14 [--start N --end M]
"""
import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from lib import common as C, room, atm, ac, airflow, fx, character as ch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(PROJ, "renders", "film")
BLEND = os.path.join(PROJ, "blender", "blend", "film_full.blend")

FPS = 30
FRAMES = 960
# AC power (seconds): blowing from before the film starts until 13.8 s, off, back on at 26.9 s
AIR_POWER = [(-3.0, 13.8), (26.9, 1e4)]
AIR_PULSE = (1.5, 1.0)
CUST_IN, CUST_OUT = 211, 420
CUT_START = 421
STUDIO = (526, 600)
ERROR_FRAME = 612

atm.ERROR_FRAME[0] = ERROR_FRAME
atm.HEAT_EXPR[0] = "min(max((frame-480)/40.0, 0.0), 1.0)*2.5 + min(max((frame-600)/100.0, 0.0), 1.0)*4.0" \
                   " - min(max((frame-840)/120.0, 0.0), 1.0)*3.0"
SMOKE_GATE = "min(max((frame-600)/110.0, 0.0), 1.0) * (1.0 - 0.45*min(max((frame-850)/110.0, 0.0), 1.0))"
FIRE_GATE = "min(max((frame-640)/30.0, 0.0), 1.0) * (1.0 - 0.7*min(max((frame-830)/90.0, 0.0), 1.0))"

# (name, start, end, [(frame, cam_loc, target, lens)], fstop)
SHOTS = [
    ("S01", 1, 165, [(1, (1.55, -3.65, 1.30), (-0.06, -0.30, 1.42), 28), (165, (1.95, -3.30, 1.42), (-0.08, -0.30, 1.50), 30)], 5.6),
    ("S02", 166, 210, [(166, (1.05, -2.45, 1.75), (-0.10, -0.20, 2.32), 30), (210, (0.80, -2.00, 1.98), (-0.12, -0.10, 2.50), 32)], 4.0),
    ("S03", 211, 300, [(211, (0.28, -2.35, 1.45), (-0.05, -0.30, 1.98), 30), (300, (0.22, -2.20, 1.50), (-0.05, -0.30, 2.0), 30)], 4.0),
    ("S04", 301, 360, [(301, (0.20, -2.50, 1.42), (0.0, -0.50, 1.85), 28), (360, (0.12, -2.85, 1.36), (0.0, -0.50, 1.80), 28)], 4.0),
    ("S05", 361, 420, [(361, (-0.85, -3.05, 1.00), (0.0, -0.80, 1.05), 24), (420, (-1.60, -2.45, 0.95), (0.0, -0.75, 1.05), 24)], 5.6),
    ("S06", 421, 480, [(421, (-1.55, -2.35, 2.20), (-0.05, -0.35, 0.95), 30), (480, (-1.35, -2.10, 2.00), (-0.05, -0.35, 0.95), 30)], 5.6),
    ("S07", 481, 525, [(481, (-1.15, -1.75, 1.60), (-0.05, -0.35, 1.00), 32), (525, (-1.02, -1.55, 1.50), (-0.05, -0.35, 1.00), 32)], 5.6),
    ("S08", 526, 600, [(526, (-1.40, -1.60, 1.00), (-0.05, -0.35, 0.95), 30), (600, (-1.20, -1.40, 1.08), (-0.05, -0.35, 0.98), 30)], 4.0),
    ("S09", 601, 720, [(601, (0.10, -3.05, 1.30), (0.0, -0.50, 1.05), 30), (720, (0.06, -2.55, 1.25), (0.0, -0.50, 1.02), 30)], 5.6),
    ("S10", 721, 780, [(721, (-1.00, -1.50, 1.30), (-0.05, -0.40, 0.90), 30), (780, (-1.50, -2.00, 1.50), (-0.05, -0.40, 0.95), 30)], 5.6),
    ("S11", 781, 840, [(781, (1.40, -3.85, 2.30), (-0.06, -0.30, 1.55), 26), (840, (1.25, -3.50, 2.22), (-0.06, -0.30, 1.60), 26)], 8.0),
    ("S13", 841, 960, [(841, (-0.10, -3.00, 1.35), (0.0, -0.50, 1.08), 30), (960, (-0.05, -2.45, 1.28), (0.0, -0.50, 1.05), 30)], 5.6),
]


def lights():
    C.area_light("Key", (0.6, -2.2, 3.25), (math.radians(38), 0, math.radians(12)), 1.6, 300,
                 color=(1.0, 0.93, 0.85), size_y=0.8)
    sp = bpy.data.lights.new("Downlight", "SPOT")
    sp.energy = 520
    sp.spot_size = math.radians(70)
    sp.spot_blend = 0.6
    sp.shadow_soft_size = 0.15
    sp.color = (1.0, 0.86, 0.7)
    o = bpy.data.objects.new("Downlight", sp)
    o.location = (0.0, -0.9, 3.35)
    C.link(o)
    C.area_light("RimCool", (-1.9, -0.5, 2.3), (math.radians(80), 0, math.radians(-110)), 1.0, 160,
                 color=(0.55, 0.72, 1.0))
    C.area_light("FillCool", (2.6, -2.4, 1.2), (math.radians(80), 0, math.radians(55)), 2.0, 45,
                 color=(0.6, 0.75, 1.0))
    C.area_light("ACWash", (-0.1, -1.3, 3.3), (math.radians(20), 0, 0), 1.6, 45, color=(0.8, 0.88, 1.0), size_y=0.3)
    C.point_light("AirGlow", (-0.1, -0.9, 2.0), 25, color=(0.3, 0.6, 1.0), radius=0.5)
    # cutaway fill: soft light into the open left side (only matters once the panel is off)
    C.area_light("CutFill", (-1.6, -0.9, 1.3), (math.radians(90), 0, math.radians(-90)), 1.2, 70,
                 color=(1.0, 0.95, 0.9))


def vis(objs, ranges, total=FRAMES):
    """Show objects only inside the given (start, end) frame ranges."""
    for ob in objs:
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=1)
        for a, b in ranges:
            ob.hide_render = False
            ob.keyframe_insert("hide_render", frame=a)
            ob.hide_render = True
            ob.keyframe_insert("hide_render", frame=b + 1)
        for fc in C.all_fcurves(ob):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def pose_customer(rig):
    keypad = [(-0.06, -0.69, 1.19), (-0.02, -0.70, 1.185), (-0.07, -0.715, 1.175)]
    for i, f in enumerate(range(CUST_IN, 421, 10)):
        ch.rest(rig)
        breath = 0.025 * math.sin(f / 30.0 * 2.1)
        ch.rotate_local(rig, "spine", (1, 0, 0), math.radians(4) + breath)
        ch.rotate_local(rig, "chest", (1, 0, 0), math.radians(3) - breath * 0.5)
        if f < 278:  # typing, looking at the screen
            ch.rotate_local(rig, "neck", (1, 0, 0), math.radians(-6 + 3 * math.sin(f / 15.0)))
            tgt = ch.to_arm_space(rig, keypad[i % 3])
            tgt.z += 0.018 if i % 2 else 0.0
            ch.arm_ik(rig, "R", tgt, pole=(-1.0, 0.5, -0.6), hand_dir=(0.25, -0.75, -0.45))
            ch.aim(rig, "upperarm.L", (0.22, -0.05, -1))
            ch.aim(rig, "forearm.L", (0.12, -0.35, -1))
            ch.aim(rig, "hand.L", (0.08, -0.2, -1))
        else:
            # arms raised wide into the cold air (reference R4–R5), gentle sway; head tilts up
            k = min(1.0, (f - 278) / 22.0)
            k = k * k * (3 - 2 * k)
            sway = 0.12 * math.sin((f - 278) / 30.0 * 2.4)
            ch.rotate_local(rig, "neck", (1, 0, 0), math.radians(-6 - 16 * k))
            for side, sx in (("L", 1), ("R", -1)):
                down = Vector((0.22 * sx, -0.05, -1)).normalized()
                up = Vector((0.75 * sx, 0.05 + sway * sx * 0.3, 1.0)).normalized()
                d = down.lerp(up, k)
                touch = side == "R" and f >= 380  # right hand comes down onto the ATM (R5)
                if touch:
                    tgt = ch.to_arm_space(rig, (0.30, -0.66, 1.55))
                    ch.arm_ik(rig, "R", tgt, pole=(-1.0, 0.0, -0.5), hand_dir=(0.1, -0.2, 1.0))
                    continue
                ch.aim(rig, f"upperarm.{side}", d)
                ch.aim(rig, f"forearm.{side}", (d + Vector((0.1 * sx, 0.1, 0.4)) * k).normalized())
                ch.aim(rig, f"hand.{side}", (d + Vector((0, 0.15, 0.3)) * k).normalized())
        ch.key_pose(rig, f)


def cutaway():
    """Left shell panels slide out and vanish; the safe door swings open."""
    panels = [bpy.data.objects[n] for n in ("ATM_Shell_SafeL", "ATM_Shell_FasciaL", "ATM_Shell_HeadL", "ATM_EdgeAccent-1")]
    for p in panels:
        C.key(p, "location", CUT_START, tuple(p.location))
        loc = p.location.copy()
        loc.x -= 0.9
        C.key(p, "location", CUT_START + 16, tuple(loc))
    vis(panels, [(1, CUT_START + 16)])
    piv = bpy.data.objects["ATM_SafeDoorPivot"]
    C.key(piv, "rotation_euler", CUT_START, (0, 0, 0))
    C.key(piv, "rotation_euler", CUT_START + 22, (0, 0, math.radians(105)))


def make_shots():
    sc = bpy.context.scene
    for name, a, b, keys, fs in SHOTS:
        tgt = C.empty(f"Tgt_{name}", keys[0][2])
        cam = C.camera(f"Cam_{name}", lens=keys[0][3], fstop=fs, focus_obj=tgt)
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
        mk = sc.timeline_markers.new(name, frame=a)
        mk.camera = cam
    sc.camera = bpy.data.objects["Cam_S01"]


def build():
    sc = C.reset()
    C.setup_render(sc, frame_end=FRAMES)
    sc.cycles.volume_step_rate = 6.0
    sc.cycles.volume_max_steps = 128
    C.world(sc, (0.01, 0.012, 0.018), 1.0)
    room.build()
    root = atm.build(loc=(0, -0.33, 0))
    interior = atm.build_interior(root)
    ac.build(loc=(-0.12, 0.0, 2.72))
    bpy.context.view_layer.update()
    ac.animate_louver(1, 2, 55)  # open from the start (the AC is already running)
    airflow.build(bpy.data.objects["AC_Outlet"], on_frame=0, reveal_frames=50, power=AIR_POWER, pulse=AIR_PULSE)
    rig = ch.build(loc=(0.07, -1.02, 0), rot_z=math.pi)
    pose_customer(rig)
    vis([o for o in bpy.data.collections["Customer"].all_objects if o.type == "MESH"], [(CUST_IN, CUST_OUT)])
    vis(list(interior.all_objects), [(CUT_START, FRAMES)])
    cutaway()
    # dark studio for the internals hero: hide the room except the floor
    room_objs = [o for o in bpy.data.collections["Room"].all_objects if o.name != "Floor"]
    vis(room_objs, [(1, STUDIO[0] - 1), (STUDIO[1] + 1, FRAMES)])
    fxc = fx.build(SMOKE_GATE, FIRE_GATE)
    vis(list(fxc.all_objects), [(ERROR_FRAME - 15, FRAMES)])
    lights()
    make_shots()
    return sc


def export_overlay_track(sc, path):
    """Screen position (1920x1080) of the AC unit per frame, for the Remotion callout."""
    acu = bpy.data.objects["AC_Root"].matrix_world.translation + Vector((0.0, -0.12, 0.05))
    track = {}
    for f in range(1, FRAMES + 1):
        sc.frame_set(f)
        cam = sc.camera
        for mk in sorted(sc.timeline_markers, key=lambda m: m.frame):
            if mk.frame <= f:
                cam = mk.camera
        v = world_to_camera_view(sc, cam, acu)
        track[f] = [round(v.x * 1920, 1), round((1 - v.y) * 1080, 1)]
    with open(path, "w") as fh:
        json.dump(track, fh)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", default="")
    ap.add_argument("--scale", type=int, default=100)
    ap.add_argument("--samples", type=int, default=0)
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--track", default="")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=0)
    a = ap.parse_args()
    sc = build()
    sc.render.resolution_percentage = a.scale
    if a.samples:
        sc.cycles.samples = a.samples
    os.makedirs(os.path.dirname(BLEND), exist_ok=True)
    if a.save or a.render:
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    if a.track:
        export_overlay_track(sc, a.track)
    os.makedirs(OUT, exist_ok=True)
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
        sc.render.use_overwrite = False  # resumable
        sc.render.filepath = os.path.join(OUT, "f_")
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
