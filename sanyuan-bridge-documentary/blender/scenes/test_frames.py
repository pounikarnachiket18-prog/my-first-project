"""Phase 2 look-development: one DAY frame (S02 @ 5.0 s) and one NIGHT frame (S07 @ 30.0 s).

Usage: python blender/scenes/test_frames.py [day|night|both] [scale]
"""
import os
import sys
import math
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from sanyuan import assemble, lighting, machinery, geo, city  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "public", "renders", "tests")
os.makedirs(OUT, exist_ok=True)
which = sys.argv[1] if len(sys.argv) > 1 else "both"
scale = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0

S = assemble.build()
scene = S["scene"]
M = S["M"]
scene.render.resolution_percentage = int(100 * scale)
cam = lighting.camera("Cam", lens=30)


def render(name):
    scene.render.filepath = os.path.join(OUT, name + ".png")
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name} in {time.time() - t:.1f}s", flush=True)


def day_s02():
    """S02 @ 5.0 s: oblique aerial over the west park toward the bridge, skyline behind."""
    lighting.apply_state(scene, "DAY")
    for tr in S["traffic"].values():
        tr.pose(5.0)
    lighting.look(cam, (-100.0, -62.0, 34.0), (0.0, 6.0, 7.0))
    cam.data.lens = 27
    cam.data.dof.use_dof = False
    render("test_day_S02_t05")


def night_s07():
    """S07 @ 30.0 s: low view beside the bridge, carriers crabbing in under the closed deck."""
    lighting.apply_state(scene, "NIGHT")
    c = geo.collection("Construction")
    # road closed: no cars on the bridge or on the cross road near the work zone
    def closed(loc):
        return (abs(loc.x) < 20 and abs(loc.y) < 140) or (abs(loc.y) < 15 and abs(loc.x) < 160)
    for tr in S["traffic"].values():
        tr.pose(30.0, cull=closed)
    # two carriers, long axis along the deck (Y), crabbing west along the cross road
    for k, (y, x) in enumerate(((0.0, 7.0), (0.0, 13.5))):
        car = machinery.carrier(f"Carrier{k}", M, c)
        car.location = (x + 10 * k, y, 0.0)
        car.rotation_euler = (0, 0, math.pi / 2)
        machinery.spin_wheels(car, 40.0 - x, steer=math.pi / 2)
    # floodlight masts + workers + barrier lights
    # light towers on the cross road, beaming in under the deck (below deck soffit z~6)
    for i, (x, y, h) in enumerate(((-21, -15, 3.2), (-21, 15, 3.2), (38, -16, 3.2), (38, 16, 3.2))):
        m = machinery.flood_mast(f"Mast{i}", M, c, h=h)
        m.location = (x, y, 0.15)
        lighting.floodlight(f"Flood{i}", (x, y, h + 0.3), (12.0, 0.0, 2.0), energy=9000.0, spot=55)
    # work lights mounted on the carriers' cabs, and the deck-top beacons
    lighting.floodlight("FloodTop", (-10, -40, 22), (0, 0, 8), energy=40000.0, spot=50, shadow=False)
    for i in range(10):
        w = machinery.worker(f"Worker{i}", M, c)
        w.location = (-24 + (i % 5) * 3.1, -12 + (i // 5) * 24 + (i % 3), 0.15)
        w.rotation_euler.z = i * 1.3
    lighting.street_lights_near((-40, 0, 0), radius=220, max_n=30)
    # warm light under the deck from the work zone
    lighting.practical("UnderDeck", "AREA", (10, 0, 5.2), 2500.0, (1.0, 0.7, 0.4), "night", 16.0)
    lighting.practical("WorkZoneFill", "AREA", (0, 0, 40), 4500.0, (1.0, 0.78, 0.55), "night", 70.0)
    lighting.look(cam, (-44.0, -9.0, 8.0), (6.0, 6.0, 3.6))
    cam.data.lens = 26
    lighting.apply_state(scene, "NIGHT")   # re-apply so the new practicals pick up their energies
    render("test_night_S07_t30")


if which in ("day", "both"):
    day_s02()
if which in ("night", "both"):
    night_s07()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"test_scene_{which}.blend"))
