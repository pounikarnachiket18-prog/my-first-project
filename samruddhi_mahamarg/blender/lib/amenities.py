"""Wayside amenities beside the expressway: a fuel station and a hotel / food plaza served by a slip road.

Fictional and unbranded (no real oil-company or hotel marks). Built on the LEFT of a carriageway
(India drives on the left), following the carriageway even where it curves.

    amenities.plaza(col, M, path, s_c, name="plazaN")  ->  dict(slip=Path, keep_out=(x, y, r), glow=[materials])
"""
import bpy, math, random
from mathutils import Vector
from . import roads as R, props
from .vehicles import _mat, make_car, CAR_COLOURS

SLIP = dict(lanes=1, lane_w=4.5, shoulder_left=1.0, shoulder_right=1.0, edge_left="yellow", edge_right="white",
            barrier_left=False, barrier_right=False, thickness=0.3)


def _frame(path, s, off):
    p, t = path.at(s)
    L = Vector((-t.y, t.x, 0))
    return p + L * off, t, L


def _box(name, path, s, off, along, across, h, z0, mat, col, lift=0.0):
    c, t, L = _frame(path, s, off)
    return R.box_oriented(name, Vector((c.x, c.y, z0 + h / 2 + lift)), t, L, along, across, h, mat, col)


def _facing(v):
    """props.panel facing angle for a sign whose face points along v"""
    return math.degrees(math.atan2(v.y, v.x))


def plaza(col, M, path, s_c, name="plaza", seed=1):
    rnd = random.Random(seed)
    g = bpy.data.collections.new(name)
    col.children.link(g)
    mats = dict(
        white=_mat("amen_white", (0.80, 0.80, 0.78), 0.5),
        cream=_mat("amen_cream", (0.78, 0.66, 0.46), 0.7),
        green=_mat("amen_green", (0.02, 0.32, 0.12), 0.45),
        maroon=_mat("amen_maroon", (0.36, 0.04, 0.05), 0.5),
        tile=_mat("amen_tile", (0.45, 0.12, 0.05), 0.75),
        glass=_mat("amen_glass", (0.05, 0.07, 0.08), 0.08, emit=(1.0, 0.72, 0.38), es=0.0),
        under=_mat("amen_canopy_light", (0.9, 0.9, 0.88), 0.4, emit=(1.0, 0.97, 0.9), es=0.0),
        pad=M["asphalt"], kerb=M["concrete"],
    )
    # ---- slip road (diverge, run past the plaza, merge back)
    lane0 = 3.5                           # outer-lane centre of the 3-lane carriageway
    prof = [(-330, lane0), (-270, 6.0), (-215, 13.0), (-165, 25.0), (-125, 32.0),
            (125, 32.0), (165, 25.0), (215, 13.0), (270, 6.0), (330, lane0)]
    pts = [_frame(path, s_c + ds, off)[0] for ds, off in prof]
    slip = R.catmull([(v.x, v.y) for v in pts], step=1.5)
    for v in slip.p:
        v.z = 0.012
    R.build_road(slip, R.RoadSpec(**SLIP), M, g, name + "_slip", embank=False, piers=False,
                 start_taper=40, end_taper=40)
    # ---- forecourt pad between slip road and buildings (follows the carriageway)
    sp = R.slice_path(path, s_c - 112, s_c + 112)
    R.strip(sp, 110.0, 35.0, 0.03, 0.03, mats["pad"], g, name + "_pad")
    R.strip(sp, 35.0, 34.4, 0.03, 0.18, mats["kerb"], g, name + "_kerb")
    R.strip(sp, 110.6, 110.0, 0.03, 0.18, mats["kerb"], g, name + "_kerb_back")
    # landscaped islands: between the pumps and the store, and along the hotel car park
    for (a0, a1, o0, o1) in ((-100, -8, 79.5, 75.5), (8, 100, 71.5, 68.5), (-4, 4, 108, 40)):
        isl = R.slice_path(path, s_c + a0, s_c + a1)
        R.strip(isl, o0, o1, 0.2, 0.2, M["grass"], g, name + "_island")
        R.strip(isl, o0, o0, 0.03, 0.2, mats["kerb"], g, name + "_island_k")
        R.strip(isl, o1, o1, 0.2, 0.03, mats["kerb"], g, name + "_island_k")

    # ---- fuel station (upstream half)
    fs = s_c - 52
    canopy_off, cw, cl = 62.0, 20.0, 36.0
    for da in (-14, 0, 14):
        for dl in (-6.5, 6.5):
            _box(f"{name}_col", path, fs + da, canopy_off + dl, 0.6, 0.6, 6.0, 0.0, mats["white"], g)
    _box(f"{name}_canopy", path, fs, canopy_off, cl, cw, 1.3, 6.0, mats["white"], g)
    _box(f"{name}_canopy_lit", path, fs, canopy_off, cl - 0.6, cw - 0.6, 0.05, 5.97, mats["under"], g)
    _box(f"{name}_canopy_band", path, fs, canopy_off, cl + 0.1, cw + 0.1, 0.35, 6.5, mats["green"], g)
    # fascia boards on the road-facing edge and the two ends
    c, t, L = _frame(path, fs, canopy_off - cw / 2 - 0.08)
    props.panel("fuel_fascia", (c.x, c.y, 6.65), _facing(-L), g, scale=0.9, name=name + "_fascia_side")
    for sgn in (-1, 1):
        c, t, L = _frame(path, fs + sgn * (cl / 2 + 0.08), canopy_off)
        props.panel("fuel_fascia", (c.x, c.y, 6.65), _facing(t * sgn), g, scale=0.9, name=name + "_fascia_end")
    # pump islands
    for da in (-10, 10):
        for dl in (-4.0, 4.0):
            _box(f"{name}_island", path, fs + da, canopy_off + dl, 7.0, 1.4, 0.25, 0.0, mats["kerb"], g)
            for dp in (-1.8, 1.8):
                _box(f"{name}_pump", path, fs + da + dp, canopy_off + dl, 0.9, 0.6, 1.9, 0.25, mats["green"], g)
                _box(f"{name}_pumptop", path, fs + da + dp, canopy_off + dl, 0.92, 0.62, 0.35, 2.15, mats["white"], g)
    # kiosk / convenience store
    _box(f"{name}_kiosk", path, fs, 92.0, 18.0, 9.0, 4.2, 0.0, mats["white"], g)
    _box(f"{name}_kiosk_band", path, fs, 92.0, 18.2, 9.2, 0.8, 3.6, mats["green"], g)
    _box(f"{name}_kiosk_glass", path, fs, 87.45, 12.0, 0.12, 2.4, 0.4, mats["glass"], g)
    # price totem near the diverge, facing approaching traffic
    c, t, L = _frame(path, s_c - 150, 42.0)
    props.panel("fuel_totem", (c.x, c.y, 3.45), _facing(-t), g, scale=1.6, name=name + "_totem")
    _box(f"{name}_totem_back", path, s_c - 150 + 0.2, 42.0, 0.3, 2.1, 6.2, 0.0, mats["green"], g)

    # ---- hotel / food plaza (downstream half)
    hs = s_c + 55
    hotel_off = 98.0
    _box(f"{name}_hotel", path, hs, hotel_off, 46.0, 16.0, 8.4, 0.0, mats["cream"], g)
    _box(f"{name}_hotel_parapet", path, hs, hotel_off, 46.6, 16.6, 0.7, 8.4, mats["maroon"], g)
    for z0 in (0.5, 4.8):                                   # glazed ground floor + upper window band
        _box(f"{name}_hotel_glass", path, hs, hotel_off - 8.06, 40.0, 0.12, 2.6, z0, mats["glass"], g)
    # sloping tiled verandah roof over the entrance (Konkan style)
    c, t, L = _frame(path, hs, hotel_off - 11.5)
    ob = R.box_oriented(f"{name}_verandah", Vector((c.x, c.y, 4.0)), t, L, 30.0, 7.5, 0.35, mats["tile"], g)
    ob.rotation_mode = "AXIS_ANGLE"
    ob.data.transform(__import__("mathutils").Matrix.Translation(-Vector((c.x, c.y, 4.0))))
    ob.location = (c.x, c.y, 4.0)
    ob.rotation_axis_angle = (math.radians(-12), t.x, t.y, 0.0)
    for da in (-13, -4.5, 4.5, 13):
        _box(f"{name}_verandah_post", path, hs + da, hotel_off - 14.6, 0.35, 0.35, 3.3, 0.0, mats["white"], g)
    # rooftop name board facing the expressway
    c, t, L = _frame(path, hs, hotel_off - 6.0)
    props.panel("hotel_sign", (c.x, c.y, 10.6), _facing(-L), g, scale=1.5, name=name + "_hotel_sign")
    for da in (-4.0, 4.0):
        _box(f"{name}_sign_leg", path, hs + da, hotel_off - 5.8, 0.2, 0.2, 1.2, 8.4, mats["white"], g)
    # parked cars, nose-in to the verandah
    for i, da in enumerate(range(-20, 24, 5)):
        if rnd.random() < 0.3:
            continue
        c, t, L = _frame(path, hs + da, hotel_off - 21.0)
        car = make_car(f"{name}_parked{i}", rnd.choice(CAR_COLOURS), g, rnd.choice(["hatch", "suv"]))
        car.location = (c.x, c.y, 0.03)
        car.rotation_euler.z = math.atan2(L.y, L.x) - math.pi / 2       # front (+Y) towards the hotel
    # a couple of cars at the pumps
    for i, (da, dl) in enumerate(((-6, 0.0), (8, 8.0))):
        c, t, L = _frame(path, fs + da, canopy_off - 4.0 + dl)
        car = make_car(f"{name}_fuelling{i}", rnd.choice(CAR_COLOURS), g, "suv" if i else "hatch")
        car.location = (c.x, c.y, 0.03)
        car.rotation_euler.z = math.atan2(t.y, t.x) - math.pi / 2

    centre, _, _ = _frame(path, s_c, 80.0)
    return dict(slip=slip, keep_out=(centre.x, centre.y, 135.0), glow=[mats["glass"], mats["under"]], col=g)


def ahead_sign(col, M, path, s, off=11.5):
    """'FUEL & FOOD AHEAD' advance sign on the left verge"""
    c, t, L = _frame(path, s, off)
    return props.post_sign(col, M, "amenity_ahead", (c.x, c.y), facing_deg=_facing(-t))
