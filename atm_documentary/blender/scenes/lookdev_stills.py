"""Look-dev stills for the Phase-5 review: same scene/assets as Scene 01, alternate cameras.

  lookdev_atm_hero.png       low-angle ATM hero (customer hidden)
  lookdev_goggles_pov.png    ATM-screen POV close-up of the customer's goggles
  lookdev_topdown.png        top-down room shot
  lookdev_character.png      full-body three-quarter of the customer at the ATM
Usage: python3 lookdev_stills.py [--scale 100] [--samples 32]
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import scene01_ac_cold_open as s01  # noqa: E402
from lib import common as C  # noqa: E402

OUT = os.path.join(s01.PROJ, "renders", "previews")


def shot(sc, cam, name, loc, target, lens, fstop, focus=None):
    cam.constraints.clear()
    if cam.animation_data:
        cam.animation_data_clear()
    if cam.data.animation_data:
        cam.data.animation_data_clear()
    cam.location = loc
    C.look_at(cam, target)
    cam.data.lens = lens
    cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_object = None
    cam.data.dof.focus_distance = focus or (C.Vector(target) - C.Vector(loc)).length
    sc.render.filepath = os.path.join(OUT, f"lookdev_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("saved", name, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", type=int, default=100)
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    sc = s01.build()
    sc.render.resolution_percentage = a.scale
    sc.cycles.samples = a.samples
    sc.render.use_motion_blur = False
    sc.frame_set(240)
    os.makedirs(OUT, exist_ok=True)
    cam = bpy.data.objects["Cam"]
    want = set(a.only.split(",")) if a.only else None
    cust = [o for o in bpy.data.collections["Customer"].all_objects]

    if not want or "goggles_pov" in want:
        # from just in front of the ATM screen, looking back at the customer's face
        shot(sc, cam, "goggles_pov", (-0.03, -0.655, 1.70), (0.075, -0.98, 1.69), 24, 2.0)
    if not want or "character" in want:
        shot(sc, cam, "character", (1.95, -2.95, 1.45), (0.05, -0.85, 1.05), 35, 3.5)
    if not want or "topdown" in want:
        shot(sc, cam, "topdown", (0.25, -1.55, 3.25), (0.0, -0.75, 0.6), 24, 5.6)
    if not want or "atm_hero" in want:
        for o in cust:
            o.hide_render = True
        shot(sc, cam, "atm_hero", (0.95, -1.75, 0.32), (0.0, -0.4, 1.25), 26, 4.0)
        for o in cust:
            o.hide_render = False


if __name__ == "__main__":
    main()
