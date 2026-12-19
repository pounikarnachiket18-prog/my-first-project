"""Cab interior shots.
  5.3  flashback: cab POV, grey dawn fog, rain on glass, boulder on the track ahead
  5.4  Madhav's hand on the brake handle (close)
  5.6  empty driver's seat, cap on the console, fog
  6.2  Nilesh's hand on the horn lever (close)
usage: python3 shot_cab.py -- <shot> <out.png> [w h samples]"""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lib import core, sky, track, terrain, cab, people  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shot = args[0] if args else "5.3"
out = args[1] if len(args) > 1 else "/tmp/cab.png"
res = (int(args[2]), int(args[3])) if len(args) > 3 else (540, 960)
samples = int(args[4]) if len(args) > 4 else 32
core.reset(res=res, samples=samples)
t0 = time.time()

# ---- outside world: a straight-ish ghat line in dense dawn fog with a fallen boulder
path = track.Path([(-300, 0, 0), (0, 0, 0), (120, 4, 0), (300, 30, 0)])
S_CAB = 200.0
track.build(path, 0, path.length, stone_range=(S_CAB - 80, S_CAB + 160), ohe=True, ohe_side=-1, mast_spacing=55)


def hfn(X, Y):
    d, zt, s_near = terrain.dist_to_path(X, Y, path)
    hill = terrain.fbm(X, Y, 0.01, 5, seed=3) * 18 + np.clip(Y - 8, 0, None) * 0.6   # slope rising on the left
    Z = np.where(Y > 0, hill, hill * 0.2 - np.clip(-Y - 8, 0, None) * 0.4)
    return terrain.carve(Z, d, zt, width=3.3, blend=7.0, depth=0.5)


ground, _ = terrain.heightfield("terrain", (600, 300), (301, 151), hfn, center=(150, 0), mat=terrain.ground_mat(),
                                weights={"trees": lambda X, Y, Z: (terrain.dist_to_path(X, Y, path)[0] > 9) * 1.0})
terrain.scatter_weighted(ground, terrain.tree_collection(), 0.02, "trees", (0.7, 1.25), 3, "trees_gn")
C = cab.build_cab(rain=shot in ("5.3", "5.4", "5.6"), lit=True)
cab.place(C["root"], path, S_CAB)
R = C["root"]
if shot in ("5.3", "5.4", "5.6"):
    # boulder on the line ahead
    bp, bt, bl = path.at(S_CAB + 30.0)
    rock = core.prim("ico", "boulder", loc=(bp[0], bp[1] + 0.3, bp[2] + 0.9), scale=(1.9, 1.5, 1.3), mat=core.simple("basalt_rock", (0.075, 0.07, 0.065), 0.85), subdivisions=3)
    d = rock.modifiers.new("disp", "DISPLACE")
    tex = __import__("bpy").data.textures.new("rock_tex", "CLOUDS")
    tex.noise_scale = 0.6
    d.texture, d.strength = tex, 0.5
    for k in range(6):
        sp = path.at(S_CAB + 28.0 + k * 0.9)[0]
        core.prim("ico", f"rubble{k}", loc=(sp[0] + (k % 3 - 1) * 0.6, sp[1] + (k % 2) * 1.2 - 0.4, sp[2] + 0.25),
                  scale=(0.3 + 0.1 * k % 3, 0.25, 0.2), mat=rock.data.materials[0], subdivisions=2)
    sky.monsoon()
    sky.fog_volume(density=0.04, color=(0.78, 0.8, 0.83), size=(600, 300, 40), loc=(150, 0, 5), falloff_height=0.15)
import bpy  # noqa: E402
if shot == "5.3":
    e = R.matrix_world @ C["eye"]
    tgt = R.matrix_world @ Vector((40.0, 0.0, 0.2))
    core.camera(loc=tuple(e), target=tuple(tgt), lens=22, fstop=8.0)
print("BUILD_S", round(time.time() - t0, 1))
t0 = time.time()
core.render(out)
print("RENDER_S", round(time.time() - t0, 1))
