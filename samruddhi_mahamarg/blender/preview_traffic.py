"""Moving-traffic preview: aerial over the interchange + low roadside camera (pack vehicles + goods trucks).

    PCT=40 SAMPLES=12 /root/bpyenv/bin/python blender/preview_traffic.py
"""
import bpy, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import master  # noqa: E402
from lib import rig, roads as R  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), os.environ.get("OUTDIR", "renders/preview_traffic"))
NMAX = int(os.environ.get("NMAX", 0))     # >0: only this many frames per shot (tests)
os.makedirs(OUT, exist_ok=True)
PCT = int(os.environ.get("PCT", 40))
SAMPLES = int(os.environ.get("SAMPLES", 12))

info = master.build(with_traffic=False)
sc, P = info["scene"], info["paths"]
master.setup_render(sc, "CYCLES", SAMPLES, PCT)
trucks, cars = rig.make_fleet(sc, n_trucks=16, n_cars=34)


def core(p, half=520):
    return R.slice_path(p, p.sc - half, p.sc + half)


lanes = []
for key in ("NB", "SB", "EB", "WB"):
    c = core(P[key])
    lanes += [(c, 3.5, 21.0, 4), (c, 0.0, 26.0, 3), (c, -3.5, 31.0, 2)]
for key in ("loop0", "loop2", "outer0", "outer2"):
    lanes.append((P[key], 0.0, 14.0, 1))
movers = rig.populate(lanes, trucks, cars, seed=4)
print("movers", len(movers))

cam = master.camera(sc)
shots = [
    ("aerial", 90, (230, -330, 260), (-25, 15, 0), 22),
    ("roadside", 60, (-18.6, -60.0, 1.5), (-7.0, -140.0, 1.4), 28),
]
f_global = 0
for name, n, loc, tgt, lens in shots:
    cam.data.lens = lens
    master.aim(cam, loc, tgt)
    for f in range(n):
        if NMAX and f >= NMAX:
            f_global += 1
            continue
        t = f_global / 30.0
        for m in movers:
            m.update(t)
        path = os.path.join(OUT, f"f{f_global:04d}.png")
        if not os.path.exists(path):
            sc.render.filepath = path
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(name, f_global, round(time.time() - t0, 1), flush=True)
        f_global += 1
