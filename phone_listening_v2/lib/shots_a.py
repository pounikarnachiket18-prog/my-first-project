"""Act 1 and the reveal: the Irani cafe (S1a, S1b, S7a, S7b) and the bedside table next morning
(S1c, S1d, S2a). Each builder gets N (frames) and ph (phrase start frames, shot-relative, 1-based).
"""
import math

import bpy
from mathutils import Vector

from lib import core as C, cafe as K, people as P, phone as PH

YOU_PHONE = (-0.06, -0.2, K.TOP_Z + 0.0041)
HER_PHONE = (0.19, 0.11, K.TOP_Z + 0.0041)


# ------------------------------------------------------------------ cafe
def cafe_set(N, her_screen="textures/screen_off.png", her_screen_b=None, mood="golden", people=True):
    sc = bpy.context.scene
    if mood == "golden":
        C.world_hdri("venice_sunset_1k.hdr", 1.1, rot_z=180)
        sun_e, sun_c = 5.5, "#FFC27A"
    else:
        C.world_hdri("venice_sunset_1k.hdr", 0.9, rot_z=180)
        sun_e, sun_c = 4.2, "#FFB062"
    mt = K.M()
    K.room(mt, sun_strength=sun_e, sun_color=sun_c, sun_rot=(79, 0, 104))
    K.set_dressing(mt, N + 2)
    K.menu_board(mt, "textures/menu_board.png")
    K.clock(mt, (-4.47, -0.7, 2.45))
    K.wall_mirror(mt, (-4.47, 0.55, 1.95), 1.3, 0.9)
    K.pendant((0.0, 0.0, 2.25), cord=1.05, strength=22)
    K.pendant((-2.35, 1.7, 2.3), cord=1.0, strength=18)
    K.plant((1.3, 2.05, 0), 1.7)
    K.plant((1.3, -2.6, 0), 1.4, "ScatterPlant")
    # warm bounce from the sunlit floor/walls (keeps the interior from going muddy and noisy)
    C.area("cf_bounce", (0.8, 0.0, 0.05), (0.0, 0.0, 2.0), energy=55, size=2.5, color="#FFB77A")
    C.area("cf_ceilfill", (-1.0, 0.8, 3.5), (-1.0, 0.8, 0.0), energy=120, size=4.0, color="#FFD8A8")
    K.bentwood_chair("ch_you", (-0.64, 0.0, 0), 0.0, mt)
    K.bentwood_chair("ch_her", (0.64, 0.0, 0), math.pi, mt)
    g1 = K.chai_glass("g_you", (-0.2, 0.02, K.TOP_Z), mt, 0.7)
    g2 = K.chai_glass("g_her", (0.2, -0.12, K.TOP_Z), mt, 0.5)
    K.bun_plate("bun", (0.02, 0.17, K.TOP_Z), mt)
    phA, glA, smA = PH.build("PhoneYou", "textures/screen_off.png", body="#2B3440", back="#3B4756")
    phA.location = YOU_PHONE
    phA.rotation_euler = (0, 0, math.radians(-75))
    phB, glB, smB = PH.build("PhoneHer", her_screen, body="#C9B8A6", back="#E4D6C4", screen_b=her_screen_b)
    phB.location = HER_PHONE
    phB.rotation_euler = (0, 0, math.radians(180 + 8))
    out = {"mt": mt, "phA": phA, "phB": phB, "smA": smA, "smB": smB, "g1": g1, "g2": g2}
    if people:
        you = P.load("friend_you", "#2E4057", "#3B3A36", loc=(-0.62, 0.0, 0), yaw=math.radians(90))
        her = P.load("friend_her", "#C9822B", "#2F3B4C", loc=(0.62, 0.0, 0), yaw=math.radians(-90))
        out["you"], out["her"] = you, her
    return out


def perform(set_, N, her_talks=True, you_talks=False, seed=1, gestures=True):
    """Natural conversation: base pose, gestures, nods, blinks and lip motion."""
    you, her = set_["you"], set_["her"]
    LAP = {"upper": (0.18, 0.12, -1.0), "fore": (1.0, -0.3, -0.32), "hand": (1.0, -0.15, -0.45), "curl": 0.5}
    EDGE = {"upper": (0.35, 0.14, -1.0), "fore": (0.85, -0.55, 0.12), "hand": (1.0, -0.4, -0.1)}
    set_["LAP"], set_["EDGE"] = LAP, EDGE
    for (root, arm, objs), nod in ((you, -10), (her, -8)):
        P.seated(arm, root, head_nod=nod, l_arm=LAP, r_arm=EDGE)
        P.seat_height(arm, root, 0.478)
        P.key_pose(arm, 1)
    # her: a hand gesture while talking, head tilts
    r, a, o = her
    beats = ([int(N * x) for x in (0.18, 0.42, 0.66)] if N > 40 else [int(N * 0.3)]) if gestures else []
    for i, b in enumerate(beats):
        P.seated(a, r, head_nod=-6, head_turn=(-6 if i % 2 else 5), l_arm=LAP,
                 r_arm={"upper": (0.5, 0.25, -0.85), "fore": (0.75, 0.05, 0.62), "hand": (0.5, -0.15, 0.75),
                        "curl": 0.3})
        P.key_pose(a, b)
        P.seated(a, r, head_nod=-8, l_arm=LAP, r_arm=EDGE)
        P.key_pose(a, b + 16)
    # you: listening, small nods
    r, a, o = you
    for i, b in enumerate(range(20, N, 34)):
        P.seated(a, r, head_nod=-14 if i % 2 == 0 else -8, head_turn=3 if i % 3 == 0 else -2, l_arm=LAP, r_arm=EDGE)
        P.key_pose(a, b)
    P.blink(you[2], 1, N, seed + 1)
    P.blink(her[2], 1, N, seed + 2)
    if her_talks:
        P.talk(her[2], 4, N - 4, seed=seed)
        P.smile(her[2], 1, 0.15)
    if you_talks:
        P.talk(you[2], 4, N - 4, seed=seed + 5)
    P.smile(you[2], 1, 0.25)


def S1a_cafe_wide(N, ph):
    """Low-angle dolly over the checkered floor toward the window table."""
    s = cafe_set(N)
    perform(s, N, her_talks=True)
    cam = C.camera(lens=24, fstop=2.2)
    C.key(cam, "location", 1, (-1.55, -2.85, 0.24))
    C.key(cam, "location", N, (-1.05, -1.95, 0.36))
    tgt = C.cam_tgt(cam)
    C.key(tgt, "location", 1, (0.25, 0.15, 1.05))
    C.key(tgt, "location", N, (0.1, 0.05, 0.98))
    C.cam_focus(cam).location = (0.0, 0.0, 0.95)


def S1b_cafe_macro(N, ph):
    """Macro rack focus: chai steam in the foreground, then the phone; friends soft behind."""
    s = cafe_set(N)
    perform(s, N, her_talks=True, seed=4, gestures=False)
    K.steam("steam1", (0.2, -0.12, K.TOP_Z + 0.07), 1, N + 2, height=0.16)
    cam = C.camera(lens=50, fstop=1.8)
    C.key(cam, "location", 1, (-0.5, -0.47, 0.80))
    C.key(cam, "location", N, (-0.45, -0.43, 0.795))
    tgt = C.cam_tgt(cam)
    C.key(tgt, "location", 1, (0.5, 0.06, 1.0))
    C.key(tgt, "location", N, (0.48, 0.02, 0.97))
    foc = C.cam_focus(cam)
    f_pull = max(2, ph[1] - 10) if len(ph) > 1 else int(N * 0.45)
    C.key(foc, "location", 1, (0.2, -0.12, K.TOP_Z + 0.07))
    C.key(foc, "location", f_pull, (0.2, -0.12, K.TOP_Z + 0.07))
    C.key(foc, "location", f_pull + 16, (YOU_PHONE[0], YOU_PHONE[1], K.TOP_Z + 0.005))


def S7a_reveal(N, ph):
    """Crane up from the friend's phone (her search for Goa hotels) to both phones and both friends."""
    s = cafe_set(N, her_screen="textures/screen_friend_search.png")
    perform(s, N, her_talks=False, you_talks=True, seed=9)
    C.empty("TRK_phoneYou", (YOU_PHONE[0], YOU_PHONE[1], YOU_PHONE[2] + 0.01))
    C.empty("TRK_phoneHer", (HER_PHONE[0], HER_PHONE[1], HER_PHONE[2] + 0.01))
    cam = C.camera(lens=40, fstop=2.0)
    # start low and close on her phone, rise and pull back to a high angle over the table
    C.key(cam, "location", 1, (0.05, -0.32, 0.86))
    C.key(cam, "location", int(N * 0.45), (-0.05, -0.62, 1.3))
    C.key(cam, "location", N, (-0.15, -1.05, 1.95))
    tgt = C.cam_tgt(cam)
    C.key(tgt, "location", 1, (0.19, 0.11, K.TOP_Z))
    C.key(tgt, "location", int(N * 0.45), (0.05, 0.0, 0.8))
    C.key(tgt, "location", N, (0.0, 0.05, 0.85))
    foc = C.cam_focus(cam)
    C.key(foc, "location", 1, (0.19, 0.11, K.TOP_Z))
    C.key(foc, "location", N, (0.0, 0.0, K.TOP_Z + 0.05))
    return {"link": ["TRK_phoneYou", "TRK_phoneHer", ph[2] if len(ph) > 2 else int(N * 0.55)],
            "lower_third": ["Same place · same Wi-Fi", "your friend's search, now your ad", ph[2] if len(ph) > 2 else 90]}


def S7b_close(N, ph):
    """Exterior: looking in through the cafe window at golden hour; slow push-in, closing line."""
    s = cafe_set(N, mood="dusk")
    perform(s, N, her_talks=True, you_talks=False, seed=13)
    P.smile(s["you"][2], 1, 0.4)
    P.smile(s["her"][2], 1, 0.3)
    cam = C.camera(lens=60, fstop=2.8)
    C.key(cam, "location", 1, (3.9, -0.8, 1.88))
    C.key(cam, "location", N, (3.3, -0.55, 1.8))
    tgt = C.cam_tgt(cam)
    C.key(tgt, "location", 1, (-0.2, 0.05, 1.02))
    C.key(tgt, "location", N, (-0.25, 0.0, 1.0))
    C.cam_focus(cam).location = (-0.55, 0.0, 1.15)


# ------------------------------------------------------------------ bedside table, next morning
def bedside_set(N, screen_a="textures/screen_off.png", screen_b="textures/screen_lock_notif.png", cable=True):
    C.world_hdri("spruit_sunrise_1k.hdr", 0.5, rot_z=90, saturation=0.8)
    teak = C.tex_mat("bd_teak", "textures/pbr/hardwood2_diffuse.jpg", rough_map="textures/pbr/hardwood2_roughness.jpg",
                     bump_map="textures/pbr/hardwood2_bump.jpg", scale=(1.6, 1.6, 1.6), tint="#8A5A36", coat=0.35,
                     coat_rough=0.2, coords="Object", bump=0.2)
    top = C.box("bd_top", (0.56, 0.44, 0.03), (0, 0, 0.55), teak, bevel=0.004)
    C.box("bd_body", (0.54, 0.42, 0.5), (0, 0.0, 0.27), teak, bevel=0.004)
    sheet = C.mat("bd_sheet", "#E9E6E0", rough=0.85, sheen=0.6, bump=0.6, bump_scale=6)
    bed = C.box("bd_bed", (1.9, 2.0, 0.5), (-1.3, 0.2, 0.32), sheet, bevel=0.08, segs=6)
    C.sphere("bd_pillow", 0.32, (-0.72, 0.45, 0.68), C.mat("bd_pillowm", "#DCD7CE", rough=0.9, sheen=0.5),
             scale=(0.7, 1.0, 0.32))
    C.plane("bd_floor", 6, 6, (0, 0, 0), C.mat("bd_floorm", "#6B5643", rough=0.55))
    C.plane("bd_wall", 6, 3, (0, 0.6, 1.5), C.mat("bd_wallm", "#B9C2C4", rough=0.9, bump=0.08, bump_scale=10),
            rot=(math.pi / 2, 0, 0))
    steel = C.mat("bd_steel", "#C8CBCE", rough=0.18, metal=1.0, aniso=0.5)
    tumbler = C.lathe("bd_tumbler", [(0, 0), (0.03, 0), (0.033, 0.004), (0.038, 0.11), (0.0365, 0.11), (0.0315, 0.006),
                                     (0, 0.006)], steel, steps=96)
    tumbler.location = (0.17, 0.12, 0.565)
    tumbler.hide_render = True                      # the chai glass takes its place
    chai = K.chai_glass("bd_chai", (0.085, 0.1, 0.565), K.M(), 0.7)
    book = C.box("bd_book", (0.15, 0.22, 0.025), (-0.13, 0.08, 0.578), C.mat("bd_bookm", "#7A2E2A", rough=0.6), bevel=0.003)
    book.rotation_euler = (0, 0, 0.25)
    C.box("bd_pages", (0.142, 0.212, 0.019), (-0.13, 0.08, 0.578), C.mat("bd_pagesm", "#EDE4CF", rough=0.9),
          bevel=0.001).rotation_euler = (0, 0, 0.25)
    ph, gl, sm = PH.build("PhoneBed", screen_a, body="#2B3440", back="#3B4756", screen_b=screen_b)
    ph.location = (0.02, -0.03, 0.565 + 0.0041)
    ph.rotation_euler = (0, 0, math.radians(-8))
    # charging cable plugged into USB-C
    bpy.context.view_layer.update()
    if not cable:
        return _bedside_light(ph, sm)
    bot = ph.matrix_world @ Vector((0, -PH.L / 2 - 0.006, 0))
    C.box("bd_plug", (0.0085, 0.02, 0.0045), (bot.x, bot.y - 0.006, bot.z), C.mat("bd_plugm", "#EDEDED", rough=0.45),
          bevel=0.0015).rotation_euler = (0, 0, math.radians(-8))
    p0 = Vector((bot.x, bot.y - 0.015, bot.z))
    C.tube("bd_cable", [p0, p0 + Vector((0.01, -0.06, -0.002)), Vector((0.1, -0.2, 0.566)), Vector((0.24, -0.23, 0.56)),
                        Vector((0.3, -0.25, 0.4))], 0.0018, C.mat("bd_cablem", "#F2F2F2", rough=0.4))
    return _bedside_light(ph, sm)


def _bedside_light(ph, sm):
    # morning sun through window blinds: warm stripes across the table
    C.sun("bd_sun", (58, 0, 168), 3.6, "#FFD9A6", angle=0.3)
    for i in range(26):
        C.box("bd_slat", (1.6, 0.04, 0.012), (0.2, 1.0, 0.75 + i * 0.045), C.mat("bd_slatm", "#D8D3C9", rough=0.6),
              rot=(math.radians(-20), 0, 0))
    C.box("bd_blindwall_l", (0.05, 0.05, 3), (-0.9, 1.45, 1.5), C.mat("bd_wallm2", "#B9C2C4", rough=0.9))
    C.area("bd_fill", (0.4, -0.6, 1.4), (0, 0, 0.55), energy=6, size=1.5, color="#BFD3EE")
    return {"phone": ph, "sm": sm}


def S1c_bedside_overhead(N, ph):
    """Top-down: the phone on the bedside table at dawn; light stripes; it lights up with the ad."""
    s = bedside_set(N)
    sm = s["sm"]
    f_on = max(3, ph[1] - 6) if len(ph) > 1 else int(N * 0.45)
    C.key_emission(sm, [(1, 0.0), (f_on, 0.0), (f_on + 3, 1.0)])
    C.key_screen_mix(sm, [(1, 1.0)])
    cam = C.camera(lens=35, fstop=4.0)
    C.key(cam, "location", 1, (0.03, -0.06, 1.18))
    C.key(cam, "location", N, (0.025, -0.045, 1.02))
    tgt = C.cam_tgt(cam)
    tgt.location = (0.02, -0.03, 0.56)
    cam.constraints[0].up_axis = "UP_Y"
    C.cam_focus(cam).location = (0.02, -0.03, 0.57)


def S1d_notif_ecu(N, ph):
    """Extreme close-up on the notification; slow orbit across the cover glass."""
    s = bedside_set(N)
    sm = s["sm"]
    C.key_screen_mix(sm, [(1, 1.0)])
    C.key_emission(sm, [(1, 1.0)])
    phn = s["phone"]
    bpy.context.view_layer.update()
    notif = phn.matrix_world @ Vector((-0.004, 0.013, 0.0045))
    cam = C.camera(lens=100, fstop=2.8)

    def orbit(f):
        t = C.smooth((f - 1) / max(1, N - 1))
        a = math.radians(-60 + 26 * t)
        r = 0.2 - 0.03 * t
        return (notif.x + r * math.cos(a) * 0.55, notif.y + r * math.sin(a), notif.z + 0.11 - 0.02 * t)
    C.anim_fn(cam, "location", 1, N, orbit, step=4, interp="BEZIER")
    C.cam_tgt(cam).location = notif
    C.cam_focus(cam).location = notif


def S2a_port_track(N, ph):
    """Macro tracking shot along the bottom edge (USB-C, speaker grille) and into the mic port.
    The camera is rolled 90 degrees so the edge runs vertically through the 9:16 frame."""
    s = bedside_set(N, cable=False)
    sm = s["sm"]
    C.key_emission(sm, [(1, 0.6)])
    C.key_screen_mix(sm, [(1, 1.0)])
    phn = s["phone"]
    bpy.context.view_layer.update()
    mw = phn.matrix_world
    edge = lambda x, dy=-PH.L / 2, z=0.0: mw @ Vector((x, dy, z))
    mic = edge(-0.0068)
    out = (mw.to_3x3() @ Vector((0, -1, 0))).normalized()
    cam = C.camera(lens=100, fstop=5.6, clip=(0.0005, 50))
    cam.constraints[0].up_axis = "UP_X"
    f_in = int(N * 0.62)
    pts = [(1, edge(0.026, z=0.012) + out * 0.07), (int(N * 0.3), edge(0.006, z=0.009) + out * 0.06),
           (f_in, mic + out * 0.04 + Vector((0, 0, 0.003))), (N, mic + out * 0.002)]
    tg = [(1, edge(0.016)), (int(N * 0.3), edge(0.0)), (f_in, mic), (N, mic - out * 0.01)]
    for f, p in pts:
        C.key(cam, "location", f, tuple(p))
    tgt = C.cam_tgt(cam)
    for f, p in tg:
        C.key(tgt, "location", f, tuple(p))
    foc = C.cam_focus(cam)
    for f, p in tg:
        C.key(foc, "location", f, tuple(p))
    return {"dark_from": N - 8}
