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


TOLL_X = -680.0            # on the cross road, west of the last ramp merge: an exit toll for traffic leaving


def toll_plaza(col, M, eb, wb, x=TOLL_X, name="toll"):
    """generic barrier toll plaza across both carriageways of the cross road (no agency name, logo or
    rates). Booth islands sit on the lane lines so the three lanes each way stay drivable; arms are up."""
    g = bpy.data.collections.new(name)
    col.children.link(g)
    mats = dict(
        white=_mat("amen_white", (0.80, 0.80, 0.78), 0.5),
        cream=_mat("amen_cream", (0.78, 0.66, 0.46), 0.7),
        maroon=_mat("amen_maroon", (0.36, 0.04, 0.05), 0.5),
        glass=_mat("amen_glass", (0.05, 0.07, 0.08), 0.08, emit=(1.0, 0.72, 0.38), es=0.0),
        under=_mat("amen_canopy_light", (0.9, 0.9, 0.88), 0.4, emit=(1.0, 0.97, 0.9), es=0.0),
        yellow=_mat("toll_kerb", (0.85, 0.65, 0.05), 0.6),
        arm=_mat("toll_arm", (0.75, 0.05, 0.04), 0.4),
        steel=M["metal_grey"],
    )
    s = min(((v.x - x) ** 2 + (v.y - 8.0) ** 2, d) for v, d in zip(eb.p, eb.d))[1]
    _, t, L = _frame(eb, s, 0.0)
    WBC = -16.0                                   # WB carriageway centre, in EB's lateral frame
    islands = [5.25, 1.75, -1.75, -5.25, WBC - 5.25, WBC - 1.75, WBC + 1.75, WBC + 5.25]
    for i, off in enumerate(islands):
        heading = 1 if off > -8 else -1           # EB traffic runs +t, WB runs -t
        _box(f"{name}_isl{i}", eb, s, off, 16.0, 1.1, 0.25, 0.0, mats["yellow"], g)
        _box(f"{name}_booth{i}", eb, s + 2.0 * heading, off, 2.6, 1.0, 2.5, 0.25, mats["cream"], g)
        _box(f"{name}_bwin{i}", eb, s + 2.0 * heading, off, 2.62, 1.02, 0.8, 1.45, mats["glass"], g)
        _box(f"{name}_broof{i}", eb, s + 2.0 * heading, off, 3.0, 1.3, 0.15, 2.75, mats["maroon"], g)
        for ds in (-5.5, 5.5):
            _box(f"{name}_col{i}_{int(ds)}", eb, s + ds, off, 0.45, 0.45, 5.75, 0.25, mats["white"], g)
        # raised barrier arm on the entry side of the booth
        _box(f"{name}_arm{i}", eb, s - 1.2 * heading, off + (0.3 if heading > 0 else -0.3), 0.1, 0.1, 3.0, 1.0,
             mats["arm"], g)
    _box(f"{name}_median", eb, s, -8.0, 22.0, 4.4, 0.25, 0.0, mats["yellow"], g)
    _box(f"{name}_mbooth", eb, s, -8.0, 4.0, 2.6, 2.6, 0.25, mats["cream"], g)
    # canopy: slab, lit soffit, fascia boards on both faces
    _box(f"{name}_canopy", eb, s, -8.0, 14.0, 37.5, 0.8, 6.0, mats["white"], g)
    _box(f"{name}_soffit", eb, s, -8.0, 13.6, 37.1, 0.05, 5.97, mats["under"], g)
    for sgn in (-1, 1):
        c, _, _ = _frame(eb, s + sgn * 7.08, -8.0)
        props.panel("toll_fascia", (c.x, c.y, 6.95), _facing(t * sgn), g, scale=1.0, name=f"{name}_fascia{sgn}")
    # lane-open signals under the canopy edge, facing the approaching traffic
    for off, sgn in [(o, -1) for o in (3.5, 0.0, -3.5)] + [(o, 1) for o in (WBC + 3.5, WBC, WBC - 3.5)]:
        c, _, _ = _frame(eb, s + sgn * 6.9, off)
        props.panel("toll_lane", (c.x, c.y, 5.35), _facing(t * sgn), g, scale=0.8, name=f"{name}_sig{int(off)}")
    # toll office beside the WB carriageway
    _box(f"{name}_office", eb, s, WBC - 26.0, 14.0, 8.0, 3.6, 0.0, mats["cream"], g)
    _box(f"{name}_oroof", eb, s, WBC - 26.0, 15.0, 9.0, 0.3, 3.6, mats["maroon"], g)
    _box(f"{name}_owin", eb, s, WBC - 21.95, 10.0, 0.1, 1.2, 1.2, mats["glass"], g)
    # "toll plaza ahead" boards on each approach's left verge
    for path, back in ((eb, 260.0), (wb, 90.0)):
        yc = 8.0 if path is eb else -8.0
        sp = min(((v.x - x) ** 2 + (v.y - yc) ** 2, d) for v, d in zip(path.p, path.d))[1]
        c, tt, LL = _frame(path, sp - back, 10.5)
        props.post_sign(g, M, "toll_ahead", (c.x, c.y), facing_deg=_facing(-tt))
    c, _, _ = _frame(eb, s, -8.0)
    return dict(keep_out=(c.x, c.y, 48.0), glow=[mats["glass"], mats["under"]], col=g)
