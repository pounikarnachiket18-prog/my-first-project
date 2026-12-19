"""Konkan village set: the Jadhav house near milestone 418, beside the single line.
Used by shots 1.4, 3.4, 4.3, 4.4, 5.x (exterior), 6.1 (from cab), 9.3 and the sunrise finale.

World layout: track runs along +X near y=0; the house stands at HOUSE (front facing the
track, i.e. -Y); a red-earth path leads from the courtyard gate down to milestone 418.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402
import bpy  # noqa: E402

from lib import core, sky, terrain, track, train, konkan  # noqa: E402

HOUSE = (14.0, 34.0)
MILESTONE_S = 410.0  # arc length of the 418 stone along the path (x ≈ 10)
GATE = (HOUSE[0], HOUSE[1] - 11.0)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def milestone_xy(offset=3.7):
    p, t, l = make_path().at(MILESTONE_S)
    q = p + l * offset
    return float(q[0]), float(q[1])


def make_path():
    return track.Path([(-400, -6, 0), (-150, -1, 0), (0, 0, 0), (150, 0, 0), (400, -18, 0)])


def build(time_of_day="night", n_coaches=10, cam_xy=(8.0, 14.0), trees=True, grass=True, fog=True,
          diya_lit=True, door_open=0.3, lit_windows=0.0, near_r=150.0, stone_range=None, with_train=True):
    path = make_path()
    # s for x≈10 on the near-straight section
    ms_pos, ms_tan, ms_left = path.at(MILESTONE_S)
    track.build(path, 0, path.length, stone_range=stone_range or (MILESTONE_S - 60, MILESTONE_S + 60),
                ohe=True, ohe_side=-1, mast_spacing=55)
    hx, hy = HOUSE
    D = {}

    def h(X, Y):
        base = terrain.fbm(X + 300, Y - 200, 0.02, 5, seed=6) * 1.2 - 0.6
        north = smoothstep(70, 260, Y) * (25 + 70 * terrain.fbm(X * 0.8, Y, 0.006, 6, seed=12, ridged=True))
        south = smoothstep(-90, -280, Y) * (30 + 60 * terrain.fbm(X, Y * 0.8, 0.006, 6, seed=14, ridged=True))
        # low laterite plateau step behind the village
        step = smoothstep(55, 75, Y) * 3.0
        return base + north + south + step

    def height_fn(Xg, Yg):
        Z = h(Xg, Yg)
        dh = np.hypot((Xg - hx) / 1.25, Yg - (hy + 1))
        Z = Z * smoothstep(16, 40, dh) + 0.35 * (1 - smoothstep(16, 40, dh))
        d, zt, s_near = terrain.dist_to_path(Xg, Yg, path)
        Z = terrain.carve(Z, d, zt, width=3.3, blend=9.0, depth=0.55)
        D["d"], D["dh"] = d, dh
        return Z

    cx, cy = cam_xy

    def camd(Xg, Yg):
        return np.hypot(Xg - cx, Yg - cy)

    def keep_clear(Xg, Yg):
        # no big trees on the track, in the compound, on the path or in front of the camera
        d, dh = D["d"], D["dh"]
        path_d = np.abs(Xg - (hx - 2.0)) + np.clip(np.abs(Yg - 12) - 11, 0, None)
        field = 1 - (1 - smoothstep(22, 32, np.abs(Xg - hx))) * (1 - smoothstep(hy - 12, hy - 6, Yg)) * (Yg > 0)
        return smoothstep(9, 16, d) * smoothstep(16, 22, dh) * smoothstep(3, 6, path_d) * field

    def sightline(Xg, Yg):
        # keep the view from the camera to the house open
        ax_, ay_ = hx - cx, hy - cy
        L2 = ax_ * ax_ + ay_ * ay_
        t = np.clip(((Xg - cx) * ax_ + (Yg - cy) * ay_) / L2, 0, 1)
        dd = np.hypot(Xg - (cx + t * ax_), Yg - (cy + t * ay_))
        return smoothstep(5, 11, dd)

    def w_trees(Xg, Yg, Zg):
        n = terrain.fbm(Xg, Yg, 0.025, 4, seed=13)
        return keep_clear(Xg, Yg) * sightline(Xg, Yg) * smoothstep(0.15, 0.35, n) * (camd(Xg, Yg) < near_r) * smoothstep(12, 25, camd(Xg, Yg))

    def w_trees_far(Xg, Yg, Zg):
        n = terrain.fbm(Xg, Yg, 0.025, 4, seed=13)
        return keep_clear(Xg, Yg) * smoothstep(0.1, 0.3, n) * (camd(Xg, Yg) >= near_r)

    def w_palms(Xg, Yg, Zg):
        # coconut grove around the village, thinning away from it
        n = terrain.fbm(Xg + 50, Yg, 0.04, 3, seed=19)
        village = 1 - smoothstep(60, 140, np.hypot(Xg - hx, Yg - hy))
        return keep_clear(Xg, Yg) * village * smoothstep(0.25, 0.5, n) * smoothstep(8, 18, camd(Xg, Yg)) * (0.35 + 0.65 * sightline(Xg, Yg))

    def w_grass(Xg, Yg, Zg):
        d, dh = D["d"], D["dh"]
        n = terrain.fbm(Xg - 31, Yg, 0.15, 3, seed=33)
        return smoothstep(3.4, 4.6, d) * smoothstep(60, 20, camd(Xg, Yg)) * smoothstep(13, 17, dh) * smoothstep(0.2, 0.6, n)

    def w_bush(Xg, Yg, Zg):
        d, dh = D["d"], D["dh"]
        n = terrain.fbm(Xg + 77, Yg, 0.07, 3, seed=29)
        return keep_clear(Xg, Yg) * sightline(Xg, Yg) * smoothstep(0.4, 0.6, n) * (camd(Xg, Yg) < 220) * smoothstep(4, 8, camd(Xg, Yg))

    ground, (GX, GY, GZ) = terrain.heightfield(
        "terrain", (700, 620), (351, 311), height_fn, center=(20, 20), mat=terrain.ground_mat(),
        weights={"trees": w_trees, "trees_far": w_trees_far, "palms": w_palms, "grass": w_grass, "bush": w_bush})
    terrain.far_ridges(center=(20, 20), inner=900, height=260)
    if trees:
        terrain.scatter_weighted(ground, terrain.tree_collection(), 0.02, "trees", (0.7, 1.25), 3, "trees_gn")
        terrain.scatter_weighted(ground, terrain.tree_collection(n=4, seed=40, name="SHRUBS", shrub=True), 0.06, "bush", (0.7, 1.5), 12, "bush_gn")
        terrain.scatter_weighted(ground, terrain.tree_collection(n=4, seed=60, name="TREES_FAR", cards="far"), 0.025, "trees_far", (0.7, 1.3), 9, "trees_far_gn")
        terrain.scatter_weighted(ground, terrain.palm_collection(n=6), 0.03, "palms", (0.8, 1.15), 17, "palms_gn")
    if grass:
        terrain.scatter_weighted(ground, terrain.grass_collection(), 2.2, "grass", (0.45, 0.9), 5, "grass_gn")

    # --- village props
    gz = core.ground_z(hx, hy - 1) or 0.35
    coll = core.collection("village")
    house = konkan.build_house(loc=(hx, hy, gz - 0.02), diya_lit=diya_lit, door_open=door_open)
    yard = core.prim("plane", "courtyard", loc=(hx, hy - 6.5, gz + 0.012), scale=(9.0, 4.6, 1), mat=konkan.earth_floor_mat(), coll=coll)
    core.apply_transform(yard)
    konkan.leaf_litter(yard, density=2.2)
    konkan.brass_pot(coll, (hx - 1.3, hy - 0.55, gz + house["plinth"]))
    konkan.tulsi_vrindavan(coll, (hx + 0.0, hy - 6.6, gz))
    konkan.compound_wall(coll, [(hx - 10, hy - 11), (hx - 1.4, hy - 11)])
    konkan.compound_wall(coll, [(hx + 1.4, hy - 11), (hx + 10, hy - 11), (hx + 10, hy + 9)])
    konkan.compound_wall(coll, [(hx - 10, hy - 11), (hx - 10, hy + 9)])
    for o in [ob for ob in coll.objects if ob.name.startswith("cwall")]:
        o.location.z += gz
    # two named coconut palms flanking the house
    pc = terrain.palm_collection(n=6)
    for i, (dx, dy) in enumerate(((-7.6, -5.0), (7.8, -3.2))):
        p = pc.objects[i + 2].copy()
        core.link(p, coll)
        p.location = (hx + dx, hy + dy, gz - 0.05)
        p.rotation_euler = (0, 0, i * 2.1 + 0.4)
    # red-earth footpath from the gate down to the line, ending at milestone 418
    path_ribbon(coll, [(hx, hy - 11.2), (hx - 0.6, hy - 17), (hx - 2.0, hy - 24), (ms_pos[0] + 1.2, ms_pos[1] + 5.2)], 1.3)
    ms_loc = ms_pos + ms_left * 3.7
    ms = konkan.milestone(coll, (ms_loc[0], ms_loc[1], (core.ground_z(ms_loc[0], ms_loc[1]) or 0) - 0.12),
                          yaw=math.atan2(ms_tan[1], ms_tan[0]) + math.pi)
    _ = ms

    setup_light(time_of_day, fog)
    tr = train.Train(n_coaches=n_coaches, lit_windows=lit_windows) if with_train else None
    return {"path": path, "train": tr, "ground": ground, "house": house, "milestone": ms_loc, "gz": gz}


def path_ribbon(coll, pts, width):
    """Thin earth strip draped on the terrain (subdivided polyline)."""
    pts = np.array(pts, float)
    seg = []
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(2, int(np.linalg.norm(b - a) / 0.5))
        for t in np.linspace(0, 1, n, endpoint=False):
            seg.append(a + (b - a) * t)
    seg.append(pts[-1])
    seg = np.array(seg)
    V, F = [], []
    for i, p in enumerate(seg):
        d = seg[min(i + 1, len(seg) - 1)] - seg[max(i - 1, 0)]
        d /= np.linalg.norm(d) + 1e-9
        nrm = np.array([-d[1], d[0]])
        w = width * (0.85 + 0.3 * terrain.fbm(np.array([p[0]]), np.array([p[1]]), 0.3, 2, seed=3)[0])
        for k in (-1, -0.5, 0, 0.5, 1):
            q = p + nrm * w / 2 * k
            z = core.ground_z(q[0], q[1]) or 0.0
            V.append((q[0], q[1], z + 0.02 - 0.015 * (1 - abs(k))))
    F = core.mesh_grid_faces(len(seg), 5)
    return core.mesh_object("footpath", V, F, konkan.earth_floor_mat("footpath_earth"), coll, smooth=True)


def setup_light(time_of_day, fog):
    if time_of_day == "night":
        sky.night(moon_energy=0.8, sky=0.06, moon_az=-125, moon_elev=24)
        if fog:
            sky.fog_volume(density=0.035, color=(0.62, 0.72, 0.92), size=(700, 620, 30), loc=(20, 20, 2), falloff_height=0.25, anisotropy=0.6)
    elif time_of_day == "blue":
        sky.blue_hour()
        if fog:
            sky.fog_volume(density=0.025, color=(0.8, 0.84, 0.92), size=(700, 620, 30), loc=(20, 20, 2), falloff_height=0.2)
    elif time_of_day == "gold":
        sky.gold(elev=8, azimuth=110)
        if fog:
            sky.fog_volume(density=0.006, color=(1.0, 0.88, 0.75), size=(700, 620, 30), loc=(20, 20, 2), falloff_height=-0.4, anisotropy=0.8)
    elif time_of_day == "monsoon":
        sky.monsoon()
        if fog:
            sky.fog_volume(density=0.04, color=(0.85, 0.87, 0.9), size=(700, 620, 50), loc=(20, 20, 10))
