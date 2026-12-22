"""Sahyadri escarpment set (fictional): a basalt plateau breaking down to the valley in Deccan-trap steps,
a monsoon stream falling off the edge in tiers, the railway on a cut bench along a lower step that runs into
a tunnel before the falls, cloud banks on the face. Used by 1.2, 3.5b and 9.7 (shot_landscape.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402
import bpy  # noqa: E402
from lib import core, sky, terrain, track  # noqa: E402

TOP = 320.0          # plateau height
FACE = 380.0         # horizontal depth of the stepped face
STEPS = 6
WF_X = 170.0         # the falls
LINE_Z0, LINE_Z1 = 98.0, 112.0
PORTAL_X = 40.0


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def edge_y(x):
    """y of the plateau rim: wavy, with spurs."""
    x = np.asarray(x, float)
    return 260.0 + 55.0 * np.sin(x * 0.006 + 1.3) + 40.0 * (terrain.fbm(x, 0 * x, 0.004, 4, seed=40) - 0.5) * 2


BOUNDS = np.cumsum([0.0, 0.2, 0.13, 0.24, 0.12, 0.17, 0.14])     # uneven step depths
LEVELS = np.cumsum([0.0, 0.14, 0.2, 0.12, 0.22, 0.15, 0.17])     # uneven riser heights


def stepped(t, sharp):
    """0..1 -> 0..1 in irregular terraces; each riser a cliff over a scree slope (Deccan traps)."""
    t = np.clip(t, 0, 0.9999)
    k = np.clip(np.searchsorted(BOUNDS, t, side="right") - 1, 0, len(BOUNDS) - 2)
    f = (t - BOUNDS[k]) / (BOUNDS[k + 1] - BOUNDS[k])
    rise = 0.82 * smoothstep(sharp, 0.99, f) + 0.18 * smoothstep(0.3, 0.99, f) ** 2   # cliff + scree
    return LEVELS[k] + (LEVELS[k + 1] - LEVELS[k]) * rise


def line_pts():
    pts = []
    for x in np.linspace(-700, PORTAL_X + 160, 30):
        y = 260.0 + 55.0 * math.sin(x * 0.006 + 1.3) - FACE * 0.62
        z = LINE_Z0 + (LINE_Z1 - LINE_Z0) * (x + 700) / (PORTAL_X + 860)
        pts.append((float(x), float(y), float(z)))
    return pts


def build(time_of_day="blue", cam_xy=(150.0, -200.0), trees=True, clouds=True, fog=True):
    coll = core.collection("SAHYADRI")
    path = track.Path(line_pts())
    s_portal = None
    for i in range(2000):
        s = path.length * i / 1999
        if path.at(s)[0][0] >= PORTAL_X:
            s_portal = s
            break
    track.build(path, 0, s_portal + 5, stones=False, ohe=True, ohe_side=1, mast_spacing=55)   # aerial: no loose ballast
    terrain.tunnel_portal(path, s_portal, coll=coll)

    def h(X, Y):
        ye = edge_y(X)
        t = np.clip((Y - (ye - FACE)) / FACE, 0, 1)
        # steps meander and pinch out along the face; riser sharpness varies
        tw = t + 0.09 * (terrain.fbm(X, Y, 0.004, 4, seed=41) - 0.5) + 0.03 * (terrain.fbm(X, Y, 0.02, 3, seed=46) - 0.5)
        sharp = 0.74 + 0.16 * terrain.fbm(X, Y, 0.006, 3, seed=47)
        z = TOP * stepped(tw, sharp)
        # vertical fluting on the cliffs
        z -= 3 * terrain.fbm(X * 1.0, Y * 0.3, 0.04, 3, seed=48, ridged=True) * (t > 0.02) * (t < 0.99)
        # broken rock relief and fallen blocks everywhere below the rim
        z += (5 * terrain.fbm(X, Y, 0.09, 4, seed=49, ridged=True) + 2 * terrain.fbm(X, Y, 0.3, 3, seed=50)) * (t < 0.99)
        z += 18 * terrain.fbm(X, Y, 0.003, 5, seed=42) * (1 - t) + 6 * terrain.fbm(X, Y, 0.02, 4, seed=43)
        # spurs and ravines cut into the face
        rav = terrain.fbm(X * 1.0, Y * 0.2, 0.009, 4, seed=44, ridged=True)
        z -= smoothstep(0.5, 0.88, rav) * 55 * smoothstep(0.05, 0.4, t) * (1 - smoothstep(0.95, 1.2, t))
        # the stream's notch at the rim and its gully down the face
        g = np.exp(-((X - WF_X) / 22.0) ** 2)
        z -= g * (14 * smoothstep(0.85, 1.05, t) * (1 - smoothstep(1.3, 2.4, (Y - ye) / 60)) + 8 * (1 - t))
        # valley floor undulation
        z += (1 - smoothstep(0.0, 0.08, t)) * (terrain.fbm(X, Y, 0.004, 5, seed=45) * 26 - 8)
        return z

    def height_fn(Xg, Yg):
        Z = h(Xg, Yg)
        d, zt, s_near = terrain.dist_to_path(Xg, Yg, path)
        front = s_near < s_portal - 0.5
        return terrain.carve(Z, d, zt, width=4.0, blend=10.0, depth=0.5, mask=front)

    def slope_w(Xg, Yg, Zg, lo=0.0):
        # trees on the treads and the valley, not on risers, thinner on the plateau top
        dzdx = np.gradient(Zg, axis=1) / 2.0
        dzdy = np.gradient(Zg, axis=0) / 2.0
        flat = 1 - smoothstep(0.35, 0.8, np.hypot(dzdx, dzdy))
        d, _, _ = terrain.dist_to_path(Xg, Yg, path)
        plateau = smoothstep(-15, 15, Yg - edge_y(Xg))
        return flat * (d > 12) * (1 - 0.98 * plateau) * (np.abs(Xg - WF_X) > 30)

    ground, _ = terrain.heightfield("terrain", (1800, 1500), (901, 751), height_fn, center=(0, 150),
                                    mat=basalt_ground(), coll=coll, weights={"trees": slope_w})
    if trees:
        terrain.scatter_weighted(ground, terrain.tree_collection(cards=os.environ.get("CARDS", "1") == "1"), 0.006, "trees", (1.2, 2.2), 5, "trees_gn")
    terrain.far_ridges(center=(0, 150), inner=1300.0, height=420.0)

    if time_of_day == "blue":
        predawn()
    elif time_of_day == "gold":
        sky.gold(elev=float(os.environ.get("SUN_ELEV", "6")), azimuth=float(os.environ.get("SUN_AZ", "-25")), sun_energy=3.4)
    elif time_of_day == "monsoon":
        sky.monsoon()
    if clouds:
        cloud_bank("cloud_face", (0, 200, 190), (1700, 320, 90), 0.09, seed=1.0)
        cloud_bank("cloud_rim", (0, 300, 300), (1700, 200, 50), 0.05, seed=3.0)
        cloud_bank("cloud_valley", (0, -150, 30), (1700, 700, 45), 0.025 if time_of_day == "gold" else 0.04, seed=7.0)
    return {"path": path, "ground": ground, "s_portal": s_portal}


def predawn(sun_elev=float(os.environ.get("SUN_ELEV", "1.5")), sun_rot=float(os.environ.get("SUN_ROT", "70"))):
    """Physical sky with the sun at the horizon: a natural twilight gradient; a faint warm sun lamp for rims."""
    w = bpy.context.scene.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sk = nt.nodes.new("ShaderNodeTexSky")
    sk.sky_type = "MULTIPLE_SCATTERING"
    sk.sun_elevation = math.radians(sun_elev)
    sk.sun_rotation = math.radians(sun_rot)
    sk.sun_disc = False
    nt.links.new(sk.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = float(os.environ.get("SKY_STR", "0.35"))
    nt.links.new(bg.outputs[0], out.inputs[0])
    return sky.sun("first_light", float(os.environ.get("SUN_E", "1.2")), sun_rot + 90, sun_elev, color=(1.0, 0.62, 0.35), angle=2)


def basalt_ground():
    """terrain.ground_mat with the cliff colours moved from laterite brown to wet grey-black basalt."""
    m = terrain.ground_mat("sahyadri_basalt", wet=0.8)
    for nd in m.node_tree.nodes:
        if nd.type == "MAP_RANGE" and abs(nd.inputs["From Min"].default_value - 0.45) < 1e-3:   # moss on rock: less
            nd.inputs["From Min"].default_value, nd.inputs["From Max"].default_value = 0.62, 0.78
        if nd.type == "VALTORGB":
            c0 = tuple(nd.color_ramp.elements[0].color)[:3]
            if abs(c0[0] - 0.030) < 1e-3 and abs(c0[1] - 0.026) < 1e-3:          # the strata ramp
                cols = [(0.018, 0.019, 0.02, 1), (0.06, 0.058, 0.055, 1), (0.04, 0.042, 0.038, 1)]
                for e, c in zip(nd.color_ramp.elements, cols):
                    e.color = c
            if abs(c0[0] - 0.10) < 1e-3 and abs(c0[1] - 0.030) < 1e-3:           # soil ramp -> dark earth
                nd.color_ramp.elements[0].color = (0.035, 0.025, 0.018, 1)
                nd.color_ramp.elements[1].color = (0.07, 0.045, 0.03, 1)
    return m


def cloud_bank(name, loc, size, density, seed=0.0):
    """Patchy cloud: a volume box whose density is noise, thresholded, fading at top and bottom."""
    ob = core.prim("cube", name, loc=loc, scale=(size[0] / 2, size[1] / 2, size[2] / 2))
    ob.display_type = "BOUNDS"
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.92, 0.93, 0.96, 1)
    vol.inputs["Anisotropy"].default_value = 0.5
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (size[0] / 300.0, size[1] / 300.0, size[2] / 120.0)
    mp.inputs["Location"].default_value = (seed, seed * 0.7, 0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.2
    nz.inputs["Detail"].default_value = 7.0
    nz.inputs["Roughness"].default_value = 0.6
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    thr = nt.nodes.new("ShaderNodeMapRange")
    thr.inputs["From Min"].default_value, thr.inputs["From Max"].default_value = 0.5, 0.68
    nt.links.new(nz.outputs["Fac"], thr.inputs["Value"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    band = nt.nodes.new("ShaderNodeMath")
    band.operation = "PINGPONG"
    band.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs["Z"], band.inputs[0])
    bnd = nt.nodes.new("ShaderNodeMapRange")
    bnd.inputs["From Min"].default_value, bnd.inputs["From Max"].default_value = 0.0, 0.35
    nt.links.new(band.outputs[0], bnd.inputs["Value"])
    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    nt.links.new(thr.outputs["Result"], m1.inputs[0])
    nt.links.new(bnd.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    m2.inputs[1].default_value = density
    nt.links.new(m1.outputs[0], m2.inputs[0])
    nt.links.new(m2.outputs[0], vol.inputs["Density"])
    nt.links.new(vol.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    ob.data.materials.append(m)
    return ob
