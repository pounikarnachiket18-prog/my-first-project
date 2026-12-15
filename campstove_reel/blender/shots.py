"""Shot definitions + render driver for the camp-stove reel.

  python shots.py build                      # build assets -> build/base.blend
  python shots.py render s01 [--scale .5] [--samples 16] [--step 1] [--frames a:b]

Each shot is set up from base.blend and rendered frame by frame; object states are
computed directly in Python per frame (no keyframes), so every move uses the
easing curves defined here.
"""
import math
import os
import random
import sys
import time

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402
from lib import (CUT_A, CUT_B, HOLE_R, HOLE_Z, MAT_Z, N_HOLES, STOVE_SPOT,  # noqa: E402
                 STOVE_TOP, set_scissors_open, set_val)

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BUILD = os.path.join(ROOT, "build")
BASE = os.path.join(BUILD, "base.blend")


# ---- easing -----------------------------------------------------------------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease2(t):  # smootherstep
    t = clamp(t)
    return t * t * t * (t * (t * 6 - 15) + 10)


def seg(f, a, b):
    return clamp((f - a) / max(1e-6, b - a))


def lerp(a, b, t):
    if isinstance(a, (tuple, list, Vector)):
        return Vector(a).lerp(Vector(b), t)
    return a + (b - a) * t


def V(*a):
    return Vector(a)


O = bpy.data.objects


def ob(n):
    return bpy.data.objects[n]


# ---- shared state helpers -----------------------------------------------------
def look(cam_loc, target, lens=50, fstop=4.0, roll=0.0):
    cam = ob("cam")
    cam.location = cam_loc
    d = (Vector(target) - Vector(cam_loc))
    q = d.to_track_quat("-Z", "Y")
    cam.rotation_euler = q.to_euler()
    if roll:
        cam.rotation_euler.rotate_axis("Z", math.radians(roll))
    cam.data.lens = lens
    cam.data.dof.focus_distance = d.length
    cam.data.dof.aperture_fstop = fstop


def set_can(name, **vals):
    for suf in ("_out", "_in"):
        m = bpy.data.materials[name + suf]
        for k, v in vals.items():
            set_val(m, k, v)


def show(names, on=True):
    for n in names:
        o = ob(n)
        o.hide_render = not on
        for c in o.children_recursive:
            c.hide_render = not on


def hide_all_props():
    show(["can1", "can2", "scissors", "bottle", "stream", "match", "flame_center", "jets",
          "flame_match", "fuel", "vapour", "bubbles", "pot", "stand",
          "steam0", "steam1", "steam2", "steam3"], False)
    ob("flame_light").data.energy = 0.0


def orient_x(d, up=V(0, 0, 1)):
    """Rotation matrix whose +X axis points along d."""
    x = Vector(d).normalized()
    if abs(x.dot(up)) > 0.98:
        up = V(0, 1, 0)
    y = up.cross(x).normalized()
    z = x.cross(y)
    return Matrix((x, y, z)).transposed().to_euler()


SC_TIP = 0.097  # pivot -> tip distance (closed)


def scissors_tip_at(tip, d, up=V(0, 0, 1), back=0.0, open_deg=0.0):
    sc = ob("scissors")
    d = Vector(d).normalized()
    sc.location = Vector(tip) - d * (SC_TIP + back)
    sc.rotation_euler = orient_x(d, up)
    set_scissors_open([ob("jawA"), ob("jawB")], open_deg)


def flipped_cup_pose(root, loc, rz=0.0, sxy=1.0):
    root.location = loc
    root.rotation_euler = (math.pi, 0, rz)
    root.scale = (sxy, sxy, 1)


def hole_world(root, i):
    a01 = (i + 0.5) / N_HOLES
    ang = a01 * 2 * math.pi - math.pi
    bpy.context.view_layer.update()
    p = Vector((HOLE_R * math.cos(ang), HOLE_R * math.sin(ang), HOLE_Z))
    n = Vector((math.cos(ang) * 0.75, math.sin(ang) * 0.75, -0.66))  # chime normal (local)
    mw = root.matrix_world
    return mw @ p, (mw.to_3x3() @ n).normalized()


def flame_flicker(o, base_scale, f, k=0.0):
    s = base_scale
    j = 1 + 0.07 * math.sin(f * 0.9 + k) + 0.05 * math.sin(f * 2.3 + 1.3 * k)
    o.scale = (s[0] * (1 + 0.04 * math.sin(f * 1.7 + k)), s[1] * (1 + 0.04 * math.cos(f * 1.5 + k)), s[2] * j)
    for m in o.data.materials:
        nd = m.node_tree.nodes.get("flick")
        if nd:
            nd.inputs["Location"].default_value = (0.1 * f, 0.0, -0.35 * f)


def stove_assembled(loc, rz=0.0):
    """Outer half upright (can2 cup) + inner holed half flipped inside it."""
    c2, c1 = ob("can2"), ob("can1")
    show(["can2", "can1"])
    ob("can2_body").hide_render = True
    ob("can1_body").hide_render = True
    for n in ("_tab", "_rivet"):
        ob("can1" + n).hide_render = True
        ob("can2" + n).hide_render = True
    c2.location = loc
    c2.rotation_euler = (0, 0, rz)
    c2.scale = (1, 1, 1)
    flipped_cup_pose(c1, Vector(loc) + V(0, 0, STOVE_TOP), rz, 0.985)
    set_can("can1", holes=N_HOLES, center_hole=1.0, cut_prog=0.0, cut_z=CUT_A)
    set_can("can2", notches=16, notch_top=CUT_B, cut_prog=0.0)


STOVE = STOVE_SPOT.copy()
STOVE_CENTER_HOLE = STOVE + V(0, 0, STOVE_TOP - 0.0095)
MAT_C = V(0.02, -0.02, MAT_Z)
CAN1_HOME = V(-0.055, 0.045, MAT_Z)
CAN2_HOME = V(0.045, -0.025, MAT_Z)


# =============================================================================
# shots: each returns (n_frames, setup(), frame(f))
# =============================================================================
def s01():
    """Intro: two cans + scissors on the cutting mat, mountains behind; slow push in."""
    def setup():
        hide_all_props()
        show(["can1", "can2", "scissors"])
        ob("can1").location = CAN1_HOME
        ob("can1").rotation_euler = (0, 0, math.radians(40))
        ob("can2").location = CAN2_HOME
        ob("can2").rotation_euler = (0, 0, math.radians(28))
        sc = ob("scissors")
        sc.location = MAT_C + V(0.11, 0.06, 0.0045)
        sc.rotation_euler = (0, 0, math.radians(200))
        set_scissors_open([ob("jawA"), ob("jawB")], 0)
        set_can("can1", cut_z=CUT_A)

    def frame(f):
        t = ease2(f / 74)
        cam = lerp(V(0.40, -0.62, 0.80), V(0.26, -0.40, 0.735), t)
        tgt = lerp(V(-0.01, 0.06, 0.70), V(-0.005, 0.02, 0.685), t)
        look(cam, tgt, lens=lerp(38, 44, t), fstop=5.6)
    return 75, setup, frame


def s02():
    """Scissors snip round can 2 while it turns; the can body lifts off the bottom cup."""
    def setup():
        hide_all_props()
        show(["can1", "can2", "scissors"])
        ob("can1").location = CAN1_HOME
        ob("can1").rotation_euler = (0, 0, math.radians(40))
        set_can("can2", cut_z=CUT_B, cut_prog=0.0)

    def frame(f):
        c2 = ob("can2")
        c2.location = CAN2_HOME
        turn = ease(seg(f, 4, 52))
        c2.rotation_euler = (0, 0, math.radians(44) + turn * 2 * math.pi)
        set_can("can2", cut_prog=clamp(turn * 1.02))
        # scissors fixed in space, horizontal, blades through the wall at cut height
        d = V(-math.cos(math.radians(25)), -math.sin(math.radians(25)), 0)
        wall = CAN2_HOME + V(0, 0, CUT_B) - d * 0.0332
        snip = 0.5 + 0.5 * math.cos(f * 2 * math.pi / 9)
        active = seg(f, 2, 6) * (1 - seg(f, 50, 56))
        enter = ease(seg(f, 0, 6))
        tip = wall + d * (0.018 * enter) + V(0, 0, 0.0012)
        retreat = ease(seg(f, 52, 66))
        tip = tip - d * 0.06 * retreat
        scissors_tip_at(tip, d, up=V(-d.y * 0.6, d.x * 0.6, 1.0), back=0.0, open_deg=4 + 22 * snip * active + 10 * retreat)
        # body lifts away, revealing the cut bottom cup
        lift = ease2(seg(f, 54, 74))
        ob("can2_body").location = V(0, 0, 0.05 * lift)
        ob("can2_tab").location = V(0.006, 0, 0.1196 + 0.05 * lift)
        ob("can2_rivet").location = V(0, 0, 0.1185 + 0.05 * lift)
        cam = lerp(V(0.20, -0.20, 0.76), V(0.17, -0.175, 0.745), ease(f / 74))
        look(cam, CAN2_HOME + V(0, 0, 0.032 + 0.012 * lift), lens=60, fstop=6.3)
    return 75, setup, frame


def s03():
    """Macro: the cut cup from can 1 turned upside down; scissor tip pokes the filler hole,
    then the first pinholes."""
    def setup():
        hide_all_props()
        show(["can1", "can2", "scissors"])
        for n in ("can1_body", "can1_tab", "can1_rivet", "can2_body", "can2_tab", "can2_rivet"):
            ob(n).hide_render = True
        ob("can2").location = MAT_C + V(0.075, 0.07, 0)
        ob("can2").rotation_euler = (0, 0, 0.4)
        set_can("can2", cut_prog=0.0)
        set_can("can1", cut_prog=0.0, cut_z=CUT_A, holes=0, center_hole=0)

    def frame(f):
        c1 = ob("can1")
        flipped_cup_pose(c1, MAT_C + V(-0.02, -0.01, CUT_A), rz=0.3)
        bpy.context.view_layer.update()
        ctr = c1.location + V(0, 0, -0.0098)  # bowl bottom (dome centre) after flip
        # centre poke 0..28, then holes 0..3 from 30..59
        if f < 30:
            p = ease(seg(f, 0, 12)) * (1 - ease(seg(f, 18, 28)))
            press = ease(seg(f, 10, 16)) * (1 - ease(seg(f, 18, 24)))
            tip = ctr + V(0, 0, 0.05 * (1 - p) + 0.004 - 0.006 * press)
            scissors_tip_at(tip, V(0.25, 0.25, -1).normalized(), up=V(1, -1, 0))
            set_can("can1", center_hole=1.0 if f >= 14 else 0.0, holes=0)
        else:
            k = (f - 30) / 7.0
            i = int(k)
            ph = k - i
            hp, hn = hole_world(c1, min(i, N_HOLES - 1))
            press = math.sin(math.pi * clamp(ph * 1.4))
            d = -hn
            tip = hp - d * (0.010 * (1 - press))
            scissors_tip_at(tip, d, up=V(0, 0, 1))
            set_can("can1", center_hole=1.0, holes=i + (1 if ph > 0.45 else 0))
        t = ease(f / 59)
        cam = c1.location + lerp(V(0.10, -0.16, 0.10), V(0.08, -0.14, 0.075), t)
        look(cam, c1.location + V(0, 0, -0.012), lens=75, fstop=8)
    return 60, setup, frame


def s04():
    """The ring of pinholes completes while the camera arcs round the cup."""
    def setup():
        s03()[1]()

    def frame(f):
        c1 = ob("can1")
        flipped_cup_pose(c1, MAT_C + V(-0.02, -0.01, CUT_A), rz=0.3 - ease(f / 59) * 1.2)
        bpy.context.view_layer.update()
        k = 4 + f * (N_HOLES - 4) / 52.0
        i = int(min(k, N_HOLES - 1))
        ph = k - int(k)
        hp, hn = hole_world(c1, i)
        press = math.sin(math.pi * clamp(ph * 1.4)) if f < 52 else 0.0
        out = ease(seg(f, 52, 59))
        d = -hn
        tip = hp - d * (0.008 * (1 - press) + 0.05 * out)
        scissors_tip_at(tip, d)
        set_can("can1", center_hole=1.0, holes=min(N_HOLES, int(k) + (1 if ph > 0.45 else 0)) if f < 52 else N_HOLES)
        a = math.radians(-60 + 35 * ease(f / 59))
        cam = c1.location + V(0.15 * math.cos(a), 0.15 * math.sin(a), 0.06)
        look(cam, c1.location + V(0, 0, -0.014), lens=70, fstop=8)
    return 60, setup, frame


def s05():
    """Snip V-notches round the rim of the outer half so the halves press together."""
    def setup():
        hide_all_props()
        show(["can1", "can2", "scissors"])
        for n in ("can1_body", "can1_tab", "can1_rivet", "can2_body", "can2_tab", "can2_rivet"):
            ob(n).hide_render = True
        flipped_cup_pose(ob("can1"), MAT_C + V(-0.07, 0.04, CUT_A), rz=0.3)
        set_can("can1", center_hole=1.0, holes=N_HOLES, cut_prog=0)
        set_can("can2", cut_prog=0.0, notch_top=CUT_B, notches=0)

    def frame(f):
        c2 = ob("can2")
        c2.location = MAT_C + V(0.02, -0.03, 0)
        rot = ease(seg(f, 0, 44)) * 2 * math.pi * (15.5 / 16)
        c2.rotation_euler = (0, 0, rot + 0.2)
        # notch k is cut when its angle passes the blades (fixed side of the cup)
        n = int(clamp(f / 42) * 16 + 0.5)
        set_can("can2", notches=n)
        d = V(-0.55, 0.75, -0.36).normalized()
        rim = c2.location + V(0, 0, CUT_B - 0.004) - V(d.x, d.y, 0).normalized() * 0.033
        snip = 0.5 + 0.5 * math.cos(f * 2 * math.pi / (42 / 16 * 1.0) * 0.5)
        tip = rim + d * 0.012
        scissors_tip_at(tip, d, up=V(0, 0, 1), open_deg=6 + 18 * snip)
        t = ease(f / 44)
        cam = c2.location + lerp(V(0.12, -0.17, 0.10), V(0.10, -0.15, 0.085), t)
        look(cam, c2.location + V(0, 0, 0.022), lens=65, fstop=7)
    return 45, setup, frame


def s06():
    """Assembly: the holed half, upside down, is pressed into the notched half."""
    def setup():
        hide_all_props()
        show(["can1", "can2"])
        for n in ("can1_body", "can1_tab", "can1_rivet", "can2_body", "can2_tab", "can2_rivet"):
            ob(n).hide_render = True
        set_can("can1", center_hole=1.0, holes=N_HOLES, cut_prog=0)
        set_can("can2", cut_prog=0.0, notch_top=CUT_B, notches=16)

    def frame(f):
        base = MAT_C + V(0.02, -0.03, 0)
        c2 = ob("can2")
        c2.location = base
        c2.rotation_euler = (0, 0, 0.2)
        drop = ease2(seg(f, 0, 26))
        press = ease(seg(f, 26, 36))
        z = lerp(0.12, STOVE_TOP + 0.006, drop) - 0.006 * press
        flipped_cup_pose(ob("can1"), base + V(0, 0, z), rz=0.3 + (1 - drop) * 0.8, sxy=0.985)
        # tiny squash on contact
        sq = math.sin(math.pi * seg(f, 28, 40)) * 0.015
        c2.scale = (1 + sq, 1 + sq, 1 - sq)
        t = ease(f / 44)
        cam = base + lerp(V(0.13, -0.20, 0.07), V(0.12, -0.17, 0.05), t)
        look(cam, base + V(0, 0, lerp(0.05, 0.022, drop)), lens=60, fstop=7)
    return 45, setup, frame


def s07():
    """Wide: finished stove on bare granite at the campsite, mountains behind. Crane down."""
    def setup():
        hide_all_props()
        stove_assembled(STOVE, 0.2)
        show(["can1", "can2"])
        for n in ("can1_body", "can1_tab", "can1_rivet", "can2_body", "can2_tab", "can2_rivet"):
            ob(n).hide_render = True
        # cans' leftover bodies stand on the table as set dressing
        show(["scissors"])
        sc = ob("scissors")
        sc.location = MAT_C + V(0.10, 0.02, 0.0045)
        sc.rotation_euler = (0, 0, math.radians(150))
        set_scissors_open([ob("jawA"), ob("jawB")], 0)

    def frame(f):
        t = ease2(f / 44)
        cam = lerp(V(1.25, -1.45, 0.62), V(0.90, -0.34, 0.16), t)
        tgt = lerp(V(0.35, 1.5, 0.62), STOVE + V(-0.02, 0.10, 0.05), t)
        look(cam, tgt, lens=lerp(22, 32, t), fstop=lerp(11, 5.6, t))
    return 45, setup, frame


def s08():
    """Fuel: the white squeeze bottle tips over and a thin stream runs into the filler hole."""
    def setup():
        hide_all_props()
        stove_assembled(STOVE, 0.2)
        show(["bottle", "stream"])
        set_val(bpy.data.materials["fuel_mat"], "glow", 0.0)

    def frame(f):
        b = ob("bottle")
        BS = 1.3                                   # bottle shown a bit larger so it reads clearly
        b.scale = (BS, BS, BS)
        tilt = ease2(seg(f, 0, 15)) * (1 - ease2(seg(f, 35, 44)))
        ang = math.radians(118) * tilt
        # standing beside the stove -> lifted and tipped with the nozzle over the filler hole
        tip_target = STOVE_CENTER_HOLE + V(-0.016, 0.0, 0.032)
        R = Matrix.Rotation(ang, 4, "Y")
        tip_local = R @ V(0, 0, 0.2155 * BS)
        pour_loc = tip_target - tip_local
        stand_loc = STOVE + V(-0.115, 0.035, 0.0)
        lift = math.sin(math.pi * clamp(tilt)) * 0.08
        b.rotation_euler = (0, ang, 0)
        b.location = lerp(stand_loc, pour_loc, tilt) + V(0, 0, lift)
        bpy.context.view_layer.update()
        nozzle = b.matrix_world @ V(0, 0, 0.2155)
        flow = seg(f, 15, 22)
        stop = seg(f, 31, 37)
        mid = (nozzle + STOVE_CENTER_HOLE) / 2 + V(0.004, 0, 0.006)
        lib.set_stream(ob("stream"), nozzle, mid, STOVE_CENTER_HOLE + V(0, 0, 0.001),
                       grow0=stop, grow1=max(stop + 0.001, flow))
        ob("stream").hide_render = flow <= 0.0 or stop >= 1.0
        t = ease(f / 44)
        cam = STOVE + lerp(V(0.30, -0.50, 0.20), V(0.27, -0.45, 0.18), t)
        look(cam, STOVE + V(-0.075, 0.01, 0.105), lens=36, fstop=8)
    return 45, setup, frame


def s09():
    """A match lights the fuel in the centre bowl."""
    def setup():
        hide_all_props()
        stove_assembled(STOVE, 0.2)
        show(["match", "flame_match", "flame_center"])
        ob("flame_light").location = STOVE_CENTER_HOLE + V(0, 0, 0.02)

    def frame(f):
        m = ob("match")
        down = ease2(seg(f, 0, 16)) * (1 - ease2(seg(f, 22, 40)))
        head = STOVE_CENTER_HOLE + V(0.004, -0.002, 0.004 + 0.07 * (1 - down))
        tilt = math.radians(35)
        m.rotation_euler = (0, -tilt, 0)
        # match head is at the root; stick extends along local -Z
        m.location = head
        mf = ob("flame_match")
        mf.location = head + V(0, 0, -0.002)
        mf.rotation_euler = (0, 0, 0)
        flame_flicker(mf, (0.020, 0.020, 0.030), f, 1.0)
        mf.hide_render = f > 38
        ign = ease(seg(f, 15, 30))
        fc = ob("flame_center")
        fc.location = STOVE_CENTER_HOLE
        flame_flicker(fc, (0.028 * ign + 1e-4, 0.028 * ign + 1e-4, 0.042 * ign + 1e-4), f, 0.0)
        fc.hide_render = ign <= 0
        ob("flame_light").data.energy = 0.25 + 0.6 * ign
        ob("flame_light").data.color = (1.0, 0.65, 0.35) if ign < 0.5 else (0.55, 0.62, 1.0)
        t = ease(f / 44)
        cam = STOVE + lerp(V(0.12, -0.17, 0.10), V(0.10, -0.15, 0.075), t)
        look(cam, STOVE + V(0, 0, 0.04), lens=55, fstop=6.3)
    return 45, setup, frame


CUT_AZ = math.radians(-75)  # cutaway faces this azimuth (towards the camera)


def add_cutaway():
    cut = bpy.data.objects.get("cutter")
    if cut is None:
        L, Z = 0.12, 0.10
        vs = [(x, y, z) for x in (0, L) for y in (-L, 0) for z in (-Z, Z)]
        fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        me = bpy.data.meshes.new("cutter")
        me.from_pydata(vs, [], fs)
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(me)
        bm.free()
        me.update()
        cut = bpy.data.objects.new("cutter", me)
        bpy.context.scene.collection.objects.link(cut)
        cm, t, p = lib.new_mat("cutface")
        p.inputs["Base Color"].default_value = (1.0, 0.62, 0.30, 1)
        p.inputs["Metallic"].default_value = 0.3
        p.inputs["Roughness"].default_value = 0.3
        p.inputs["Emission Color"].default_value = (1.0, 0.55, 0.2, 1)
        p.inputs["Emission Strength"].default_value = 2.0
        lib.assign(cut, cm)
    cut.hide_render = True
    cut.visible_camera = False
    cut.visible_shadow = False
    cut.visible_diffuse = cut.visible_glossy = cut.visible_transmission = False
    cut.location = STOVE
    cut.rotation_euler = (0, 0, CUT_AZ + math.radians(45))
    for n in ("can1_cup", "can2_cup", "fuel"):
        o = ob(n)
        if "cut" not in o.modifiers:
            bm = o.modifiers.new("cut", "BOOLEAN")
            bm.operation = "DIFFERENCE"
            bm.solver = "EXACT"
            bm.object = cut
            bm.material_mode = "TRANSFER"
            bm.use_hole_tolerant = True


def vapour_path(u, r0, ang):
    """u: 0..1 along the path; returns local (r, z) of a vapour puff: rises from the
    fuel, spreads under the dome to the chime and squirts out of a pinhole."""
    if u < 0.45:
        k = u / 0.45
        r = lerp(r0, 0.026, ease(k))
        z = lerp(0.012, 0.030, k)
    elif u < 0.75:
        k = (u - 0.45) / 0.30
        r = lerp(0.026, HOLE_R - 0.002, ease(k))
        z = lerp(0.030, STOVE_TOP - HOLE_Z - 0.0012, ease(k))
    else:
        k = (u - 0.75) / 0.25
        r = HOLE_R + 0.016 * k
        z = STOVE_TOP - HOLE_Z + 0.014 * k
    return r, z


def s10():
    """Working animation: quarter cutaway. The metal heats, the fuel boils and vapour
    travels under the dome and out through the pinholes."""
    rnd = random.Random(4)
    seeds = [(rnd.random(), rnd.uniform(0.014, 0.029), rnd.randrange(N_HOLES)) for _ in range(90)]
    bseeds = [(rnd.uniform(0, 6.28), rnd.uniform(0.022, 0.030), rnd.random()) for _ in range(36)]

    def setup():
        hide_all_props()
        stove_assembled(STOVE, 0.2)
        show(["flame_center", "fuel", "vapour", "bubbles", "jets"])
        ob("fuel").location = STOVE
        ob("fuel").rotation_euler = (0, 0, 0.2)
        ob("fuel").scale = (0.99, 0.99, 1.5)
        add_cutaway()
        ob("flame_light").location = STOVE_CENTER_HOLE + V(0, 0, 0.015)

    def frame(f):
        heat = ease(seg(f, 0, 40))
        set_can("can1", heat=0.16 * heat)
        set_can("can2", heat=0.08 * heat)
        set_val(bpy.data.materials["fuel_mat"], "glow", 0.5 + 1.2 * heat)
        fc = ob("flame_center")
        fc.location = STOVE_CENTER_HOLE
        flame_flicker(fc, (0.028, 0.028, 0.042), f)
        ob("flame_light").data.energy = 0.9
        ob("flame_light").data.color = (0.55, 0.62, 1.0)
        boil = ease(seg(f, 18, 45))
        for i, o in enumerate(ob("bubbles").children):
            a, r, ph = bseeds[i]
            u = (ph + f / 14.0) % 1.0
            o.location = STOVE + V(r * math.cos(a), r * math.sin(a), 0.004 + 0.007 * u)
            s = 0.0009 * boil * (0.5 + u)
            o.scale = (s, s, s)
        flow = ease(seg(f, 30, 60))
        for i, o in enumerate(ob("vapour").children):
            ph, r0, hole = seeds[i]
            u = (ph + f / 38.0) % 1.0
            ang = -((hole + 0.5) / N_HOLES * 2 * math.pi - math.pi) + 0.2
            r, z = vapour_path(u, r0, ang)
            o.location = STOVE + V(r * math.cos(ang), r * math.sin(ang), z)
            s = 0.0011 * flow * (1.0 - min(1.0, max(0, u - 0.72) / 0.12)) * (0.6 + 0.5 * ph)
            o.scale = (s, s, s)
        jet = ease(seg(f, 62, 89))
        lib.place_jets(list(ob("jets").children), STOVE, 0.2, max(jet, 1e-3) * 0.8, 0.8, 1.0, f * 0.3)
        ob("jets").hide_render = jet <= 0
        for j in ob("jets").children:
            j.hide_render = jet <= 0
        t = ease(f / 89)
        a = CUT_AZ + math.radians(lerp(-10, 12, t))
        r = lerp(0.20, 0.17, t)
        cam = STOVE + V(r * math.cos(a), r * math.sin(a), lerp(0.10, 0.085, t))
        look(cam, STOVE + V(0, 0, 0.024), lens=50, fstop=11)
    return 90, setup, frame


def s11():
    """Blue jets bloom from the ring of pinholes."""
    def setup():
        hide_all_props()
        stove_assembled(STOVE, 0.2)
        show(["flame_center", "jets"])
        ob("flame_light").location = STOVE + V(0, 0, STOVE_TOP + 0.01)
        set_can("can1", heat=0.12)
        set_can("can2", heat=0.06)

    def frame(f):
        bloom = ease2(seg(f, 0, 22))
        lib.place_jets(list(ob("jets").children), STOVE, 0.2, 0.8 + 0.25 * bloom, 1.0, 1.0, f * 0.3)
        fc = ob("flame_center")
        fc.location = STOVE_CENTER_HOLE
        flame_flicker(fc, (0.026, 0.026, 0.042 - 0.014 * bloom), f)
        ob("flame_light").data.energy = 1.2 + 1.5 * bloom
        ob("flame_light").data.color = (0.45, 0.6, 1.0)
        t = ease(f / 44)
        a = math.radians(-100 + 30 * t)
        r = lerp(0.20, 0.17, t)
        cam = STOVE + V(r * math.cos(a), r * math.sin(a), lerp(0.16, 0.12, t))
        look(cam, STOVE + V(0, 0, 0.04), lens=60, fstop=8)
    return 45, setup, frame


POT_Z = 0.066 + 0.0025


def pot_scene(f, pot_drop, stand_drop):
    pot, stand = ob("pot"), ob("stand")
    stand.location = STOVE + V(0, 0, 0.10 * (1 - stand_drop))
    stand.rotation_euler = (0, 0, 0.35)
    pot.location = STOVE + V(0, 0, POT_Z + 0.20 * (1 - pot_drop))
    pot.rotation_euler = (0, 0, 0.6)
    under = clamp(1 - (pot.location.z - STOVE.z - POT_Z) / 0.03)
    # jets spread out under the pot bottom
    lib.place_jets(list(ob("jets").children), STOVE, 0.2, 1.05, 1.0 - 0.35 * under, 1.0 + 0.9 * under, f * 0.3)


def s12():
    """A wire stand goes over the stove and a copper pot is set on it."""
    def setup():
        hide_all_props()
        stove_assembled(STOVE, 0.2)
        show(["flame_center", "jets", "pot", "stand"])
        ob("flame_light").location = STOVE + V(0, 0, STOVE_TOP + 0.01)
        set_can("can1", heat=0.12)

    def frame(f):
        pot_scene(f, ease2(seg(f, 14, 46)), ease2(seg(f, 0, 16)))
        fc = ob("flame_center")
        fc.location = STOVE_CENTER_HOLE
        flame_flicker(fc, (0.018, 0.018, 0.03), f)
        ob("flame_light").data.energy = 2.4
        ob("flame_light").data.color = (0.45, 0.6, 1.0)
        t = ease(f / 59)
        cam = STOVE + lerp(V(0.18, -0.36, 0.10), V(0.16, -0.32, 0.08), t)
        look(cam, STOVE + V(0, 0, lerp(0.10, 0.07, t)), lens=45, fstop=6.3)
    return 60, setup, frame


def s13():
    """Final: steam lifts off the pot; slow arc out to the mountain view."""
    def setup():
        s12()[1]()
        show(["steam0", "steam1", "steam2", "steam3"])

    def frame(f):
        pot_scene(f + 60, 1.0, 1.0)
        fc = ob("flame_center")
        fc.location = STOVE_CENTER_HOLE
        flame_flicker(fc, (0.018, 0.018, 0.03), f + 60)
        ob("flame_light").data.energy = 2.4
        t = ease2(f / 59)
        a = math.radians(lerp(-62, -78, t))
        r = lerp(0.42, 0.62, t)
        cam = STOVE + V(r * math.cos(a), r * math.sin(a), lerp(0.13, 0.20, t))
        tgt = STOVE + V(0, 0.05, lerp(0.10, 0.12, t))
        look(cam, tgt, lens=lerp(40, 34, t), fstop=lerp(5.6, 8, t))
        camloc = ob("cam").location
        lid = STOVE + V(0, 0, POT_Z + 0.142)
        for i in range(4):
            s = ob(f"steam{i}")
            off = V(0.03 * math.cos(i * 1.9), 0.03 * math.sin(i * 1.9), 0)
            s.location = lid + off + V(0, 0, 0.10 + 0.01 * i)
            d = camloc - s.location
            s.rotation_euler = (0, 0, math.atan2(d.y, d.x) - math.pi / 2)
            m = s.data.materials[0]
            m.node_tree.nodes["rise"].inputs["Location"].default_value = (i * 3.1, -0.012 * (f + 60) - i, 0)
            set_val(m, "amount", 0.45 + 0.1 * math.sin(f * 0.1 + i))
    return 60, setup, frame


SHOTS = {f"s{i:02d}": fn for i, fn in enumerate([s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13], 1)}


def render(name, scale=1.0, samples=32, step=1, frames=None, outdir=None, threads=0):
    bpy.ops.wm.open_mainfile(filepath=BASE)
    lib.setup_render(int(1080 * scale) // 2 * 2, int(1920 * scale) // 2 * 2, samples, threads)
    n, setup, frame = SHOTS[name]()
    setup()
    outdir = outdir or os.path.join(ROOT, "renders", "frames", name)
    os.makedirs(outdir, exist_ok=True)
    a, b = (0, n) if not frames else frames
    sc = bpy.context.scene
    for f in range(a, min(b, n), step):
        fp = os.path.join(outdir, f"{f:04d}.png")
        if os.path.exists(fp) and os.path.getsize(fp) > 0:
            continue
        t0 = time.time()
        sc.frame_set(f + 1)
        frame(f)
        sc.render.filepath = os.path.join(outdir, f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"[{name}] frame {f}/{n} {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[0] == "build":
        os.makedirs(BUILD, exist_ok=True)
        lib.build_all()
        bpy.ops.wm.save_as_mainfile(filepath=BASE)
        print("saved", BASE)
    elif args[0] == "render":
        name = args[1]
        kw = {}
        i = 2
        while i < len(args):
            k, v = args[i], args[i + 1]
            if k == "--scale":
                kw["scale"] = float(v)
            elif k == "--samples":
                kw["samples"] = int(v)
            elif k == "--step":
                kw["step"] = int(v)
            elif k == "--frames":
                a, b = v.split(":")
                kw["frames"] = (int(a), int(b))
            elif k == "--threads":
                kw["threads"] = int(v)
            elif k == "--out":
                kw["outdir"] = v
            i += 2
        render(name, **kw)
