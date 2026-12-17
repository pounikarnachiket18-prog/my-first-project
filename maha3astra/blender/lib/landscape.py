"""Maharashtra landscape around the yard (background enhancement only, never in the action area).

Geography (metres, yard at x 0..110, y 12..112, highway along y = 0):
  North  : sugarcane fields (y 125..300), a red-tiled village at the foot of the ghats (x 150..300),
           a reservoir with a lit dam (y ~620), then the Sahyadri: stepped Deccan-trap mesas (y 800+)
           with a wind farm on the crest and a hill fort on the tallest mesa (north-west).
  East   : the highway climbs past a Western-Ghats escarpment (x 260..800, y 95+) with a waterfall,
           a stream and a small bridge under the road, a second roadside dhaba and turbines above.
  West   : Vidarbha-style orange orchards beyond the cremation ghat.
  South  : cotton / soy fields (world.ground) and two small villages with a temple.
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

from . import core as C
from . import decor
from . import look

# ------------------------------------------------------------------ noise --


def _hash(ix, iy, seed):
    n = (ix * 374761393 + iy * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def vnoise(x, y, seed=0):
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    ux, uy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = _hash(ix, iy, seed)
    b = _hash(ix + 1, iy, seed)
    c = _hash(ix, iy + 1, seed)
    d = _hash(ix + 1, iy + 1, seed)
    return a + (b - a) * ux + (c - a) * uy + (a - b - c + d) * ux * uy


def fbm(x, y, seed=0, oct=4):
    s, amp, f = 0.0, 0.5, 1.0
    for o in range(oct):
        s += amp * vnoise(x * f, y * f, seed + o * 17)
        amp *= 0.5
        f *= 2.03
    return s


def smooth(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def ridge_start(x):
    """y where the ghats begin: far north near the yard, close to the road on the eastern highway stretch."""
    near = smooth(180, 320, x) * (1 - smooth(820, 980, x))
    return 820 - near * (820 - 230)


def terrain_h(x, y):
    y0 = ridge_start(x)
    rise = smooth(y0, y0 + 160, y)
    n = fbm(x / 260.0, y / 260.0, 3)
    top = 90 + 210 * n
    # Deccan traps: flat terraces with steep steps
    step = 32.0
    q = top / step
    terr = (math.floor(q) + smooth(0.75, 1.0, q - math.floor(q))) * step
    h = terr * rise
    # valleys cut by streams
    h *= 0.55 + 0.45 * smooth(0.15, 0.5, abs(math.sin(x / 210.0 + fbm(x / 400, y / 400, 9) * 3)))
    return max(0.0, h - 2)


def sahyadri(x0=-1900, x1=2100, y1=2300, nx=170, ny=70):
    """terraced heightfield with vertex colours: green slopes, rocky steps, darker crests."""
    bm = bmesh.new()
    col = bm.loops.layers.color.new("Col")
    ys = []
    # rows packed denser near the start of the ridge
    for j in range(ny + 1):
        t = j / ny
        ys.append(t ** 1.6)
    verts = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            ya = ridge_start(x) - 40
            y = ya + (y1 - ya) * ys[j]
            row.append(bm.verts.new((x, y, terrain_h(x, y))))
        verts.append(row)
    green = Vector((0.12, 0.20, 0.08))
    rock = Vector((0.26, 0.22, 0.18))
    crest = Vector((0.09, 0.14, 0.07))
    for j in range(ny):
        for i in range(nx):
            vs = (verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i])
            f = bm.faces.new(vs)
            f.normal_update()
            slope = 1 - abs(f.normal.z)
            for lp in f.loops:
                z = lp.vert.co.z
                c = green.lerp(rock, smooth(0.25, 0.55, slope)).lerp(crest, smooth(220, 300, z) * 0.6)
                k = 0.85 + 0.3 * _hash(int(lp.vert.co.x // 40), int(lp.vert.co.y // 40), 4)
                lp[col] = (c.x * k, c.y * k, c.z * k, 1.0)
    me = bpy.data.meshes.new("sahyadri")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("sahyadri_mat")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = 1.0
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    nt.links.new(vc.outputs["Color"], b.inputs["Base Color"])
    me.materials.append(m)
    ob = bpy.data.objects.new("sahyadri", me)
    C.link(ob)
    return ob


# ------------------------------------------------------------ wind farm ---
def turbine(name, loc, h=80.0, r=42.0, heading=200.0, f0=0, f1=1, seed=0, beacon=None):
    rnd = random.Random(seed)
    white = C.mat("turbine_white", "dcdfe3", rough=0.45)
    root = C.empty(name, loc, (0, 0, math.radians(heading)))
    C.cyl(name + "_tower", 2.2, 1.3, h, (0, 0, h / 2), white, parent=root, segs=12)
    C.box(name + "_nacelle", (3.0, 9.0, 3.4), (0, 0.8, h + 1.2), white, parent=root, bevel=0.6)
    hub = C.empty(name + "_hub", (0, -4.2, h + 1.2), parent=root)
    C.sphere(name + "_spinner", 1.6, (0, 0, 0), white, parent=hub, scale=(1, 1.4, 1))
    for k in range(3):
        a = k * 2 * math.pi / 3
        bl = C.empty(name + f"_b{k}", (0, 0, 0), (0, a, 0), parent=hub)
        C.box(name + f"_blade{k}", (2.4, 0.35, r), (0.5, -0.2, r / 2 + 1.2), white, parent=bl,
              rot=(0, math.radians(-2), 0))
        C.box(name + f"_tip{k}", (1.0, 0.3, r * 0.3), (0.3, -0.2, r * 0.88), white, parent=bl)
    # rotor: slow, steady, own phase (rotation about the rotor axis = local Y of the hub)
    rpm = rnd.uniform(11, 15)
    ph = rnd.uniform(0, 6.28)
    for f in (f0 - 1, f1 + 1):
        hub.rotation_euler = (0, ph + (f / 30.0) * rpm / 60.0 * 2 * math.pi, 0)
        hub.keyframe_insert("rotation_euler", frame=f)
    for fc in C._fcurves(hub.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    if beacon is not None:
        C.sphere(name + "_beacon", 0.9, (0, 3.5, h + 3.4), beacon, parent=root, segs=8, rings=5)
    return root


def beacon_mat(f0, f1):
    m = C.mat("aviation_red", "ff2a1a", emit="ff1a0a", strength=0.0, unique=True)
    for f in range(f0 - (f0 % 45), f1 + 46, 45):  # windfarms blink in sync: 0.5 s on, 1 s off
        C.emission_key(m, f, 120.0)
        C.emission_key(m, f + 14, 120.0)
        C.emission_key(m, f + 15, 0.0)
        C.emission_key(m, f + 44, 0.0)
    for fc in C._fcurves(m.node_tree.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    return m


def wind_farm(f0, f1, night=True):
    bm_ = beacon_mat(f0, f1) if night else None
    rnd = random.Random(21)
    out = []
    # along the first crest line, looking for high ground
    k = 0
    for x in list(range(-1100, 260, 120)) + list(range(330, 1000, 95)):
        y0 = ridge_start(x)
        best = max(((terrain_h(x, y), y) for y in range(int(y0 + 60), int(y0 + 420), 20)))
        hz, yy = best
        if hz < 60:
            continue
        xx = x + rnd.uniform(-25, 25)
        out.append(turbine(f"wt{k}", (xx, yy, terrain_h(xx, yy) - 1), h=rnd.uniform(72, 86),
                           heading=rnd.uniform(185, 215), f0=f0, f1=f1, seed=k, beacon=bm_))
        k += 1
    return out


# ------------------------------------------------------------- hill fort --
def hill_fort(center=(-760, 1020), f0=0, f1=1, night=True):
    cx, cy = center
    rock = C.mat("fort_scarp", "2c2a26", rough=1.0)
    # walls glow faintly warm at night (festival lighting on the ramparts), read from far away without lamps
    stone = C.mat("fort_stone", "6e665a", rough=0.95, emit="ffb070", strength=0.3 if night else 0.0)
    R, H = 170.0, 210.0
    # the fort hill: steep scarp, green shoulders, flat top (Raigad / Sinhagad silhouette)
    C.cyl("fort_hill_base", R * 1.9, R * 1.25, H * 0.55, (cx, cy, H * 0.275 - 2),
          C.mat("fort_slope", "1e3018", rough=1.0), segs=14, scale=(1.0, 0.75, 1))
    C.cyl("fort_hill_scarp", R * 1.05, R, H * 0.47, (cx, cy, H * 0.55 + H * 0.235 - 4), rock, segs=16,
          scale=(1.0, 0.72, 1))
    top = H - 6
    n = 22
    pts = [(cx + R * 0.98 * math.cos(2 * math.pi * i / n), cy + R * 0.72 * 0.98 * math.sin(2 * math.pi * i / n))
           for i in range(n)]
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        L = math.dist(a, b)
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        C.box(f"fort_wall{i}", (L, 4.0, 11.0), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, top + 5.5), stone,
              rot=(0, 0, ang))
        # crenellations (merlons) along the parapet
        for m in range(int(L / 5)):
            t = (m + 0.5) / int(L / 5)
            C.box(f"fort_mer{i}_{m}", (2.2, 4.2, 2.0), (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t,
                  top + 12), stone, rot=(0, 0, ang))
        C.cyl(f"fort_bastion{i}", 7.5, 8.5, 15.0, (a[0], a[1], top + 7.5), stone, segs=12)
    # main gate (Maha Darwaja) facing the plains, with an arch
    gx, gy = cx + 10, cy - R * 0.72 * 0.98
    C.box("fort_gate", (16, 6, 18), (gx, gy, top + 9), stone)
    C.box("fort_arch", (6, 6.4, 9), (gx, gy, top + 4.5), C.mat("arch_dark", "141210", rough=1.0))
    # inner buildings: a temple, a granary, the palace ruins
    C.box("fort_palace", (40, 22, 10), (cx - 40, cy + 20, top + 5), stone)
    C.box("fort_granary", (26, 16, 8), (cx + 55, cy - 10, top + 4), stone)
    C.cyl("fort_temple", 6, 1.0, 16, (cx + 10, cy + 30, top + 8), C.mat("fort_temple_white", "d8d2c4", rough=0.8,
          emit="ffd8a0", strength=0.15 if night else 0.0), segs=8)
    decor.bhagwa("fort_flag", (cx + 10, cy - 30, top), h=24, size=9.0, f0=f0, f1=f1, seed=99, heading=0)


# --------------------------------------------------------- dam + lakes ---
def water_mat(name="water", col="0c1a2c"):
    return C.mat(name, col, rough=0.06, spec=0.8)


def reservoir(night=True):
    # dam wall closing a valley between two mesas, lit crest road
    y = 640.0
    x0, x1 = -260.0, 330.0
    concrete = C.mat("dam_concrete", "8a877e", rough=0.85)
    H = 34.0
    C.box("dam_wall", (x1 - x0, 14, H), ((x0 + x1) / 2, y, H / 2), concrete)
    C.box("dam_slope", (x1 - x0, 22, H * 0.5), ((x0 + x1) / 2, y - 12, H * 0.25), concrete,
          rot=(math.radians(-25), 0, 0))
    # spillway gates (radial gates between piers)
    for k in range(14):
        x = -30 + k * 9.0
        C.box(f"dam_pier{k}", (2.2, 18, H + 5), (x, y - 2, (H + 5) / 2), concrete)
        if k < 13:
            C.box(f"dam_gate{k}", (6.6, 1.0, 7.0), (x + 4.5, y - 9.8, H - 5), C.mat("gate_steel", "3c4a56",
                  rough=0.5, metal=0.6))
    C.box("dam_bridge", (130, 8, 1.2), (28, y - 2, H + 5.6), concrete)
    # lamps along the crest
    lamp = C.mat("dam_lamp", "ffd08a", emit="ffb050", strength=60.0 if night else 0.0)
    for k in range(int((x1 - x0) / 18)):
        x = x0 + 8 + k * 18
        C.box(f"dam_lp{k}", (0.3, 0.3, 6), (x, y - 6.5, H + 3), concrete)
        C.sphere(f"dam_lb{k}", 0.7, (x, y - 7.2, H + 6.2), lamp, segs=8, rings=5)
    # the reservoir behind it, nearly brim full after the monsoon
    C.ground_plane("reservoir", 1500, 700, ((x0 + x1) / 2 + 100, y + 360, H - 3.5), water_mat())
    # a lower natural lake in the valley east of the dam (seen from the aerials)
    lk = C.cyl("lake_east", 120, 120, 0.4, (520, 330, 0.25), water_mat(), segs=28, scale=(1.6, 0.8, 1))
    return lk


# ---------------------------------------------------------------- fields --
def sugarcane(name, x0, y0, w, d, h=2.8, row=1.3, seed=0):
    """dense cane rows: one row object + an array modifier (cheap)."""
    rnd = random.Random(seed)
    m = C.mat(f"cane{seed % 3}", ("3f6a28", "47732c", "3a6426")[seed % 3], rough=0.85)
    top = C.mat("cane_tassel", "5a7a3a", rough=0.9)
    r = C.box(name, (w, row * 0.93, h), (x0 + w / 2, y0, h / 2), m)
    md = r.modifiers.new("rows", "ARRAY")
    md.use_relative_offset = False
    md.use_constant_offset = True
    md.constant_offset_displace = (0, row, 0)
    md.count = max(1, int(d / row))
    t = C.box(name + "_tops", (w, row * 0.7, 0.25), (x0 + w / 2, y0, h + 0.1 + rnd.uniform(0, 0.1)), top)
    md2 = t.modifiers.new("rows", "ARRAY")
    md2.use_relative_offset = False
    md2.use_constant_offset = True
    md2.constant_offset_displace = (0, row, 0)
    md2.count = md.count
    return r


def cane_country():
    patches = [(-118, 128, 90, 70), (-20, 125, 75, 80), (62, 125, 85, 60), (-200, 220, 150, 90),
               (-40, 225, 160, 110), (140, 215, 110, 90), (-140, 345, 170, 100), (60, 360, 160, 120),
               (130, 15, 100, 60)]
    for i, (x, y, w, d) in enumerate(patches):
        sugarcane(f"cane{i}", x, y, w, d, seed=i)
    # field bunds / dirt farm roads between patches
    road = C.mat("farm_road", "6e5a40", rough=1.0)
    C.ground_plane("farmroad_n", 6, 420, (90, 320, 0.02), road)
    C.ground_plane("farmroad_e", 600, 5, (-20, 206, 0.02), road)


def orange_tree_collection():
    if "orange_tree" in bpy.data.collections:
        return bpy.data.collections["orange_tree"]
    col = bpy.data.collections.new("orange_tree")
    prev = C._ACTIVE[0]
    C.set_coll(col)
    C.cyl("ot_trunk", 0.12, 0.09, 1.0, (0, 0, 0.5), C.mat("trunk_4a3424", "4a3424", rough=0.9), segs=6)
    C.sphere("ot_crown", 1.5, (0, 0, 1.9), C.mat("orange_leaf", "234a1e", rough=0.8), segs=10, rings=7,
             scale=(1, 1, 0.85))
    om = C.mat("orange_fruit", "f2861a", rough=0.5)
    rnd = random.Random(2)
    for k in range(14):
        a, e = rnd.uniform(0, 6.28), rnd.uniform(-0.6, 0.7)
        C.sphere(f"ot_o{k}", 0.13, (1.45 * math.cos(a) * math.cos(e), 1.45 * math.sin(a) * math.cos(e),
                 1.9 + 1.25 * math.sin(e)), om, segs=6, rings=4)
    C.set_coll(prev)
    return col


def orchard(name, x0, y0, nx, ny, sp=6.0, seed=0):
    col = orange_tree_collection()
    rnd = random.Random(seed)
    for i in range(nx):
        for j in range(ny):
            e = bpy.data.objects.new(f"{name}_{i}_{j}", None)
            e.instance_type = "COLLECTION"
            e.instance_collection = col
            e.location = (x0 + i * sp + rnd.uniform(-0.4, 0.4), y0 + j * sp + rnd.uniform(-0.4, 0.4), 0)
            s = rnd.uniform(0.85, 1.15)
            e.scale = (s, s, s)
            e.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
            C.link(e)
    C.ground_plane(name + "_soil", nx * sp + 4, ny * sp + 4, (x0 + (nx - 1) * sp / 2, y0 + (ny - 1) * sp / 2, 0.015),
                   C.mat("orchard_soil", "5a4630", rough=1.0))


# --------------------------------------------------------------- village --
WALLS = ("e6dcc4", "d8b98a", "c9d6dc", "e8d2a8", "b8c4a0", "e2c9b0")


def house(name, loc, w, d, h, rot, night=True, seed=0, lit=True):
    rnd = random.Random(seed)
    root = C.empty(name, loc, (0, 0, math.radians(rot)))
    wm = C.mat("vwall_" + WALLS[seed % len(WALLS)], WALLS[seed % len(WALLS)], rough=0.9)
    C.box(name + "_walls", (w, d, h), (0, 0, h / 2), wm, parent=root)
    C.box(name + "_plinth", (w + 0.3, d + 0.3, 0.4), (0, 0, 0.2), C.mat("vplinth", "6a5a48", rough=0.9), parent=root)
    # Mangalore-tile gable roof (a prism) with overhang
    bm = bmesh.new()
    ow, od, rh = w / 2 + 0.5, d / 2 + 0.45, h * 0.55 + 0.4
    v = [bm.verts.new(p) for p in ((-ow, -od, h), (ow, -od, h), (ow, 0, h + rh), (-ow, 0, h + rh),
                                    (-ow, od, h), (ow, od, h))]
    bm.faces.new((v[0], v[1], v[2], v[3]))
    bm.faces.new((v[3], v[2], v[5], v[4]))
    bm.faces.new((v[0], v[3], v[4]))
    bm.faces.new((v[1], v[5], v[2]))
    me = bpy.data.meshes.new(name + "_roof")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(C.mat("mangalore_tile", ("a8442a", "b04a2a", "983c26")[seed % 3], rough=0.8))
    ro = bpy.data.objects.new(name + "_roof", me)
    C.link(ro)
    ro.parent = root
    ro.modifiers.new("solid", "SOLIDIFY").thickness = 0.12
    # door + windows (warm light inside on some houses at night)
    C.box(name + "_door", (0.9, 0.06, 1.9), (0, -d / 2 - 0.02, 1.15), C.mat("vdoor", "5a3a22", rough=0.7),
          parent=root)
    on = night and lit and rnd.random() < 0.65
    wmat = C.mat("vwin_on" if on else "vwin_off", "ffc070" if on else "202428",
                 emit="ffb050" if on else None, strength=6.0 if on else 0.0)
    for sx in (-w / 2 + 0.9, w / 2 - 0.9):
        C.box(name + f"_win{sx}", (0.7, 0.06, 0.75), (sx, -d / 2 - 0.02, 1.6), wmat, parent=root)
    if rnd.random() < 0.4:  # verandah posts (osari)
        for sx in (-w / 2 + 0.3, w / 2 - 0.3):
            C.cyl(name + f"_post{sx}", 0.08, 0.08, h, (sx, -d / 2 - 1.0, h / 2), C.mat("vpost", "6a4a2a"),
                  parent=root, segs=6)
        C.box(name + "_osari", (w, 1.3, 0.1), (0, -d / 2 - 0.65, h - 0.05), C.mat("mangalore_tile", "a8442a"),
              parent=root, rot=(math.radians(-12), 0, 0))
    return root


def village_temple(name, loc, rot=0.0, f0=0, f1=1, night=True):
    root = C.empty(name, loc, (0, 0, math.radians(rot)))
    white = C.mat("temple_white", "efe9dc", rough=0.8)
    saff = C.mat("temple_saff", "e8781a", rough=0.8)
    C.box(name + "_plinth", (7, 7, 1.0), (0, 0, 0.5), C.mat("temple_stone", "8a8070", rough=0.9), parent=root)
    C.box(name + "_garbha", (4.2, 4.2, 3.6), (0, 0.4, 2.8), white, parent=root)
    C.box(name + "_mandap", (5.6, 2.6, 0.3), (0, -2.6, 4.2), white, parent=root)
    for sx in (-2.5, 2.5):
        C.cyl(name + f"_col{sx}", 0.18, 0.18, 3.2, (sx, -3.6, 2.6), white, parent=root, segs=8)
    # stepped shikhara (curvilinear spire) + kalash
    for k in range(6):
        s = 4.0 - k * 0.6
        C.box(name + f"_sh{k}", (s, s, 1.0), (0, 0.4, 5.1 + k * 0.95), white if k % 2 == 0 else saff, parent=root,
              bevel=0.15)
    C.sphere(name + "_amalaka", 0.7, (0, 0.4, 11.0), white, parent=root, scale=(1, 1, 0.5))
    C.cyl(name + "_kalash", 0.25, 0.08, 0.9, (0, 0.4, 11.6), C.mat("brass", "caa349", rough=0.3, metal=0.9),
          parent=root, segs=8)
    decor.bhagwa(name + "_flag", (0.8, 0.4, 11.2), h=3.5, size=1.3, f0=f0, f1=f1, seed=7)
    return root


def banyan_par(name, loc):
    """village banyan with a round stone platform (par / ota): the gathering place."""
    x, y = loc
    C.cyl(name + "_ota", 4.0, 4.2, 0.8, (x, y, 0.4), C.mat("ota_stone", "8e8574", rough=0.9), segs=18)
    tm = C.mat("trunk_4a3424", "4a3424", rough=0.9)
    C.cyl(name + "_trunk", 1.1, 0.8, 6.0, (x, y, 3.8), tm, segs=10)
    lm = C.mat("leaf_263f22", "263f22", rough=0.85)
    rnd = random.Random(hash(name) & 0xFFFF)
    for i in range(9):
        a = i * 0.7
        rr = rnd.uniform(2, 6.5)
        C.sphere(name + f"_c{i}", rnd.uniform(3.5, 5.0), (x + rr * math.cos(a), y + rr * math.sin(a),
                 8.0 + rnd.uniform(-1, 1.5)), lm, segs=10, rings=7, scale=(1, 1, 0.6))
    for i in range(6):  # aerial roots
        a = i * 1.05
        C.cyl(name + f"_root{i}", 0.08, 0.08, 6.0, (x + 5 * math.cos(a), y + 5 * math.sin(a), 3.5), tm, segs=5)


def village(name, center, n=26, spread=60, rot=0.0, f0=0, f1=1, night=True, seed=0, temple=True):
    rnd = random.Random(seed)
    cx, cy = center
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    road = C.mat("village_road", "7a6448", rough=1.0)
    C.ground_plane(name + "_road", spread * 2.4, 6, (cx, cy, 0.02), road)
    placed = []
    for i in range(n):
        for _ in range(20):
            u = rnd.uniform(-spread, spread)
            v = rnd.choice((-1, 1)) * rnd.uniform(6, spread * 0.55)
            x, y = cx + u * ca - v * sa, cy + u * sa + v * ca
            if all(math.dist((x, y), p) > 11 for p in placed):
                break
        placed.append((x, y))
        w, d = rnd.uniform(6, 10), rnd.uniform(5, 8)
        face = rot + (180 if v > 0 else 0) + rnd.uniform(-8, 8)  # houses face the village road
        house(f"{name}_h{i}", (x, y, 0), w, d, rnd.uniform(2.8, 3.6), face, night=night, seed=seed * 31 + i)
    if temple:
        village_temple(name + "_temple", (cx + 14 * ca, cy + 14 * sa + 14, 0), rot + 180, f0, f1, night)
        banyan_par(name + "_banyan", (cx - 18 * ca, cy - 18 * sa - 14))
    if night:
        for k in range(3):
            u = -spread * 0.7 + k * spread * 0.7
            C.sphere(f"{name}_slb{k}", 0.25, (cx + u * ca, cy + u * sa, 6.0),
                     C.mat("sodium_1", "ffd08a", emit="ffb050", strength=25.0))
    # a tractor and a bullock cart parked in the lanes
    tractor(name + "_tractor", (cx + 30 * ca + 8 * sa, cy + 30 * sa - 8 * ca, 0), rot + 90, trolley=True)
    bullock_cart(name + "_cart", (cx - 30 * ca - 9 * sa, cy - 30 * sa + 9 * ca, 0), rot - 90)


# ------------------------------------------------- tractor / bullock cart --
def tractor(name, loc=(0, 0, 0), heading=0.0, trolley=True, cane=True):
    """front = +Y.  Returns root."""
    root = C.empty(name, loc, (0, 0, math.radians(heading)))
    red = C.mat("tractor_red", "c0261c", rough=0.45, coat=0.3)
    blk = C.mat("tyre", "151515", rough=0.7)
    C.box(name + "_bonnet", (0.9, 1.7, 0.85), (0, 1.0, 1.15), red, parent=root, bevel=0.08)
    C.box(name + "_grille", (0.8, 0.05, 0.6), (0, 1.86, 1.1), C.mat("chassis", "242426"), parent=root)
    C.box(name + "_seat", (0.5, 0.5, 0.3), (0, -0.4, 1.4), blk, parent=root)
    C.cyl(name + "_steer", 0.18, 0.18, 0.04, (0, 0.05, 1.75), blk, parent=root, rot=(math.radians(60), 0, 0))
    C.box(name + "_fender", (2.0, 1.2, 0.12), (0, -0.55, 1.6), red, parent=root)
    C.cyl(name + "_exhaust", 0.05, 0.05, 1.0, (0.3, 1.5, 1.9), C.mat("chrome", "d8d8dc", rough=0.15, metal=1.0),
          parent=root, segs=8)
    for sx in (-0.85, 0.85):
        C.cyl(name + f"_rw{sx}", 0.72, 0.72, 0.42, (sx, -0.55, 0.72), blk, parent=root, rot=(0, math.pi / 2, 0),
              segs=16)
        C.cyl(name + f"_fw{sx}", 0.4, 0.4, 0.22, (sx * 0.75, 1.45, 0.4), blk, parent=root,
              rot=(0, math.pi / 2, 0), segs=12)
    if trolley:
        tr = C.empty(name + "_trolley", (0, -3.9, 0), parent=root)
        C.box(name + "_tbed", (2.1, 3.6, 0.9), (0, 0, 1.25), C.mat("trolley_green", "2f6a3a", rough=0.6),
              parent=tr)
        C.box(name + "_tbar", (0.1, 1.2, 0.1), (0, 2.2, 0.8), blk, parent=tr)
        for sx in (-0.95, 0.95):
            C.cyl(name + f"_tw{sx}", 0.5, 0.5, 0.3, (sx, 0, 0.5), blk, parent=tr, rot=(0, math.pi / 2, 0), segs=12)
        if cane:  # load of sugarcane
            cm = C.mat("cane_stalk", "7a8a3a", rough=0.8)
            C.box(name + "_load", (2.3, 5.2, 1.6), (0, -0.2, 2.5), cm, parent=tr, bevel=0.3)
            C.box(name + "_leaves", (2.4, 1.0, 1.0), (0, 2.1, 3.0), C.mat("cane1", "47732c"), parent=tr, bevel=0.3)
    return root


def bullock_cart(name, loc=(0, 0, 0), heading=0.0, load=True):
    root = C.empty(name, loc, (0, 0, math.radians(heading)))
    wood = C.mat("cart_wood", "7a5232", rough=0.85)
    C.box(name + "_bed", (1.5, 2.8, 0.12), (0, -0.4, 1.1), wood, parent=root)
    for sx in (-0.72, 0.72):
        C.box(name + f"_rail{sx}", (0.08, 2.8, 0.5), (sx, -0.4, 1.4), wood, parent=root)
        C.cyl(name + f"_wheel{sx}", 0.75, 0.75, 0.12, (sx + 0.12 * (1 if sx > 0 else -1), -0.4, 0.75),
              C.mat("cart_wheel", "5a3a22", rough=0.8), parent=root, rot=(0, math.pi / 2, 0), segs=14)
    C.box(name + "_yoke_pole", (0.12, 2.6, 0.12), (0, 2.1, 1.0), wood, parent=root)
    C.box(name + "_yoke", (1.9, 0.14, 0.14), (0, 3.3, 1.15), wood, parent=root)
    if load:
        C.box(name + "_hay", (1.5, 2.6, 0.9), (0, -0.4, 1.6), C.mat("hay", "c8a85a", rough=0.95), parent=root,
              bevel=0.25)
    ox = C.mat("bullock_white", "e8e2d6", rough=0.8)
    for sx in (-0.55, 0.55):  # a pair of Khillari bullocks
        b = C.empty(name + f"_ox{sx}", (sx, 4.0, 0), parent=root)
        C.box(name + f"_oxbody{sx}", (0.55, 1.6, 0.7), (0, 0, 1.15), ox, parent=b, bevel=0.2)
        C.sphere(name + f"_oxhump{sx}", 0.25, (0, -0.55, 1.55), ox, parent=b)
        C.box(name + f"_oxhead{sx}", (0.32, 0.5, 0.35), (0, 0.95, 1.35), ox, parent=b, bevel=0.1)
        for hx in (-0.12, 0.12):
            C.cyl(name + f"_horn{sx}{hx}", 0.03, 0.01, 0.45, (hx, 1.0, 1.7), C.mat("horn_saffron", "e07a1a"),
                  parent=b, rot=(math.radians(-20), math.radians(hx * 120), 0), segs=5)
        for lx, ly in ((-0.18, 0.6), (0.18, 0.6), (-0.18, -0.6), (0.18, -0.6)):
            C.cyl(name + f"_leg{sx}{lx}{ly}", 0.06, 0.05, 0.8, (lx, ly, 0.4), ox, parent=b, segs=6)
    return root


# ------------------------------------------------ waterfall / stream -----
def waterfall(name, x, width=11.0, f0=0, f1=1):
    """a vertical monsoon fall over a basalt cliff at the foot of the escarpment, with a plunge pool."""
    y0 = ridge_start(x)
    H = 62.0
    rock = C.mat("basalt", "8a8274", rough=1.0)
    moss = C.mat("moss", "3c5a2c", rough=1.0)
    C.box(name + "_cliff", (90, 50, H), (x, y0 + 30, H / 2), rock)
    C.box(name + "_ledge", (96, 54, 6), (x, y0 + 31, H + 1), C.mat("fort_slope", "1e3018", rough=1.0))
    for k in range(5):  # broken basalt columns along the face
        C.box(name + f"_col{k}", (8 + k % 3 * 3, 6, H * (0.6 + 0.08 * k)), (x - 38 + k * 18, y0 + 4.5,
              H * (0.3 + 0.04 * k)), rock)
    wm = _soft("waterfall", "dce6f0", 0.9, emit="cfe0ff", strength=0.25)
    # tapered ribbons: narrow at the lip, spreading as they fall
    for k, (dx, w, hk) in enumerate(((0.0, 0.7, 1.0), (width * 0.5, 0.35, 0.95), (-width * 0.6, 0.28, 0.9),
                                     (width * 1.1, 0.2, 0.8), (-width * 1.2, 0.15, 0.75))):
        h = H * hk
        C.cyl(name + f"_fall{k}", width * w * 0.6, width * w * 0.25, h, (x + dx, y0 + 3.5, H - h / 2), wm,
              segs=10, scale=(1.0, 0.12, 1.0))
    for k in range(7):  # moss / monsoon greenery on the basalt
        C.box(name + f"_moss{k}", (rnd_w := 10 + k * 3, 2.0, 3.0), (x - 40 + k * 13, y0 + 4.2, 8 + (k * 17 % 40)),
              moss)
    spray = _soft("spray", "c8d4e0", 0.5, emit="cfe0ff", strength=0.15)
    for k in range(3):
        C.sphere(name + f"_spray{k}", 1.0, (x + (k - 1) * 6, y0 - 1, 2 + k), spray, scale=(6, 3, 3), segs=10,
                 rings=7)
    y = y0 - 8
    C.cyl(name + "_pool", width * 2.6, width * 2.6, 0.3, (x, y, 0.1), water_mat(), segs=20)
    for k in range(6):
        C.sphere(name + f"_rock{k}", 2.2, (x + (k - 2.5) * 3.5, y - 6 - (k % 2) * 4, 0.6),
                 C.mat("river_rock", "4a4640", rough=1.0), scale=(1.2, 1, 0.5), segs=8, rings=5)


def stream(name, pts, width=7.0):
    wm = water_mat("stream_water", "102438")
    bank = C.mat("river_rock", "4a4640", rough=1.0)
    rnd = random.Random(5)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        L = math.dist(a, b)
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        C.box(f"{name}{i}", (L + width * 0.6, width, 0.05), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.0), wm,
              rot=(0, 0, ang))
        for k in range(int(L / 6)):
            t = rnd.random()
            side = rnd.choice((-1, 1))
            px = a[0] + (b[0] - a[0]) * t - math.sin(ang) * side * width * 0.55
            py = a[1] + (b[1] - a[1]) * t + math.cos(ang) * side * width * 0.55
            C.sphere(f"{name}_r{i}_{k}", rnd.uniform(0.5, 1.4), (px, py, 0.2), bank, scale=(1.3, 1, 0.55), segs=7,
                     rings=4)


def bridge(name, x, width=14.0):
    """parapets + railing where the highway crosses the stream."""
    pm = C.mat("parapet", "e8e6e0", rough=0.8)
    bm_ = C.mat("parapet_black", "1a1a1a", rough=0.8)
    for sy in (-5.6, 5.6):
        C.box(f"{name}_par{sy}", (width, 0.35, 0.9), (x, sy, 0.45), pm)
        for k in range(int(width / 1.0)):
            if k % 2:
                C.box(f"{name}_str{sy}_{k}", (0.5, 0.37, 0.9), (x - width / 2 + 0.5 + k * 1.0, sy, 0.45), bm_)
        for ex in (-width / 2, width / 2):
            C.box(f"{name}_end{sy}{ex}", (0.7, 0.7, 1.4), (x + ex, sy, 0.7), pm)


# ------------------------------------------------------- highway dhaba ---
def highway_dhaba(name, loc, night=True):
    """roadside dhaba with Marathi board, charpais, lights; trucks park beside it."""
    x, y = loc
    root = C.empty(name, (x, y, 0))
    wall = C.mat("dhaba_wall2", "e9d6a8", rough=0.9)
    C.box(name + "_hall", (14, 8, 3.6), (0, 3, 1.8), wall, parent=root)
    C.box(name + "_roof", (16, 12, 0.25), (0, 1.2, 3.8), C.mat("tin_green", "2f6a4a", rough=0.5, metal=0.4),
          parent=root, rot=(math.radians(4), 0, 0))
    for sx in (-7.5, -2.5, 2.5, 7.5):
        C.cyl(name + f"_post{sx}", 0.1, 0.1, 3.6, (sx, -4.4, 1.8), C.mat("vpost", "6a4a2a"), parent=root, segs=6)
    C.decal(name + "_board", "sign_hwdhaba.png", 10, 2.1, (0, -4.9, 5.0), parent=root, alpha=False,
            emit=0.6 if night else 0.0)
    C.box(name + "_boardback", (10.2, 0.1, 2.3), (0, -4.8, 5.0), C.mat("stall_wood", "8a5a32"), parent=root)
    rope = C.mat("charpai_rope", "d8c8a0", rough=0.9)
    wood = C.mat("stall_wood", "8a5a32", rough=0.85)
    for k, (cx_, cy_) in enumerate(((-5, -2.4), (-1.5, -2.2), (2.2, -2.6), (5.5, -2.0))):
        C.box(name + f"_charpai{k}", (1.9, 0.95, 0.08), (cx_, cy_, 0.5), rope, parent=root)
        for lx in (-0.9, 0.9):
            for ly in (-0.42, 0.42):
                C.box(name + f"_cl{k}{lx}{ly}", (0.07, 0.07, 0.5), (cx_ + lx, cy_ + ly, 0.25), wood, parent=root)
    decor.string_lights(name + "_bulbs", (x - 8, y - 4.6, 3.4), (x + 8, y - 4.6, 3.4), spacing=0.45, sag=0.25,
                        on=night)
    if night:
        for k in range(4):
            C.box(name + f"_win{k}", (1.4, 0.06, 1.0), (-5 + k * 3.3, -1.02, 2.0), C.mat("vwin_on", "ffc070",
                  emit="ffb050", strength=6.0), parent=root)
    return root


# --------------------------------------------------------- clouds / mist --
def _soft(name, color, alpha, emit=None, strength=0.0):
    m = C.mat(name, color, rough=1.0, unique=True, emit=emit, strength=strength)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.6
    nt.links.new(inv.outputs[0], pw.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = alpha
    nt.links.new(pw.outputs[0], mul.inputs[0])
    nt.links.new(mul.outputs[0], b.inputs["Alpha"])
    return m


def clouds(night=True, f0=0, f1=1):
    """monsoon cumulus banks over the ghats (drifting slowly) + valley mist."""
    rnd = random.Random(8)
    if night:
        cm = _soft("cloud_n", "3a4668", 0.85, emit="2a3658", strength=0.3)
    else:
        cm = _soft("cloud_d", "f2e2d6", 0.9, emit="ffc8a0", strength=0.25)
    for k in range(16):
        x, y = rnd.uniform(-1500, 1800), rnd.uniform(1500, 2300)
        z = rnd.uniform(420, 650)
        root = C.empty(f"cloud{k}", (x, y, z))
        for p in range(5):
            C.sphere(f"cloud{k}_{p}", rnd.uniform(90, 160), (rnd.uniform(-180, 180), rnd.uniform(-60, 60),
                     rnd.uniform(-20, 60)), cm, parent=root, scale=(1.6, 1.0, 0.55), segs=12, rings=8)
        C.key_loc(root, f0, (x, y, z))
        C.key_loc(root, f1, (x + (f1 - f0) / 30.0 * 3.0, y, z))
    mm = _soft("mist", "c8d2e0" if not night else "56627e", 0.55 if not night else 0.35)
    for k in range(14):  # mist hanging in the valleys at the foot of the ghats
        x = rnd.uniform(-1200, 1100)
        y = ridge_start(x) + rnd.uniform(30, 220)
        C.sphere(f"mist{k}", 1.0, (x, y, rnd.uniform(25, 60)), mm, scale=(rnd.uniform(140, 260), 45, 14), segs=12,
                 rings=8)


# ------------------------------------------------------------------ build --
def build(f0=0, f1=1, night=True):
    sahyadri()
    wind_farm(f0, f1, night)
    hill_fort(f0=f0, f1=f1, night=night)
    reservoir(night)
    cane_country()
    orchard("orchard_w", -330, 40, 26, 30, seed=1)
    orchard("orchard_e", 700, -260, 22, 18, seed=2)
    # villages: north at the foot of the ghats, two south across the fields
    village("vil_n", (215, 150), n=28, spread=55, rot=20, f0=f0, f1=f1, night=night, seed=1)
    village("vil_s", (-130, -290), n=22, spread=50, rot=-8, f0=f0, f1=f1, night=night, seed=2)
    village("vil_se", (340, -330), n=16, spread=40, rot=12, f0=f0, f1=f1, night=night, seed=3, temple=False)
    # the highway ghat section: waterfall off the escarpment, stream under a bridge, a dhaba
    wx = 430
    waterfall("falls", wx, f0=f0, f1=f1)
    stream("stream", [(wx, ridge_start(wx) - 10), (wx - 10, 60), (wx + 4, 20), (wx, -20), (wx + 30, -160),
                      (wx + 10, -400)])
    bridge("bridge", wx)
    highway_dhaba("hw_dhaba", (505, 24), night)
    if not night:  # night depth comes from the haze; translucent cloud banks are kept for the dawn shots
        clouds(night, f0, f1)
