"""Indian commercial trucks (4 cab families x 3 body types) + Maharashtra Police SUV.

Local frame: vehicle front = +Y, origin on the ground at the vehicle centre.
Cab families are generic designs in the spirit of Indian fleets (no maker logos):
  lpt     - classic rounded-nose cab, tall vertical grille, twin round lamps
  comet   - flat-front two-tone cab, horizontal chrome grille, rectangular lamps
  modern  - tall modern cab, big windscreen, wind deflector, slim lamps
  compact - short light-commercial cab, rounded roof, single round lamps
"""
import math

import bpy
from mathutils import Vector

from . import core as C

PI = math.pi


class Vehicle:
    def __init__(self, root):
        self.root = root
        self.wheels = []
        self.wheel_r = 0.52
        self.tarp = None
        self.beacons = []
        self.head_mat = None


def _wheel(name, parent, x, y, r, w, hub_col, dual=False):
    piv = C.empty(name, (x, y, r), parent=parent)
    tyre = C.mat("tyre", "1b1b1d", rough=0.85)
    hub = C.mat("hub_" + hub_col, hub_col, rough=0.35, metal=0.5)
    ww = w * (2.0 if dual else 1.0)
    C.cyl(name + "_t", r, r, ww, (0, 0, 0), tyre, rot=(0, PI / 2, 0), parent=piv, segs=28, bevel=0.06)
    side = 1 if x > 0 else -1
    C.cyl(name + "_h", r * 0.55, r * 0.55, ww + 0.02, (0, 0, 0), hub, rot=(0, PI / 2, 0), parent=piv, segs=20)
    C.cyl(name + "_c", r * 0.2, r * 0.16, 0.06, (side * (ww / 2 + 0.03), 0, 0), C.mat("chrome", "d8d8dc",
          rough=0.15, metal=1.0), rot=(0, PI / 2 * side, 0), parent=piv, segs=12)
    # a few lug nuts so the rotation reads
    for i in range(5):
        a = i * 2 * PI / 5
        C.sphere(name + f"_n{i}", 0.035, (side * (ww / 2 + 0.012), math.cos(a) * r * 0.38, math.sin(a) * r * 0.38),
                 C.mat("lug", "a0a0a0", rough=0.3, metal=1.0), parent=piv, segs=8, rings=4)
    return piv


def truck(name, model="lpt", cab="1f4fa0", body="open", body_tex="body_orange", tarp=True,
          tarp_col=None, plate=0, container_tex="container_cream", hub="c8c8c8", lights_on=False,
          L=None, load=None, two_tone="f0f0f0", loc=(0, 0, 0), heading=0.0, parent=None):
    L = L or (7.4 if model == "compact" else 9.2)
    W = 2.45 if model != "compact" else 2.2
    root = C.empty(name, loc, (0, 0, math.radians(heading)), parent=parent)
    V = Vehicle(root)
    cabm = C.mat("paint_" + cab, cab, rough=0.35, spec=0.6, coat=0.4)
    dark = C.mat("chassis", "242426", rough=0.6, metal=0.3)
    black = C.mat("trim_black", "151515", rough=0.5)
    chrome = C.mat("chrome", "d8d8dc", rough=0.15, metal=1.0)
    glass = C.mat("glass", "2a3a48", rough=0.08, metal=0.3, spec=1.0)
    lamp_on = 8.0 if lights_on else 0.0
    lampm = C.mat("headlamp_%d" % int(lights_on), "fff6d8", rough=0.1, emit="fff1c8", strength=lamp_on)
    V.head_mat = lampm
    tailm = C.mat("taillamp", "c01010", rough=0.2, emit="ff1a10", strength=2.0 if lights_on else 0.3)
    amber = C.mat("amber", "ff9a10", rough=0.2, emit="ff9a10", strength=0.8 if lights_on else 0.1)
    yf = L / 2
    r = 0.5 if model != "compact" else 0.42
    V.wheel_r = r
    cz = 1.05 if model != "compact" else 0.9  # cab floor / chassis top
    cab_len = {"lpt": 1.9, "comet": 1.85, "modern": 2.1, "compact": 1.6}[model]
    cab_h = {"lpt": 1.85, "comet": 1.8, "modern": 2.25, "compact": 1.55}[model]
    yc = yf - 0.12 - cab_len / 2
    front = yf - 0.12

    # chassis + wheels
    C.box(name + "_chassis", (1.0, L - 0.5, 0.28), (0, -0.1, cz - 0.2), dark, parent=root)
    if model == "compact":
        axles = [(yf - 1.0, False), (-yf + 1.6, True)]
    else:
        axles = [(yf - 1.1, False), (-yf + 3.0, True), (-yf + 1.75, True)]
    for i, (ay, dual) in enumerate(axles):
        for side in (1, -1):
            ww = 0.3
            x = side * (W / 2 - (0.32 if dual else 0.18))
            V.wheels.append(_wheel(f"{name}_w{i}{'L' if side > 0 else 'R'}", root, x, ay, r, ww, hub, dual))
    # mudguards over rear wheels
    for side in (1, -1):
        C.box(name + f"_mg{side}", (0.75, 2.3 if model != "compact" else 1.2, 0.05),
              (side * (W / 2 - 0.36), axles[-1][0] + (0.6 if model != "compact" else 0), cz + 0.0), black, parent=root)
        C.box(name + f"_flap{side}", (0.6, 0.03, 0.55), (side * (W / 2 - 0.36), axles[-1][0] - 0.7 - 0.1, cz - 0.33),
              black, parent=root)
        # fuel tank / battery box
        C.cyl(name + f"_tank{side}", 0.26, 0.26, 1.0, (side * 0.75, yf - 2.6, cz - 0.35),
              C.mat("tank", "9a9a9e", rough=0.3, metal=0.8) if side > 0 else dark,
              rot=(PI / 2, 0, 0), parent=root, segs=16)

    # cab shell -------------------------------------------------------------
    bev = {"lpt": 0.32, "comet": 0.08, "modern": 0.18, "compact": 0.35}[model]
    C.box(name + "_cab", (W - 0.05, cab_len, cab_h), (0, yc, cz + cab_h / 2), cabm, parent=root,
          bevel=bev, bevel_segs=4)
    if model == "comet":  # two-tone lower band + roof visor
        C.box(name + "_band", (W - 0.02, cab_len - 0.1, 0.32), (0, yc + 0.02, cz + 0.55),
              C.mat("paint_" + two_tone, two_tone, rough=0.35, coat=0.3), parent=root, bevel=0.03)
        C.box(name + "_roofvisor", (W + 0.05, 0.45, 0.1), (0, front + 0.08, cz + cab_h - 0.02), cabm,
              parent=root, bevel=0.03)
    if model == "modern":  # wind deflector
        C.box(name + "_defl", (W - 0.3, 1.0, 0.5), (0, yc - 0.1, cz + cab_h + 0.2), cabm, parent=root,
              bevel=0.2, bevel_segs=3, rot=(math.radians(-14), 0, 0))
    # windscreen (front faces +Y: plane rotated 180)
    ws_h = {"lpt": 0.72, "comet": 0.7, "modern": 1.0, "compact": 0.62}[model]
    ws_z = cz + cab_h - 0.18 - ws_h / 2 - (0.28 if model in ("lpt", "comet") else 0.0)
    C.plane(name + "_ws", W - 0.45, ws_h, (0, front + 0.012, ws_z), glass, rot=(0, 0, PI), parent=root)
    C.box(name + "_wsframe", (W - 0.36, 0.02, 0.06), (0, front + 0.01, ws_z - ws_h / 2 - 0.03), black, parent=root)
    C.box(name + "_wsmid", (0.05, 0.02, ws_h), (0, front + 0.015, ws_z), black, parent=root)
    # visor board with MAHA3ASTRA
    if model in ("lpt", "comet", "compact"):
        vz = ws_z + ws_h / 2 + 0.17
        C.decal(name + "_visor", "visor.png", W - 0.5, 0.26 if model != "compact" else 0.22,
                (0, front + 0.02, vz), rot=(0, 0, PI), parent=root, alpha=False)
    else:
        C.decal(name + "_visor", "visor.png", 1.7, 0.2, (0, front + 0.02, cz + 0.98), rot=(0, 0, PI),
                parent=root, alpha=False)
    # side windows + door lines + mirrors + steps
    for side in (1, -1):
        sx = side * (W / 2 - 0.02)
        C.plane(name + f"_sw{side}", cab_len * 0.42, ws_h * 0.85, (sx + side * 0.012, yc + cab_len * 0.15, ws_z),
                glass, rot=(0, 0, side * PI / 2), parent=root)
        C.box(name + f"_door{side}", (0.02, 0.025, cab_h * 0.62), (sx + side * 0.01, yc - cab_len * 0.15,
              cz + cab_h * 0.38), black, parent=root)
        C.box(name + f"_handle{side}", (0.02, 0.16, 0.035), (sx + side * 0.015, yc - cab_len * 0.05,
              cz + cab_h * 0.5), chrome, parent=root)
        arm = C.box(name + f"_marm{side}", (0.35, 0.03, 0.03), (side * (W / 2 + 0.15), front - 0.15, ws_z + 0.2),
                    black, parent=root)
        C.box(name + f"_mirror{side}", (0.06, 0.18, 0.42), (side * (W / 2 + 0.33), front - 0.15, ws_z),
              black, parent=root, bevel=0.02)
        C.box(name + f"_step{side}", (0.25, 0.5, 0.05), (side * (W / 2 - 0.08), yc - 0.1, cz - 0.3), chrome,
              parent=root)
        C.box(name + f"_fender{side}", (0.5, 1.05, 0.12), (side * (W / 2 - 0.22), axles[0][0], cz + 0.06), black,
              parent=root, bevel=0.04)
    # grille + lamps per family
    gz = cz + 0.55
    if model == "lpt":
        C.box(name + "_grille", (0.95, 0.04, 0.72), (0, front + 0.02, gz + 0.05), chrome, parent=root, bevel=0.03)
        for i in range(7):
            C.box(name + f"_slat{i}", (0.045, 0.03, 0.66), (-0.39 + i * 0.13, front + 0.045, gz + 0.05), black,
                  parent=root)
        for side in (1, -1):
            for k in (0, 1):
                x = side * (0.68 + k * 0.28)
                C.cyl(name + f"_hlr{side}{k}", 0.12, 0.12, 0.06, (x, front + 0.03, gz - 0.12), chrome,
                      rot=(PI / 2, 0, 0), parent=root, segs=16)
                C.cyl(name + f"_hl{side}{k}", 0.095, 0.095, 0.03, (x, front + 0.065, gz - 0.12), lampm,
                      rot=(PI / 2, 0, 0), parent=root, segs=16)
            C.box(name + f"_ind{side}", (0.16, 0.03, 0.08), (side * 0.82, front + 0.03, gz + 0.12), amber,
                  parent=root)
    elif model == "comet":
        C.box(name + "_grille", (1.5, 0.04, 0.42), (0, front + 0.02, gz + 0.12), black, parent=root, bevel=0.02)
        for i in range(4):
            C.box(name + f"_bar{i}", (1.46, 0.03, 0.04), (0, front + 0.05, gz - 0.03 + i * 0.1), chrome, parent=root)
        for side in (1, -1):
            C.box(name + f"_hlb{side}", (0.36, 0.04, 0.2), (side * 0.95, front + 0.02, gz - 0.12), chrome, parent=root,
                  bevel=0.02)
            C.box(name + f"_hl{side}", (0.3, 0.03, 0.14), (side * 0.95, front + 0.045, gz - 0.12), lampm, parent=root)
            C.box(name + f"_ind{side}", (0.14, 0.03, 0.08), (side * 0.95, front + 0.03, gz + 0.06), amber,
                  parent=root)
    elif model == "modern":
        C.box(name + "_grille", (1.7, 0.05, 0.75), (0, front + 0.02, gz + 0.2), black, parent=root, bevel=0.05)
        for i in range(3):
            C.box(name + f"_bar{i}", (1.6, 0.03, 0.05), (0, front + 0.05, gz + 0.0 + i * 0.2), chrome, parent=root)
        for side in (1, -1):
            C.box(name + f"_hl{side}", (0.42, 0.04, 0.14), (side * 0.92, front + 0.03, gz - 0.18), lampm,
                  parent=root, rot=(0, side * math.radians(8), 0), bevel=0.02)
            C.box(name + f"_drl{side}", (0.3, 0.03, 0.03), (side * 0.92, front + 0.05, gz - 0.07), amber,
                  parent=root)
    else:  # compact
        C.box(name + "_grille", (0.9, 0.04, 0.3), (0, front + 0.02, gz - 0.05), black, parent=root, bevel=0.06)
        C.box(name + "_gstrip", (0.9, 0.03, 0.04), (0, front + 0.045, gz - 0.05), chrome, parent=root)
        for side in (1, -1):
            C.cyl(name + f"_hlr{side}", 0.13, 0.13, 0.05, (side * 0.8, front + 0.02, gz - 0.05), chrome,
                  rot=(PI / 2, 0, 0), parent=root, segs=16)
            C.cyl(name + f"_hl{side}", 0.105, 0.105, 0.03, (side * 0.8, front + 0.05, gz - 0.05), lampm,
                  rot=(PI / 2, 0, 0), parent=root, segs=16)
    # bumper + front plate
    bcol = chrome if model == "lpt" else (C.mat("paint_" + two_tone, two_tone, rough=0.35) if model == "comet"
                                          else black)
    C.box(name + "_bumper", (W + 0.05, 0.22, 0.26), (0, front + 0.08, cz - 0.28), bcol, parent=root, bevel=0.05)
    C.decal(name + "_fplate", f"plate_{plate % 8}.png", 0.52, 0.115, (0, front + 0.2, cz - 0.28), rot=(0, 0, PI),
            parent=root, alpha=False)
    # roof marker lamps (Indian trucks)
    for i in range(5):
        C.sphere(name + f"_mk{i}", 0.04, (-0.6 + i * 0.3, front - 0.02, cz + cab_h - 0.03), amber, parent=root,
                 segs=8, rings=4)

    # body -------------------------------------------------------------------
    by0 = -L / 2 + 0.05
    by1 = front - cab_len - 0.12
    blen = by1 - by0
    bym = (by0 + by1) / 2
    bz = cz + 0.12
    wood = C.mat("deck_wood", "6b4a2c", rough=0.85)
    if body == "open":
        bt = C.mat("bodytex_" + body_tex, tex=body_tex + ".png", rough=0.6)
        wall_h = 1.35
        C.box(name + "_deck", (W, blen, 0.14), (0, bym, bz), wood, parent=root)
        for side in (1, -1):
            C.box(name + f"_wall{side}", (0.08, blen, wall_h), (side * (W / 2 - 0.04), bym, bz + wall_h / 2), bt,
                  parent=root, bevel=0.015)
            C.decal(name + f"_walltex{side}", body_tex + ".png", blen - 0.02, wall_h - 0.02,
                    (side * (W / 2 + 0.002), bym, bz + wall_h / 2), rot=(0, 0, side * PI / 2), parent=root,
                    alpha=False)
            for k in range(4):  # side posts
                C.box(name + f"_post{side}{k}", (0.1, 0.1, wall_h + 0.05),
                      (side * (W / 2 + 0.01), by0 + 0.1 + k * (blen - 0.2) / 3, bz + wall_h / 2), dark, parent=root)
        # front wall + over-cab crown (Indian truck style)
        C.box(name + "_fwall", (W, 0.1, wall_h + 0.55), (0, by1 - 0.05, bz + (wall_h + 0.55) / 2), bt, parent=root)
        C.box(name + "_crown", (W - 0.1, 0.65, 0.42), (0, by1 + 0.3, cz + cab_h + 0.25), bt, parent=root,
              bevel=0.05)
        C.decal(name + "_crowntex", body_tex + ".png", W - 0.15, 0.38, (0, by1 + 0.64, cz + cab_h + 0.25),
                rot=(0, 0, PI), parent=root, alpha=False)
        # rear gate + tailboard + rear plate + tail lamps
        C.box(name + "_gate", (W, 0.08, wall_h), (0, by0 - 0.02, bz + wall_h / 2), bt, parent=root)
        C.decal(name + "_tail", "tailboard.png", 1.6, 0.6, (0, by0 - 0.07, bz + wall_h * 0.55), parent=root,
                alpha=False)
        C.decal(name + "_rplate", f"plate_{plate % 8}.png", 0.52, 0.115, (0, by0 - 0.07, bz + 0.15),
                parent=root, alpha=False)
        for side in (1, -1):
            C.box(name + f"_tl{side}", (0.22, 0.04, 0.12), (side * 0.95, by0 - 0.07, bz + 0.18), tailm, parent=root)
        if tarp:
            tm = C.mat("tarp_" + (tarp_col or "tex"), tarp_col or "2b6b55", rough=0.95,
                       tex=None if tarp_col else "tarp.png")
            t = C.cyl(name + "_tarp", W / 2 + 0.03, W / 2 + 0.03, blen + 0.04, (0, bym, bz + wall_h - 0.05), tm,
                      rot=(PI / 2, 0, 0), parent=root, segs=24, scale=(1, 0.36, 1))
            # ropes
            for k in range(5):
                C.cyl(name + f"_rope{k}", W / 2 + 0.06, W / 2 + 0.06, 0.03,
                      (0, by0 + 0.4 + k * (blen - 0.8) / 4, bz + wall_h - 0.05), C.mat("rope", "c9b48a", rough=0.9),
                      rot=(PI / 2, 0, 0), parent=root, segs=24, scale=(1, 0.38, 1), cap=False)
            V.tarp = t
        if load == "sacks":
            sm = C.mat("sack", "d9c9a0", rough=0.95)
            for ix in range(3):
                for iy in range(int(blen / 0.9)):
                    for iz in range(2):
                        C.box(name + f"_sack{ix}{iy}{iz}", (0.7, 0.8, 0.32),
                              (-0.75 + ix * 0.75, by0 + 0.6 + iy * 0.9, bz + 0.24 + iz * 0.33), sm, parent=root,
                              bevel=0.12, bevel_segs=2)
    elif body == "container":
        ct = C.mat("container_" + container_tex, "e8e4d8", rough=0.5)
        ch = 2.55
        C.box(name + "_cont", (W, blen, ch), (0, bym, bz + ch / 2 + 0.05), ct, parent=root, bevel=0.03)
        for side in (1, -1):
            C.decal(name + f"_liv{side}", container_tex + ".png", blen - 0.1, ch * 0.62,
                    (side * (W / 2 + 0.006), bym, bz + 0.05 + ch * 0.56), rot=(0, 0, side * PI / 2), parent=root,
                    alpha=False)
            for k in range(7):
                C.box(name + f"_rib{side}{k}", (0.03, 0.06, ch),
                      (side * (W / 2 + 0.012), by0 + 0.15 + k * (blen - 0.3) / 6, bz + 0.05 + ch / 2),
                      C.mat("rib", "b8b8b8", rough=0.4, metal=0.6), parent=root)
        C.box(name + "_cfront", (W, 0.06, 0.5), (0, by1 + 0.02, bz + ch - 0.2), cabm, parent=root)
        # rear doors
        C.box(name + "_doorline", (0.03, 0.02, ch - 0.1), (0, by0 - 0.01, bz + 0.05 + ch / 2), dark, parent=root)
        for side in (1, -1):
            for k in (0, 1):
                C.box(name + f"_lock{side}{k}", (0.03, 0.04, ch - 0.3), (side * (0.25 + k * 0.6), by0 - 0.02,
                      bz + 0.05 + ch / 2), C.mat("rib", "b8b8b8", rough=0.4, metal=0.6), parent=root)
            C.box(name + f"_tl{side}", (0.22, 0.04, 0.12), (side * 0.95, by0 - 0.03, bz - 0.15), tailm, parent=root)
        C.decal(name + "_rplate", f"plate_{plate % 8}.png", 0.52, 0.115, (0, by0 - 0.03, bz - 0.15), parent=root,
                alpha=False)
        C.decal(name + "_rlogo", "logo_dark.png", 1.9, 0.37, (0, by0 - 0.035, bz + 1.9), parent=root)
    else:  # flat deck with crates
        C.box(name + "_deck", (W, blen, 0.14), (0, bym, bz), wood, parent=root)
        bt = C.mat("bodytex_" + body_tex, tex=body_tex + ".png", rough=0.6)
        for side in (1, -1):
            C.box(name + f"_lowside{side}", (0.06, blen, 0.5), (side * (W / 2 - 0.03), bym, bz + 0.3), bt,
                  parent=root)
        crate = C.mat("crate", "a6763e", rough=0.8)
        for k in range(int(blen / 1.4)):
            C.box(name + f"_crate{k}", (1.9, 1.15, 0.9 + (k % 2) * 0.3), (0, by0 + 0.75 + k * 1.4, bz + 0.5),
                  crate, parent=root, bevel=0.03)
        for side in (1, -1):
            C.box(name + f"_tl{side}", (0.22, 0.04, 0.12), (side * 0.95, by0 - 0.03, bz - 0.12), tailm, parent=root)
        C.decal(name + "_rplate", f"plate_{plate % 8}.png", 0.52, 0.115, (0, by0 - 0.03, bz - 0.12), parent=root,
                alpha=False)
    V.L = L
    return V


# --------------------------------------------------------- police SUV ----
def police_suv(name, loc=(0, 0, 0), heading=0.0, lights_on=True, beacon_phase=0):
    root = C.empty(name, loc, (0, 0, math.radians(heading)))
    V = Vehicle(root)
    white = C.mat("police_white", "f2f3f5", rough=0.3, coat=0.5, spec=0.6)
    blue = C.mat("police_blue", "1d3f9a", rough=0.35)
    black = C.mat("trim_black", "151515", rough=0.5)
    glass = C.mat("glass", "2a3a48", rough=0.08, metal=0.3, spec=1.0)
    chrome = C.mat("chrome", "d8d8dc", rough=0.15, metal=1.0)
    lampm = C.mat("suv_head", "fff6d8", rough=0.1, emit="fff1c8", strength=10.0 if lights_on else 0)
    L, W, r = 4.3, 1.85, 0.38
    V.wheel_r = r
    C.box(name + "_body", (W, L, 0.85), (0, 0, 0.82), white, parent=root, bevel=0.1, bevel_segs=3)
    C.box(name + "_cabin", (W - 0.08, L * 0.62, 0.78), (0, -0.4, 1.6), white, parent=root, bevel=0.08,
          bevel_segs=3)
    C.box(name + "_bonnet", (W - 0.06, 1.25, 0.2), (0, L / 2 - 0.62, 1.22), white, parent=root, bevel=0.06,
          rot=(math.radians(-4), 0, 0))
    C.box(name + "_band", (W + 0.012, L - 0.3, 0.18), (0, 0, 0.95), blue, parent=root)
    C.plane(name + "_ws", W - 0.3, 0.6, (0, L * 0.31 - 0.4 + 0.01, 1.62), glass,
            rot=(math.radians(-14), 0, PI), parent=root)
    for side in (1, -1):
        C.plane(name + f"_sw{side}", L * 0.55, 0.5, (side * (W / 2 - 0.035), -0.4, 1.66), glass,
                rot=(0, 0, side * PI / 2), parent=root)
        C.decal(name + f"_txt{side}", "police_side.png", 1.9, 0.4, (side * (W / 2 + 0.014), 0.05, 0.95),
                rot=(0, 0, side * PI / 2), parent=root)
        C.box(name + f"_mir{side}", (0.2, 0.08, 0.14), (side * (W / 2 + 0.1), L * 0.31 - 0.5, 1.4), black, parent=root)
    for i, (ay) in enumerate((L / 2 - 0.85, -L / 2 + 0.8)):
        for side in (1, -1):
            V.wheels.append(_wheel(f"{name}_w{i}{side}", root, side * (W / 2 - 0.12), ay, r, 0.26, "8a8f99"))
    C.box(name + "_grille", (1.0, 0.04, 0.3), (0, L / 2 + 0.02, 0.95), black, parent=root, bevel=0.03)
    for i in range(5):
        C.box(name + f"_gs{i}", (0.03, 0.03, 0.26), (-0.36 + i * 0.18, L / 2 + 0.045, 0.95), chrome, parent=root)
    for side in (1, -1):
        C.box(name + f"_hl{side}", (0.3, 0.04, 0.2), (side * 0.7, L / 2 + 0.015, 0.97), lampm, parent=root,
              bevel=0.03)
    C.box(name + "_bumper", (W + 0.04, 0.2, 0.22), (0, L / 2 + 0.06, 0.55), black, parent=root, bevel=0.04)
    C.box(name + "_rbumper", (W + 0.04, 0.2, 0.22), (0, -L / 2 - 0.06, 0.55), black, parent=root, bevel=0.04)
    C.decal(name + "_fplate", "plate_police.png", 0.46, 0.1, (0, L / 2 + 0.17, 0.58), rot=(0, 0, PI), parent=root,
            alpha=False)
    C.decal(name + "_rplate", "plate_police.png", 0.46, 0.1, (0, -L / 2 - 0.17, 0.58), parent=root, alpha=False)
    C.cyl(name + "_spare", 0.36, 0.36, 0.25, (0, -L / 2 - 0.15, 1.15), C.mat("tyre", "1b1b1d", rough=0.85),
          rot=(PI / 2, 0, 0), parent=root, segs=24)
    C.cyl(name + "_sparec", 0.3, 0.3, 0.27, (0, -L / 2 - 0.15, 1.15), white, rot=(PI / 2, 0, 0), parent=root, segs=24)
    # lightbar: red (left) + blue (right), separate materials per vehicle so they can flash
    C.box(name + "_barbase", (1.3, 0.3, 0.06), (0, -0.2, 2.02), black, parent=root, bevel=0.02)
    red = C.mat(name + "_red", "ff1a1a", rough=0.2, emit="ff1010", strength=0.5, unique=True)
    blu = C.mat(name + "_blue", "1a4dff", rough=0.2, emit="1a3aff", strength=0.5, unique=True)
    C.box(name + "_red", (0.55, 0.26, 0.12), (0.32, -0.2, 2.1), red, parent=root, bevel=0.04)
    C.box(name + "_blu", (0.55, 0.26, 0.12), (-0.32, -0.2, 2.1), blu, parent=root, bevel=0.04)
    C.decal(name + "_bartxt", "police_bar.png", 0.36, 0.09, (0, -0.04, 2.08), rot=(0, 0, PI), parent=root,
            alpha=False)
    V.beacons = [red, blu]
    return V


def flash_beacons(V, f0, f1, period=10, phase=0, peak=40.0):
    red, blu = V.beacons
    for f in range(f0, f1 + 1, period // 2):
        on = ((f - f0) // (period // 2) + phase) % 2 == 0
        C.emission_key(red, f, peak if on else 0.4)
        C.emission_key(blu, f, 0.4 if on else peak)
        for m in (red, blu):
            for fc in C._fcurves(m.node_tree.animation_data.action):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


# ------------------------------------------------------------- driving ----
def drive(V, f0, f1, pts, ease_in=False, ease_out=False, z=0.0, speed_curve=None):
    """Move along polyline pts [(x, y), ...] between frames, heading follows the path,
    wheels spin with distance travelled."""
    P = [Vector((p[0], p[1], 0)) for p in pts]
    seg = [(P[i + 1] - P[i]).length for i in range(len(P) - 1)]
    total = sum(seg)
    root = V.root
    prev_h = None
    for f in range(f0, f1 + 1):
        t = (f - f0) / max(1, f1 - f0)
        if speed_curve:
            u = speed_curve(t)
        elif ease_in and ease_out:
            u = C.ease(t)
        elif ease_in:
            u = t * t
        elif ease_out:
            u = 1 - (1 - t) ** 2
        else:
            u = t
        d = total * u
        acc = 0
        for i, Ls in enumerate(seg):
            if acc + Ls >= d or i == len(seg) - 1:
                w = (d - acc) / Ls if Ls else 0
                pos = P[i].lerp(P[i + 1], min(1, w))
                # look slightly ahead for a smooth heading
                ahead = min(total, d + 1.5)
                a2 = 0
                for j, L2 in enumerate(seg):
                    if a2 + L2 >= ahead or j == len(seg) - 1:
                        q = P[j].lerp(P[j + 1], min(1, (ahead - a2) / L2 if L2 else 0))
                        break
                    a2 += L2
                dv = q - pos if (q - pos).length > 1e-4 else (P[i + 1] - P[i])
                break
            acc += Ls
        h = math.atan2(dv.y, dv.x) - PI / 2
        if prev_h is not None:
            while h - prev_h > PI:
                h -= 2 * PI
            while h - prev_h < -PI:
                h += 2 * PI
        prev_h = h
        root.location = (pos.x, pos.y, z)
        root.rotation_euler = (0, 0, h)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        ang = -d / V.wheel_r
        for w in V.wheels:
            w.rotation_euler = (ang, 0, 0)
            w.keyframe_insert("rotation_euler", frame=f)
    C.linear_keys(root)
    for w in V.wheels:
        C.linear_keys(w)


# ------------------------------------------------------- fleet catalogue ---
FLEET = [
    dict(model="lpt", cab="1f4fa0", body="open", body_tex="body_orange", tarp=True),        # deep blue / orange
    dict(model="comet", cab="e8761c", body="container", container_tex="container_silver", two_tone="3a3d44"),
    dict(model="modern", cab="1f7a52", body="container", container_tex="container_cream"),   # emerald / cream
    dict(model="lpt", cab="7a1c2c", body="open", body_tex="body_yellow", tarp=True),        # maroon / yellow
    dict(model="comet", cab="e8b81c", body="open", body_tex="body_blue", tarp=True, two_tone="1d2f6a"),
    dict(model="modern", cab="f2f2f2", body="open", body_tex="body_maroon", tarp=True, tarp_col="b8322a"),
    dict(model="compact", cab="2a7ab8", body="flat", body_tex="body_green"),
    dict(model="lpt", cab="2f8a8a", body="open", body_tex="body_green", tarp=True, tarp_col="2e4f86"),
    dict(model="modern", cab="c23b2a", body="container", container_tex="container_silver"),
    dict(model="comet", cab="5a2a7a", body="open", body_tex="body_orange", tarp=True, two_tone="f0f0f0"),
    dict(model="compact", cab="e8761c", body="open", body_tex="body_blue", tarp=False),
    dict(model="lpt", cab="e8b81c", body="open", body_tex="body_maroon", tarp=True, tarp_col="3a5a2a"),
]


def fleet_truck(i, name, **kw):
    spec = dict(FLEET[i % len(FLEET)])
    spec.update(kw)
    spec.setdefault("plate", i)
    return truck(name, **spec)


_INST = {}


def instance(i, loc, heading, name=None, lights_on=False):
    """Parked truck as a lightweight collection instance of fleet variant i."""
    key = (i % len(FLEET), lights_on)
    if key not in _INST:
        col = bpy.data.collections.new(f"fleet_{key[0]}_{int(lights_on)}")
        prev = C._ACTIVE[0]
        C.set_coll(col)
        fleet_truck(key[0], f"FT{key[0]}_{int(lights_on)}", lights_on=lights_on)
        C.set_coll(prev)
        _INST[key] = col
    e = bpy.data.objects.new(name or f"park_{len(bpy.data.objects)}", None)
    e.instance_type = "COLLECTION"
    e.instance_collection = _INST[key]
    e.location = loc
    e.rotation_euler = (0, 0, math.radians(heading))
    C.link(e)
    return e


def clear_instances():
    _INST.clear()
