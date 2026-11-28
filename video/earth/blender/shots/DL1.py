"""DL1 — "Ek normal subah... New Delhi." (5.0-9.4 s)
Drone push down Kartavya Path toward India Gate on a clear morning: traffic on the flanking roads, joggers on the walkway."""
import random
from common import camera, key_cam_path, lerp, ease_in_out
import delhi as DL
import delhi_scene as DS

FRAMES = 136


def build():
    DS.setup(samples=4, blur=False)
    rng = random.Random(11)
    DS.gate_set(rng, x_min=-1100, x_max=-20)
    frames = list(range(0, FRAMES + 1))
    cars = DS.road_traffic(rng, -100, -1000, -60, heading=3.1416) + DS.road_traffic(rng, 100, -1000, -60, heading=0.0)
    DS.drive_x(cars, frames)
    js = DS.joggers(rng, 16, -520, -60)
    DS.animate_joggers(js, frames)
    cam = camera(lens=24, fstop=8, dof_obj=None)
    key_cam_path(cam, frames,
                 lambda f: (lerp(-640, -300, ease_in_out(f / FRAMES)), lerp(-30, -10, f / FRAMES), lerp(110, 46, ease_in_out(f / FRAMES))),
                 lambda f: (lerp(-40, 0, f / FRAMES), 0, lerp(10, 20, f / FRAMES)))
    DL.delhi_day(sun_az=120, sun_elev=28)
