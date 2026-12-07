"""v2 timeline — "JUST KNOW IT: The Complete JCB Excavator Documentary".

Same principle as v1 (anim.py): the operator's inputs are keyed; every machine motion is
integrated from them (hydraulic lag, rates, limits), never animated on its own.
Teaching formula per control: IDENTIFY -> EXPLAIN -> DEMONSTRATE (hand/boot) -> RESULT (exterior
or split-screen) -> REMEMBER.

Verified against JCB documentation where available (see docs/refinement_plan_v2.md):
  * controls isolation lever: lever up = hydraulics isolated, down = live
  * Start/Stop button: first press wakes the display (PIN if prompted), then the engine is started
  * ISO control pattern (shown on screen as an assumption: "check your machine's pattern")
"""
import math, os
from mathutils import Vector, Matrix
import bpy
import machine, cab, rig, hands
from anim import ss, track, pulse, pose_stick

FPS = 30
DURATION = 180.5
FRAMES = int(round(DURATION * FPS))
V = Vector

# ================================================================== operator inputs (film time)
L_STICK_X = [(0, 0),
             (71.0, 0), (71.3, -1), (72.8, -1), (73.1, 0),                     # mistake: lever still up
             (79.8, 0), (80.1, -1), (81.6, -1), (81.9, 0), (82.4, 0), (82.7, 1), (84.2, 1), (84.5, 0),
             (86.0, 0), (86.3, -1), (87.3, -1), (87.6, 0), (88.0, 0), (88.3, 1), (89.3, 1), (89.6, 0),
             (142.3, 0), (142.6, -1), (144.1, -1), (144.4, 0),                 # swing to dump spot
             (150.2, 0), (150.5, 1), (152.0, 1), (152.3, 0)]                   # swing back
L_STICK_Y = [(0, 0),
             (91.2, 0), (91.45, -1), (92.9, -1), (93.1, 0),                    # arm in
             (93.6, 0), (93.85, 1), (95.0, 1), (95.2, 0),                      # arm out
             (96.9, 0), (97.3, -1), (100.4, -1), (100.8, 0),                   # slow-mo arm in
             (132.2, 0), (132.45, 1), (135.6, 1), (135.85, 0),                 # arm out for the dig
             (137.6, 0), (137.8, -1), (138.55, -1), (138.75, 0)]               # drag in (dig)
R_STICK_Y = [(0, 0),
             (126.2, 0), (126.45, -1), (128.4, -1), (128.6, 0),                # boom up
             (129.2, 0), (129.45, 0.9), (131.2, 0.9), (131.4, 0),              # boom down
             (134.0, 0), (134.25, 1), (135.95, 1), (136.15, 0),                  # boom down into the pit
             (137.6, 0), (137.8, -1), (138.75, -1), (138.95, 0),             # ease boom up while digging
             (138.95, 0), (139.15, -1), (141.6, -1), (141.8, 0),               # boom up with the load
             (150.4, 0), (150.65, -1), (151.6, -1), (151.8, 0),                # raise for the return swing
             (159.8, 0), (160.05, 1), (161.97, 1), (162.17, 0)]              # shutdown: bucket to ground
R_STICK_X = [(0, 0),
             (132.5, 0), (132.75, 1), (133.45, 1), (133.65, 0),                # open bucket for the dig
             (137.6, 0), (137.8, -1), (138.75, -1), (138.95, 0),               # curl = dig (fills the bucket)
             (145.7, 0), (146.0, 1), (148.8, 1), (149.1, 0),                   # dump (slow-mo window)
             (152.3, 0), (152.55, -1), (153.4, -1), (153.6, 0)]                # curl back for parking
TRAVEL_L = [(0, 0), (104.5, 0), (104.9, 1), (106.9, 1), (107.3, 0), (107.6, 0), (108.0, -1), (110.0, -1), (110.4, 0),
            (111.0, 0), (111.4, 1), (113.2, 1), (113.6, 0),
            (121.6, 0), (122.0, -1), (123.8, -1), (124.2, 0)]
TRAVEL_R = [(0, 0), (104.5, 0), (104.9, 1), (106.9, 1), (107.3, 0), (107.6, 0), (108.0, -1), (110.0, -1), (110.4, 0),
            (114.0, 0), (114.4, 1), (116.2, 1), (116.6, 0),
            (121.6, 0), (122.0, -1), (123.8, -1), (124.2, 0)]
LOCK = [(0, 0), (75.3, 0), (76.6, 1), (165.6, 1), (166.6, 0)]                 # 0 = up (isolated), 1 = down (live)
THROTTLE = [(0, 0), (66.3, 0), (68.3, 0.5), (164.0, 0.5), (165.0, 0)]
START_PRESS = [(0, 0), (58.45, 0), (58.55, 1), (58.85, 1), (58.95, 0),
               (61.45, 0), (61.55, 1), (62.7, 1), (62.8, 0),
               (167.3, 0), (167.4, 1), (167.65, 1), (167.75, 0)]
DOOR = [(0, 0), (20.3, 0), (20.4, 1.45), (24.0, 1.45), (24.1, 0)]
LOAD = [(0, 0), (137.75, 0), (138.8, 1.0)]                                     # soil in bucket (empties on dump)

DISPLAY_ON, DISPLAY_MAIN = 58.6, 60.0
CRANK_T0, ENGINE_ON, ENGINE_OFF = 61.6, 62.6, 167.55
RABBIT_AT = 155.2

SLOWMO = [(96.5, 101.0, 0.3), (145.5, 150.0, 0.35)]      # (t0, t1, time scale)

REST = dict(boom=0.40, arm=-1.62, rel=-0.58)   # bucket parked on the ground, curled
SWING_RATE, ARM_RATE, BOOM_RATE, BKT_RATE = 0.42, 0.42, 0.16, 0.95
LOW_SPEED, HIGH_SPEED = 0.55, 1.1
GAUGE = 2 * machine.TRACK_Y


def tscale(t):
    for a, b, s in SLOWMO:
        if a <= t < b:
            # ease in/out of the slow-mo over 0.3 s
            e = min(ss((t - a) / 0.3), ss((b - t) / 0.3))
            return 1 + (s - 1) * e
    return 1.0


_W = {}


def world_time(t):
    """Integrated 'machine time' (slow-mo windows run slower)."""
    if not _W:
        w, dt = 0.0, 1 / 240
        for f in range(FRAMES + 2):
            _W[f] = w
            for j in range(8):
                w += tscale((f + j / 8) / FPS) * dt
    f = int(t * FPS)
    return _W[min(f, FRAMES + 1)] + (t * FPS - f) / FPS * tscale(t)


_CACHE = {}


def machine_state(t):
    key = round(t * FPS)
    if not _CACHE:
        dt = 1 / 120
        s = dict(swing=0.0, arm=REST['arm'], boom=REST['boom'], rel=REST['rel'], x=0.0, y=0.0, yaw=0.0,
                 offL=0.0, offR=0.0, vL=0.0, vR=0.0, sw_v=0.0, arm_v=0.0, boom_v=0.0, bkt_v=0.0)
        for f in range(FRAMES + 2):
            _CACHE[f] = dict(s)
            for j in range(4):
                tt = (f + j / 4) / FPS
                _step(s, tt, dt * tscale(tt))
    return _CACHE[min(max(key, 0), FRAMES + 1)]


def _step(st, t, dt):
    live = track(LOCK, t) > 0.95 and ENGINE_ON <= t < ENGINE_OFF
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


def display_state(t):
    if t < DISPLAY_ON or t >= ENGINE_OFF + 0.15:
        return 'off'
    if t < DISPLAY_MAIN:
        return 'boot'
    sp = 'rabbit' if t >= RABBIT_AT else 'turtle'
    return sp + ('_live' if track(LOCK, t) > 0.95 else '_iso')


def engine_level(t):
    if t < CRANK_T0 or t >= ENGINE_OFF:
        return 0.0
    if t < ENGINE_ON:
        return 0.5
    return 1.0


# ================================================================== operator body: hands + boots
# (t0, t1, side, control, pose_override)
HANDS = [
    (27.4, 30.5, 'L', 'lock', None),
    (30.8, 34.0, 'L', 'ljoy', None),
    (34.2, 37.5, 'L', 'travelL', None), (34.25, 37.5, 'R', 'travelR', None),
    (46.7, 49.5, 'R', 'rjoy', None),
    (57.9, 59.4, 'R', 'start', None),
    (60.9, 63.2, 'R', 'start', None),
    (65.8, 69.0, 'R', 'throttle', None),
    (70.2, 74.5, 'L', 'ljoy', None),
    (74.6, 77.6, 'L', 'lock', None),
    (79.2, 85.5, 'L', 'ljoy', None),
    (90.6, 96.5, 'L', 'ljoy', None),
    (101.1, 104.0, 'L', 'travelL', None), (101.15, 104.0, 'R', 'travelR', None),
    (125.6, 132.0, 'R', 'rjoy', None),
    (137.0, 142.0, 'R', 'rjoy', None),
    (154.3, 156.0, 'R', 'display', None),
    (163.6, 165.3, 'R', 'throttle', None),
    (165.2, 166.9, 'L', 'lock', None),
    (166.8, 168.5, 'R', 'start', None),
]
# (t0, t1, where)
BOOTS = [(37.5, 40.5, 'pedal'), (40.5, 43.5, 'rest'), (121.0, 125.5, 'pedal')]
APPROACH = 0.35


def _is_cut(t1):
    return any(abs(sh['t1'] - t1) < 0.02 for sh in SHOTS)


def hand_at(t, side):
    best = None
    for t0, t1, sd, ctrl, po in HANDS:
        if sd != side or not (t0 <= t < t1):
            continue
        a = ss((t - t0) / APPROACH)
        if not _is_cut(t1):
            a = min(a, ss((t1 - t) / APPROACH))
        best = (ctrl, a, po)
    return best


def boots_at(t):
    for t0, t1, where in BOOTS:
        if t0 <= t < t1:
            return where
    return None


# ================================================================== highlights (identify)
HL = {   # full glow while a control is introduced; a short pulse when a demo starts
    'hl_lock': [(27.0, 30.5), (74.6, 77.0), (165.2, 166.9)],
    'hl_ljoy': [(30.5, 34.0), (79.0, 80.5), (90.5, 92.0)],
    'hl_travel': [(34.0, 40.5), (101.0, 104.0), (121.0, 122.5)],
    'hl_footrest': [(40.5, 43.5)],
    'hl_throttle': [(43.5, 45.2), (65.6, 67.0), (163.5, 165.0)],
    'hl_start': [(45.0, 46.5), (57.5, 58.6), (61.0, 61.6), (166.8, 167.5)],
    'hl_rjoy': [(46.5, 49.5), (125.5, 127.0), (137.0, 138.2)],
    'yellow_boom': [(50.2, 52.4), (126.3, 128.5)],
    'yellow_arm': [(52.2, 54.3), (91.2, 93.0)],
    'bucket': [(54.1, 56.2), (137.6, 139.0)],
    'belt': [(20.6, 24.0)],
}


def highlight(name, t):
    return max([pulse(t, a, b, 0.3) for a, b in HL.get(name, [])] + [0.0])


# ================================================================== cameras
LJ = V(cab.LJOY) + V((0, 0, 0.17))
RJ = V(cab.RJOY) + V((0, 0, 0.17))
LOCKG = V(cab.LOCK_PIVOT) + V((0, 0, 0.27))
TRAV = V((-0.6, -0.84, 0.98))
THR = V(cab.THROTTLE)
STB = V(cab.START)
DISP = V(cab.DISPLAY)
SPLIT = 'split'

# space: 'U' upper-structure local, 'R' machine root, 'T' world translation that follows the
# machine (no yaw), 'W' world.  keys: (t, pos, target, lens).  B = second camera (split screen).
SHOTS = [
    # ---- cold open
    dict(t0=0.0, t1=4.5, space='W', f=4.0, name='hero',
         keys=[(0.0, V((-7.6, -3.9, 0.42)), V((-2.6, 0.2, 2.4)), 18), (4.5, V((-6.7, -3.35, 0.5)), V((-2.5, 0.2, 2.5)), 18)]),
    dict(t0=4.5, t1=9.0, space='W', f=11.0, name='crane',
         keys=[(4.5, V((11, -21, 14)), V((-3, 2, 0.5)), 26), (9.0, V((6.5, -16.5, 8.5)), V((-3, 2, 0.8)), 26)]),
    # ---- safety first: walk-around
    dict(t0=9.0, t1=13.0, space='R', f=4.0, name='walk',
         keys=[(9.0, V((-4.6, -3.7, 0.75)), V((-1.6, -1.2, 0.45)), 22), (13.0, V((1.2, -4.3, 0.85)), V((0.6, -1.2, 0.45)), 22)]),
    dict(t0=13.0, t1=16.5, space='U', f=2.8, name='hose',
         keys=[(13.0, V((-1.55, -1.55, 0.75)), V((-1.75, 0.12, 0.85)), 35), (16.5, V((-2.15, -1.6, 1.05)), V((-2.25, 0.12, 1.25)), 35)]),
    dict(t0=16.5, t1=20.5, space='W', f=11.0, name='zone',
         keys=[(16.5, V((3.0, -15.0, 15.0)), V((-2.5, 0, 0)), 20), (20.5, V((1.5, -13.5, 17.0)), V((-2.5, 0, 0)), 20)]),
    dict(t0=20.5, t1=24.0, space='U', f=0.5, name='belt',
         keys=[(20.5, V((-0.48, -0.86, 1.2)), V((-1.0, -0.88, 1.06)), 26), (24.0, V((-0.64, -1.0, 1.14)), V((-1.02, -1.06, 1.08)), 30)]),  # v3: dashboard close-up (Ganpati + radio)
    # ---- the cab: identify every control
    dict(t0=24.0, t1=27.0, space='U', f=3.5, name='cabwide',
         keys=[(24.0, V((0.42, -0.62, 1.86)), V((-1.0, -0.86, 0.72)), 15), (27.0, V((0.32, -0.66, 1.8)), V((-1.0, -0.86, 0.72)), 15)]),
    dict(t0=27.0, t1=30.5, space='U', f=2.2, name='lock',
         keys=[(27.0, V((-0.95, -0.95, 1.15)), LOCKG + V((0, 0, -0.04)), 24), (30.5, V((-0.86, -1.0, 1.08)), LOCKG + V((0, 0, -0.04)), 26)]),
    dict(t0=30.5, t1=34.0, space='U', f=2.4, name='ljoy',
         keys=[(30.5, V((-0.95, -0.7, 1.25)), LJ, 24), (34.0, V((-0.9, -0.8, 1.22)), LJ, 26)]),
    dict(t0=34.0, t1=37.5, space='U', f=2.8, name='travel',
         keys=[(34.0, V((-0.2, -0.42, 1.22)), TRAV, 24), (37.5, V((-0.26, -0.46, 1.17)), TRAV, 26)]),
    dict(t0=37.5, t1=40.5, space='U', f=3.0, name='pedals',
         keys=[(37.5, V((-1.06, -0.86, 0.98)), V((-0.72, -0.84, 0.45)), 17), (40.5, V((-1.06, -0.82, 0.96)), V((-0.76, -0.84, 0.45)), 18)]),
    dict(t0=40.5, t1=43.5, space='U', f=3.0, name='rests',
         keys=[(40.5, V((-1.06, -0.82, 0.96)), V((-0.8, -0.84, 0.42)), 18), (43.5, V((-1.05, -0.84, 0.92)), V((-0.84, -0.84, 0.42)), 18)]),
    dict(t0=43.5, t1=46.5, space='U', f=2.2, name='thrstart',
         keys=[(43.5, V((0.12, -0.66, 1.16)), THR, 32), (45.0, V((0.12, -0.64, 1.14)), (THR + STB) / 2, 34), (46.5, V((0.12, -0.62, 1.1)), STB, 36)]),
    dict(t0=46.5, t1=49.5, space='U', f=2.2, name='rjoy',
         keys=[(46.5, V((-0.05, -0.95, 1.12)), RJ, 30), (49.5, V((-0.08, -0.93, 1.1)), RJ, 32)]),
    dict(t0=49.5, t1=57.5, space='R', f=6.0, name='front',
         keys=[(49.5, V((-2.4, -8.4, 2.4)), V((-3.4, 0.0, 2.8)), 28), (52.3, V((-4.4, -7.8, 2.2)), V((-5.4, 0, 2.2)), 28),
               (54.2, V((-6.0, -5.0, 1.3)), V((-6.0, 0.0, 0.8)), 30), (55.8, V((-4.6, -4.4, 1.6)), V((-3.0, 0.1, 1.7)), 30),
               (57.5, V((-4.2, -4.6, 1.7)), V((-2.8, 0.1, 1.8)), 30)]),
    # ---- start-up
    dict(t0=57.5, t1=59.3, space='U', f=2.2, name='start1',
         keys=[(57.5, V((0.12, -0.63, 1.11)), STB, 34), (59.3, V((0.12, -0.62, 1.1)), STB, 36)]),
    dict(t0=59.3, t1=61.0, space='U', f=2.8, name='bootdisp',
         keys=[(59.3, V((-0.76, -0.61, 1.17)), DISP, 40), (61.0, V((-0.78, -0.6, 1.17)), DISP, 42)]),
    dict(t0=61.0, t1=63.4, space='U', f=2.2, name='start2',
         keys=[(61.0, V((0.12, -0.62, 1.1)), STB, 36), (63.4, V((0.11, -0.61, 1.08)), STB, 38)]),
    dict(t0=63.4, t1=65.6, space='R', f=5.0, name='engine',
         keys=[(63.4, V((5.6, -5.8, 1.7)), V((1.2, 0.2, 1.7)), 24), (65.6, V((5.2, -5.4, 1.75)), V((1.2, 0.2, 1.75)), 24)]),
    dict(t0=65.6, t1=70.0, space='U', f=2.4, name='throttle',
         keys=[(65.6, V((-0.02, -0.66, 1.12)), THR, 34), (70.0, V((-0.03, -0.64, 1.1)), THR, 36)]),
    # ---- isolation lever: the classic mistake, then unlock
    dict(t0=70.0, t1=74.5, space='U', f=2.0, name='mistake', split=True,
         keys=[(70.0, V((-0.74, -1.05, 1.0)), LJ, 32), (74.5, V((-0.75, -1.04, 0.99)), LJ, 32)],
         B=dict(space='R', keys=[(70.0, V((-2.8, -19.0, 3.2)), V((-3.2, 0, 1.9)), 34), (74.5, V((-2.8, -18.5, 3.2)), V((-3.2, 0, 1.9)), 34)])),
    dict(t0=74.5, t1=79.0, space='U', f=2.4, name='lock2',
         keys=[(74.5, V((-0.02, -0.78, 1.2)), LOCKG + V((0.0, 0, -0.08)), 24), (79.0, V((-0.06, -0.8, 1.16)), LOCKG + V((-0.05, 0, -0.12)), 25)]),
    # ---- left joystick: swing + arm
    dict(t0=79.0, t1=85.5, space='U', f=2.0, name='swing', split=True,
         keys=[(79.0, V((-0.74, -1.05, 1.0)), LJ, 32), (85.5, V((-0.75, -1.04, 0.99)), LJ, 32)],
         B=dict(space='R', keys=[(79.0, V((-2.8, -19.0, 3.2)), V((-3.2, 0, 1.9)), 34), (85.5, V((-2.8, -18.5, 3.2)), V((-3.2, 0, 1.9)), 34)])),
    dict(t0=85.5, t1=90.5, space='R', f=11.0, name='swingtop',
         keys=[(85.5, V((-1.5, -1.0, 21.0)), V((-1.5, 0.0, 0.0)), 22), (90.5, V((-1.5, -1.0, 19.5)), V((-1.5, 0.0, 0.0)), 22)]),
    dict(t0=90.5, t1=96.5, space='U', f=2.0, name='arm', split=True,
         keys=[(90.5, V((-0.74, -1.05, 1.0)), LJ, 32), (96.5, V((-0.75, -1.04, 0.99)), LJ, 32)],
         B=dict(space='R', keys=[(90.5, V((-4.0, -16.0, 2.6)), V((-4.8, 0, 2.2)), 30), (96.5, V((-4.0, -15.6, 2.6)), V((-4.8, 0, 2.2)), 30)])),
    dict(t0=96.5, t1=101.0, space='U', f=2.8, name='armcyl',
         keys=[(96.5, V((-3.75, -1.55, 4.55)), V((-5.0, 0.12, 4.05)), 40), (101.0, V((-4.3, -1.5, 4.62)), V((-5.3, 0.12, 4.05)), 40)]),
    # ---- travel
    dict(t0=101.0, t1=104.0, space='U', f=2.8, name='travelpov',
         keys=[(101.0, V((-0.2, -0.42, 1.22)), TRAV, 24), (104.0, V((-0.24, -0.45, 1.19)), TRAV, 25)]),
    dict(t0=104.0, t1=110.5, space='T', f=6.0, name='travelside',
         keys=[(104.0, V((-1.0, -10.5, 1.4)), V((-1.0, 0, 1.2)), 24), (110.5, V((-1.0, -10.0, 1.5)), V((-1.0, 0, 1.2)), 24)]),
    dict(t0=110.5, t1=117.0, space='W', f=11.0, name='turntop',
         keys=[(110.5, V((-1.5, -1.6, 19.0)), V((-1.5, 0.0, 0.0)), 22), (117.0, V((-1.8, -1.6, 19.0)), V((-1.8, 0.0, 0.0)), 22)]),
    dict(t0=117.0, t1=121.0, space='R', f=3.2, name='sprocket',
         keys=[(117.0, V((3.8, -3.3, 0.75)), V((1.85, -1.2, 0.5)), 30), (121.0, V((3.4, -3.2, 0.7)), V((1.85, -1.2, 0.5)), 32)]),
    dict(t0=121.0, t1=125.5, space='U', f=3.0, name='pedals2',
         keys=[(121.0, V((-1.06, -0.86, 0.98)), V((-0.72, -0.84, 0.45)), 17), (125.5, V((-1.06, -0.82, 0.96)), V((-0.74, -0.84, 0.45)), 18)]),
    # ---- right joystick: boom, dig, dump
    dict(t0=125.5, t1=132.0, space='U', f=2.0, name='boom', split=True,
         keys=[(125.5, V((-0.05, -0.95, 1.12)), RJ, 32), (132.0, V((-0.07, -0.93, 1.1)), RJ, 32)],
         B=dict(space='R', keys=[(125.5, V((-3.6, -17.5, 2.4)), V((-3.8, 0, 3.0)), 32), (132.0, V((-3.6, -17.0, 2.4)), V((-3.8, 0, 3.0)), 32)])),
    dict(t0=132.0, t1=137.0, space='R', f=5.0, name='digprep',
         keys=[(132.0, V((-3.4, -7.4, 2.6)), V((-7.4, 0.0, 0.3)), 24), (137.0, V((-4.2, -7.0, 2.2)), V((-8.0, 0.0, 0.0)), 24)]),
    dict(t0=137.0, t1=142.0, space='U', f=2.0, name='curl', split=True,
         keys=[(137.0, V((-0.05, -0.95, 1.12)), RJ, 32), (142.0, V((-0.07, -0.93, 1.1)), RJ, 32)],
         B=dict(space='R', keys=[(137.0, V((-4.6, -7.6, 1.9)), V((-8.3, 0.0, 0.6)), 20), (142.0, V((-4.4, -7.8, 2.4)), V((-7.9, 0.0, 1.9)), 20)])),
    dict(t0=142.0, t1=145.5, space='R', f=7.0, name='swingdump',
         keys=[(142.0, V((-0.5, -12.0, 3.2)), V((-4.2, -1.5, 1.0)), 22), (145.5, V((-0.8, -11.6, 3.0)), V((-4.4, -2.5, 1.0)), 22)]),
    dict(t0=145.5, t1=150.0, space='R', f=3.0, name='dump', target='bucket',
         keys=[(145.5, V((-2.2, -9.2, 1.4)), None, 34), (150.0, V((-2.0, -9.0, 1.3)), None, 34)]),
    dict(t0=150.0, t1=153.5, space='R', f=7.0, name='return',
         keys=[(150.0, V((-0.8, -11.6, 3.0)), V((-4.4, -2.0, 1.0)), 22), (153.5, V((-1.0, -11.8, 2.9)), V((-4.0, -0.5, 1.2)), 22)]),
    # ---- travel speed
    dict(t0=153.5, t1=159.5, space='U', f=2.8, name='speed',
         keys=[(153.5, V((-0.78, -0.6, 1.17)), DISP, 40), (157.0, V((-0.8, -0.59, 1.17)), DISP, 42),
               (159.5, V((-0.62, -0.68, 1.2)), DISP, 30)]),
    # ---- safe shutdown
    dict(t0=159.5, t1=163.5, space='R', f=6.0, name='shut1',
         keys=[(159.5, V((-3.0, -13.0, 2.2)), V((-3.4, 0, 1.6)), 26), (163.5, V((-3.0, -12.4, 2.0)), V((-3.6, 0, 1.2)), 26)]),
    dict(t0=163.5, t1=165.2, space='U', f=2.4, name='shut_thr',
         keys=[(163.5, V((-0.02, -0.66, 1.12)), THR, 34), (165.2, V((-0.03, -0.64, 1.1)), THR, 36)]),
    dict(t0=165.2, t1=166.8, space='U', f=2.4, name='shut_lock',
         keys=[(165.2, V((-0.95, -0.95, 1.15)), LOCKG + V((0, 0, -0.06)), 24), (166.8, V((-0.9, -0.98, 1.1)), LOCKG + V((0, 0, -0.02)), 25)]),
    dict(t0=166.8, t1=168.5, space='U', f=2.2, name='shut_start',
         keys=[(166.8, V((0.12, -0.63, 1.11)), STB, 34), (168.5, V((0.12, -0.62, 1.1)), STB, 36)]),
    # ---- recap / disclaimer / end (graphics over a slow wide)
    dict(t0=168.5, t1=180.5, space='W', f=11.0, name='outro',
         keys=[(168.5, V((-1.5, -15.5, 2.6)), V((-2.6, 0, 1.8)), 30), (180.5, V((-1.5, -17.5, 3.0)), V((-2.6, 0, 1.8)), 30)]),
]


def shot_at(t):
    for i, s in enumerate(SHOTS):
        if s['t0'] <= t < s['t1']:
            return i, s
    return len(SHOTS) - 1, SHOTS[-1]


def _interp(keys, t):
    if t <= keys[0][0]:
        k = keys[0]; return k[1], k[2], k[3]
    for a, b in zip(keys, keys[1:]):
        if t < b[0]:
            f = ss((t - a[0]) / (b[0] - a[0]))
            tg = None if a[2] is None else a[2].lerp(b[2], f)
            return a[1].lerp(b[1], f), tg, a[3] + (b[3] - a[3]) * f
    k = keys[-1]
    return k[1], k[2], k[3]


def space_matrix(space, ms):
    if space == 'U':
        return (Matrix.Translation((ms['x'], ms['y'], 0)) @ Matrix.Rotation(ms['yaw'], 4, 'Z') @
                Matrix.Translation((0, 0, machine.SLEW_Z)) @ Matrix.Rotation(ms['swing'], 4, 'Z'))
    if space == 'R':
        return Matrix.Translation((ms['x'], ms['y'], 0)) @ Matrix.Rotation(ms['yaw'], 4, 'Z')
    if space == 'T':
        return Matrix.Translation((ms['x'], ms['y'], 0))
    return Matrix()


def plane_world(ms, p, y=None):
    return space_matrix('U', ms) @ machine.plane3(p, machine.PLANE_Y if y is None else y)


def cyl_mid(ms, which):
    k = machine.kinematics(ms['boom'], ms['arm'], ms['arm'] + ms['rel'])
    a, b = {'arm': ('arm_base', 'arm_rod'), 'boom': ('boom_base', 'boom_rod'), 'bkt': ('bkt_base', 'A')}[which]
    return ((k[a][0] + k[b][0]) / 2, (k[a][1] + k[b][1]) / 2)


def special_target(S, name, ms):
    if name == 'armcyl':
        return plane_world(ms, cyl_mid(ms, 'arm'))
    if name == 'bucket':
        return S.m.bucket.matrix_world @ V((-0.7, 0, 0.3))
    raise KeyError(name)


def set_camera(S, t, which='A'):
    i, sh = shot_at(t)
    ms = machine_state(t)
    if which == 'B':
        space, keys = sh['B']['space'], sh['B']['keys']
    else:
        space, keys = sh['space'], sh['keys']
    pos, tgt, lens = _interp(keys, t)
    mw = space_matrix(space, ms)
    wp = mw @ pos
    bpy.context.view_layer.update()
    wt = special_target(S, sh['target'], ms) if (tgt is None and 'target' in sh) else mw @ tgt
    d = wt - wp
    up = 'Y'
    S.cam.location = wp
    S.cam.rotation_euler = d.to_track_quat('-Z', up).to_euler()
    S.cam.data.lens = lens
    S.cam.data.dof.focus_distance = d.length
    S.cam.data.dof.aperture_fstop = sh['f']
    S.cam.data.clip_start = 0.02
    return i, sh


# ================================================================== scene extras (v2 only)
def setup(S):
    """Extra v2 objects: display screens, swing-zone ring, belt highlight."""
    import lib
    from PIL import Image, ImageDraw, ImageFont
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ddir = os.path.join(ROOT, 'assets', 'display_v2')
    os.makedirs(ddir, exist_ok=True)
    W, H = 640, 480
    fb = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 34)
    fs = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 22)
    src = {k: Image.open(bpy.path.abspath(img.filepath)).convert('RGB') for k, img in S.cab.display_imgs.items()}
    imgs = {'off': src['off']}
    boot = Image.new('RGB', (W, H), (4, 5, 7)); d = ImageDraw.Draw(boot)
    d.text((W // 2, 190), 'SYSTEM CHECK', fill=(220, 224, 228), font=fb, anchor='mm')
    for k in range(5):
        d.ellipse([W // 2 - 70 + k * 30, 250, W // 2 - 58 + k * 30, 262], fill=(244, 196, 0) if k < 3 else (60, 64, 70))
    d.text((W // 2, 320), 'ENTER PIN IF PROMPTED', fill=(150, 156, 162), font=fs, anchor='mm')
    imgs['boot'] = boot

    def padlock(img, locked):
        im = img.copy(); d = ImageDraw.Draw(im)
        x, y = 470, 250
        col = (230, 90, 60) if locked else (120, 200, 120)
        d.rounded_rectangle([x, y, x + 60, y + 48], 6, fill=col)
        if locked:
            d.arc([x + 10, y - 34, x + 50, y + 14], 180, 360, fill=col, width=8)
        else:
            d.arc([x + 26, y - 40, x + 66, y + 8], 200, 360, fill=col, width=8)
        d.text((x + 30, y + 70), 'LOCKED' if locked else 'LIVE', fill=col, font=fs, anchor='mm')
        return im
    for sp in ('turtle', 'rabbit'):
        imgs[sp + '_iso'] = padlock(src[sp], True)
        imgs[sp + '_live'] = padlock(src[sp], False)
    S.disp_v2 = {}
    for k, im in imgs.items():
        p = os.path.join(ddir, f'{k}.png'); im.save(p)
        S.disp_v2[k] = bpy.data.images.load(p)
    # lap belt across the seat cushion + buckle (highlightable)
    belt = S.mats['belt']
    lib.add_highlight(belt, lib.AMBER, strength=1.5, tint=0.2)
    lib.box('lapbelt_L', (0.05, 0.24, 0.008), (0.2, -0.97, 0.835), belt, S.m.cab, rot=(0.12, 0, 0), bevel=0.003)
    lib.box('lapbelt_R', (0.05, 0.2, 0.008), (0.2, -0.7, 0.835), belt, S.m.cab, rot=(-0.12, 0, 0), bevel=0.003)
    lib.box('lapbelt_buckle', (0.06, 0.07, 0.022), (0.2, -0.83, 0.845), S.mats['steel'], S.m.cab, bevel=0.006)
    # swing-zone ring (dashed amber band on the ground, radius = front reach)
    m = lib.new_mat('zone')
    nt, ln = lib.nodes(m)
    em = nt.new('ShaderNodeEmission'); em.inputs['Color'].default_value = lib.AMBER; em.inputs['Strength'].default_value = 4.0
    ln.new(em.outputs[0], nt.get('Material Output').inputs['Surface'])
    S.zone_val = nt.new('ShaderNodeValue'); S.zone_val.outputs[0].default_value = 0.0
    tr = nt.new('ShaderNodeBsdfTransparent'); mx = nt.new('ShaderNodeMixShader')
    ln.new(S.zone_val.outputs[0], mx.inputs[0]); ln.new(tr.outputs[0], mx.inputs[1]); ln.new(em.outputs[0], mx.inputs[2])
    ln.new(mx.outputs[0], nt.get('Material Output').inputs['Surface'])
    import env
    S.zone = []
    R = 9.2
    for k in range(36):
        a0, a1 = 2 * math.pi * k / 36, 2 * math.pi * (k + 0.6) / 36
        pts = []
        for j in range(6):
            a = a0 + (a1 - a0) * j / 5
            pts.append((math.cos(a), math.sin(a)))
        vs, fs_ = [], []
        for j, (cx, cy) in enumerate(pts):
            for rr in (R - 0.12, R + 0.12):
                x, y = rr * cx, rr * cy
                vs.append((x, y, env.height_at(x, y) + 0.06))
            if j:
                b = 2 * j
                fs_.append((b - 2, b - 1, b + 1, b))
        S.zone.append(lib.mesh_ob(f'zone{k}', vs, fs_, m))
    for z in S.zone:
        z.visible_shadow = False


def zone_level(t):
    return pulse(t, 16.8, 20.5, 0.6)


# ================================================================== pose everything at film time t
def state(t):
    ms = machine_state(t)
    return dict(t=t, ms=ms, lx=track(L_STICK_X, t), ly=track(L_STICK_Y, t), rx=track(R_STICK_X, t),
                ry=track(R_STICK_Y, t), tl=track(TRAVEL_L, t), tr=track(TRAVEL_R, t), lock=track(LOCK, t),
                thr=track(THROTTLE, t), press=track(START_PRESS, t), door=track(DOOR, t), load=track(LOAD, t))


def dump_release():
    """First film time the bucket has opened past the spill angle (soil starts to leave)."""
    if not hasattr(dump_release, 'v'):
        dump_release.v = None
        for f in range(int(145 * FPS), int(150 * FPS)):
            if machine_state(f / FPS)['rel'] > -0.25:
                dump_release.v = f / FPS
                break
    return dump_release.v


def apply(S, t, which='A'):
    import lib
    st = state(t)
    ms = st['ms']
    M, CB = S.m, S.cab
    M.root.location = (ms['x'], ms['y'], 0)
    M.root.rotation_euler = (0, 0, ms['yaw'])
    M.upper.rotation_euler = (0, 0, ms['swing'])
    eng = engine_level(t)
    wt = world_time(t)
    M.upper.location.z = machine.SLEW_Z + eng * 0.0012 * math.sin(wt * 2 * math.pi * (27.0 if eng > 0.9 else 9.0))
    machine.pose_front(M, ms['boom'], ms['arm'], ms['arm'] + ms['rel'])
    machine.pose_tracks(M, ms['offL'], ms['offR'])
    M.door.rotation_euler = (0, 0, st['door'])
    pose_stick(CB.lj_base, CB.lj, CB.lj_rings, st['lx'], st['ly'])
    pose_stick(CB.rj_base, CB.rj, CB.rj_rings, st['rx'], st['ry'])
    CB.lock.rotation_euler = (0, -st['lock'] * math.pi / 2 * 0.98, 0)
    for pv, v in zip(CB.travel, (st['tl'], st['tr'])):
        pv.rotation_euler = (0, -v * 0.3, 0)
    CB.throttle.rotation_euler = (0, 0, -st['thr'] * math.radians(270) + math.radians(135))
    CB.start.location.z = cab.START[2] - 0.006 * st['press']
    img = S.disp_v2[display_state(t)]
    node = CB.display_mat.node_tree.nodes['IMG']
    if node.image != img:
        node.image = img
    for name in HL:
        lib.set_hl(S.mats[name], highlight(name, t))
    S.zone_val.outputs[0].default_value = zone_level(t)
    for z in S.zone:
        z.hide_render = zone_level(t) < 0.01
    # soil in the bucket: fills during the dig curl, pours out on the dump
    rel_t0 = dump_release()
    load = st['load']
    if rel_t0 is not None and t >= rel_t0:
        load *= max(0.0, 1.0 - (wt - world_time(rel_t0)) / 0.9)
    M.bucket_mud.scale = (1.25 * (0.3 + 0.7 * load), 0.95, 0.7 * (0.25 + 0.75 * load))
    M.bucket_mud.hide_render = load <= 0.02
    upper_mw = space_matrix('U', ms)
    for i, c in enumerate(S.clumps):
        if rel_t0 is None:
            c.location = (0, 0, -50); continue
        t_rel = world_time(rel_t0) + 0.035 * i
        rt = wt - t_rel
        if rt < 0:
            c.location = (0, 0, -50); continue
        # release point = bucket mouth at the clump's own release moment (film time from world time)
        tf = rel_t0 + 0.035 * i / max(tscale(rel_t0), 0.2)
        msr = machine_state(tf)
        kr = machine.kinematics(msr['boom'], msr['arm'], msr['arm'] + msr['rel'])
        mouth = ((kr['K'][0] + kr['tip'][0]) / 2, (kr['K'][1] + kr['tip'][1]) / 2)
        p0 = space_matrix('U', msr) @ machine.plane3(mouth, machine.PLANE_Y + ((i * 7) % 9 - 4) * 0.1)
        import env
        gz = env.height_at(p0.x, p0.y) + 0.03
        vx, vy = -0.35 - 0.12 * (i % 3), ((i * 37) % 7 - 3) * 0.04
        z = p0.z + 0.2 * rt - 4.9 * rt * rt
        tt = rt
        if z < gz:
            a, b, cc = -4.9, 0.2, p0.z - gz
            tt = (-b - math.sqrt(max(b * b - 4 * a * cc, 0))) / (2 * a)
            z = gz
            c.scale = (1.5, 1.4, 0.42)
        else:
            c.scale = (1, 1, 1)
        # horizontal throw is along the swung front direction
        fwd = (upper_mw.to_quaternion() @ V((-1, 0, 0)))
        side = (upper_mw.to_quaternion() @ V((0, 1, 0)))
        c.location = (p0.x + fwd.x * vx * -tt * 0.3 + side.x * vy * tt, p0.y + fwd.y * vx * -tt * 0.3 + side.y * vy * tt, z)
        c.rotation_euler = (tt * 3 + i, tt * 2, 0)
    # hands + boots
    for sd in 'LR':
        h = hand_at(t, sd)
        if h is None:
            rig.hide_hand(S, sd)
        else:
            ctrl, a, po = h
            rig.place_hand(S, sd, ctrl, a, t, po)
    where = boots_at(t)
    for sd in 'LR':
        rig.boot_on(S, sd, where)
    S.ms = ms
    i, sh = set_camera(S, t, which)
    return st, i, sh


# ================================================================== label anchors (3D -> screen)
ANCHORS = {
    'lock': lambda S: S.cab.lock.matrix_world @ V((0, 0, 0.33)),
    'ljoy': lambda S: S.cab.lj.matrix_world @ V((0, 0, 0.24)),
    'rjoy': lambda S: S.cab.rj.matrix_world @ V((0, 0, 0.24)),
    'travel': lambda S: (S.cab.travel[0].matrix_world @ V((0.205, 0, 0.6)) + S.cab.travel[1].matrix_world @ V((0.205, 0, 0.6))) / 2,
    'pedal': lambda S: (S.cab.travel[0].matrix_world @ V((-0.14, 0, 0.02)) + S.cab.travel[1].matrix_world @ V((-0.14, 0, 0.02))) / 2,
    'footL': lambda S: S.m.cab.matrix_world @ V((-0.92, cab.FOOTREST_Y[0], cab.FLOOR + 0.12)),
    'footR': lambda S: S.m.cab.matrix_world @ V((-0.92, cab.FOOTREST_Y[1], cab.FLOOR + 0.12)),
    'throttle': lambda S: S.cab.throttle.matrix_world @ V((0, 0, 0.03)),
    'start': lambda S: S.cab.start.matrix_world @ V((0, 0, 0.015)),
    'display': lambda S: S.cab.screen.matrix_world @ V((0, 0, 0)),
    'belt': lambda S: S.m.cab.matrix_world @ V((0.02, -1.06, 0.88)),
    'boom': lambda S: S.m.boom.matrix_world @ V((-2.9, 0, 1.5)),
    'arm': lambda S: S.m.arm.matrix_world @ V((-1.4, 0, 0.0)),
    'bucket': lambda S: S.m.bucket.matrix_world @ V((-0.75, 0, 0.3)),
    'armcyl': lambda S: plane_world(S.ms, cyl_mid(S.ms, 'arm')),
    'boomcyl': lambda S: plane_world(S.ms, cyl_mid(S.ms, 'boom'), machine.PLANE_Y - 0.33),
    'bktcyl': lambda S: plane_world(S.ms, cyl_mid(S.ms, 'bkt')),
    'track': lambda S: S.m.root.matrix_world @ V((-0.6, -1.2, 0.55)),
    'sprocket': lambda S: S.m.root.matrix_world @ V((machine.SPROCKET_X, -1.4, machine.WHEEL_Z)),
    'idler': lambda S: S.m.root.matrix_world @ V((machine.IDLER_X, -1.4, machine.WHEEL_Z)),
    'cab': lambda S: S.m.cab.matrix_world @ V((-0.4, -1.3, 1.4)),
}
