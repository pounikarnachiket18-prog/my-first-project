"""Master scene: interchange (by story stage) + countryside + signs + lights + traffic + hero car.

    import master; info = master.build(stages=(...))
"""
import bpy, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib import roads as R, materials, interchange as X, env, props, vehicles, amenities  # noqa: E402

PLAZA_S = 1000.0          # wayside amenities this far before the interchange, on each carriageway

ALL = ("A_ground", "B_bridge", "loops", "outer")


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
    ring = [R.Path([(x + r * math.cos(a / 12 * math.tau), y + r * math.sin(a / 12 * math.tau), 0) for a in range(13)])
            for (x, y, r) in keep_out]
    gz = env.knolls(world_col, M, X.alignment_arcs(), road_list + ring)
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
