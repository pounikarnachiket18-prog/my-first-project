"""The 18 shots. Each builder gets (N frames, phrase start frames PH) and returns tracked empties.

Shot-local frames run 1..N. PH[i] = frame where phrase i of the shot's line starts.
"""
import math
import random

import bpy
from mathutils import Euler, Vector

from . import core as C
from . import props as Pr
from .props import P


# ================================================================ shared sets
def night_world(sc, strength=1.0):
    C.glow(sc, threshold=1.0, size=7, mix=-0.6)


def tapri_set(night=True):
    """Chai tapri diorama: stage, stall, round table, you + friend, two phones, glasses."""
    Pr.stage((9, 9), 0.6)
    Pr.tapri((0, 1.6, 0))
    Pr.round_table("Table", (0, -0.55, 0), r=0.8, h=0.72)
    you = Pr.figure("You", (-1.25, -1.0, 0), rot=math.radians(-60), arm="up")
    fr = Pr.figure("Friend", (1.2, -0.25, 0), rot=math.radians(110), arm="down", scarf=P["pink"])
    ph_you = Pr.phone("PhoneYou", (-0.32, -0.75, 0.76), rot=(0, 0, math.radians(20)), screen=None, scale=0.55)
    ph_fr = Pr.phone("PhoneFriend", (0.35, -0.35, 0.76), rot=(0, 0, math.radians(-35)), screen=None, scale=0.55)
    Pr.chai_glass("GlassYou", (-0.15, -1.05, 0.76))
    Pr.chai_glass("GlassFr", (0.25, -0.85, 0.76))
    Pr.stool("StoolA", (-2.0, -0.2, 0))
    # street lamp + potted plant + parked cycle-rickshaw-like crate stack for context
    C.cyl("Lamp_pole", 0.05, 3.2, (3.2, 2.6, 1.6), C.mat_clay("#24163A", 0.6))
    C.sphere("Lamp_bulb", 0.16, (3.2, 2.6, 3.25), C.mat_emit("#FFD98A", 14))
    C.point("Lamp_light", (3.2, 2.6, 3.0), energy=180, color="#FFD98A", radius=0.2)
    C.cyl("Pot", 0.3, 0.45, (-3.0, 2.8, 0.225), C.mat_clay("#B5522E", 0.8), r2=0.22, bev=0.04)
    for i, (dx, dy, r) in enumerate(((0, 0, .38), (.2, .1, .28), (-.2, -.05, .3))):
        C.sphere(f"Leaf{i}", r, (-3.0 + dx, 2.8 + dy, 0.75 + r * 0.6), C.mat_clay("#2FA37A", 0.7))
    for i, (x, y) in enumerate(((-3.3, -2.6), (-2.7, -3.1))):
        C.box(f"Crate{i}", (0.55, 0.55, 0.45), (x, y, 0.225), C.mat_clay("#5A3A6B", 0.8), bev=0.03)
    # lights
    C.area("Key", (-5, -6, 9), (0, 0, 0.5), energy=1400 if night else 2600, size=6, color="#B9A8FF" if night else "#FFE2C4")
    C.area("Rim", (4, 6, 4), (0, 0, 1), energy=900, size=3, color=P["pink"])
    C.area("Fill", (6, -4, 3), (0, 0, 0.5), energy=250, size=4, color="#7A6AFF")
    return you, fr, ph_you, ph_fr


def steam(origin, n=5, frames=300, name="Steam"):
    """Little puffs rising from the kettle spout, looping."""
    m = C.mat_clay("#E9E1F5", 0.9)
    for i in range(n):
        s = C.sphere(f"{name}{i}", 0.06, origin, m, seg=16)
        period = 50
        off = i * period // n
        for cyc in range(-1, frames // period + 2):
            f0 = cyc * period + off
            s.location = Vector(origin)
            s.scale = (0.3,) * 3
            s.keyframe_insert("location", frame=f0)
            s.keyframe_insert("scale", frame=f0)
            s.location = Vector(origin) + Vector((0.12 * math.sin(i), 0.05, 0.75))
            s.scale = (1.6,) * 3
            s.keyframe_insert("location", frame=f0 + period - 1)
            s.scale = (0.01,) * 3
            s.keyframe_insert("scale", frame=f0 + period - 1)
        C.set_interp(s, "LINEAR")


def tapri_cam(N, target=(0, -0.3, 0.9), az0=38, az1=30, scale0=7.4, scale1=6.2, elev=31):
    cam = C.iso_cam(target, scale0, az0, elev, 30)
    C.cam_keys(cam, 1, target, az0, elev, 30, scale0)
    C.cam_keys(cam, N, target, az1, elev, 30, scale1)
    return cam


def screen_on(ph, img, f_on=1, f_off=None, emit=1.4):
    o = Pr.swap_screen(ph, [img], [f_on], emit)[0]
    if f_off:
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=f_off)
    return o


# ================================================================ S01
def S01_tapri_goa(N, PH):
    you, fr, py, pf = tapri_set()
    steam((0.33, 1.75, 1.75), frames=N)
    tapri_cam(N, az0=40, az1=33, scale0=7.6, scale1=6.4)
    return ["You_TRK", "Friend_TRK", "PhoneYou_TRK", "PhoneFriend_TRK"]


# ================================================================ S02 notification burst
NOTIF_W, NOTIF_H = 0.42, 0.105


def morning_room():
    tbl = C.box("Desk", (7, 5, 0.3), (0, 0.6, -0.15), C.mat_clay(P["wood"], 0.55), bev=0.04)
    wall = C.box("Wall", (12, 0.3, 6), (0, 3.4, 2.5), C.mat_clay("#3A2560", 0.9), bev=0)
    win = C.plane("Window", 2.6, 1.8, (-1.4, 3.24, 2.0), C.mat_emit("#FFB37A", 3.5), rot=(math.radians(90), 0, 0))
    for x in (-1.4,):
        C.box("Mullion", (0.06, 0.05, 1.8), (x, 3.22, 2.0), C.mat_clay("#2B1A47", 0.8), bev=0)
        C.box("Transom", (2.6, 0.05, 0.06), (x, 3.22, 2.0), C.mat_clay("#2B1A47", 0.8), bev=0)
    # kulhad (clay chai cup), notebook, plant
    C.cyl("Kulhad", 0.13, 0.22, (1.05, 0.55, 0.11), C.mat_clay("#B5522E", 0.85), r2=0.17, bev=0.02)
    C.cyl("KulhadTea", 0.155, 0.01, (1.05, 0.55, 0.215), C.mat_clay("#9A5A2A", 0.3))
    C.box("Notebook", (0.7, 0.95, 0.06), (-1.2, 0.9, 0.03), C.mat_clay(P["pink"], 0.6), bev=0.02,
          rot=(0, 0, math.radians(-12)))
    C.box("Notebook2", (0.66, 0.9, 0.05), (-1.18, 0.88, 0.085), C.mat_clay(P["cream"], 0.7), bev=0.02,
          rot=(0, 0, math.radians(-8)))
    C.cyl("Pot", 0.22, 0.35, (1.7, 1.6, 0.175), C.mat_clay("#B5522E", 0.8), r2=0.17, bev=0.03)
    for i, (dx, dy, r) in enumerate(((0, 0, .26), (.15, .08, .2), (-.14, -.04, .22))):
        C.sphere(f"Leaf{i}", r, (1.7 + dx, 1.6 + dy, 0.55 + r * 0.6), C.mat_clay("#2FA37A", 0.7))
    sun = C.area("Sun", (-2.5, 5.5, 4.5), (0, 0, 0), energy=2500, size=2.5, color="#FFB37A")
    C.area("Sky", (3, -4, 5), (0, 0, 0), energy=500, size=5, color="#B9A8FF")
    C.area("RimPink", (2.5, 3, 1.5), (0, 0, 0.1), energy=300, size=2, color=P["pink"])
    return tbl


def _card(name, idx, emit=0.6):
    root = C.empty(name)
    body = C.box(name + "_b", (NOTIF_W, NOTIF_H, 0.028), (0, 0, 0), C.mat_clay(P["cream"], 0.35, coat=0.4),
                 bev=0.012, segs=3)
    face = C.plane(name + "_f", NOTIF_W * 0.985, NOTIF_H * 0.95, (0, 0, 0.0145),
                   C.mat_image(Pr.tex(f"notif_{idx % 8}.png"), emit=emit, rough=0.3, name=f"notif{idx % 8}",
                               alpha=True))
    face.data.materials[0].blend_method = "HASHED" if hasattr(face.data.materials[0], "blend_method") else None
    body.parent = root
    face.parent = root
    return root


def _simulate(n, rnd, origin_fn, v_fn, frames, fps, g=22.0, floor=0.0, half=0.06, table_r=None,
              restitution=0.3, spin=14.0):
    """Tiny ballistic sim: bounce on z=floor, damp spin, settle flat. Returns per-object frame lists."""
    dt = 1.0 / fps
    out = []
    for i in range(n):
        p = Vector(origin_fn(i))
        v = Vector(v_fn(i))
        r = Euler((rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6)))
        w = Vector((rnd.uniform(-spin, spin), rnd.uniform(-spin, spin), rnd.uniform(-spin, spin)))
        flat_yaw = rnd.uniform(0, 6.28)
        settled = 0.0
        seq = []
        for f in range(frames):
            v.z -= g * dt
            p += v * dt
            fl = floor if (table_r is None or Vector((p.x, p.y)).length < table_r) else -50
            if p.z < fl + half:
                p.z = fl + half
                if v.z < 0:
                    v.z = -v.z * restitution
                v.x *= 0.72
                v.y *= 0.72
                w *= 0.55
                settled = min(1.0, settled + 0.25)
            r = Euler((r.x + w.x * dt, r.y + w.y * dt, r.z + w.z * dt))
            if settled > 0:
                k = settled * 0.35
                r = Euler((r.x + (round(r.x / math.pi) * math.pi - r.x) * k,
                           r.y + (round(r.y / math.pi) * math.pi - r.y) * k, r.z))
            seq.append((p.copy(), r.copy()))
        out.append(seq)
    return out


def S02_notif_burst(N, PH):
    sc = bpy.context.scene
    rnd = random.Random(11)
    morning_room()
    ph = Pr.phone("Phone", (0, 0, 0), rot=(0, 0, math.radians(8)), screen="screen_lock_morning.png", emit=0.9)
    L2 = 0.98 / 2
    # --- notifications slide in on the screen (stack from the top, newest on top)
    f_first = 14
    times = [f_first + int(i * 11 - (i * i) * 0.35) for i in range(9)]   # speeding up
    bulge_f = 120
    burst_f = 156
    slots = [L2 - 0.27 - k * 0.108 for k in range(8)]
    cards = []
    for i, t0 in enumerate(times):
        c = C.empty(f"N{i}", (0, 0, 0))
        c.parent = ph
        pl = C.plane(f"N{i}_p", NOTIF_W * 0.95, NOTIF_H * 0.95, (0, 0, 0),
                     C.mat_image(Pr.tex(f"notif_{i % 8}.png"), emit=1.0, rough=0.3, name=f"np{i % 8}", alpha=True))
        pl.parent = c
        cards.append((c, t0))
    for i, (c, t0) in enumerate(cards):
        # appears at slot 0 sliding down from above the top edge, then is pushed down by later ones
        c.location = (0, L2 + 0.05, 0.05 + 0.0006 * i)
        c.scale = (0.85, 0.85, 1)
        C.hide_until(c, t0, bulge_f)
        c.keyframe_insert("location", frame=t0)
        c.keyframe_insert("scale", frame=t0)
        k = 0
        c.location = (0, slots[0], 0.05 + 0.0006 * i)
        c.scale = (1, 1, 1)
        c.keyframe_insert("location", frame=t0 + 5)
        c.keyframe_insert("scale", frame=t0 + 5)
        for j in range(i + 1, len(cards)):
            k += 1
            tj = cards[j][1]
            if k >= 7:
                # oldest card tucks under the one above it and disappears instead of leaving the screen
                c.location = (0, slots[6] - 0.03, 0.0465)
                c.keyframe_insert("location", frame=tj + 5)
                for ch in c.children_recursive:
                    ch.hide_render = True
                    ch.keyframe_insert("hide_render", frame=tj + 5)
                break
            c.location = (0, slots[k], 0.05 + 0.0006 * i)
            c.keyframe_insert("location", frame=tj + 5)
    # --- bulge: hemisphere textured with the full stack, inflates, wobbles
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=32, location=(0, 0, 0))
    bu = bpy.context.object
    bu.name = "Bulge"
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(bu.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.001], context="VERTS")
    bm.to_mesh(bu.data)
    bm.free()
    for p_ in bu.data.polygons:
        p_.use_smooth = True
    m = bpy.data.materials.new("bulge")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (0.5, 0.5, 0)
    mp.inputs["Scale"].default_value = (0.5, 0.5, 1)
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(Pr.tex("screen_stack.png"))
    tx.extension = "EXTEND"
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.8
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["Coat Weight"].default_value = 1.0
    C.assign(bu, m)
    bu.parent = ph
    bu.location = (0, 0, 0.046)
    W2 = 0.44 / 2
    C.hide_until(bu, bulge_f, burst_f)
    for f, h, sxy in ((bulge_f, 0.004, 1.0), (bulge_f + 14, 0.12, 1.0), (bulge_f + 24, 0.2, 1.03),
                      (bulge_f + 30, 0.17, 1.0), (bulge_f + 33, 0.27, 1.06), (burst_f - 1, 0.33, 1.09)):
        bu.scale = (W2 * sxy, L2 * 0.98 * sxy, h)
        bu.keyframe_insert("scale", frame=f)
    # screen goes dark after the burst
    blk = Pr.swap_screen(ph, ["screen_generic_dark.png"], [burst_f], emit=0.05)
    # phone shake while inflating
    for f in range(bulge_f, burst_f + 6, 2):
        a = 0.004 + 0.02 * (f - bulge_f) / (burst_f - bulge_f)
        ph.location = (rnd.uniform(-a, a), rnd.uniform(-a, a), 0)
        ph.keyframe_insert("location", frame=f)
    ph.location = (0, 0, 0)
    ph.keyframe_insert("location", frame=burst_f + 8)
    # --- burst: cards + shards fly out (custom ballistic sim)
    ncard, nshard = 46, 70
    frames_left = N - burst_f + 1
    rot_ph = math.radians(8)

    def o_card(i):
        u, v = rnd.uniform(-0.15, 0.15), rnd.uniform(-0.4, 0.4)
        return (u * math.cos(rot_ph) - v * math.sin(rot_ph), u * math.sin(rot_ph) + v * math.cos(rot_ph),
                0.12 + rnd.uniform(0, 0.2))

    def v_card(i):
        a = rnd.uniform(0, 6.283)
        sp = rnd.uniform(0.8, 3.2)
        return (math.cos(a) * sp, math.sin(a) * sp * 0.8 - 0.2, rnd.uniform(3.5, 8.5))

    sims = _simulate(ncard, rnd, o_card, v_card, frames_left, 30, half=0.016)
    for i, seq in enumerate(sims):
        c = _card(f"Fly{i}", i)
        C.hide_until(c, burst_f)
        for k, (p, r) in enumerate(seq):
            if k % 2 and k > 30:
                continue
            c.location = p
            c.rotation_euler = r
            c.keyframe_insert("location", frame=burst_f + k)
            c.keyframe_insert("rotation_euler", frame=burst_f + k)
    shard_mats = [C.mat_clay("#1A1026", 0.4), C.mat_emit(P["pink"], 4), C.mat_emit(P["mint"], 4),
                  C.mat_clay("#3A2560", 0.4)]

    def v_sh(i):
        a = rnd.uniform(0, 6.283)
        sp = rnd.uniform(1.0, 4.5)
        return (math.cos(a) * sp, math.sin(a) * sp, rnd.uniform(2.5, 7.5))

    sims = _simulate(nshard, rnd, lambda i: (rnd.uniform(-.2, .2), rnd.uniform(-.45, .45), 0.08), v_sh,
                     frames_left, 30, half=0.01, spin=25)
    for i, seq in enumerate(sims):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1)
        s = bpy.context.object
        s.name = f"Shard{i}"
        s.scale = (rnd.uniform(.012, .03), rnd.uniform(.006, .015), rnd.uniform(.003, .008))
        C.assign(s, shard_mats[i % 4] if i % 5 else shard_mats[1 + (i % 2)])
        C.hide_until(s, burst_f)
        for k, (p, r) in enumerate(seq):
            if k % 2 and k > 24:
                continue
            s.location = p
            s.rotation_euler = r
            s.keyframe_insert("location", frame=burst_f + k)
            s.keyframe_insert("rotation_euler", frame=burst_f + k)
    # burst flash light
    fl = C.point("BurstFlash", (0, 0, 0.4), energy=0, color=P["pink"], radius=0.3)
    for f, e in ((burst_f - 1, 0), (burst_f + 1, 900), (burst_f + 10, 0)):
        fl.data.energy = e
        fl.data.keyframe_insert("energy", frame=f)
    # --- camera: close over the phone, slow push while stacking, shake + pull back on burst
    cam = C.iso_cam((0, 0, 0), ortho=False, lens=38, azim=18, elev=48, dist=2.6)
    foc = C.empty("Focus", (0, 0.05, 0.05))
    C.dof(cam, foc, 3.2)
    C.cam_keys(cam, 1, (0, 0.1, 0), 22, 46, 2.9)
    C.cam_keys(cam, bulge_f, (0, 0.05, 0), 14, 52, 2.2)
    C.cam_keys(cam, burst_f, (0, 0.05, 0.05), 12, 50, 2.05)
    for f in range(burst_f + 1, burst_f + 14, 2):
        a = 0.06 * (1 - (f - burst_f) / 14)
        C.cam_keys(cam, f, (rnd.uniform(-a, a), 0.05 + rnd.uniform(-a, a), 0.05), 12, 50, 2.05 + (f - burst_f) * 0.05)
    C.cam_keys(cam, N, (0, 0.15, 0), 26, 42, 4.4)
    return ["Phone_TRK"]


# ================================================================ S03
def scattered_cards(n=14, seed=3, r0=0.55, r1=1.6):
    rnd = random.Random(seed)
    for i in range(n):
        c = _card(f"Scat{i}", i)
        a = rnd.uniform(0, 6.283)
        rr = rnd.uniform(r0, r1)
        c.location = (math.cos(a) * rr, math.sin(a) * rr, 0.016)
        c.rotation_euler = (0, 0, rnd.uniform(0, 6.283))
        if rnd.random() < 0.3:
            c.rotation_euler.x = math.pi
            c.location.z = 0.016


def pulse_rings(center, n=4, period=36, frames=200, color=None, R=1.4, name="Pulse", z=0.06, strength=6):
    for i in range(n):
        r = Pr.ring(f"{name}{i}", 1.0, 0.02, (center[0], center[1], z), color or P["pink"], strength)
        mat = r.data.materials[0]
        for cyc in range(-1, frames // period + 2):
            f0 = cyc * period + i * period // n
            r.scale = (0.25, 0.25, 0.25)
            r.keyframe_insert("scale", frame=f0)
            r.scale = (R, R, R * 0.5)
            r.keyframe_insert("scale", frame=f0 + period)
            C.set_emit_strength_keys(mat, [(f0, strength), (f0 + period, 0.0)])
        C.set_interp(r, "LINEAR")
        if mat.node_tree.animation_data and mat.node_tree.animation_data.action:
            for fc in C.fcurves(mat.node_tree.animation_data.action):
                for k in fc.keyframe_points:
                    k.interpolation = "LINEAR"


def S03_listening(N, PH):
    morning_room()
    ph = Pr.phone("Phone", (0, 0, 0), rot=(0, 0, math.radians(8)), screen="screen_generic_dark.png", emit=0.3)
    scattered_cards()
    pulse_rings((0, 0), n=4, period=40, frames=N, R=1.8)
    glow_m = C.mat_emit(P["pink"], 0)
    halo = C.plane("Halo", 0.62, 1.14, (0, 0, 0.002), glow_m)
    halo.rotation_euler.z = math.radians(8)
    C.set_emit_strength_keys(glow_m, [(1, 0), (PH[1], 1.5), (PH[2], 4.0), (N, 6.0)])
    C.area("MicGlow", (0, 0, 1.2), (0, 0, 0), energy=0, size=0.6, color=P["pink"])
    L = bpy.data.objects["MicGlow"]
    for f, e in ((1, 5), (PH[2], 30), (N, 45)):
        L.data.energy = e
        L.data.keyframe_insert("energy", frame=f)
    cam = C.iso_cam((0, 0, 0), ortho=False, lens=40, azim=30, elev=55, dist=4.0)
    C.dof(cam, C.empty("Focus", (0, 0, 0.05)), 4.0)
    C.cam_keys(cam, 1, (0, 0, 0), 34, 52, 4.2)
    C.cam_keys(cam, N, (0, 0, 0), 22, 64, 2.4)
    return ["Phone_TRK"]


# ================================================================ S04
def S04_tapri_scooty(N, PH):
    you, fr, py, pf = tapri_set()
    steam((0.33, 1.75, 1.75), frames=N)
    Pr.scooty3d("ParkedScooty", (2.9, -1.6, 0), rot=math.radians(30), color="#6D5A93", scale=1.0)
    tapri_cam(N, az0=-30, az1=-22, scale0=7.0, scale1=6.0, target=(0, -0.4, 0.9))
    return ["You_TRK", "Friend_TRK", "PhoneYou_TRK", "PhoneFriend_TRK"]


# ================================================================ S05 night ad
def night_room():
    C.box("Desk", (7, 5, 0.3), (0, 0.6, -0.15), C.mat_clay("#3A2050", 0.6), bev=0.04)
    C.box("Wall", (12, 0.3, 6), (0, 3.4, 2.5), C.mat_clay("#1E1233", 0.9), bev=0)
    win = C.plane("Window", 2.6, 1.8, (-1.4, 3.24, 2.0), C.mat_emit("#3A2A7A", 1.2), rot=(math.radians(90), 0, 0))
    C.sphere("Moon", 0.25, (-0.9, 3.2, 2.4), C.mat_emit("#E9E1F5", 6))
    C.cyl("LampBase", 0.25, 0.08, (1.3, 1.2, 0.04), C.mat_clay("#24163A", 0.5), bev=0.02)
    C.cyl("LampStem", 0.03, 0.9, (1.3, 1.2, 0.45), C.mat_clay("#24163A", 0.5))
    C.cyl("LampShade", 0.35, 0.35, (1.3, 1.2, 0.95), C.mat_clay("#4C3B72", 0.8), r2=0.22, bev=0.02)
    C.cyl("Kulhad", 0.13, 0.22, (-1.0, 0.7, 0.11), C.mat_clay("#7A3A2E", 0.85), r2=0.17, bev=0.02)
    C.area("Moonlight", (-2.5, 5.5, 4.5), (0, 0, 0), energy=500, size=3, color="#8F7CFF")
    C.area("Fill", (3, -4, 5), (0, 0, 0), energy=120, size=5, color="#5B3FD9")


def S05_night_ad(N, PH):
    night_room()
    ph = Pr.phone("Phone", (0, 0, 0), rot=(0, 0, math.radians(-14)), screen="screen_lock_night.png", emit=0.6)
    on = PH[1] - 6
    Pr.swap_screen(ph, ["screen_ad_scooty.png"], [on], emit=0.9)
    L = C.area("ScreenLight", (0, 0, 0.6), (0, 0, 0), energy=0, size=0.5, color="#3DFFC2")
    for f, e in ((1, 6), (on - 1, 6), (on + 3, 45), (N, 40)):
        L.data.energy = e
        L.data.keyframe_insert("energy", frame=f)
    cam = C.iso_cam((0, 0, 0), ortho=False, lens=42, azim=-20, elev=58, dist=3.6)
    C.dof(cam, C.empty("Focus", (0, 0, 0.05)), 3.5)
    C.cam_keys(cam, 1, (0, 0.05, 0), -26, 52, 3.9)
    C.cam_keys(cam, N, (0, 0.0, 0), -16, 62, 2.9)
    return ["Phone_TRK"]


# ================================================================ S06 empty search
def S06_search_empty(N, PH):
    night_room()
    ph = Pr.phone("Phone", (0, 0, 0), rot=(0, 0, 0), screen="screen_search.png", emit=1.3)
    pulse_rings((0, 0), n=3, period=34, frames=N, R=1.5)
    cam = C.iso_cam((0, 0, 0), ortho=False, lens=45, azim=0, elev=78, dist=3.0)
    C.cam_keys(cam, 1, (0, 0.02, 0), -8, 70, 3.2)
    C.cam_keys(cam, N, (0, 0.06, 0), 0, 84, 1.7)
    return ["Phone_TRK"]


# ================================================================ S07 app grid
def tile_grid(nx=70, ny=70, gap=0.32, size=0.26, seed=2, name="Tiles"):
    import bmesh
    rnd = random.Random(seed)
    bm = bmesh.new()
    me = bpy.data.meshes.new(name)
    cols = ["#FF3D8B", "#3DFFC2", "#FFC14D", "#8F7CFF", "#FF8A3D", "#B07CFF", "#5B3FD9", "#FF6A5B"]
    col_layer = bm.loops.layers.color.new("Col")
    for ix in range(nx):
        for iy in range(ny):
            x, y = (ix - nx / 2) * gap, (iy - ny / 2) * gap
            h = 0.04
            res = bmesh.ops.create_cube(bm, size=1.0)
            vs = res["verts"]
            for v in vs:
                v.co.x = x + v.co.x * size
                v.co.y = y + v.co.y * size
                v.co.z = v.co.z * h + h / 2
            c = C.lin(rnd.choice(cols)) if rnd.random() < 0.38 else C.lin("#3A2560")
            faces = {f for v in vs for f in v.link_faces}
            for f in faces:
                for l in f.loops:
                    l[col_layer] = c
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    C.link(o)
    m = bpy.data.materials.new("tiles")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    ca = nt.nodes.new("ShaderNodeVertexColor")
    ca.layer_name = "Col"
    nt.links.new(ca.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.5
    # scan band: emission where (x + y) is near the animated value
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(sep.outputs[0], add.inputs[0])
    nt.links.new(sep.outputs[1], add.inputs[1])
    val = nt.nodes.new("ShaderNodeValue")
    val.name = "ScanPos"
    sub = nt.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    nt.links.new(add.outputs[0], sub.inputs[0])
    nt.links.new(val.outputs[0], sub.inputs[1])
    ab = nt.nodes.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    nt.links.new(sub.outputs[0], ab.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 0.9
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.0
    nt.links.new(ab.outputs[0], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = C.lin(P["mint"])
    C.assign(o, m)
    return o, val


def S07_app_grid(N, PH):
    sc = bpy.context.scene
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = C.lin("#120A1F")
    tiles, val = tile_grid()
    C.box("Base", (24, 24, 0.2), (0, 0, -0.1), C.mat_clay("#1E1233", 0.9), bev=0)
    for f, v in ((1, -30), (int(N * 0.75), 30), (N, 40)):
        val.outputs[0].default_value = v
        val.outputs[0].keyframe_insert("default_value", frame=f)
    # a glowing scan bar sweeping
    bar = C.box("ScanBar", (0.05, 40, 0.05), (0, 0, 0.3), C.mat_emit(P["mint"], 10), bev=0, rot=(0, 0, math.radians(-45)))
    for f, v in ((1, -30), (int(N * 0.75), 30), (N, 40)):
        bar.location = (v / 2, v / 2, 0.3)
        bar.keyframe_insert("location", frame=f)
    C.set_interp(bar, "LINEAR")
    # one inspected "app" lifted and glowing pink (the mic check)
    probe = C.box("Probe", (0.26, 0.26, 0.04), (0.16, 0.16, 0.02), C.mat_emit(P["pink"], 4), bev=0.01)
    for f, z in ((1, 0.02), (PH[1], 0.02), (PH[1] + 20, 0.6), (PH[4], 0.6), (PH[4] + 12, 0.02)):
        probe.location.z = z
        probe.keyframe_insert("location", frame=f)
    C.empty("Probe_TRK", (0.16, 0.16, 0.65))
    C.area("Key", (-6, -6, 12), (0, 0, 0), energy=1800, size=8, color="#B9A8FF")
    cam = C.iso_cam((0, 0, 0), 22, 45, 50, 40)
    C.cam_keys(cam, 1, (0, 0, 0), 45, 50, 40, 26)
    C.cam_keys(cam, PH[1] + 25, (0.16, 0.16, 0.3), 45, 50, 40, 6)
    C.cam_keys(cam, PH[4], (0.16, 0.16, 0.3), 45, 50, 40, 5)
    C.cam_keys(cam, N, (0.16, 0.16, 0.1), 45, 50, 40, 9)
    return ["Probe_TRK"]


# ================================================================ S08 big tech towers
def S08_tech_towers(N, PH):
    Pr.stage((10, 8), 0.5)
    for i, x in enumerate((-1.5, 1.5)):
        C.box(f"Tower{i}", (1.8, 1.8, 2.6), (x, 0.3, 1.3), C.mat_clay("#24163A", 0.7), bev=0.06)
        C.box(f"TowerTop{i}", (1.4, 1.4, 1.4), (x, 0.3, 3.3), C.mat_clay(P["cream"], 0.35, coat=0.5), bev=0.18,
              segs=6)
        # abstract neutral emblem (no logo): a rounded ring + dot
        for b in range(3):   # neutral "server" bars, no logo
            C.box(f"Emb{i}{b}", (0.75 - b * 0.12, 0.06, 0.14), (x, 0.3 - 0.71, 3.02 + b * 0.24),
                  C.mat_clay("#8F7CFF" if i else "#B07CFF", 0.4), bev=0.03)
        C.sphere(f"EmbDot{i}", 0.06, (x + 0.42, 0.3 - 0.73, 3.02), C.mat_emit(P["gold"], 3))
        C.empty(f"Tower{i}_TRK", (x, 0.3, 4.55))
        for w in range(4):
            C.box(f"Win{i}{w}", (1.82, 0.02, 0.08), (x, 0.3 - 0.9, 0.5 + w * 0.5), C.mat_emit("#5B3FD9", 2), bev=0)
    C.area("Key", (-5, -7, 9), (0, 0, 2), energy=1600, size=6, color="#B9A8FF")
    C.area("Rim", (4, 6, 5), (0, 0, 2), energy=900, size=3, color=P["mint"])
    cam = C.iso_cam((0, 0, 2), 8.5, 0, 22, 30)
    C.cam_keys(cam, 1, (0, 0, 2.2), -8, 20, 30, 9.0)
    C.cam_keys(cam, N, (0, 0, 2.2), 6, 24, 30, 8.0)
    return ["Tower0_TRK", "Tower1_TRK"]


# ================================================================ S09 how
def grow(obj, f0, f1, start=0.0):
    cu = obj.data
    cu.bevel_factor_start = 0.0
    cu.bevel_factor_end = start
    cu.keyframe_insert("bevel_factor_end", frame=1)
    cu.keyframe_insert("bevel_factor_end", frame=f0)
    cu.bevel_factor_end = 1.0
    cu.keyframe_insert("bevel_factor_end", frame=f1)


def S09_how(N, PH):
    sc = bpy.context.scene
    C.box("Floor", (30, 30, 0.2), (0, 0, -0.1), C.mat_clay("#1A0F2C", 0.9), bev=0)
    ph = Pr.phone("Phone", (0, 0, 1.2), rot=(math.radians(-8), math.radians(6), math.radians(30)),
                  screen="screen_generic.png", emit=1.2, scale=1.6)
    for f, z, rz in ((1, 1.1, 20), (N, 1.35, 48)):
        ph.location.z = z
        ph.rotation_euler.z = math.radians(rz)
        ph.keyframe_insert("location", frame=f)
        ph.keyframe_insert("rotation_euler", frame=f)
    mint = C.mat_emit(P["mint"], 6)
    rnd = random.Random(4)
    lines = [[(0, 0, 0.02), (6, -3, 0.02)], [(0, 0, 0.02), (-5, -4, 0.02)], [(0, 0, 0.02), (-3, 6, 0.02)],
             [(0, 0, 0.02), (5, 5, 0.02)], [(-6, 2, 0.02), (6, 2, 0.02)], [(2, -7, 0.02), (2, 7, 0.02)]]
    for i, pts in enumerate(lines):
        o = C.curve_line(f"Ln{i}", pts, 0.025, mint)
        grow(o, PH[0] + i * 8, PH[0] + i * 8 + 40)
    beam = C.curve_line("Beam", [(0, 0, 0.02), (0, 0, 1.15)], 0.02, mint)
    grow(beam, PH[1], PH[1] + 18)
    spot = C.cyl("Spot", 0.6, 0.01, (0, 0, 0.01), C.mat_emit(P["mint"], 1.2))
    C.pop(spot, PH[1] + 10, 10)
    C.area("Key", (-5, -6, 9), (0, 0, 1), energy=900, size=5, color="#B9A8FF")
    cam = C.iso_cam((0, 0, 0.9), 6.0, 30, 35, 30)
    C.cam_keys(cam, 1, (0, 0, 1.0), 25, 32, 30, 5.2)
    C.cam_keys(cam, N, (0, 0, 0.7), 40, 38, 30, 8.0)
    return ["Phone_TRK"]


# ================================================================ S10 city with pins
def S10_city_pins(N, PH):
    Pr.city(extent=14, gap=1.5, clear_radius=2.4)
    C.box("Ground", (40, 40, 0.2), (0, 0, -0.1), C.mat_clay("#1A0F2C", 0.9), bev=0)
    # mini tapri in the clearing
    t = Pr.tapri((0, 0.4, 0), name="MiniTapri")
    t.scale = (0.45,) * 3
    you = Pr.map_pin("PinYou", (-0.7, -0.6, 0), scale=0.9)
    fr = Pr.map_pin("PinFriend", (0.8, -0.3, 0), scale=0.9, color=P["pink"])
    for pin, f in ((you, PH[1] - 4), (fr, PH[2] - 2)):
        pin.location.z = 3.0
        pin.keyframe_insert("location", frame=1)
        pin.keyframe_insert("location", frame=f)
        pin.location.z = 0.0
        pin.keyframe_insert("location", frame=f + 9)
        C.hide_until(pin, f)
    C.empty("PinYou_TRK", (-0.7, -0.6, 1.15))
    C.empty("PinFriend_TRK", (0.8, -0.3, 1.15))
    ringm = Pr.ring("Zone", 1.6, 0.03, (0, -0.3, 0.03), P["mint"], 4)
    C.pop(ringm, PH[2] + 10, 10)
    C.area("Key", (-6, -6, 12), (0, 0, 0), energy=900, size=8, color="#8F7CFF")
    C.area("Glow", (0, -0.3, 3), (0, -0.3, 0), energy=300, size=2, color=P["mint"])
    cam = C.iso_cam((0, 0, 0), 20, 45, 45, 40)
    C.cam_keys(cam, 1, (0, 0, 0), 50, 52, 40, 22)
    C.cam_keys(cam, PH[1] + 10, (0, -0.2, 0.3), 45, 45, 40, 9)
    C.cam_keys(cam, N, (0, -0.2, 0.3), 40, 42, 40, 6.5)
    return ["PinYou_TRK", "PinFriend_TRK"]


# ================================================================ S11 connected at the tapri
def S11_tapri_circle(N, PH):
    you, fr, py, pf = tapri_set()
    steam((0.33, 1.75, 1.75), frames=N)
    for ph in (py, pf):
        Pr.swap_screen(ph, ["screen_generic.png"], [1], emit=1.0)
    ring = C.dashed_ring("Ring", 2.1, n=40, w=0.07, h=0.03, z=0.04, mat=C.mat_emit(P["mint"], 6))
    ring.location = (0, -0.55, 0)
    C.pop(ring, PH[1], 14)
    for f, rz in ((PH[1], 0), (N, 0.8)):
        ring.rotation_euler.z = rz
        ring.keyframe_insert("rotation_euler", frame=f)
    # mint halos under both phones
    for nm, ph in (("HaloY", py), ("HaloF", pf)):
        h = Pr.ring(nm, 0.42, 0.02, (ph.location.x, ph.location.y, 0.79), P["mint"], 6)
        C.pop(h, PH[0] + 8, 10)
    link = C.curve_line("Link", [(-0.32, -0.75, 0.82), (0.0, -0.55, 1.05), (0.35, -0.35, 0.82)], 0.012,
                        C.mat_emit(P["mint"], 8))
    grow(link, PH[2], PH[2] + 20)
    tapri_cam(N, az0=10, az1=20, scale0=7.0, scale1=6.2, elev=48, target=(0, -0.5, 0.7))
    return ["You_TRK", "Friend_TRK", "PhoneYou_TRK", "PhoneFriend_TRK"]


# ================================================================ S12 friend's search -> your ad
def S12_friend_search(N, PH):
    you, fr, py, pf = tapri_set()
    Pr.swap_screen(pf, ["screen_search.png"], [1], emit=1.2)
    Pr.swap_screen(py, ["screen_generic_dark.png", "screen_ad_scooty.png"], [1, PH[3] + 10], emit=1.3)
    dots = C.curve_line("Hop", [(0.35, -0.35, 0.82), (0.05, -0.5, 1.25), (-0.32, -0.75, 0.82)], 0.016,
                        C.mat_emit(P["mint"], 9))
    grow(dots, PH[2], PH[3] + 8)
    zp = C.empty("Spark", (0.35, -0.35, 0.82))
    sp = C.sphere("SparkBall", 0.05, (0, 0, 0), C.mat_emit("#FFFFFF", 30))
    sp.parent = zp
    C.hide_until(zp, PH[2], PH[3] + 12)
    from mathutils import geometry  # noqa
    pts = [Vector((0.35, -0.35, 0.82)), Vector((0.05, -0.5, 1.25)), Vector((-0.32, -0.75, 0.82))]
    for k in range(0, 21):
        t = k / 20
        p = (1 - t) ** 2 * pts[0] + 2 * (1 - t) * t * pts[1] + t * t * pts[2]
        zp.location = p
        zp.keyframe_insert("location", frame=PH[2] + int(t * (PH[3] + 8 - PH[2])))
    tapri_cam(N, az0=24, az1=14, scale0=3.6, scale1=3.0, elev=50, target=(0, -0.55, 0.8))
    return ["You_TRK", "Friend_TRK", "PhoneYou_TRK", "PhoneFriend_TRK"]


# ================================================================ S13 data web
def S13_data_web(N, PH):
    Pr.stage((9, 9), 0.5)
    ph = Pr.phone("Phone", (0, 0, 0.02), rot=(0, 0, math.radians(30)), screen="screen_generic.png", emit=1.2, scale=1.4)
    Pr.swap_screen(ph, ["screen_ad_scooty.png"], [PH[4]], emit=1.5)
    clay = C.mat_clay(P["clay"], 0.55)
    # browsing: tilted screen panel
    br = C.box("Browse", (1.0, 0.06, 0.65), (-1.7, 1.5, 0.6), C.mat_clay("#24163A", 0.4), bev=0.04,
               rot=(math.radians(-15), 0, math.radians(20)))
    C.box("BrowseScr", (0.9, 0.01, 0.55), (-1.69, 1.465, 0.6), C.mat_image(Pr.tex("screen_generic.png"), emit=0.8),
          bev=0, rot=(math.radians(-15), 0, math.radians(20)))
    C.box("BrowseBase", (0.4, 0.3, 0.05), (-1.7, 1.65, 0.03), C.mat_clay("#24163A", 0.4), bev=0.02)
    # shopping bag
    C.box("Bag", (0.7, 0.4, 0.8), (1.7, 1.5, 0.4), C.mat_clay(P["pink"], 0.55), bev=0.05)
    C.torus("BagHandle", 0.18, 0.03, (1.7, 1.5, 0.85), C.mat_clay(P["pink"], 0.55), rot=(math.radians(90), 0, 0))
    # age: cake with candle
    C.cyl("Cake", 0.45, 0.4, (1.7, -1.6, 0.2), C.mat_clay(P["cream"], 0.6), bev=0.06)
    C.cyl("Icing", 0.46, 0.08, (1.7, -1.6, 0.38), C.mat_clay(P["gold"], 0.5), bev=0.03)
    C.cyl("Candle", 0.035, 0.25, (1.7, -1.6, 0.55), C.mat_clay(P["mint"], 0.5))
    C.sphere("Flame", 0.05, (1.7, -1.6, 0.72), C.mat_emit("#FFB347", 10), scale=(1, 1, 1.6))
    # people like you: three mini figures
    for i, (dx, dy) in enumerate(((-0.35, 0.1), (0.0, -0.15), (0.35, 0.1))):
        Pr.figure(f"Mini{i}", (-1.7 + dx, -1.6 + dy, 0), rot=math.radians(-40), arm=None, scale=0.6)
    anchors = {"Browse": (-1.7, 1.5, 0.9), "Bag": (1.7, 1.5, 1.0), "Cake": (1.7, -1.6, 0.9), "Crowd": (-1.7, -1.6, 0.9)}
    for k, p in anchors.items():
        C.empty(k + "_TRK", (p[0], p[1], p[2] + 0.25))
    mint = C.mat_emit(P["mint"], 7)
    starts = {"Browse": PH[0] + 20, "Bag": PH[1] + 4, "Cake": PH[1] + 22, "Crowd": PH[2] + 6}
    for k, (x, y, _) in anchors.items():
        o = C.curve_line("L_" + k, [(x * 0.82, y * 0.82, 0.03), (x * 0.4, y * 0.4, 0.03), (0, 0, 0.05)], 0.022, mint)
        grow(o, starts[k], starts[k] + 22)
    pulse_rings((0, 0), n=3, period=30, frames=N, color=P["mint"], R=2.2, name="DataPulse", z=0.05)
    C.area("Key", (-5, -6, 9), (0, 0, 0.5), energy=1400, size=6, color="#B9A8FF")
    C.area("Rim", (4, 6, 4), (0, 0, 1), energy=500, size=3, color=P["mint"])
    cam = C.iso_cam((0, 0, 0.3), 8.0, 0, 50, 30)
    C.cam_keys(cam, 1, (0, -0.1, 0.3), -8, 52, 30, 10.0)
    C.cam_keys(cam, N, (0, -0.1, 0.3), 10, 56, 30, 9.0)
    return ["Phone_TRK", "Browse_TRK", "Bag_TRK", "Cake_TRK", "Crowd_TRK"]


# ================================================================ S14 the twist
def S14_twist(N, PH):
    C.box("Floor", (30, 30, 0.2), (0, 0, -0.1), C.mat_clay("#1A0F2C", 0.9), bev=0)
    mint = C.mat_emit(P["mint"], 5)
    for i, pts in enumerate([[(-8, -1, .02), (8, 1.5, .02)], [(-3, -8, .02), (1, 8, .02)], [(-8, 3, .02), (5, -8, .02)]]):
        C.curve_line(f"Grid{i}", pts, 0.02, mint)
    ph = Pr.phone("Phone", (0, 0, 0.6), rot=(math.radians(-6), 0, math.radians(35)), screen="screen_generic.png",
                  emit=1.2, scale=1.7)
    micp = C.empty("Mic", (0.9, 1.0, 2.4))
    ball = C.sphere("MicBall", 0.32, (0, 0, 0), C.mat_emit(P["pink"], 3))
    ball.parent = micp
    C.torus("MicRing", 0.45, 0.025, (0, 0, 0), C.mat_emit(P["pink"], 6), rot=(math.radians(90), 0, 0)).parent = micp
    C.empty("Mic_TRK", (0.9, 1.0, 2.4))
    cable = C.curve_line("Cable", [(0.9, 1.0, 2.1), (0.4, 0.2, 1.6), (0.1, -0.3, 0.75)], 0.02, C.mat_emit(P["pink"], 4))
    # cable snaps and the mic drifts away / shrinks on "ज़रूरत ही नहीं"
    cu = cable.data
    cu.bevel_factor_start = 0.0
    cu.keyframe_insert("bevel_factor_start", frame=PH[2])
    cu.bevel_factor_start = 1.0
    cu.keyframe_insert("bevel_factor_start", frame=PH[2] + 16)
    for f, z, s in ((1, 2.4, 1.0), (PH[2], 2.4, 1.0), (PH[2] + 20, 3.2, 0.35), (PH[2] + 30, 3.4, 0.001)):
        micp.location.z = z
        micp.scale = (s,) * 3
        micp.keyframe_insert("location", frame=f)
        micp.keyframe_insert("scale", frame=f)
    for f, z in ((1, 0.6), (N, 0.8)):
        ph.location.z = z
        ph.keyframe_insert("location", frame=f)
    C.area("Key", (-5, -6, 9), (0, 0, 1), energy=900, size=5, color="#B9A8FF")
    C.point("PinkFill", (0.9, 1.0, 2.0), energy=200, color=P["pink"])
    cam = C.iso_cam((0, 0, 1.0), 6.5, 20, 30, 30)
    C.cam_keys(cam, 1, (0.2, 0.2, 1.3), 15, 26, 30, 5.6)
    C.cam_keys(cam, N, (0, 0, 0.8), 32, 34, 30, 6.8)
    return ["Phone_TRK", "Mic_TRK"]


# ================================================================ S16 watching
def S16_watching(N, PH):
    Pr.city(extent=12, gap=1.5, clear_radius=2.2, seed=9)
    C.box("Ground", (40, 40, 0.2), (0, 0, -0.1), C.mat_clay("#1A0F2C", 0.9), bev=0)
    ped = C.cyl("Pedestal", 1.1, 0.35, (0, 0, 0.175), C.mat_clay("#24163A", 0.5), verts=96, bev=0.05)
    C.torus("PedGlow", 1.1, 0.025, (0, 0, 0.35), C.mat_emit(P["mint"], 5))
    ph = Pr.phone("Phone", (0, 0, 0.36), rot=(0, 0, math.radians(30)), screen="screen_ad_scooty.png", emit=1.2,
                  scale=1.0)
    C.spot("Spot", (0, 0, 6), (0, 0, 0), energy=600, angle=24, color="#B9FFE9")
    C.area("Key", (-6, -6, 12), (0, 0, 0), energy=500, size=8, color="#8F7CFF")
    C.empty("Eye_TRK", (0, 0, 1.6))
    cam = C.iso_cam((0, 0, 0.4), 12, 40, 55, 40)
    C.cam_keys(cam, 1, (0, 0, 0.4), 50, 62, 40, 14)
    C.cam_keys(cam, N, (0, 0, 0.6), 35, 40, 40, 5.5)
    return ["Phone_TRK", "Eye_TRK"]


# ================================================================ S17 the question
def S17_question(N, PH):
    you, fr, py, pf = tapri_set()
    steam((0.33, 1.75, 1.75), frames=N)
    tapri_cam(N, az0=48, az1=42, scale0=6.2, scale1=5.4, target=(-0.3, -0.6, 0.9))
    return ["You_TRK", "Friend_TRK", "PhoneYou_TRK", "PhoneFriend_TRK"]


# ================================================================ S18 share
def S18_share(N, PH):
    you, fr, py, pf = tapri_set()
    steam((0.33, 1.75, 1.75), frames=N)
    Pr.swap_screen(py, ["screen_shared.png"], [1], emit=1.2)
    land = PH[2] + 12
    Pr.swap_screen(pf, ["screen_generic_dark.png", "screen_shared.png"], [1, land], emit=1.3)
    card = C.empty("ShareCard", (0, 0, 0))
    pl = C.plane("ShareCardP", 0.24, 0.24, (0, 0, 0), C.mat_image(Pr.tex("icon_videos.png"), emit=1.5, alpha=True))
    pl.parent = card
    C.hide_until(card, PH[1], land + 1)
    a, b = Vector((-0.32, -0.75, 0.85)), Vector((0.35, -0.35, 0.85))
    mid = (a + b) / 2 + Vector((0, 0, 0.8))
    for k in range(13):
        t = k / 12
        p = (1 - t) ** 2 * a + 2 * (1 - t) * t * mid + t * t * b
        card.location = p
        card.rotation_euler = (0, 0, t * 6.283)
        f = PH[1] + int(C.ease(t) * (land - PH[1]))
        card.keyframe_insert("location", frame=f)
        card.keyframe_insert("rotation_euler", frame=f)
    trail = C.curve_line("Trail", [tuple(a), tuple(mid), tuple(b)], 0.008, C.mat_emit(P["mint"], 6))
    grow(trail, PH[1], land)
    tapri_cam(N, az0=30, az1=36, scale0=4.2, scale1=5.6, elev=42, target=(0, -0.5, 0.85))
    return ["You_TRK", "Friend_TRK", "PhoneYou_TRK", "PhoneFriend_TRK"]


SHOTS = {k: v for k, v in globals().items() if k[:1] == "S" and k[1:3].isdigit()}
