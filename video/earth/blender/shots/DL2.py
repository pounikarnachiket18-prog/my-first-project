"""DL2 — "...aur Sansad Bhavan mein ek aur busy din." (9.4-12.0 s)
Aerial orbit around the circular Parliament House; cars on the ring road, the national flag flying."""
import math, random
from common import camera, key_cam_path, lerp, ease_in_out
import delhi as DL
import delhi_scene as DS

FRAMES = 82


def build():
    DS.setup(samples=4, blur=False)
    rng = random.Random(12)
    sb = DL.sansad_bhavan()
    frames = list(range(0, FRAMES + 1))
    cars = []
    for k in range(18):
        a = 2 * math.pi * k / 18 + rng.uniform(-0.1, 0.1)
        cars.append(DS.vehicle(rng.choice(["car", "car", "car", "auto"]), f"SV{k}", (math.cos(a) * 92, math.sin(a) * 92, 0.05), a + math.pi / 2, rng))
    DS.drive_ring(cars, frames, speed=6.0 / 30)
    for k in range(40):
        DL.tree(f"STree{k}", (rng.uniform(-260, 260), rng.choice([-1, 1]) * rng.uniform(160, 260), 0), rng, h=rng.uniform(9, 13))
    DL.wave_flag(sb["flag"], frames, strength=0.25, speed=0.25)
    cam = camera(lens=28, fstop=8)

    def pos(f):
        a = math.radians(lerp(-125, -95, ease_in_out(f / FRAMES)))
        return (math.cos(a) * 250, math.sin(a) * 250, lerp(95, 80, f / FRAMES))
    key_cam_path(cam, frames, pos, lambda f: (0, 0, 8))
    DL.delhi_day(sun_az=120, sun_elev=30)
