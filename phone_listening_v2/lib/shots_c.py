"""Act 3: where the ad really came from (S5a hall, S5b cards, S5c auction) and the evidence
(S6a test lab, S6b memory gallery)."""
import math
import os
import random

import bpy
from mathutils import Vector

from lib import core as C, phone as PH
from lib.shots_b import text3d

CARDS = sorted(os.listdir(os.path.join(C.A, "textures", "data")))
ADS = sorted(os.listdir(os.path.join(C.A, "textures", "ads")))


def card(name, path, loc, w=0.45, rot=(0, 0, 0), emit=0.0):
    m = C.tex_mat("cm_" + os.path.basename(path), path, rough=0.55, emit=emit)
    h = w * 500 / 900 if "data" in path else w * 760 / 600
    o = C.box(name, (w, h, 0.006), loc, None, bevel=0.002)
    C.assign(o, m)
    me = o.data
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            u_ = (v.x / w + 0.5)
            v_ = (v.y / h + 0.5)
            if poly.normal.z < 0:
                u_ = 1 - u_
            uv.data[li].uv = (u_, v_)
    o.rotation_euler = rot
    return o


def haze(size, loc, density=0.012, color="#D9E2EE"):
    o = C.box("haze", size, loc)
    m = bpy.data.materials.new("haze_m")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    v = nt.nodes.new("ShaderNodeVolumePrincipled")
    v.inputs["Density"].default_value = density
    v.inputs["Color"].default_value = C.lin(color)
    v.inputs["Anisotropy"].default_value = 0.55
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    C.assign(o, m)
    return o


# ------------------------------------------------------------------ the data hall
def hall(N, conveyor_speed=0.9, density=0.010):
    C.world_hdri("pm_warehouse.exr", 0.35, bg_color="#0B0D10")
    floor = C.mat("hl_floor", "#2A2C2F", rough=0.25, coat=0.3, rough_var=0.1, bump=0.05, bump_scale=2)
    C.plane("hl_floorp", 60, 120, (0, 20, 0), floor)
    rack = C.mat("hl_rack", "#1C1E22", rough=0.4, metal=0.7)
    led = C.mat("hl_led", "#9FD8FF", emit="#9FD8FF", emit_strength=3.0)
    ledw = C.mat("hl_ledw", "#FFD9A8", emit="#FFD9A8", emit_strength=3.0)
    rnd = random.Random(3)
    for side in (-1, 1):
        for row in range(3):
            x = side * (3.2 + row * 2.6)
            for k in range(22):
                y = -4 + k * 3.1
                C.box("hl_rackb", (1.1, 2.9, 5.5), (x, y, 2.75), rack, bevel=0.02)
                for l in range(6):
                    if rnd.random() < 0.55:
                        C.box("hl_led", (0.02, 0.06, 0.02), (x - side * 0.56, y + rnd.uniform(-1.3, 1.3),
                                                            rnd.uniform(0.4, 5.2)), led if rnd.random() < 0.7 else ledw)
    # long skylights
    sky = C.mat("hl_sky", "#EAF2FF", emit="#EAF2FF", emit_strength=6.0)
    for x in (-5.5, 0.0, 5.5):
        C.box("hl_skylight", (0.5, 100, 0.05), (x, 30, 14), sky)
    C.plane("hl_ceiling", 60, 120, (0, 20, 14.05), C.mat("hl_ceil", "#101215", rough=0.8), rot=(math.pi, 0, 0))
    C.sun("hl_sun", (35, 0, 20), 1.2, "#DDE8FF", angle=2)
    haze((40, 90, 14), (0, 25, 7), density * 0.7)
    # the central chamber far down the hall where every card goes
    ch = C.cyl("hl_chamber", 2.2, 9, (0, 60, 4.5), C.mat("hl_chamberglass", "#FFD9A8", rough=0.15, trans=0.6, emit="#FFB766",
                                                       emit_strength=1.5), verts=64)
    # conveyors: three rails converging on the chamber, cards riding on them
    rail = C.mat("hl_rail", "#8E949B", rough=0.25, metal=1.0, aniso=0.5)
    paths = []
    for i, (x0, z0) in enumerate(((-1.6, 2.2), (0.0, 3.3), (1.6, 2.2))):
        a, b = Vector((x0, -8, z0)), Vector((x0 * 0.3, 58, 4.0))
        C.tube(f"hl_rail{i}", [a, (a + b) / 2, b], 0.035, rail)
        paths.append((a, b))
    cards = []
    fps = 24
    for i in range(36):
        a, b = paths[i % 3]
        t0 = (i // 3) / 12.0
        o = card(f"hl_card{i}", os.path.join("textures", "data", CARDS[i % len(CARDS)]), (0, 0, 0), 0.62,
                 rot=(math.radians(90), 0, 0))
        L = (b - a).length
        speed = conveyor_speed / L          # fraction per second

        def pos(f, a=a, b=b, t0=t0, speed=speed):
            t = (t0 + speed * f / fps) % 1.0
            p = a.lerp(b, t)
            return (p.x, p.y, p.z - 0.42)
        C.anim_fn(o, "location", 1, N, pos, step=6, interp="LINEAR")
        cards.append(o)
    return cards


def S5a_hall_crane(N, ph):
    """Crane down from the hall's roof into the stream of cards, toward the far chamber."""
    hall(N)
    cam = C.camera(lens=20, fstop=4.0, clip=(0.05, 400))
    tgt = C.cam_tgt(cam)
    foc = C.cam_focus(cam)
    for f, c, t in ((1, (0.6, -9.0, 12.5), (0, 20, 2.5)), (int(N * 0.55), (0.4, -7.5, 6.0), (0, 20, 3.0)),
                    (N, (0.2, -6.2, 2.9), (0, 12, 2.9))):
        C.key(cam, "location", f, c)
        C.key(tgt, "location", f, t)
        C.key(foc, "location", f, (0, c[1] + 9, 2.8))
    return {}


def S5b_cards_track(N, ph):
    """Tracking alongside the conveyor, rack focus from one card to the next."""
    cards = hall(N, conveyor_speed=0.55)
    # pin two specific cards in front of the camera for the rack focus
    for i, (idx, y) in enumerate(((0, 0.0), (3, 1.6))):
        o = card(f"hl_hero{i}", os.path.join("textures", "data", CARDS[idx]), (0, 0, 0), 0.62, rot=(math.radians(90), 0, 0))
        C.key(o, "location", 1, (-1.6, y - 0.6, 2.2 - 0.42), "LINEAR")
        C.key(o, "location", N, (-1.6, y + 0.4, 2.2 - 0.42), "LINEAR")
    nearby = card("hl_hero_near", os.path.join("textures", "data", CARDS[3]), (0, 0, 0), 0.62, rot=(math.radians(90), 0, 0))
    nearby.hide_render = True
    cam = C.camera(lens=60, fstop=1.6, clip=(0.05, 400))
    tgt = C.cam_tgt(cam)
    foc = C.cam_focus(cam)
    C.key(cam, "location", 1, (-2.45, -1.2, 1.95))
    C.key(cam, "location", N, (-2.42, -0.5, 1.95))
    C.key(tgt, "location", 1, (-1.6, 0.4, 1.8))
    C.key(tgt, "location", N, (-1.6, 1.2, 1.8))
    f_pull = ph[1] - 6 if len(ph) > 1 else int(N * 0.5)
    C.key(foc, "location", 1, (-1.6, -0.6, 1.78))
    C.key(foc, "location", f_pull, (-1.6, -0.1, 1.78))
    C.key(foc, "location", f_pull + 10, (-1.6, 1.8, 1.78))
    return {}


def S5c_auction(N, ph):
    """Overhead of the ad auction: the profile lands, bidders raise, a 0.1 s clock runs, the winner flies out."""
    C.world_hdri("pm_lobby.exr", 0.2, bg_color="#07080A")
    stone = C.mat("au_stone", "#121316", rough=0.12, coat=0.6, rough_var=0.06, bump=0.02, bump_scale=3)
    C.cyl("au_table", 2.4, 0.12, (0, 0, 0.94), stone, verts=128, bevel=0.01)
    C.plane("au_floor", 20, 20, (0, 0, 0), C.mat("au_floorm", "#0C0C0E", rough=0.6))
    brass = C.mat("au_brass", "#B8904A", rough=0.25, metal=1.0)
    C.lathe("au_rim", [(2.38, 0.94), (2.46, 0.94), (2.46, 1.02), (2.38, 1.02)], brass)
    C.spot("au_top", (0, 0, 5.5), (0, 0, 1.0), energy=900, angle=50, blend=0.4, color="#FFE2BE", radius=0.3)
    C.area("au_fill", (3, -3, 4), (0, 0, 1), energy=150, size=3, color="#AFC6FF")
    rnd = random.Random(5)
    bidders = [("Skyways", 5.75), ("SeaBreeze Inn", 4.10), ("UrbanCart", 1.20), ("AeroStride", 0.90), ("Lumen Audio", 0.60),
               ("SkillNest", 0.75), ("Crust & Co", 0.40), ("OrchardBox", 0.55)]
    f_land = ph[0] + 4
    f_bid = ph[1] if len(ph) > 1 else int(N * 0.35)
    f_win = ph[3] if len(ph) > 3 else int(N * 0.75)
    label = C.mat("au_label", "#E9E4DA", emit="#E9E4DA", emit_strength=1.2)
    gold = C.mat("au_gold", "#FFD48A", emit="#FFC870", emit_strength=3.0)
    for i, (nm, bid) in enumerate(bidders):
        a = i * math.tau / len(bidders) + math.pi / 2
        r = 1.95
        p = Vector((r * math.cos(a), r * math.sin(a), 1.0))
        base = C.cyl(f"au_seat{i}", 0.16, 0.03, tuple(p), brass, verts=48)
        pad = C.box(f"au_paddle{i}", (0.26, 0.04, 0.2), tuple(p), C.mat("au_paddlem", "#2A2D33", rough=0.4), bevel=0.01)
        pad.rotation_euler = (0, 0, a + math.pi / 2)
        h = 0.2 + bid * 0.11
        fb = f_bid + i * 3
        C.key(pad, "location", fb - 1, tuple(p + Vector((0, 0, 0.1))))
        C.key(pad, "location", fb + 10, tuple(p + Vector((0, 0, h))))
        t = text3d(f"au_bid{i}", f"₹{bid:.2f}", tuple(p * 0.76 + Vector((0, 0, 0.05))), 0.16,
                   gold if i == 0 else label, rot=(0, 0, a - math.pi / 2), font="IBMPlexMono-SemiBold.ttf")
        C.show_between(t, fb + 6)
        n = text3d(f"au_name{i}", nm, tuple(p * 1.17 + Vector((0, 0, 0.0))), 0.12, label, rot=(0, 0, a - math.pi / 2),
                   font="IBMPlexMono-Medium.ttf")
    # the profile in the middle
    prof = card("au_profile", os.path.join("textures", "data", CARDS[0]), (0, 0, 1.4), 0.9)
    C.key(prof, "location", f_land - 10, (0, 0, 3.2))
    C.key(prof, "location", f_land + 6, (0, 0, 1.02))
    # the 100 ms clock: a ring that fills
    ring_m = C.mat("au_ring", "#9FD8FF", emit="#9FD8FF", emit_strength=2.5)
    cu = bpy.data.curves.new("au_clock", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.012
    sp = cu.splines.new("POLY")
    pts = [(1.2 * math.cos(math.pi / 2 - k * math.tau / 96), 1.2 * math.sin(math.pi / 2 - k * math.tau / 96), 1.01)
           for k in range(97)]
    sp.points.add(len(pts) - 1)
    for p_, q in zip(sp.points, pts):
        p_.co = (*q, 1)
    clock = bpy.data.objects.new("au_clock", cu)
    C.link(clock)
    cu.materials.append(ring_m)
    cu.bevel_factor_end = 0.0
    cu.keyframe_insert("bevel_factor_end", frame=f_bid)
    cu.bevel_factor_end = 1.0
    cu.keyframe_insert("bevel_factor_end", frame=f_win)
    ms = text3d("au_ms", "0.1 s", (0, -0.75, 1.03), 0.12, ring_m, rot=(0, 0, 0), font="IBMPlexMono-SemiBold.ttf")
    C.show_between(ms, f_bid)
    # winner: the Skyways ad lifts out toward the camera
    win = card("au_win", os.path.join("textures", "ads", ADS[0]), (0, 0, 1.02), 0.7)
    C.show_between(win, f_win)
    C.key(win, "location", f_win, (0, 1.95, 1.3))
    C.key(win, "location", f_win + 14, (0, 0.4, 2.4))
    C.key(win, "location", N, (0, 0.1, 4.6))
    C.key(win, "rotation_euler", f_win, (0, 0, 0))
    C.key(win, "rotation_euler", N, (0, 0, math.radians(8)))
    C.show_between(prof, None, f_win + 2)
    cam = C.camera(lens=28, fstop=4.0)
    tgt = C.cam_tgt(cam)
    cam.constraints[0].up_axis = "UP_Y"

    def orbit(f):
        a = math.radians(-90 + 25 * f / N)
        r = 0.25
        return (r * math.cos(a), r * math.sin(a), 5.0 - 0.9 * C.smooth(f / N))
    C.anim_fn(cam, "location", 1, N, orbit, step=6, interp="BEZIER")
    tgt.location = (0, 0.05, 1.0)
    C.cam_focus(cam).location = (0, 0, 1.0)
    return {}


# ------------------------------------------------------------------ the experiment
def S6a_lab(N, ph):
    """Two phones in sealed glass chambers, one bathed in speech, one in silence; both traffic meters stay flat."""
    C.world_hdri("pm_lab.exr", 0.6, bg_color="#E9ECEF")
    white = C.mat("lb_white", "#E6E8EA", rough=0.5)
    C.plane("lb_floor", 30, 30, (0, 0, 0), C.mat("lb_floorm", "#C9CDD1", rough=0.3, coat=0.3))
    C.plane("lb_wall", 30, 8, (0, 2.0, 4), white, rot=(math.pi / 2, 0, 0))
    C.box("lb_bench", (2.6, 0.9, 0.05), (0, 0.4, 0.92), C.mat("lb_benchtop", "#2C2F33", rough=0.35, coat=0.4), bevel=0.005)
    C.box("lb_benchbody", (2.5, 0.85, 0.9), (0, 0.42, 0.45), white, bevel=0.01)
    for x in (-1.0, 1.0):
        C.box("lb_ceilpanel", (1.2, 0.6, 0.03), (x, 0.2, 2.9), C.mat("lb_panel", "#FFFFFF", emit="#F4F8FF", emit_strength=8))
    C.area("lb_key", (-1.5, -2.0, 2.5), (0, 0.4, 1.1), energy=180, size=2.5, color="#F4F8FF")
    glass = C.mat("lb_glass", "#FFFFFF", rough=0.03, trans=1.0, ior=1.5)
    alu = C.mat("lb_alu", "#B8BDC3", rough=0.25, metal=1.0, aniso=0.4)
    f_talk = ph[0]
    for side, label, speech in ((-1, "A · speech", True), (1, "B · silence", False)):
        cx = side * 0.6
        # glass chamber with aluminium frame
        for dx in (-0.25, 0.25):
            for dy in (0.15, 0.65):
                C.box("lb_post", (0.02, 0.02, 0.5), (cx + dx, dy, 1.2), alu)
        C.box("lb_lidf", (0.54, 0.54, 0.02), (cx, 0.4, 1.46), alu)
        C.box("lb_basef", (0.54, 0.54, 0.02), (cx, 0.4, 0.955), alu)
        for (sx, sy, px, py) in ((0.5, 0.004, 0, -0.25), (0.5, 0.004, 0, 0.25), (0.004, 0.5, -0.25, 0), (0.004, 0.5, 0.25, 0)):
            C.box("lb_pane", (sx, sy, 0.48), (cx + px, 0.4 + py, 1.2), glass)
        # phone on a small stand inside
        ph_, gl, sm = PH.build(f"PhoneLab{side}", "textures/screen_lock.png", body="#2B3440")
        ph_.location = (cx, 0.42, 0.965 + PH.L / 2 * math.cos(math.radians(15)))
        ph_.rotation_euler = (math.radians(75), 0, 0)
        C.box("lb_stand", (0.07, 0.05, 0.012), (cx, 0.39, 0.966), alu)
        if speech:
            spk = C.lathe("lb_speaker", [(0, 0), (0.06, 0), (0.06, 0.1), (0.0, 0.1)], C.mat("lb_spk", "#202225", rough=0.5),
                          steps=48)
            spk.location = (cx + 0.15, 0.55, 0.965)
            cone = C.lathe("lb_cone", [(0.0, 0.1), (0.045, 0.098), (0.05, 0.1)], C.mat("lb_cone", "#3A3C40", rough=0.7))
            cone.location = (cx + 0.15, 0.55, 0.965)
            C.anim_fn(cone, "location", f_talk, N, lambda f, cx=cx: (cx + 0.15, 0.55, 0.965 + 0.002 * math.sin(f * 2.3) *
                                                                      (0.5 + 0.5 * math.sin(f * 0.37))), step=1)
        # monitor above: data sent stays flat
        mon = C.box(f"lb_mon{side}", (0.5, 0.02, 0.3), (cx, 0.75, 1.75), C.mat("lb_monb", "#15171A", rough=0.3), bevel=0.01)
        scr = C.mat(f"lb_scr{side}", "#0D1A14", emit="#0D1A14", emit_strength=1.0)
        C.box(f"lb_monscr{side}", (0.47, 0.005, 0.27), (cx, 0.738, 1.75), scr)
        line = C.box(f"lb_flat{side}", (0.42, 0.004, 0.004), (cx, 0.734, 1.66), C.mat("lb_line", "#56F0A6", emit="#56F0A6",
                                                                                         emit_strength=4))
        text3d(f"lb_t{side}", "audio sent: 0 KB", (cx, 0.733, 1.83), 0.03, C.mat("lb_txt", "#BFEFD6", emit="#BFEFD6",
                                                                               emit_strength=2), rot=(math.pi / 2, 0, 0))
        text3d(f"lb_l{side}", label, (cx, 0.12, 1.5), 0.035, C.mat("lb_lab", "#2C2F33", rough=0.5), rot=(math.pi / 2, 0, 0))
    cam = C.camera(lens=28, fstop=2.8)
    tgt = C.cam_tgt(cam)
    C.key(cam, "location", 1, (-1.3, -1.6, 0.98))
    C.key(cam, "location", N, (-0.35, -1.25, 1.05))
    C.key(tgt, "location", 1, (0.0, 0.4, 1.25))
    C.key(tgt, "location", N, (0.2, 0.4, 1.3))
    C.cam_focus(cam).location = (0.0, 0.4, 1.2)
    return {"lower_third": ["Northeastern University, 2018", "17,000+ Android apps tested", ph[1] if len(ph) > 1 else 40]}


def S6b_gallery(N, ph):
    """A dark corridor of hundreds of ads; one stays lit — the one that matched the conversation."""
    C.world_color("#050506", 1.0)
    C.plane("gl_floor", 20, 80, (0, 30, 0), C.mat("gl_floorm", "#0E0E10", rough=0.4, coat=0.2))
    rnd = random.Random(21)
    hero_y = 9.0
    hero = None
    dimmers = []
    for side in (-1, 1):
        for row in range(3):
            for k in range(30):
                y = -2 + k * 0.62 + rnd.uniform(-0.04, 0.04)
                x = side * 0.95
                z = 0.85 + row * 0.72 + rnd.uniform(-0.04, 0.04)
                is_hero = (side == 1 and row == 1 and abs(y - hero_y) < 0.32 and hero is None)
                path = os.path.join("textures", "ads", ADS[0] if is_hero else ADS[1 + rnd.randrange(len(ADS) - 1)])
                o = card(f"gl_ad{side}{row}{k}", path, (x, y, z), 0.42, rot=(math.radians(90), 0, math.radians(-side * 62)),
                         emit=0.0)
                if is_hero:
                    hero = o
    # soft overall light that fades out, a single spot that stays on the Goa ad
    f_fade = ph[2] if len(ph) > 2 else int(N * 0.55)
    for k in range(5):
        amb = C.area(f"gl_amb{k}", (0, 1 + k * 4.5, 3.4), (0, 1 + k * 4.5, 1.5), energy=420, size=1.6, color="#C8D2E2")
        C.key(amb.data, "energy", 1, 420)
        C.key(amb.data, "energy", f_fade, 420)
        C.key(amb.data, "energy", f_fade + 24, 30)
    hp = hero.location
    sp = C.spot("gl_hero", (hp.x - 1.2, hp.y - 0.6, 3.4), tuple(hp), energy=0, angle=14, blend=0.3, color="#FFE2BC", radius=0.05)
    C.key(sp.data, "energy", 1, 0)
    C.key(sp.data, "energy", f_fade - 6, 0)
    C.key(sp.data, "energy", f_fade + 12, 260)
    cam = C.camera(lens=32, fstop=2.0)
    tgt = C.cam_tgt(cam)
    foc = C.cam_focus(cam)
    C.key(cam, "location", 1, (0.0, -1.2, 1.55))
    C.key(cam, "location", N, (0.15, hero_y - 2.4, 1.6))
    C.key(tgt, "location", 1, (0.0, 12, 1.5))
    C.key(tgt, "location", f_fade, (0.4, hero_y + 2, 1.55))
    C.key(tgt, "location", N, (hp.x - 0.3, hp.y, hp.z))
    C.key(foc, "location", 1, (0.5, 4, 1.5))
    C.key(foc, "location", N, tuple(hp))
    return {}
