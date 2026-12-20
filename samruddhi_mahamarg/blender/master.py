"""Master scene: interchange (by story stage) + countryside + signs + lights + traffic + hero car.

    import master; info = master.build(stages=(...))
"""
import bpy, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib import roads as R, materials, interchange as X, env, props, vehicles, amenities, village  # noqa: E402

PLAZA_S = 1000.0          # wayside amenities this far before the interchange, on each carriageway

ALL = ("A_ground", "B_bridge", "loops", "outer")

# roadside dhabas and petrol pumps where the shots actually look (front-edge point, facing the road)
ROADSIDE = [
    ("dhaba", (-63, 318), 0, dict(sign="dhaba_a", wall="wall_a", roof="tin", seed=1)),
    ("pump", (-73, -215), 0, dict(seed=2)),
    ("pump", (47, -200), 180, dict(seed=3)),
    ("dhaba", (48, 345), 180, dict(sign="dhaba_b", wall="wall_b", roof="tin2", seed=4)),
    ("pump", (-630, 26), -90, dict(seed=5)),
    ("dhaba", (-612, -28), 90, dict(sign="dhaba_c", wall="wall_c", roof="tin", seed=6)),
    ("dhaba", (630, -26), 90, dict(sign="dhaba_a", wall="wall_b", roof="tin2", seed=7)),
    ("pump", (640, 26), -90, dict(seed=8)),
]


def setup_render(scene, engine="CYCLES", samples=32, pct=100, res=(1080, 1920)):
    r = scene.render
    r.engine = engine
    r.resolution_x, r.resolution_y = res
    r.resolution_percentage = pct
    r.fps = 30
    scene.view_settings.view_transform = "Standard"      # stylised, saturated (reference look)
    scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.85
    if engine == "CYCLES":
        scene.cycles.device = "CPU"
        scene.cycles.samples = samples
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 4
        scene.cycles.diffuse_bounces = 2
        scene.cycles.glossy_bounces = 2
        scene.cycles.transmission_bounces = 2
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = 0.05
        r.use_persistent_data = True
    else:
        ee = scene.eevee
        ee.taa_render_samples = samples
        try:
            ee.use_shadows = True
            ee.use_raytracing = True
        except Exception:
            pass


def build(stages=ALL, with_trees=True, with_traffic=True, sun=(42, 150), sun_strength=2.3, sky_strength=0.11,
          with_amenities=True, grow=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    M = materials.palette()
    world_col = bpy.data.collections.new("World")
    scene.collection.children.link(world_col)
    road_col = bpy.data.collections.new("Roads")
    scene.collection.children.link(road_col)
    paths = X.build(road_col, M, stages=stages, grow=grow)

    env.ground(world_col, M)
    road_list = [p for p in paths.values() if hasattr(p, "p")]
    sig = bpy.data.collections.new("Signs")
    scene.collection.children.link(sig)
    keep_out, plazas = [], {}
    if with_amenities and "NB" in paths:
        amen = bpy.data.collections.new("Amenities")
        scene.collection.children.link(amen)
        for key in ("NB", "SB"):
            p = paths[key]
            pl = amenities.plaza(amen, M, p, p.sc - PLAZA_S, name=f"plaza_{key}", seed=3 if key == "NB" else 8)
            amenities.ahead_sign(sig, M, p, p.sc - PLAZA_S - 600)
            plazas[key] = pl
            road_list.append(pl["slip"])
            keep_out.append(pl["keep_out"])
    if with_amenities:
        toll = amenities.toll_plaza(amen if "NB" in paths else world_col, M, paths["EB"], paths["WB"])
        keep_out.append(toll["keep_out"])
        plazas["toll"] = toll
        for i, (kind, xy, face, kw) in enumerate(ROADSIDE):
            fn = amenities.dhaba if kind == "dhaba" else amenities.petrol_pump
            r = fn(amen if "NB" in paths else world_col, xy, face, name=f"{kind}{i}", **kw)
            keep_out.append(r["keep_out"])
    ring = [R.Path([(x + r * math.cos(a / 12 * math.tau), y + r * math.sin(a / 12 * math.tau), 0) for a in range(13)])
            for (x, y, r) in keep_out]
    gz = env.knolls(world_col, M, X.alignment_arcs(), road_list + ring)
    if with_amenities and "NB" in paths:
        keep_out += village.countryside(world_col, M, road_list, keep_out, gz)
        village.dhaba_extras(amen, [(xy, face) for kind, xy, face, kw in ROADSIDE if kind == "dhaba"])
    if with_trees:
        env.trees(world_col, M, road_list, count=5200, radius=2000, ground_z=gz, keep_out=keep_out)
    env.hills(world_col, M)
    env.sky_and_sun(scene, sun_elev=sun[0], sun_rot=sun[1], sun_strength=sun_strength, sky_strength=sky_strength)

    if "NB" in paths:
        nb, sb = paths["NB"], paths["SB"]
        # NB (towards Mumbai): name + destination gantry, speed limit, safe-distance, bridge-ahead, SOS
        props.gantry(sig, M, -160, -16.6, -1.6, [("gantry_name", -12.4), ("gantry_mumbai", -5.0)])
        props.post_sign(sig, M, "speed_120", (-18.0, -300), extra=("speed_plate", 0.15))
        props.post_sign(sig, M, "safe_distance", (-18.5, -420))
        props.post_sign(sig, M, "bridge_ahead", (-18.5, -95))
        props.post_sign(sig, M, "emergency", (-18.5, -560))
        props.gantry(sig, M, 160, 1.6, 16.6, [("gantry_nagpur", 5.0), ("gantry_name", 12.4)], facing_deg=90)
        props.street_lights(sig, M, nb, offset=-8.0, s0=nb.sc - 420, s1=nb.sc - 40)
        props.street_lights(sig, M, nb, offset=-8.0, s0=nb.sc + 40, s1=nb.sc + 420)
        for p in (nb, sb):                       # lit approaches past the wayside amenities
            props.street_lights(sig, M, p, offset=-8.0, s0=p.sc - PLAZA_S - 360, s1=p.sc - PLAZA_S + 360)
    if "loops" in stages:
        # exit + curve warnings before the NW loop (NB traffic), on the first verge spot clear of every road
        built = built_roads(paths, stages)
        props.post_sign(sig, M, "exit", clear_spot(built, [(x, -70) for x in (-22.5, -28.5, -37.0, -44.0, -52.0)]))
        props.post_sign(sig, M, "warn_curve", clear_spot(built, [(x, 40) for x in (-22.0, -28.5, -37.0, -44.0, -52.0)]),
                        extra=("sharp_curve", 0.15), scale=1.0)

    if "NB" in paths:
        extra_signs_and_lights(sig, M, paths, stages, hidden=set(grow or {}))

    if with_traffic:
        vehicles.traffic_fleet(scene.collection)
    car = vehicles.link_hero(scene)
    return dict(scene=scene, M=M, paths=paths, car=car, plazas=plazas, ground_z=gz)


def built_roads(paths, stages):
    keys = ["NB", "SB"]
    keys += ["EB", "WB"] if "B_bridge" in stages else []
    keys += ["EB0", "WB0"] if "B_atgrade" in stages else []
    for st, names in (("outer", [f"outer{k}" for k in range(4)]), ("loops", [f"loop{k}" for k in range(4)]),
                      ("cd", ["cd0", "cd2"]), ("exitlane", ["exitc0", "exitc2"])):
        if st in stages:
            keys += names
    return [paths[k] for k in keys if k in paths]


def clear_spot(roads, candidates, clear=9.0):
    """first candidate plan point at least `clear` m from every road centreline"""
    for x, y in candidates:
        if all(min((v.x - x) ** 2 + (v.y - y) ** 2 for v in p.p) > clear * clear for p in roads):
            return (x, y)
    return candidates[-1]


def camera(scene, name="CAM", lens=30):
    cam = bpy.data.objects.get(name)
    if not cam:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        scene.collection.objects.link(cam)
    cam.data.lens = lens
    cam.data.clip_end = 12000
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height = 24 * 16 / 9 * 0.5625 * 1.0 if False else 24
    scene.camera = cam
    return cam


def aim(cam, loc, target):
    from mathutils import Vector
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def extra_signs_and_lights(sig, M, paths, stages, hidden=()):
    """more median lighting (cross road, expressway beyond the interchange, ramps) and bilingual
    road-safety boards on the left verges. Boards carry no distances or exit numbers."""
    import math as _m
    roads = [p for k, p in paths.items() if hasattr(p, "p")]
    nb, sb = paths["NB"], paths["SB"]
    for a, b in ((nb.sc - 900, nb.sc - 420), (nb.sc + 420, nb.sc + 900)):
        props.street_lights(sig, M, nb, offset=-8.0, s0=a, s1=b)
    if "EB" in paths:
        eb = paths["EB"]
        for a, b in ((eb.sc - 780, eb.sc - 60), (eb.sc + 60, eb.sc + 780)):
            props.street_lights(sig, M, eb, offset=-8.0, s0=a, s1=b)
    for k in ("outer0", "outer1", "outer2", "outer3"):
        if k in paths and k not in hidden and "outer" in stages:
            p = paths[k]
            props.street_lights(sig, M, p, offset=-6.8, s0=60, s1=p.length - 60, spacing=55, height=10.0, double=False)
    if "loops" in stages:
        for k in ("loop0", "loop1", "loop2", "loop3"):
            if k in paths and k not in hidden:
                p = paths[k]
                props.street_lights(sig, M, p, offset=-6.3, s0=40, s1=p.length - 40, spacing=50, height=10.0, double=False)
                chevrons(sig, M, p)

    def place(key, cands, facing, extra=None):
        xy = clear_spot(roads, cands, clear=12.0)
        if all(min((v.x - xy[0]) ** 2 + (v.y - xy[1]) ** 2 for v in r.p) > 144 for r in roads):
            props.post_sign(sig, M, key, xy, facing_deg=facing, extra=extra)

    # NB (heading +Y): left verge is -X
    place("seatbelt", [(-19.0, -640), (-19.0, -660)], -90)
    place("lane_disc", [(-19.0, -760), (-19.0, -780)], -90)
    place("no_drink", [(-19.0, -860), (-19.0, -880)], -90)
    place("take_break", [(-19.0, 640), (-19.0, 660), (-22.0, 640)], -90)
    place("happy_journey", [(-19.0, 760), (-19.0, 780)], -90)
    place("no_overtake", [(-19.0, -120), (-30.0, -120), (-19.0, 230), (-24.0, 230)], -90)
    place("speed_120", [(-19.0, 520), (-19.0, 540)], -90, extra=("speed_plate", 0.15))
    # SB (heading -Y): left verge is +X
    place("seatbelt", [(19.0, 640), (19.0, 660)], 90)
    place("lane_disc", [(19.0, 760), (19.0, 780)], 90)
    place("no_drink", [(19.0, -640), (19.0, -660)], 90)
    place("happy_journey", [(19.0, -760), (19.0, -780)], 90)
    place("speed_120", [(19.0, -520), (19.0, -540)], 90, extra=("speed_plate", 0.15))
    place("safe_distance", [(19.0, 240), (24.0, 240), (19.0, -240), (24.0, -240)], 90)
    if "EB" in paths:
        # EB (heading +X): left verge is +Y; WB (heading -X): left verge is -Y
        place("amenity_ahead", [(-760, 19.0), (-740, 19.0)], 180)
        place("seatbelt", [(-470, 30.0), (-450, 30.0), (-470, 36.0)], 180)
        place("take_break", [(470, 30.0), (450, 30.0), (470, 36.0)], 180)
        place("amenity_ahead", [(760, -19.0), (740, -19.0)], 0)
        place("lane_disc", [(470, -30.0), (450, -30.0), (470, -36.0)], 0)
        place("happy_journey", [(-470, -30.0), (-450, -30.0), (-470, -36.0)], 0)


def chevrons(sig, M, p, every=22.0, off=7.6):
    """yellow/black chevron boards along the outside of a loop ramp, facing oncoming traffic"""
    from mathutils import Vector as _V
    import math as _m
    cx = sum(v.x for v in p.p) / len(p.p)
    cy = sum(v.y for v in p.p) / len(p.p)
    s = 25.0
    while s < p.length - 25.0:
        q, t = p.at(s)
        L = _V((-t.y, t.x, 0))
        out = L if ((q.x + L.x - cx) ** 2 + (q.y + L.y - cy) ** 2) > ((q.x - cx) ** 2 + (q.y - cy) ** 2) else -L
        c = q + out * off
        key = "chevron" if (out - L).length < 1e-6 else "chevron_l"     # arrows point into the turn
        props.post_sign(sig, M, key, (c.x, c.y), facing_deg=_m.degrees(_m.atan2(-t.y, -t.x)), height=0.9 + q.z)
        s += every
