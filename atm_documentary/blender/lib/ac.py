"""Wall-mounted split AC — same proportions and wall position as the reference
(long slim indoor unit high on the wall above the ATM, outlet + louver along the
bottom). Re-skinned: graphite front panel, silver body, small JUST KNOW IT badge,
temperature read-out, animated louver flap and vanes.

Named parts: AC_Root, AC_LouverPivot (rotate x to open), AC_Display, AC_Outlet (empty
at the centre of the outlet, used by airflow)."""
import math
import os
import bpy
from .common import (box, cylinder, plane, empty, parent, collection, mat_basic, mat_brushed,
                     mat_painted_metal, mat_emission, mat_image, BRAND, TEX)

L, DEP, H = 1.04, 0.24, 0.30


def build(loc=(-0.12, 0.0, 2.72)):
    c = collection("AC")
    body = mat_painted_metal("AC_Silver", (0.42, 0.43, 0.45), rough=0.3, flake=0.05)
    front = mat_painted_metal("AC_GraphiteGloss", (0.02, 0.021, 0.028), rough=0.18, flake=0.03)
    dark = mat_basic("AC_Outlet", (0.006, 0.006, 0.008), rough=0.6)
    vane = mat_basic("AC_Vane", (0.05, 0.05, 0.055), rough=0.5)
    alu = mat_brushed("AC_Trim", (0.6, 0.61, 0.63), rough=0.22)
    badge = mat_image("AC_Badge", os.path.join(TEX, "ac_badge.png"), emit_strength=0.6, alpha=True, rough=0.3)
    disp = mat_emission("AC_Display", BRAND["accent"], 18.0)
    root = empty("AC_Root", (0, 0, 0), c)
    parts = []

    def B(*a, **k):
        k.setdefault("coll", c)
        o = box(*a, **k)
        parts.append(o)
        return o

    # body (back half) — sits against wall (y = 0) and extends to y = -DEP
    B("AC_Body", (L, DEP * 0.7, H), (0, -DEP * 0.35, 0), body, bevel=0.03, segs=5)
    # front panel — glossy graphite, slightly proud, rounded
    B("AC_Front", (L - 0.01, 0.05, H * 0.72), (0, -DEP + 0.02, H * 0.12), front, bevel=0.022, segs=6)
    # top intake grille lines
    for i in range(14):
        B(f"AC_Grille{i}", (L - 0.08, 0.006, 0.004), (0, -0.03 - i * 0.011, H / 2 + 0.001), dark, bevel=0)
    # thin brushed trim line under the front panel
    B("AC_TrimLine", (L - 0.02, 0.012, 0.008), (0, -DEP + 0.005, -H * 0.24), alu, bevel=0.002)
    # outlet recess along the bottom
    B("AC_OutletRecess", (L - 0.1, DEP * 0.55, 0.05), (0, -DEP * 0.62, -H / 2 + 0.02), dark, bevel=0.01)
    for i in range(22):  # vertical vanes inside outlet
        x = -L / 2 + 0.08 + i * (L - 0.16) / 21
        B(f"AC_VVane{i}", (0.004, DEP * 0.45, 0.04), (x, -DEP * 0.62, -H / 2 + 0.02), vane, bevel=0)
    # louver flap (pivot along its back edge)
    piv = empty("AC_LouverPivot", (0, -DEP + 0.01, -H / 2 + 0.005), c)
    parts.append(piv)
    flap = B("AC_Louver", (L - 0.08, 0.11, 0.012), (0, -DEP + 0.065, -H / 2 + 0.005), front, bevel=0.005)
    parent([flap], piv)
    # display + badge
    B("AC_DisplayWin", (0.07, 0.006, 0.03), (L / 2 - 0.12, -DEP - 0.006, -0.02), dark, bevel=0.004)
    d = B("AC_Display", (0.05, 0.004, 0.012), (L / 2 - 0.12, -DEP - 0.009, -0.02), disp, bevel=0)
    bd = plane("AC_BadgePlane", (0.16, 0.032), (0, -DEP - 0.006, 0.02), badge, rot=(math.pi / 2, 0, 0), coll=c)
    parts.append(bd)
    out = empty("AC_Outlet", (0, -DEP * 0.85, -H / 2 - 0.01), c)
    parts.append(out)
    parent([p for p in parts if p.parent is None], root)
    root.location = loc
    return root


def animate_louver(frame_open_start, frame_open_end, angle_deg=58):
    piv = bpy.data.objects["AC_LouverPivot"]
    piv.rotation_euler = (0, 0, 0)
    piv.keyframe_insert("rotation_euler", frame=frame_open_start, index=0)
    piv.rotation_euler = (math.radians(angle_deg), 0, 0)
    piv.keyframe_insert("rotation_euler", frame=frame_open_end, index=0)
