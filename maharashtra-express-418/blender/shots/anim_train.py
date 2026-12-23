"""Animated train shots (24 fps). One entry per storyboard shot.

usage:
  python3 anim_train.py -- <shot> test <frame> [w h samples]   -> renders/test/anim_<shot>_<frame>.png
  python3 anim_train.py -- <shot> render [w h samples]          -> renders/shots/<shot>/####.png (resumable)

Each shot: set ('ghat' / 'house'), time of day, train speed + head position, camera as a
function of the frame (position, target), lens/fstop and frame count. `step` > 1 renders every
n-th frame for slow shots; the edit fills the gaps with frame blending.
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import bpy  # noqa: E402

from lib import core, sky  # noqa: E402

FPS = 24
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def kmh(v):
    return v / 3.6 / FPS  # metres per frame


def ease(t):
    return t * t * (3 - 2 * t)


def ghat_pt(path, s, off=0.0, dz=0.0, ground=False):
    p, t, l = path.at(s)
    q = p + l * off
    z = (core.ground_z(q[0], q[1]) if ground else q[2]) or q[2]
    return np.array([q[0], q[1], z + dz])


# --------------------------------------------------------------------------- shot table
def shot_1_3(G):
    """Tunnel mouth in mist; a single headlight blooms deep inside. Locked, low."""
    P = G.PORTAL_S
    return dict(
        set="ghat", tod="night", n_coaches=3, frames=60, step=2, cam_s=P + 30,
        head=lambda f: P - 95 + kmh(55) * f,
        cam=lambda path, f: (ghat_pt(path, P + 24 - 0.02 * f, off=1.3, dz=0.55), ghat_pt(path, P - 2, off=0.0, dz=3.0)),
        lens=40, fstop=4.0, stones=(P - 5, P + 40))


def shot_1_5(G):
    """Loco bursts out of the tunnel at 4:12, rail-level low angle, horns."""
    P = G.PORTAL_S
    return dict(
        set="ghat", tod="night", n_coaches=5, frames=72, step=1, cam_s=200,
        head=lambda f: P - 4 + kmh(58) * f,
        cam=lambda path, f: (ghat_pt(path, 200 - 0.01 * f, off=2.7, dz=0.65), ghat_pt(path, P + 4 + 0.35 * f, off=0.0, dz=3.6 - 0.012 * f)),
        lens=30, fstop=5.6, stones=(P - 5, 215))


def shot_1_8(G):
    """Tail lights recede into the mist on the curve; track left empty."""
    return dict(
        set="ghat", tod="night", n_coaches=6, frames=60, step=2, cam_s=205,
        head=lambda f: 420 + kmh(60) * f,
        cam=lambda path, f: (ghat_pt(path, 205, off=2.9, dz=1.55), ghat_pt(path, 265, off=0.0, dz=1.6)),
        lens=50, fstop=5.6, stones=(195, 260))


def shot_4_5(G):
    """Wide from the hillside: headlight sweeping round the curve out of the tunnel."""
    P = G.PORTAL_S
    return dict(
        set="ghat", tod="night", n_coaches=8, frames=72, step=2, cam_s=245,
        head=lambda f: P + 2 + kmh(60) * f,
        cam=lambda path, f: (ghat_pt(path, 245, off=4.6, dz=2.0), ghat_pt(path, 185 + 0.15 * f, off=-2.6, dz=2.4)),
        lens=55, fstop=8.0, stones=(170, 250))


def shot_9_6(G):
    """Golden sunrise, mist lifting, train curving away; slow crane up and back."""
    return dict(
        set="ghat", tod="gold", n_coaches=12, frames=120, step=1, cam_s=215,
        head=lambda f: 300 + kmh(55) * f,
        cam=lambda path, f: (ghat_pt(path, 215 - 0.04 * f, off=-9.5 - 0.03 * f, dz=0.0, ground=True) + np.array([0, 0, 16 + 0.05 * f]),
                             ghat_pt(path, 300 + 0.12 * f, off=0.0, dz=7.0)),
        lens=45, fstop=8.0, stones=(200, 330))


SHOTS = {"1.3": shot_1_3, "1.5": shot_1_5, "1.8": shot_1_8, "4.5": shot_4_5, "9.6": shot_9_6}


# --------------------------------------------------------------------------- build
def build(shot_id, res, samples):
    import scene_ghat_tunnel as G

    spec = SHOTS[shot_id](G)
    core.reset(res=res, fps=FPS, samples=samples)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, spec["frames"]
    if spec["set"] == "ghat":
        tod = spec["tod"]
        path, tr, ground = G.build(time_of_day="none" if tod == "gold" else tod, n_coaches=spec["n_coaches"],
                                   cam_s=spec["cam_s"], stone_range=spec["stones"], near_r=170,
                                   clear=spec["clear"](G.track.Path(G.PATH_PTS)) if "clear" in spec else None)
        if tod == "gold":
            # same grade as the approved look-dev frame (lookdev_s9_2)
            p, t, l = path.at(300)
            az = math.degrees(math.atan2(t[1], t[0])) + 6
            sky.gold(elev=12, azimuth=az)
            sky.fog_volume(density=0.003, color=(1.0, 0.9, 0.8), size=(4000, 4000, 30), loc=(60, 20, 2), falloff_height=-0.5,
                           anisotropy=0.8)   # wide low haze: the far plain melts into the glow, ridges stay above it
    else:
        raise ValueError(spec["set"])
    tr.animate(path, spec["head"], 0, spec["frames"] + 1)
    # camera: keyframed location + target empty with track-to
    cam = core.camera(loc=(0, 0, 0), target=(1, 0, 0), lens=spec["lens"], fstop=spec["fstop"])
    tgt = bpy.data.objects.new("cam_target", None)
    core.link(tgt)
    con = cam.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    for f in range(0, spec["frames"] + 2):
        loc, look = spec["cam"](path, f)
        cam.location = tuple(loc)
        tgt.location = tuple(look)
        cam.keyframe_insert("location", frame=f)
        tgt.keyframe_insert("location", frame=f)
        if f == 1 and spec["fstop"]:
            cam.data.dof.focus_distance = float(np.linalg.norm(np.subtract(look, loc)))
    core.motion_blur(True, 0.5)
    return spec


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    shot_id, mode = args[0], args[1]
    if mode == "test":
        frame = int(args[2])
        rest = args[3:]
    else:
        frame = None
        rest = args[2:]
    res = (int(rest[0]), int(rest[1])) if len(rest) > 1 else (540, 960)
    samples = int(rest[2]) if len(rest) > 2 else 32
    t0 = time.time()
    spec = build(shot_id, res, samples)
    print("BUILD_S", round(time.time() - t0, 1), flush=True)
    if mode == "test":
        out = os.path.join(ROOT, "renders", "test", f"anim_{shot_id}_{frame:03d}.png")
        t0 = time.time()
        core.render(out, frame=frame)
        print("RENDER_S", round(time.time() - t0, 1), out, flush=True)
    else:
        d = os.path.join(ROOT, "renders", "shots", shot_id)
        os.makedirs(d, exist_ok=True)
        sc = bpy.context.scene
        for f in range(1, spec["frames"] + 1, spec["step"]):
            out = os.path.join(d, f"{f:04d}.png")
            if os.path.exists(out):
                continue
            t0 = time.time()
            sc.frame_set(f)
            sc.render.filepath = out
            bpy.ops.render.render(write_still=True)
            print("FRAME", shot_id, f, round(time.time() - t0, 1), flush=True)
        print("DONE", shot_id, flush=True)


if __name__ == "__main__":
    main()
