"""Active Maharashtra smashanbhumi (cremation ground) next to the yard.

Footprint x [-72, -14], y [12, 60]; gate on the road side at x = -40.
Contents: low front wall + railing, arched gate with स्मशानभूमी, stone pathways, RCC
antyavidhi shed with stone platforms (ota), one open-air pyre burning (shrouded body,
marigold garlands, logs), flames/embers/smoke/fire light, mourners' bench shed,
wood store (लाकूड साठा), शांतता राखा board, Mahadev shrine, banyan / peepal trees,
mourners arriving, leaving, standing, talking, and two cremation-ground workers.

Everything animated is keyed only inside the shot window [f0, f1].
Respectful treatment: the body is fully covered by a white shroud; no graphic detail.
"""
import math
import random

import bpy

from . import chars
from . import core as C
from . import look

PYRE = (-40.0, 23.5)


# ------------------------------------------------------------ architecture --
def architecture(lights=True):
    wall = C.mat("whitewash", "e6e1d4", rough=0.9)
    trim = C.mat("saffron_trim", "e0802a", rough=0.7)
    iron = C.mat("iron", "2e3238", rough=0.45, metal=0.7)
    stone = C.mat("ghat_stone", "8f8a80", rough=0.95)
    slab = C.mat("path_slab", "a39d90", rough=0.9)
    x0, x1, y0, y1 = -72, -14, 12, 60
    # side and back walls (tall), front wall low + railing so the ghat is visible from the road
    for (a, b, c, d) in ((x1, y0, x1, y1), (x0, y1, x1, y1), (x0, y0, x0, y1)):
        L = math.hypot(c - a, d - b)
        ang = math.atan2(d - b, c - a)
        C.box(f"cwall_{a}_{b}_{c}", (L, 0.3, 2.2), ((a + c) / 2, (b + d) / 2, 1.1), wall, rot=(0, 0, ang))
        C.box(f"ctrim_{a}_{b}_{c}", (L, 0.36, 0.12), ((a + c) / 2, (b + d) / 2, 2.23), trim, rot=(0, 0, ang))
    for (a, c) in ((x0, -42.2), (-37.8, x1)):
        L = c - a
        C.box(f"cfront_{a}", (L, 0.3, 0.8), ((a + c) / 2, y0, 0.4), wall)
        C.box(f"cfront_trim_{a}", (L, 0.36, 0.1), ((a + c) / 2, y0, 0.84), trim)
        bar = C.cyl(f"crail_{a}", 0.02, 0.02, 1.1, (a, y0, 1.42), iron, segs=6)
        md = bar.modifiers.new("arr", "ARRAY")
        md.use_relative_offset = False
        md.use_constant_offset = True
        md.constant_offset_displace = (0.25, 0, 0)
        md.count = int(L / 0.25)
        C.box(f"crailtop_{a}", (L, 0.05, 0.05), ((a + c) / 2, y0, 1.98), iron)
        for k in range(int(L / 8) + 1):
            C.box(f"cpil_{a}_{k}", (0.45, 0.45, 2.2), (a + k * L / max(1, int(L / 8)), y0, 1.1), wall)
    # arched gate + sign
    for sx in (-42.6, -37.4):
        C.box(f"cgp{sx}", (0.8, 0.8, 3.8), (sx, y0, 1.9), wall, bevel=0.04)
    C.box("cgate_top", (6.0, 0.7, 1.1), (-40, y0, 4.3), wall, bevel=0.05)
    C.box("cgate_cap", (6.3, 0.85, 0.16), (-40, y0, 4.92), trim)
    C.decal("sign_smashan", "sign_smashan.png", 3.9, 1.0, (-40, y0 - 0.37, 4.3), alpha=False)
    # stone pathways
    C.box("cpath_main", (2.6, 11.5, 0.06), (-40, 17.6, 0.03), slab)
    C.box("cpath_x", (30, 2.2, 0.06), (-41, 30.5, 0.03), slab)
    C.box("cpath_shrine", (2.2, 16, 0.06), (-26, 38.5, 0.03), slab)
    for k in range(int(11.5 / 0.65)):  # slab joints
        C.box(f"cjoint{k}", (2.62, 0.04, 0.065), (-40, 12.2 + k * 0.65, 0.03), C.mat("joint", "6f6a62"))
    # open-air cremation platform (ota) in front of the shed, where the pyre burns
    C.box("ota_main", (3.6, 2.4, 0.55), (PYRE[0], PYRE[1], 0.275), stone, bevel=0.03)
    C.box("ota_rim", (3.8, 2.6, 0.08), (PYRE[0], PYRE[1], 0.56), C.mat("ota_rim", "75706a", rough=0.9))
    C.ground_plane("ash_ring", 6, 5, (PYRE[0], PYRE[1], 0.008), C.mat("ash", "4a4744", rough=1.0))
    # RCC antyavidhi shed: flat roof on pillars, three platforms with iron pyre stands (unused)
    sx0, sx1, sy0, sy1 = -54, -26, 33.5, 40.5
    for k in range(5):
        for yy in (sy0, sy1):
            C.box(f"shed_p{k}{yy}", (0.4, 0.4, 4.6), (sx0 + k * (sx1 - sx0) / 4, yy, 2.3), wall)
    C.box("shed_roof", (sx1 - sx0 + 1.6, sy1 - sy0 + 1.6, 0.3), ((sx0 + sx1) / 2, (sy0 + sy1) / 2, 4.75), wall)
    C.box("shed_roof_trim", (sx1 - sx0 + 1.7, sy1 - sy0 + 1.7, 0.1), ((sx0 + sx1) / 2, (sy0 + sy1) / 2, 4.95), trim)
    for k, x in enumerate((-48, -40, -32)):
        C.box(f"shed_ota{k}", (3.2, 2.2, 0.5), (x, 37, 0.25), stone, bevel=0.03)
        for j in range(4):  # iron pyre stand bars
            C.box(f"stand{k}{j}", (2.6, 0.06, 0.06), (x, 36.3 + j * 0.45, 0.62), iron)
        for sx in (-1.2, 1.2):
            C.box(f"standleg{k}{sx}", (0.08, 1.6, 0.14), (x + sx, 37, 0.57), iron)
    # mourners' bench shed (tin roof) with concrete benches
    for (px, py) in ((-66, 15.5), (-56, 15.5), (-66, 21.5), (-56, 21.5)):
        C.cyl(f"bshed_p{px}{py}", 0.08, 0.08, 3.0, (px, py, 1.5), iron, segs=8)
    C.box("bshed_roof", (11, 7, 0.08), (-61, 18.5, 3.05), C.mat("tin", "7f8a8e", rough=0.4, metal=0.7),
          rot=(math.radians(5), 0, 0))
    for k, yy in enumerate((17.0, 20.0)):
        C.box(f"bench{k}", (8.0, 0.55, 0.1), (-61, yy, 0.48), C.mat("bench_conc", "b5b0a6", rough=0.9))
        for bx in (-64.5, -61, -57.5):
            C.box(f"benchleg{k}{bx}", (0.2, 0.45, 0.46), (bx, yy, 0.23), C.mat("bench_conc", "b5b0a6"))
    # wood store
    lm = C.mat("log", "6e4a2c", rough=0.9)
    lend = C.mat("log_end", "b08850", rough=0.9)
    rnd = random.Random(12)
    for i in range(8):
        for j in range(6 - i // 2):
            x = -21.5 + j * 0.3 + (i % 2) * 0.15
            C.cyl(f"wstack{i}_{j}", 0.13, 0.13, 2.4, (x, 46, 0.14 + i * 0.25), lm, rot=(math.pi / 2, 0, 0), segs=8)
    C.box("wstore_roof", (4.5, 4.0, 0.08), (-20.8, 46, 2.9), C.mat("tin", "7f8a8e"), rot=(math.radians(6), 0, 0))
    for (px, py) in ((-22.9, 44.1), (-18.7, 44.1), (-22.9, 47.9), (-18.7, 47.9)):
        C.cyl(f"wstore_p{px}{py}", 0.07, 0.07, 2.9, (px, py, 1.45), iron, segs=8)
    _board("sign_wood", "sign_lakud.png", 1.8, 0.6, (-20.8, 43.9, 2.4), 0)
    # "keep silence" board on a post by the path
    C.cyl("silence_post", 0.05, 0.05, 2.0, (-37.6, 15.2, 1.0), iron, segs=8)
    _board("sign_silence", "sign_shantata.png", 1.5, 0.55, (-37.6, 15.15, 2.15), 0)
    # Mahadev shrine (moved to the back, by the path)
    C.box("shrine_base", (3.4, 3.4, 0.6), (-26, 50, 0.3), wall)
    C.box("shrine_cell", (2.6, 2.6, 2.4), (-26, 50, 1.8), wall)
    C.box("shrine_door", (0.9, 0.05, 1.5), (-26, 48.68, 1.35), C.mat("shrine_dark", "2a1a10"))
    for i in range(4):
        sz = 2.4 - i * 0.5
        C.box(f"shikhar{i}", (sz, sz, 0.7), (-26, 50, 3.35 + i * 0.68), wall, bevel=0.1)
    C.cyl("kalash", 0.2, 0.05, 0.5, (-26, 50, 6.2), C.mat("brass", "caa349", rough=0.3, metal=0.9))
    C.cyl("flagpole", 0.03, 0.03, 2.0, (-26, 50, 7.2), C.mat("pole_dark", "3c3e44"))
    C.cyl("flag", 0.0, 0.5, 0.9, (-25.6, 50, 7.9), C.mat("flag_saffron", "f08a1c", rough=0.8),
          rot=(0, math.radians(90), 0), segs=3, scale=(0.6, 0.05, 1))
    look.point("shrine_lamp", (-26, 48.2, 2.2), 80, "ffa040")
    # tulsi vrindavan near the shrine
    C.box("tulsi_base", (0.9, 0.9, 0.9), (-29.5, 47.5, 0.45), C.mat("tulsi_pot", "c8643a", rough=0.8), bevel=0.05)
    C.sphere("tulsi", 0.45, (-29.5, 47.5, 1.25), C.mat("tulsi_leaf", "3a6a2a", rough=0.9), scale=(1, 1, 0.8),
             segs=10, rings=6)
    # water tank + tap
    C.cyl("water_tank", 0.7, 0.7, 1.3, (-17.5, 26, 0.65), C.mat("tank_black", "202224", rough=0.5), segs=16)
    C.box("tap_post", (0.15, 0.15, 0.9), (-18.8, 24.5, 0.45), stone)
    # sodium lamps inside
    if lights:
        from . import world
        world.lamp_post("glamp_a", (-46, 26.5, 0), facing=180, h=6.5, on=True, energy=900, arm=1.0)
        world.lamp_post("glamp_b", (-62, 23.5, 0), facing=180, h=6.0, on=True, energy=700, arm=1.0)
    # trees: banyan + peepal
    from . import world
    for i, (x, y) in enumerate(((-67, 28), (-64, 52), (-48, 55), (-33, 56), (-18, 18), (-69, 41), (-16, 55))):
        world.tree(f"ctree{i}", (x, y, 0), h=7 + (i * 37 % 5), crown=3.8, seed=i, col="263f22", kind="banyan")
    for i in range(6):  # roadside bushes
        C.sphere(f"cbush{i}", 1.2, (-68 + i * 6.5 + (3 if i > 2 else 0), 8.6, 0.5), C.mat("bush", "2c4a26", rough=0.9),
                 scale=(1.3, 1.0, 0.75), segs=10, rings=6)


def _board(name, tex, w, h, loc, facing):
    C.box(name + "_back", (w + 0.08, 0.06, h + 0.08), (loc[0], loc[1] + 0.04, loc[2]), C.mat("pole_dark", "3c3e44"))
    C.decal(name, tex, w, h, (loc[0], loc[1], loc[2]), alpha=False)


# --------------------------------------------------------------- the pyre --
def pyre(f0, f1, seed=1):
    px, py = PYRE
    base = 0.6
    lm = C.mat("log", "6e4a2c", rough=0.9)
    char_m = C.mat("log_charred", "2a2420", rough=0.95, emit="ff4a10", strength=0.6)
    rnd = random.Random(seed)
    # crib of logs (lengthwise and crosswise layers)
    for layer in range(4):
        along = layer % 2 == 0
        n = 6 if along else 8
        for k in range(n):
            if along:
                C.cyl(f"plog{layer}_{k}", 0.08, 0.08, 2.5, (px - 0.6 + k * 0.24, py, base + 0.08 + layer * 0.15),
                      char_m if layer == 0 else lm, rot=(math.pi / 2, 0, rnd.uniform(-0.05, 0.05)), segs=8)
            else:
                C.cyl(f"plog{layer}_{k}", 0.075, 0.075, 1.6, (px, py - 1.0 + k * 0.28, base + 0.08 + layer * 0.15),
                      char_m if layer == 1 else lm, rot=(0, math.pi / 2, rnd.uniform(-0.05, 0.05)), segs=8)
    top = base + 0.08 + 3 * 0.15 + 0.08
    # shrouded body: a single soft white form, fully covered, head towards the south (traditional)
    shroud = C.mat("shroud", "f4f2ec", rough=0.9)
    C.box("shroud_body", (0.5, 1.75, 0.26), (px, py + 0.05, top + 0.13), shroud, bevel=0.12, bevel_segs=4)
    C.sphere("shroud_head", 0.17, (px, py - 0.82, top + 0.16), shroud, scale=(1.0, 1.1, 0.85))
    # marigold garlands (orange / yellow) across the shroud
    for g, (yy, col) in enumerate(((-0.45, "f08a1c"), (0.1, "f5b820"), (0.6, "f08a1c"))):
        gm = C.mat("marigold_" + col, col, rough=0.8)
        for k in range(9):
            a = -0.5 + k / 8.0
            C.sphere(f"garland{g}_{k}", 0.045, (px + a * 0.55, py + yy, top + 0.27 - abs(a) * 0.2), gm, segs=8,
                     rings=5)
    # a few logs laid over the lower body (as is customary), leaving the shroud mostly visible
    for k in range(3):
        C.cyl(f"toplog{k}", 0.075, 0.075, 0.9, (px, py + 0.25 + k * 0.28, top + 0.33), lm, rot=(0, math.pi / 2, 0),
              segs=8)
    # flames: emissive tongues that flicker (scale + slight sway), kept moderate (no exaggeration)
    fm_core = C.mat("flame_core", "ffb050", emit="ffa038", strength=4.5)
    fm_outer = C.mat("flame_outer", "ff6a14", emit="ff5a10", strength=3.6)
    flames = []
    for k in range(16):
        x = px + rnd.uniform(-0.75, 0.75)
        y = py + rnd.uniform(-0.95, 0.95)
        h = rnd.uniform(0.5, 1.0)
        z = base + rnd.uniform(0.1, 0.45)
        m = fm_core if k % 3 == 0 else fm_outer
        piv = C.empty(f"flamepiv{k}", (x, y, z))
        r0 = rnd.uniform(0.1, 0.17)
        C.sphere(f"flame{k}", r0, (0, 0, h * 0.42), m, parent=piv, scale=(1.0, 1.0, h / (2 * r0) * 0.95),
                 segs=12, rings=8)
        C.cyl(f"flametip{k}", r0 * 0.75, 0.0, h * 0.45, (0, 0, h * 0.82), m, parent=piv, segs=10)
        fl = piv
        flames.append((fl, h, rnd.uniform(0, 6.28), rnd.uniform(0.7, 1.3)))
    for f in range(f0, f1 + 1, 2):
        for fl, h, ph, sp in flames:
            t = f * 0.21 * sp + ph
            sz = 0.78 + 0.22 * math.sin(t) + 0.12 * math.sin(t * 2.7 + 1.3)
            fl.scale = (0.9 + 0.1 * math.sin(t * 1.9), 0.9 + 0.1 * math.cos(t * 1.7), sz)
            fl.rotation_euler = (0.08 * math.sin(t * 1.3), 0.08 * math.cos(t * 1.1), 0)
            fl.keyframe_insert("scale", frame=f)
            fl.keyframe_insert("rotation_euler", frame=f)
    # fire light: two flickering warm lights
    lights = [look.point("pyre_light_a", (px, py, base + 1.3), 2200, "ff8a3a", radius=0.5, shadow=False),
              look.point("pyre_light_b", (px + 0.3, py - 0.6, base + 0.7), 900, "ffb050", radius=0.4, shadow=False)]
    for f in range(f0, f1 + 1, 2):
        for i, li in enumerate(lights):
            v = 1.0 + 0.18 * math.sin(f * 0.9 + i) + 0.1 * math.sin(f * 2.3 + 2 * i)
            li.data.energy = (2200 if i == 0 else 900) * v
            li.data.keyframe_insert("energy", frame=f)
    # embers rising (small glowing points)
    em = C.mat("ember", "ffb040", emit="ff8a20", strength=30.0)
    for k in range(26):
        e = C.sphere(f"ember{k}", 0.018, (px, py, base), em, segs=6, rings=3)
        life = rnd.randint(40, 70)
        off = rnd.randint(0, life)
        sx, sy = rnd.uniform(-0.7, 0.7), rnd.uniform(-0.9, 0.9)
        dx, dy = rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6)
        for f in range(f0, f1 + 1, 3):
            u = ((f + off) % life) / life
            e.location = (px + sx + dx * u + 0.08 * math.sin(f * 0.4 + k), py + sy + dy * u, base + 0.6 + u * 3.2)
            s = max(0.0, 1.0 - u) * 1.2
            e.scale = (s, s, s)
            e.keyframe_insert("location", frame=f)
            e.keyframe_insert("scale", frame=f)
    # smoke: soft translucent puffs that rise, drift with the breeze, swell and fade
    NP = 22
    for k in range(NP):
        sm = C.mat(f"smoke{k}", "8d8a88", rough=1.0, unique=True)
        nt = sm.node_tree
        b = nt.nodes.get("Principled BSDF")
        try:
            sm.surface_render_method = "BLENDED"
        except Exception:
            pass
        b.inputs["Emission Color"].default_value = C.srgb("ff8a40")
        b.inputs["Emission Strength"].default_value = 0.0
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.5
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
        nt.links.new(lw.outputs["Facing"], inv.inputs[1])
        pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.2
        nt.links.new(inv.outputs[0], pw.inputs[0])
        val = nt.nodes.new("ShaderNodeValue"); val.name = "puff_alpha"
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
        nt.links.new(pw.outputs[0], mul.inputs[0]); nt.links.new(val.outputs[0], mul.inputs[1])
        nt.links.new(mul.outputs[0], b.inputs["Alpha"])
        p = C.sphere(f"smoke{k}", 0.6, (px, py, 2), sm, segs=16, rings=10, scale=(1, 1, 0.8))
        life = 135
        off = int(k * life / NP)
        drift = (rnd.uniform(0.8, 1.5), rnd.uniform(0.3, 0.9))
        for f in range(f0, f1 + 1, 3):
            u = ((f + off) % life) / life
            p.location = (px + drift[0] * u * 5 + 0.25 * math.sin(k * 1.7 + u * 6), py + drift[1] * u * 3
                          + 0.2 * math.cos(k + u * 5), base + 1.4 + u * 9.0)
            s = 0.45 + u * 2.8
            p.scale = (s, s * 0.9, s * 0.75)
            a = 0.42 * math.sin(math.pi * min(1.0, u * 1.1)) ** 1.3
            val.outputs[0].default_value = a
            # lower puffs catch the fire glow
            b.inputs["Emission Strength"].default_value = max(0.0, 0.35 * (1 - u * 3))
            p.keyframe_insert("location", frame=f)
            p.keyframe_insert("scale", frame=f)
            val.outputs[0].keyframe_insert("default_value", frame=f)
            b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    return lights


# ----------------------------------------------------------------- people --
SKINS = ["a86b43", "c98a5e", "8e5a3a", "b57a50", "9c6844", "c4875a", "7e4c30", "b98053"]
WHITES = ["f3f1ea", "ece6d6", "f6f4ee", "e2ddd0"]
SAREES = ["f3f1ea", "d9d2c0", "c9c6be", "e6dfcc", "b8c4c8"]


def _man(i, rnd, outfit="kurta", worker=False):
    s = dict(skin=rnd.choice(SKINS), shirt=rnd.choice(WHITES), pants=rnd.choice(WHITES), shoes="5a3a22",
             hair=rnd.choice(["141010", "2a2622", "cfcac2"]), hair_style=rnd.choice(["short", "side", "bald", "curly"]),
             stache=rnd.choice([None, "thin", "thick", "walrus", "handlebar"]),
             beard=rnd.choice([None, None, "stubble", "full"]), nose=rnd.choice(["long", "round", "broad", "hooked"]),
             head=(rnd.uniform(0.92, 1.06), rnd.uniform(0.92, 1.0), rnd.uniform(0.98, 1.14)),
             outfit=outfit, sleeves="full", chappal=True, height=rnd.uniform(0.94, 1.04),
             width=rnd.uniform(0.9, 1.1), no_buttons=outfit == "kurta")
    if rnd.random() < 0.45 and not worker:
        s["cap"] = "topi"
    if worker:
        s.update(shirt=rnd.choice(["6a6a5a", "5a4a3a", "3a4a5a"]), pants=rnd.choice(["4a4036", "3a3a3a"]),
                 outfit="vest" if rnd.random() < 0.5 else "shirt", vest="d8d2c0", sleeves="half",
                 scarf=rnd.choice(["c8323a", "2a7a5a", "d8a020"]))
    return chars.build(f"m{i}", s)


def _woman(i, rnd):
    sar = rnd.choice(SAREES)
    s = dict(skin=rnd.choice(SKINS), shirt=rnd.choice(["e8e2d4", "c8c0b0", "b0a89a"]), pants=sar, saree=sar,
             border=rnd.choice(["b8862a", "8a6a4a", "6a7a8a"]), shoes="5a3a22", hair="141010", hair_style="short",
             nose=rnd.choice(["long", "round"]), head=(0.92, 0.94, 1.08), outfit="saree", sleeves="half",
             chappal=True, height=rnd.uniform(0.88, 0.94), width=0.9, cap="pallu", brow_w=0.75, eye_k=1.05)
    return chars.build(f"w{i}", s)


def _hands_folded(r, f):
    r.set(f, shL=(-38, -8, 25), shR=(-38, 8, -25), elL=(-95, 0, 0), elR=(-95, 0, 0))


def people(f0, f1, seed=3):
    """mourners + workers, all keyed inside [f0, f1]."""
    rnd = random.Random(seed)
    px, py = PYRE
    N = f1 - f0
    out = []
    # 1) family arriving from the road through the gate towards the pyre (slow, together)
    fam = [_man(0, rnd), _woman(1, rnd), _man(2, rnd), _woman(3, rnd), _man(4, rnd)]
    offs = [(-0.5, 0.0), (0.45, -0.7), (-0.4, -1.6), (0.5, -2.2), (0.0, -3.1)]
    for r, (ox, oy) in zip(fam, offs):
        pts = [(-46 + ox, 6.5 + oy), (-40.5 + ox, 9.5 + oy), (-40 + ox, 13 + oy), (-40 + ox, 18.5 + oy)]
        dur = max(N, 1)
        # speed ~0.75 m/s; path length scaled to the window
        L = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(3))
        need = int(L / 0.75 * 30)
        start = f0 - max(0, need - dur)  # already under way when the shot starts
        chars.walk(r, start, start + need, pts, stride=0.55, arm=10, leg=18 if "w" not in r.name else 12)
        if "w" in r.name:
            _hands_folded(r, start)
        chars.idle(r, f0, f1, seed=rnd.randint(0, 99), sway=0.4)
        out.append(r)
    # 2) two men leaving after paying respects: from the pyre area out through the gate, west along the road
    for k in range(2):
        r = _man(10 + k, rnd)
        pts = [(-38.5 + k * 0.8, 21.5), (-39.5 + k * 0.8, 14), (-40 + k * 0.8, 9.5), (-52 + k * 0.8, 7.4)]
        L = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(3))
        need = int(L / 0.9 * 30)
        start = f0 - int(need * (0.35 + 0.15 * k))
        chars.walk(r, start, start + need, pts, stride=0.6, arm=14)
        out.append(r)
    # 3) standing quietly near the pyre, hands folded, facing it
    stand_pos = [(-42.8, 21.2), (-37.3, 21.0), (-43.2, 25.6), (-36.9, 26.2)]
    for k, (x, y) in enumerate(stand_pos):
        r = _woman(20 + k, rnd) if k in (1, 2) else _man(20 + k, rnd)
        face = math.degrees(math.atan2(px - x, -(py - y)))
        r.place(f0, (x, y, 0), face)
        _hands_folded(r, f0)
        r.set(f0, neck=(10, 0, 0), head=(8, 0, 0))
        chars.idle(r, f0, f1, seed=k + 7, breathe=0.8, sway=0.3)
        out.append(r)
    # 4) small group talking softly near the bench shed (+ two seated mourners)
    grp = [(-58.5, 23.6), (-57.2, 24.8), (-59.9, 24.9)]
    for k, (x, y) in enumerate(grp):
        r = _man(30 + k, rnd)
        cx, cy = -58.5, 24.5
        r.place(f0, (x, y, 0), math.degrees(math.atan2(cx - x, -(cy - y))))
        chars.idle(r, f0, f1, seed=k + 21, sway=0.5)
        fake = [0.25 + 0.2 * math.sin(i * 0.5 + k * 2) if ((i // 45 + k) % 3 == 0) else 0.0 for i in range(f1 + 10)]
        chars.talk(r, f0, f1, fake, gain=0.6, gest=0.35 if k == 0 else 0.0, seed=k + 3, nod=0.6, arms=("R",))
        out.append(r)
    for k, x in enumerate((-63.0, -60.6)):
        r = _woman(40 + k, rnd) if k == 0 else _man(40 + k, rnd)
        r.place(f0, (x, 17.35, -0.42), 0)
        r.set(f0, hipL=(-90, 0, 0), hipR=(-90, 0, 0), knL=(90, 0, 0), knR=(90, 0, 0), shL=(-35, 0, 0),
              shR=(-35, 0, 0), elL=(-60, 0, 0), elR=(-60, 0, 0))
        chars.idle(r, f0, f1, seed=k + 31, sway=0.2)
        out.append(r)
    # 5) workers: one tends the pyre with a bamboo pole, one carries logs from the wood store
    w1 = _man(50, rnd, worker=True)
    wx, wy = px + 1.9, py + 0.4
    w1.place(f0, (wx, wy, 0), math.degrees(math.atan2(px - wx, -(py - wy))))
    pole = C.cyl("bamboo", 0.025, 0.025, 2.6, (0, 0, 0), C.mat("bamboo", "b89a5a", rough=0.7), segs=8)
    chars.attach(w1, pole, "wrR", loc=(0, -0.02, -0.08), rot=(math.radians(70), 0, 0))
    for f in range(f0, f1 + 1, 24):
        ph = ((f - f0) // 24) % 2
        w1.set(f, shR=(-55 - 15 * ph, 10, 0), elR=(-40 + 20 * ph, 0, 0), shL=(-45 - 10 * ph, -10, 0),
               elL=(-50, 0, 0), spine=(8 + 6 * ph, 0, 0))
    chars.idle(w1, f0, f1, seed=51, sway=0.3)
    out.append(w1)
    w2 = _man(51, rnd, worker=True)
    pts = [(-21.0, 43.0), (-26.0, 33.5), (-34.0, 29.5), (-38.0, 25.6)]
    L = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(3))
    need = int(L / 0.8 * 30)
    start = f0 - int(need * 0.4)
    chars.walk(w2, start, start + need, pts, stride=0.55, arm=6)
    # logs on the shoulder
    bundle = C.empty("logbundle")
    for k in range(3):
        C.cyl(f"carrylog{k}", 0.07, 0.07, 1.6, (0, k * 0.1 - 0.1, k % 2 * 0.08), C.mat("log", "6e4a2c"),
              rot=(0, math.pi / 2, 0), parent=bundle, segs=8)
    chars.attach(w2, bundle, "spine", loc=(0.0, 0.05, 0.62), rot=(0, 0, math.radians(90)))
    for f in range(start, start + need + 1, 6):
        w2.set(f, shR=(-150, 20, 0), elR=(-60, 0, 0))
    out.append(w2)
    return out


def build(f0, f1, lights=True, crowd=True):
    architecture(lights)
    pyre(f0, f1)
    if crowd:
        people(f0, f1)
