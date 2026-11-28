"""DL5 — "...aur dhool ki ek deewar Sansad Bhavan ko poori tarah dhak legi!" (31.0-35.5 s)
A towering wall of dust rolls in from the west and swallows the circular Parliament House; the flag streams stiff in the gale."""
import math, random
from common import camera, key_cam_path, lerp, ease_in_out
import delhi as DL
import delhi_scene as DS

FRAMES = 139


def build():
    DS.setup(samples=4, blur=False)
    rng = random.Random(15)
    sb = DL.sansad_bhavan()
    frames = list(range(0, FRAMES + 1))
    for k in range(40):
        DL.tree(f"STree{k}", (rng.uniform(-260, 260), rng.choice([-1, 1]) * rng.uniform(160, 260), 0), rng, h=rng.uniform(9, 13))
    DL.wave_flag(sb["flag"], frames, strength=0.12, speed=0.9)
    cam = camera(lens=24, fstop=8)
    key_cam_path(cam, frames,
                 lambda f: (lerp(205, 190, f / FRAMES), lerp(-190, -180, f / FRAMES), lerp(34, 40, f / FRAMES)),
                 lambda f: (lerp(-60, -20, ease_in_out(f / FRAMES)), lerp(10, 0, f / FRAMES), lerp(55, 30, ease_in_out(f / FRAMES))))
    DL.delhi_day(sun_az=150, sun_elev=34, haze=0.0011)
    # the wall: a deep slab of large dust sprites whose front travels east from x=-700 to beyond the building
    DS.dust_cards(cam, frames, ((-1100, -620), (-450, 450), (0, 280)), 130, (90, 220), (5.4, 0, 0.0), rng,
                  color=(0.56, 0.41, 0.28), alpha=1.0, key="wall", strength=1.05)
    DS.dust_cards(cam, frames, ((-700, -350), (-400, 400), (0, 90)), 50, (40, 110), (5.8, 0, 0.1), rng,
                  color=(0.5, 0.36, 0.24), alpha=1.0, key="front", strength=1.0)
