"""Hand props + small set pieces."""
import math

import bpy

from . import core as C
from . import look


def torch(name, on=True, energy=320, beam=24):
    root = C.empty(name)
    C.cyl(name + "_body", 0.03, 0.03, 0.22, (0, 0, 0), C.mat("torch_black", "1a1a1a", rough=0.4), rot=(math.pi / 2, 0, 0),
          parent=root, segs=12)
    C.cyl(name + "_head", 0.05, 0.035, 0.07, (0, -0.14, 0), C.mat("torch_black", "1a1a1a"), rot=(math.pi / 2, 0, 0),
          parent=root, segs=12)
    C.cyl(name + "_lens", 0.045, 0.045, 0.01, (0, -0.178, 0), C.mat("torch_lens", "ffffff", emit="fffbe8",
          strength=60.0 if on else 0.0), rot=(math.pi / 2, 0, 0), parent=root, segs=12)
    li = None
    if on:
        ld = bpy.data.lights.new(name + "_L", "SPOT")
        ld.energy = energy
        ld.color = (1.0, 0.97, 0.88)
        ld.spot_size = math.radians(beam)
        ld.spot_blend = 0.35
        ld.shadow_soft_size = 0.02
        ld.use_shadow = True
        li = bpy.data.objects.new(name + "_L", ld)
        C.link(li)
        li.parent = root
        li.location = (0, -0.19, 0)
        li.rotation_euler = (math.radians(90), 0, 0)  # spot (-Z) -> -Y
    return root, li


def cash(name):
    root = C.empty(name)
    for i in range(3):
        C.box(name + f"_n{i}", (0.15, 0.07, 0.004), (0.004 * i, 0.003 * i, 0.003 * i),
              C.mat("rupee_note", "8fbf7a", rough=0.8), parent=root, rot=(0, 0, math.radians(i * 7)))
    return root


def diary(name):
    """red diary: two covers hinged on the spine; returns (root, back, front_hinge)."""
    red = C.mat("diary_red", "8e1a1a", rough=0.6)
    page = C.mat("paper", "f2ecd8", rough=0.9)
    root = C.empty(name)
    back = C.box(name + "_back", (0.15, 0.012, 0.21), (0.075, 0, 0), red, parent=root, bevel=0.003)
    C.box(name + "_pages", (0.14, 0.012, 0.2), (0.073, -0.01, 0), page, parent=root)
    hinge = C.empty(name + "_hinge", (0, -0.017, 0), parent=root)
    C.box(name + "_front", (0.15, 0.01, 0.21), (0.075, 0, 0), red, parent=hinge, bevel=0.003)
    return root, hinge


def stick(name, length=1.3):
    return C.cyl(name, 0.018, 0.016, length, (0, 0, 0), C.mat("lathi", "6a4220", rough=0.7), segs=8)


def jerrycan(name, loc=(0, 0, 0)):
    root = C.empty(name, loc)
    C.box(name + "_b", (0.32, 0.18, 0.4), (0, 0, 0.2), C.mat("jerry_yellow", "e8c020", rough=0.4), parent=root,
          bevel=0.03)
    C.box(name + "_h", (0.14, 0.04, 0.05), (0.05, 0, 0.43), C.mat("jerry_yellow", "e8c020"), parent=root)
    C.cyl(name + "_neck", 0.03, 0.03, 0.08, (-0.1, 0, 0.43), C.mat("jerry_yellow", "e8c020"), parent=root, segs=8)
    return root


def sack(name, loc=(0, 0, 0), rot=(0, 0, 0)):
    return C.box(name, (0.62, 0.38, 0.3), loc, C.mat("sack", "d9c9a0", rough=0.95), rot=rot, bevel=0.11,
                 bevel_segs=2)


def register(name):
    root = C.empty(name)
    C.box(name + "_cover", (0.46, 0.32, 0.02), (0, 0, 0.0), C.mat("reg_cover", "28487e", rough=0.6), parent=root)
    p = C.mat("register_page", tex="register.png", rough=0.9)
    C.plane(name + "_pages", 0.44, 0.3, (0, 0, 0.012), p, rot=(math.pi / 2, 0, 0), parent=root)
    return root


def glass_tea(name):
    return C.cyl(name, 0.035, 0.03, 0.09, (0, 0, 0), C.mat("chai_glass", "c89a5a", rough=0.1), segs=10)


def roti(name):
    return C.cyl(name, 0.09, 0.09, 0.01, (0, 0, 0), C.mat("roti", "d9b070", rough=0.9), segs=16)
