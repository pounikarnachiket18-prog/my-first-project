"""DL3 — "Lekin hum sab ek invisible speed par travel kar rahe hain... Delhi mein lagbhag 1,470..." (12.0-16.2 s)
Ground level beside a jogger on the walkway, India Gate ahead; ordinary morning traffic around the hexagon."""
import math, random
from common import camera, key_cam_path, lerp, ease_in_out
import character as C
import delhi as DL
import delhi_scene as DS

FRAMES = 130


def build():
    DS.setup(samples=4, blur=True)
    rng = random.Random(13)
    DS.gate_set(rng, x_min=-700, x_max=-20)
    frames = list(range(0, FRAMES + 1))
    ring = DS.ring_traffic(rng, a0=math.radians(100), a1=math.radians(260), step=0.09)
    DS.drive_ring(ring, frames, speed=9.0 / 30)
    js = DS.joggers(rng, 14, -260, -40)
    DS.animate_joggers(js, frames)
    hero = C.Person("sky", "brown", False, loc=(-150.0, -4.0, 0.08), heading=math.pi / 2)
    sp = 2.8 / 30
    for f in frames:
        if f % 2 == 0 or f == frames[-1]:
            hero.key(f, C.run(f * 0.44), loc=(-150.0 + sp * f, -4.0, 0.08))
    cam = camera(lens=32, fstop=2.8, dof_obj=5.0)
    key_cam_path(cam, frames,
                 lambda f: (-150.0 + sp * f - lerp(4.5, 3.2, ease_in_out(f / FRAMES)), lerp(-6.8, -6.2, f / FRAMES), 1.3),
                 lambda f: (-150.0 + sp * f + 5.0, -3.6, lerp(1.5, 3.2, ease_in_out(f / FRAMES))),
                 focus_fn=lambda f: 5.0)
    DL.delhi_day(sun_az=135, sun_elev=32)
