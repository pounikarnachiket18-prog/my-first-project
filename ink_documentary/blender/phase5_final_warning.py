"""PHASE 5 - FINAL WARNING (reference 00:24.00-00:25.07, 32 frames @ 30 fps).

Shot: slow push-in on the brick bank facade. A purple-ink-stained Rs 500 note
floats in sharp focus; a red cross pops onto it; clean Rs 500/200 notes drift
in the blurred foreground. Ends on the documentary's final frame.

Run:  python phase5_final_warning.py <out_dir> [--preview] [--frames a-b]
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_assets as A  # noqa: E402

N_FRAMES = 32  # 1.0667 s
CAM_Z = 1.66
HERO_LOC = (0.02, 2.70, 1.77)


def ease_in_out(t):
    return t * t * (3 - 2 * t)


def ease_out(t):
    return 1 - (1 - t) ** 3


def build():
    scene = A.reset_scene()
    A.bank_facade(wall_y=6.0)
    A.daylight()

    # hero: ink-stained Rs 500, floating in focus
    hero = A.note("InkNote500", "note_500_ink.png", HERO_LOC, wave=0.05)
    cross = A.red_cross("RedCross", size=0.18, parent=hero, offset=(0.0, -0.03, 0.0))

    # foreground: clean notes fanned in a loose drifting pile (lower left)
    fg = []
    specs = [
        ("FG_200_a", "note_200_clean.png", (-0.08, 2.40, 1.36), (math.radians(8), math.radians(-14), math.radians(12))),
        ("FG_500_b", "note_500_clean.png", (0.04, 2.37, 1.33), (math.radians(6), math.radians(-6), math.radians(-12))),
        ("FG_500_c", "note_500_clean.png", (-0.12, 2.34, 1.30), (math.radians(4), math.radians(8), math.radians(18))),
        ("FG_500_d", "note_500_clean.png", (-0.06, 2.30, 1.26), (math.radians(10), math.radians(-12), math.radians(-6))),
    ]
    for name, tex, loc, rot in specs:
        fg.append(A.note(name, tex, loc, rot, wave=0.025, scale=1.2))

    cam = A.camera((0.0, 0.0, CAM_Z), (math.radians(90), 0, 0), focus_obj=hero, fstop=0.38)
    return scene, cam, hero, cross, fg


def pose(frame, cam, hero, cross, fg, fg_base):
    """Set every animated value for a frame (1..N_FRAMES)."""
    t = (frame - 1) / (N_FRAMES - 1)
    # camera: steady push-in towards the hero note, slight settle downward
    e = ease_in_out(min(1.0, t * 0.85 + 0.15 * t * t))
    cam.location = (0.0, 0.88 * e, CAM_Z - 0.05 * e)
    # hero bob and slow flutter
    hero.location = (HERO_LOC[0], HERO_LOC[1], HERO_LOC[2] + 0.010 * math.sin(t * math.pi * 1.4))
    hero.rotation_euler = (math.radians(24.0 + 2.0 * math.sin(t * 5.0)),
                           math.radians(-3.0 + 4.0 * t),
                           math.radians(-1.5 + 2.5 * math.sin(t * 3.0)))
    # red cross pop: already mid-pop at 00:24.00, overshoot then settle
    if frame <= 3:
        s = 0.70 + (1.10 - 0.70) * ease_out((frame - 1) / 2)
    elif frame <= 6:
        s = 1.10 - 0.10 * ease_in_out((frame - 3) / 3)
    else:
        s = 1.0
    cross.scale = (s, s, s)
    # foreground pile drifts down-left and towards camera
    for i, (o, (loc, rot)) in enumerate(zip(fg, fg_base)):
        o.location = (loc[0] - 0.03 * t, loc[1] - 0.12 * t, loc[2] - 0.06 * t - 0.004 * i * t)
        o.rotation_euler = (rot[0], rot[1] + math.radians(3) * t * (1 if i % 2 else -1), rot[2])


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = args[0] if args else "frames"
    preview = "--preview" in args
    frames = list(range(1, N_FRAMES + 1))
    if "--frames" in args:
        a, b = args[args.index("--frames") + 1].split("-")
        frames = list(range(int(a), int(b) + 1))
    os.makedirs(out, exist_ok=True)

    scene, cam, hero, cross, fg = build()
    fg_base = [(tuple(o.location), tuple(o.rotation_euler)) for o in fg]
    if preview:
        A.render_settings(scene, (1, N_FRAMES), res=(540, 960), samples=24)
    else:
        A.render_settings(scene, (1, N_FRAMES), samples=48)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "phase5_final_warning.blend"))
    for f in frames:
        scene.frame_set(f)
        pose(f, cam, hero, cross, fg, fg_base)
        scene.render.filepath = os.path.join(out, f"p5_{f:03d}.png")
        bpy.ops.render.render(write_still=True)
        print("rendered", f, flush=True)


if __name__ == "__main__":
    main()
