"""DL6 — "Delhi mein mahino tak suraj dhalega hi nahi..." (59.7-63.4 s)
Six months of day: India Gate under a sun stuck overhead; the lawns burnt brown, the avenue empty, the air shimmering."""
import random
from common import camera, key_cam_path, lerp, ease_in_out
import delhi as DL
import delhi_scene as DS

FRAMES = 115


def build():
    DS.setup(samples=4, blur=False)
    rng = random.Random(16)
    DS.gate_set(rng, x_min=-500, x_max=-20, lamps=True)
    DS.recolor_grass((0.32, 0.22, 0.1), (0.52, 0.38, 0.18))
    frames = list(range(0, FRAMES + 1))
    cam = camera(lens=24, fstop=8)
    key_cam_path(cam, frames,
                 lambda f: (lerp(-95, -80, ease_in_out(f / FRAMES)), -16, lerp(1.4, 2.2, f / FRAMES)),
                 lambda f: (0, 0, lerp(30, 34, f / FRAMES)))
    DS.scorching()
