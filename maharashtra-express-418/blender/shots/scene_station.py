"""Keshavwadi Halt set (Scene 2, 3, 5.2): a single-line halt in the Konkan hills.
Track runs along +X; platform on the left (+Y) side; trains travel towards +X.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402
import bpy  # noqa: E402

from lib import core, sky, terrain, track, train, station  # noqa: E402

PATH_PTS = [(-420, -32, 0), (-160, -4, 0), (0, 0, 0), (200, 0, 0), (420, 30, 0)]
PLAT = (-70.0, 60.0)  # platform extent in x


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def s_at_x(path, x):
    lo, hi = 0.0, path.length
    for _ in range(50):
        mid = (lo + hi) / 2
        if path.at(mid)[0][0] < x:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def build(time_of_day="night", cam_xy=(30.0, 4.0), trees=True, grass=True, fog=True, n_coaches=8,
          with_train=False, near_r=150.0, aspect="green", hh=4, mm=12):
    path = track.Path(PATH_PTS)
    S = {x: s_at_x(path, x) for x in (PLAT[0], PLAT[1], -110.0, -40.0, -14.0, 0.0, 6.0, 20.0, 30.0)}
    track.build(path, 0, path.length, stone_range=(S[PLAT[0]] - 40, S[PLAT[1]] + 40), ohe=True, ohe_side=-1, mast_spacing=55)
    coll = core.collection("STATION")
    station.platform(path, S[PLAT[0]], S[PLAT[1]], side=1, coll=coll)
    D = {}

    def h(X, Y):
        base = terrain.fbm(X - 300, Y + 200, 0.02, 5, seed=8) * 1.4 - 0.7
        north = smoothstep(55, 240, Y) * (30 + 80 * terrain.fbm(X * 0.8, Y, 0.006, 6, seed=22, ridged=True))
        south = smoothstep(-70, -260, Y) * (35 + 70 * terrain.fbm(X, Y * 0.8, 0.006, 6, seed=24, ridged=True))
        return base + north + south

    def height_fn(Xg, Yg):
        Z = h(Xg, Yg)
        d, zt, s_near = terrain.dist_to_path(Xg, Yg, path)
        # station yard behind the platform stays level with it
        yard = (1 - smoothstep(PLAT[1], PLAT[1] + 25, Xg)) * (1 - smoothstep(-PLAT[0], -PLAT[0] + 25, -Xg)) * (1 - smoothstep(12, 30, Yg)) * smoothstep(1.8, 3.0, Yg)
        Z = Z * (1 - yard) + (station.PLAT_H - 0.25) * yard
        Z = terrain.carve(Z, d, zt, width=3.3, blend=9.0, depth=0.55, mask=(yard < 0.5))
        D["d"], D["yard"] = d, yard
        return Z

    cx, cy = cam_xy

    def camd(Xg, Yg):
        return np.hypot(Xg - cx, Yg - cy)

    def clear(Xg, Yg):
        return smoothstep(9, 16, D["d"]) * (1 - smoothstep(0.05, 0.3, D["yard"]))

    def w_trees(Xg, Yg, Zg):
        n = terrain.fbm(Xg, Yg, 0.025, 4, seed=13)
        return clear(Xg, Yg) * smoothstep(0.12, 0.32, n) * (camd(Xg, Yg) < near_r) * smoothstep(10, 22, camd(Xg, Yg))

    def w_trees_far(Xg, Yg, Zg):
        n = terrain.fbm(Xg, Yg, 0.025, 4, seed=13)
        return clear(Xg, Yg) * smoothstep(0.1, 0.3, n) * (camd(Xg, Yg) >= near_r)

    def w_palms(Xg, Yg, Zg):
        n = terrain.fbm(Xg + 50, Yg, 0.04, 3, seed=19)
        return clear(Xg, Yg) * smoothstep(0.35, 0.55, n) * (camd(Xg, Yg) < 220) * smoothstep(8, 18, camd(Xg, Yg))

    def w_grass(Xg, Yg, Zg):
        n = terrain.fbm(Xg - 31, Yg, 0.15, 3, seed=33)
        return smoothstep(3.4, 4.6, D["d"]) * smoothstep(60, 20, camd(Xg, Yg)) * smoothstep(0.2, 0.6, n) * (1 - D["yard"] * 0.7)

    def w_bush(Xg, Yg, Zg):
        n = terrain.fbm(Xg + 77, Yg, 0.07, 3, seed=29)
        return clear(Xg, Yg) * smoothstep(0.4, 0.6, n) * (camd(Xg, Yg) < 220) * smoothstep(4, 8, camd(Xg, Yg))

    ground, _ = terrain.heightfield("terrain", (700, 560), (351, 281), height_fn, center=(0, 20), mat=terrain.ground_mat(),
                                    weights={"trees": w_trees, "trees_far": w_trees_far, "palms": w_palms, "grass": w_grass, "bush": w_bush})
    terrain.far_ridges(center=(0, 20), inner=900, height=280)
    if trees:
        terrain.scatter_weighted(ground, terrain.tree_collection(), 0.022, "trees", (0.7, 1.25), 3, "trees_gn")
        terrain.scatter_weighted(ground, terrain.tree_collection(n=4, seed=40, name="SHRUBS", shrub=True), 0.06, "bush", (0.7, 1.5), 12, "bush_gn")
        terrain.scatter_weighted(ground, terrain.tree_collection(n=4, seed=60, name="TREES_FAR", cards="far"), 0.025, "trees_far", (0.7, 1.3), 9, "trees_far_gn")
        terrain.scatter_weighted(ground, terrain.palm_collection(n=6), 0.01, "palms", (0.8, 1.15), 17, "palms_gn")
    if grass:
        terrain.scatter_weighted(ground, terrain.grass_collection(), 2.2, "grass", (0.45, 0.9), 5, "grass_gn")

    # ---- station furniture
    out = {"path": path, "S": S, "ground": ground}
    loc, yaw = station.frame_at(path, S[0.0], 2.9)
    cab, dims = station.sm_cabin(coll, loc, yaw)
    out["cabin"] = (loc, yaw)
    # clock on the cabin front wall, between door and window
    off = np.array([-0.25, -dims["D"] / 2 - 0.08, 2.35])
    c, s_ = math.cos(yaw), math.sin(yaw)
    cl = loc + np.array([off[0] * c - off[1] * s_, off[0] * s_ + off[1] * c, off[2]])
    _, hands = station.clock(coll, cl, yaw, hh, mm, 0)
    out["clock"], out["hands"] = cl, hands
    loc, yaw = station.frame_at(path, S[-14.0], 2.5)
    station.shelter(coll, loc, yaw)
    for k, dx in enumerate((-2.5, 1.5)):
        bl, by = station.frame_at(path, S[-14.0] + dx, 3.0)
        station.bench(coll, bl, by, name=f"bench{k}")
    for x in (20.0, -40.0):
        bl, by = station.frame_at(path, S[x], 3.6)
        station.station_board(coll, bl, by)
    out["board"] = station.frame_at(path, S[20.0], 3.6)[0]
    for i, x in enumerate(np.arange(PLAT[0] + 12, PLAT[1], 20.0)):
        ll, ly = station.frame_at(path, s_at_x(path, x), 4.9)
        station.sodium_lamp(coll, ll, ly, name=f"sodium{i}")
    ml, my = station.frame_at(path, S[6.0], 3.3)
    station.memorial(coll, ml, my)
    out["memorial"] = ml
    p, t, l = path.at(S[-110.0])
    sl = p + l * 3.3
    _, lights = station.signal(coll, (sl[0], sl[1], (core.ground_z(sl[0], sl[1]) or 0) - 0.1), math.atan2(t[1], t[0]) - math.pi / 2, aspect)
    out["signal"] = sl

    if time_of_day == "night":
        sky.night(moon_energy=0.6, sky=0.05, moon_az=-130, moon_elev=28)
        if fog:
            sky.fog_volume(density=0.03, color=(0.62, 0.72, 0.92), size=(700, 560, 30), loc=(0, 20, 2), falloff_height=0.25, anisotropy=0.6)
    elif time_of_day == "morning":
        sky.gold(elev=14, azimuth=100, sun_energy=2.6)
        if fog:
            sky.fog_volume(density=0.006, color=(1.0, 0.92, 0.82), size=(700, 560, 30), loc=(0, 20, 2), falloff_height=-0.4, anisotropy=0.7)
        for ob in bpy.data.objects:
            if ob.type == "LIGHT" and ob.name.startswith("sodium"):
                ob.data.energy = 0.0
    out["train"] = train.Train(n_coaches=n_coaches) if with_train else None
    return out
