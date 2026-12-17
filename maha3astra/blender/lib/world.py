"""The MAHA3ASTRA world on a Maharashtra national highway.

Layout (metres): highway along X at y in [-5, 5].  North (y > 0) of the road:
  crematorium x [-72, -14], yard x [0, 110] y [12, 112], gate at x 55.
South: cotton / soybean fields.  East (x 260..620): the highway shoulder where trucks wait.
States: "full" (business running), "barren" (empty plot), "setup" (plot + first lights).
"""
import math
import random

import bpy

from . import core as C
from . import look
from . import vehicles as VH
from . import decor

YARD = dict(x0=0.0, x1=110.0, y0=12.0, y1=112.0, gate_x=55.0, gate_w=11.0)

# parking slots: filled in this order (so 10, 18, 37, 50 read as the yard filling up)
SLOTS = []
for _row, _y in enumerate((44.0, 68.0, 92.0)):
    for _k in range(26):
        SLOTS.append((7.0 + _k * 3.75, _y, 180.0 if _row != 1 else 0.0))


def slot_order():
    """front row centre first, then outwards and backwards."""
    idx = list(range(len(SLOTS)))
    return sorted(idx, key=lambda i: (abs(SLOTS[i][0] - 55) > 26, i // 26, abs(SLOTS[i][0] - 55)))


ORDER = slot_order()


def _bar_array(name, start, end, h, spacing, mat, z0=1.0, r=0.025):
    """iron railing: one bar + array modifier along the segment."""
    sx, sy = start
    ex, ey = end
    L = math.hypot(ex - sx, ey - sy)
    ang = math.atan2(ey - sy, ex - sx)
    bar = C.cyl(name, r, r, h, (sx, sy, z0 + h / 2), mat, segs=6, rot=(0, 0, ang))
    md = bar.modifiers.new("arr", "ARRAY")
    md.use_relative_offset = False
    md.use_constant_offset = True
    md.constant_offset_displace = (spacing, 0, 0)
    md.count = max(1, int(L / spacing))
    # rails
    for z in (z0 + 0.08, z0 + h - 0.05):
        C.box(name + f"_rail{z:.1f}", (L, 0.05, 0.05), ((sx + ex) / 2, (sy + ey) / 2, z), mat, rot=(0, 0, ang))
    return bar


def tree(name, loc, h=6.0, crown=3.0, seed=0, col="2f4a26", trunk="4a3424", kind="round"):
    rnd = random.Random(seed)
    tm = C.mat("trunk_" + trunk, trunk, rough=0.9)
    lm = C.mat("leaf_" + col, col, rough=0.85)
    root = C.empty(name, loc)
    C.cyl(name + "_trunk", crown * 0.09, crown * 0.06, h * 0.6, (0, 0, h * 0.3), tm, parent=root, segs=8)
    n = 5 if kind == "round" else 8
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(0.2, 0.6) * crown
        s = crown * rnd.uniform(0.55, 0.8)
        C.sphere(name + f"_leaf{i}", s, (math.cos(a) * rr, math.sin(a) * rr, h * 0.62 + rnd.uniform(0, crown * 0.6)),
                 lm, parent=root, segs=10, rings=7, scale=(1, 1, 0.8 if kind == "round" else 0.55))
    return root


def lamp_post(name, loc, facing=0.0, h=8.0, on=True, light=True, energy=1800, arm=1.8):
    pm = C.mat("pole_grey", "6e7076", rough=0.5, metal=0.6)
    root = C.empty(name, loc, (0, 0, math.radians(facing)))
    C.cyl(name + "_pole", 0.12, 0.08, h, (0, 0, h / 2), pm, parent=root, segs=10)
    C.box(name + "_arm", (0.08, arm, 0.08), (0, -arm / 2, h - 0.1), pm, parent=root)
    C.box(name + "_head", (0.35, 0.7, 0.16), (0, -arm, h - 0.15), pm, parent=root, bevel=0.04)
    C.box(name + "_lens", (0.28, 0.6, 0.04), (0, -arm, h - 0.24), C.mat("sodium_%d" % on, "ffd08a",
          emit="ffb050", strength=25.0 if on else 0.0), parent=root)
    if light and on:
        li = look.spot(name + "_L", (0, 0, 0), (0, 0, -1), energy, "ffb766", size_deg=120, blend=0.8,
                       radius=0.3, shadow=False)
        li.parent = root
        li.location = (0, -arm, h - 0.35)
        li.rotation_euler = (0, 0, 0)
    return root


def flood_tower(name, loc, h=13.0, on=True, energy=90000, target=None):
    pm = C.mat("pole_grey", "6e7076", rough=0.5, metal=0.6)
    root = C.empty(name, loc)
    C.cyl(name + "_pole", 0.22, 0.14, h, (0, 0, h / 2), pm, parent=root, segs=12)
    C.box(name + "_frame", (2.4, 0.3, 1.2), (0, 0, h + 0.3), pm, parent=root)
    lm = C.mat("flood_%d" % on, "ffffff", emit="f4f8ff", strength=40.0 if on else 0.0, unique=True)
    for i in range(3):
        for j in range(2):
            C.box(name + f"_lamp{i}{j}", (0.7, 0.2, 0.5), (-0.8 + i * 0.8, -0.2, h + j * 0.55 + 0.05),
                  lm, parent=root, rot=(math.radians(-35), 0, 0))
    li = None
    if on:
        tgt = target or (loc[0], loc[1] - 12, 0)
        li = look.spot(name + "_L", (loc[0], loc[1] - 0.4, loc[2] + h), tgt, energy, "eef3ff", size_deg=125, blend=0.6,
                       radius=0.12, shadow=True)
    return root, lm, li


def cctv(name, loc, facing=0.0, h=5.0, blink_mat=None):
    pm = C.mat("pole_grey", "6e7076", rough=0.5, metal=0.6)
    root = C.empty(name, loc, (0, 0, math.radians(facing)))
    C.cyl(name + "_pole", 0.08, 0.06, h, (0, 0, h / 2), pm, parent=root, segs=8)
    C.box(name + "_arm", (0.06, 0.4, 0.06), (0, -0.2, h), pm, parent=root)
    body = C.box(name + "_cam", (0.22, 0.5, 0.22), (0, -0.45, h - 0.1), C.mat("cctv_white", "e8e8ea", rough=0.3),
                 parent=root, bevel=0.03, rot=(math.radians(-18), 0, 0))
    C.cyl(name + "_lens", 0.07, 0.07, 0.06, (0, -0.72, h - 0.18), C.mat("cctv_lens", "0a0a12", rough=0.05,
          metal=0.5), rot=(math.radians(90 - 18), 0, 0), parent=root, segs=12)
    C.box(name + "_hood", (0.28, 0.55, 0.03), (0, -0.48, h + 0.03), C.mat("cctv_white", "e8e8ea"), parent=root,
          rot=(math.radians(-18), 0, 0))
    C.sphere(name + "_led", 0.025, (0.07, -0.7, h - 0.06), blink_mat or C.mat("led_red", "ff2020", emit="ff1010",
             strength=12.0), parent=root, segs=8, rings=4)
    return root


def billboard(name, tex, w, h, loc, facing=0.0, pole_h=3.0, legs=2, lit=True, emit=0.0):
    pm = C.mat("pole_dark", "3c3e44", rough=0.5, metal=0.5)
    root = C.empty(name, loc, (0, 0, math.radians(facing)))
    for k in range(legs):
        x = (-w / 2 + 0.4) + k * (w - 0.8) / max(1, legs - 1) if legs > 1 else 0
        C.cyl(name + f"_leg{k}", 0.08, 0.08, pole_h + h, (x, 0.08, (pole_h + h) / 2), pm, parent=root, segs=8)
    C.box(name + "_back", (w + 0.1, 0.1, h + 0.1), (0, 0.06, pole_h + h / 2), pm, parent=root)
    C.decal(name + "_face", tex, w, h, (0, -0.005, pole_h + h / 2), parent=root, alpha=False, emit=emit)
    if lit:
        li = look.spot(name + "_L", (0, -1.4, pole_h - 0.3), (0, 0, pole_h + h / 2), 900, "fff0d0", size_deg=70,
                       shadow=False)
        li.parent = root
        li.location = (0, -1.4, pole_h - 0.3)
        li.rotation_euler = C.look_at_rot((0, -1.4, pole_h - 0.3), (0, 0, pole_h + h / 2))
    return root


def hills():
    hm = C.mat("hill", "252c40", rough=1.0)
    rnd = random.Random(5)
    for i in range(16):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(1300, 1900)
        r = rnd.uniform(120, 260)
        h = rnd.uniform(28, 60)
        # Deccan mesa: flat top, steep sides
        C.cyl(f"mesa{i}", r, r * 0.55, h, (math.cos(a) * d + 150, math.sin(a) * d, h / 2 - 5), hm, segs=9,
              smooth=False, scale=(1.0, rnd.uniform(0.5, 1.2), 1))


def highway(x0=-450, x1=950, lamps=True, poles=True):
    asph = C.mat("asphalt", "2b2c30", rough=0.75)
    shoulder = C.mat("shoulder", "6f6150", rough=0.95)
    white = C.mat("paint_white", "eeeeea", rough=0.6, emit="ffffff", strength=0.05)
    yel = C.mat("paint_yellow", "e8c02a", rough=0.6)
    L = x1 - x0
    xm = (x0 + x1) / 2
    C.box("road", (L, 10.0, 0.06), (xm, 0, 0.03), asph)
    for sgn in (1, -1):
        C.box(f"shoulder{sgn}", (L, 3.0, 0.04), (xm, sgn * 6.5, 0.02), shoulder)
        C.box(f"edge{sgn}", (L, 0.15, 0.02), (xm, sgn * 4.6, 0.065), yel)
    d = C.box("dash", (3.0, 0.15, 0.02), (x0 + 2, 0, 0.065), white)
    md = d.modifiers.new("arr", "ARRAY")
    md.use_relative_offset = False
    md.use_constant_offset = True
    md.constant_offset_displace = (9.0, 0, 0)
    md.count = int(L / 9)
    if poles:  # concrete electricity poles + wires, south side
        pm = C.mat("concrete", "8e8a82", rough=0.9)
        wm = C.mat("wire", "111111", rough=0.6)
        xs = list(range(-300, 760, 45))
        for x in xs:
            C.box(f"epole{x}", (0.25, 0.25, 9.5), (x, -9.0, 4.75), pm)
            C.box(f"ecross{x}", (1.6, 0.12, 0.12), (x, -9.0, 9.0), pm)
        for k in (-0.7, 0.0, 0.7):
            C.box(f"wire{k}", (xs[-1] - xs[0], 0.02, 0.02), ((xs[0] + xs[-1]) / 2, -9.0 + k * 0.0, 9.1 + k * 0.1), wm)


def ground(state):
    dirt = C.mat("dirt", "6a5c44", rough=1.0)
    C.ground_plane("land", 4000, 4000, (150, 0, -0.01), dirt)
    soy = C.mat("field_soy", tex="field_soy.png", rough=0.95)
    cot = C.mat("field_cotton", tex="field_cotton.png", rough=0.95)
    for i, (x, w) in enumerate(((-300, 260), (-20, 280), (300, 320), (650, 380))):
        C.ground_plane(f"field{i}", w, 140, (x, -88, 0.0), soy if i % 2 else cot, uv_scale=w / 30)
    # rough grass verge along the road
    C.ground_plane("verge_n", 1400, 7, (250, 11.5, 0.005), C.mat("verge", "4e5534", rough=1.0))


def crematorium():
    wall = C.mat("whitewash", "e6e1d4", rough=0.9)
    trim = C.mat("saffron_trim", "e0802a", rough=0.7)
    x0, x1, y0, y1 = -72, -14, 12, 60
    h = 2.2
    for (a, b, c, d) in ((x0, y0, -45.5, y0), (-34.5, y0, x1, y0), (x1, y0, x1, y1), (x0, y1, x1, y1), (x0, y0, x0, y1)):
        L = math.hypot(c - a, d - b)
        ang = math.atan2(d - b, c - a)
        C.box(f"cwall_{a}_{b}_{c}", (L, 0.3, h), ((a + c) / 2, (b + d) / 2, h / 2), wall, rot=(0, 0, ang))
        C.box(f"ctrim_{a}_{b}_{c}", (L, 0.36, 0.12), ((a + c) / 2, (b + d) / 2, h + 0.03), trim, rot=(0, 0, ang))
    # arched gate with sign
    for sx in (-45.5, -34.5):
        C.box(f"cgp{sx}", (0.7, 0.7, 3.6), (sx, y0, 1.8), wall, bevel=0.04)
    C.box("cgate_top", (11.7, 0.6, 0.9), (-40, y0, 4.0), wall, bevel=0.05)
    C.decal("sign_smashan", "sign_smashan.png", 5.0, 1.55, (-40, y0 - 0.32, 4.0), alpha=False)
    # pyre shed: platform + 4 pillars + tin roof
    C.box("pyre_base", (7, 5, 0.6), (-52, 38, 0.3), C.mat("stone", "8a857c", rough=0.95))
    for (px, py) in ((-55, 36), (-49, 36), (-55, 40.5), (-49, 40.5)):
        C.box(f"pyre_p{px}{py}", (0.3, 0.3, 4.2), (px, py, 2.4), wall)
    C.box("pyre_roof", (8, 6.5, 0.15), (-52, 38.2, 4.6), C.mat("tin", "7f8a8e", rough=0.4, metal=0.7),
          rot=(math.radians(8), 0, 0))
    # small Mahadev shrine: plinth + cube + stepped shikhar + saffron flag
    C.box("shrine_base", (3.4, 3.4, 0.6), (-26, 30, 0.3), wall)
    C.box("shrine_cell", (2.6, 2.6, 2.4), (-26, 30, 1.8), wall)
    C.box("shrine_door", (0.9, 0.05, 1.5), (-26, 28.68, 1.35), C.mat("shrine_dark", "2a1a10"))
    for i in range(4):
        s = 2.4 - i * 0.5
        C.box(f"shikhar{i}", (s, s, 0.7), (-26, 30, 3.35 + i * 0.68), wall, bevel=0.1)
    C.cyl("kalash", 0.2, 0.05, 0.5, (-26, 30, 6.2), C.mat("brass", "caa349", rough=0.3, metal=0.9))
    C.cyl("flagpole", 0.03, 0.03, 2.0, (-26, 30, 7.2), C.mat("pole_dark", "3c3e44"))
    flag = C.cyl("flag", 0.0, 0.5, 0.9, (-25.6, 30, 7.9), C.mat("flag_saffron", "f08a1c", rough=0.8),
                 rot=(0, math.radians(90), 0), segs=3, scale=(0.6, 0.05, 1))
    look.point("shrine_lamp", (-26, 28.2, 2.2), 80, "ffa040")
    for i, (x, y) in enumerate(((-64, 22), (-60, 52), (-30, 50), (-20, 20), (-45, 25), (-68, 44))):
        tree(f"ctree{i}", (x, y, 0), h=rnd_h(i), crown=3.6, seed=i, col="263f22", kind="banyan")
    # bush in the foreground of the opening shot
    for i in range(6):
        C.sphere(f"cbush{i}", 1.4, (-60 + i * 7, 8.5, 0.6), C.mat("bush", "2c4a26", rough=0.9),
                 scale=(1.3, 1.0, 0.8), segs=10, rings=6)


def rnd_h(i):
    return 7 + (i * 37 % 5)


def yard(state="full", trucks=50, lights_on=True, truck_lights=False, extra_skip=(), f0=0, f1=1):
    Y = YARD
    x0, x1, y0, y1, gx, gw = Y["x0"], Y["x1"], Y["y0"], Y["y1"], Y["gate_x"], Y["gate_w"]
    objs = {}
    if state == "full":
        gtex = C.mat("ground_yard", tex="ground_yard.png", rough=0.95)
    else:
        gtex = C.mat("ground_barren", tex="ground_barren.png", rough=0.97)
    C.ground_plane("yard_ground", x1 - x0 + 6, y1 - y0 + 6, ((x0 + x1) / 2, (y0 + y1) / 2, 0.012), gtex,
                   uv_scale=2.2)
    C.ground_plane("apron", gw + 2, 8, (gx, 8.5, 0.015), C.mat("apron", "3a3834", rough=0.85))
    if state == "barren":
        # a few broken fence posts + scrub
        pm = C.mat("oldwood", "5a4a3a", rough=0.95)
        for i in range(18):
            C.box(f"oldpost{i}", (0.15, 0.15, 1.2), (x0 + i * 6.3, y0, 0.6), pm,
                  rot=(0, math.radians((i * 13 % 9) - 4), 0))
        sm = C.mat("scrub", "3c4a2a", rough=1.0)
        rnd = random.Random(3)
        for i in range(30):
            C.sphere(f"scrub{i}", rnd.uniform(0.4, 0.9), (rnd.uniform(x0, x1), rnd.uniform(y0, y1), 0.2), sm,
                     scale=(1.2, 1.0, 0.6), segs=8, rings=5)
        return objs
    if state == "setup":  # barren plot, first two sheds + the two floodlights
        pm = C.mat("oldwood", "5a4a3a", rough=0.95)
        for i in range(18):
            C.box(f"oldpost{i}", (0.15, 0.15, 1.2), (x0 + i * 6.3, y0, 0.6), pm)
        objs["floods"] = [flood_tower(f"flood{i}", (fx, fy, 0), on=True, target=(fx + (12 if i == 0 else -12), fy - 8, 0))
                          for i, (fx, fy) in enumerate(((22, 56), (88, 80)))]
        office(objs, (68, 19.5, 0), lights_on)
        chai_stall(objs, (96, 21, 0), lights_on)
        return objs
    # compound: plinth wall + iron railing
    wall = C.mat("yard_wall", "c9c2b0", rough=0.9)
    iron = C.mat("iron", "2e3238", rough=0.45, metal=0.7)
    segs = [((x0, y0), (gx - gw / 2, y0)), ((gx + gw / 2, y0), (x1, y0)), ((x1, y0), (x1, y1)),
            ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    band = C.mat("wall_band", "e8781a", rough=0.8)
    band2 = C.mat("wall_band2", "1f3f8a", rough=0.8)
    runs = []
    flag_i = 0
    for i, (a, b) in enumerate(segs):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        C.box(f"ywall{i}", (L, 0.35, 0.9), (mid[0], mid[1], 0.45), wall, rot=(0, 0, ang))
        # painted saffron + navy bands on the plinth wall
        C.box(f"yband{i}", (L, 0.37, 0.14), (mid[0], mid[1], 0.74), band, rot=(0, 0, ang))
        C.box(f"yband2_{i}", (L, 0.37, 0.05), (mid[0], mid[1], 0.62), band2, rot=(0, 0, ang))
        _bar_array(f"yrail{i}", a, b, 1.5, 0.22, iron, z0=0.9)
        # pillars every ~12 m, each with a saffron cap; bhagwa flags on alternate pillars
        n = max(1, int(L / 12))
        prev = None
        for k in range(n + 1):
            px = a[0] + (b[0] - a[0]) * k / n
            py = a[1] + (b[1] - a[1]) * k / n
            C.box(f"ypil{i}_{k}", (0.5, 0.5, 2.6), (px, py, 1.3), wall)
            C.box(f"ypcap{i}_{k}", (0.62, 0.62, 0.14), (px, py, 2.67), band, bevel=0.02)
            if flag_i % 2 == 0:
                decor.bhagwa(f"yflag{i}_{k}", (px, py, 2.74), h=3.2, size=0.9, f0=f0, f1=f1, seed=flag_i,
                             heading=math.degrees(ang) + 90)
            flag_i += 1
            if prev is not None:
                runs.append(((prev[0], prev[1], 2.62), (px, py, 2.62)))
            prev = (px, py)
    # saffron pennant bunting along the whole compound
    decor.bunting("yard_bunting", runs)
    # festive bulbs along the front (road side) wall
    if lights_on:
        for j, (a, b) in enumerate(runs):
            if abs(a[1] - y0) < 0.1 and abs(b[1] - y0) < 0.1:
                decor.string_lights(f"ybulbs{j}", (a[0], a[1] - 0.05, 2.5), (b[0], b[1] - 0.05, 2.5), sag=0.5)
    # gate pillars with saffron caps + lamps
    for sx in (gx - gw / 2, gx + gw / 2):
        C.box(f"gpil{sx}", (0.9, 0.9, 3.2), (sx, y0, 1.6), C.mat("gate_cream", "efe6cc", rough=0.8), bevel=0.04)
        C.box(f"gcap{sx}", (1.1, 1.1, 0.3), (sx, y0, 3.35), C.mat("saffron_trim", "e0802a", rough=0.7), bevel=0.05)
        C.sphere(f"glamp{sx}", 0.28, (sx, y0, 3.8), C.mat("globe", "fff4d8", emit="ffd890",
                 strength=18.0 if lights_on else 0.0))
        if lights_on:
            look.point(f"glampL{sx}", (sx, y0 - 0.6, 3.8), 900, "ffc070", radius=0.3)
    # open gate leaves
    for side in (1, -1):
        leaf = C.empty(f"gateleaf{side}", (gx + side * gw / 2, y0, 0), (0, 0, math.radians(side * -100)))
        for k in range(12):
            C.cyl(f"gbar{side}{k}", 0.025, 0.025, 1.9, (-side * (0.3 + k * 0.4), 0, 1.15), iron, parent=leaf, segs=6)
        for z in (0.3, 1.0, 2.0):
            C.box(f"grail{side}{z}", (4.9, 0.06, 0.07), (-side * 2.5, 0, z), iron, parent=leaf)
    # decorative gate arch: columns, board both sides, torans, bulbs, flags; rangoli + pots at the gate
    cream = C.mat("gate_cream", "efe6cc", rough=0.8)
    for sx in (gx - gw / 2 - 1.1, gx + gw / 2 + 1.1):
        C.box(f"arch_col{sx}", (0.7, 0.7, 6.4), (sx, y0 - 0.2, 3.2), cream, bevel=0.03)
        C.box(f"arch_colband{sx}", (0.74, 0.74, 0.25), (sx, y0 - 0.2, 1.2), band)
        C.box(f"arch_colcap{sx}", (0.95, 0.95, 0.3), (sx, y0 - 0.2, 6.55), band, bevel=0.04)
        decor.bhagwa(f"arch_flag{sx}", (sx, y0 - 0.2, 6.7), h=3.4, size=1.25, f0=f0, f1=f1, seed=int(sx))
        decor.pot_plant(f"gpot{sx}a", (sx + (1.3 if sx > gx else -1.3), y0 - 1.3, 0))
        decor.pot_plant(f"gpot{sx}b", (sx + (1.3 if sx > gx else -1.3), y0 + 1.0, 0))
    aw = gw + 2.9
    C.box("arch_beam", (aw, 0.5, 1.5), (gx, y0 - 0.2, 5.75), cream, bevel=0.03)
    C.decal("arch_board_f", "gate_arch.png", aw - 0.5, (aw - 0.5) * 520 / 3600, (gx, y0 - 0.47, 5.75),
            alpha=False, emit=0.35 if lights_on else 0.0)
    C.decal("arch_board_b", "gate_arch.png", aw - 0.5, (aw - 0.5) * 520 / 3600, (gx, y0 + 0.07, 5.75),
            rot=(0, 0, math.pi), alpha=False, emit=0.35 if lights_on else 0.0)
    for side, yy in ((-1, y0 - 0.5), (1, y0 + 0.1)):
        decor.toran(f"arch_toran{side}", (gx - aw / 2 + 0.4, yy, 4.95), (gx + aw / 2 - 0.4, yy, 4.95), sag=0.55)
    if lights_on:
        decor.string_lights("arch_bulbs", (gx - aw / 2, y0 - 0.5, 6.55), (gx + aw / 2, y0 - 0.5, 6.55), spacing=0.35,
                            sag=0.0)
        look.point("arch_glow", (gx, y0 - 2.0, 5.0), 600, "ffb060", radius=0.6)
    C.ground_plane("rangoli", 2.2, 2.2, (gx - gw / 2 - 3.2, y0 + 2.4, 0.03),
                   C.mat("rangoli", tex="rangoli.png", alpha=True, rough=0.9))
    # MAHA3ASTRA parking signboard facing the road
    objs["sign"] = billboard("yard_sign", "sign_parking.png", 7.2, 3.0, (35, 9.0, 0), 0.0, pole_h=2.6, legs=2,
                             lit=lights_on, emit=0.35 if lights_on else 0.0)
    # floodlight towers
    objs["floods"] = []
    for i, (fx, fy) in enumerate(((22, 56), (88, 80))):
        objs["floods"].append(flood_tower(f"flood{i}", (fx, fy, 0), on=lights_on,
                                          target=(fx + (12 if i == 0 else -12), fy - 8, 0)))
    # CCTV at 4 corners
    objs["cctv"] = []
    for i, (cx, cy, f) in enumerate(((x0 + 1.5, y0 + 1.5, 135), (x1 - 1.5, y0 + 1.5, -135), (x1 - 1.5, y1 - 1.5, -45),
                                     (x0 + 1.5, y1 - 1.5, 45))):
        objs["cctv"].append(cctv(f"cctv{i}", (cx, cy, 0), f))
    # office cabin near the gate
    office(objs, (68, 19.5, 0), lights_on)
    # tea stall
    chai_stall(objs, (96, 21, 0), lights_on)
    # yard lamps along the front wall
    for i, x in enumerate((10, 30, 80, 100)):
        lamp_post(f"ylamp{i}", (x, y0 + 1.2, 0), facing=180, h=7.0, on=lights_on, energy=1400, arm=1.2)
    # parked trucks
    objs["parked"] = []
    for n, si in enumerate(ORDER[:trucks]):
        if si in extra_skip:
            continue
        x, y, hd = SLOTS[si]
        objs["parked"].append(VH.instance((si * 7 + 3) % len(VH.FLEET), (x, y, 0), hd, f"park{si}",
                                          lights_on=truck_lights))
    return objs


def office(objs, loc, lights_on=True):
    x, y, z = loc
    wm = C.mat("office_wall", "f1e9d2", rough=0.85)
    C.box("office", (5.0, 3.6, 3.0), (x, y, 1.5), wm, bevel=0.03)
    C.box("office_roof", (5.6, 4.2, 0.2), (x, y, 3.1), C.mat("roof_blue", "2d4f8a", rough=0.6))
    C.box("office_door", (1.0, 0.05, 2.1), (x - 1.3, y - 1.81, 1.05), C.mat("door_blue", "28487e", rough=0.5))
    C.box("office_win", (1.5, 0.05, 1.0), (x + 1.0, y - 1.81, 1.7), C.mat("win_glow", "ffe7b0", emit="ffd890",
          strength=4.0 if lights_on else 0.0))
    C.decal("office_sign", "sign_office.png", 3.4, 1.0, (x, y - 1.83, 2.65), alpha=False)
    if lights_on:
        look.point("office_bulb", (x - 1.3, y - 2.3, 2.5), 250, "ffd090")


def chai_stall(objs, loc, lights_on=True):
    x, y, _ = loc
    wood = C.mat("stall_wood", "8a5a32", rough=0.85)
    tin = C.mat("tin", "7f8a8e", rough=0.4, metal=0.7)
    root = C.empty("chai", loc)
    for (px, py) in ((-3, -2), (3, -2), (-3, 2), (3, 2)):
        C.cyl(f"chai_post{px}{py}", 0.07, 0.07, 3.0, (px, py, 1.5), wood, parent=root, segs=8)
    C.box("chai_roof", (6.8, 5.0, 0.1), (0, 0, 3.05), tin, parent=root, rot=(math.radians(-6), 0, 0))
    # striped awning edge (Maharashtra tea stalls)
    for k in range(14):
        C.box(f"chai_aw{k}", (0.5, 0.05, 0.45), (-3.25 + k * 0.5, -2.55, 2.75),
              C.mat("aw_red" if k % 2 else "aw_yel", "c8323a" if k % 2 else "f2c230", rough=0.8), parent=root)
    # "राजूचा ढाबा" (Raju's dhaba) board
    C.decal("chai_sign", "sign_dhaba.png", 3.6, 1.14, (0, -2.6, 3.6), parent=root, alpha=False,
            emit=0.4 if lights_on else 0.0)
    C.box("chai_signback", (3.7, 0.08, 1.2), (0, -2.54, 3.6), wood, parent=root)
    # strips of chips packets hanging from the awning beam and the roof (generic, unbranded)
    for k, (sx, sy, top) in enumerate(((-2.72, -2.5, 2.52), (-2.42, -2.5, 2.52), (2.42, -2.5, 2.52),
                                       (2.72, -2.5, 2.52), (-1.95, 0.15, 2.9), (-1.65, 0.15, 2.9),
                                       (1.7, 0.15, 2.9))):
        h = 1.45 if sy < 0 else 1.25
        C.decal(f"chips{k}", f"chips_{k % 3}.png", 0.19, h,
                (sx, sy, top - h / 2), rot=(0, 0, math.radians((k * 37 % 11) - 5)), parent=root)
        C.cyl(f"chips_hook{k}", 0.006, 0.006, 0.12, (sx, sy, top + 0.04), tin, parent=root, segs=6)
    # second board inside, behind the counter (reads in the low shots)
    C.box("chai_backwall", (4.6, 0.08, 1.5), (0, 2.05, 1.85), C.mat("dhaba_wall", "e8d9b8", rough=0.9), parent=root)
    C.decal("chai_sign_in", "sign_dhaba.png", 2.4, 0.76, (0, 2.0, 2.05), parent=root, alpha=False,
            emit=0.25 if lights_on else 0.0)
    for k in range(9):  # marigold toran above the inner board
        C.sphere(f"chai_toran{k}", 0.06, (-1.2 + k * 0.3, 1.98, 2.55 - 0.08 * math.sin(k / 8 * math.pi)),
                 C.mat("marigold", "f29a12", rough=0.8), parent=root, segs=8, rings=5)
    # chocolate display on the counter
    C.box("choco_stand", (0.62, 0.32, 0.2), (1.82, 0.42, 1.16), C.mat("choco_stand", "c9c2b4", rough=0.5),
          parent=root)
    C.decal("choco_rack", "choco_rack.png", 0.5, 0.62, (1.82, 0.3, 1.52), rot=(math.radians(-18), 0, 0),
            parent=root)
    C.box("choco_back", (0.54, 0.03, 0.66), (1.82, 0.33, 1.52), C.mat("choco_stand", "c9c2b4"), parent=root,
          rot=(math.radians(-18), 0, 0))
    # two toffee jars
    for j, jx in enumerate((-1.75, -1.45)):
        C.cyl(f"jar{j}", 0.1, 0.1, 0.22, (jx, 0.3, 1.17), C.mat("jar_glass", "d8eef0", rough=0.05, spec=0.9),
              parent=root, segs=14)
        C.cyl(f"jar_lid{j}", 0.105, 0.105, 0.04, (jx, 0.3, 1.3), C.mat("jar_lid", "d23a2a" if j else "2a7ad2",
              rough=0.4), parent=root, segs=14)
    C.box("chai_counter", (4.2, 1.0, 1.0), (0, 0.6, 0.5), wood, parent=root, bevel=0.03)
    C.box("chai_top", (4.4, 1.15, 0.06), (0, 0.6, 1.03), C.mat("steel", "b8bcc2", rough=0.3, metal=0.8), parent=root)
    C.box("chai_stove", (0.6, 0.5, 0.25), (-0.9, 0.6, 1.18), C.mat("stove", "3a3a3a", rough=0.5), parent=root)
    C.cyl("chai_flame", 0.14, 0.04, 0.08, (-0.9, 0.6, 1.33), C.mat("flame", "4a7aff", emit="3a6aff", strength=20),
          parent=root, segs=12)
    C.cyl("chai_pot", 0.22, 0.2, 0.3, (-0.9, 0.6, 1.5), C.mat("steel", "b8bcc2", rough=0.3, metal=0.8), parent=root,
          segs=18)
    C.sphere("chai_kettle", 0.18, (0.4, 0.6, 1.22), C.mat("brass", "caa349", rough=0.3, metal=0.9), parent=root,
             scale=(1, 1, 0.9))
    C.cyl("chai_tawa", 0.28, 0.28, 0.03, (1.3, 0.6, 1.2), C.mat("tawa", "202020", rough=0.4, metal=0.5), parent=root,
          segs=18)
    for k in range(6):
        C.cyl(f"chai_glass{k}", 0.035, 0.03, 0.09, (-0.2 + k * 0.1, 0.25, 1.1), C.mat("chai_glass", "c89a5a",
              rough=0.1), parent=root, segs=8)
    for k in range(3):
        C.cyl(f"chai_drum{k}", 0.32, 0.32, 0.9, (2.5 + (k % 2) * 0.1, 1.2 - k * 0.75, 0.45),
              C.mat("drum_blue", "1f5fbf", rough=0.4), parent=root, segs=16)
    C.box("chai_bench", (3.2, 0.5, 0.08), (-0.2, -1.4, 0.5), wood, parent=root)
    for bx in (-1.6, 1.2):
        C.box(f"chai_bleg{bx}", (0.08, 0.4, 0.5), (bx, -1.4, 0.25), wood, parent=root)
    # string lights
    bulb = C.mat("bulb_warm", "ffd28a", emit="ffb84a", strength=14.0 if lights_on else 0.0)
    for k in range(12):
        C.sphere(f"chai_bulb{k}", 0.05, (-3 + k * 0.55, -2.58, 2.48 - 0.12 * math.sin(k / 11 * math.pi)), bulb,
                 parent=root, segs=8, rings=4)
    if lights_on:
        li = look.point("chai_light", (0, -0.2, 2.3), 650, "ffc27a", radius=0.4, shadow=True)
        li.parent = root
        li.location = (0, -0.2, 2.3)
    objs["chai"] = root
    return root


def roadside_trees():
    rnd = random.Random(9)
    xs = [-140, -110, -95, -85, 125, 150, 175, 205, 230, 690, 720]
    for i, x in enumerate(xs):
        tree(f"rtree{i}", (x + rnd.uniform(-4, 4), 14 + rnd.uniform(0, 6), 0), h=rnd.uniform(6, 9), crown=3.2,
             seed=i + 40, col="2b4524")
    for i, x in enumerate(range(-200, 760, 55)):
        tree(f"stree{i}", (x + rnd.uniform(-8, 8), -16 - rnd.uniform(0, 4), 0), h=rnd.uniform(6, 8), crown=3.0,
             seed=i + 90, col="2a4322")


def highway_signs():
    billboard("noentry", "sign_noentry.png", 3.6, 2.2, (262, 8.5, 0), facing=-90 + 90, pole_h=2.4, legs=1, lit=True,
              emit=0.25)
    billboard("nh_board", "sign_highway.png", 5.0, 2.5, (-150, -9.0, 0), facing=180, pole_h=4.0, legs=2,
              lit=False)


def build(state="full", trucks=50, lights_on=True, truck_lights=False, night=True, highway_lamps=True,
          extra_skip=(), f0=0, f1=1, ghat_active=True, crowd=True, scenery=True):
    if night:
        look.night_rig()
    else:
        look.dawn_rig()
    ground(state)
    highway()
    hills()
    from . import ghat
    if ghat_active:
        ghat.build(f0, f1, lights=True, crowd=crowd)
    else:
        ghat.architecture(lights=True)
    roadside_trees()
    highway_signs()
    if scenery:
        from . import landscape
        landscape.build(f0, f1, night)
    objs = yard(state, trucks, lights_on, truck_lights, extra_skip, f0, f1)
    if highway_lamps:
        for i, x in enumerate((-110, -60, -5, 115, 160, 255, 330, 410, 490, 570)):
            lamp_post(f"hlamp{i}", (x, 8.0, 0), facing=0, h=8.5, on=True, energy=2200, arm=2.0)
    return objs
