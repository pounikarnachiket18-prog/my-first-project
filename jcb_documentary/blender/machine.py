"""Procedural 20-t class yellow JCB-style tracked excavator.

Conventions (world/UPPER local): machine front = -X, up = +Z, operator's left = -Y.
Digging plane coords (u forward, v up) are measured from the boom foot pin.
Every pose is set from python each frame (see anim.py): no keyframes.
"""
import math
from mathutils import Vector
import bpy
from lib import *

# ---------------------------------------------------------------- geometry constants
SLEW_Z = 1.05          # top of slew ring in world (undercarriage local)
FOOT = (-0.78, 0.95)   # boom foot pin in UPPER local (x, z)
PLANE_Y = 0.12         # boom centre plane y
BOOM_TIP = (5.6, 0.2)  # boom tip pin in boom local (u, v) at rest
ARM_LEN = 2.9
BKT_LEN = 1.45
TRACK_Y = 1.195
SPROCKET_X, IDLER_X, WHEEL_Z, WHEEL_R = 1.85, -1.85, 0.42, 0.40
N_SHOES = 52
LOOP_LEN = 2 * (SPROCKET_X - IDLER_X) + 2 * math.pi * WHEEL_R

# linkage points (local u,v of the part)
BOOM_CYL_BASE = (0.42, -0.62)       # in plane coords (UPPER fixed)
BOOM_CYL_ROD = (2.3, 0.4)        # boom local
ARM_CYL_BASE = (2.45, 2.2)         # boom local (top bracket)
ARM_CYL_ROD = (-0.72, -0.32)        # arm local (heel)
BKT_CYL_BASE = (0.45, 0.36)         # arm local
LINK_A = (2.45, 0.22)               # arm local (side link pivot)
LINK_B = (0.28, 0.30)               # bucket local (H-link pin) -- bucket v+ is the link side
L_SIDE, L_H = 0.52, 0.50


def rot2(p, a):
    c, s = math.cos(a), math.sin(a)
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c)


def add2(a, b):
    return (a[0] + b[0], a[1] + b[1])


def plane3(p, y=PLANE_Y):
    """plane (u,v) -> UPPER local xyz."""
    return Vector((FOOT[0] - p[0], y, FOOT[1] + p[1]))


def circle_int(A, ra, B, rb, pick_side):
    dx, dy = B[0] - A[0], B[1] - A[1]
    d = math.hypot(dx, dy)
    d = max(min(d, ra + rb - 1e-4), abs(ra - rb) + 1e-4)
    a = (ra * ra - rb * rb + d * d) / (2 * d)
    h = math.sqrt(max(ra * ra - a * a, 0))
    mx, my = A[0] + a * dx / d, A[1] + a * dy / d
    p1 = (mx + h * dy / d, my - h * dx / d)
    p2 = (mx - h * dy / d, my + h * dx / d)
    return p1 if pick_side(p1, p2) else p2


def kinematics(boom, arm, bkt):
    """Absolute elevation angles (rad) -> dict of plane points."""
    T = rot2(BOOM_TIP, boom)
    K = add2(T, rot2((ARM_LEN, 0), arm))
    tip = add2(K, rot2((BKT_LEN, 0), bkt))
    A = add2(T, rot2(LINK_A, arm))
    B = add2(K, rot2(LINK_B, bkt))
    # side-link/H-link joint P: choose the solution on the outer (v+) side of the arm
    ev = rot2((0, 1), arm)
    P = circle_int(A, L_SIDE, B, L_H,
                   lambda p1, p2: (p1[0] - A[0]) * ev[0] + (p1[1] - A[1]) * ev[1] >
                   (p2[0] - A[0]) * ev[0] + (p2[1] - A[1]) * ev[1])
    return dict(T=T, K=K, tip=tip, A=A, B=B, P=P,
                boom_base=BOOM_CYL_BASE, boom_rod=rot2(BOOM_CYL_ROD, boom),
                arm_base=rot2(ARM_CYL_BASE, boom), arm_rod=add2(T, rot2(ARM_CYL_ROD, arm)),
                bkt_base=add2(T, rot2(BKT_CYL_BASE, arm)))


class Machine:
    pass


def build(mats, font):
    M = Machine()
    M.mats = mats
    yel, blk, steel, chrome, rub, glass = (mats[k] for k in ('yellow', 'black', 'steel', 'chrome', 'rubber', 'glass'))
    under_mud, track_mat = mats['under'], mats['track']

    M.root = empty('MACHINE')
    M.under = empty('UNDER', parent=M.root)
    # ---------------------------------------------------------- undercarriage
    for side in (-1, 1):
        y = side * TRACK_Y
        # track frame (side profile prism, slight taper)
        pts = [(-1.6, 0.22), (1.6, 0.22), (1.75, 0.45), (1.6, 0.68), (-1.6, 0.68), (-1.75, 0.45)]
        prism(f'trackframe{side}', pts, y - 0.24, y + 0.24, 'Y', under_mud, M.under, bevel=0.03)
        # top cover plate sloped (mud shedding)
        prism(f'trackcover{side}', [(-1.5, 0.68), (1.5, 0.68), (1.4, 0.74), (-1.4, 0.74)], y - 0.26, y + 0.26, 'Y',
              under_mud, M.under, bevel=0.01)
        for i in range(7):
            x = -1.45 + i * 2.9 / 6
            cyl(f'roller{side}{i}', 0.105, 0.42, (x, y - 0.21, 0.17), (math.pi / 2 * -1, 0, 0), steel, M.under, n=20,
                bevel=0.01).rotation_euler = (-math.pi / 2, 0, 0)
        for x in (-0.7, 0.7):
            cyl(f'carrier{side}{x}', 0.085, 0.3, (x, y - 0.15, 0.735), (-math.pi / 2, 0, 0), steel, M.under, n=18)
        # idler (front) + sprocket (rear) with travel motor
        cyl(f'idler{side}', 0.33, 0.36, (IDLER_X, y - 0.18, WHEEL_Z), (-math.pi / 2, 0, 0), under_mud, M.under, n=32,
            bevel=0.02)
        sp = cyl(f'sprocket{side}', 0.30, 0.16, (SPROCKET_X, y - 0.08, WHEEL_Z), (-math.pi / 2, 0, 0), under_mud,
                 M.under, n=32, bevel=0.01)
        M.__dict__.setdefault('sprockets', []).append(sp)
        for k in range(12):
            a = 2 * math.pi * k / 12
            box(f'tooth{side}{k}', (0.09, 0.07, 0.16), (0.32 * math.cos(a), 0.32 * math.sin(a), 0.08),
                under_mud, sp, rot=(0, 0, a), bevel=0.01)
        cyl(f'motor{side}', 0.22, 0.3, (SPROCKET_X, y - side * 0.38 - 0.15 + 0.15 * side * 0, WHEEL_Z),
            (-math.pi / 2, 0, 0), blk, M.under, n=28, bevel=0.015).location.y = y - side * 0.08 - (0.3 if side > 0 else 0)
    # carbody + slew ring
    prism('carbody', [(-0.9, 0.48), (0.9, 0.48), (1.1, 0.62), (0.9, 0.98), (-0.9, 0.98), (-1.1, 0.62)],
          -1.0, 1.0, 'Y', under_mud, M.under, bevel=0.03)
    cyl('slewring', 0.95, 0.09, (0, 0, 0.96), mat=blk, parent=M.under, n=48, bevel=0.01)

    # track shoes
    M.shoes = {-1: [], 1: []}
    shoe_pts = [(-0.085, 0.0), (0.085, 0.0), (0.085, 0.03), (0.03, 0.035), (0.02, 0.075), (-0.01, 0.075),
                (-0.02, 0.035), (-0.085, 0.03)]
    proto = prism('shoe_proto', shoe_pts, -0.3, 0.3, 'Y', track_mat, None, bevel=0.006, seg=1)
    proto.hide_render = True
    proto.hide_viewport = True
    for side in (-1, 1):
        for i in range(N_SHOES):
            ob = D.objects.new(f'shoe{side}_{i}', proto.data)
            link(ob, M.under)
            M.shoes[side].append(ob)
        # link chain inner layer (silver pins)
    M.track_offset = {-1: 0.0, 1: 0.0}

    # ---------------------------------------------------------- upper structure
    M.upper = empty('UPPER', (0, 0, SLEW_Z), M.root)
    U = M.upper
    prism('deck', [(-1.0, -0.05), (2.3, -0.05), (2.3, 0.25), (-1.0, 0.25)], -1.33, 1.33, 'Y', blk, U, bevel=0.02)
    # right-front tool box / tank
    prism('rbox', [(-1.32, 0.25), (0.55, 0.25), (0.55, 1.08), (-1.18, 1.08), (-1.32, 0.9)], 0.46, 1.33, 'Y', yel, U,
          bevel=0.035, seg=3)
    for i in range(3):
        box(f'rbox_seam{i}', (0.006, 0.8, 0.7), (-0.8 + i * 0.55, 0.9, 0.62), blk, U, bevel=0.0)
    # engine hood
    hood = prism('hood', [(0.55, 0.25), (2.35, 0.25), (2.35, 1.12), (2.2, 1.26), (0.7, 1.26), (0.55, 1.12)],
                 -1.33, 1.33, 'Y', yel, U, bevel=0.04, seg=3)
    for i in range(9):  # side louvres (left side, visible to camera)
        box(f'louvre{i}', (0.42, 0.02, 0.035), (1.9, -1.34, 0.5 + i * 0.065), blk, U, rot=(0.5, 0, 0), bevel=0.003)
    for i in range(14):  # top grille
        box(f'grille{i}', (0.05, 1.1, 0.012), (0.95 + i * 0.075, 0.2, 1.265), blk, U, bevel=0.002)
    # counterweight: rounded rear (XY profile) extruded in Z
    cw_pts = [(2.15, -1.33)]
    for k in range(13):
        a = -math.pi / 2 + math.pi * k / 12
        cw_pts.append((2.25 + 0.48 * math.cos(a), 1.33 * math.sin(a)))
    cw_pts.append((2.15, 1.33))
    prism('counterweight', cw_pts, -0.28, 1.0, 'Z', yel, U, bevel=0.05, seg=3)
    prism('cw_cap', cw_pts, 1.0, 1.04, 'Z', blk, U, bevel=0.01)
    # brand lettering on counterweight rear & engine side
    t = text('JCB_rear', 'JCB', 0.42, mats['logo'], U, (2.745, 0.0, 0.38), (math.pi / 2, 0, math.pi / 2), font=font,
             extrude=0.008)
    M.jcb_rear = t
    t2 = text('JCB_side', 'JCB', 0.36, mats['logo'], U, (1.05, -1.345, 0.78), (math.pi / 2, 0, 0), font=font,
              extrude=0.006)
    # exhaust + intake + handrails + mirrors
    cyl('exhaust', 0.06, 0.45, (1.9, 0.75, 1.26), mat=blk, parent=U, n=16)
    cyl('intake', 0.09, 0.3, (1.3, 0.85, 1.26), mat=blk, parent=U, n=18)
    cyl('intake_cap', 0.13, 0.08, (1.3, 0.85, 1.56), mat=blk, parent=U, n=18)
    for x in (-1.0, -0.2, 0.5):
        cyl(f'rail_post{x}', 0.02, 0.55, (x, 1.25, 1.08), mat=yel, parent=U, n=10)
    tube_between('rail_top', (-1.0, 1.25, 1.62), (0.5, 1.25, 1.62), 0.022, yel, U)
    # steps
    box('step', (0.4, 0.25, 0.03), (-0.65, -1.42, 0.12), steel, U, bevel=0.005)

    # ---------------------------------------------------------- cab shell
    M.cab = empty('CAB', (0, 0, 0), U)
    build_cab_shell(M, mats)

    # ---------------------------------------------------------- boom / arm / bucket
    build_frontend(M, mats, font)
    return M


def build_cab_shell(M, mats):
    U = M.cab
    blk, glass, yel = mats['black'], mats['glass'], mats['yellow']
    x0, x1 = -1.15, 0.55      # front, rear
    y0, y1 = -1.35, -0.33     # left (door), right
    zb, zr = 0.25, 2.02
    post = 0.055
    # base tub
    prism('cab_base', [(x0 + 0.05, zb), (x1, zb), (x1, 0.32), (x0, 0.32)], y0, y1, 'Y', blk, U, bevel=0.01)
    # corner posts: front posts lean slightly back toward the top
    def P(x, y, za, zb_, xb=None):
        xb = x if xb is None else xb
        return tube_between('post', (x, y, za), (xb, y, zb_), post, blk, U, n=8)
    M.cab_posts = []
    for y in (y0 + 0.03, y1 - 0.03):
        M.cab_posts.append(box(f'postF{y}', (0.07, 0.07, zr - 0.32), (x0 + 0.04, y, (zr + 0.32) / 2), blk, U,
                               rot=(0, -0.05, 0), bevel=0.012))
        M.cab_posts.append(box(f'postR{y}', (0.09, 0.07, zr - 0.32), (x1 - 0.05, y, (zr + 0.32) / 2), blk, U,
                               bevel=0.012))
    box('postMidR', (0.06, 0.06, zr - 0.32), (-0.35, y1 - 0.03, (zr + 0.32) / 2), blk, U, bevel=0.01)
    # roof with rain lip
    prism('roof', [(x0 - 0.04, zr), (x1 + 0.03, zr), (x1 + 0.03, zr + 0.09), (x0 + 0.08, zr + 0.11), (x0 - 0.04, zr + 0.06)],
          y0 - 0.02, y1 + 0.02, 'Y', blk, U, bevel=0.02)
    # front window crossbar / wiper
    box('front_sill', (0.07, y1 - y0, 0.06), (x0 + 0.04, (y0 + y1) / 2, 0.86), blk, U, bevel=0.01)
    box('wiper', (0.012, 0.012, 0.7), (x0 - 0.01, -0.95, 1.25), blk, U, rot=(0.35, 0, 0), bevel=0)
    # glass: front upper/lower, right side, roof window, rear
    def pane(name, size, loc, rot=(0, 0, 0)):
        return box(name, size, loc, glass, U, rot, bevel=0)
    pane('g_front', (0.008, y1 - y0 - 0.1, 1.08), (x0 + 0.02, (y0 + y1) / 2, 1.45), (0, -0.05, 0))
    pane('g_front_low', (0.008, y1 - y0 - 0.1, 0.48), (x0 + 0.02, (y0 + y1) / 2, 0.6))
    pane('g_right', (x1 - x0 - 0.15, 0.008, 1.6), ((x0 + x1) / 2, y1 - 0.02, 1.15))
    pane('g_rear', (0.008, y1 - y0 - 0.12, 0.7), (x1 - 0.03, (y0 + y1) / 2, 1.55))
    pane('g_roof', (0.7, y1 - y0 - 0.2, 0.008), (-0.55, (y0 + y1) / 2, zr + 0.005))
    # rear wall (solid lower part) + left fixed rear panel
    box('rear_wall', (0.05, y1 - y0 - 0.06, 0.88), (x1 - 0.03, (y0 + y1) / 2, 0.76), blk, U, bevel=0.01)
    box('left_rear_panel', (0.4, 0.04, 1.6), (x1 - 0.25, y0 + 0.02, 1.15), blk, U, bevel=0.01)
    pane('g_left_rear', (0.3, 0.008, 0.8), (x1 - 0.25, y0, 1.5))
    # door (hinged at its rear edge x=0.13), frame + glass
    M.door = empty('DOOR', (0.13, y0 + 0.02, 0), U)
    D_ = M.door
    dw = 1.2
    box('door_frame_t', (dw, 0.05, 0.06), (-dw / 2, 0, zr - 0.08), blk, D_, bevel=0.01)
    box('door_frame_b', (dw, 0.05, 0.5), (-dw / 2, 0, 0.6), blk, D_, bevel=0.01)
    box('door_frame_f', (0.06, 0.05, zr - 0.35), (-dw + 0.03, 0, (zr + 0.35) / 2), blk, D_, bevel=0.01)
    box('door_frame_r', (0.06, 0.05, zr - 0.35), (-0.03, 0, (zr + 0.35) / 2), blk, D_, bevel=0.01)
    box('door_frame_m', (dw, 0.04, 0.04), (-dw / 2, 0, 1.25), blk, D_, bevel=0.01)
    box('door_glass', (dw - 0.1, 0.008, zr - 0.98), (-dw / 2, 0, (zr + 0.86) / 2), glass, D_, bevel=0)
    box('door_handle', (0.16, 0.03, 0.03), (-0.12, -0.04, 1.05), mats['steel'], D_, bevel=0.005)
    # handrail outside door (long vertical grab)
    tube_between('grab', (x0 + 0.08, y0 - 0.06, 0.6), (x0 + 0.08, y0 - 0.06, 1.9), 0.018, yel, U)
    # mirrors
    tube_between('mirror_arm', (x0 + 0.05, y0 - 0.02, 1.9), (x0 - 0.1, y0 - 0.25, 1.95), 0.012, blk, U)
    box('mirror', (0.03, 0.18, 0.25), (x0 - 0.12, y0 - 0.28, 1.92), blk, U, bevel=0.01)
    # cab interior is built separately (cab.py)


def build_frontend(M, mats, font):
    U = M.upper
    yel, blk, steel, chrome, rub = (mats[k] for k in ('yellow', 'black', 'steel', 'chrome', 'rubber'))
    W = 0.5
    # boom foot bracket
    prism('boom_foot_bracket', [(-0.55, 0.25), (-1.15, 0.25), (-1.0, 1.05), (-0.55, 1.05)], -0.2, 0.44, 'Y', blk, U,
          bevel=0.02)
    # BOOM: object origin at foot pin, geometry x=-u, z=v
    M.boom = empty('BOOM', plane3((0, 0)), U)
    up = [(-0.25, 0.2), (0.6, 0.72), (1.7, 1.32), (2.8, 1.97), (3.4, 1.92), (4.7, 1.12), (5.7, 0.56), (5.92, 0.3)]
    lo = [(5.88, -0.05), (5.6, -0.24), (4.6, 0.3), (3.3, 1.02), (2.8, 1.05), (1.7, 0.45), (0.6, -0.2), (0.0, -0.3),
          (-0.3, -0.1)]
    pts = [(-u, v) for u, v in up + lo]
    prism('boom_body', pts, -W / 2, W / 2, 'Y', mats['yellow_boom'], M.boom, bevel=0.03, seg=3)
    # side reinforcement plates + pin bosses
    for s in (-1, 1):
        cyl(f'boom_foot_boss{s}', 0.17, 0.05, (0, s * (W / 2), 0), (-s * math.pi / 2, 0, 0), yel, M.boom, n=24)
        cyl(f'boom_tip_boss{s}', 0.14, 0.04, (-BOOM_TIP[0], s * (W / 2 - 0.08), BOOM_TIP[1]), (-s * math.pi / 2, 0, 0),
            yel, M.boom, n=24)
    tube_between('boom_foot_pin', (0, -0.3, 0), (0, 0.3, 0), 0.06, steel, M.boom)
    tube_between('boom_tip_pin', (-BOOM_TIP[0], -0.28, BOOM_TIP[1]), (-BOOM_TIP[0], 0.28, BOOM_TIP[1]), 0.055, steel,
                 M.boom)
    # arm cylinder bracket on top of boom
    ab = ARM_CYL_BASE
    prism('armcyl_bracket', [(-ab[0] + 0.45, 1.55), (-ab[0] - 0.35, 1.9), (-ab[0] - 0.05, ab[1] + 0.12), (-ab[0] + 0.12, ab[1] + 0.08)], -0.12, 0.12, 'Y',
          yel, M.boom, bevel=0.015)
    # boom cyl rod bracket under boom
    br = BOOM_CYL_ROD
    prism('boomcyl_bracket', [(-br[0] - 0.35, 0.82), (-br[0] + 0.35, 0.5), (-br[0] + 0.05, br[1] - 0.1), (-br[0] - 0.12, br[1] - 0.08)], -0.42, 0.42, 'Y',
          yel, M.boom, bevel=0.015)
    # JCB lettering on both boom sides
    for s in (-1, 1):
        text(f'JCB_boom{s}', 'JCB', 0.46, mats['logo'], M.boom, (-1.55, s * (W / 2 + 0.003), 0.8),
             (math.pi / 2, -0.5 * s, 0 if s < 0 else math.pi), font=font, extrude=0.004)
    # hydraulic hoses along boom top (fixed to boom)
    for k, dy in enumerate((-0.08, -0.03, 0.03, 0.08)):
        pts = [(0.25, dy, 0.62), (-0.6, dy, 0.98), (-1.7, dy, 1.5), (-2.75, dy, 2.12), (-3.4, dy, 2.08),
               (-4.6, dy, 1.34), (-5.4, dy, 0.9)]
        curve_tube(f'hose_boom{k}', pts, 0.019, rub, M.boom)
    for k, dy in enumerate((-0.04, 0.04)):
        for x in (-1.0, -2.2, -4.0):
            pass
    # clamps
    for x, z in ((-1.0, 1.16), (-2.2, 1.82), (-4.0, 1.7)):
        box(f'hose_clamp{x}', (0.05, 0.26, 0.05), (x, 0, z + 0.06), blk, M.boom, rot=(0, 0.5, 0), bevel=0.005)

    # ARM (stick): origin at boom tip pin, geometry x=-u, z=v
    M.arm = empty('ARM', (0, 0, 0), U)
    aw = 0.36
    apts = [(-0.85, 0.05), (-0.8, -0.32), (-0.5, -0.45), (0.3, -0.3), (2.5, -0.17), (3.0, -0.1), (3.05, 0.08),
            (2.85, 0.2), (0.6, 0.32), (0.0, 0.42), (-0.55, 0.42)]
    prism('arm_body', [(-u, v) for u, v in apts], -aw / 2, aw / 2, 'Y', mats['yellow_arm'], M.arm, bevel=0.025, seg=3)
    tube_between('arm_heel_pin', (-ARM_CYL_ROD[0], -0.26, ARM_CYL_ROD[1]), (-ARM_CYL_ROD[0], 0.26, ARM_CYL_ROD[1]),
                 0.05, steel, M.arm)
    tube_between('arm_tip_pin', (-ARM_LEN, -0.26, 0), (-ARM_LEN, 0.26, 0), 0.05, steel, M.arm)
    tube_between('link_a_pin', (-LINK_A[0], -0.3, LINK_A[1]), (-LINK_A[0], 0.3, LINK_A[1]), 0.045, steel, M.arm)
    prism('bktcyl_bracket', [(-BKT_CYL_BASE[0] - 0.2, 0.3), (-BKT_CYL_BASE[0] + 0.25, 0.3),
                             (-BKT_CYL_BASE[0], BKT_CYL_BASE[1] + 0.1)], -0.1, 0.1, 'Y', yel, M.arm, bevel=0.01)
    for s in (-1, 1):
        text(f'JCB_arm{s}', 'JCB', 0.22, mats['logo'], M.arm, (-1.2, s * (aw / 2 + 0.003), 0.08),
             (math.pi / 2, 0, 0 if s < 0 else math.pi), font=font, extrude=0.003)
    for k, dy in enumerate((-0.05, 0.05)):
        curve_tube(f'hose_arm{k}', [(0.2, dy, 0.48), (-0.4, dy, 0.46), (-1.5, dy, 0.38), (-2.3, dy, 0.3)], 0.017, rub,
                   M.arm)

    # BUCKET: origin at arm tip pin; geometry x=-u, z=v; shell bulges to v-, opening faces v+... link on v+
    M.bucket = empty('BUCKET', (0, 0, 0), U)
    bw = 1.05
    shell = [(0.1, 0.0), (0.02, 0.3), (0.16, 0.6), (0.45, 0.78), (0.85, 0.74), (1.2, 0.5), (1.42, 0.16),
             (1.5, -0.04)]
    # side plates
    side_pts = [(-u, v) for u, v in shell] + [(-1.2, -0.08), (-0.5, -0.2), (-0.12, -0.22)]
    for s in (-1, 1):
        prism(f'bkt_side{s}', side_pts, s * bw / 2 - 0.02, s * bw / 2 + 0.02, 'Y', mats['bucket'], M.bucket,
              bevel=0.008)
    # curved shell plate
    verts, faces = [], []
    n = len(shell)
    for i, (u, v) in enumerate(shell):
        for y in (-bw / 2, bw / 2):
            verts.append((-u, y, v))
    for i in range(n - 1):
        faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    sh = mesh_ob('bkt_shell', verts, faces, mats['bucket'], M.bucket, smooth_angle=60)
    so = sh.modifiers.new('solid', 'SOLIDIFY'); so.thickness = 0.025
    rim = [(-u, v) for u, v in shell]
    for s_ in (-1, 1):
        curve_tube(f'bkt_rim{s_}', [(x, s_ * (bw / 2 + 0.02), z) for x, z in rim], 0.022, steel, M.bucket)
        prism(f'bkt_cutter{s_}', [(-1.5, -0.04), (-1.2, -0.08), (-0.9, 0.2), (-1.35, 0.25)], s_ * bw / 2 - 0.03,
              s_ * bw / 2 + 0.03, 'Y', steel, M.bucket, bevel=0.006)
    box('bkt_topband', (0.9, bw + 0.06, 0.06), (-0.62, 0, -0.15), mats['bucket'], M.bucket, rot=(0, 0.14, 0), bevel=0.01)
    # wear strips + cutting edge
    box('bkt_edge', (0.12, bw + 0.04, 0.04), (-1.42, 0, 0.0), steel, M.bucket, rot=(0, -0.25, 0), bevel=0.005)
    for k in range(5):
        y = -bw / 2 + 0.1 + k * (bw - 0.2) / 4
        tooth = prism(f'bkt_tooth{k}', [(-1.38, -0.06), (-1.38, 0.08), (-1.62, 0.04), (-1.78, -0.01), (-1.62, -0.05)],
                      y - 0.06, y + 0.06, 'Y', steel, M.bucket, bevel=0.01)
    # top brackets (ears) for pins
    for s in (-1, 1):
        prism(f'bkt_ear{s}', [(0.12, 0.0), (-0.5, 0.12), (-0.42, 0.38), (0.05, 0.22)], s * 0.2 - 0.03, s * 0.2 + 0.03,
              'Y', mats['bucket'], M.bucket, bevel=0.01)
    tube_between('bkt_link_pin', (-LINK_B[0], -0.27, LINK_B[1]), (-LINK_B[0], 0.27, LINK_B[1]), 0.045, steel, M.bucket)
    # mud load inside bucket (separate so it can empty on dump)
    M.bucket_mud = sphere('bucket_mud', 0.5, (-0.72, 0, 0.32), mats['mud_clump'], M.bucket, n=20, m=12,
                          scale=(1.25, 0.95, 0.7))
    dm = M.bucket_mud.modifiers.new('disp', 'DISPLACE')
    tex = D.textures.new('mudlumps', 'CLOUDS'); tex.noise_scale = 0.18
    dm.texture = tex; dm.strength = 0.12
    # cylinders: barrel + rod objects, oriented each frame
    M.cyls = {}

    def mk_cyl(name, rb, rr, parent):
        bar = cyl(name + '_barrel', rb, 1.0, mat=yel, parent=parent, n=24, bevel=0.0)
        endcap = cyl(name + '_gland', rb * 1.12, 0.1, (0, 0, 1.0), mat=blk, parent=bar, n=24)
        eye = cyl(name + '_eye', rb * 0.8, 0.12, (0, -0.06, -0.06), (math.pi / 2, 0, 0), steel, bar, n=16)
        rod = cyl(name + '_rod', rr, 1.0, mat=chrome, parent=parent, n=20)
        reye = cyl(name + '_reye', rr * 1.5, 0.1, (0, -0.05, 0), (math.pi / 2, 0, 0), steel, rod, n=16)
        # hose on barrel
        M.cyls[name] = (bar, rod, endcap)

    mk_cyl('boomcylL', 0.11, 0.065, U)
    mk_cyl('boomcylR', 0.11, 0.065, U)
    mk_cyl('armcyl', 0.105, 0.065, U)
    mk_cyl('bktcyl', 0.09, 0.055, U)
    # bucket linkage
    M.side_links = [box(f'sidelink{s}', (0.1, 0.035, 1.0), (0, 0, 0), steel if False else blk, U, bevel=0.01)
                    for s in (-1, 1)]
    M.h_link = box('hlink', (0.12, 0.42, 1.0), (0, 0, 0), yel, U, bevel=0.02)


def place_cyl(M, name, p0, p1, y, barrel_len=None):
    """Orient a hydraulic cylinder between plane points p0 (barrel end) and p1 (rod end)."""
    bar, rod, cap = M.cyls[name]
    a = plane3(p0, y)
    b = plane3(p1, y)
    d = b - a
    L = d.length
    q = d.to_track_quat('Z', 'Y').to_euler()
    bl = barrel_len or 0.58 * L
    bar.location = a
    bar.rotation_euler = q
    bar.scale = (1, 1, bl)
    # keep gland/eye unscaled
    cap.scale = (1, 1, 1 / bl)
    for ch in bar.children:
        if ch is not cap:
            ch.scale = (1, 1, 1 / bl)
    cap.location = (0, 0, 1.0)
    rod.location = b
    rod.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler()
    rod.scale = (1, 1, L - 0.05)
    for ch in rod.children:
        ch.scale = (1, 1, 1 / (L - 0.05))
    return L


def place_bar(ob, p0, p1, y):
    a, b = plane3(p0, y), plane3(p1, y)
    d = b - a
    ob.location = (a + b) / 2
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    ob.scale = (1, 1, d.length + 0.12)


def pose_front(M, boom, arm, bkt):
    k = kinematics(boom, arm, bkt)
    M.boom.rotation_euler = (0, boom, 0)
    M.arm.location = plane3(k['T'], 0.12)
    M.arm.rotation_euler = (0, arm, 0)
    M.bucket.location = plane3(k['K'], 0.12)
    M.bucket.rotation_euler = (0, bkt, 0)
    place_cyl(M, 'boomcylL', k['boom_base'], k['boom_rod'], PLANE_Y - 0.33, 1.25)
    place_cyl(M, 'boomcylR', k['boom_base'], k['boom_rod'], PLANE_Y + 0.33, 1.25)
    place_cyl(M, 'armcyl', k['arm_base'], k['arm_rod'], PLANE_Y, 1.35)
    place_cyl(M, 'bktcyl', k['bkt_base'], k['P'], PLANE_Y, 0.95)
    for s, ob in zip((-1, 1), M.side_links):
        place_bar(ob, k['A'], k['P'], PLANE_Y + s * 0.2)
    place_bar(M.h_link, k['P'], k['B'], PLANE_Y)
    return k


def shoe_pose(s):
    """Position (x,z) and pitch angle along track loop for arc-length s."""
    s = s % LOOP_LEN
    straight = SPROCKET_X - IDLER_X
    R = WHEEL_R
    if s < straight:  # bottom run, front->rear
        return IDLER_X + s, WHEEL_Z - R, math.pi
    s -= straight
    if s < math.pi * R:  # around sprocket (rear), going up
        a = -math.pi / 2 + s / R
        return SPROCKET_X + R * math.cos(a), WHEEL_Z + R * math.sin(a), math.pi / 2 - a
    s -= math.pi * R
    if s < straight:  # top run rear->front
        return SPROCKET_X - s, WHEEL_Z + R, 0.0
    s -= straight
    a = math.pi / 2 + s / R
    return IDLER_X + R * math.cos(a), WHEEL_Z + R * math.sin(a), math.pi / 2 - a


def pose_tracks(M, offL, offR):
    for side, off in ((-1, offL), (1, offR)):
        for i, ob in enumerate(M.shoes[side]):
            x, z, ang = shoe_pose(i * LOOP_LEN / N_SHOES + off)
            ob.location = (x, side * TRACK_Y, z - 0.04 * (z - WHEEL_Z) / WHEEL_R)
            ob.rotation_euler = (0, ang, 0)
    for sp, off in zip(M.sprockets, (offL, offR)):
        sp.rotation_euler = (-math.pi / 2, off / WHEEL_R, 0)
