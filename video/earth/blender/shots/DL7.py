"""DL7 — "...aur phir aayegi lambi raat, jab India Gate bhi barf mein dhak jaayega." (63.4-68.6 s)
Six months of night: India Gate and the avenue under snow and frost, a sky full of stars, faint cold starlight."""
import random
from common import camera, key_cam_path, lerp, ease_in_out
import delhi as DL
import delhi_scene as DS

FRAMES = 176


def build():
    DS.setup(samples=6, blur=False)
    rng = random.Random(17)
    DS.gate_set(rng, x_min=-600, x_max=-20, lamps=False)
    DS.frost_all(1.0)
    DS.recolor_grass((0.8, 0.84, 0.9), (0.9, 0.93, 0.98))
    frames = list(range(0, FRAMES + 1))
    cam = camera(lens=24, fstop=8)
    key_cam_path(cam, frames,
                 lambda f: (lerp(-70, -105, ease_in_out(f / FRAMES)), lerp(-22, -26, f / FRAMES), lerp(2.0, 6.0, ease_in_out(f / FRAMES))),
                 lambda f: (0, 0, lerp(26, 22, f / FRAMES)))
    DS.night(strength=1.6)
