"""All 14 shots on the shared master scene (see production/SHOT_LIST.md).

Frames are GLOBAL video frames (t * 30). Each shot function receives the assembled
scene dict ``S`` and the camera, and returns a dict:
    f0, f1      inclusive frame range
    per_frame   callable(f) run before each frame renders
    anchors     {card_id: callable(f) -> world point} for Remotion leader lines
"""
import math
import bmesh
import bpy
from mathutils import Vector
from . import geo, lighting, machinery, materials
from .city import (DECK_Z, DECK_HALF_L, DECK_HALF_W, NEW_DECK_SITE, ring_z, build_new_deck)
from .shotkit import CamPath, Dust, f_of, smooth, ease_in, ease_out, lerp
from .vehicles import Traffic

M = None
SITE = NEW_DECK_SITE
ROWS = 6
ROW_L = 2 * DECK_HALF_L / ROWS


# ----------------------------------------------------------------- helpers
def _state(scene, f, plan):
    """plan: list of (f_start, f_end, A, B). Applies blended state for frame f."""
    for a, b, sa, sb in plan:
        if a <= f <= b:
            t = smooth((f - a) / max(1, b - a)) if sb else 0.0
            lighting.apply_state(scene, sa, sb, t)
            return
    lighting.apply_state(scene, plan[-1][3] or plan[-1][2])


def _fade_mat(mat, alpha):
    nt = mat.node_tree
    for n in nt.nodes:
        if n.type == "MIX_SHADER":
            n.inputs[0].default_value = alpha


def _hl_strip(name, y0, y1, width=31.0, mat=None, x=0.0, z_off=0.09):
    n = int(abs(y1 - y0) / 3) + 2
    pts = [(x, y0 + (y1 - y0) * i / (n - 1), ring_z(y0 + (y1 - y0) * i / (n - 1)) + z_off) for i in range(n)]
    return geo.strip(name, pts, width, mat, geo.collection("FX"))


def _traffic(S, f0, f1, near, plan="open", radius=450.0):
    """Bake all traffic groups for the shot. plan: open | closed | reopen(t)."""
    tr = S["traffic"]
    if plan == "open":
        for t in tr.values():
            t.bake(f0, f1, near=near, radius=radius)
        return
    if plan == "closing":      # Friday 23:00 - nothing new enters the bridge zone after 21.3 s
        tr["ring"].bake(f0, f1, near=near, radius=radius, zone=(-40, 40), allow=lambda te: te < 21.3)
        tr["cross"].bake(f0, f1, near=near, radius=radius, zone=(-170, 170), allow=lambda te: False)
        # frontage roads close at the junction too: the carriers cross them from 25.1 s
        tr["front"].bake(f0, f1, near=near, radius=radius, zone=(-45, 45), allow=lambda te: te < 20.0)
        return
    if plan == "closed":
        tr["ring"].bake(f0, f1, near=near, radius=radius, zone=(-320, 320), allow=lambda te: False)
        tr["cross"].bake(f0, f1, near=near, radius=radius, zone=(-170, 170), allow=lambda te: False)
        tr["front"].bake(f0, f1, near=near, radius=radius, zone=(-45, 45), allow=lambda te: False)
        return
    if isinstance(plan, tuple) and plan[0] == "reopen":
        t_open = plan[1]
        tr["ring"].bake(f0, f1, near=near, radius=radius, zone=(-60, 60), allow=lambda te: te > t_open)
        tr["cross"].bake(f0, f1, near=near, radius=radius)
        tr["front"].bake(f0, f1, near=near, radius=radius)


def _eyes(path, f0, f1):
    return [path.at(f)[0] for f in range(f0, f1 + 1, 15)]


def _setup_cam(cam, path, f0, f1):
    path.bake(cam, f0, f1)
    return _eyes(path, f0, f1)


def _hide_site_cars(S):
    for ob in S["parked"]:
        if 66 <= ob.location.x <= 112 and 28 <= ob.location.y <= 100:
            ob.hide_render = True


def _clear_corridor(S):
    """Parked cars the carriers would drive through (lot edge along the cross road)."""
    for ob in S["parked"]:
        if 36 <= ob.location.x <= 145 and ob.location.y < 34:
            ob.hide_render = True


def _old_deck(S):
    return {ob.name: ob for ob in S["old_deck"]}


def _piece(S, i, j):
    return bpy.data.objects[f"OldDeck_{i}{j}"]


def _piece_home(i, j):
    x = -DECK_HALF_W / 2 if i == 0 else DECK_HALF_W / 2
    y = -DECK_HALF_L + ROW_L * (j + 0.5)
    return Vector((x, y, DECK_Z))


def _carriers(S, n=2, with_frames=True):
    c = geo.collection("Construction")
    out = []
    for k in range(n):
        car = machinery.carrier(f"Carrier{k}", M, c, frame_h=None if with_frames else 0.0)
        car.rotation_euler = (0, 0, math.pi / 2)
        out.append(car)
    return out


def _place_carrier(car, x, y=0.0, z=0.0, travelled=0.0):
    car.location = (x, y, z)
    machinery.spin_wheels(car, travelled, steer=math.pi / 2)


def _barriers(c, split=False):
    """Road-closed barriers with flashing beacons at both ends of the bridge zone.
    split=True: the ring-road (deck) barriers become their own object, so they can be raised
    on cue; returns (others, ring)."""
    bm = bmesh.new()
    rb = bmesh.new() if split else bm
    for y in (-46.0, 46.0):
        for k in range(8):
            x = -15 + k * 4.2
            geo.add_box(rb, (x, y, ring_z(y) + 0.5), (3.6, 0.5, 1.0), 0)
            geo.add_box(rb, (x, y, ring_z(y) + 1.15), (0.3, 0.3, 0.3), 1)
    for x in (-40.0, 150.0):
        for k in range(6):
            y = -12 + k * 4.8
            geo.add_box(bm, (x, y, 0.5), (0.5, 3.6, 1.0), 0)
            geo.add_box(bm, (x, y, 1.15), (0.3, 0.3, 0.3), 1)
    for xc in (-25.75, 25.75):                      # frontage roads, both sides of the junction
        for y in (-46.0, 46.0):
            for k in range(4):
                x = xc - 6.0 + k * 4.0
                geo.add_box(bm, (x, y, 0.5), (3.4, 0.5, 1.0), 0)
                geo.add_box(bm, (x, y, 1.15), (0.3, 0.3, 0.3), 1)
    others = geo.obj_from_bm("Barriers", bm, [M["orange"], M["beacon"]], c)
    if split:
        return others, geo.obj_from_bm("BarriersRing", rb, [M["orange"], M["beacon"]], c)
    return others


def _night_worklights(c, extra=()):
    lights = []
    for i, (x, y, h) in enumerate(((-21, -15, 3.2), (-21, 15, 3.2), (33, -32, 3.2), (33, 32, 3.2)) + tuple(extra)):
        m = machinery.flood_mast(f"Mast{i}", M, c, h=h)
        m.location = (x, y, 0.15)
        lights.append(lighting.floodlight(f"Flood{i}", (x, y, h + 0.3), (8.0, 0.0, 2.0), energy=9000.0, spot=55))
    lighting.practical("UnderDeck", "AREA", (0, 0, 5.2), 2500.0, (1.0, 0.7, 0.4), "night", 18.0)
    lighting.practical("WorkZoneFill", "AREA", (0, 0, 40), 4500.0, (1.0, 0.78, 0.55), "night", 70.0)
    return lights


def _workers(c, spots):
    out = []
    for i, (x, y, z, r) in enumerate(spots):
        w = machinery.worker(f"Worker{i}", M, c)
        w.location = (x, y, z)
        w.rotation_euler.z = r
        out.append(w)
    return out


def grid_material(name="HoloGrid", color=(0.15, 0.6, 1.0), cell=4.0, line=0.12, strength=6.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])

    def gl(sock):
        d = nt.nodes.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[1].default_value = cell
        nt.links.new(sock, d.inputs[0])
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; nt.links.new(d.outputs[0], fr.inputs[0])
        lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = line / cell
        nt.links.new(fr.outputs[0], lt.inputs[0])
        return lt.outputs[0]
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    nt.links.new(gl(sep.outputs[0]), mx.inputs[0]); nt.links.new(gl(sep.outputs[1]), mx.inputs[1])
    base = nt.nodes.new("ShaderNodeMath"); base.operation = "MULTIPLY_ADD"
    nt.links.new(mx.outputs[0], base.inputs[0]); base.inputs[1].default_value = 0.85; base.inputs[2].default_value = 0.12
    fade = nt.nodes.new("ShaderNodeMath"); fade.operation = "MULTIPLY"; fade.name = "Fade"
    fade.inputs[1].default_value = 1.0
    nt.links.new(base.outputs[0], fade.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fade.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs[0])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m


def wire_copy(src, name, mat, thickness=0.12):
    ob = src.copy()
    ob.data = src.data.copy()
    ob.name = name
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    mod = ob.modifiers.new("Wire", "WIREFRAME")
    mod.thickness = thickness
    src.users_collection[0].objects.link(ob)
    return ob


# ----------------------------------------------------------------- S01 + S02
def S01(S, cam):
    """0.00-1.80 top-down aerial over the ring road; yellow bridge highlight; push/tilt."""
    f0, f1 = 0, 53
    path = CamPath([(0, (0, -80, 380), (0, -70, 0), 30), (22, (-4, -88, 350), (0, -66, 0), 30),
                    (53, (-95, -145, 105), (0, -5, 8), 28)], ease={0: "linear", 1: "in"})
    near = _setup_cam(cam, path, f0, f1)
    _traffic(S, f0, f1, near, "open", radius=700)
    hl = _hl_strip("HL_Bridge", -70, 70, mat=M["hl_yellow"])

    def pf(f):
        lighting.apply_state(S["scene"], "DAY")
        _fade_mat(M["hl_yellow"], 0.42)
    return dict(f0=f0, f1=f1, per_frame=pf, anchors={"C1": lambda f: (0, -8, 9)})


def S02(S, cam):
    """1.80-8.80 oblique drift toward the bridge, park foreground, skyline behind."""
    f0, f1 = 54, 263
    path = CamPath([(53, (-95, -145, 105), (0, -5, 8), 28), (150, (-100, -62, 34), (0, 6, 7), 27),
                    (263, (-80, -49, 25), (0, 8, 8), 27)], ease={0: "out", 1: "smooth"})
    near = _setup_cam(cam, path, f0, f1)
    _traffic(S, f0, f1, near, "open")
    _hl_strip("HL_Bridge", -70, 70, mat=M["hl_yellow"])

    def pf(f):
        lighting.apply_state(S["scene"], "DAY")
        a = 0.42 * (1 - smooth((f - f_of(2.8)) / 18))
        _fade_mat(M["hl_yellow"], a)
        bpy.data.objects["HL_Bridge"].hide_render = a < 0.01
    # 43-hour ticker is a Remotion overlay; anchors for C1/C2
    return dict(f0=f0, f1=f1, per_frame=pf, anchors={"C1": lambda f: (0, -8, 9), "C2": lambda f: (0, -8, 9)})


def S03(S, cam):
    """8.80-14.50 REWIND: lower onto the deck, low tracking alongside traffic, whip right."""
    f0, f1 = 264, 434
    path = CamPath([(263, (-80, -49, 25), (0, 8, 8), 27), (330, (-60, -32, 17), (0, 8, 8), 26),
                    (385, (-16, -34, 12.2), (-2, 30, 8.6), 24), (418, (-9.5, -16, 10.9), (-3, 40, 8.4), 24),
                    (434, (-8, -12, 11.4), (45, 22, 6), 24)],
                   ease={0: "smooth", 1: "smooth", 2: "smooth", 3: "in"})
    near = _setup_cam(cam, path, f0, f1)
    _traffic(S, f0, f1, near, "open", radius=350)
    rw = _rewind_props(S)

    def pf(f):
        lighting.apply_state(S["scene"], "DAY")
        _rewind_pose(S, rw, f)
    return dict(f0=f0, f1=f1, per_frame=pf, anchors={"C4": lambda f: (-8, 0, 9)})


# REWIND (8.80-9.47 s): the reference plays the operation backwards at speed in this same view:
# paving/crane state -> carriers under the deck in dust -> empty closed deck -> traffic back.
REWIND = dict(a=(265, 270), b=(270, 278), c=(278, 283))


def _rewind_props(S):
    ca = geo.collection("RewindA")
    cb = geo.collection("RewindB")
    geo.box_obj("RewindMembrane", (0, 0, DECK_Z + 0.05), (2 * DECK_HALF_W - 0.6, 2 * DECK_HALF_L, 0.08), M["deck_top"], ca)
    yc = machinery.mobile_crane("RewindCrane", M, ca, boom_len=38, boom_angle=70)
    yc.location = (-24, -12, 0.05)
    yc.rotation_euler.z = math.radians(20)
    for k in range(2):
        car = machinery.carrier(f"RewindCarrier{k}", M, cb)
        car.rotation_euler = (0, 0, math.pi / 2)
        _place_carrier(car, CARRIER_PLAN[k][1], 0.0, 0.0, 0.0)
    dust = Dust(cb, [(270, 9, (-6, -4, 3.5), 7), (271, 8, (7, 3, 3.5), 6)], density=0.07)
    return dict(ca=ca, cb=cb, dust=dust, traffic=[S["traffic"][k].cars[0][0].users_collection[0] for k in ("ring",)])


def _rewind_pose(S, rw, f):
    inA = REWIND["a"][0] <= f < REWIND["a"][1]
    inB = REWIND["b"][0] <= f < REWIND["b"][1]
    empty = REWIND["a"][0] <= f < REWIND["c"][1]
    rw["ca"].hide_render = not inA
    rw["cb"].hide_render = not inB
    for tc in rw["traffic"]:
        tc.hide_render = empty
    rw["dust"].update(f)


def S04(S, cam):
    """14.50-18.10 whip lands over the parking lot beside the road; slow push."""
    f0, f1 = 435, 543
    path = CamPath([(434, (-8, -12, 11.4), (45, 22, 6), 24), (470, (30, -20, 44), (85, 50, 0), 26),
                    (543, (36, -14, 38), (90, 60, 2), 26)], ease={0: "out", 1: "smooth"})
    near = _setup_cam(cam, path, f0, f1)
    _traffic(S, f0, f1, near, "open", radius=350)

    def pf(f):
        lighting.apply_state(S["scene"], "DAY")
    return dict(f0=f0, f1=f1, per_frame=pf, anchors={})


# ----------------------------------------------------------------- S05 new deck beside the road
def _site(S, c):
    """Construction site in the parking lot: hoarding, scaffold towers, crane, new deck."""
    _hide_site_cars(S)
    x0, x1, y0, y1 = 68.0, 110.0, 30.0, 98.0
    for k, (a, b) in enumerate((((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))):
        machinery.hoarding(f"Hoarding{k}", M, c, (*a, 0), (*b, 0))
    towers = []
    for i in range(4):
        for j in range(6):
            t = machinery.scaffold_tower(f"Scaf_{i}{j}", M, c, h=4.4)
            t.location = (SITE.x - 12 + i * 8, SITE.y - 23 + j * 9.2, 0.08)
            towers.append((t, i * 0.06 + j * 0.09))
    deck = build_new_deck(c, at=Vector((SITE.x, SITE.y, 0.0)))   # deck top at z=7
    deck.location.z = 5.4 + 1.6
    crane = machinery.crawler_crane("SiteCrane", M, c, boom_len=40, boom_angle=58)
    crane.location = (SITE.x + 34, SITE.y + 8, 0.08)
    crane.rotation_euler.z = math.pi
    grid = geo.box_obj("HoloGridPlane", (SITE.x, SITE.y, 0.15), (44, 70, 0.02), grid_material(), c)
    wire = wire_copy(deck, "NewDeckWire", grid_material("HoloWire", strength=10.0, cell=1000, line=2000))
    wire.parent = None
    wire.location = deck.location.copy()
    return dict(towers=towers, deck=deck, crane=crane, grid=grid, wire=wire)


def S05(S, cam):
    """18.10-22.90 blueprint grid -> scaffold towers -> wireframe -> rendered new deck; DAY->SUNSET."""
    f0, f1 = 544, 687
    c = geo.collection("Construction")
    st = _site(S, c)
    path = CamPath([(543, (36, -14, 38), (90, 60, 2), 26), (640, (44, -4, 34), (90, 62, 3), 26),
                    (687, (52, 4, 32), (90, 68, 3), 26)], ease={0: "smooth", 1: "in"})
    near = _setup_cam(cam, path, f0, f1)
    _traffic(S, f0, f1, near, "open", radius=350)
    deck, grid, wire, crane = st["deck"], st["grid"], st["wire"], st["crane"]
    top_z = deck.location.z
    dust = Dust(c, [(f_of(18.3), 40, (SITE.x - 8, SITE.y - 10, 0.5), 7), (f_of(18.6), 45, (SITE.x + 6, SITE.y + 14, 0.5), 8),
                    (f_of(19.2), 40, (SITE.x, SITE.y + 30, 0.5), 6)])
    tip = Vector(crane["tip"])
    hook = bpy.data.objects["SiteCrane_Hook"]
    cable = bpy.data.objects["SiteCrane_Cable"]
    seg = geo.box_obj("NewDeckSegment", (0, 0, 0), (33, ROW_L - 0.2, 1.6), M["concrete"], c)

    def pf(f):
        t = f / 30.0
        sc = S["scene"]
        if f < f_of(21.5):
            lighting.apply_state(sc, "DAY")
        else:
            lighting.apply_state(sc, "DAY", "SUNSET", smooth((t - 21.5) / 1.4))
        # blueprint grid 18.1 -> 20.4
        gm = bpy.data.materials["HoloGrid"].node_tree.nodes["Fade"]
        gv = smooth((t - 18.1) / 0.5) * (1 - smooth((t - 20.0) / 0.6))
        gm.inputs[1].default_value = gv
        grid.hide_render = gv < 0.01
        # scaffold towers rise 18.2 -> 19.6
        for tw, d in st["towers"]:
            u = ease_out((t - 18.2 - d) / 0.6)
            tw.scale = (1, 1, max(0.001, u))
            tw.hide_render = u <= 0.001
        # wireframe 19.0 -> 21.0
        wv = smooth((t - 19.0) / 0.4) * (1 - smooth((t - 20.6) / 0.5))
        bpy.data.materials["HoloWire"].node_tree.nodes["Fade"].inputs[1].default_value = wv
        wire.hide_render = wv < 0.01
        # solid deck builds segment by segment from the south end 19.8 -> 22.4
        built = max(0.0, min(1.0, (t - 19.8) / 2.6))
        nseg = int(built * ROWS)
        deck.hide_render = built <= 0
        for ch in deck.children:
            ch.hide_render = built <= 0
        deck.scale = (1, max(0.001, nseg / ROWS) if nseg else 0.001, 1)
        deck.location.y = SITE.y - DECK_HALF_L * (1 - deck.scale.y)
        deck.location.z = top_z
        # crane lowers the next segment into place
        u = (built * ROWS) - nseg
        if 0 < built < 1:
            yseg = SITE.y - DECK_HALF_L + ROW_L * (nseg + 0.5)
            seg.hide_render = False
            seg.location = (SITE.x, yseg, top_z - 0.8 + 6.0 * (1 - smooth(u)))
            hook.hide_render = cable.hide_render = False
        else:
            seg.hide_render = True
        dust.update(f)
    return dict(f0=f0, f1=f1, per_frame=pf, anchors={"C6": lambda f: (SITE.x, SITE.y, 7.5)})


def S06(S, cam):
    """22.90-25.10 fast fly-across; SUNSET -> NIGHT, windows light up."""
    f0, f1 = 688, 753
    c = geo.collection("Construction")
    st = _site(S, c)
    st["grid"].hide_render = True
    st["wire"].hide_render = True
    path = CamPath([(687, (52, 4, 32), (90, 68, 3), 26), (720, (10, -40, 30), (-20, 12, 4), 26),
                    (753, (-58, -11, 9.5), (5, 6, 3.8), 26)], ease={0: "in", 1: "out"})
    near = _setup_cam(cam, path, f0, f1)
    _traffic(S, f0, f1, near, "closing", radius=350)
    _carriers_s07(S, c)
    _barriers(c)
    _night_worklights(c)
    lighting.street_lights_near((-20, 0, 0), radius=240, max_n=34)

    def pf(f):
        t = f / 30.0
        lighting.apply_state(S["scene"], "SUNSET", "NIGHT", smooth((t - 22.9) / 1.6))
        _pose_carriers_s07(f)
        for o in bpy.data.objects:
            if o.name.startswith("Scaf_"):
                o.hide_render = False
    return dict(f0=f0, f1=f1, per_frame=pf, anchors={"C7": lambda f: (0, -10, 9)})


# ----------------------------------------------------------------- night: carriers in
CARRIER_PLAN = {
    # carrier: (x at 25.1 s, x at 33.0 s)
    0: (54.0, -8.2),
    1: (84.0, 8.2),
}


def _carriers_s07(S, c):
    _clear_corridor(S)
    cars = _carriers(S, 2)
    return cars


def _carrier_x(k, t):
    a, b = CARRIER_PLAN[k]
    if t <= 25.1:
        return a
    if t >= 33.0:
        return b
    u = (t - 25.1) / 7.9
    return lerp(a, b, ease_out(u) * 0.35 + u * 0.65)


def _pose_carriers_s07(f, lift=0.0):
    t = f / 30.0
    for k in (0, 1):
        car = bpy.data.objects[f"Carrier{k}"]
        x = _carrier_x(k, t)
        _place_carrier(car, x, 0.0, lift, CARRIER_PLAN[k][0] - x)


def S07(S, cam):
    """25.10-33.00 NIGHT: elevated view beside the bridge; carriers crab in under the closed deck."""
    f0, f1 = 754, 990
    c = geo.collection("Construction")
    _carriers_s07(S, c)
    _barriers(c)
    _night_worklights(c)
    _workers(c, [(-24 + (i % 5) * 3.1, -18 + (i // 5) * 36 + (i % 3), 0.15, i * 1.3) for i in range(10)])
    lighting.street_lights_near((-20, 0, 0), radius=240, max_n=34)
    path = CamPath([(753, (-58, -11, 9.5), (5, 6, 3.8), 26), (990, (-44, -8, 8.0), (6, 5, 3.8), 26)], ease={0: "smooth"})
    near = _setup_cam(cam, path, f0, f1)
    _traffic(S, f0, f1, near, "closing", radius=400)

    def pf(f):
        lighting.apply_state(S["scene"], "NIGHT")
        _pose_carriers_s07(f)
    return dict(f0=f0, f1=f1, per_frame=pf,
                anchors={"C7": lambda f: (0, -10, 9), "C8": lambda f: (_carrier_x(0, f / 30.0), -14, 2.4)})


# ----------------------------------------------------------------- S08 lift, crack, V
def _deck_v(S, lift, phi, sag):
    """Pose the 12 old-deck pieces: lifted by ``lift`` and bent into a V about y=0."""
    for i in range(2):
        for j in range(ROWS):
            ob = _piece(S, i, j)
            h = _piece_home(i, j)
            side = -1 if h.y < 0 else 1
            ang = side * phi
            pivot_z = DECK_Z + lift - sag
            dy = h.y
            ob.location = (h.x, dy * math.cos(ang), pivot_z + abs(dy) * math.sin(abs(phi)))
            ob.rotation_euler = (ang, 0, 0)


def S08(S, cam):
    """33.00-40.40 NIGHT: deck lifted, red crack band, dust, deck bends into a V."""
    f0, f1 = 991, 1212
    c = geo.collection("Construction")
    _carriers_s07(S, c)
    _barriers(c)
    lights = _night_worklights(c)
    m0 = bpy.data.objects["Mast0"]                    # right under the camera here: keep its light, hide the glaring head
    for ob in [m0] + list(m0.children_recursive):
        ob.hide_render = True
    lighting.floodlight("FloodDeck", (-30, -40, 24), (0, 0, 8), energy=6000.0, spot=40, shadow=False)
    lighting.street_lights_near((-20, 0, 0), radius=240, max_n=34)
    crack = geo.box_obj("CrackBand", (0, 0, DECK_Z + 0.25), (34, 1.4, 0.3), M["hl_red"], geo.collection("FX"))
    dust = Dust(c, [(f_of(35.6), 85, (-6, 0, 8.5), 9), (f_of(35.9), 90, (6, 1, 8.5), 10), (f_of(36.3), 95, (0, -1, 6.0), 12),
                    (f_of(37.0), 80, (-12, 0, 7.0), 8)], color=(0.8, 0.72, 0.6))
    # reference framing: elevated beside the bridge, looking down onto the deck so the V reads,
    # carriers visible underneath; slow drift right and down as in the reference
    path = CamPath([(991, (-36, -27, 14.5), (0, 6, -1.5), 26), (1100, (-34, -24, 14.2), (2, 8, -1.5), 26),
                    (1212, (-31, -20, 14.0), (4, 10, -1.3), 26)], ease={0: "smooth", 1: "smooth"})
    near = _setup_cam(cam, path, f0, f1)
    _traffic(S, f0, f1, near, "closed", radius=400)

    def pf(f):
        t = f / 30.0
        lighting.apply_state(S["scene"], "NIGHT")
        lift = 0.6 * smooth((t - 33.0) / 1.5)
        phi = math.radians(4.0) * ease_in((t - 36.3) / 3.0)
        sag = 1.3 * ease_in((t - 36.3) / 3.0)
        for k in (0, 1):
            _place_carrier(bpy.data.objects[f"Carrier{k}"], CARRIER_PLAN[k][1], 0.0, 0.0, 0.0)
            fr = bpy.data.objects.get(f"Carrier{k}_Frames")
            if fr:
                fr.location.z = lift
        _deck_v(S, lift, phi, sag)
        a = smooth((t - 34.8) / 0.4) * (0.55 + 0.45 * math.sin(t * 9.0) ** 2) * (1 - smooth((t - 39.8) / 0.6))
        _fade_mat(M["hl_red"], a * 0.42)
        crack.hide_render = a < 0.01
        crack.location.z = DECK_Z + lift - sag + 0.3
        dust.update(f)
    return dict(f0=f0, f1=f1, per_frame=pf, anchors={"C9": lambda f: (0, 0, 9)})


def S09(S, cam):
    """40.40-42.70 NIGHT -> pre-dawn: rise over the deck; crane hook descends; workers on deck."""
    f0, f1 = 1213, 1281
    c = geo.collection("Construction")
    _carriers_s07(S, c)
    _barriers(c)
    _night_worklights(c)
    lighting.street_lights_near((0, -20, 0), radius=240, max_n=34)
    cr = machinery.crawler_crane("CutCrane", M, c, boom_len=40, boom_angle=54)
    cr.location = (34, 4.67, 0.1)
    cr.rotation_euler.z = math.pi
    _workers(c, [(-10 + i * 2.3, -12 + (i % 3) * 3, DECK_Z + 0.2, i) for i in range(8)])
    path = CamPath([(1212, (-43, -35, 26), (2, 7, 4), 24), (1281, (-5, -46, 30), (0, 16, 7), 26)],
                   ease={0: "smooth"})
    near = _setup_cam(cam, path, f0, f1)
    _traffic(S, f0, f1, near, "closed", radius=400)
    hook = bpy.data.objects["CutCrane_Hook"]
    cable = bpy.data.objects["CutCrane_Cable"]
    tipz = cr["tip"][2]

    def pf(f):
        t = f / 30.0
        lighting.apply_state(S["scene"], "NIGHT", "SUNRISE", 0.3 * smooth((t - 40.4) / 2.3))
        for k in (0, 1):
            _place_carrier(bpy.data.objects[f"Carrier{k}"], CARRIER_PLAN[k][1])
            fr = bpy.data.objects.get(f"Carrier{k}_Frames")
            if fr:
                fr.location.z = 0.6
        _deck_v(S, 0.6, V_PHI, V_SAG)
        hz = lerp(28.0, 11.0, smooth((t - 40.5) / 2.0))
        hook.location.z = hz
        L = tipz - hz - 0.7
        cable.scale.z = L / 25.0
        cable.location.z = hz + 0.7 + L / 2
    return dict(f0=f0, f1=f1, per_frame=pf, anchors={})


# ----------------------------------------------------------------- S10 cut + haul
LIFTS = [((0, 3), 42.9), ((1, 3), 43.7), ((0, 2), 44.9), ((1, 2), 45.8)]


def S10(S, cam):
    """42.70-47.40 SUNRISE: cranes lift the cut pieces away, piece by piece (exploded view)."""
    f0, f1 = 1282, 1422
    c = geo.collection("Construction")
    cranes = {}
    for (i, j), _ in LIFTS:
        side = -1 if i == 0 else 1
        key = (side, j)
        if key in cranes:
            continue
        cr = machinery.crawler_crane(f"CutCrane_{i}{j}", M, c, boom_len=40, boom_angle=53.6)
        cr.location = (side * 34.0, _piece_home(i, j).y, 0.1)
        cr.rotation_euler.z = math.pi if side > 0 else 0.0
        cranes[key] = cr
    _barriers(c)
    _workers(c, [(-12 + i * 3.1, -20 + (i % 2) * 4, DECK_Z + 0.2, i) for i in range(8)])
    dust = Dust(c, [(f_of(42.75), 30, (0, -0.0 + ROW_L * 1, 8.6), 5), (f_of(42.9), 35, (-8, ROW_L, 8.6), 5),
                    (f_of(43.3), 30, (8, 0, 8.6), 4)], color=(0.85, 0.78, 0.66), density=0.08)
    path = CamPath([(1281, (0, -125, 42), (0, 0, 8), 26), (1395, (0, -86, 30), (0, 5, 8), 26),
                    (1422, (12, -80, 26), (40, -10, 10), 26)], ease={0: "smooth", 1: "in"})
    near = _setup_cam(cam, path, f0, f1)
    _traffic(S, f0, f1, near, "closed", radius=500)
    for k in (0, 1):
        pass

    def pf(f):
        t = f / 30.0
        lighting.apply_state(S["scene"], "SUNRISE", "DAY", 0.25 * smooth((t - 44) / 3.4))
        for i in range(2):
            for j in range(ROWS):
                ob = _piece(S, i, j)
                h = _piece_home(i, j)
                ob.rotation_euler = (0, 0, 0)
                ob.location = h
                ob.hide_render = j >= 4
                for ch in ob.children:
                    ch.hide_render = j >= 4
        for (i, j), ts in LIFTS:
            side = -1 if i == 0 else 1
            cr = cranes[(side, j)]
            ob = _piece(S, i, j)
            h = _piece_home(i, j)
            up = smooth((t - ts) / 1.4) * 14.0
            sw = smooth((t - ts - 1.2) / 1.6) * math.radians(55) * (-side)
            base = cr.location
            rel = Vector((h.x - base.x, h.y - base.y, 0))
            rel.rotate(__import__("mathutils").Matrix.Rotation(sw, 3, "Z"))
            ob.location = (base.x + rel.x, base.y + rel.y, h.z + up)
            ob.rotation_euler = (0, 0, sw)
            cr.rotation_euler.z = (math.pi if side > 0 else 0.0) + sw
            hook = bpy.data.objects[cr.name + "_Hook"]
            cable = bpy.data.objects[cr.name + "_Cable"]
            hz = h.z + up + 2.0 if t >= ts - 0.6 else 20.0
            hook.location.z = hz
            L = cr["tip"][2] - hz - 0.7
            cable.scale.z = max(0.01, L / 25.0)
            cable.location.z = hz + 0.7 + L / 2
        dust.update(f)
    return dict(f0=f0, f1=f1, per_frame=pf,
                anchors={"C10": lambda f: (_piece_home(1, 3).x, _piece_home(1, 3).y, 12)})


# ----------------------------------------------------------------- S11 new deck in
def _new_deck_on_carriers(S, c):
    _clear_corridor(S)
    deck = build_new_deck(c, at=Vector((70.0, 0.0, 0.0)))
    cars = _carriers(S, 2)
    return deck, cars


def _new_deck_x(t):
    return lerp(64.0, 0.0, smooth((t - 47.4) / 4.6) * 0.3 + max(0, min(1, (t - 47.4) / 4.6)) * 0.7)


def S11(S, cam):
    """47.40-53.60 DAY: yellow crane foreground; carriers bring the new deck, set down within 9 mm."""
    f0, f1 = 1423, 1608
    c = geo.collection("Construction")
    deck, cars = _new_deck_on_carriers(S, c)
    yc = machinery.mobile_crane("YellowCrane", M, c, boom_len=40, boom_angle=72)
    yc.location = (40, -30, 0.05)
    yc.rotation_euler.z = math.radians(143)
    _workers(c, [(20 + i * 2.5, -24 - (i % 2) * 3, 0.15, i) for i in range(6)])
    guide = geo.box_obj("AlignGuide", (0, -DECK_HALF_L + 0.05, DECK_Z - 1.55), (34, 0.12, 0.12), M["hl_blue"], geo.collection("FX"))
    guide2 = geo.box_obj("AlignGuide2", (DECK_HALF_W + 0.05, 0, DECK_Z - 1.55), (0.12, 57, 0.12), M["hl_blue"], geo.collection("FX"))
    dust = Dust(c, [(f_of(52.6), 40, (8, -29, 6.4), 3.5), (f_of(52.7), 40, (-12, -29, 6.4), 3.5), (f_of(52.8), 40, (10, 29, 6.4), 3.5)],
                color=(0.82, 0.76, 0.66), density=0.05)
    path = CamPath([(1422, (30, -100, 30), (40, 0, 6), 26), (1530, (29, -76, 22), (24, 0, 6), 26),
                    (1585, (28, -58, 19), (8, -12, 7), 26), (1608, (24, -56, 20), (6, -16, 8), 26)],
                   ease={0: "smooth", 1: "smooth", 2: "in"})
    near = _setup_cam(cam, path, f0, f1)
    _traffic(S, f0, f1, near, "closed", radius=450)

    def pf(f):
        t = f / 30.0
        lighting.apply_state(S["scene"], "DAY")
        for j in range(ROWS):
            for i in range(2):
                ob = _piece(S, i, j)
                ob.hide_render = True
                for ch in ob.children:
                    ch.hide_render = True
        x = _new_deck_x(t)
        drop = 0.6 * (1 - smooth((t - 51.9) / 1.3))
        deck.location = (x, 0.0, DECK_Z + drop)
        for k, off in ((0, -8.2), (1, 8.2)):
            _place_carrier(cars[k], x + off, 0.0, 0.0, 64.0 - x)
            fr = bpy.data.objects.get(f"Carrier{k}_Frames")
            if fr:
                fr.location.z = drop
        g = smooth((t - 51.6) / 0.4) * (1 - smooth((t - 53.4) / 0.2))
        for gob in (guide, guide2):
            gob.hide_render = g < 0.01
        _fade_mat(M["hl_blue"], 0.6 * g)
        guide2.location.x = DECK_HALF_W + 0.05 + (x)
        dust.update(f)
    return dict(f0=f0, f1=f1, per_frame=pf,
                anchors={"C11": lambda f: (_new_deck_x(f / 30.0) + 8, -24, 3.0),
                         "C12": lambda f: (DECK_HALF_W, -DECK_HALF_L, 7.5)})


# ----------------------------------------------------------------- S12 pave + paint
def S12(S, cam):
    """53.60-55.90 DAY: dive onto the new deck (same geometry as the deck pieces); paved, then painted."""
    f0, f1 = 1609, 1677
    c = geo.collection("Construction")
    membrane = geo.box_obj("Membrane", (0, 0, DECK_Z + 0.03), (2 * DECK_HALF_W - 0.6, 2 * DECK_HALF_L, 0.06), M["deck_top"], c)
    asph = geo.box_obj("FreshAsphalt", (0, 0, 0), (2 * DECK_HALF_W - 0.6, 1.0, 0.06), M["lot"], c)
    roads = [o for o in bpy.data.objects if o.name.startswith("OldDeck_") and o.name.endswith("_Road")]
    paver = geo.box_obj("Paver", (0, 0, 0), (6.0, 3.0, 2.2), M["crane_yellow"], c)
    _workers(c, [(-6 + i * 3.5, 0, DECK_Z + 0.2, i) for i in range(5)])
    path = CamPath([(1608, (24, -56, 20), (6, -16, 8), 26), (1632, (8.5, -60, 18), (7, 30, 6), 24),
                    (1677, (8.5, -30, 12.2), (8.5, 150, 9), 24)], ease={0: "out", 1: "smooth"})
    near = _setup_cam(cam, path, f0, f1)
    _traffic(S, f0, f1, near, "closed", radius=450)

    def pf(f):
        t = f / 30.0
        lighting.apply_state(S["scene"], "DAY")
        pave = smooth((t - 53.4) / 1.6)          # asphalt from south to north
        yb = -DECK_HALF_L + 2 * DECK_HALF_L * pave
        asph.scale.y = max(0.01, yb + DECK_HALF_L)
        asph.location = (0, (yb - DECK_HALF_L) / 2, DECK_Z + 0.09)
        paver.location = (0, yb + 3.0, DECK_Z + 1.2)
        paver.hide_render = pave >= 0.999
        paint = smooth((t - 54.9) / 1.0)          # lane paint follows (road surface with markings)
        edge = -DECK_HALF_L + 2 * DECK_HALF_L * paint
        for r in roads:
            p = r.parent
            i, j = int(p.name[8]), int(p.name[9])
            p.location = _piece_home(i, j)
            p.rotation_euler = (0, 0, 0)
            p.hide_render = False
            r.location.z = 0.14
            r.hide_render = (_piece_home(i, j).y + ROW_L / 2) > edge + 0.01
    return dict(f0=f0, f1=f1, per_frame=pf, anchors={})


# ----------------------------------------------------------------- S13 + S14
LANE_LINES = (1.5, 5.0, 8.5, 12.0, 15.5)          # lane boundaries either side of the median (ring lanes 3.5 m)


def _lane_lines(name, y0, y1, mat, width=0.32, z_off=0.1):
    """Thin glowing lane-line dashes for one 10 m slice of the ring road (both carriageways)."""
    bm = bmesh.new()
    n = 4
    for sx in (-1, 1):
        for xl in LANE_LINES:
            x = sx * xl
            row = []
            for i in range(n):
                y = y0 + (y1 - y0) * i / (n - 1)
                z = ring_z(y) + z_off
                row.append((bm.verts.new((x - width / 2, y, z)), bm.verts.new((x + width / 2, y, z))))
            for (a0, b0), (a1, b1) in zip(row, row[1:]):
                bm.faces.new((a0, b0, b1, a1))
    return geo.obj_from_bm(name, bm, [mat], geo.collection("FX"))


def S13(S, cam):
    """55.90-58.90 SUNSET Sunday evening: traffic is back; yellow light runs forward along the lane lines."""
    f0, f1 = 1678, 1767
    path = CamPath([(1677, (8.5, -30, 12.2), (8.5, 150, 9), 24), (1767, (6, 25, 21), (4, 420, 26), 24)])
    near = _setup_cam(cam, path, f0, f1)
    _traffic(S, f0, f1, near, ("reopen", 52.6), radius=450)
    # as in the reference: a light yellow wash over the carriageways + yellow lane lines, running forward
    lane_mat = materials.highlight("HL_Lane", (1.0, 0.7, 0.0), 0.95, 2.0)
    wash_mat = materials.highlight("HL_Wash", (1.0, 0.72, 0.0), 0.26, 1.1)
    sweep = []
    for k in range(42):
        y0, y1 = -20 + k * 10, -10 + k * 10
        sweep.append(_lane_lines(f"HL_Sweep{k}", y0, y1, lane_mat))
        sweep.append(_hl_strip(f"HL_Wash{k}", y0, y1, width=31.0, mat=wash_mat, z_off=0.08))
    lighting.street_lights_near((0, 60, 0), radius=260, max_n=30)

    def pf(f):
        t = f / 30.0
        lighting.apply_state(S["scene"], "DAY", "SUNSET", 0.55)   # Sunday evening: late gold, not full dusk
        u = smooth((t - 56.4) / 1.6)
        for k, sg in enumerate(sweep):
            sg.hide_render = ((k // 2) / 42.0) >= u
    return dict(f0=f0, f1=f1, per_frame=pf, anchors={"C13": lambda f: (8, 80, 9)})


def S14(S, cam):
    """58.90-63.93 NIGHT grand ending: close on the finished bridge -> aerial pull-back to top-down."""
    f0, f1 = 1768, 1913
    path = CamPath([(1767, (12, -14, 22), (0, 60, 8), 24), (1800, (8, -40, 55), (0, 20, 6), 24),
                    (1860, (-6, -70, 190), (0, -30, 2), 28), (1913, (0, -80, 380), (0, -70, 0), 30)],
                   ease={0: "smooth", 1: "smooth", 2: "out"})
    near = _setup_cam(cam, path, f0, f1)
    _traffic(S, f0, f1, near, "open", radius=900)
    lighting.street_lights_near((0, 0, 0), radius=300, max_n=48)
    sc = S["scene"]

    def pf(f):
        lighting.apply_state(S["scene"], "NIGHT")
        # headlight / taillight trails: long shutter once the pull-back slows, short while it is fast
        sc.render.motion_blur_shutter = lerp(0.5, 2.0, smooth((f - 1855) / 40))
    return dict(f0=f0, f1=f1, per_frame=pf, anchors={"C14": lambda f: (0, -6, 9)})


# ----------------------------------------------------------------- S15 timelapse (after the narration)
TL0 = 1914                 # first frame of the timelapse (right after the S14 pull-back)
TL_LEN = 9.0               # seconds
TL_FPS = 3                 # traffic clock: 10x real time, so cars streak
TL_LIGHT = [(0.0, 2.0, "DAY", None), (2.0, 2.4, "DAY", "SUNSET"), (2.4, 2.8, "SUNSET", "NIGHT"),
            (2.8, 4.2, "NIGHT", None), (4.2, 4.5, "NIGHT", "SUNRISE"), (4.5, 4.8, "SUNRISE", "DAY"),
            (4.8, 6.2, "DAY", None), (6.2, 6.45, "DAY", "SUNSET"), (6.45, 6.7, "SUNSET", "NIGHT"),
            (6.7, 7.1, "NIGHT", None), (7.1, 7.3, "NIGHT", "SUNRISE"), (7.3, 7.5, "SUNRISE", "DAY"),
            (7.5, 7.8, "DAY", None), (7.8, 8.1, "DAY", "SUNSET"), (8.1, 8.4, "SUNSET", "NIGHT"),
            (8.4, 99.0, "NIGHT", None)]
TL_CLOSE, TL_OPEN = 2.6, 8.2   # Friday 11 PM .. Sunday evening (same beats as the story)


def _tl(s):
    """local timelapse seconds -> global frame"""
    return TL0 + int(round(s * 30))


def _tl_light(scene, s):
    for a, b, sa, sb in TL_LIGHT:
        if a <= s < b:
            return lighting.apply_state(scene, sa, sb, smooth((s - a) / (b - a)) if sb else 0.0)


def S15(S, cam):
    """63.80-72.80 TIMELAPSE of the whole job from one fixed high corner, sped up:
    new deck built in the lot (day) -> road closed (Fri night) -> carriers in, lift, crack, V ->
    (Sat dawn) old deck lifted out piece by piece -> new deck driven in and set down (day) ->
    paved (night) -> painted (Sun) -> barriers away, traffic back (Sun evening, night trails)."""
    f0, f1 = TL0, _tl(TL_LEN) - 1
    c = geo.collection("Construction")
    sc = S["scene"]
    st = _site(S, c)
    st["grid"].hide_render = True
    st["wire"].hide_render = True
    deck, crane = st["deck"], st["crane"]
    top_z = deck.location.z
    hoard = [bpy.data.objects[f"Hoarding{k}"] for k in range(4)]
    _clear_corridor(S)
    cars = _carriers(S, 2)
    bar = _barriers(c)
    _night_worklights(c)
    lighting.street_lights_near((10, 10, 0), radius=260, max_n=40)
    masts = [o for o in bpy.data.objects if o.name.startswith("Mast")]
    crack = geo.box_obj("CrackBand", (0, 0, DECK_Z + 0.25), (34, 3.0, 0.4), M["hl_red"], geo.collection("FX"))
    cut_cranes = []
    for k, y in enumerate((-15.0, 15.0)):                 # both on the far (east) side, clear of the view
        cr = machinery.crawler_crane(f"TLCrane{k}", M, c, boom_len=40, boom_angle=53.6)
        cr.location = (36.0, y, 0.1)
        cut_cranes.append(cr)
    membrane = geo.box_obj("Membrane", (0, 0, DECK_Z + 0.03), (2 * DECK_HALF_W - 0.6, 2 * DECK_HALF_L, 0.06), M["deck_top"], c)
    asph = geo.box_obj("FreshAsphalt", (0, 0, 0), (2 * DECK_HALF_W - 0.6, 1.0, 0.06), M["lot"], c)
    paver = geo.box_obj("Paver", (0, 0, 0), (6.0, 3.0, 2.2), M["crane_yellow"], c)
    roads = [o for o in bpy.data.objects if o.name.startswith("OldDeck_") and o.name.endswith("_Road")]
    dust = Dust(c, [(_tl(3.75), 20, (-6, 0, 8.5), 9), (_tl(3.8), 20, (6, 1, 8.5), 10), (_tl(3.9), 24, (0, -1, 6.0), 12)],
                color=(0.8, 0.72, 0.6))
    # one fixed, high corner (south-west), slow push in: bridge at the bottom, the lot site above it
    # camera on the line site -> bridge, behind the bridge: bridge low in frame, the lot site above it
    path = CamPath([(f0 - 1, (-93, -67, 95), (35, 25, 0), 30), (f1 + 1, (-84, -60, 86), (33, 24, 0), 30)])
    near = _setup_cam(cam, path, f0, f1)
    tr = S["traffic"]
    T = lambda s: (TL0 + 30 * s) / TL_FPS                       # noqa: E731  bake clock at local s
    win = (T(TL_CLOSE + 0.1), T(TL_OPEN))      # closed zone empty from a few frames after 11 PM to Sunday evening
    tr["ring"].bake(f0, f1, fps=TL_FPS, near=near, radius=700, zone=(-320, 320), window=win)
    tr["cross"].bake(f0, f1, fps=TL_FPS, near=near, radius=700, zone=(-170, 170), window=win)
    tr["front"].bake(f0, f1, fps=TL_FPS, near=near, radius=700, zone=(-45, 45), window=win)
    order = [(i, j) for j in (0, 5, 1, 4, 2, 3) for i in range(2)]   # one piece per crane at a time
    def pf(f):
        s = (f - TL0) / 30.0
        v = _tl_light(sc, s)
        night = v["night"] if v else 0.0
        sc.render.motion_blur_shutter = lerp(0.6, 1.6, night)
        closed = TL_CLOSE <= s < TL_OPEN
        bar.hide_render = not closed
        for m in masts:
            m.hide_render = not closed
            for ch in m.children:
                ch.hide_render = not closed
        # --- 0.0-2.0 the new deck is built in the parking lot
        for tw, d in st["towers"]:
            u = ease_out((s - 0.1 - d * 2.0) / 0.3)
            tw.scale = (1, 1, max(0.001, u))
            tw.hide_render = u <= 0.001 or s >= 5.3
        built = max(0.0, min(1.0, (s - 0.55) / 1.4))
        nseg = int(built * ROWS + 1e-6)
        # --- deck pose (site -> carried -> set down)
        on_site = s < 5.35
        for h in hoard:
            h.hide_render = s >= 5.3
        if on_site:
            deck.hide_render = nseg == 0
            deck.scale = (1, max(0.001, nseg / ROWS), 1)
            deck.location = (SITE.x, SITE.y - DECK_HALF_L * (1 - deck.scale.y), top_z)
        else:
            deck.scale = (1, 1, 1)
            ua = smooth((s - 5.4) / 0.4)                   # out of the lot, along y to the cross road
            ub = smooth((s - 5.85) / 0.5)                  # along the cross road to the bridge
            x = lerp(SITE.x, 0.0, ub)
            y = lerp(SITE.y, 0.0, ua)
            lift = 0.6 * (1 - smooth((s - 6.4) / 0.2))
            deck.location = (x, y, DECK_Z + lift)
            deck.hide_render = s >= 7.4                    # swapped for the finished (painted) deck
        for ch in deck.children:
            ch.hide_render = deck.hide_render
        crane.rotation_euler.z = math.pi + 0.35 * math.sin(s * 5.0) * (s < 2.0)
        # --- carriers: in at night (2.8-3.4), lift (3.4), away at dawn; back under the new deck (5.35-6.6)
        for k, car in enumerate(cars):
            fr = bpy.data.objects.get(f"Carrier{k}_Frames")
            if 2.75 <= s < 4.3:
                a, b = CARRIER_PLAN[k]
                x = lerp(a, b, smooth((s - 2.8) / 0.6))
                _place_carrier(car, x, 0.0, 0.0, a - x)
                if fr:
                    fr.location.z = 0.6 * smooth((s - 3.45) / 0.2)
                vis = True
            elif 5.35 <= s < 6.65:
                off = -8.2 if k == 0 else 8.2
                x, y, _ = deck.location
                _place_carrier(car, x + off, y, 0.0, (SITE.x - x) + (SITE.y - y))
                machinery.spin_wheels(car, (SITE.x - x) + (SITE.y - y), steer=0.0 if s < 5.85 else math.pi / 2)
                if fr:
                    fr.location.z = deck.location.z - DECK_Z
                vis = True
            else:
                vis = False
            car.hide_render = not vis
            for ch in car.children_recursive:
                ch.hide_render = not vis
        # --- old deck: home -> lifted + V (night) -> lifted out piece by piece at dawn
        lift = 0.6 * smooth((s - 3.45) / 0.2)
        ev = ease_in((s - 3.7) / 0.45)
        _deck_v(S, lift, math.radians(4.0) * ev, 1.3 * ev)
        cr_aim = {-1: None, 1: None}
        for n, (i, j) in enumerate(order):
            ob = _piece(S, i, j)
            ts = 4.35 + n * 0.085
            gone = s >= ts + 0.16
            if s >= 4.3:
                hpos = _piece_home(i, j)
                side = -1 if hpos.y < 0 else 1
                cr = cut_cranes[0 if side < 0 else 1]
                up = smooth((s - ts) / 0.16)
                ob.rotation_euler = (0, 0, 0)
                dv = (hpos - cr.location).to_2d().normalized() * 25.7      # boom tip when aimed at the piece
                ob.location = lerp(hpos, Vector((cr.location.x + dv.x, cr.location.y + dv.y, 22.0)), up)
                if ts - 0.1 <= s < ts + 0.16:
                    cr_aim[side] = hpos
            hide = s >= 4.3 and gone and s < 7.4
            ob.hide_render = hide
            for ch in ob.children:
                ch.hide_render = hide
        for side, cr in ((-1, cut_cranes[0]), (1, cut_cranes[1])):
            vis = 4.25 <= s < 5.4
            cr.hide_render = not vis
            for ch in cr.children_recursive:
                ch.hide_render = not vis
            base = math.pi
            if cr_aim[side] is not None:
                d = cr_aim[side] - cr.location
                cr.rotation_euler.z = math.atan2(d.y, d.x)
            else:
                cr.rotation_euler.z = base
        a = smooth((s - 3.55) / 0.08) * (1 - smooth((s - 4.15) / 0.1))
        _fade_mat(M["hl_red"], a * 0.6)
        crack.hide_render = a < 0.01
        crack.location.z = DECK_Z + lift - 1.3 * ev + 0.3
        # --- paving (Sat night) and painting (Sun): same build-up as S12, on the finished deck
        pave = smooth((s - 6.75) / 0.4)
        yb = -DECK_HALF_L + 2 * DECK_HALF_L * pave
        asph.hide_render = pave <= 0.0
        asph.scale.y = max(0.01, yb + DECK_HALF_L)
        asph.location = (0, (yb - DECK_HALF_L) / 2, DECK_Z + 0.09)
        paver.location = (0, yb + 3.0, DECK_Z + 1.2)
        paver.hide_render = not (0.0 < pave < 0.999)
        membrane.hide_render = not (6.6 <= s < 7.4)
        paint = smooth((s - 7.4) / 0.35)
        edge = -DECK_HALF_L + 2 * DECK_HALF_L * paint
        for r in roads:
            p = r.parent
            ii, jj = int(p.name[8]), int(p.name[9])
            if s >= 7.4:
                p.location = _piece_home(ii, jj)
                p.rotation_euler = (0, 0, 0)
                p.hide_render = False
                r.location.z = 0.14
                r.hide_render = (_piece_home(ii, jj).y + ROW_L / 2) > edge + 0.01
            elif s < 4.3:
                r.hide_render = False
        dust.update(f)
    return dict(f0=f0, f1=f1, per_frame=pf, anchors={})


# ----------------------------------------------------------------- re-cut (user, 16 Dec): slower closure and bend
# The user asked for the road closure and the bend to read properly and slowly, framed as in the
# reference; the new Hindi voiceover will follow the picture. Both are new shots in their own
# frame ranges after the timelapse, with local timing; the edit (production/edl.json) uses them
# in place of S06+S07 and S08. Each ends in the state the next shot starts from.
RC0, RC_LEN = 2200, 18.0       # S06R road closing
BD0, BD_LEN = 2760, 13.0       # S08R lift, crack, V
RC_CLOSE = 3.0                 # nothing new drives onto the deck after this
RC_BAR = (3.2, 4.6)            # barriers rise across every approach, beacons start flashing
RC_FLOOD = 7.0                 # worklights switch on, one mast after another
RC_CARR = (8.5, 16.8)          # carriers crawl in under the deck
V_PHI, V_SAG = math.radians(5.5), 1.8   # the old deck's V (S08R end state = S09 start state)


def _rc(s):
    return RC0 + int(round(s * 30))


def _bd(s):
    return BD0 + int(round(s * 30))


def _mult_node(mat):
    for n in mat.node_tree.nodes:
        if n.type == "MATH" and n.operation == "MULTIPLY":
            return n


def S06R(S, cam):
    """Road closing, 18 s. SUNSET -> NIGHT on the open bridge seen from high beside it (reference
    framing: the deck crosses the frame with its traffic) -> no more cars onto the deck, the last
    ones drive off -> barriers rise, beacons flash -> worklights come on -> both carriers crawl in."""
    f0, f1 = RC0, _rc(RC_LEN) - 1
    c = geo.collection("Construction")
    _carriers_s07(S, c)
    bars = _barriers(c, split=True)
    beacon = _mult_node(M["beacon"])
    beacon_k = beacon.inputs[1].default_value
    floods = _night_worklights(c)
    heads = []
    for i in range(len(floods)):
        m = bpy.data.objects.get(f"Mast{i}")
        if m and len(m.data.materials) > 1:
            mat = m.data.materials[1].copy()
            m.data.materials[1] = mat
            heads.append(_mult_node(mat))
        else:
            heads.append(None)
    fills = [bpy.data.objects[n] for n in ("UnderDeck", "WorkZoneFill")]
    lighting.street_lights_near((-20, 0, 0), radius=240, max_n=34)
    # high enough to see over the deck while the carriers approach from behind it, then crane down
    # so they are seen rolling in underneath (reference: carriers under the deck, deck across the frame)
    path = CamPath([(f0 - 1, (-70, -18, 29), (2, 3, 4), 26), (_rc(8.0), (-66, -16.5, 27), (3, 4, 4), 26),
                    (f1 + 1, (-57, -13, 18), (2, 4, 4.5), 26)], ease={0: "smooth", 1: "smooth"})
    near = _setup_cam(cam, path, f0, f1)
    tr = S["traffic"]
    tc = (RC0 + RC_CLOSE * 30) / 30.0
    tr["ring"].bake(f0, f1, near=near, radius=420, zone=(-60, 60), allow=lambda te: te < tc)
    tr["cross"].bake(f0, f1, near=near, radius=420, zone=(-170, 170), allow=lambda te: False)
    tr["front"].bake(f0, f1, near=near, radius=420, zone=(-60, 60), allow=lambda te: False)

    # start just behind the deck (hidden from this side), crawl in under it and ease to a stop
    starts = {0: (26.0, 9.0, 16.5), 1: (44.0, 8.0, 16.0)}

    def carrier_x(k, s):
        a, s0, s1 = starts[k]
        u = min(1.0, max(0.0, (s - s0) / (s1 - s0)))
        return lerp(a, CARRIER_PLAN[k][1], smooth(u))

    def pf(f):
        s = (f - RC0) / 30.0
        lighting.apply_state(S["scene"], "SUNSET", "NIGHT", smooth(s / 2.8))
        u = smooth((s - RC_BAR[0]) / (RC_BAR[1] - RC_BAR[0]))
        for ob in bars:
            ob.hide_render = u <= 0.0
            ob.location.z = -1.7 * (1.0 - u)
        beacon.inputs[1].default_value = beacon_k * (1.0 if (f // 8) % 2 == 0 else 0.12)
        for i, L in enumerate(floods):
            k = smooth((s - (RC_FLOOD + i * 0.45)) / 0.18)
            L.data.energy *= k
            if heads[i] is not None:
                heads[i].inputs[1].default_value = 16.0 * k
        kf = smooth((s - (RC_FLOOD + 1.9)) / 0.6)
        for ob in fills:
            ob.data.energy *= kf
        for k in (0, 1):
            x = carrier_x(k, s)
            _place_carrier(bpy.data.objects[f"Carrier{k}"], x, 0.0, 0.0, starts[k][0] - x)
    return dict(f0=f0, f1=f1, per_frame=pf,
                anchors={"C7": lambda f: (0, -10, 9), "C8": lambda f: (carrier_x(0, (f - RC0) / 30.0), -14, 2.4)})


def S08R(S, cam):
    """Lift, crack, V, 13 s, same framing as the reference: deck lifts (0.8-3 s), the red crack line
    appears across it (3 s), dust bursts (4-6 s), the deck slowly bends into a V (4.5-10 s), hold."""
    f0, f1 = BD0, _bd(BD_LEN) - 1
    c = geo.collection("Construction")
    _carriers_s07(S, c)
    _barriers(c)
    _night_worklights(c)
    m0 = bpy.data.objects["Mast0"]
    for ob in [m0] + list(m0.children_recursive):
        ob.hide_render = True
    lighting.floodlight("FloodDeck", (-30, -40, 24), (0, 0, 8), energy=6000.0, spot=40, shadow=False)
    lighting.street_lights_near((-20, 0, 0), radius=240, max_n=34)
    crack = geo.box_obj("CrackBand", (0, 0, DECK_Z + 0.25), (34, 1.4, 0.3), M["hl_red"], geo.collection("FX"))
    # reference: thin dust wisps rising off the crack line, not a cloud
    dust = Dust(c, [(_bd(3.6), 120, (-11, 0, 9.6), 5), (_bd(3.9), 125, (-4, 0.5, 9.6), 6), (_bd(4.3), 120, (3, -0.5, 9.6), 6),
                    (_bd(4.7), 115, (10, 0, 9.6), 5), (_bd(6.5), 110, (0, 0, 9.0), 6)],
                    color=(0.8, 0.72, 0.6), density=0.06, glow=0.03)
    # reference framing: high above the end of the span looking down along the deck, so its top
    # surface fills the middle of the frame and the V fold across it reads; carriers underneath
    path = CamPath([(f0 - 1, (-47, -41, 27), (0, 5, 4), 24), (_bd(6.5), (-45, -38, 26.5), (1, 6, 4), 24),
                    (f1 + 1, (-43, -35, 26), (2, 7, 4), 24)], ease={0: "smooth", 1: "smooth"})
    near = _setup_cam(cam, path, f0, f1)
    _traffic(S, f0, f1, near, "closed", radius=400)
    ev = S["scene"].eevee                    # finer volume grid: the dust is close to camera here
    ev.volumetric_tile_size = "4"
    ev.volumetric_samples = 128
    ev.volumetric_end = 400.0

    def pf(f):
        s = (f - BD0) / 30.0
        lighting.apply_state(S["scene"], "NIGHT")
        lift = 0.6 * smooth((s - 0.8) / 2.2)
        b = smooth((s - 4.5) / 5.5)
        phi = V_PHI * b
        sag = V_SAG * b
        for k in (0, 1):
            _place_carrier(bpy.data.objects[f"Carrier{k}"], CARRIER_PLAN[k][1], 0.0, 0.0, 0.0)
            fr = bpy.data.objects.get(f"Carrier{k}_Frames")
            if fr:
                fr.location.z = lift
        _deck_v(S, lift, phi, sag)
        a = smooth((s - 3.0) / 0.5) * (0.55 + 0.45 * math.sin(s * 7.0) ** 2) * (1 - smooth((s - 11.3) / 1.2))
        _fade_mat(M["hl_red"], a * 0.42)
        crack.hide_render = a < 0.01
        crack.location.z = DECK_Z + lift - sag + 0.3
        dust.update(f)
    return dict(f0=f0, f1=f1, per_frame=pf, anchors={"C9": lambda f: (0, 0, 9)})


SHOTS = dict(S01=S01, S02=S02, S03=S03, S04=S04, S05=S05, S06=S06, S07=S07, S08=S08, S09=S09,
             S10=S10, S11=S11, S12=S12, S13=S13, S14=S14, S15=S15, S06R=S06R, S08R=S08R)
