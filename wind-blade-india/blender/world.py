"""Sahyadri environment: sky, sun, terrain, road, vegetation, distant plateaus."""
import bpy, bmesh, math
import numpy as np
from scipy.spatial import cKDTree
import road as R
from common import (coll, mat, noise_mat, mesh_obj, bm_obj, cyl, sphere,
                    box, empty, link)

HAZE_COLOR = (0.62, 0.74, 0.92)
_KD = cKDTree(R.XY[::2])
_KDZ = R.Z[::2]
_KDS = R.S[::2]

EXCLUDE = []   # list of (x, y, radius) circles kept free of trees


def road_dist(x, y):
    d, i = _KD.query(np.stack([np.ravel(x), np.ravel(y)], 1))
    return d.reshape(np.shape(x)), _KDZ[i].reshape(np.shape(x)), _KDS[i].reshape(np.shape(x))


def _sm(e0, e1, v):
    t = np.clip((v - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def terrain_z(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    h = R.natural_height(x, y)
    d, zr, _ = road_dist(x, y)
    edge = R.LANE_HALF + R.SHOULDER
    w = _sm(edge + 0.5, edge + 16.0, d)
    zr_low = zr - 0.22
    return zr_low * (1 - w) + h * w


def tz(x, y):
    return float(terrain_z(np.array([x]), np.array([y]))[0])


# --------------------------------------------------------------- materials
def add_haze(m, dist=3200.0, amount=0.8):
    nt = m.node_tree
    out = nt.nodes.get("Material Output")
    bsdf_link = out.inputs["Surface"].links[0]
    src = bsdf_link.from_socket
    cam = nt.nodes.new("ShaderNodeCameraData")
    div = nt.nodes.new("ShaderNodeMath"); div.operation = "DIVIDE"
    div.inputs[1].default_value = -dist
    nt.links.new(cam.outputs["View Distance"], div.inputs[0])
    ex = nt.nodes.new("ShaderNodeMath"); ex.operation = "EXPONENT"
    nt.links.new(div.outputs[0], ex.inputs[0])
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "MULTIPLY_ADD"
    inv.inputs[1].default_value = -amount
    inv.inputs[2].default_value = amount
    nt.links.new(ex.outputs[0], inv.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*HAZE_COLOR, 1)
    em.inputs["Strength"].default_value = 1.0
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(inv.outputs[0], mix.inputs[0])
    nt.links.new(src, mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def terrain_material():
    m = bpy.data.materials.new("Terrain")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = 0.92
    try:
        b.inputs["Specular IOR Level"].default_value = 0.2
    except KeyError:
        pass
    vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # fine grass mottling
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.35
    nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.55, 0.60, 0.45, 1)
    ramp.color_ramp.elements[1].color = (1.35, 1.30, 1.05, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 3.5
    nz2.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
    ramp2 = nt.nodes.new("ShaderNodeValToRGB")
    ramp2.color_ramp.elements[0].color = (0.85, 0.88, 0.80, 1)
    ramp2.color_ramp.elements[1].color = (1.08, 1.06, 1.0, 1)
    nt.links.new(nz2.outputs["Fac"], ramp2.inputs["Fac"])
    m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = "RGBA"; m1.blend_type = "MULTIPLY"
    m1.inputs["Factor"].default_value = 1
    nt.links.new(vc.outputs["Color"], m1.inputs["A"])
    nt.links.new(ramp.outputs["Color"], m1.inputs["B"])
    m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MULTIPLY"
    m2.inputs["Factor"].default_value = 1
    nt.links.new(m1.outputs["Result"], m2.inputs["A"])
    nt.links.new(ramp2.outputs["Color"], m2.inputs["B"])
    nt.links.new(m2.outputs["Result"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35
    nz3 = nt.nodes.new("ShaderNodeTexNoise"); nz3.inputs["Scale"].default_value = 9
    nt.links.new(tc.outputs["Object"], nz3.inputs["Vector"])
    nt.links.new(nz3.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return add_haze(m)


# ---------------------------------------------------------------- terrain
def _grid(x0, x1, y0, y1, step, hole=None):
    xs = np.arange(x0, x1 + 1e-6, step)
    ys = np.arange(y0, y1 + 1e-6, step)
    X, Y = np.meshgrid(xs, ys)
    nx, ny = len(xs), len(ys)
    idx = np.arange(nx * ny).reshape(ny, nx)
    a = idx[:-1, :-1].ravel(); b = idx[:-1, 1:].ravel()
    c = idx[1:, 1:].ravel(); d = idx[1:, :-1].ravel()
    faces = np.stack([a, b, c, d], 1)
    if hole is not None:
        hx0, hx1, hy0, hy1 = hole
        cx = X.ravel()[a] + step / 2; cy = Y.ravel()[a] + step / 2
        keep = ~((cx > hx0 + step) & (cx < hx1 - step) & (cy > hy0 + step) & (cy < hy1 - step))
        faces = faces[keep]
    return X.ravel(), Y.ravel(), faces


def _terrain_colors(x, y, z, near_road):
    rng = np.random.default_rng(3)
    n1 = np.sin(x * 0.021 + 1.3) * np.sin(y * 0.017 + 0.4) + 0.5 * np.sin(x * 0.053 - y * 0.041)
    n2 = np.sin(x * 0.009 - 2.0) * np.cos(y * 0.011 + 1.0)
    lush = np.array([0.075, 0.22, 0.025])
    mid = np.array([0.17, 0.30, 0.04])
    dry = np.array([0.42, 0.40, 0.12])
    lat = np.array([0.50, 0.24, 0.11])   # laterite red soil
    rock = np.array([0.26, 0.24, 0.22])
    t = np.clip(0.5 + 0.45 * n1, 0, 1)[:, None]
    col = lush * (1 - t) + mid * t
    dmask = np.clip((n2 - 0.35) * 2.5, 0, 1)[:, None] * 0.65
    col = col * (1 - dmask) + dry * dmask
    # road cut banks and shoulders -> laterite
    lm = np.clip(1 - (near_road - 6.0) / 7.0, 0, 1)[:, None] * 0.85
    col = col * (1 - lm) + lat * lm
    return col


def _slope_rock(col, x, y, step):
    return col


def build_terrain(c):
    m = terrain_material()
    objs = []
    for name, (x0, x1, y0, y1), step, hole, natural in [
        ("TerrainNear", (-450, 620, -660, 660), 3.0, None, False),
        ("TerrainFar", (-2300, 2500, -2100, 2500), 20.0, (-450, 620, -660, 660), True),
    ]:
        X, Y, F = _grid(x0, x1, y0, y1, step, hole)
        if natural:
            Zt = R.natural_height(X, Y) - 0.4
            dr = np.full_like(X, 99.0)
        else:
            Zt = terrain_z(X, Y)
            dr, _, _ = road_dist(X, Y)
        col = _terrain_colors(X, Y, Zt, dr)
        # steepness -> rock
        me = bpy.data.meshes.new(name)
        verts = np.stack([X, Y, Zt], 1)
        me.vertices.add(len(verts))
        me.vertices.foreach_set("co", verts.ravel())
        me.loops.add(F.size)
        me.loops.foreach_set("vertex_index", F.ravel())
        me.polygons.add(len(F))
        me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4))
        me.polygons.foreach_set("loop_total", np.full(len(F), 4))
        me.update(calc_edges=True)
        me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
        # rock on steep faces
        nrm = np.zeros(len(verts) * 3)
        me.vertices.foreach_get("normal", nrm)
        nz = nrm.reshape(-1, 3)[:, 2]
        rk = np.clip((0.86 - nz) * 5, 0, 1)[:, None] * 0.8
        col = col * (1 - rk) + np.array([0.30, 0.27, 0.24]) * rk
        attr = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        rgba = np.concatenate([col, np.ones((len(col), 1))], 1)
        attr.data.foreach_set("color", rgba.ravel())
        me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        c.objects.link(ob)
        ob.visible_shadow = False
        objs.append(ob)
    return objs


# ---------------------------------------------------------------- road
def build_road(c):
    asphalt = noise_mat("Asphalt", (0.075, 0.075, 0.08), (0.15, 0.15, 0.155),
                        scale=0.9, rough=0.85, detail=8, bump=0.25, scale2=40)
    shoulder = noise_mat("Shoulder", (0.52, 0.30, 0.16), (0.66, 0.46, 0.30),
                         scale=0.6, rough=0.95, bump=0.4, scale2=30)
    paint = mat("RoadPaint", (0.92, 0.92, 0.88), rough=0.6)
    yellow_paint = mat("RoadPaintY", (0.95, 0.72, 0.05), rough=0.6)
    add_haze(asphalt); add_haze(shoulder)
    P = R.XY; Z = R.Z; Nn = R.NRM
    idx = np.arange(0, R.N, 2)
    # cross section offsets (left -> right) and z drop
    prof = [(-(R.LANE_HALF + R.SHOULDER + 0.6), -0.55, 1),
            (-(R.LANE_HALF + R.SHOULDER), -0.06, 1),
            (-R.LANE_HALF, 0.06, 0), (0.0, 0.10, 0), (R.LANE_HALF, 0.06, 0),
            (R.LANE_HALF + R.SHOULDER, -0.06, 1),
            (R.LANE_HALF + R.SHOULDER + 0.6, -0.55, 1)]
    verts = []
    for i in idx:
        for off, dz, _ in prof:
            p = P[i] + Nn[i] * off
            verts.append((p[0], p[1], Z[i] + dz))
    np_ = len(prof)
    faces, fmat = [], []
    for k in range(len(idx) - 1):
        for j in range(np_ - 1):
            a = k * np_ + j
            faces.append((a, a + 1, a + np_ + 1, a + np_))
            fmat.append(0 if prof[j][2] == 0 and prof[j + 1][2] == 0 else 1)
    ob = mesh_obj("Road", verts, faces, None, c)
    ob.visible_shadow = False
    ob.data.materials.append(asphalt)
    ob.data.materials.append(shoulder)
    ob.data.polygons.foreach_set("material_index", np.array(fmat))
    # markings
    mv, mf = [], []

    def strip(off, w, dash=None, gap=None):
        sset = R.S
        for i in range(0, R.N - 2, 2):
            if dash:
                ph = sset[i] % (dash + gap)
                if ph > dash:
                    continue
            j = i + 2
            b = len(mv)
            for ii in (i, j):
                for o in (off - w / 2, off + w / 2):
                    p = P[ii] + Nn[ii] * o
                    zz = Z[ii] + 0.06 + 0.04 * (1 - abs(off) / R.LANE_HALF) + 0.012
                    mv.append((p[0], p[1], zz))
            mf.append((b, b + 1, b + 3, b + 2))

    strip(-3.65, 0.16)
    strip(3.65, 0.16)
    strip(0.0, 0.14, dash=3.0, gap=4.5)
    mk = mesh_obj("RoadMarkings", mv, mf, paint, c)
    mk.visible_shadow = False
    return ob, mk


# --------------------------------------------------------------- sky/sun
def build_sky():
    w = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    # sky gradient by elevation
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.62, 0.78, 0.97, 1)
    cr.elements[1].position = 0.6
    cr.elements[1].color = (0.06, 0.24, 0.80, 1)
    e = cr.elements.new(0.15); e.color = (0.28, 0.52, 0.93, 1)
    clampz = nt.nodes.new("ShaderNodeMath"); clampz.operation = "MAXIMUM"
    clampz.inputs[1].default_value = 0.0
    nt.links.new(sep.outputs["Z"], clampz.inputs[0])
    nt.links.new(clampz.outputs[0], ramp.inputs["Fac"])
    # planar-projected clouds: xy / (z + k)
    addk = nt.nodes.new("ShaderNodeMath"); addk.operation = "ADD"
    addk.inputs[1].default_value = 0.10
    nt.links.new(clampz.outputs[0], addk.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    dx = nt.nodes.new("ShaderNodeMath"); dx.operation = "DIVIDE"
    dy = nt.nodes.new("ShaderNodeMath"); dy.operation = "DIVIDE"
    nt.links.new(sep.outputs["X"], dx.inputs[0]); nt.links.new(addk.outputs[0], dx.inputs[1])
    nt.links.new(sep.outputs["Y"], dy.inputs[0]); nt.links.new(addk.outputs[0], dy.inputs[1])
    nt.links.new(dx.outputs[0], comb.inputs["X"]); nt.links.new(dy.outputs[0], comb.inputs["Y"])
    comb.inputs["Z"].default_value = 3.7
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "3D"
    nz.inputs["Scale"].default_value = 0.42
    nz.inputs["Detail"].default_value = 7
    nz.inputs["Roughness"].default_value = 0.58
    nt.links.new(comb.outputs[0], nz.inputs["Vector"])
    cl = nt.nodes.new("ShaderNodeValToRGB")
    cl.color_ramp.elements[0].position = 0.47
    cl.color_ramp.elements[0].color = (0, 0, 0, 1)
    cl.color_ramp.elements[1].position = 0.56
    cl.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(nz.outputs["Fac"], cl.inputs["Fac"])
    # fade clouds near horizon and at zenith
    hz = nt.nodes.new("ShaderNodeMapRange")
    hz.inputs["From Min"].default_value = 0.02
    hz.inputs["From Max"].default_value = 0.16
    nt.links.new(clampz.outputs[0], hz.inputs["Value"])
    fm = nt.nodes.new("ShaderNodeMath"); fm.operation = "MULTIPLY"
    nt.links.new(cl.outputs["Color"], fm.inputs[0]); nt.links.new(hz.outputs["Result"], fm.inputs[1])
    # cloud shading (slightly grey bottoms)
    cshade = nt.nodes.new("ShaderNodeValToRGB")
    cshade.color_ramp.elements[0].position = 0.5
    cshade.color_ramp.elements[0].color = (0.80, 0.83, 0.90, 1)
    cshade.color_ramp.elements[1].position = 0.75
    cshade.color_ramp.elements[1].color = (1.15, 1.15, 1.15, 1)
    nt.links.new(nz.outputs["Fac"], cshade.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    nt.links.new(fm.outputs[0], mix.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
    nt.links.new(cshade.outputs["Color"], mix.inputs["B"])
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.0
    nt.links.new(mix.outputs["Result"], bg.inputs["Color"])
    # lighting uses a flatter, slightly dimmer version (avoid cloud noise in GI)
    lp = nt.nodes.new("ShaderNodeLightPath")
    bg2 = nt.nodes.new("ShaderNodeBackground")
    bg2.inputs["Color"].default_value = (0.55, 0.68, 0.90, 1)
    bg2.inputs["Strength"].default_value = 0.9
    ms = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], ms.inputs[0])
    nt.links.new(bg2.outputs[0], ms.inputs[1])
    nt.links.new(bg.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs["Surface"])
    return w


def build_sun(c):
    ld = bpy.data.lights.new("Sun", "SUN")
    ld.energy = 3.6
    ld.angle = math.radians(2.0)
    ld.color = (1.0, 0.96, 0.89)
    sun = bpy.data.objects.new("Sun", ld)
    c.objects.link(sun)
    sun.rotation_euler = (math.radians(38), 0, math.radians(-35))
    try:
        ld.shadow_maximum_resolution = 0.02
    except Exception:
        pass
    return sun


# ------------------------------------------------------------- vegetation
def _blob_canopy(bm, centre, r, rng, squash=0.8, sub=1):
    m = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in m["verts"]:
        v.co.z *= squash
        v.co *= 1 + rng.uniform(-0.12, 0.12)
        v.co.x += centre[0]; v.co.y += centre[1]; v.co.z += centre[2]


def tree_prototypes(c, sub=1, tag=""):
    rng = np.random.default_rng(11)
    bark = mat("Bark", (0.20, 0.14, 0.10), rough=0.9)
    leaf_cols = [(0.035, 0.12, 0.02), (0.06, 0.17, 0.025), (0.10, 0.20, 0.03),
                 (0.05, 0.11, 0.03)]
    protos = []
    for k in range(6):
        leaf = noise_mat(f"Leaf{k%4}", leaf_cols[k % 4],
                         tuple(min(1, v * 1.55) for v in leaf_cols[k % 4]),
                         scale=1.6, rough=0.75, bump=0.6, scale2=6)
        if not leaf.get("hazed"):
            add_haze(leaf); leaf["hazed"] = True
        bm = bmesh.new()
        kind = k % 3
        if kind == 0:     # broad mango / ain canopy
            h = rng.uniform(4.5, 6.0)
            for j in range(3):
                ang = j * 2.1
                _blob_canopy(bm, (math.cos(ang) * 1.6, math.sin(ang) * 1.6,
                                  h + rng.uniform(-0.5, 0.7)), rng.uniform(2.0, 2.8), rng, 0.72, sub=sub)
            _blob_canopy(bm, (0, 0, h + 1.2), 2.6, rng, 0.75, sub=sub)
        elif kind == 1:   # tall teak-like
            h = rng.uniform(7.0, 9.0)
            for j in range(3):
                _blob_canopy(bm, (rng.uniform(-1, 1), rng.uniform(-1, 1),
                                  h - j * 1.6), rng.uniform(1.4, 2.0), rng, 0.85, sub=sub)
        else:             # bushy karvi shrub clump
            h = rng.uniform(1.2, 1.8)
            for j in range(3):
                _blob_canopy(bm, (rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2),
                                  h * 0.7), rng.uniform(1.0, 1.5), rng, 0.7, sub=1)
        canopy = bm_obj(f"TreeCanopy{tag}{k}", bm, leaf, c, smooth=True)
        trunk_h = h if kind != 2 else 0.5
        tr = cyl(f"TreeTrunk{tag}{k}", 0.22 if kind != 2 else 0.1, trunk_h,
                 (0, 0, trunk_h / 2), material=bark, c=c, verts=8, r2=0.14)
        canopy.parent = None
        protos.append((canopy, tr))
    return protos


def scatter_points(n, rng, region, min_road=11.0, density=None):
    x0, x1, y0, y1 = region
    X = rng.uniform(x0, x1, n * 3); Y = rng.uniform(y0, y1, n * 3)
    d, _, _ = road_dist(X, Y)
    keep = d > min_road
    for (ex, ey, er) in EXCLUDE:
        keep &= np.hypot(X - ex, Y - ey) > er
    if density is not None:
        keep &= density(X, Y) > rng.uniform(0, 1, len(X))
    X, Y = X[keep][:n], Y[keep][:n]
    return X, Y


def build_vegetation(c, proto_c):
    rng = np.random.default_rng(5)
    protos_near = tree_prototypes(proto_c, sub=1, tag="N")
    protos_far = tree_prototypes(proto_c, sub=1, tag="F")

    def dens(X, Y):
        a = 0.5 + 0.5 * np.sin(X * 0.013 + 0.7) * np.sin(Y * 0.011 - 0.3)
        b = 0.5 + 0.5 * np.sin(X * 0.031 - Y * 0.024)
        return np.clip(0.15 + 0.9 * a * b + 0.25 * _sm(80, 300, Y), 0, 1)

    Xa, Ya = scatter_points(9000, rng, (-440, 610, -650, 650), density=dens)
    Xb, Yb = scatter_points(9000, rng, (-2000, 2300, -1800, 2300), min_road=0,
                            density=lambda X, Y: dens(X, Y) * (1 - ((np.abs(X - 80) < 520) & (np.abs(Y) < 650))))
    Za = terrain_z(Xa, Ya)
    Zb = R.natural_height(Xb, Yb) - 0.4
    _instance_points("Trees", Xa, Ya, Za - 0.15, rng.integers(0, 6, len(Xa)),
                     rng.uniform(0.75, 1.35, len(Xa)), rng.uniform(0, 6.283, len(Xa)), protos_near, c, proto_c)
    _instance_points("TreesFar", Xb, Yb, Zb - 0.15, rng.integers(0, 6, len(Xb)),
                     rng.uniform(1.2, 2.1, len(Xb)), rng.uniform(0, 6.283, len(Xb)), protos_far, c, proto_c)
    return len(Xa) + len(Xb)


def _instance_points(name, X, Y, Zt, var, sc, rot, protos, c, proto_c):
    # prototype collection: one object per variant (canopy+trunk joined)
    vc = bpy.data.collections.new(name + "Protos")
    proto_c.children.link(vc)
    from common import join
    for i, (can, tr) in enumerate(protos):
        for o in (can, tr):
            link(o, vc)
        j = join([can, tr], f"{name}Proto{i}")
    me = bpy.data.meshes.new(name + "Pts")
    me.vertices.add(len(X))
    me.vertices.foreach_set("co", np.stack([X, Y, Zt], 1).ravel())
    for an, arr, typ in (("var", var, "INT"), ("sc", sc, "FLOAT"), ("rot", rot, "FLOAT")):
        a = me.attributes.new(an, typ, "POINT")
        a.data.foreach_set("value", arr.astype(int if typ == "INT" else float))
    ob = bpy.data.objects.new(name, me)
    c.objects.link(ob)
    ng = bpy.data.node_groups.new(name + "GN", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = ng.nodes
    gi = n.new("NodeGroupInput"); go = n.new("NodeGroupOutput")
    ci = n.new("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = vc
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    iop = n.new("GeometryNodeInstanceOnPoints")
    na_v = n.new("GeometryNodeInputNamedAttribute"); na_v.data_type = "INT"
    na_v.inputs["Name"].default_value = "var"
    na_s = n.new("GeometryNodeInputNamedAttribute"); na_s.data_type = "FLOAT"
    na_s.inputs["Name"].default_value = "sc"
    na_r = n.new("GeometryNodeInputNamedAttribute"); na_r.data_type = "FLOAT"
    na_r.inputs["Name"].default_value = "rot"
    cx = n.new("ShaderNodeCombineXYZ")
    L = ng.links
    # camera clearing: delete trees close to the camera or to its line of sight
    cl = bpy.data.objects.get("ClearLine")
    if cl is None:
        me_l = bpy.data.meshes.new("ClearLine")
        me_l.from_pydata([(0, 0, 0), (0, 0, -1)], [(0, 1)], [])
        cl = bpy.data.objects.new("ClearLine", me_l)
        c.objects.link(cl)
        cl.hide_render = True
        cl.location = (0, 0, -9000)
    oi = n.new("GeometryNodeObjectInfo")
    oi.transform_space = "RELATIVE"
    oi.inputs["Object"].default_value = cl
    prox = n.new("GeometryNodeProximity")
    prox.target_element = "EDGES"
    L.new(oi.outputs["Geometry"], prox.inputs[0])
    pos = n.new("GeometryNodeInputPosition")
    dcam = n.new("ShaderNodeVectorMath"); dcam.operation = "DISTANCE"
    L.new(pos.outputs[0], dcam.inputs[0]); L.new(oi.outputs["Location"], dcam.inputs[1])
    c1 = n.new("FunctionNodeCompare"); c1.data_type = "FLOAT"; c1.operation = "LESS_THAN"
    c1.inputs[1].default_value = 8.0
    L.new(prox.outputs["Distance"], c1.inputs[0])
    c2 = n.new("FunctionNodeCompare"); c2.data_type = "FLOAT"; c2.operation = "LESS_THAN"
    c2.inputs[1].default_value = 22.0
    L.new(dcam.outputs["Value"], c2.inputs[0])
    orr = n.new("FunctionNodeBooleanMath"); orr.operation = "OR"
    L.new(c1.outputs[0], orr.inputs[0]); L.new(c2.outputs[0], orr.inputs[1])
    dl = n.new("GeometryNodeDeleteGeometry"); dl.domain = "POINT"
    L.new(gi.outputs[0], dl.inputs["Geometry"])
    L.new(orr.outputs[0], dl.inputs["Selection"])
    L.new(dl.outputs[0], iop.inputs["Points"])
    if False:
     L.new(gi.outputs[0], iop.inputs["Points"])
    L.new(ci.outputs[0], iop.inputs["Instance"])
    iop.inputs["Pick Instance"].default_value = True
    L.new(na_v.outputs["Attribute"], iop.inputs["Instance Index"])
    L.new(na_r.outputs["Attribute"], cx.inputs["Z"])
    L.new(cx.outputs[0], iop.inputs["Rotation"])
    L.new(na_s.outputs["Attribute"], iop.inputs["Scale"])
    L.new(iop.outputs[0], go.inputs[0])
    md = ob.modifiers.new("inst", "NODES")
    md.node_group = ng
    return ob


# -------------------------------------------------------- distant plateaus
def build_plateaus(c):
    rng = np.random.default_rng(21)
    basalt = noise_mat("Basalt", (0.12, 0.11, 0.10), (0.22, 0.20, 0.17),
                       scale=0.02, rough=0.9, bump=0.3, scale2=0.08)
    top = mat("PlateauTop", (0.12, 0.24, 0.05), rough=0.95)
    add_haze(basalt, dist=4200, amount=0.75); add_haze(top, dist=4200, amount=0.75)
    objs = []
    specs = []
    for i in range(16):
        ang = rng.uniform(0, 2 * math.pi)
        dist = rng.uniform(2300, 3600)
        specs.append((ang, dist))
    for i, (ang, dist) in enumerate(specs):
        cx, cy = 80 + math.cos(ang) * dist, 200 + math.sin(ang) * dist
        rad = rng.uniform(350, 800)
        tiers = rng.integers(2, 4)
        H = rng.uniform(260, 520)
        bm = bmesh.new()
        nseg = 28
        base_r = [rad * (1 + 0.25 * math.sin(k * 0.9 + i) + rng.uniform(-0.08, 0.08)) for k in range(nseg)]
        rings = []
        zs = [-40] + [H * (t + 1) / tiers for t in range(tiers)]
        for t, z in enumerate(zs):
            shrink = 1.0 - 0.18 * t
            ring = []
            for k in range(nseg):
                a = 2 * math.pi * k / nseg
                r = base_r[k] * shrink * (1.12 if t == 0 else 1.0)
                ring.append(bm.verts.new((cx + math.cos(a) * r, cy + math.sin(a) * r, z)))
            rings.append(ring)
            if t > 0 and t < len(zs):
                # ledge: a second ring at same z slightly inside
                pass
        for t in range(len(rings) - 1):
            for k in range(nseg):
                bm.faces.new([rings[t][k], rings[t][(k + 1) % nseg],
                              rings[t + 1][(k + 1) % nseg], rings[t + 1][k]])
        topf = bm.faces.new(rings[-1])
        topf.material_index = 1
        ob = bm_obj(f"Plateau{i}", bm, basalt, c)
        ob.visible_shadow = False
        ob.data.materials.append(top)
        objs.append(ob)
    return objs


def setup_render(scene, res=(1080, 1920), samples=8):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.fps = 30
    scene.eevee.taa_render_samples = samples
    try:
        scene.eevee.use_shadows = True
        scene.eevee.shadow_ray_count = 1
        scene.eevee.shadow_step_count = 6
    except Exception:
        pass
    try:
        scene.eevee.shadow_pool_size = "1024"
    except Exception:
        pass
    try:
        scene.eevee.use_raytracing = False
    except Exception:
        pass
    try:
        scene.eevee.fast_gi_method = "GLOBAL_ILLUMINATION"
        scene.eevee.use_fast_gi = True
    except Exception:
        pass
    scene.view_settings.view_transform = "Standard"
    try:
        scene.view_settings.look = "Medium Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 93
    scene.render.film_transparent = False
