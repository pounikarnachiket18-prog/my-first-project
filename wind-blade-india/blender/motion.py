"""Global animation schedule (frames at 30 fps, frame 0 = 0.00 s).

Shot boundaries follow the reference cut points (REFERENCE_ANALYSIS.md)."""
import math

FPS = 30
TOTAL = 1612

SHOTS = [  # id, first frame, end frame (exclusive)
    ("S01", 0, 152), ("S02", 152, 198), ("S03", 198, 243), ("S04", 243, 299),
    ("S05", 299, 330), ("S06", 330, 420), ("S07", 420, 516), ("S08", 516, 580),
    ("S09", 580, 645), ("S10", 645, 720), ("S11", 720, 798), ("S12", 798, 876),
    ("S13", 876, 1080), ("S14", 1080, 1161), ("S15", 1161, 1219), ("S16", 1219, 1288),
    ("S17", 1288, 1322), ("S18", 1322, 1372), ("S19", 1372, 1500), ("S20", 1500, 1612),
]
SHOT = {k: (a, b) for k, a, b in SHOTS}
HANDLE = 4   # extra frames rendered either side for whip transitions


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def ramp(t, t0, t1, a, b, fn=ease):
    return lerp(a, b, fn((t - t0) / (t1 - t0)))


DEG = math.pi / 180
SMASH_T = 5.9


def state(f):
    """Rig state for global frame f -> dict(s, tilt, spin, roll, lane)."""
    t = f / FPS
    st = dict(lane=1.3, roll=0.0, roll_side=1, roll_drop=0.0, spin=0.0)
    if t < 17.2:                       # act 1 + lift (bend B, row 1)
        st["s"] = 490 + 6.0 * (t - SMASH_T)
        tilt = 0.5
        if t > 11.3:
            tilt = ramp(t, 11.3, 14.0, 0.5, 42.0)
        if t > 14.0:
            tilt = ramp(t, 14.0, 17.2, 42.0, 55.0)
        st["tilt"] = tilt * DEG
    elif t < 21.5:                     # rooftops / hairpin H1
        st["s"] = 668 + 7.0 * (t - 17.2)
        st["tilt"] = 55 * DEG
    elif t < 26.6:                     # standing up -> sail -> tips over (row 1)
        st["s"] = 538 + 4.5 * min(t - 21.5, 3.4) + 1.5 * max(0, min(t, 25.3) - 24.9)
        st["tilt"] = ramp(t, 21.5, 22.8, 55, 76) * DEG
        if t > 24.9:
            st["roll"] = roll_angle(t)
            st["roll_side"] = 1
    elif t < 29.2:                     # turning ring fitted (row 3, parked)
        st["s"] = 1085.0
        st["tilt"] = 76 * DEG
    else:                              # edge to wind, spinner, cab, horn, sign
        if t < 40.63:
            st["s"] = 1085 + 4.0 * (t - 29.2)
            st["tilt"] = 76 * DEG
            st["spin"] = ramp(t, 29.7, 31.4, 0.0, 90 * DEG)
        elif t < 45.73:
            st["s"] = 1362 + 5.0 * (t - 40.63)
            st["tilt"] = 78 * DEG
            st["spin"] = 90 * DEG
        elif t < 50.0:
            st["s"] = 1528 + 6.0 * (t - 45.73)
            st["tilt"] = 78 * DEG
            st["spin"] = 90 * DEG
        else:
            st["s"] = 1556 + 6.0 * (t - 50.0)
            st["tilt"] = 78 * DEG
            st["spin"] = 90 * DEG
    return st


ROLL_MAX = 91.2 * DEG   # terrain contact angle of the blade (checked against world.tz)


def roll_angle(t):
    u = min((t - 24.9) / 1.2, 1.0)
    ang = ROLL_MAX * u * u
    if t > 26.1:
        ang = ROLL_MAX - 3.5 * DEG * math.exp(-(t - 26.1) * 5) * abs(math.sin((t - 26.1) * 13))
    return ang


def ring_open(f):
    """Turning ring clamshell opening angle (0 = closed) during S12."""
    t = f / FPS
    if t < 26.6:
        return None   # ring not fitted yet (hidden)
    return ramp(t, 26.9, 27.9, 105 * DEG, 0.0)


def horns_visible(f):
    return f / FPS >= 42.35


def sign_visible(f):
    return f / FPS >= 44.35


def spinner_angle(f):
    t = f / FPS
    return t * 9.0
