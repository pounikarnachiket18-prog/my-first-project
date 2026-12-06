"""Shot-by-shot timeline. state(t) -> dict; apply(S, st) poses the scene.

Mechanical mapping (ISO, as taught in the reference):
  left stick  : X (left/right) -> swing left/right ; Y fwd/back -> arm out / arm in
  right stick : Y fwd/back -> boom down / boom up ; X right/left -> bucket dump / curl
  travel lever: fwd -> that track forward ; both fwd -> ahead ; left only -> turn right
Every machine motion below is DERIVED from the control inputs (integrated with a
hydraulic lag), never animated on its own.
"""
import math
from mathutils import Vector, Matrix
import machine, cab

FPS = 30
DURATION = 107.8  # 105.8 s reference + 2 s end card hold
FRAMES = int(round(DURATION * FPS))


def ss(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def track(keys, t):
    """keys: [(time, value)], smooth (eased) interpolation, holds at ends. value may be tuple."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t < t1:
            f = ss((t - t0) / (t1 - t0)) if t1 > t0 else 1
            if isinstance(v0, tuple):
                return tuple(a + (b - a) * f for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * f
    return keys[-1][1]


def pulse(t, a, b, ramp=0.35):
    """0..1 window with soft edges."""
    return ss((t - a) / ramp) * ss((b - t) / ramp)


# ------------------------------------------------------------------ control inputs (operator)
# stick values in -1..1.  LX: + = right, LY: + = forward ; same for right stick.
L_STICK_X = [(0, 0), (52.75, 0), (53.05, -1), (54.9, -1), (55.15, 0), (55.3, 0), (55.55, 1), (56.4, 1), (56.6, 0),
             (56.9, 0), (57.1, -1), (57.8, -1), (57.95, 0), (58.05, 0), (58.25, 1), (58.85, 1), (59.0, 0)]
L_STICK_Y = [(0, 0), (59.2, 0), (59.45, -1), (60.7, -1), (60.85, 0), (60.95, 0), (61.2, 1), (62.5, 1), (62.7, 0)]
R_STICK_Y = [(0, 0), (82.4, 0), (82.65, -1), (85.75, -1), (85.95, 0), (86.0, 0), (86.25, 0.85), (87.25, 0.85),
             (87.45, 0)]
R_STICK_X = [(0, 0), (88.15, 0), (88.4, 1), (89.4, 1), (89.55, 0), (89.7, 0), (89.95, -1), (90.65, -1), (90.8, 0)]
DUMP_T0 = 88.85
# travel levers (+ forward). Pedals are mechanically tied to the levers.
TRAVEL_L = [(0, 0), (66.3, 0), (66.7, 1), (69.0, 1), (69.4, 0), (69.6, 0), (70.0, -1), (71.7, -1), (72.0, 0),
            (72.15, 0), (72.5, 1), (74.0, 1), (74.3, 0),
            (77.4, 0), (77.8, 1), (79.4, 1), (79.7, 0),
            (91.0, 0), (91.6, 0.45), (93.8, 0.45), (94.0, 0),
            (102.4, 0), (102.9, 1), (107.8, 1)]
TRAVEL_R = [(0, 0), (66.3, 0), (66.7, 1), (69.0, 1), (69.4, 0), (69.6, 0), (70.0, -1), (71.7, -1), (72.0, 0),
            (74.35, 0), (74.7, 1), (76.3, 1), (76.6, 0),
            (77.4, 0), (77.8, 1), (79.4, 1), (79.7, 0),
            (91.0, 0), (91.6, 0.45), (93.8, 0.45), (94.0, 0),
            (102.4, 0), (102.9, 1), (107.8, 1)]
LOCK = [(0, 0), (46.6, 0), (48.4, 1)]                      # 0 = locked (up), 1 = unlocked (rotated 90 deg)
THROTTLE = [(0, 0), (39.6, 0), (41.6, 0.5)]                 # 0..1 of dial range, 0.5 = halfway
START_PRESS = [(0, 0), (31.0, 0), (31.12, 1), (31.4, 1), (31.52, 0), (32.6, 0), (32.72, 1), (35.9, 1), (36.02, 0)]
DOOR = [(0, 0), (27.9, 0), (28.0, 1.45), (30.2, 1.45), (30.3, 0), (48.9, 0), (49.0, 1.45), (56.45, 1.45), (56.5, 0),
        (62.2, 0), (62.3, 1.45), (65.35, 1.45), (65.4, 0)]
POWER_ON = 31.3
ENGINE_ON = 35.6
RABBIT_AT = 97.3

REST = dict(boom=0.25, arm=-1.62, rel=-0.35)
# hydraulic rates (rad/s at full stick) and travel speeds (m/s at full lever)
SWING_RATE = 0.42
ARM_RATE = 0.42
BOOM_RATE = 0.16
BKT_RATE = 0.95
LOW_SPEED, HIGH_SPEED = 0.55, 1.1
GAUGE = 2 * machine.TRACK_Y


_CACHE = {}


def machine_state(t):
    key = round(t * FPS)
    if not _CACHE:
        # integrate once over the full film at frame resolution
        dt = 1 / 120
        s = dict(swing=0.0, arm=REST['arm'], boom=REST['boom'], rel=REST['rel'], x=0.0, y=0.0, yaw=0.0,
                 offL=0.0, offR=0.0, vL=0.0, vR=0.0, sw_v=0.0, arm_v=0.0, boom_v=0.0, bkt_v=0.0)
        steps_per_frame = 4
        for f in range(FRAMES + 2):
            _CACHE[f] = dict(s)
            for j in range(steps_per_frame):
                tt = (f + j / steps_per_frame) / FPS
                _step(s, tt, dt)
    return _CACHE[min(key, FRAMES + 1)]


def _step(st, t, dt):
    live = track(LOCK, t) > 0.95
    lx = track(L_STICK_X, t) if live else 0
    ly = track(L_STICK_Y, t) if live else 0
    ry = track(R_STICK_Y, t) if live else 0
    rx = track(R_STICK_X, t) if live else 0
    spd = HIGH_SPEED if t >= RABBIT_AT else LOW_SPEED
    tl = track(TRAVEL_L, t) * spd if live else 0
    tr = track(TRAVEL_R, t) * spd if live else 0
    k = 1 - math.exp(-dt / 0.18)
    st['sw_v'] += (-lx * SWING_RATE - st['sw_v']) * k
    st['arm_v'] += (ly * ARM_RATE - st['arm_v']) * k
    st['boom_v'] += (-ry * BOOM_RATE - st['boom_v']) * k
    st['bkt_v'] += (rx * BKT_RATE - st['bkt_v']) * k
    st['vL'] += (tl - st['vL']) * k
    st['vR'] += (tr - st['vR']) * k
    st['swing'] += st['sw_v'] * dt
    st['arm'] = min(max(st['arm'] + st['arm_v'] * dt, -2.25), -0.85)
    st['boom'] = min(max(st['boom'] + st['boom_v'] * dt, -0.05), 0.75)
    st['rel'] = min(max(st['rel'] + st['bkt_v'] * dt, -0.7), 1.15)
    v = (st['vL'] + st['vR']) / 2
    w = (st['vR'] - st['vL']) / GAUGE
    st['yaw'] += w * dt
    st['x'] += -math.cos(st['yaw']) * v * dt
    st['y'] += -math.sin(st['yaw']) * v * dt
    st['offL'] += st['vL'] * dt
    st['offR'] += st['vR'] * dt


# ------------------------------------------------------------------ highlights
HL = {
    'hl_lock': [(3.3, 5.3), (45.5, 49.2)],
    'hl_ljoy': [(5.2, 8.3), (52.6, 53.5), (59.0, 60.05), (60.75, 61.6), (62.4, 65.3)],
    'hl_travel': [(8.4, 13.2), (65.6, 81.0), (90.8, 94.0)],
    'hl_footrest': [(13.4, 17.9)],
    'hl_rjoy': [(17.9, 19.0), (81.0, 83.35), (85.85, 86.7), (87.7, 88.6)],
    'hl_throttle': [(18.6, 20.0), (36.6, 42.0)],
    'hl_start': [(19.9, 22.45), (30.5, 36.4)],
    'yellow_boom': [(23.3, 24.3), (83.3, 85.9), (86.6, 87.7)],
    'yellow_arm': [(24.2, 25.3), (60.05, 60.75), (61.6, 62.4)],
    'bucket': [(25.2, 26.9), (88.6, 90.8)],
}


def highlight(name, t):
    return max([pulse(t, a, b, 0.3) for a, b in HL.get(name, [])] + [0.0])


# ------------------------------------------------------------------ cameras
# space: 'U' = upper-structure local (rides with swing + travel), 'R' = machine root (rides with travel only)
LJ = Vector(cab.LJOY) + Vector((0, 0, 0.17))
RJ = Vector(cab.RJOY) + Vector((0, 0, 0.17))
LOCKG = Vector(cab.LOCK_PIVOT) + Vector((0, 0, 0.27))
TRAV = Vector((-0.66, -0.84, 0.9))
PEDAL = Vector((-0.98, -0.84, 0.47))
THR = Vector(cab.THROTTLE)
STB = Vector(cab.START)
DISP = Vector(cab.DISPLAY)

V = Vector
SHOTS = [
    # (t0, t1, space, keys[(t, pos, target, lens)], fstop)
    (0.0, 1.0, 'R', [(0.0, V((-7.4, -4.6, 0.55)), V((-6.0, 0.0, 1.55)), 26), (1.0, V((-6.6, -4.6, 0.6)), V((-5.4, 0, 1.6)), 26)], 4.0),
    (1.0, 3.1, 'R', [(1.0, V((-3.8, -12.2, 1.6)), V((-2.6, 0, 2.0)), 30), (3.1, V((-2.4, -13.4, 1.8)), V((-2.4, 0, 2.0)), 30)], 8.0),
    (3.1, 5.0, 'U', [(3.1, V((-0.95, -0.92, 1.12)), LOCKG + V((0, 0, -0.05)), 24), (5.0, V((-0.86, -1.0, 1.06)), LOCKG + V((0, 0, -0.05)), 26)], 2.2),
    (5.0, 8.2, 'U', [(5.0, V((-0.95, -0.7, 1.25)), LJ, 24), (8.2, V((-0.9, -0.82, 1.22)), LJ, 26)], 2.4),
    (8.2, 13.0, 'U', [(8.2, V((-0.18, -0.84, 1.1)), TRAV + V((0, 0, 0.02)), 30), (10.3, V((-0.22, -0.84, 1.08)), TRAV, 30),
                      (12.0, V((-0.45, -0.84, 0.82)), PEDAL, 30), (13.0, V((-0.48, -0.84, 0.8)), PEDAL, 30)], 2.4),
    (13.0, 17.9, 'U', [(13.0, V((-0.42, -0.84, 0.92)), PEDAL + V((0.02, 0, 0)), 20), (17.9, V((-0.4, -0.84, 0.95)), PEDAL, 20)], 3.0),
    (17.9, 22.4, 'U', [(17.9, V((0.1, -0.72, 1.2)), RJ, 30), (19.0, V((0.12, -0.66, 1.16)), (RJ + THR) / 2, 30),
                       (20.0, V((0.1, -0.6, 1.12)), THR, 34), (21.4, V((0.12, -0.62, 1.1)), STB, 36), (22.4, V((0.12, -0.62, 1.09)), STB, 36)], 2.2),
    (22.4, 28.1, 'R', [(22.4, V((-2.6, -7.8, 2.2)), V((-2.6, 0.0, 2.9)), 30), (23.4, V((-3.0, -8.4, 2.4)), V((-3.4, 0, 3.0)), 30),
                       (24.2, V((-4.6, -7.6, 2.0)), V((-5.7, 0, 2.3)), 30), (25.2, V((-6.2, -4.2, 1.1)), V((-6.0, 0.0, 0.7)), 30),
                       (26.6, V((-6.4, -3.9, 1.0)), V((-6.0, 0.0, 0.7)), 32), (26.8, V((-2.6, -13.2, 1.9)), V((-2.6, 0, 1.9)), 28),
                       (28.1, V((-2.2, -13.8, 2.1)), V((-2.6, 0, 1.9)), 28)], 6.0),
    (28.1, 45.4, 'U', [(28.1, V((-0.4, -2.4, 1.7)), V((-0.7, -0.9, 1.0)), 22), (29.4, V((0.18, -0.86, 1.42)), V((-1.2, -0.84, 0.9)), 22),
                       (30.4, V((0.2, -0.7, 1.3)), (THR + STB) / 2, 28), (31.0, V((0.1, -0.62, 1.06)), STB, 40),
                       (36.2, V((0.1, -0.62, 1.05)), STB, 40), (37.0, V((0.02, -0.6, 1.06)), THR, 40), (40.0, V((0.0, -0.58, 1.06)), THR, 42),
                       (41.4, V((0.06, -0.62, 1.1)), RJ, 32), (42.3, V((0.1, -0.84, 1.2)), PEDAL + V((0.2, 0, 0.1)), 22),
                       (43.6, V((0.06, -0.84, 1.18)), PEDAL + V((0.15, 0, 0.05)), 22), (44.2, V((-0.75, -0.8, 1.15)), LJ, 28),
                       (45.4, V((-0.78, -0.82, 1.12)), LJ, 28)], 2.4),
    (45.4, 52.6, 'U', [(45.4, V((-0.02, -0.78, 1.2)), LOCKG + V((0.02, 0, -0.08)), 24), (48.8, V((-0.06, -0.8, 1.16)), LOCKG + V((-0.05, 0, -0.12)), 24),
                       (49.0, V((-0.2, -2.0, 1.55)), V((-0.45, -1.1, 0.95)), 20), (52.6, V((-0.35, -2.6, 1.65)), V((-0.55, -1.0, 1.1)), 20)], 4.0),
    (52.6, 53.4, 'U', [(52.6, V((-0.72, -1.05, 0.98)), LJ, 34), (53.4, V((-0.74, -1.04, 0.98)), LJ, 34)], 2.0),
    (53.4, 56.5, 'U', [(53.4, V((-0.25, -2.5, 1.7)), V((-0.6, -0.95, 1.15)), 20), (56.5, V((-0.3, -2.6, 1.75)), V((-0.6, -0.95, 1.15)), 20)], 4.0),
    (56.5, 59.0, 'R', [(56.5, V((-3.2, -12.0, 2.3)), V((-2.6, 0, 2.0)), 27), (59.0, V((-2.6, -12.6, 2.4)), V((-2.6, 0, 2.0)), 27)], 8.0),
    (59.0, 60.05, 'U', [(59.0, V((-0.72, -1.05, 0.98)), LJ, 34), (60.05, V((-0.73, -1.03, 0.98)), LJ, 34)], 2.0),
    (60.05, 60.75, 'U', [(60.05, V((-5.0, -4.6, 1.9)), V((-5.6, 0.12, 1.3)), 30), (60.75, V((-5.0, -4.7, 1.95)), V((-5.5, 0.12, 1.3)), 30)], 5.6),
    (60.75, 61.6, 'U', [(60.75, V((-0.72, -1.05, 0.98)), LJ, 34), (61.6, V((-0.73, -1.03, 0.98)), LJ, 34)], 2.0),
    (61.6, 62.4, 'U', [(61.6, V((-5.0, -4.6, 1.9)), V((-5.6, 0.12, 1.3)), 30), (62.4, V((-5.0, -4.7, 1.95)), V((-5.7, 0.12, 1.3)), 30)], 5.6),
    (62.4, 65.4, 'U', [(62.4, V((-0.2, -1.95, 1.35)), V((-0.55, -1.0, 0.85)), 22), (65.4, V((-0.3, -1.9, 1.32)), V((-0.6, -1.0, 0.85)), 22)], 3.5),
    (65.4, 77.2, 'U', [(65.4, V((0.22, -0.84, 1.48)), V((-1.6, -0.84, 0.75)), 24), (77.2, V((0.2, -0.84, 1.47)), V((-1.6, -0.84, 0.74)), 24)], 4.0),
    (77.2, 79.9, 'U', [(77.2, V((-0.58, -0.84, 0.74)), PEDAL + V((-0.04, 0, 0.03)), 26), (79.9, V((-0.6, -0.84, 0.72)), PEDAL + V((-0.04, 0, 0.03)), 26)], 2.6),
    (79.9, 81.0, 'U', [(79.9, V((0.22, -0.84, 1.48)), V((-1.6, -0.84, 0.75)), 24), (81.0, V((0.2, -0.84, 1.47)), V((-1.6, -0.84, 0.75)), 24)], 4.0),
    (81.0, 83.3, 'U', [(81.0, V((-0.05, -0.95, 1.12)), RJ, 32), (83.3, V((-0.08, -0.93, 1.1)), RJ, 34)], 2.2),
    (83.3, 85.85, 'R', [(83.3, V((-3.6, -11.5, 1.6)), V((-3.6, 0, 3.0)), 30), (85.85, V((-3.4, -11.8, 1.7)), V((-3.6, 0, 3.2)), 30)], 7.0),
    (85.85, 86.6, 'U', [(85.85, V((-0.05, -0.95, 1.12)), RJ, 32), (86.6, V((-0.07, -0.93, 1.1)), RJ, 34)], 2.2),
    (86.6, 87.7, 'R', [(86.6, V((-3.4, -11.8, 1.7)), V((-3.6, 0, 3.0)), 30), (87.7, V((-3.3, -12.0, 1.7)), V((-3.6, 0, 2.9)), 30)], 7.0),
    (87.7, 88.6, 'U', [(87.7, V((-0.78, -0.46, 1.08)), RJ, 32), (88.6, V((-0.78, -0.48, 1.07)), RJ, 32)], 2.2),
    (88.6, 90.8, 'U', [(88.6, V((-5.9, -3.2, 1.0)), V((-6.0, 0.12, 0.9)), 28), (90.8, V((-6.0, -3.3, 0.95)), V((-6.0, 0.12, 0.85)), 28)], 4.0),
    (90.8, 94.0, 'U', [(90.8, V((-0.35, -0.84, 1.18)), TRAV + V((-0.02, 0, 0.08)), 30), (94.0, V((-0.38, -0.84, 1.15)), TRAV + V((-0.02, 0, 0.08)), 30)], 2.4),
    (94.0, 102.0, 'U', [(94.0, V((-0.78, -0.6, 1.17)), DISP, 42), (98.8, V((-0.8, -0.59, 1.17)), DISP, 44),
                        (101.0, V((-0.45, -0.72, 1.22)), DISP, 30), (102.0, V((-0.4, -0.74, 1.22)), DISP, 30)], 2.8),
    (102.0, 107.8, 'U', [(102.0, V((0.1, -0.84, 1.3)), TRAV + V((-0.2, 0, 0)), 24), (107.8, V((-0.1, -0.84, 1.22)), TRAV + V((-0.2, 0, -0.02)), 26)], 3.0),
]


def shot_at(t):
    for i, s in enumerate(SHOTS):
        if s[0] <= t < s[1]:
            return i, s
    return len(SHOTS) - 1, SHOTS[-1]


def camera(t):
    i, (t0, t1, space, keys, fstop) = shot_at(t)
    if t <= keys[0][0]:
        k = keys[0]; return space, k[1], k[2], k[3], fstop, i
    for a, b in zip(keys, keys[1:]):
        if t < b[0]:
            f = ss((t - a[0]) / (b[0] - a[0]))
            return space, a[1].lerp(b[1], f), a[2].lerp(b[2], f), a[3] + (b[3] - a[3]) * f, fstop, i
    k = keys[-1]
    return space, k[1], k[2], k[3], fstop, i


# ------------------------------------------------------------------ apply
def state(t):
    ms = machine_state(t)
    return dict(t=t, ms=ms,
                lx=track(L_STICK_X, t), ly=track(L_STICK_Y, t), rx=track(R_STICK_X, t), ry=track(R_STICK_Y, t),
                tl=track(TRAVEL_L, t), tr=track(TRAVEL_R, t), lock=track(LOCK, t), thr=track(THROTTLE, t),
                press=track(START_PRESS, t), door=track(DOOR, t))


def pose_stick(base, pv, rings, x, y, tilt=0.32):
    # +y forward (-X) ; +x right (+Y)
    ry = -y * tilt
    rx = -x * tilt  # rotation about X: positive tilts top toward -Y (left)
    pv.rotation_euler = (rx, ry, 0)
    n = len(rings)
    for k, r in enumerate(rings):
        f = (k + 1) / (n + 1)
        r.rotation_euler = (rx * f, ry * f, 0)
        r.location.x = -math.sin(ry) * 0.016 * k * f * 0.8
        r.location.y = math.sin(rx) * -0.016 * k * f * 0.8


def apply(S, t):
    st = state(t)
    ms = st['ms']
    M, CB = S.m, S.cab
    M.root.location = (ms['x'], ms['y'], 0)
    M.root.rotation_euler = (0, 0, ms['yaw'])
    M.upper.rotation_euler = (0, 0, ms['swing'])
    # engine idle shake
    eng = 1.0 if t >= ENGINE_ON else 0.0
    M.upper.location.z = machine.SLEW_Z + eng * 0.0012 * math.sin(t * 2 * math.pi * 27.0)
    k = machine.pose_front(M, ms['boom'], ms['arm'], ms['arm'] + ms['rel'])
    machine.pose_tracks(M, ms['offL'], ms['offR'])
    M.door.rotation_euler = (0, 0, st['door'])
    # controls
    pose_stick(CB.lj_base, CB.lj, CB.lj_rings, st['lx'], st['ly'])
    pose_stick(CB.rj_base, CB.rj, CB.rj_rings, st['rx'], st['ry'])
    CB.lock.rotation_euler = (0, -st['lock'] * math.pi / 2 * 0.98, 0)
    for pv, v in zip(CB.travel, (st['tl'], st['tr'])):
        pv.rotation_euler = (0, -v * 0.3, 0)
    CB.throttle.rotation_euler = (0, 0, -st['thr'] * math.radians(270) + math.radians(135) - math.radians(0))
    CB.start.location.z = cab.START[2] - 0.006 * st['press']
    disp = 'off' if t < POWER_ON else ('turtle' if t < RABBIT_AT else 'rabbit')
    img = CB.display_imgs[disp]
    node = CB.display_mat.node_tree.nodes['IMG']
    if node.image != img:
        node.image = img
    # highlights
    for name in HL:
        from lib import set_hl
        set_hl(S.mats[name], highlight(name, t))
    # bucket load + falling clumps on dump
    dump_t0 = DUMP_T0
    rel = ms['rel']
    load = 1.0 if t < dump_t0 else max(0.0, 1.0 - (t - dump_t0) / 0.6)
    M.bucket_mud.scale = (1.25 * (0.3 + 0.7 * load), 0.95, 0.7 * (0.25 + 0.75 * load))
    M.bucket_mud.hide_render = load <= 0.02
    upper_mw = Matrix.Translation((ms['x'], ms['y'], 0)) @ Matrix.Rotation(ms['yaw'], 4, 'Z') @ Matrix.Translation((0, 0, machine.SLEW_Z)) @ Matrix.Rotation(ms['swing'], 4, 'Z')
    for i, c in enumerate(S.clumps):
        rel_t = t - (dump_t0 + 0.05 * i)
        if rel_t < 0:
            c.location = (0, 0, -50)
            continue
        # release point: bucket mouth at release time
        msr = machine_state(dump_t0 + 0.05 * i)
        kr = machine.kinematics(msr['boom'], msr['arm'], msr['arm'] + msr['rel'])
        mouth = ((kr['K'][0] + kr['tip'][0]) / 2, (kr['K'][1] + kr['tip'][1]) / 2)
        p0 = machine.plane3(mouth, machine.PLANE_Y + (i % 5 - 2) * 0.18)
        p0 = upper_mw @ p0
        vx = -0.6 - 0.25 * (i % 3)
        tt = rel_t
        z = p0.z + 0.3 * tt - 4.9 * tt * tt
        ground_z = 0.02
        if z < ground_z:
            # landed: find landing time, flatten
            a, b, cc = -4.9, 0.3, p0.z - ground_z
            tl = (-b - math.sqrt(b * b - 4 * a * cc)) / (2 * a)
            tt = tl
            z = ground_z
            c.scale = (1.4, 1.3, 0.45)
        else:
            c.scale = (1, 1, 1)
        c.location = (p0.x + vx * tt, p0.y + ((i * 37) % 7 - 3) * 0.03 * tt, z)
        c.rotation_euler = (tt * 3 + i, tt * 2, 0)
    # camera
    space, pos, tgt, lens, fstop, si = camera(t)
    if space == 'U':
        mw = upper_mw
    else:
        mw = Matrix.Translation((ms['x'], ms['y'], 0)) @ Matrix.Rotation(ms['yaw'], 4, 'Z')
    wp, wt = mw @ pos, mw @ tgt
    S.cam.location = wp
    S.cam.rotation_euler = (wt - wp).to_track_quat('-Z', 'Y').to_euler()
    S.cam.data.lens = lens
    S.cam.data.dof.focus_distance = (wt - wp).length
    S.cam.data.dof.aperture_fstop = fstop
    S.cam.data.clip_start = 0.02
    return st, si


ANCHORS = {
    'lock': lambda S: S.cab.lock.matrix_world @ Vector((0, 0, 0.33)),
    'ljoy': lambda S: S.cab.lj.matrix_world @ Vector((0, 0, 0.24)),
    'rjoy': lambda S: S.cab.rj.matrix_world @ Vector((0, 0, 0.24)),
    'travel': lambda S: (S.cab.travel[0].matrix_world @ Vector((0.205, 0, 0.6)) + S.cab.travel[1].matrix_world @ Vector((0.205, 0, 0.6))) / 2,
    'pedal': lambda S: (S.cab.travel[0].matrix_world @ Vector((-0.14, 0, 0.02)) + S.cab.travel[1].matrix_world @ Vector((-0.14, 0, 0.02))) / 2,
    'footL': lambda S: S.m.cab.matrix_world @ Vector((-0.92, cab.FOOTREST_Y[0], cab.FLOOR + 0.12)),
    'footR': lambda S: S.m.cab.matrix_world @ Vector((-0.92, cab.FOOTREST_Y[1], cab.FLOOR + 0.12)),
    'throttle': lambda S: S.cab.throttle.matrix_world @ Vector((0, 0, 0.03)),
    'start': lambda S: S.cab.start.matrix_world @ Vector((0, 0, 0.015)),
    'display': lambda S: S.cab.screen.matrix_world @ Vector((0, 0, 0)),
    'boom': lambda S: S.m.boom.matrix_world @ Vector((-2.9, 0, 1.5)),
    'arm': lambda S: S.m.arm.matrix_world @ Vector((-1.4, 0, 0.0)),
    'bucket': lambda S: S.m.bucket.matrix_world @ Vector((-0.75, 0, 0.3)),
}
