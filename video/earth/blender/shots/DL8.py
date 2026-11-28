"""DL8 — "India Gate se Marine Drive tak, har sunrise isi ghoomti hui Earth ka gift hai." (74.6-84.0 s)
The Earth turns again: the sun rises behind India Gate; the camera cranes up from the walkway as early joggers pass."""
import random
from common import camera, key_cam_path, lerp, ease_in_out
import delhi as DL
import delhi_scene as DS

FRAMES = 286


def build():
    DS.setup(samples=4, blur=False)
    rng = random.Random(18)
    DS.gate_set(rng, x_min=-800, x_max=-20)
    frames = list(range(0, FRAMES + 1))
    js = DS.joggers(rng, 12, -330, -60)
    DS.animate_joggers(js, frames)
    cam = camera(lens=30, fstop=8)
    key_cam_path(cam, frames,
                 lambda f: (lerp(-300, -235, ease_in_out(f / FRAMES)), lerp(-3, 0, f / FRAMES), lerp(1.6, 34, ease_in_out(f / FRAMES))),
                 lambda f: (0, 0, lerp(14, 24, ease_in_out(f / FRAMES))))
    DS.sunrise(elev=4.0, az_deg=2.0)
