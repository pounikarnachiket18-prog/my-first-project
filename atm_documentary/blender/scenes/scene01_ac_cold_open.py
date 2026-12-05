"""SCENE 01 — 'The AC that never switches off'  (reference 0:00–0:10, 8 s here)

Reference: AC high on the wall blowing blue air down over the ATM; callout 'AC';
customer (bald, grey tee) stands at the ATM with his back to us.

JUST KNOW IT version (240 f @ 30 fps):
  f1–80    low-angle macro on the AC — louver swings open, the air switches on (NEW angle:
           introduces the AC as the subject before we see the ATM)
  f80–240  crane down along the airflow, revealing the ATM under the cold stream and the
           customer working the keypad; ends on the reference framing (AC top, ATM +
           customer below) for the 'AC' callout added in Remotion.

Usage:
  python3 scene01_ac_cold_open.py --stills 1,60,130,240 --scale 50   # quick checks
  python3 scene01_ac_cold_open.py --render                           # full 1080p sequence
  python3 scene01_ac_cold_open.py --save                             # write .blend only
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from lib import common as C, room, atm, ac, airflow, character as ch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(PROJ, "renders", "scene01")
BLEND = os.path.join(PROJ, "blender", "blend", "scene01_ac_cold_open.blend")

FRAMES = 240
AIR_ON = 46


def lights():
    # overhead softbox: neutral-warm key on ATM + customer
    C.area_light("Key", (0.6, -2.2, 3.25), (math.radians(38), 0, math.radians(12)), 1.6, 380,
                 color=(1.0, 0.93, 0.85), size_y=0.8)
    # downlight pool over the ATM
    sp = bpy.data.lights.new("Downlight", "SPOT")
    sp.energy = 420
    sp.spot_size = math.radians(70)
    sp.spot_blend = 0.6
    sp.shadow_soft_size = 0.15
    sp.color = (1.0, 0.86, 0.7)
    o = bpy.data.objects.new("Downlight", sp)
    o.location = (0.0, -0.9, 3.35)
    C.link(o)
    # cool rim from the left corner (sells the cold air) + low cool fill from the right
    C.area_light("RimCool", (-1.9, -0.5, 2.3), (math.radians(80), 0, math.radians(-110)), 1.0, 160,
                 color=(0.55, 0.72, 1.0))
    C.area_light("FillCool", (2.6, -2.4, 1.2), (math.radians(80), 0, math.radians(55)), 2.0, 45,
                 color=(0.6, 0.75, 1.0))
    # soft wash on the upper wall around the AC
    C.area_light("ACWash", (-0.1, -1.3, 3.3), (math.radians(20), 0, 0), 1.6, 70, color=(0.8, 0.88, 1.0), size_y=0.3)
    # a cool practical bounce from the airflow region
    C.point_light("AirGlow", (-0.1, -0.9, 2.0), 25, color=(0.3, 0.6, 1.0), radius=0.5)


def customer():
    rig = ch.build(loc=(0.07, -1.02, 0), rot_z=math.pi)
    return rig


def pose_customer(rig):
    """Idle at the ATM; right hand types on the keypad, head tilts down/up; breathing."""
    keypad_world = [(-0.06, -0.69, 1.19), (-0.02, -0.70, 1.185), (-0.07, -0.715, 1.175), (-0.03, -0.70, 1.19)]
    frames = [1, 70, 110, 140, 165, 190, 215, 240]
    for i, f in enumerate(frames):
        ch.rest(rig)
        breath = 0.025 * math.sin(f / 30.0 * 2.1)
        ch.rotate_local(rig, "spine", (1, 0, 0), math.radians(4) + breath)
        ch.rotate_local(rig, "chest", (1, 0, 0), math.radians(3) - breath * 0.5)
        # head looks at screen, small motion
        look = math.radians(-6 + 4 * math.sin(f / 40.0))
        ch.rotate_local(rig, "neck", (1, 0, 0), look)
        # right hand on keypad (character's right = -X local = +X world after 180° turn)
        tgt = ch.to_arm_space(rig, keypad_world[i % len(keypad_world)])
        tgt.z += 0.018 if i % 2 else 0.0  # press/lift
        ch.arm_ik(rig, "R", tgt + Vector((0, 0, 0.0)), pole=(-1.0, 0.5, -0.6), hand_dir=(0.25, -0.75, -0.45))
        # left arm relaxed, slightly away from body
        ch.aim(rig, "upperarm.L", (0.22, -0.05, -1))
        ch.aim(rig, "forearm.L", (0.12, -0.35, -1))
        ch.aim(rig, "hand.L", (0.08, -0.2, -1))
        ch.key_pose(rig, f)


def camera_move():
    tgt = C.empty("CamTarget", (-0.12, -0.2, 2.62))
    cam = C.camera("Cam", lens=55, fstop=2.2, focus_obj=tgt)
    con = cam.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    # (frame, cam location, target location, lens, fstop)
    keys = [
        (1, (0.85, -1.15, 2.05), (-0.10, -0.15, 2.62), 55, 2.0),
        (80, (0.55, -1.35, 2.15), (-0.12, -0.20, 2.58), 50, 2.2),
        (165, (1.35, -2.75, 2.3), (0.0, -0.5, 1.85), 35, 3.2),
        (240, (1.05, -3.35, 1.95), (-0.04, -0.45, 1.72), 31, 4.0),
    ]
    for f, cl, tl, lens, fs in keys:
        C.key(cam, "location", f, cl)
        C.key(tgt, "location", f, tl)
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)
        cam.data.dof.aperture_fstop = fs
        cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    for idb in (cam, tgt, cam.data):
        for fc in C.all_fcurves(idb):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    return cam


def build():
    sc = C.reset()
    C.setup_render(sc, frame_end=FRAMES)
    C.world(sc, (0.01, 0.012, 0.018), 1.0)
    room.build()
    atm.build(loc=(0, -0.33, 0))
    acr = ac.build(loc=(-0.12, 0.0, 2.72))
    bpy.context.view_layer.update()
    ac.animate_louver(18, 48, 55)
    airflow.build(bpy.data.objects["AC_Outlet"], on_frame=AIR_ON, reveal_frames=50)
    rig = customer()
    pose_customer(rig)
    lights()
    camera_move()
    return sc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", default="")
    ap.add_argument("--scale", type=int, default=100)
    ap.add_argument("--samples", type=int, default=0)
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--save", action="store_true")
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
        sc.render.filepath = os.path.join(OUT, "f_")
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
