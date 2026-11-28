"""DL4 — "Kartavya Path par gaadiyan khilaunon ki tarah udengi..." (27.6-31.0 s)
The stop, at India Gate: cars, autos, a bus and people on the hexagon keep their 1,470 km/h and are flung east (slow motion);
the avenue trees bend and strip. India Gate itself stands."""
import math, random
from common import camera, key_cam_path, lerp, ease_in_out
import character as C
import mumbai as MU
import delhi as DL
import delhi_scene as DS

FRAMES = 106


def sim(f):
    return 0.03 + f / 30 * 0.07


def build():
    DS.setup(samples=4, blur=True)
    MU.V_EAST = DS.V_DELHI
    rng = random.Random(14)
    kp = DS.gate_set(rng, x_min=-700, x_max=-20)
    frames = list(range(0, FRAMES + 1))
    ring = DS.ring_traffic(rng, a0=math.radians(196), a1=math.radians(250), step=0.045)
    for v in ring:
        MU.fling(v, frames, sim, rng, ramp=0.1, lift=(0.5, 7), spin=(0.5, 4))
    people = DS.joggers(rng, 10, -110, -50, y_band=(-60, -25))
    for p in people:
        MU.fling_person(p, frames, sim, rng)
    import bpy
    keep = []
    for trunk, crowns in kp["ring_trees"] + kp["trees"]:   # trees beside the camera would bend straight into the lens
        if math.hypot(trunk.location.x + 95, trunk.location.y + 82) < 45:
            for o in crowns + [trunk]:
                bpy.data.objects.remove(o, do_unlink=True)
        else:
            keep.append((trunk, crowns))
    for trunk, crowns in [t for t in keep if t[0].location.x > -420]:
        MU.bend_tree(trunk, crowns, frames, sim, rng, max_angle=rng.uniform(0.6, 1.0))
    cam = camera(lens=30, fstop=5.6, dof_obj=60)
    key_cam_path(cam, frames,
                 lambda f: (lerp(-98, -92, f / FRAMES), lerp(-84, -80, f / FRAMES), lerp(2.0, 3.2, ease_in_out(f / FRAMES))),
                 lambda f: (0, 0, lerp(14, 20, f / FRAMES)), roll_fn=lambda f: math.radians(-4))
    DL.delhi_day(sun_az=135, sun_elev=32, haze=0.0012)
    DS.dust_cards(cam, frames, ((-300, 40), (-160, 60), (0, 30)), 46, (10, 40), (3.5, 0, 0.05), rng, color=(0.7, 0.56, 0.42), alpha=0.6, key="gale", strength=1.2)
