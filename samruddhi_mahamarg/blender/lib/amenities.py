"""Wayside amenities beside the expressway: a fuel station and a hotel / food plaza served by a slip road.

Fictional and unbranded (no real oil-company or hotel marks). Built on the LEFT of a carriageway
(India drives on the left), following the carriageway even where it curves.

    amenities.plaza(col, M, path, s_c, name="plazaN")  ->  dict(slip=Path, keep_out=(x, y, r), glow=[materials])
"""
import bpy, math, random
from mathutils import Vector
from . import roads as R, props
from .vehicles import _mat, make_car, make_truck, CAR_COLOURS, TRUCK_COLOURS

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


# ------------------------------------------------------------------ roadside dhabas + compact petrol pumps
# Placed in plan coordinates (x, y) with `face` = the direction from the building towards the road, so
# they can sit wherever a shot actually looks. Fictional names only, no oil-company or chain branding.

def _lf(origin, face_deg):
    """local frame: a = along the road (left-to-right seen from the road), b = away from the road"""
    f = math.radians(face_deg)
    n = Vector((-math.cos(f), -math.sin(f), 0))        # away from road
    t = Vector((-n.y, n.x, 0))
    o = Vector((origin[0], origin[1], 0))
    return o, t, n


def _lbox(name, fr, a, b, la, lb, h, z0, mat, col):
    o, t, n = fr
    return R.box_oriented(name, o + t * a + n * b + Vector((0, 0, z0 + h / 2)), t, n, la, lb, h, mat, col)


def _lcyl(name, fr, a, b, r, h, z0, mat, col, seg=16):
    import bmesh
    from mathutils import Matrix
    o, t, n = fr
    c = o + t * a + n * b
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h,
                          matrix=Matrix.Translation((0, 0, z0 + h / 2)))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.location = (c.x, c.y, 0)
    col.objects.link(ob)
    return ob


def _tilt_roof(name, fr, a, b, la, lb, z_lo, z_hi, th, mat, col):
    """sloping sheet: low edge on the road side (b - lb/2), high edge at the back"""
    o, t, n = fr
    c = o + t * a + n * b + Vector((0, 0, (z_lo + z_hi) / 2))
    ang = math.atan2(z_hi - z_lo, lb)
    up = Vector((0, 0, 1))
    nn = (n * math.cos(ang) + up * math.sin(ang)).normalized()
    nup = t.cross(nn).normalized()
    if nup.z < 0:
        nup = -nup
    V = []
    for dz in (-th / 2, th / 2):
        for da, db in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            V.append(c + t * (da * la / 2) + nn * (db * (lb / math.cos(ang)) / 2) + nup * dz)
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return R._obj(name, V, F, mat, col)


def _dmats():
    return dict(
        dirt=_mat("dhaba_dirt", (0.40, 0.30, 0.19), 0.95),
        wall_a=_mat("dhaba_wall_a", (0.10, 0.55, 0.55), 0.8),
        wall_b=_mat("dhaba_wall_b", (0.80, 0.45, 0.10), 0.8),
        wall_c=_mat("dhaba_wall_c", (0.75, 0.30, 0.40), 0.8),
        brick=_mat("dhaba_brick", (0.50, 0.16, 0.08), 0.9),
        tin=_mat("dhaba_tin", (0.10, 0.28, 0.55), 0.35, metal=0.4),
        tin2=_mat("dhaba_tin_red", (0.55, 0.12, 0.08), 0.35, metal=0.4),
        wood=_mat("dhaba_wood", (0.30, 0.17, 0.07), 0.8),
        rope=_mat("dhaba_rope", (0.78, 0.66, 0.42), 0.95),
        tank=_mat("dhaba_tank", (0.03, 0.03, 0.03), 0.6),
        clay=_mat("dhaba_clay", (0.55, 0.30, 0.15), 0.9),
        white=_mat("amen_white", (0.80, 0.80, 0.78), 0.5),
        green=_mat("amen_green", (0.02, 0.32, 0.12), 0.45),
        bulb=_mat("amen_bulb", (1.0, 0.85, 0.5), 0.4, emit=(1.0, 0.75, 0.35), es=0.0),
        under=_mat("amen_canopy_light", (0.9, 0.9, 0.88), 0.4, emit=(1.0, 0.97, 0.9), es=0.0),
        glass=_mat("amen_glass", (0.05, 0.07, 0.08), 0.08, emit=(1.0, 0.72, 0.38), es=0.0),
    )


def dhaba(col, origin, face_deg, name="dhaba", sign="dhaba_a", wall="wall_a", roof="tin", seed=1, trucks=2):
    """open-fronted roadside dhaba: tin roof on wooden posts, painted back wall, kitchen with tandoor,
    rooftop water tank, charpoys out front, painted name board, trucks parked on the dirt apron."""
    rnd = random.Random(seed)
    g = bpy.data.collections.new(name)
    col.children.link(g)
    m = _dmats()
    fr = _lf(origin, face_deg)
    o, t, n = fr
    _lbox(name + "_apron", fr, 0, 17, 50, 34, 0.04, 0.0, m["dirt"], g)
    # shed: back + side walls, posts, sloping tin roof
    _lbox(name + "_back", fr, 0, 29.8, 26, 0.35, 3.6, 0.0, m[wall], g)
    for sa in (-1, 1):
        _lbox(name + "_side", fr, sa * 12.85, 25.5, 0.3, 8.6, 3.3, 0.0, m[wall], g)
    _lbox(name + "_plinth", fr, 0, 25.5, 26, 9.0, 0.3, 0.0, m["white"], g)
    for k in range(7):
        _lbox(f"{name}_post{k}", fr, -12 + 4 * k, 21.2, 0.25, 0.25, 3.0, 0.3, m["wood"], g)
    _tilt_roof(name + "_roof", fr, 0, 25.2, 27.5, 10.6, 3.2, 4.0, 0.12, m[roof], g)
    # kitchen block, tandoor, chimney, counter
    _lbox(name + "_kitchen", fr, 9.0, 26.0, 7.0, 7.0, 3.0, 0.0, m["brick"], g)
    _lcyl(name + "_tandoor", fr, 6.2, 21.8, 0.55, 0.9, 0.0, m["clay"], g)
    _lcyl(name + "_chimney", fr, 10.5, 27.5, 0.18, 2.2, 3.2, m["tank"], g, seg=8)
    _lbox(name + "_counter", fr, 3.0, 22.6, 4.0, 0.8, 1.0, 0.3, m["wood"], g)
    # Sintex-style water tanks on the roof
    for a in (-8.0, -4.5):
        _lcyl(f"{name}_tank{int(a)}", fr, a, 27.8, 0.9, 1.6, 4.0, m["tank"], g)
    # painted name board on the roof edge, facing the road
    c = o + n * 20.4 + Vector((0, 0, 4.9))
    props.panel(sign, (c.x, c.y, c.z), face_deg, g, scale=1.6, name=name + "_board")
    for a in (-3.5, 3.5):
        _lbox(name + "_boardleg", fr, a, 20.6, 0.15, 0.15, 1.2, 3.1, m["wood"], g)
    # roadside board on two poles at the apron corner, angled to approaching traffic
    c = o + t * -21 + n * 2.5
    props.panel(sign, (c.x, c.y, 3.6), face_deg - 35, g, scale=1.0, name=name + "_roadboard")
    for da in (-2.6, 2.6):
        p = c + Vector((math.cos(math.radians(face_deg - 35 + 90)), math.sin(math.radians(face_deg - 35 + 90)), 0)) * da
        _lcyl(name + "_pole", _lf((p.x, p.y), face_deg), 0, 0, 0.08, 2.8, 0.0, m["tank"], g, seg=6)
    # string of bulbs along the roof front
    for k in range(14):
        _lbox(f"{name}_bulb{k}", fr, -12.6 + k * 1.95, 20.6, 0.22, 0.22, 0.22, 3.05, m["bulb"], g)
    # charpoys (rope cots) and low tables out front
    for row, b in enumerate((12.0, 16.0)):
        for k in range(5):
            a = -10 + k * 4.6 + (1.2 if row else 0) + rnd.uniform(-0.4, 0.4)
            _lbox(f"{name}_cot{row}{k}", fr, a, b, 2.0, 0.95, 0.08, 0.45, m["wood"], g)
            _lbox(f"{name}_cotrope{row}{k}", fr, a, b, 1.8, 0.8, 0.03, 0.5, m["rope"], g)
            for da in (-0.9, 0.9):
                for db in (-0.4, 0.4):
                    _lbox(f"{name}_leg", fr, a + da, b + db, 0.08, 0.08, 0.45, 0.0, m["wood"], g)
            if k < 4:
                _lbox(f"{name}_table{row}{k}", fr, a + 2.3, b, 0.7, 0.6, 0.55, 0.0, m["wood"], g)
    # trucks (and a car) parked on the apron, parallel to the road
    # trucks nose-in at both ends of the apron so the dhaba front stays open to the road
    yaw_in = math.atan2(n.y, n.x) - math.pi / 2
    for k in range(trucks):
        cargo, cab = TRUCK_COLOURS[(seed + k) % len(TRUCK_COLOURS)]
        tr = make_truck(f"{name}_truck{k}", cargo, cab, g)
        p = o + t * (-20.5 if k % 2 == 0 else 20.5) + n * (13.0 + 3.0 * (k // 2))
        tr.location = (p.x, p.y, 0.04)
        tr.rotation_euler.z = yaw_in
    car = make_car(f"{name}_car", rnd.choice(CAR_COLOURS), g, "suv")
    p = o + t * 12 + n * 6
    car.location = (p.x, p.y, 0.04)
    car.rotation_euler.z = math.atan2(n.y, n.x) - math.pi / 2
    c = o + n * 17
    return dict(keep_out=(c.x, c.y, 34.0), col=g)


def petrol_pump(col, origin, face_deg, name="pump", seed=1):
    """compact roadside fuel station: canopy, two pump islands, kiosk, price totem (generic green/white)"""
    rnd = random.Random(seed)
    g = bpy.data.collections.new(name)
    col.children.link(g)
    m = _dmats()
    fr = _lf(origin, face_deg)
    o, t, n = fr
    pad = _mat("pump_pad", (0.22, 0.22, 0.23), 0.8)
    _lbox(name + "_pad", fr, 0, 18, 46, 36, 0.05, 0.0, pad, g)
    for a in (-8, 0, 8):
        for b in (11, 21):
            _lbox(f"{name}_col", fr, a, b, 0.55, 0.55, 5.6, 0.0, m["white"], g)
    _lbox(name + "_canopy", fr, 0, 16, 26, 16, 1.1, 5.6, m["white"], g)
    _lbox(name + "_canopy_lit", fr, 0, 16, 25.4, 15.4, 0.05, 5.57, m["under"], g)
    _lbox(name + "_band", fr, 0, 16, 26.1, 16.1, 0.35, 6.05, m["green"], g)
    c = o + n * 7.95 + Vector((0, 0, 6.25))
    props.panel("fuel_fascia", (c.x, c.y, c.z), face_deg, g, scale=0.85, name=name + "_fascia")
    for a in (-6, 6):
        for b in (13.5, 18.5):
            _lbox(f"{name}_isl", fr, a, b, 6.0, 1.3, 0.25, 0.0, _mat("amen_kerb_y", (0.8, 0.65, 0.1), 0.6), g)
            for da in (-1.6, 1.6):
                _lbox(f"{name}_pump", fr, a + da, b, 0.85, 0.55, 1.9, 0.25, m["green"], g)
                _lbox(f"{name}_pumptop", fr, a + da, b, 0.87, 0.57, 0.35, 2.15, m["white"], g)
    _lbox(name + "_kiosk", fr, 12, 30, 14, 8, 4.0, 0.0, m["white"], g)
    _lbox(name + "_kiosk_band", fr, 12, 30, 14.2, 8.2, 0.8, 3.4, m["green"], g)
    _lbox(name + "_kiosk_glass", fr, 12, 25.95, 10, 0.12, 2.2, 0.4, m["glass"], g)
    c = o + t * -20 + n * 3.0
    props.panel("fuel_totem", (c.x, c.y, 3.45), face_deg - 30, g, scale=1.5, name=name + "_totem")
    _lbox(name + "_totem_base", fr, -20, 3.4, 2.2, 0.5, 0.6, 0.0, m["green"], g)
    yaw = math.atan2(t.y, t.x) - math.pi / 2
    for k, (a, b) in enumerate(((-6, 11.5), (6, 16))):
        car = make_car(f"{name}_car{k}", rnd.choice(CAR_COLOURS), g, "hatch" if k else "suv")
        p = o + t * a + n * b
        car.location = (p.x, p.y, 0.04)
        car.rotation_euler.z = yaw
    cargo, cab = TRUCK_COLOURS[seed % len(TRUCK_COLOURS)]
    tr = make_truck(name + "_truck", cargo, cab, g)
    p = o + t * 6 + n * 21
    tr.location = (p.x, p.y, 0.04)
    tr.rotation_euler.z = yaw
    c = o + n * 18
    return dict(keep_out=(c.x, c.y, 32.0), col=g)
