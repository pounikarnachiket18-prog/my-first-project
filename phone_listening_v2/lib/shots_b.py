"""Act 2: inside the microphone (S2b, S3a), sound to numbers (S3b), permissions (S4a), wake word (S4b)."""
import math
import random

import bpy
from mathutils import Vector

from lib import core as C, mems as MS, phone as PH


def micro_world():
    C.world_hdri("pm_studio.exr", 0.25, bg_color="#0B0E13")
    C.area("ms_key", (-4, -6, 7), (0, 0, 0.6), energy=900, size=4, color="#E8F0FF")
    C.area("ms_rim", (5, 6, 4), (0, 0, 0.6), energy=700, size=3, color="#FFC48A")
    C.area("ms_fill", (-6, -2, 1.5), (0, 0, 0.6), energy=120, size=6, color="#9DB8FF")
    C.area("ms_under", (-0.6, -1.5, -3.0), (-0.6, 0, 0), energy=60, size=2, color="#9DC4FF")


def S2b_mems_orbit(N, ph):
    """From inside the port channel, pull back and orbit to reveal the cutaway MEMS microphone."""
    micro_world()
    parts = MS.build()
    MS.air_particles(amp=0.05)
    MS.flex_diaphragm(parts["dia"], amp=0.012)
    cam = C.camera(lens=40, fstop=5.6, clip=(0.01, 200))
    tgt = C.cam_tgt(cam)
    pts = [(1, (MS.DIE_X + 0.05, -0.35, -1.0)), (int(N * 0.25), (MS.DIE_X - 0.6, -2.2, -0.2)),
           (int(N * 0.6), (-3.5, -5.6, 2.2)), (N, (-1.2, -7.2, 3.4))]
    tg = [(1, (MS.DIE_X, 0.05, 0.4)), (int(N * 0.25), (MS.DIE_X, 0.0, 0.5)), (int(N * 0.6), (0.0, 0.0, 0.55)),
          (N, (0.1, 0.0, 0.5))]
    for f, p in pts:
        C.key(cam, "location", f, p)
    for f, p in tg:
        C.key(tgt, "location", f, p)
    foc = C.cam_focus(cam)
    for f, p in tg:
        C.key(foc, "location", f, (p[0], 0.0, p[2]))
    return {"labels": [["TRK_lid", "Metal lid", int(N * 0.55)], ["TRK_asic", "ASIC (signal chip)", int(N * 0.62)],
                       ["TRK_diaphragm", "Diaphragm", int(N * 0.69)], ["TRK_port", "Sound port", int(N * 0.76)]],
            "lower_third": ["MEMS microphone", "about 3.5 × 2.7 × 1 mm", int(N * 0.3)]}


def S3a_diaphragm(N, ph):
    """Low-angle ECU of the diaphragm and backplate: air molecules compress and spread, the membrane flexes."""
    micro_world()
    parts = MS.build()
    MS.air_particles(amp=0.07, count=1100, r=0.009)
    MS.flex_diaphragm(parts["dia"], amp=0.022)
    for o in bpy.data.objects:
        if o.name.startswith("ms_lid"):
            o.hide_render = True
    cam = C.camera(lens=60, fstop=2.8, clip=(0.005, 100))
    C.key(cam, "location", 1, (MS.DIE_X - 0.6, -1.75, 0.6))
    C.key(cam, "location", N, (MS.DIE_X - 0.3, -1.5, 0.72))
    tgt = C.cam_tgt(cam)
    C.key(tgt, "location", 1, (MS.DIE_X, 0.0, 0.68))
    C.key(tgt, "location", N, (MS.DIE_X + 0.02, 0.0, 0.76))
    foc = C.cam_focus(cam)
    C.key(foc, "location", 1, (MS.DIE_X, 0.0, 0.6))
    C.key(foc, "location", N, (MS.DIE_X, 0.0, MS.DIA_Z))
    return {"labels": [["TRK_diaphragm", "Diaphragm", ph[2] if len(ph) > 2 else int(N * 0.5)],
                       ["TRK_backplate", "Backplate", (ph[3] if len(ph) > 3 else int(N * 0.7))]],
            "note": ["Motion exaggerated", int(N * 0.55)]}


# ------------------------------------------------------------------ S3b: sound becomes numbers
def text3d(name, body, loc, size=0.06, mat=None, rot=(math.pi / 2, 0, 0), font="IBMPlexMono-Medium.ttf", align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    try:
        cu.font = bpy.data.fonts.load(C.os.path.join(C.A, "fonts", font), check_existing=True)
    except Exception:
        pass
    o = bpy.data.objects.new(name, cu)
    o.location = loc
    o.rotation_euler = rot
    C.link(o)
    if mat:
        cu.materials.append(mat)
    return o


def S3b_sampling(N, ph):
    """Tracking shot along a real voice waveform: a light gate samples it, values snap to levels, then become bits."""
    import json
    C.world_hdri("pm_studio.exr", 0.15, bg_color="#0A0B0D")
    wave = json.load(open(C.os.path.join(C.A, "wave_snip.json")))
    X0, X1, Z0, AMP = -2.4, 2.4, 0.95, 0.55
    slab = C.mat("sb_slab", "#15171A", rough=0.28, metal=0.6, aniso=0.6, rough_var=0.08, bump=0.03, bump_scale=400)
    C.plane("sb_floor", 14, 8, (0, 2.0, 0), slab)
    C.area("sb_key", (-2.5, -3.0, 3.2), (0, 0, 0.9), energy=260, size=3, color="#E9EEF6")
    C.area("sb_rim", (3.5, 3.0, 1.2), (0, 0, 0.9), energy=90, size=2, color="#FFCF99")
    # quantisation levels (16): fine lines on a glass sheet behind the samples
    lv = C.mat("sb_level", "#9AA6B8", rough=0.4, emit="#9AA6B8", emit_strength=0.25)
    levels = [Z0 + AMP * k / 8 for k in range(-8, 9)]
    for z in levels:
        C.box("sb_lv", (X1 - X0 + 0.4, 0.002, 0.0025), (0, 0.22, z), lv)
    # the analogue signal: a thin warm filament drawn on cue
    fil = C.mat("sb_filament", "#FFE2BC", rough=0.3, emit="#FFD9A8", emit_strength=5.0)
    pts = [Vector((X0 + (X1 - X0) * i / (len(wave) - 1), 0.0, Z0 + AMP * v)) for i, v in enumerate(wave)]
    curve = C.tube("sb_wave", pts, 0.006, fil, res=4, bevel_res=3)
    cu = curve.data
    f_draw0 = max(1, ph[0])
    f_draw1 = (ph[1] + 14) if len(ph) > 1 else int(N * 0.25)
    cu.bevel_factor_end = 0.0
    cu.keyframe_insert("bevel_factor_end", frame=f_draw0)
    cu.bevel_factor_end = 1.0
    cu.keyframe_insert("bevel_factor_end", frame=f_draw1)
    # sampling gate sweeps between the 3rd and 4th phrase
    g0 = ph[2] if len(ph) > 2 else int(N * 0.35)
    g1 = (ph[3] + 30) if len(ph) > 3 else int(N * 0.7)
    gate = C.box("sb_gate", (0.006, 0.3, 1.5), (X0 - 0.2, 0.0, Z0), C.mat("sb_gatem", "#CFE0FF", emit="#CFE0FF", emit_strength=3.0))
    C.key(gate, "location", g0, (X0 - 0.2, 0, Z0), "LINEAR")
    C.key(gate, "location", g1, (X1 + 0.2, 0, Z0), "LINEAR")
    C.show_between(gate, g0, g1 + 1)
    alu = C.mat("sb_alu", "#C9CDD2", rough=0.22, metal=1.0, aniso=0.5)
    pearl = C.mat("sb_pearl", "#F4F1EA", rough=0.15, coat=1.0, emit="#FFF3E0", emit_strength=0.4)
    nS = 36
    fq = (ph[3] + 40) if len(ph) > 3 else int(N * 0.78)
    fb = ph[4] if len(ph) > 4 else int(N * 0.85)
    bitm = C.mat("sb_bits", "#DDE6F2", rough=0.5, emit="#DDE6F2", emit_strength=1.6)
    for i in range(nS):
        t = (i + 0.5) / nS
        x = X0 + (X1 - X0) * t
        v = wave[int(t * (len(wave) - 1))]
        z = Z0 + AMP * v
        q = min(levels, key=lambda L: abs(L - z))
        fi = int(g0 + (g1 - g0) * (x - X0 + 0.2) / (X1 - X0 + 0.4))
        rod = C.cyl(f"sb_rod{i}", 0.006, 1.0, (x, 0, Z0), alu, verts=12)
        rod.data.transform(__import__("mathutils").Matrix.Translation((0, 0, 0.5)))
        C.key(rod, "scale", fi - 1, (1, 1, 0.0001))
        C.key(rod, "scale", fi + 4, (1, 1, (z - Z0) or 0.0001))
        C.key(rod, "scale", fq + i // 3, (1, 1, (z - Z0) or 0.0001))
        C.key(rod, "scale", fq + i // 3 + 6, (1, 1, (q - Z0) or 0.0001))
        ball = C.sphere(f"sb_ball{i}", 0.02, (x, 0, z), pearl, seg=24)
        C.show_between(ball, fi)
        C.key(ball, "location", fq + i // 3, (x, 0, z))
        C.key(ball, "location", fq + i // 3 + 6, (x, 0, q))
        code = format(int(round((q - Z0) / AMP * 8)) + 8, "04b")
        tx = text3d(f"sb_bit{i}", code, (x, -0.02, q + 0.1), 0.075, bitm, rot=(math.pi / 2, 0, math.radians(-28)))
        C.show_between(tx, fb + int(i * 0.8))
    # the analogue filament dims once the numbers take over
    p = fil.node_tree.nodes["Principled BSDF"]
    for f, v in ((fb, 5.0), (fb + 30, 0.6)):
        p.inputs["Emission Strength"].default_value = v
        p.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    cam = C.camera(lens=35, fstop=2.0)
    tgt = C.cam_tgt(cam)
    foc = C.cam_focus(cam)
    # oblique tracking: the wave recedes into depth; a high, wide look at the end
    keys = [(1, (X0 - 0.55, -0.95, 0.6), (X0 + 1.1, 0, 0.95)),
            (g0, (X0 - 0.15, -0.95, 0.62), (X0 + 1.4, 0, 0.95)),
            (g1, (X1 - 1.6, -0.95, 0.68), (X1 - 0.2, 0, 0.95)),
            (N, (X1 + 0.9, -1.9, 2.3), (-0.2, 0, 0.95))]
    for f, c, t in keys:
        C.key(cam, "location", f, c)
        C.key(tgt, "location", f, t)
        C.key(foc, "location", f, (t[0], 0, t[2]))
    return {"lower_third": ["Sampling", "16,000+ measurements every second", g0 + 6]}


# ------------------------------------------------------------------ S4a: permission + indicator
def S4a_permission(N, ph):
    """Night desk: the phone on a stand asks for microphone permission; after 'allow', the status dot lights."""
    C.world_hdri("moonless_golf_1k.hdr", 0.04, bg_color="#06070A")
    wood = C.tex_mat("dk_wood", "textures/pbr/hardwood2_diffuse.jpg", rough_map="textures/pbr/hardwood2_roughness.jpg",
                     bump_map="textures/pbr/hardwood2_bump.jpg", scale=(1.2, 1.2, 1.2), tint="#5A3620", coat=0.4,
                     coat_rough=0.15, coords="Object", bump=0.15)
    C.box("dk_desk", (1.6, 0.8, 0.04), (0, 0.15, 0.73), wood, bevel=0.003)
    C.plane("dk_wall", 6, 3, (0, 0.6, 1.5), C.mat("dk_wallm", "#2A2D33", rough=0.9, bump=0.05, bump_scale=8),
            rot=(math.pi / 2, 0, 0))
    C.plane("dk_floor", 6, 6, (0, 0, 0), C.mat("dk_floorm", "#1A1714", rough=0.7))
    # desk lamp
    blk = C.mat("dk_black", "#141414", rough=0.35, metal=0.6)
    C.cyl("dk_lbase", 0.07, 0.02, (0.42, 0.32, 0.76), blk, verts=48, bevel=0.004)
    C.tube("dk_larm", [(0.42, 0.32, 0.76), (0.44, 0.34, 1.05), (0.3, 0.22, 1.2), (0.22, 0.14, 1.12)], 0.007, blk)
    shade = C.lathe("dk_shade", [(0.0, 0.05), (0.03, 0.05), (0.075, -0.04), (0.08, -0.05), (0.074, -0.05), (0.069, -0.04),
                                 (0.026, 0.04), (0.0, 0.042)], blk, steps=64)
    shade.location = (0.22, 0.14, 1.12)
    shade.rotation_euler = (math.radians(25), math.radians(-30), 0)
    C.sphere("dk_bulb", 0.022, (0.215, 0.135, 1.09), C.mat("dk_bulbm", "#FFF1D6", emit="#FFD7A0", emit_strength=30))
    C.spot("dk_lampspot", (0.21, 0.13, 1.08), (0.02, -0.02, 0.75), energy=140, angle=80, blend=0.8, color="#FFC98C", radius=0.03)
    C.area("dk_moon", (-1.2, 0.2, 1.6), (0, 0.1, 0.8), energy=25, size=1.2, color="#8FA8D8")
    # laptop glow behind, a mug, a notebook, a plant
    C.box("dk_lapbase", (0.34, 0.24, 0.015), (-0.42, 0.3, 0.757), C.mat("dk_alu", "#8E9399", rough=0.3, metal=1.0), bevel=0.004)
    lap = C.box("dk_lapscreen", (0.34, 0.012, 0.22), (-0.42, 0.42, 0.87), C.mat("dk_lapscr", "#1B2130", rough=0.2,
                                                                                  emit="#4A6AA8", emit_strength=1.2), bevel=0.004)
    lap.rotation_euler = (math.radians(-12), 0, 0)
    mug = C.lathe("dk_mug", [(0, 0), (0.04, 0), (0.042, 0.004), (0.042, 0.095), (0.038, 0.095), (0.037, 0.008), (0, 0.008)],
                  C.mat("dk_mugm", "#D8D2C6", rough=0.15, coat=0.6), steps=64)
    mug.location = (0.24, -0.02, 0.75)
    C.box("dk_note", (0.15, 0.21, 0.012), (-0.2, 0.02, 0.756), C.mat("dk_notem", "#2E4A5E", rough=0.7), bevel=0.002).rotation_euler = (0, 0, 0.3)
    MSc = __import__("lib.cafe", fromlist=["plant"])
    MSc.plant((-0.62, 0.42, 0.75), 0.7, "ScatterPlant")
    # phone on a stand, leaning back 18 degrees, facing the camera (-Y)
    stand = C.mat("dk_stand", "#3A3D42", rough=0.25, metal=1.0, aniso=0.4)
    C.box("dk_standbase", (0.08, 0.09, 0.006), (0.0, 0.03, 0.753), stand, bevel=0.002)
    sp = C.box("dk_standback", (0.07, 0.006, 0.12), (0.0, 0.045, 0.81), stand, bevel=0.002)
    sp.rotation_euler = (math.radians(-18), 0, 0)
    C.box("dk_standlip", (0.07, 0.012, 0.012), (0.0, -0.005, 0.758), stand, bevel=0.002)
    phn, gl, sm = PH.build("PhoneDesk", "textures/screen_perm0.png")
    sm2 = C.screen_matN("PhoneDesk_screenN", ["textures/screen_perm0.png", "textures/screen_perm1.png",
                                               "textures/screen_perm2.png"], 1.0)
    C.assign(gl, sm2)
    phn.location = (0.0, -0.005 + PH.L / 2 * math.sin(math.radians(18)), 0.762 + PH.L / 2 * math.cos(math.radians(18)))
    phn.rotation_euler = (math.radians(90 - 18), 0, 0)
    bpy.context.view_layer.update()
    tap = (ph[3] - 4) if len(ph) > 3 else int(N * 0.6)
    C.key_screen_step(sm2, 0, 1)
    C.key_screen_step(sm2, 1, tap)
    C.key_screen_step(sm2, 2, tap + 8)
    dot = phn.matrix_world @ Vector((0.0717 * (70 + 85 - 540) / 1080 * -1, PH.L / 2 - 0.0062, 0.0045))
    dot = phn.matrix_world @ Vector((0.0716 * ((540 + 85) / 1080 - 0.5), PH.L / 2 - PH.L * 91 / 2340, 0.0045))
    C.empty("TRK_dot", tuple(dot))
    scr = phn.matrix_world @ Vector((0, 0.0, 0.0045))
    cam = C.camera(lens=50, fstop=2.0)
    tgt = C.cam_tgt(cam)
    foc = C.cam_focus(cam)
    f_push = (ph[4] - 8) if len(ph) > 4 else int(N * 0.75)
    for f, c, t in ((1, (-0.34, -0.62, 0.8), scr), (f_push, (-0.06, -0.36, 0.83), scr),
                    (min(N, f_push + 34), (dot.x - 0.01, dot.y - 0.11, dot.z + 0.015), dot), (N, (dot.x - 0.006, dot.y - 0.095, dot.z + 0.012), dot)):
        C.key(cam, "location", f, c)
        C.key(tgt, "location", f, tuple(t))
        C.key(foc, "location", f, tuple(t))
    return {"labels": [["TRK_dot", "Mic in use", min(N - 10, f_push + 30)]]}


# ------------------------------------------------------------------ S4b: wake word (logic board + ring buffer)
def S4b_wakeword(N, ph):
    """Macro over the logic board; a low-power chip keeps a ring buffer of a few seconds, overwritten
    continuously, until the wake word matches and it wakes the main processor. (1 unit = 1 mm)"""
    rnd = random.Random(11)
    C.world_hdri("pm_studio.exr", 0.3, bg_color="#07090C")
    C.area("wk_key", (-25, -30, 40), (0, 0, 0), energy=9000, size=18, color="#EAF0FF")
    C.area("wk_rim", (30, 25, 20), (0, 0, 0), energy=12000, size=12, color="#FFC890")
    bpy.context.scene.view_settings.exposure = -0.3
    board = C.mat("wk_board", "#071812", rough=0.45, coat=0.35, coat_rough=0.35, bump=0.06, bump_scale=0.5)
    C.box("wk_pcb", (80, 60, 1.0), (0, 0, -0.5), board)
    gold = C.mat("wk_gold", "#D9B05A", rough=0.2, metal=1.0)
    epoxy = C.mat("wk_epoxy", "#16171A", rough=0.45, bump=0.05, bump_scale=3)
    shield = C.mat("wk_shield", "#B9BDC2", rough=0.25, metal=1.0, aniso=0.5, rough_var=0.05)
    tin = C.mat("wk_tin", "#D5D7DA", rough=0.2, metal=1.0)
    cer = C.mat("wk_cer", "#8C7A5E", rough=0.5)
    # copper traces under the solder mask
    trace = C.mat("wk_trace", "#1C4A36", rough=0.35, coat=0.6)
    for i in range(60):
        y = rnd.uniform(-28, 28)
        x0 = rnd.uniform(-38, 10)
        C.box("wk_tr", (rnd.uniform(8, 30), 0.25, 0.03), (x0 + 10, y, 0.015), trace)
    # main SoC under a stamped shield, memory, PMIC, the small always-on DSP
    soc = C.box("wk_socshield", (16, 16, 1.4), (12, 4, 0.7), shield, bevel=0.4)
    C.box("wk_mem", (10, 12, 1.0), (-8, 14, 0.5), epoxy, bevel=0.15)
    C.box("wk_pmic", (7, 7, 0.9), (-14, -12, 0.45), epoxy, bevel=0.12)
    dsp = C.box("wk_dsp", (3.2, 3.2, 0.7), (-6, -3, 0.35), epoxy, bevel=0.08)
    for i in range(4):
        C.box("wk_dspball", (0.3, 0.3, 0.1), (-7.2 + i * 0.8, -4.62, 0.05), tin)
    C.empty("TRK_dsp", (-6, -3, 0.8))
    C.empty("TRK_soc", (12, 4, 1.5))
    for i in range(140):           # SMD passives
        x, y = rnd.uniform(-35, 35), rnd.uniform(-26, 26)
        if abs(x - 12) < 10 and abs(y - 4) < 10:
            continue
        if abs(x + 6) < 3 and abs(y + 3) < 3:
            continue
        L_, W_ = rnd.choice(((1.0, 0.5), (0.6, 0.3), (1.6, 0.8)))
        rot = rnd.choice((0, math.pi / 2))
        C.box("wk_cap", (L_ * 0.6, W_, W_), (x, y, W_ / 2), cer, rot=(0, 0, rot))
        for sgn in (-1, 1):
            dx = sgn * L_ * 0.4
            C.box("wk_capend", (L_ * 0.2, W_ * 1.02, W_ * 1.02), (x + dx * math.cos(rot), y + dx * math.sin(rot), W_ / 2), tin,
                  rot=(0, 0, rot))
    # the trace that carries the wake signal from DSP to SoC
    path = [Vector((-4.4, -3, 0.06)), Vector((0, -3, 0.06)), Vector((2, -1, 0.06)), Vector((4, 4, 0.06))]
    wake = C.tube("wk_wake", path, 0.18, C.mat("wk_wakem", "#9FD8FF", emit="#9FD8FF", emit_strength=4.0), res=8)
    f_wake = (ph[4] + 10) if len(ph) > 4 else int(N * 0.8)
    wake.data.bevel_factor_end = 0.0
    wake.data.keyframe_insert("bevel_factor_end", frame=f_wake)
    wake.data.bevel_factor_end = 1.0
    wake.data.keyframe_insert("bevel_factor_end", frame=f_wake + 12)
    # SoC wakes: a soft glow under the shield edge
    glow = C.box("wk_socglow", (16.6, 16.6, 0.15), (12, 4, 0.08), C.mat("wk_socglowm", "#9FD8FF", emit="#9FD8FF", emit_strength=0.0))
    pm = glow.data.materials[0].node_tree.nodes["Principled BSDF"]
    for f, v in ((f_wake + 10, 0.0), (f_wake + 16, 6.0), (N, 3.0)):
        pm.inputs["Emission Strength"].default_value = v
        pm.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    # ring buffer: 48 glass slats around the DSP, written by a rotating head, fading behind it
    ring = C.empty("wk_ring", (-6, -3, 0.9))
    nsl = 48
    period = 48                 # frames per revolution (stands in for "a few seconds")
    f_rise = ph[1] if len(ph) > 1 else int(N * 0.25)
    C.key(ring, "location", 1, (-6, -3, -4.0))
    C.key(ring, "location", f_rise, (-6, -3, -4.0))
    C.key(ring, "location", f_rise + 18, (-6, -3, 0.9))
    glassm = C.mat("wk_slatglass", "#AFC3D8", rough=0.12, trans=0.9, ior=1.45)
    for i in range(nsl):
        a = i * math.tau / nsl
        r = 6.0
        h = 0.6 + 2.6 * abs(math.sin(i * 0.9) * math.cos(i * 0.37))
        sl = C.box(f"wk_slat{i}", (0.5, 0.06, 3.4), (r * math.cos(a), r * math.sin(a), 1.7), glassm)
        sl.rotation_euler = (0, 0, a + math.pi / 2)
        sl.parent = ring
        bar_m = C.mat(f"wk_bar{i}", "#FFD9A8", emit="#FFD9A8", emit_strength=0.0)
        bar = C.box(f"wk_barl{i}", (0.42, 0.07, h), (r * math.cos(a), r * math.sin(a), 0.1 + h / 2), bar_m)
        bar.rotation_euler = (0, 0, a + math.pi / 2)
        bar.parent = ring
        pb = bar_m.node_tree.nodes["Principled BSDF"]
        f = f_rise + 18 + int(i * period / nsl)
        while f < N + period:
            for df, v in ((0, 0.0), (1, 3.5), (period - 6, 0.3), (period - 1, 0.0)):
                pb.inputs["Emission Strength"].default_value = v
                pb.inputs["Emission Strength"].keyframe_insert("default_value", frame=f + df)
            f += period
        if i < 10:   # the wake word's own slices flash cool when it matches
            pb.inputs["Emission Color"].default_value = C.lin("#FFD9A8")
            pb.inputs["Emission Color"].keyframe_insert("default_value", frame=f_wake - 1)
            pb.inputs["Emission Color"].default_value = C.lin("#9FD8FF")
            pb.inputs["Emission Color"].keyframe_insert("default_value", frame=f_wake)
    head = C.box("wk_head", (0.9, 0.9, 3.8), (6.0, 0, 1.9), C.mat("wk_headm", "#FFFFFF", emit="#FFF2DE", emit_strength=6))
    hp = C.empty("wk_headpivot", (0, 0, 0), parent=ring)
    head.parent = hp
    C.key(hp, "rotation_euler", f_rise + 18, (0, 0, 0), "LINEAR")
    C.key(hp, "rotation_euler", N + period, (0, 0, math.tau * (N + period - f_rise - 18) / period), "LINEAR")
    cam = C.camera(lens=50, fstop=4.0, clip=(0.1, 1000))
    tgt = C.cam_tgt(cam)
    foc = C.cam_focus(cam)
    keys = [(1, (-30, -38, 9), (-8, -4, 0.5)), (f_rise, (-16, -24, 6), (-6, -3, 0.5)),
            (f_rise + 30, (-14, -22, 14), (-6, -3, 2.0)), (f_wake, (-12, -26, 18), (-3, -1, 2.0)),
            (N, (-4, -34, 24), (3, 1, 1.0))]
    for f, c, t in keys:
        C.key(cam, "location", f, c)
        C.key(tgt, "location", f, t)
        C.key(foc, "location", f, t)
    return {"labels": [["TRK_dsp", "Low-power chip", f_rise - 10], ["TRK_soc", "Main processor wakes", f_wake + 18]],
            "lower_third": ["Wake word", "audio stays on the chip until it matches", f_rise + 30]}
