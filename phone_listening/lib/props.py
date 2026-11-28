"""Procedural props: clay people, phones, the chai tapri, diorama stage, city blocks."""
import math
import os
import random

import bpy

from . import core as C
from .core import lin

TEX = os.path.join(C.ROOT, "assets", "textures")
P = {
    "bg": "#170C28", "ground": "#2B1A47", "ground_hi": "#3A2560", "clay": "#7E6AA8", "clay_dark": "#4C3B72",
    "pink": "#FF3D8B", "mint": "#3DFFC2", "gold": "#FFC14D", "cream": "#FBF4EA", "ink": "#1A1026",
    "wood": "#6B3F5E", "wood_dark": "#4A2843",
}


def tex(name):
    return os.path.join(TEX, name)


# ---------------------------------------------------------------- stage
def stage(size=(9, 9), depth=0.6, color=None, radius=None, name="Stage"):
    """Floating diorama slab (rounded square, or disc if radius)."""
    m = C.mat_clay(color or P["ground"], 0.85)
    if radius:
        o = C.cyl(name, radius, depth, (0, 0, -depth / 2), m, verts=96, bev=0.08)
    else:
        o = C.box(name, (size[0], size[1], depth), (0, 0, -depth / 2), m, bev=0.25, segs=6)
    return o


# ---------------------------------------------------------------- people
def figure(name, loc=(0, 0, 0), rot=0.0, color=None, scarf=None, arm="up", sit=False, scale=1.0):
    """Lilac clay person: bean body, head, one arm, a little scarf band. Returns root empty."""
    root = C.empty(name, loc)
    root.rotation_euler = (0, 0, rot)
    root.scale = (scale,) * 3
    clay = C.mat_clay(color or P["clay"], 0.55, sheen=0.3)
    base = C.cyl(name + "_base", 0.3, 0.08, (0, 0, 0.04), C.mat_clay(P["clay_dark"], 0.6), bev=0.03)
    body = C.cyl(name + "_body", 0.25, 0.7, (0, 0, 0.45), clay, r2=0.17, bev=0.12)
    head = C.sphere(name + "_head", 0.19, (0, 0, 1.0), clay)
    band = C.torus(name + "_scarf", 0.18, 0.045, (0, 0, 0.78), C.mat_clay(scarf or P["gold"], 0.5))
    parts = [base, body, head, band]
    # arm (capsule) from shoulder
    if arm:
        a = C.cyl(name + "_arm", 0.06, 0.38, (0, 0, 0), clay, bev=0.05)
        a.location = (0.0, -0.22, 0.62)
        a.rotation_euler = (math.radians(-60 if arm == "up" else -25), 0, 0)
        parts.append(a)
        hand = C.sphere(name + "_hand", 0.075, (0, -0.40, 0.74 if arm == "up" else 0.47), clay)
        parts.append(hand)
    for p in parts:
        p.parent = root
    C.empty(name + "_TRK", (0, 0, 1.35), parent=root)
    return root


# ---------------------------------------------------------------- phone
def phone(name, loc=(0, 0, 0), rot=(0, 0, 0), screen="screen_generic.png", emit=1.4, scale=1.0, body="#120A1F"):
    """Phone lying flat (screen +Z). Long axis = local Y. Returns root; screen obj = root['screen']."""
    root = C.empty(name, loc)
    root.rotation_euler = rot
    root.scale = (scale,) * 3
    W, L, T = 0.46, 0.98, 0.045
    b = C.box(name + "_body", (W, L, T), (0, 0, T / 2), C.mat_clay(body, 0.25, coat=0.6), bev=0.06, segs=6)
    b.parent = root
    rim = C.box(name + "_rim", (W + 0.012, L + 0.012, T * 0.6), (0, 0, T * 0.35), C.mat_clay("#3A2560", 0.3), bev=0.065,
                segs=6)
    rim.parent = root
    sm = C.mat_image(tex(screen), emit=emit, rough=0.2, name=f"{name}_scr_{screen}") if screen else \
        C.mat_clay("#0B0614", 0.08, coat=1.0)
    s = C.plane(name + "_screen", W - 0.04, L - 0.04, (0, 0, T + 0.0015), sm)
    _round_uv_plane(s)
    s.parent = root
    root["screen"] = s.name
    C.empty(name + "_TRK", (0, 0, 0.05), parent=root)
    return root


def _round_uv_plane(o):
    """Bevel the plane corners so the screen looks rounded."""
    m = o.modifiers.new("round", "BEVEL")
    m.affect = "VERTICES"
    m.width = 0.06
    m.segments = 6


def set_screen(phone_root, image_name, emit=1.4, frame=None):
    s = bpy.data.objects[phone_root["screen"]]
    mat = C.mat_image(tex(image_name), emit=emit, rough=0.2, name=f"{phone_root.name}_{image_name}")
    if frame is None:
        C.assign(s, mat)
    else:
        if not s.data.materials:
            s.data.materials.append(mat)
        s.data.materials.append(mat)
    return mat


def swap_screen(phone_root, images, frames, emit=1.4):
    """Switch the screen texture at the given frames (material slot index keyed via a mix trick):
    we duplicate screen planes and toggle their render visibility."""
    base = bpy.data.objects[phone_root["screen"]]
    objs = []
    for i, (img, f) in enumerate(zip(images, frames)):
        o = base.copy()
        o.data = base.data.copy()
        C.link(o)
        o.parent = phone_root
        o.location.z += 0.0005 * (i + 1)
        C.assign(o, C.mat_image(tex(img), emit=emit, rough=0.2, name=f"{phone_root.name}_{img}"))
        nxt = frames[i + 1] if i + 1 < len(frames) else None
        C.hide_until(o, f, nxt)
        objs.append(o)
    return objs


# ---------------------------------------------------------------- chai tapri
def tapri(loc=(0, 0, 0), rot=0.0, name="Tapri"):
    root = C.empty(name, loc)
    root.rotation_euler = (0, 0, rot)
    wood = C.mat_clay(P["wood"], 0.7)
    wood_d = C.mat_clay(P["wood_dark"], 0.7)
    parts = []
    parts.append(C.box(name + "_counter", (2.4, 0.9, 1.05), (0, 0, 0.525), wood, bev=0.05))
    parts.append(C.box(name + "_top", (2.55, 1.0, 0.08), (0, 0, 1.09), wood_d, bev=0.03))
    # sign board on the front face
    sign = C.plane(name + "_sign", 2.0, 0.5, (0, -0.456, 0.62), C.mat_image(tex("tapri_sign.png"), emit=0.25),
                   rot=(math.radians(90), 0, 0))
    parts.append(sign)
    # posts + striped awning
    for x in (-1.15, 1.15):
        parts.append(C.cyl(name + f"_post{x}", 0.04, 1.5, (x, 0.4, 1.85), wood_d))
    aw = C.plane(name + "_awning", 2.7, 1.3, (0, -0.05, 2.55), C.mat_image(tex("awning.png"), rough=0.8),
                 rot=(math.radians(-22), 0, 0))
    sol = aw.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.04
    parts.append(aw)
    # stove + kettle
    parts.append(C.cyl(name + "_stove", 0.22, 0.12, (0.55, 0.15, 1.19), C.mat_clay("#2A1A3E", 0.4), bev=0.02))
    flame = C.cyl(name + "_flame", 0.12, 0.02, (0.55, 0.15, 1.255), C.mat_emit("#FF7A3D", 8))
    parts.append(flame)
    k = C.sphere(name + "_kettle", 0.24, (0.55, 0.15, 1.45), C.mat_clay("#C9B8E8", 0.25, coat=0.5), scale=(1, 1, 0.85))
    parts.append(k)
    parts.append(C.cyl(name + "_spout", 0.035, 0.32, (0.33, 0.15, 1.52), C.mat_clay("#C9B8E8", 0.25),
                       rot=(0, math.radians(-60), 0)))
    parts.append(C.torus(name + "_handle", 0.14, 0.025, (0.55, 0.15, 1.72), C.mat_clay("#C9B8E8", 0.25),
                         rot=(math.radians(90), 0, 0)))
    C.empty(name + "_steam", (0.33, 0.15, 1.75), parent=root)
    # jars of biscuits
    for i, x in enumerate((-0.85, -0.5)):
        parts.append(C.cyl(name + f"_jar{i}", 0.13, 0.32, (x, 0.1, 1.29), C.mat_glass("#FFE3B0", 0.15), bev=0.03))
        parts.append(C.cyl(name + f"_jarlid{i}", 0.12, 0.05, (x, 0.1, 1.47), C.mat_clay(P["pink"], 0.4), bev=0.01))
    # hanging bulb
    parts.append(C.cyl(name + "_wire", 0.006, 0.5, (-0.2, -0.1, 2.15), C.mat_clay("#111111", 0.5)))
    bulb = C.sphere(name + "_bulb", 0.07, (-0.2, -0.1, 1.88), C.mat_emit(P["gold"], 25))
    parts.append(bulb)
    for p in parts:
        p.parent = root
    L = C.point(name + "_bulb_light", (-0.2, -0.1, 1.82), energy=60, color=P["gold"], radius=0.08)
    L.parent = root
    return root


def chai_glass(name, loc, scale=1.0):
    root = C.empty(name, loc)
    root.scale = (scale,) * 3
    g = C.cyl(name + "_g", 0.06, 0.15, (0, 0, 0.075), C.mat_glass("#FFFFFF", 0.08), r2=0.075, verts=24)
    tea = C.cyl(name + "_tea", 0.058, 0.1, (0, 0, 0.055), C.mat_clay("#C47A3A", 0.3), r2=0.068, verts=24)
    g.parent = root
    tea.parent = root
    return root


def round_table(name, loc, r=0.75, h=0.75):
    root = C.empty(name, loc)
    top = C.cyl(name + "_top", r, 0.08, (0, 0, h), C.mat_clay(P["wood"], 0.6), verts=64, bev=0.03)
    leg = C.cyl(name + "_leg", 0.07, h, (0, 0, h / 2), C.mat_clay(P["wood_dark"], 0.6))
    foot = C.cyl(name + "_foot", 0.3, 0.05, (0, 0, 0.025), C.mat_clay(P["wood_dark"], 0.6), bev=0.02)
    for p in (top, leg, foot):
        p.parent = root
    return root


def stool(name, loc):
    root = C.empty(name, loc)
    C.cyl(name + "_s", 0.28, 0.08, (0, 0, 0.5), C.mat_clay(P["wood_dark"], 0.6), bev=0.03).parent = root
    for a in range(3):
        ang = a * 2 * math.pi / 3
        C.cyl(name + f"_l{a}", 0.03, 0.5, (0.18 * math.cos(ang), 0.18 * math.sin(ang), 0.25),
              C.mat_clay(P["wood_dark"], 0.6)).parent = root
    return root


def scooty3d(name, loc, rot=0.0, color="#3DFFC2", scale=1.0):
    """Toy scooter (generic shapes, no brand)."""
    root = C.empty(name, loc)
    root.rotation_euler = (0, 0, rot)
    root.scale = (scale,) * 3
    body = C.mat_clay(color, 0.35, coat=0.6)
    dark = C.mat_clay("#1A1026", 0.6)
    for y in (-0.42, 0.42):
        C.torus(name + f"_w{y}", 0.17, 0.065, (0, y, 0.2), dark, rot=(0, math.radians(90), 0)).parent = root
    C.box(name + "_deck", (0.26, 0.7, 0.1), (0, 0, 0.32), body, bev=0.04).parent = root
    C.box(name + "_rear", (0.32, 0.45, 0.32), (0, 0.3, 0.48), body, bev=0.12, segs=6).parent = root
    C.box(name + "_seat", (0.26, 0.42, 0.08), (0, 0.28, 0.68), dark, bev=0.03).parent = root
    C.box(name + "_front", (0.28, 0.12, 0.75), (0, -0.4, 0.62), body, bev=0.05, rot=(math.radians(-15), 0, 0)).parent = root
    C.cyl(name + "_bar", 0.025, 0.55, (0, -0.48, 1.02), dark, rot=(0, math.radians(90), 0)).parent = root
    C.sphere(name + "_lamp", 0.06, (0, -0.48, 0.92), C.mat_emit("#FFF1C9", 6)).parent = root
    return root


# ---------------------------------------------------------------- city
def city(extent=14, gap=1.6, seed=5, clear_radius=2.6, name="City"):
    """Night blocks with lit windows; leaves a clearing around the origin."""
    rnd = random.Random(seed)
    root = C.empty(name)
    wm = C.mat_image(tex("windows.png"), emit=2.5, rough=0.8, name="windows")
    roof = C.mat_clay("#4C3B72", 0.85)
    n = int(extent / gap)
    for ix in range(-n, n + 1):
        for iy in range(-n, n + 1):
            x, y = ix * gap, iy * gap
            if math.hypot(x, y) < clear_radius or (abs(ix) % 4 == 0) or (abs(iy) % 5 == 0):
                continue
            h = rnd.choice([0.8, 1.2, 1.6, 2.2, 3.0, 3.8]) * (0.6 + 0.4 * min(1, math.hypot(x, y) / 6))
            w = gap * rnd.uniform(0.7, 0.9)
            b = C.box(f"{name}_{ix}_{iy}", (w, w, h), (x, y, h / 2), wm, bev=0.0)
            bpy.ops.object.mode_set(mode="OBJECT")
            _cube_uv(b, h)
            b.data.materials.append(roof)
            for p in b.data.polygons:
                if p.normal.z > 0.5:
                    p.material_index = 1
            b.parent = root
    return root


def _cube_uv(o, h):
    """Box-project UVs so the window texture tiles by world size."""
    me = o.data
    if not me.uv_layers:
        me.uv_layers.new()
    uv = me.uv_layers.active.data
    for p in me.polygons:
        n = p.normal
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            if abs(n.x) > 0.5:
                uv[li].uv = (v.y * 0.55, v.z * 0.55)
            elif abs(n.y) > 0.5:
                uv[li].uv = (v.x * 0.55, v.z * 0.55)
            else:
                uv[li].uv = (v.x * 0.1, v.y * 0.1)


# ---------------------------------------------------------------- glowing marks
def map_pin(name, loc, color=None, scale=1.0):
    root = C.empty(name, loc)
    root.scale = (scale,) * 3
    m = C.mat_emit(color or P["mint"], 5)
    head = C.sphere(name + "_h", 0.22, (0, 0, 0.75), m)
    cone = C.cyl(name + "_c", 0.17, 0.42, (0, 0, 0.44), m, r2=0.0, rot=(math.radians(180), 0, 0))
    disc = C.cyl(name + "_d", 0.3, 0.02, (0, 0, 0.01), C.mat_emit(color or P["mint"], 1.5), verts=48)
    for p in (head, cone, disc):
        p.parent = root
    return root


def ring(name, R, w=0.035, loc=(0, 0, 0.02), color=None, strength=5):
    o = C.torus(name, R, w, loc, C.mat_emit(color or P["mint"], strength))
    o.scale.z = 0.25
    return o
