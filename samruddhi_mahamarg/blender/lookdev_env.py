"""Environment look-dev: chase frame (S03/S07 type), aerial cloverleaf (S16 type), curvy alignment,
wayside amenities."""
import bpy, os, sys, time, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import master  # noqa: E402
from lib import vehicles  # noqa: E402
from mathutils import Vector  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "renders/lookdev")
os.makedirs(OUT, exist_ok=True)
ENGINE = os.environ.get("ENGINE", "CYCLES")
PCT = int(os.environ.get("PCT", 50))
SAMPLES = int(os.environ.get("SAMPLES", 32))
ONLY = os.environ.get("ONLY", "")

t0 = time.time()
info = master.build()
sc, paths, car = info["scene"], info["paths"], info["car"]
print("build s", round(time.time() - t0, 1))
master.setup_render(sc, ENGINE, SAMPLES, PCT)
nb, sb = paths["NB"], paths["SB"]

# traffic placement
fleet = [o for o in bpy.data.collections["Traffic"].objects]
trucks = [o for o in fleet if o.name.startswith("truck")]
cars = [o for o in fleet if o.name.startswith("car")]
S = nb.sc
vehicles.place_on_path(trucks[0], nb, S - 170, lateral=3.5)
vehicles.place_on_path(trucks[1], nb, S - 95, lateral=3.5)
vehicles.place_on_path(cars[0], nb, S - 140, lateral=-3.5)
vehicles.place_on_path(cars[1], nb, S - 60, lateral=0.0)
vehicles.place_on_path(trucks[2], sb, S - 30, lateral=3.5)
vehicles.place_on_path(cars[2], sb, S + 20, lateral=0)
vehicles.place_on_path(cars[3], sb, S - 120, lateral=-3.5)
eb, wb = paths["EB"], paths["WB"]
vehicles.place_on_path(trucks[3], eb, eb.sc + 40, lateral=3.5)
vehicles.place_on_path(cars[4], wb, wb.sc - 60, lateral=0)
vehicles.place_on_path(cars[5], paths["loop0"], 150, lateral=0)
vehicles.place_on_path(trucks[4], paths["loop1"], 120, lateral=0)
vehicles.place_on_path(cars[6], paths["outer0"], 300, lateral=0)

cam = master.camera(sc)


def shoot(name, loc, target, lens):
    if ONLY and ONLY not in name:
        return
    cam.data.lens = lens
    master.aim(cam, loc, target)
    sc.render.filepath = os.path.join(OUT, f"{name}_{ENGINE.lower()}.png")
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print("wrote", sc.render.filepath, "render s", round(time.time() - t, 1))


# S07-type rear chase towards gantry and overpass
s_car = S - 205
p = vehicles.place_on_path(car, nb, s_car, lateral=0.0)
shoot("env_chase", (p.x, p.y - 9.0, 2.5), (p.x, p.y + 14, 0.9), 28)
# S16-type aerial of the full cloverleaf
shoot("env_aerial", (230, -330, 260), (-25, 15, 0), 22)
# S25-type oblique closer aerial (loop + bridge)
vehicles.place_on_path(car, paths["loop0"], 140, lateral=0.0)
shoot("env_oblique", (40, -60, 70), (-60, 60, 0), 24)
# whole curvy alignment from high up
shoot("env_layout", (900, -2300, 1700), (0, -150, 0), 20)
# wayside amenities on the NB carriageway (fuel station + hotel)
sp = nb.sc - master.PLAZA_S
pc, tc = nb.at(sp)
lc = Vector((-tc.y, tc.x, 0))
tgt = pc + lc * 70
cam_loc = pc - lc * 110 - tc * 150 + Vector((0, 0, 75))
vehicles.place_on_path(trucks[5], nb, sp - 60, lateral=0.0)
shoot("env_plaza", tuple(cam_loc), tuple(tgt), 30)
# chase through the S-curve approaching the interchange
s_car = nb.sc - 1250
p = vehicles.place_on_path(car, nb, s_car, lateral=0.0)
q, tq = nb.at(s_car - 14)
r, _ = nb.at(s_car + 40)
shoot("env_curve", (q.x, q.y, 3.2), (r.x, r.y, 0.5), 26)
