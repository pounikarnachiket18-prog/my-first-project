"""MAHA3ASTRA — the 44 shots, frame-locked to the reference cuts (global frames, 30 fps).

Each shot function builds the full scene for its frame window and returns (f0, f1).
Frames are absolute so the audio envelope lines up with the original narration.
"""
import json
import math
import os
import random

import bpy

from lib import cast, chars
from lib import core as C
from lib import look, props
from lib import vehicles as VH
from lib import world as Wd
from lib import ghat
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ENV = json.load(open(os.path.join(HERE, "..", "production", "env.json")))
ENV += [0.0] * 200

CUT_T = [0, 3.9, 6.2, 8.2333, 13.1, 16.8, 20.3667, 23.0, 25.6667, 28.4, 31.3, 34.1, 35.6, 38.1667, 40.3, 42.0, 43.9,
         47.4, 51.3, 54.7333, 58.7, 62.0, 65.2, 68.5333, 70.3, 72.4, 73.5, 75.2, 78.7333, 80.9, 86.1, 91.2, 95.0667,
         99.7, 104.9333, 107.0, 109.0, 110.5, 112.4, 115.6, 119.2, 124.5, 127.2333, 130.6, 133.9]
CUTS = [int(round(t * 30)) for t in CUT_T]
CUTS[-1] = 4017


def rng(n):
    return CUTS[n - 1], CUTS[n] - 1


def face_to(src, dst):
    return math.degrees(math.atan2(dst[0] - src[0], -(dst[1] - src[1])))


def base(night=True, state="full", trucks=50, lights=True, ghat_on=False, crowd=True, skip=(), f=(0, 1),
         truck_lights=False, lamps=True, samples=3):
    C.reset()
    VH.clear_instances()
    look.render_settings(samples=samples)
    objs = Wd.build(state, trucks=trucks, lights_on=lights, night=night, extra_skip=skip, f0=f[0], f1=f[1],
                    ghat_active=ghat_on, crowd=crowd, truck_lights=truck_lights, highway_lamps=lamps)
    look.compositor(haze="44547e" if night else "d9c8bc", haze_amt=0.62 if night else 0.5, haze_start=220.0,
                    haze_depth=2300.0)
    return objs


def char_lights(cam, target, key=260, rim=180, color="fff1df", side=1.0, size=2.5):
    cx, cy, cz = cam
    tx, ty, tz = target
    dx, dy = tx - cx, ty - cy
    L = math.hypot(dx, dy) or 1
    px, py = -dy / L, dx / L  # perpendicular
    kpos = (cx + px * 1.6 * side + dx / L * 0.3, cy + py * 1.6 * side + dy / L * 0.3, tz + 1.4)
    look.area("Key", kpos, target, key, size=size, color=color)
    rpos = (tx + dx / L * 2.2 - px * 1.2 * side, ty + dy / L * 2.2 - py * 1.2 * side, tz + 1.8)
    look.area("Rim", rpos, target, rim, size=1.5, color="b8c8ff")


def headlights(V, energy=1800):
    for side in (1, -1):
        li = look.spot(V.root.name + f"_hl{side}", (0, 0, 0), (0, 1, 0), energy, "fff1c8", size_deg=55, blend=0.6,
                       shadow=False)
        li.parent = V.root
        li.location = (side * 0.8, getattr(V, "L", 4.6) / 2 + 0.3, 1.0)
        li.rotation_euler = (math.radians(85), 0, 0)  # spot -Z -> forward (+Y), slightly down


def wave(rig, f0, f1, arm="R", period=14, high=True):
    sg = 1 if arm == "L" else -1
    k = 0
    for f in range(f0, f1 + 1, period // 2):
        a = 135 if high else 95
        rig.set(f, **{"sh" + arm: (-25, -sg * a, 0), "el" + arm: (0, -sg * (20 if k % 2 else 60), 0),
                      "wr" + arm: (0, 0, sg * (15 if k % 2 else -15))})
        k += 1


def blink_idle(rig, f0, f1, seed=0):
    chars.idle(rig, f0, f1, seed=seed)


def open_hands(rig, f):
    rig.set(f, shL=(-30, -25, 0), elL=(-60, 0, -20), wrL=(0, -40, 0), shR=(-30, 25, 0), elR=(-60, 0, 20),
            wrR=(0, 40, 0))


def _tree(ob):
    yield ob
    for c in ob.children:
        yield from _tree(c)


def vis_key(ob, frame, visible):
    """key render visibility on an object and its whole hierarchy (constant interpolation)."""
    for o in _tree(ob):
        o.hide_render = not visible
        o.hide_viewport = False
        o.keyframe_insert("hide_render", frame=frame)
        for fc in C._fcurves(o.animation_data.action):
            if fc.data_path == "hide_render":
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def show_until(ob, f_end, f0):
    vis_key(ob, f0 - 1, True)
    vis_key(ob, f_end, False)


def show_from(ob, f_start, f0):
    vis_key(ob, f0 - 1, False)
    vis_key(ob, f_start, True)


def cam_static(pos, tgt, lens, f0, f1, push=None):
    cam = C.camera("Cam", lens)
    if push:
        p2, t2, l2 = push
        C.cam_path(cam, f0, f1, [(0, pos, tgt, lens), (1, p2, t2, l2)])
    else:
        C.cam_key(cam, f0, pos, tgt, lens)
    return cam


# yard character marks
N_MARK = (48.25, 37.0)      # Neeraj in front of a parked truck (row A, slot 11)
R_MARK = (46.5, 52.3)       # Rathod between the rows, facing +X
TRUCK_K = 10                # row-A slot of the truck whose tarp is pulled (x = 44.5)


# ============================================================== SHOTS ======
def S01():
    f0, f1 = rng(1)
    base(ghat_on=True, f=(f0, f1))
    # five trucks driving east in the left (north) lane, headlights on
    starts = [(-92, 3), (-77, 1), (-62, 0), (-108, 5), (-124, 2)]
    for i, (x, fl) in enumerate(starts):
        V = VH.fleet_truck(fl, f"drv{i}", lights_on=True)
        speed = 16.5 + (i % 3) * 0.8
        VH.drive(V, f0, f1, [(x, 2.3), (x + speed * (f1 - f0) / 30.0, 2.3)])
        headlights(V)
    # foreground bush at the start of the move
    C.sphere("fgbush", 1.6, (-71, -10.5, 0.7), C.mat("bush", "2c4a26", rough=0.9), scale=(1.4, 1.0, 0.9))
    cam = C.camera("Cam", 24)
    C.cam_path(cam, f0, f1, [(0, (-78, -13.5, 6.8), (-52, 18, 1.5), 24), (1, (-10, -13.5, 6.8), (8, 20, 2.0), 24)])
    return f0, f1


def S02():
    f0, f1 = rng(2)
    base(f=(f0, f1))
    n = cast.make("neeraj", loc=(58.6, 25.2, 0), face=face_to((58.6, 25.2), (55, 12)) + 25)
    wave(n, f0, f1, "R", period=14, high=False)
    chars.idle(n, f0, f1, seed=1)
    V = VH.fleet_truck(1, "orange_in", lights_on=True)   # orange-cab box truck turning in
    VH.drive(V, f0 - 30, f1, [(30, 2.3), (46, 2.6), (52.5, 7), (55, 13), (56.5, 22), (59, 31)], ease_out=False)
    headlights(V)
    V2 = VH.fleet_truck(0, "blue_in", lights_on=True)
    VH.drive(V2, f0 - 30, f1, [(5, 2.3), (34, 2.3), (44, 2.6)], ease_out=True)
    headlights(V2)
    cam_static((62.5, 31.5, 1.5), (52, 12, 2.6), 24, f0, f1)
    char_lights((62.5, 31.5, 1.5), (58.6, 25.2, 1.3), key=150, rim=120)
    return f0, f1


def S03():
    f0, f1 = rng(3)
    base(night=False, lights=False, trucks=12, ghat_on=False, f=(f0, f1), lamps=False)
    for i, (fl, delay) in enumerate(((2, 0), (5, 22), (8, 44))):
        V = VH.fleet_truck(fl, f"leave{i}")
        pts = [(55, 33), (55, 15), (57.5, 6), (64, 2.4), (130, 2.4)]
        VH.drive(V, f0 - 40 + delay, f1 + 60 + delay, pts, ease_in=True)
    V = VH.fleet_truck(3, "leave_far")
    VH.drive(V, f0 - 60, f1, [(70, 2.4), (115, 2.4)])
    # morning traffic of the countryside: a tractor hauling cane, a bullock cart on the shoulder
    from lib import landscape as LS
    tr = LS.tractor("tractor_road", (0, 0, 0), heading=180)   # on the farm road, heading south
    C.key_loc(tr, f0, (90, 196, 0))
    C.key_loc(tr, f1, (90, 196 - 5.0 * (f1 - f0) / 30, 0))
    cart = LS.bullock_cart("cart_road", (0, 0, 0), heading=-90)  # along the field bund, heading east
    C.key_loc(cart, f0, (20, 206, 0))
    C.key_loc(cart, f1, (20 + 1.3 * (f1 - f0) / 30, 206, 0))
    for ob in (tr, cart):
        C.linear_keys(ob)
    cam = C.camera("Cam", 26)
    C.cam_path(cam, f0, f1, [(0, (22, -22, 30), (55, 62, 0), 26), (1, (27, -22, 29), (58, 62, 0), 26)])
    return f0, f1


def S04():
    f0, f1 = rng(4)
    base(f=(f0, f1))
    v1 = cast.make("villager1", loc=(32.9, 5.9, 0), face=-35)
    el = cast.make("elder", loc=(35.0, 6.3, 0), face=0)
    v2 = cast.make("villager2", loc=(37.1, 5.9, 0), face=35)
    mid = (f0 + f1) // 2
    chars.talk(el, f0, mid, ENV, gain=1.1, gest=0.6, seed=4, arms=("R",))
    chars.talk(v1, mid, f1, ENV, gain=1.1, gest=0.0, seed=5)
    # villager 1 points towards the yard while whispering
    v1.set(mid + 5, shR=(-75, 35, 0), elR=(-10, 0, 0))
    v1.set(f1, shR=(-70, 40, 0), elR=(-10, 0, 0))
    v1.set(f0, shL=(-40, -15, 20), elL=(-100, 0, 0))   # hand near the mouth (whisper)
    v1.set(mid, shL=(-40, -15, 20), elL=(-100, 0, 0))
    v2.set(f0, shR=(-55, 25, 0), elR=(-130, 0, 30), shL=(-30, -10, 0), elL=(-80, 0, -30))  # hand on chin
    v2.brow(f0, "worried")
    for r, sd in ((v1, 11), (el, 12), (v2, 13)):
        chars.idle(r, f0, f1, seed=sd)
    cam_static((35, 0.6, 1.55), (35, 7, 2.1), 28, f0, f1)
    char_lights((35, 0.6, 1.55), (35, 6, 1.4), key=300, rim=200)
    return f0, f1


def S05():
    f0, f1 = rng(5)
    base(f=(f0, f1))
    n = cast.make("neeraj", loc=(54.0, 33.2, 0), face=-20)
    for f in range(f0, f1, 40):  # directing: waves trucks into line
        wave(n, f, min(f1, f + 26), "R", period=12, high=False)
        n.set(min(f1, f + 34), shR=(-60, 55, 0), elR=(-20, 0, 0))
    chars.idle(n, f0, f1, seed=2)
    V = VH.fleet_truck(2, "cross_fg", lights_on=True)
    # as in the reference: enters close on the left, swings behind Neeraj and heads off into the yard
    VH.drive(V, f0 + 70, f1 + 8, [(39.5, 29.0), (47.5, 34.8), (54, 36.2), (68, 37.6)])
    headlights(V)
    cam_static((51.2, 26.8, 1.4), (54.5, 38, 1.9), 28, f0, f1)
    char_lights((51.2, 26.8, 1.4), (54, 33.2, 1.3), key=260, rim=200)
    return f0, f1


def _cash_exchange(f0, f1, handshake=False):
    d = cast.make("driver", loc=(53.55, 33.45, 0), face=78)
    n = cast.make("neeraj", loc=(55.25, 33.35, 0), face=-78)
    chars.idle(d, f0, f1, seed=3)
    chars.idle(n, f0, f1, seed=4)
    if not handshake:
        notes = props.cash("cash_d")
        chars.attach(d, notes, "wrR", loc=(0, -0.03, -0.1), rot=(0, math.radians(90), 0))
        notes2 = props.cash("cash_n")
        chars.attach(n, notes2, "wrL", loc=(0, -0.03, -0.1), rot=(0, math.radians(90), 0))
        give = f0 + 30
        take = f0 + 52
        d.set(f0, shR=(0, 5, 0), elR=(-25, 0, 0))
        d.set(give, shR=(-60, -15, 10), elR=(-25, 0, 0))
        d.set(take + 12, shR=(-60, -15, 10), elR=(-25, 0, 0))
        d.set(take + 30, shR=(0, 5, 0), elR=(-10, 0, 0))
        n.set(give, shL=(0, -5, 0), elL=(-10, 0, 0))
        n.set(take, shL=(-62, 15, -10), elL=(-25, 0, 0))
        n.set(take + 22, shL=(-40, 0, 0), elL=(-90, 0, 0))   # counts the notes
        n.set(f1, shL=(-35, 0, 0), elL=(-95, 0, 0))
        show_until(notes, take + 1, f0)
        show_from(notes2, take + 1, f0)
        chars.talk(d, f0 + 5, take, ENV, gain=0.6, seed=8)
    else:
        meet = f0 + 28
        d.set(f0, shR=(0, 5, 0), elR=(-15, 0, 0))
        n.set(f0, shR=(0, 5, 0), elR=(-15, 0, 0))
        for k in range(0, f1 - meet, 10):
            bob = 6 if (k // 10) % 2 else -6
            d.set(meet + k, shR=(-55 + bob, -25, 0), elR=(-20, 0, 0))
            n.set(meet + k, shR=(-55 - bob, -25, 0), elR=(-20, 0, 0))
        chars.talk(n, meet + 10, f1 - 20, ENV, gain=0.5, seed=9)
        d.brow(meet, "up")
    return d, n


def S06():
    f0, f1 = rng(6)
    base(f=(f0, f1))
    _cash_exchange(f0, f1)
    cam_static((54.4, 30.3, 1.55), (54.4, 33.5, 1.3), 38, f0, f1)
    char_lights((54.4, 30.3, 1.55), (54.4, 33.4, 1.35), key=240, rim=200)
    return f0, f1


def _police_outside(f0, f1):
    r = cast.make("rathod", loc=(-2.7, 42.4, 0), face=-90)
    c1 = cast.make("const1", loc=(-2.4, 40.6, 0), face=-80)
    c2 = cast.make("const2", loc=(-2.4, 44.3, 0), face=-100)
    chars.idle(r, f0, f1, seed=1)
    chars.idle(c1, f0, f1, seed=2, skip=("neck",))
    chars.idle(c2, f0, f1, seed=3)
    return r, c1, c2


def S07():
    f0, f1 = rng(7)
    base(f=(f0, f1))
    r, c1, c2 = _police_outside(f0, f1)
    r.brow(f0, "angry")
    c1.set(f0 + 20, shR=(-80, 30, 0), elR=(-10, 0, 0), neck=(0, 0, 30))   # points back towards the yard
    c1.set(f1, shR=(-80, 30, 0), elR=(-10, 0, 0), neck=(0, 0, 35))
    c2.set(f0, shL=(-30, -10, 0), elL=(-90, 0, -20), shR=(-30, 10, 0), elR=(-90, 0, 20))  # hands on belt
    for f in range(f0, f1, 30):
        r.set(f, head=(0, 0, 18 if (f // 30) % 2 else -10))
    cam_static((-8.0, 42.0, 1.6), (-2, 42.4, 1.35), 30, f0, f1)
    char_lights((-8.0, 42.0, 1.6), (-2.6, 42.4, 1.4), key=380, rim=320)
    return f0, f1


def S08():
    f0, f1 = rng(8)
    base(f=(f0, f1))
    r, c1, c2 = _police_outside(f0, f1)
    r.brow(f0, "angry")
    r.set(f0, shR=(-55, 25, 0), elR=(-130, 0, 30), shL=(-30, -10, 0), elL=(-80, 0, -30))
    for k, f in enumerate(range(f0, f1, 18)):   # tapping the chin, thinking
        r.set(f, wrR=(10 if k % 2 else -5, 0, 0), head=(4, 0, 6 if k % 2 else -4))
    r.eyes_size(f0, 0.85)
    cam_static((-4.75, 42.25, 1.86), (-2.7, 42.4, 1.74), 45, f0, f1, push=((-4.45, 42.27, 1.86), (-2.7, 42.4, 1.76), 47))
    char_lights((-4.75, 42.25, 1.86), (-2.7, 42.4, 1.7), key=200, rim=220)
    return f0, f1


def S09():
    f0, f1 = rng(9)
    base(ghat_on=True, crowd=False, f=(f0, f1))
    for i in range(3):
        V = VH.police_suv(f"suv{i}", lights_on=True)
        x = -58 - i * 13
        VH.drive(V, f0, f1, [(x, 2.3), (x + 85, 2.3)])
        VH.flash_beacons(V, f0, f1, period=10, phase=i)
        headlights(V, 1400)
    cam = C.camera("Cam", 26)
    C.cam_path(cam, f0, f1, [(0, (12, -42, 44), (42, 62, 0), 26), (1, (14, -38, 41), (44, 62, 0), 27)])
    return f0, f1


def _suv_at_yard(f0, f1, loc=(55, 22), heading=0):
    V = VH.police_suv("suv_yard", loc=(loc[0], loc[1], 0), heading=heading, lights_on=True)
    VH.flash_beacons(V, f0, f1, period=10)
    headlights(V, 2500)
    for k, c in enumerate(("ff2020", "2040ff")):  # beacon spill on the ground
        li = look.point(f"beacon_spill{k}", (loc[0] + (0.6 if k == 0 else -0.6), loc[1] - 0.2, 2.6), 0, c,
                        radius=0.2)
        for f in range(f0, f1 + 1, 5):
            on = ((f - f0) // 5 + k) % 2 == 0
            li.data.energy = 900 if on else 20
            li.data.keyframe_insert("energy", frame=f)
    return V


def S10():
    f0, f1 = rng(10)
    base(f=(f0, f1))
    _suv_at_yard(f0, f1)
    torch_pose = {"shR": (-70, 15, 0), "elR": (-15, 0, 0)}
    r = cast.make("rathod")
    chars.walk(r, f0, f1, [(53.2, 25.0), (52.6, 31.5)], stride=0.62, hold=torch_pose)
    c1 = cast.make("const1")
    chars.walk(c1, f0 + 8, f1, [(57.2, 24.6), (59.5, 30.5)], stride=0.62, hold=torch_pose)
    c2 = cast.make("const2")
    chars.walk(c2, f0 + 14, f1, [(51.0, 24.0), (47.8, 29.6)], stride=0.62, hold=torch_pose)
    for rig in (r, c1, c2):
        t, li = props.torch(f"torch_{rig.name}", energy=260)
        chars.attach(rig, t, "wrR", loc=(0, -0.02, -0.09), rot=(math.radians(90), 0, 0))
    r.brow(f0, "angry")
    cam_static((60.5, 37.5, 1.3), (54, 22, 1.7), 26, f0, f1)
    char_lights((60.5, 37.5, 1.3), (53, 30, 1.3), key=160, rim=120)
    return f0, f1


def S11():
    f0, f1 = rng(11)
    base(f=(f0, f1))
    r = cast.make("rathod", loc=(52.0, 34.4, 0), face=0)
    c1 = cast.make("const1", loc=(53.6, 35.8, 0), face=-15)
    t, li = props.torch("torch_r", energy=380)
    chars.attach(r, t, "wrR", loc=(0, -0.02, -0.09), rot=(math.radians(90), 0, 0))
    for f in range(f0, f1 + 1, 8):
        r.set(f, shR=(-78 + 4 * math.sin(f * 0.3), 8 + 4 * math.cos(f * 0.25), 0), elR=(-12, 0, 0))
    r.brow(f0, "angry")
    chars.talk(r, f0 + 3, f1, ENV, gain=1.2, seed=12, nod=1.3)
    r.set(f0, shL=(-35, -20, 0), elL=(-70, 0, -10))
    chars.idle(c1, f0, f1, seed=6)
    chars.idle(r, f0, f1, seed=7)
    cam_static((52.0, 30.5, 1.62), (52.0, 34.4, 1.55), 34, f0, f1, push=((52.0, 31.0, 1.64), (52.0, 34.4, 1.57), 36))
    char_lights((52.0, 30.5, 1.62), (52.0, 34.4, 1.5), key=260, rim=260)
    return f0, f1


def _neeraj_mark(f0, f1, seed=5):
    n = cast.make("neeraj", loc=(N_MARK[0], N_MARK[1], 0), face=0)
    chars.idle(n, f0, f1, seed=seed)
    return n


def S12():
    f0, f1 = rng(12)
    base(f=(f0, f1))
    n = _neeraj_mark(f0, f1)
    n.set(f0, shL=(-20, -10, 0), elL=(-60, 0, -30), shR=(-20, 10, 0), elR=(-60, 0, 30))  # hands loosely at waist
    n.mouth_open(f0, 0.15)  # relaxed smile
    n.brow(f0, "up")
    for k in range(0, f1 - f0, 12):
        n.set(f0 + k, head=(-3 if k % 24 else 2, 0, 4))
    cam_static((N_MARK[0], 34.9, 1.72), (N_MARK[0], N_MARK[1], 1.62), 40, f0, f1)
    char_lights((N_MARK[0], 34.9, 1.72), (N_MARK[0], N_MARK[1], 1.6), key=180, rim=200)
    return f0, f1


def _real_truck_at_slot(k, fleet_i, name, tarp=True):
    x, y, hd = Wd.SLOTS[k]
    return VH.fleet_truck(fleet_i, name, loc=(x, y, 0), heading=hd, tarp=tarp)


def S13():
    f0, f1 = rng(13)
    base(f=(f0, f1), skip=(TRUCK_K,))
    V = _real_truck_at_slot(TRUCK_K, 0, "tarp_truck", tarp=True)
    tarp = V.tarp
    # ropes go with the tarp
    ropes = [o for o in V.root.children if "_rope" in o.name]
    pull0, pull1 = f0 + 14, f0 + 52
    for ob in [tarp] + ropes:
        loc0 = tuple(ob.location)
        sc0 = tuple(ob.scale)
        C.key_loc(ob, pull0, loc0)
        C.key_scale(ob, pull0, sc0)
        # local +X of a heading-180 truck is world -X: the side Neeraj stands on
        C.key_loc(ob, pull0 + 22, (loc0[0] + 1.9, loc0[1], loc0[2] - 0.9))
        C.key_scale(ob, pull0 + 22, (sc0[0] * 0.8, sc0[1] * 0.8, sc0[2]))
        C.key_loc(ob, pull1, (loc0[0] + 2.5, loc0[1], 0.15))
        C.key_scale(ob, pull1, (sc0[0] * 0.25, sc0[1] * 0.25, sc0[2]))
    n = cast.make("neeraj", loc=(42.55, 49.4, 0), face=150)
    n.set(f0, shL=(-150, 0, 0), elL=(-10, 0, 0), shR=(-150, 0, 0), elR=(-10, 0, 0))
    n.set(pull0, shL=(-160, 0, 0), elL=(-5, 0, 0), shR=(-160, 0, 0), elR=(-5, 0, 0), spine=(0, 0, 0))
    n.set(pull1, shL=(-60, -20, 0), elL=(-30, 0, 0), shR=(-60, 20, 0), elR=(-30, 0, 0), spine=(-8, 0, 0))
    n.set(f1, shL=(-10, -10, 0), elL=(-20, 0, 0), shR=(-10, 10, 0), elR=(-20, 0, 0), spine=(0, 0, 0))
    c = cast.make("const1", loc=(46.4, 50.6, 0), face=145)
    chars.idle(n, f0, f1, seed=9, skip=("spine",))
    t, li = props.torch("torch_c", energy=260)
    chars.attach(c, t, "wrR", loc=(0, -0.02, -0.09), rot=(math.radians(90), 0, 0))
    c.set(f0, shR=(-95, -10, 0), elR=(-10, 0, 0))
    chars.idle(c, f0, f1, seed=8)
    cam_static((48.6, 56.0, 1.9), (44.0, 47.0, 1.5), 28, f0, f1)
    char_lights((48.6, 56.0, 1.9), (44, 48.5, 1.4), key=320, rim=200)
    return f0, f1


def _rathod_mark(f0, f1, seed=4, torch_on=False):
    r = cast.make("rathod", loc=(R_MARK[0], R_MARK[1], 0), face=90)
    chars.idle(r, f0, f1, seed=seed, skip=("spine", "neck"))
    if torch_on:
        t, li = props.torch("torch_r", energy=200)
        chars.attach(r, t, "wrR", loc=(0, -0.02, -0.09), rot=(math.radians(90), 0, 0))
        r.set(f0, shR=(-25, 10, 0), elR=(-40, 0, 0))
    return r


def _flash_bg(f0, f1, pos=(38.5, 50.5, 2.4)):
    for k, c in enumerate(("ff2020", "2040ff")):
        li = look.point(f"bgflash{k}", (pos[0], pos[1] + k * 1.2, pos[2]), 0, c, radius=0.3)
        for f in range(f0, f1 + 1, 5):
            on = ((f - f0) // 5 + k) % 2 == 0
            li.data.energy = 1400 if on else 30
            li.data.keyframe_insert("energy", frame=f)


def S14():
    f0, f1 = rng(14)
    base(f=(f0, f1), skip=(TRUCK_K,))
    _real_truck_at_slot(TRUCK_K, 0, "tarp_truck", tarp=False)
    r = _rathod_mark(f0, f1, torch_on=True)
    shock = f0 + 14
    r.brow(f0, "angry")
    r.brow(shock, "up")
    r.eyes_size(f0, 1.0)
    r.eyes_size(shock, 1.45)
    r.mouth_open(f0, 0.0)
    r.mouth_open(shock, 0.85)
    r.mouth_open(f1, 0.8)
    r.set(f0, head=(0, 0, 0))
    r.set(shock, head=(-6, 0, 0), spine=(-4, 0, 0))
    _flash_bg(f0, f1)
    cam_static((48.75, 52.05, 1.86), (R_MARK[0], R_MARK[1], 1.82), 45, f0, f1,
               push=((48.35, 52.1, 1.86), (R_MARK[0], R_MARK[1], 1.82), 48))
    char_lights((48.75, 52.05, 1.86), (R_MARK[0], R_MARK[1], 1.75), key=200, rim=220)
    return f0, f1


def _empty_bed_constables(f0, f1, k_slots, positions, aim_pts):
    out = []
    for i, ((x, y, face), aim) in enumerate(zip(positions, aim_pts)):
        c = cast.make("const1" if i % 2 == 0 else "const2", name=f"c{i}", loc=(x, y, 0), face=face)
        chars.idle(c, f0, f1, seed=20 + i)
        c.set(f0, shR=(-60, 10, 0), elR=(-10, 0, 0))
        t, li = props.torch(f"torch{i}", energy=300)
        t.location = (x + 0.15, y - 0.35, 1.3)
        for f in range(f0, f1 + 1, 6):
            ax, ay = aim[0] + 0.6 * math.sin(f * 0.15 + i * 2), aim[1] + 0.9 * math.cos(f * 0.11 + i)
            # look_at points local -Z at the target; the torch beam is local -Y -> post-multiply Rx(+90)
            m = C.look_at_rot((x + 0.15, y - 0.35, 1.3), (ax, ay, aim[2])).to_matrix() @ \
                Matrix.Rotation(math.radians(90), 3, "X")
            t.rotation_euler = m.to_euler("XYZ", t.rotation_euler)
            t.keyframe_insert("rotation_euler", frame=f)
        out.append(c)
    return out


def S15():
    f0, f1 = rng(15)
    base(f=(f0, f1), skip=(TRUCK_K,))
    _real_truck_at_slot(TRUCK_K, 0, "tarp_truck", tarp=False)
    x = Wd.SLOTS[TRUCK_K][0]
    _empty_bed_constables(f0, f1, (TRUCK_K,), [(x - 0.75, 49.9, 180), (x + 0.8, 49.9, 180)],
                          [(x, 45.5, 1.2), (x, 46.8, 1.2)])
    cam_static((x + 0.15, 51.6, 3.9), (x, 45.2, 0.9), 30, f0, f1, push=((x + 0.15, 51.2, 3.8), (x, 45.2, 0.9), 31))
    look.area("BedFill", (x, 47, 4.5), (x, 46, 1), 120, size=3)
    return f0, f1


def S16():
    f0, f1 = rng(16)
    ks = (8, 9, TRUCK_K)
    base(f=(f0, f1), skip=ks)
    for j, k in enumerate(ks):
        _real_truck_at_slot(k, (5, 3, 0)[j], f"open{k}", tarp=False)
    xs = [Wd.SLOTS[k][0] for k in ks]
    _empty_bed_constables(f0, f1, ks, [(xs[0] + 1.85, 50.2, 200), (xs[1] + 1.85, 50.5, 160)],
                          [(xs[0], 46, 1.2), (xs[1], 46, 1.2)])
    cam_static((29.5, 57.5, 3.6), (40, 46.5, 1.4), 28, f0, f1)
    look.area("RowFill", (40, 52, 5), (40, 46, 1), 260, size=6)
    return f0, f1


def S17():
    f0, f1 = rng(17)
    base(f=(f0, f1), skip=(TRUCK_K,))
    _real_truck_at_slot(TRUCK_K, 0, "tarp_truck", tarp=False)
    r = _rathod_mark(f0, f1, torch_on=True)
    r.brow(f0, "up")
    r.eyes_size(f0, 1.2)
    chars.talk(r, f0 + 2, f1, ENV, gain=1.2, gest=0.5, seed=17, arms=("L",))
    _flash_bg(f0, f1)
    cam_static((49.7, 51.75, 1.62), (R_MARK[0], R_MARK[1], 1.45), 35, f0, f1)
    char_lights((49.7, 51.75, 1.62), (R_MARK[0], R_MARK[1], 1.5), key=230, rim=220)
    return f0, f1


def _neeraj_talk_shot(n_shot, cam, tgt, lens, gest=0.8, push=None, smile_end=False, count=False, finger=False):
    f0, f1 = rng(n_shot)
    base(f=(f0, f1))
    n = _neeraj_mark(f0, f1, seed=n_shot)
    n.brow(f0, "up")
    chars.talk(n, f0 + 1, f1, ENV, gain=1.15, gest=gest, seed=n_shot)
    if finger:  # "one truck": index finger up
        n.set(f0 + 6, shR=(-60, 20, 0), elR=(-100, 0, 0), wrR=(0, 0, 0))
        n.set(f1, shR=(-60, 20, 0), elR=(-100, 0, 0))
    if count:  # counting on the hands
        for k, f in enumerate(range(f0, f1, 14)):
            n.set(f, shL=(-40, -12, 25), elL=(-80, 0, 0), shR=(-42, 12, -25), elR=(-85 - 8 * (k % 2), 0, 0),
                  wrR=(0, 0, 20 if k % 2 else -10))
    if smile_end:
        n.mouth_open(f1 - 10, 0.15)
        n.brow(f1 - 10, "up")
    cam_static(cam, tgt, lens, f0, f1, push=push)
    char_lights(cam, (N_MARK[0], N_MARK[1], 1.45), key=230, rim=230)
    return f0, f1


def S18():
    return _neeraj_talk_shot(18, (N_MARK[0], 33.2, 1.55), (N_MARK[0], N_MARK[1], 1.45), 35, gest=0.8,
                             push=((N_MARK[0], 33.75, 1.58), (N_MARK[0], N_MARK[1], 1.47), 36))


def _highway_line(n=26, x0=275, gap=13.0, real=None):
    out = []
    for i, x in enumerate((290, 370, 450, 530, 610)):
        Wd.lamp_post(f"xlamp{i}", (x, 10.8, 0), facing=0, h=8.5, on=True, energy=2600, arm=2.0)
    for i in range(n):
        x = x0 + i * gap
        if real and i in real:
            continue
        out.append(VH.instance((i * 5 + 1) % len(VH.FLEET), (x, 7.6, 0), 90, f"hw{i}"))
    return out


def S19():
    f0, f1 = rng(19)
    base(f=(f0, f1))
    _highway_line()
    cam_static((257.5, -1.8, 1.5), (262, 8.5, 4.0), 30, f0, f1, push=((259.4, 1.6, 2.0), (262, 8.5, 4.0), 36))
    look.area("BoardFill", (259, 2, 5), (262, 8.5, 4), 300, size=4)
    return f0, f1


def S20():
    f0, f1 = rng(20)
    base(f=(f0, f1))
    _highway_line()
    cam = C.camera("Cam", 26)
    C.cam_path(cam, f0, f1, [(0, (282, -16, 12.5), (312, 9, 0.5), 26), (1, (336, -16, 12.5), (366, 9, 0.5), 26)])
    return f0, f1


def S21():
    f0, f1 = rng(21)
    base(f=(f0, f1))
    _highway_line(real=(5,))
    x = 275 + 5 * 13.0
    VH.fleet_truck(6 + 5, "thief_truck", loc=(x, 7.6, 0), heading=90)
    th = cast.make("thief", loc=(x - 1.0, 6.05, -0.45), face=180)
    th.set(f0, hipL=(-115, -10, 0), hipR=(-115, 10, 0), knL=(140, 0, 0), knR=(140, 0, 0),
           shR=(-60, 0, 0), elR=(-40, 0, 0), shL=(-40, 0, 0), elL=(-60, 0, 0))
    for k, f in enumerate(range(f0, f1, 25)):  # nervously looks around
        th.set(f, neck=(0, 0, 35 if k % 2 else -30), head=(-10, 0, 0))
    chars.idle(th, f0, f1, seed=21, sway=0.2, base={"spine": (28, 0, 0)}, skip=("neck",))
    props.jerrycan("can", (x - 1.4, 6.45, 0))
    hose = C.cyl("hose", 0.015, 0.015, 0.9, (x - 1.1, 6.65, 0.45), C.mat("hose", "1a3a1a"),
                 rot=(0, math.radians(60), 0), segs=6)
    cam_static((x - 3.4, 2.6, 0.95), (x - 0.8, 6.6, 0.7), 34, f0, f1)
    look.area("ThiefFill", (x - 3.0, 3.6, 2.4), (x - 1, 6.2, 0.6), 420, size=2.5, color="a8bcff")
    look.point("ThiefRim", (x + 0.8, 9.5, 2.5), 250, "ffb766", radius=0.3)
    return f0, f1


def S22():
    f0, f1 = rng(22)
    base(f=(f0, f1))
    _highway_line(real=(6,))
    x = 275 + 6 * 13.0
    VH.fleet_truck(6 + 6, "driver_truck", loc=(x, 7.6, 0), heading=90)
    d = cast.make("driver", loc=(x - 0.5, 4.9, 0), face=0)
    d.brow(f0, "worried")
    d.set(f0, shR=(-55, 25, 0), elR=(-130, 0, 30), shL=(-30, -10, 0), elL=(-80, 0, -30))
    for k, f in enumerate(range(f0, f1, 24)):
        d.set(f, head=(6, 0, 10 if k % 2 else -10))
    chars.talk(d, f0, f1, ENV, gain=0.7, seed=22)
    chars.idle(d, f0, f1, seed=22)
    cam_static((x - 0.2, 1.0, 1.55), (x - 0.5, 4.9, 1.35), 34, f0, f1)
    char_lights((x - 0.2, 1.0, 1.55), (x - 0.5, 4.9, 1.4), key=240, rim=200)
    return f0, f1


def S23():
    f0, f1 = rng(23)
    base(state="barren", trucks=0, lights=False, ghat_on=True, f=(f0, f1))
    cam = C.camera("Cam", 28)
    C.cam_path(cam, f0, f1, [(0, (4, -36, 50), (36, 80, 0), 30), (1, (10, -36, 50), (42, 80, 0), 30)])
    look.area("AerialFill", (55, 40, 60), (55, 60, 0), 60000, size=80, color="aabfff")
    return f0, f1


def S24():
    f0, f1 = rng(24)
    base(state="barren", trucks=0, lights=False, ghat_on=True, f=(f0, f1))
    Wd.tree("lonely_tree", (6.5, 27.5, 0), h=9.5, crown=4.2, seed=77, col="1f3320", kind="spread")
    cam_static((15.5, 17.0, 1.7), (6.0, 28.5, 5.0), 26, f0, f1)
    look.area("TreeFill", (14, 19, 6), (6.5, 27.5, 4), 2500, size=6, color="aabfff")
    return f0, f1


def S25():
    f0, f1 = rng(25)
    objs = base(state="setup", trucks=0, lights=True, ghat_on=True, crowd=False, f=(f0, f1))
    for i, (root, lm, li) in enumerate(objs["floods"]):
        on = f0 + 14 + i * 16
        for f, v in ((f0, 0.0), (on - 1, 0.0), (on, 40.0), (on + 3, 18.0), (on + 5, 40.0)):
            C.emission_key(lm, f, v)
            if li:
                li.data.energy = v / 40.0 * 90000
                li.data.keyframe_insert("energy", frame=f)
    cam = C.camera("Cam", 26)
    C.cam_path(cam, f0, f1, [(0, (50, -24, 30), (55, 78, 0), 26), (1, (52, -22, 29), (56, 78, 0), 26)])
    return f0, f1


def S26():
    f0, f1 = rng(26)
    base(f=(f0, f1))
    # blinking LED on the CCTV in shot (front-right corner)
    led = C.mat("led_blink", "ff2020", emit="ff1010", strength=12.0, unique=True)
    for o in bpy.data.objects:
        if o.name == "cctv1_led":
            o.data.materials[0] = led
    for f in range(f0, f1 + 1, 8):
        C.emission_key(led, f, 30.0 if ((f - f0) // 8) % 2 == 0 else 0.5)
    cx, cy = 108.5, 13.5
    cam_static((cx - 2.3, cy + 2.3, 3.4), (cx - 0.35, cy + 0.35, 4.85), 32, f0, f1,
               push=((cx - 1.6, cy + 1.6, 3.8), (cx - 0.35, cy + 0.35, 4.85), 40))
    look.area("CamFill", (cx - 2, cy + 1.2, 3.2), (cx - 0.4, cy + 0.4, 4.8), 120, size=1.5)
    return f0, f1


def S27():
    f0, f1 = rng(27)
    base(f=(f0, f1))
    w = cast.make("watchman", loc=(50.0, 18.6, 0), face=0)
    st = props.stick("lathi", 1.35)
    chars.attach(w, st, "wrR", loc=(0, -0.03, -0.08), rot=(0, 0, 0))
    w.set(f0, shR=(-25, 12, 0), elR=(-55, 0, 0), shL=(-20, -10, 25), elL=(-90, 0, 0))
    w.brow(f0, "angry")
    chars.idle(w, f0, f1, seed=27)
    cam_static((50.0, 14.7, 1.45), (50.0, 18.6, 1.25), 32, f0, f1)
    char_lights((50.0, 14.7, 1.45), (50.0, 18.6, 1.3), key=260, rim=220)
    return f0, f1


def office_interior():
    ox = -1000.0
    wall = C.mat("int_wall", "e9dcc0", rough=0.9)
    floor = C.mat("int_floor", "8a7a66", rough=0.8)
    C.box("int_floor", (6, 6, 0.1), (ox, 1, -0.05), floor)
    C.box("int_back", (6, 0.2, 3.2), (ox, 3.0, 1.6), wall)
    C.box("int_left", (0.2, 6, 3.2), (ox - 3, 1, 1.6), wall)
    C.box("int_right", (0.2, 6, 3.2), (ox + 3, 1, 1.6), wall)
    C.box("int_ceiling", (6, 6, 0.1), (ox, 1, 3.2), wall)
    # monitor wall (CCTV feeds) on the right-back
    C.box("mon_frame", (1.5, 0.08, 1.0), (ox + 1.7, 2.86, 2.0), C.mat("mon_black", "111111", rough=0.3))
    C.decal("mon_screen", "monitor.png", 1.4, 0.92, (ox + 1.7, 2.81, 2.0), emit=2.5, alpha=False)
    look.point("mon_glow", (ox + 1.7, 2.3, 2.0), 40, "8cff9c", radius=0.5)
    # framed board + calendar
    C.decal("int_sign", "sign_office.png", 1.4, 0.42, (ox - 0.6, 2.88, 2.5), alpha=False)
    C.box("calendar", (0.45, 0.03, 0.6), (ox - 2.0, 2.88, 1.8), C.mat("calendar", "f2f0e6"))
    C.box("cal_top", (0.45, 0.035, 0.15), (ox - 2.0, 2.87, 2.03), C.mat("cal_red", "c23b2a"))
    # desk + chair
    wood = C.mat("desk_wood", "7a4e2c", rough=0.6)
    C.box("desk_top", (2.0, 0.95, 0.07), (ox, 0.75, 0.78), wood, bevel=0.01)
    C.box("desk_front", (2.0, 0.05, 0.7), (ox, 0.3, 0.42), wood)
    for sx in (-0.95, 0.95):
        C.box(f"desk_side{sx}", (0.05, 0.9, 0.75), (ox + sx, 0.75, 0.38), wood)
    C.box("chair_seat", (0.55, 0.5, 0.06), (ox, 1.55, 0.5), C.mat("chair", "2a2a2e", rough=0.5))
    C.box("chair_back", (0.55, 0.06, 0.6), (ox, 1.82, 0.85), C.mat("chair", "2a2a2e"))
    reg = props.register("reg")
    reg.location = (ox - 0.1, 0.72, 0.825)
    C.box("pen_stand", (0.08, 0.08, 0.12), (ox + 0.7, 0.75, 0.87), C.mat("pen_stand", "28487e"))
    C.box("phone", (0.2, 0.15, 0.08), (ox - 0.75, 0.85, 0.86), C.mat("phone", "1a1a1a"))
    # window with night outside + tube light
    C.box("int_window", (1.2, 0.05, 0.9), (ox - 3 + 0.12, 1.4, 1.8), C.mat("night_win", "0e1a38", emit="0e1a38",
          strength=0.5), rot=(0, 0, math.radians(90)))
    C.box("tubelight", (1.2, 0.06, 0.06), (ox, 2.85, 2.85), C.mat("tube", "ffffff", emit="f4f8ff", strength=8))
    look.area("tube_L", (ox, 1.5, 3.0), (ox, 1.0, 0.8), 380, size=2.5, color="f4f6ff")
    look.point("lamp_warm", (ox - 1.2, 0.2, 1.9), 120, "ffcf8a", radius=0.4)
    return ox


def S28():
    f0, f1 = rng(28)
    C.reset()
    VH.clear_instances()
    look.render_settings(samples=3)
    look.world("night", 0.4)
    look.compositor()
    ox = office_interior()
    n = cast.make("neeraj", loc=(ox, 1.45, -0.4), face=0)
    n.set(f0, hipL=(-90, 0, 0), hipR=(-90, 0, 0), knL=(90, 0, 0), knR=(90, 0, 0),
          shL=(-50, -10, 0), elL=(-50, 0, 0))
    pen = C.cyl("pen", 0.006, 0.006, 0.14, (0, 0, 0), C.mat("pen", "1a3aa0"), segs=6)
    chars.attach(n, pen, "wrR", loc=(0, -0.03, -0.09), rot=(math.radians(-40), 0, 0))
    for k, f in enumerate(range(f0, f1, 6)):  # writing in the register
        n.set(f, shR=(-48 + 3 * math.sin(k), 12 + 4 * math.sin(k * 1.7), 0), elR=(-58 + 4 * math.cos(k * 1.3), 0, 0),
              wrR=(10 * math.sin(k * 2.1), 0, 0))
    for k, f in enumerate(range(f0, f1, 40)):
        n.set(f, head=(4, 0, 20 if k % 3 == 2 else 0))  # glances at the CCTV monitors
    chars.idle(n, f0, f1, seed=28, sway=0.2, base={"spine": (10, 0, 0), "neck": (18, 0, 0)})
    cam_static((ox + 0.25, -2.4, 1.55), (ox + 0.25, 1.2, 1.05), 30, f0, f1)
    return f0, f1


def _timelapse(objs, schedule, f0):
    """schedule: [(frame, count)] - instances beyond count hidden."""
    parked = objs["parked"]
    for i, ob in enumerate(parked):
        prev = None
        for fr, cnt in schedule:
            vis = i < cnt
            if vis != prev:
                ob.hide_render = not vis
                ob.keyframe_insert("hide_render", frame=max(fr, f0 - 1))
                prev = vis
        for fc in C._fcurves(ob.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def S29():
    f0, f1 = rng(29)
    objs = base(ghat_on=True, crowd=False, f=(f0, f1))
    _timelapse(objs, [(f0, 10)], f0)
    cam = C.camera("Cam", 28)
    C.cam_path(cam, f0, f1, [(0, (55, -36, 56), (55, 82, 0), 28), (1, (55, -34, 54), (55, 82, 0), 28)])
    return f0, f1


def S30():
    f0, f1 = rng(30)
    objs = base(ghat_on=True, crowd=False, f=(f0, f1))
    _timelapse(objs, [(f0, 10), (int(81.9 * 30), 18), (int(83.0 * 30), 37), (int(84.0 * 30), 50)], f0)
    cam = C.camera("Cam", 28)
    C.cam_path(cam, f0, f1, [(0, (55, -34, 54), (55, 82, 0), 28), (1, (55, -28, 49), (55, 82, 0), 28)])
    return f0, f1


def puff_mat(name, color="b8b6b4"):
    """soft-edged translucent material; alpha driven by a keyable Value node named 'puff_alpha'."""
    sm = C.mat(name, color, rough=1.0, unique=True)
    nt = sm.node_tree
    b = nt.nodes.get("Principled BSDF")
    try:
        sm.surface_render_method = "BLENDED"
    except Exception:
        pass
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.0
    nt.links.new(inv.outputs[0], pw.inputs[0])
    val = nt.nodes.new("ShaderNodeValue"); val.name = "puff_alpha"
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(pw.outputs[0], mul.inputs[0]); nt.links.new(val.outputs[0], mul.inputs[1])
    nt.links.new(mul.outputs[0], b.inputs["Alpha"])
    return sm, val


def _puff(name, start, life, p0, rise, drift, s0, s1, a_peak, f0, f1):
    sm, val = puff_mat(name)
    p = C.sphere(name, 1.0, p0, sm, segs=12, rings=8)
    for f in list(range(max(f0 - 1, start - 1), min(f1 + 1, start + life + 1) + 1, 2)):
        u = min(1.0, max(0.0, (f - start) / life))
        p.location = (p0[0] + drift[0] * u + 0.03 * math.sin(u * 9 + start), p0[1] + drift[1] * u,
                      p0[2] + rise * (1 - (1 - u) ** 1.6))
        sc = s0 + (s1 - s0) * u ** 0.7
        p.scale = (sc, sc, sc * 0.85)
        val.outputs[0].default_value = 0.0 if (f < start or u >= 1) else a_peak * math.sin(math.pi * u) ** 0.8
        p.keyframe_insert("location", frame=f)
        p.keyframe_insert("scale", frame=f)
        val.outputs[0].keyframe_insert("default_value", frame=f)
    return p


def smoker(f0, f1, loc, face, seed=7):
    """a regular at the dhaba smoking a cigarette: drags, exhales, tip glows, thin smoke from the tip."""
    rnd = random.Random(seed)
    sm = cast.make("smoker", loc=(loc[0], loc[1], 0), face=face)
    cig = C.empty("cig")
    C.cyl("cig_body", 0.0045, 0.0045, 0.075, (0, 0, 0), C.mat("cig_paper", "f2efe6", rough=0.7), parent=cig,
          rot=(0, math.radians(90), 0), segs=6)
    C.cyl("cig_filter", 0.0047, 0.0047, 0.022, (-0.045, 0, 0), C.mat("cig_filter", "d08a3a", rough=0.7),
          parent=cig, rot=(0, math.radians(90), 0), segs=6)
    ember = C.mat("cig_ember", "ff5a10", emit="ff4a08", strength=6.0, unique=True)
    tip = C.sphere("cig_tip", 0.0055, (0.039, 0, 0), ember, parent=cig, segs=6, rings=4)
    chars.attach(sm, cig, "wrR", loc=(0.0, -0.035, -0.095), rot=(0, 0, math.radians(-60)))
    glow = look.point("cig_glow", (0, 0, 0), 0.0, "ff6a20", radius=0.02)
    glow.parent = tip
    rest = {"shR": (-18, 12, 0), "elR": (-95, 0, 18), "wrR": (0, 0, 0)}
    drag = {"shR": (-52, 22, 0), "elR": (-138, 0, 26), "wrR": (10, 0, 0)}
    sm.set(f0 - 30, shL=(-5, -22, 0), elL=(-35, 0, -20), **rest)  # left hand on hip
    period = 96
    t = f0 - rnd.randint(10, 60)
    drags = []
    while t < f1 + 10:
        up, hold, down = t + 12, t + 32, t + 46
        sm.set(t, **rest)
        sm.set(up, **drag)
        sm.set(hold, **drag)
        sm.set(down, **rest)
        sm.set(hold + 4, head=(-10, 0, 6))
        sm.set(down + 30, head=(0, 0, 0))
        for f, v in ((t, 6.0), (up + 4, 6.0), (up + 10, 28.0), (hold, 30.0), (down + 10, 8.0)):
            C.emission_key(ember, f, v)
            glow.data.energy = v * 0.04
            glow.data.keyframe_insert("energy", frame=f)
        drags.append((up, hold, down))
        t += period + rnd.randint(-10, 14)
    chars.idle(sm, f0, f1, seed=seed, skip=("neck",))
    # evaluate the rig to find the mouth and the tip in world space
    sc = bpy.context.scene
    k = 0
    for (up, hold, down) in drags:
        for j in range(4):  # exhale: a few soft puffs from the mouth, drifting up and away
            fs = hold + 3 + j * 5
            if fs > f1 + 5 or fs + 50 < f0:
                continue
            sc.frame_set(fs)
            mw = sm.mouth.matrix_world
            m = mw.translation + mw.to_3x3() @ Vector((0, -0.06, 0))
            fwd = Vector((math.sin(math.radians(face)), -math.cos(math.radians(face)), 0))
            _puff(f"exh{k}", fs, 55, tuple(m), 0.55, (fwd.x * 0.35 + 0.1, fwd.y * 0.35), 0.03, 0.22, 0.45, f0, f1)
            k += 1
    # thin wisp from the tip while the hand rests
    f = f0 - 40
    while f < f1:
        sc.frame_set(f)
        if not any(up - 4 <= f <= down + 4 for up, hold, down in drags):
            p = tip.matrix_world.translation
            _puff(f"wisp{k}", f, 45, (p.x, p.y, p.z + 0.01), 0.45, (0.06, 0.03), 0.012, 0.07, 0.35, f0, f1)
            k += 1
        f += 7
    sc.frame_set(f0)
    return sm


def _chai(f0, f1, cam, tgt, lens, smoker_at=(94.3, 18.3, 30)):
    base(f=(f0, f1))
    sx, sy = 96.0, 21.0
    cook = cast.make("cook", loc=(sx - 0.4, sy + 1.25, 0), face=0)
    for k, f in enumerate(range(f0, f1, 16)):  # stirring the pot / flipping on the tawa
        if (k // 4) % 2 == 0:
            cook.set(f, shR=(-55, 30, 0), elR=(-50 - 15 * (k % 2), 0, 20 * (k % 2)), neck=(12, 0, 10))
        else:
            cook.set(f, shL=(-55, -30, 0), elL=(-55 - 12 * (k % 2), 0, 0), neck=(12, 0, -12))
    chars.idle(cook, f0, f1, seed=31, skip=("neck",))
    d = cast.make("driver2", loc=(sx + 1.0, sy - 1.42, -0.42), face=0)
    d.set(f0, hipL=(-90, 0, 0), hipR=(-90, 0, 0), knL=(90, 0, 0), knR=(90, 0, 0), shL=(-40, 0, 0), elL=(-70, 0, 0))
    gl = props.glass_tea("glass_d")
    chars.attach(d, gl, "wrL", loc=(0, -0.04, -0.08), rot=(0, 0, 0))
    rt = props.roti("roti_d")
    chars.attach(d, rt, "wrR", loc=(0, -0.05, -0.08), rot=(math.radians(90), 0, 0))
    for k, f in enumerate(range(f0, f1, 22)):   # eating: roti to the mouth, then down
        up = k % 2 == 0
        d.set(f, shR=(-70 if up else -35, 15, 0), elR=(-120 if up else -60, 0, 25 if up else 0),
              neck=(8 if up else -4, 0, 0))
    chars.talk(d, f0, f1, [0.25 * (1 + math.sin(i * 0.6)) * (1 if (i // 22) % 2 == 0 else 0) for i in range(f1 + 10)],
               gain=0.8, seed=32, nod=0.4)
    chars.idle(d, f0, f1, seed=33, skip=("neck",))
    smoker(f0, f1, smoker_at[:2], smoker_at[2])
    cam_static(cam, tgt, lens, f0, f1)
    char_lights(cam, (sx, sy, 1.2), key=200, rim=180, color="ffe2c0")
    return f0, f1


def S31():
    f0, f1 = rng(31)
    return _chai(f0, f1, (96.0, 14.6, 1.65), (96.0, 20.8, 1.25), 30)


def S32():
    f0, f1 = rng(32)
    base(night=False, lights=False, trucks=20, f=(f0, f1), lamps=False)
    for j, x in enumerate((50.0, 54.6)):
        VH.fleet_truck((0, 3)[j], f"load{j}", loc=(x, 27.5, 0), heading=0, tarp=False, load="sacks")
    pile = [(52.3 + (i % 4) * 0.6, 16.5 + (i // 4) * 0.45, 0.16 + (i // 8) * 0.3) for i in range(12)]
    for i, p in enumerate(pile):
        props.sack(f"pile{i}", p, rot=(0, 0, math.radians((i * 17) % 20 - 10)))
    roles = ("hamal1", "hamal2", "hamal3", "hamal4")
    for i, role in enumerate(roles):
        h = cast.make(role)
        tx = 50.0 if i % 2 == 0 else 54.6
        pts = [(52.5 + i * 0.4, 17.6), (tx + (i - 1.5) * 0.3, 21.8)]
        seg = 70
        f = f0 - (i * 23) % seg
        k = 0
        sackob = props.sack(f"carry{i}", (0, 0, 0))
        chars.attach(h, sackob, "spine", loc=(0.12, 0.05, 0.62), rot=(0, math.radians(15), 0))
        carry = {"shR": (-160, 35, 0), "elR": (-70, 0, 0), "spine": (8, 0, 0)}
        while f < f1 + 10:
            forward = k % 2 == 0
            p = pts if forward else pts[::-1]
            chars.walk(h, f, f + seg, p, stride=0.55, arm=10, hold=carry if forward else None)
            vis_key(sackob, f, forward)
            f += seg + 8
            k += 1
    n = cast.make("neeraj", loc=(58.2, 20.6, 0), face=-60)
    reg = props.register("reg_n")
    chars.attach(n, reg, "wrL", loc=(0.0, -0.08, -0.08), rot=(math.radians(-70), 0, 0))
    n.set(f0, shL=(-45, -10, 0), elL=(-70, 0, 0))
    for k, f in enumerate(range(f0, f1, 30)):
        n.set(f, shR=(-80 if k % 2 else -20, 40 if k % 2 else 10, 0), elR=(-10, 0, 0))
    chars.idle(n, f0, f1, seed=32)
    cam_static((60.5, 18.8, 1.7), (51.5, 25.0, 1.3), 26, f0, f1)
    return f0, f1


def S33():
    f0, f1 = rng(33)
    base(f=(f0, f1))
    _cash_exchange(f0, f1, handshake=True)
    cam_static((54.4, 30.7, 1.55), (54.4, 33.4, 1.35), 40, f0, f1)
    char_lights((54.4, 30.7, 1.55), (54.4, 33.4, 1.35), key=240, rim=200)
    return f0, f1


def S34():
    f0, f1 = rng(34)
    base(f=(f0, f1), skip=(TRUCK_K,))
    _real_truck_at_slot(TRUCK_K, 0, "tarp_truck", tarp=False)
    r = _rathod_mark(f0, f1, torch_on=False)
    r.brow(f0, "up")
    r.eyes_size(f0, 1.15)
    chars.talk(r, f0 + 2, f1, ENV, gain=1.2, gest=0.7, seed=34)
    cam_static((49.6, 51.7, 1.66), (R_MARK[0], R_MARK[1], 1.5), 34, f0, f1,
               push=((49.2, 51.78, 1.68), (R_MARK[0], R_MARK[1], 1.52), 36))
    char_lights((49.6, 51.7, 1.66), (R_MARK[0], R_MARK[1], 1.5), key=230, rim=220)
    return f0, f1


def S35():
    return _neeraj_talk_shot(35, (N_MARK[0], 33.6, 1.6), (N_MARK[0], N_MARK[1], 1.5), 38, gest=0.6, smile_end=True)


def S36():
    return _neeraj_talk_shot(36, (N_MARK[0] - 0.2, 33.0, 1.55), (N_MARK[0], N_MARK[1], 1.45), 32, gest=0.0,
                             finger=True)


def S37():
    return _neeraj_talk_shot(37, (N_MARK[0] + 0.2, 33.3, 1.6), (N_MARK[0], N_MARK[1], 1.45), 36, gest=0.0,
                             count=True)


def S38():
    f0, f1 = rng(38)
    base(ghat_on=True, crowd=False, f=(f0, f1))
    cam = C.camera("Cam", 26)
    C.cam_path(cam, f0, f1, [(0, (4, -14, 38), (60, 76, 0), 26), (1, (7, -13, 37), (61, 76, 0), 26)])
    return f0, f1


def S39():
    return _neeraj_talk_shot(39, (N_MARK[0], 34.7, 1.72), (N_MARK[0], N_MARK[1], 1.6), 40, gest=0.0, count=True,
                             smile_end=True)


def S40():
    f0, f1 = rng(40)
    return _chai(f0, f1, (92.3, 16.2, 1.5), (96.6, 21.0, 1.25), 32, smoker_at=(98.9, 18.8, -40))


def S41():
    f0, f1 = rng(41)
    base(f=(f0, f1))
    n = cast.make("neeraj", loc=(48.0, 33.4, 0), face=20)
    n.set(f0, shL=(-20, -10, 0), elL=(-60, 0, -30), shR=(-20, 10, 0), elR=(-60, 0, 30))
    chars.idle(n, f0, f1, seed=41)
    w = cast.make("watchman")
    chars.walk(w, f0, f1, [(64, 37.4), (35, 37.6)], stride=0.5, arm=8,
               hold={"shL": (-60, -10, 0), "elL": (-20, 0, 0)})
    t, li = props.torch("torch_w", energy=280)
    chars.attach(w, t, "wrL", loc=(0, -0.02, -0.09), rot=(math.radians(90), 0, 0))
    st = props.stick("lathi_w", 1.35)
    chars.attach(w, st, "wrR", loc=(0, -0.03, -0.08))
    cam_static((43.6, 24.2, 2.0), (50.5, 36.2, 1.3), 28, f0, f1)
    char_lights((43.6, 24.2, 2.0), (48, 34, 1.3), key=240, rim=200)
    return f0, f1


def S42():
    f0, f1 = rng(42)
    base(f=(f0, f1), skip=(TRUCK_K,))
    _real_truck_at_slot(TRUCK_K, 0, "tarp_truck", tarp=False)
    r = _rathod_mark(f0, f1)
    droot, hinge = props.diary("diary")
    chars.attach(r, droot, "wrL", loc=(0.02, -0.06, -0.1), rot=(math.radians(-80), 0, math.radians(-90)))
    r.set(f0, shL=(-40, -5, 20), elL=(-80, 0, 0), shR=(-40, 5, -20), elR=(-85, 0, 0))
    close0, close1 = f0 + 18, f0 + 34
    hinge.rotation_euler = (0, 0, math.radians(-150))
    hinge.keyframe_insert("rotation_euler", frame=close0)
    hinge.rotation_euler = (0, 0, 0)
    hinge.keyframe_insert("rotation_euler", frame=close1)
    r.set(close1 + 10, shR=(-15, 8, 0), elR=(-25, 0, 0))
    r.set(f0, neck=(15, 0, 0))
    r.set(close1 + 6, neck=(0, 0, 0))
    chars.idle(r, close1 + 10, f1, seed=42, skip=("neck",))
    r.brow(f0, "neutral")
    chars.talk(r, close1 + 8, f1, ENV, gain=0.9, seed=42)
    cam_static((49.1, 51.85, 1.52), (R_MARK[0], R_MARK[1], 1.38), 38, f0, f1)
    char_lights((49.1, 51.85, 1.52), (R_MARK[0], R_MARK[1], 1.4), key=230, rim=220)
    return f0, f1


def S43():
    f0, f1 = rng(43)
    base(f=(f0, f1), skip=(TRUCK_K,))
    _real_truck_at_slot(TRUCK_K, 0, "tarp_truck", tarp=False)
    r = _rathod_mark(f0, f1)
    r.brow(f0, "up")
    chars.talk(r, f0, f1, ENV, gain=1.2, gest=0.5, seed=43, arms=("R",))
    r.mouth_open(f1 - 4, 0.2)
    cam_static((48.75, 52.05, 1.84), (R_MARK[0], R_MARK[1], 1.76), 44, f0, f1)
    char_lights((48.75, 52.05, 1.84), (R_MARK[0], R_MARK[1], 1.72), key=200, rim=220)
    return f0, f1


def S44():
    f0, f1 = rng(44)
    base(ghat_on=True, crowd=False, f=(f0, f1))
    r = cast.make("rathod", loc=(52.4, 34.4, 0), face=face_to((52.4, 34.4), (54.4, 34.9)) - 25)
    n = cast.make("neeraj", loc=(54.4, 34.9, 0), face=face_to((54.4, 34.9), (52.4, 34.4)) + 25)
    c1 = cast.make("const1", loc=(50.4, 36.3, 0), face=-20)
    c2 = cast.make("const2", loc=(56.6, 36.6, 0), face=15)
    chars.talk(r, f0, f0 + 60, ENV, gain=1.0, gest=0.5, seed=44, arms=("R",))
    n.mouth_open(f0, 0.15)
    for x, sd in ((r, 1), (n, 2), (c1, 3), (c2, 4)):
        chars.idle(x, f0, f1, seed=sd)
    cam = C.camera("Cam", 30)
    C.cam_path(cam, f0, f1, [(0, (53.4, 29.6, 1.8), (53.4, 35.0, 1.5), 30),
                             (0.45, (36, 21, 7), (52, 40, 0.8), 28),
                             (1, (-0.8, 10.2, 7.4), (46, 52, 0), 26)])
    char_lights((53.4, 29.6, 1.8), (53.4, 34.6, 1.4), key=260, rim=220)
    return f0, f1


SHOTS = {f"S{i:02d}": globals()[f"S{i:02d}"] for i in range(1, 45)}
