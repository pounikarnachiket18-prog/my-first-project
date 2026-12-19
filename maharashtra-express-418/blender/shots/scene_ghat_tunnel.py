"""Shared ghat-section set: track curving out of a laterite tunnel into a Sahyadri valley.
Used by shots 1.3, 1.5, 2.5, 4.5, 6.x and 9.x (different time of day / camera).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402
import bpy  # noqa: E402

from lib import core, sky, terrain, track, train  # noqa: E402

PORTAL_S = 150.0
PATH_PTS = [(-150, 0, 0), (0, 0, 0), (60, 3, 0), (140, 18, -0.4), (230, 55, -1.0), (320, 110, -1.5)]


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def tunnel_cap(path, cap_z, mat):
    """Hill surface over the tunnel slot, from just behind the portal wall to the far end."""
    ss = np.arange(PORTAL_S - 1.2, PORTAL_S - 124, -2.0)
    ls = np.linspace(-7.5, 7.5, 9)
    V = []
    for s_ in ss:
        p, t, l = path.at(s_)
        for o in ls:
            q = p + l * o
            z = float(cap_z(np.array([q[0]]), np.array([q[1]]), s_)[0]) - (0.5 if abs(o) > 7 else 0.0)
            V.append((q[0], q[1], z))
    F = core.mesh_grid_faces(len(ss), len(ls))
    return core.mesh_object("tunnel_cap", V, F, mat, None, smooth=True)


def build(time_of_day="night", n_coaches=10, cam_s=205.0, trees=True, grass=True, stone_range=None, fog=True, lit_windows=0.0, near_r=160.0, clear=None):
    path = track.Path(PATH_PTS)
    trk = track.build(path, 0, path.length, stone_range=stone_range or (cam_s - 70, cam_s + 15), ohe=True, ohe_side=-1, mast_spacing=50)
    portal = terrain.tunnel_portal(path, PORTAL_S)

    def h(X, Y):
        base = terrain.fbm(X + 500, Y + 500, 0.01, 6, seed=2) * 6 - 3
        hill = smoothstep(2, -6, X) * (14 + 26 * terrain.fbm(X, Y, 0.012, 5, seed=4)) + smoothstep(-6, -160, X) * 55
        walls = smoothstep(25, 160, np.abs(Y - X * 0.18)) * (55 + 90 * terrain.fbm(X * 0.7, Y, 0.004, 6, seed=9, ridged=True))
        return base + hill + walls

    X = None
    GRID = [None, None]

    def height_fn(Xg, Yg):
        nonlocal X
        Z = h(Xg, Yg)
        d, zt, s_near = terrain.dist_to_path(Xg, Yg, path)
        front = s_near > PORTAL_S + 0.5
        # rock cutting leading into the tunnel: sides stay high for ~70 m in front of the portal
        cut = np.clip(1 - (s_near - PORTAL_S) / 75.0, 0, 1) * front
        Z = Z + cut * (9 + 6 * terrain.fbm(Xg, Yg, 0.05, 4, seed=21)) * smoothstep(5, 12, d)
        Z = terrain.carve(Z, d, zt, width=3.4, blend=np.where(cut > 0, 3.0 + (1 - cut) * 12, 16.0), depth=0.5, mask=front)
        # retaining face behind the portal wall
        behind = s_near <= PORTAL_S - 1.6
        hill_min = np.minimum(12.5 + 0.45 * (PORTAL_S - s_near), 45.0) * smoothstep(40, 10, d)
        Z = np.where(behind, np.maximum(Z, hill_min), Z)
        # shoulders either side of the portal wall stay above the coping
        shoulder = (s_near > PORTAL_S - 1.6) & (s_near < PORTAL_S + 7) & (d > 7.6)
        Z = np.where(shoulder, np.maximum(Z, 11.8 * smoothstep(7.6, 9.5, d) * smoothstep(PORTAL_S + 7, PORTAL_S + 1, s_near)), Z)
        # slot along the tunnel (terrain drops below the tube floor; a cap mesh closes it on top)
        slot = (d < 5.6) & (s_near < PORTAL_S + 0.6)
        foot = (d < 7.6) & (s_near > PORTAL_S - 1.6) & (s_near < PORTAL_S + 0.6)
        Z = np.where(slot | foot, zt - 1.2, Z)
        X = (d, s_near)
        GRID[:] = [Xg, Yg]
        return Z

    def cap_z(Xg, Yg, s_):
        Z = h(Xg, Yg)
        hm = min(12.5 + 0.45 * (PORTAL_S - s_), 45.0)
        return np.maximum(Z, hm)

    cam_xy = path.at(cam_s)[0]

    def camd(Xg, Yg):
        return np.hypot(Xg - cam_xy[0], Yg - cam_xy[1])

    def outside_slot():
        d, s_near = X
        m = 1.0 - ((d < 9.0) & (s_near < PORTAL_S + 0.8))
        if clear is not None:
            cxg, cyg, cr = clear
            Xg, Yg = GRID
            m = m * smoothstep(cr, cr * 1.8, np.hypot(Xg - cxg, Yg - cyg))
        return m

    def w_trees(Xg, Yg, Zg):
        d, s_near = X
        n = terrain.fbm(Xg, Yg, 0.03, 4, seed=13)
        return outside_slot() * (smoothstep(11, 22, d) * smoothstep(0.12, 0.3, n) * (camd(Xg, Yg) < near_r))

    def w_trees_far(Xg, Yg, Zg):
        d, s_near = X
        n = terrain.fbm(Xg, Yg, 0.03, 4, seed=13)
        return outside_slot() * (smoothstep(11, 22, d) * smoothstep(0.12, 0.3, n) * (camd(Xg, Yg) >= near_r))

    def w_grass(Xg, Yg, Zg):
        d, s_near = X
        cam = path.at(cam_s)[0]
        near = np.hypot(Xg - cam[0], Yg - cam[1])
        return outside_slot() * (smoothstep(3.3, 4.5, d) * smoothstep(45, 15, near))

    def w_bush(Xg, Yg, Zg):
        d, s_near = X
        n = terrain.fbm(Xg + 77, Yg, 0.06, 3, seed=29)
        return outside_slot() * (smoothstep(4.2, 6.0, d) * smoothstep(0.4, 0.6, n) * (camd(Xg, Yg) < 260))

    def w_shrubs(Xg, Yg, Zg):
        d, s_near = X
        gy, gx = np.gradient(Zg, 2.0)
        slope = np.hypot(gx, gy)
        n = terrain.fbm(Xg + 40, Yg, 0.08, 3, seed=17)
        return outside_slot() * (smoothstep(4.5, 7.0, d) * smoothstep(0.3, 0.9, slope) * smoothstep(0.35, 0.55, n) * (camd(Xg, Yg) < near_r))

    ground, _ = terrain.heightfield("terrain", (760, 560), (381, 281), height_fn, center=(60, 20), mat=terrain.ground_mat(), weights={"trees": w_trees, "trees_far": w_trees_far, "grass": w_grass, "shrubs": w_shrubs, "bush": w_bush})
    tunnel_cap(path, cap_z, ground.data.materials[0])
    terrain.far_ridges(center=(60, 20))
    if trees:
        terrain.scatter_weighted(ground, terrain.tree_collection(), 0.03, "trees", (0.7, 1.3), 3, "trees_gn")
    if trees:
        terrain.scatter_weighted(ground, terrain.tree_collection(n=4, seed=40, name="SHRUBS", shrub=True), 0.14, "shrubs", (0.6, 1.4), 8, "shrubs_gn")
        terrain.scatter_weighted(ground, bpy.data.collections["SHRUBS"], 0.05, "bush", (0.8, 1.6), 12, "bush_gn")
        terrain.scatter_weighted(ground, terrain.tree_collection(n=4, seed=60, name="TREES_FAR", cards="far"), 0.03, "trees_far", (0.7, 1.3), 9, "trees_far_gn")
    if grass:
        terrain.scatter_weighted(ground, terrain.grass_collection(), 3.0, "grass", (0.7, 1.4), 5, "grass_gn")

    if time_of_day == "night":
        sky.night()
        if fog:
            sky.fog_volume(density=0.02, color=(0.62, 0.72, 0.92), size=(700, 520, 40), loc=(60, 20, 8), falloff_height=0.1, anisotropy=0.65)
    elif time_of_day == "blue":
        sky.blue_hour()
        if fog:
            sky.fog_volume(density=0.02, color=(0.8, 0.82, 0.9), size=(700, 520, 40), loc=(60, 20, 8), falloff_height=0.0)
    elif time_of_day == "gold":
        sky.gold()
        if fog:
            sky.fog_volume(density=0.012, color=(1.0, 0.85, 0.7), size=(700, 520, 30), loc=(60, 20, 2), falloff_height=-0.2)
    elif time_of_day == "monsoon":
        sky.monsoon()
        if fog:
            sky.fog_volume(density=0.05, color=(0.85, 0.87, 0.9), size=(700, 520, 50), loc=(60, 20, 15))

    tr = train.Train(n_coaches=n_coaches, lit_windows=lit_windows)
    return path, tr, ground
