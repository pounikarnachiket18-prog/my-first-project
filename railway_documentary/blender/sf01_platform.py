"""Style frame 01: low-angle establishing shot of the platform (Scene 1)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import lib
from lib import M

out = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/sf01.png"
samples = int(sys.argv[sys.argv.index("--") + 2]) if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 2 else 64

lib.clear_scene()
lib.build_materials()
L = 220
lib.track(L, y=0, x0=-120)
lib.track(L, y=-5.2, x0=-120)
lib.platform(L, y_edge=1.75, x0=-120)
lib.canopy(70, y_edge=1.75, x0=-130)
lib.catenary(L, y=0, x0=-120, side=-1)
ground = lib.box("Ground", (2000, 2000, 0.1), (0, 0, -0.42), M.ground)
train, wheels = lib.train(7, x0=-150, y=0)
for i, (tx, ty, sc) in enumerate([(-60, -22, 1.4), (-30, -28, 1.1), (5, -35, 1.6), (40, -26, 1.2), (-95, -30, 1.5), (70, -40, 1.8)]):
    lib.tree("Tree%d" % i, (tx, ty, -0.4), sc, seed=i)
rnd = random.Random(4)
shirts = [(0.55, 0.08, 0.06), (0.05, 0.25, 0.45), (0.7, 0.5, 0.1), (0.85, 0.85, 0.82), (0.1, 0.35, 0.2), (0.45, 0.15, 0.35), (0.75, 0.4, 0.15)]
for i in range(26):
    x = rnd.uniform(-38, 6)
    y = rnd.uniform(3.0, 9.5)
    if -12 < x < 8 and y > 5.0:
        x = rnd.uniform(-38, -14)  # keep the station board clear
    lib.person("P%d" % i, (x, y, 0.75), shirt=rnd.choice(shirts), skin=rnd.randrange(4),
               heading=math.radians(rnd.choice([0, 180]) + rnd.uniform(-25, 25)), stride=rnd.uniform(-1, 1),
               h=rnd.uniform(1.58, 1.8))
lib.station_board((-7.0, 7.6, 3.4), facing_deg=74)
lib.golden_hour_world(sun_elev=5.0, sun_rot=25, strength=0.45, haze=0.0012)
lib.camera((12.5, 4.6, 1.3), (-25, -0.4, 2.6), lens=24, dof_dist=16, fstop=4.0)
lib.render_settings(samples=samples, path=out)
bpy.ops.render.render(write_still=True)
