"""Stylised cartoon Indian truck driver (big head, moustache, gamcha) + sandwich."""
import bpy, math
from common import mat, box, cyl, sphere, torus, empty

def build_driver(parent, c, loc=(0.58, 4.70, 2.0)):
    skin = mat("Skin", (0.50, 0.29, 0.17), rough=0.55)
    hair = mat("Hair", (0.02, 0.018, 0.016), rough=0.6)
    white = mat("EyeWhite", (0.95, 0.95, 0.95), rough=0.25)
    pupil = mat("Pupil", (0.01, 0.01, 0.01), rough=0.2)
    shirt = mat("Shirt", (0.10, 0.42, 0.72), rough=0.8)
    gamcha_r = mat("Gamcha", (0.75, 0.06, 0.05), rough=0.85)
    lip = mat("Mouth", (0.30, 0.05, 0.05), rough=0.5)
    D = empty("DRIVER", loc, parent, c)
    body = empty("DRV_BODY", (0, 0, 0), D, c)
    cyl("Torso", 0.24, 0.62, (0, 0, 0.32), material=shirt, c=c, parent=body, verts=20, r2=0.20)
    sphere("Belly", 0.25, (0, 0.04, 0.12), shirt, c, body, 16, 10, (1, 0.9, 0.8))
    torus("GamchaRing", 0.17, 0.05, (0, 0, 0.62), (0, 0, 0), gamcha_r, c, body, 20, 8)
    box("GamchaTail", (0.14, 0.04, 0.38), (-0.12, 0.17, 0.42), gamcha_r, c, body, rot=(0.2, 0, 0.2))
    H = empty("DRV_HEAD", (0, 0.02, 0.88), body, c)
    sphere("Head", 0.23, (0, 0, 0), skin, c, H, 28, 16, (1.0, 0.95, 1.05))
    sphere("EarL", 0.06, (-0.225, 0, 0), skin, c, H, 10, 8, (0.5, 1, 1))
    sphere("EarR", 0.06, (0.225, 0, 0), skin, c, H, 10, 8, (0.5, 1, 1))
    sphere("HairCap", 0.235, (0, -0.02, 0.05), hair, c, H, 24, 12, (1.02, 1.0, 0.92))
    for k, (x, y, rz) in enumerate(((-0.12, 0.10, 0.5), (0.0, 0.14, 0.0), (0.12, 0.10, -0.5),
                                     (-0.16, -0.02, 0.9), (0.16, -0.02, -0.9), (0.0, -0.1, 0.0))):
        cyl(f"Spike{k}", 0.06, 0.18, (x, y, 0.24), (0.5 if y > 0.05 else -0.3, rz * 0.4, 0),
            material=hair, c=c, parent=H, verts=8, r2=0.0)
    E = empty("DRV_EYES", (0, 0.19, 0.04), H, c)
    for sx in (-1, 1):
        sphere(f"Eye{sx}", 0.062, (sx * 0.075, 0, 0), white, c, E, 16, 10, (1, 0.6, 1.15))
        sphere(f"Pupil{sx}", 0.022, (sx * 0.075, 0.035, 0.0), pupil, c, E, 10, 8)
        box(f"Brow{sx}", (0.08, 0.02, 0.02), (sx * 0.08, 0.0, 0.10), hair, c, E, rot=(0, sx * 0.25, 0))
    sphere("Nose", 0.045, (0, 0.235, -0.03), skin, c, H, 12, 8, (1, 1, 1.1))
    sphere("Moustache", 0.075, (0, 0.215, -0.085), hair, c, H, 14, 8, (1.6, 0.5, 0.45))
    MO = empty("DRV_MOUTH", (0, 0.21, -0.14), H, c)
    sphere("MouthO", 0.035, (0, 0, 0), lip, c, MO, 12, 8, (1.2, 0.4, 1.0))
    # arms (upper + fore) reaching the wheel
    for sx in (-1, 1):
        sh = empty(f"DRV_SHOULDER{sx}", (sx * 0.24, 0.0, 0.55), body, c, rot=(math.radians(-60), 0, sx * -0.2))
        cyl(f"UpperArm{sx}", 0.065, 0.36, (0, 0, -0.18), material=shirt, c=c, parent=sh, verts=10)
        el = empty(f"DRV_ELBOW{sx}", (0, 0, -0.36), sh, c, rot=(math.radians(-50), 0, 0))
        cyl(f"ForeArm{sx}", 0.05, 0.32, (0, 0, -0.16), material=skin, c=c, parent=el, verts=10)
        sphere(f"Hand{sx}", 0.06, (0, 0, -0.34), skin, c, el, 10, 8)
    return D


def build_sandwich(parent, c, loc=(0, 0, 0)):
    bread = mat("Bread", (0.80, 0.55, 0.28), rough=0.8)
    crumb = mat("Crumb", (0.95, 0.85, 0.62), rough=0.9)
    chutney = mat("Chutney", (0.25, 0.65, 0.12), rough=0.6)
    tomato = mat("Tomato", (0.80, 0.08, 0.04), rough=0.4)
    sw = empty("SANDWICH", loc, parent, c)
    for k, (z, m) in enumerate(((0.0, bread), (0.025, chutney), (0.04, tomato), (0.055, chutney), (0.08, bread))):
        th = 0.025 if m is bread else 0.012
        box(f"SW{k}", (0.24, 0.24, th * 1.4), (0, 0, z * 1.4), m, c, sw, rot=(0, 0, math.radians(45)), bevel=0.004)
    box("SWCrumb", (0.22, 0.22, 0.006), (0, 0, 0.13), crumb, c, sw, rot=(0, 0, math.radians(45)))
    return sw
