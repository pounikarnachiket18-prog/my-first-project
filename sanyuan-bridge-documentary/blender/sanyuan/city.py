"""Master environment: Sanyuan interchange + surrounding miniature city.

World layout (metres, Z up). These constants are the continuity contract:
every shot script imports them, nothing is re-laid-out per shot.

  * Ring road (3rd Ring Road) runs along +Y at x=0, two 4-lane carriageways.
    It rises onto the Sanyuan Bridge deck (z=8) for |y| <= DECK_HALF_L.
  * Cross road runs along +X at y=0 under the bridge (3+3 lanes).
  * Frontage roads run along Y at ground level, x = +-(20..31).
  * NE block (x 40..150, y 22..150) is the parking lot that becomes the
    new-deck construction site.
"""
import math
import random
import bmesh
from mathutils import Vector
from . import geo
from .materials import palette, road as road_mat

DECK_Z = 8.0            # road surface on the bridge
DECK_T = 1.6            # slab thickness
DECK_HALF_L = 28.0      # deck spans y in [-28, 28]  (56 m)
DECK_HALF_W = 16.5      # deck x in [-16.5, 16.5]   (33 m)
RAMP_END = 110.0        # ramps reach ground at |y| = 110
CW = 15.0               # carriageway width (4 x 3.5 + shoulder)
MEDIAN = 1.0
EXTENT = 760.0
STREETS = [150.0, 300.0, 450.0, 600.0]
NEW_DECK_SITE = Vector((89.0, 64.0, 0.0))   # centre of the parking-lot construction site

M = None


def ring_z(y):
    a = abs(y)
    if a <= DECK_HALF_L:
        return DECK_Z
    if a >= RAMP_END:
        return 0.0
    t = (RAMP_END - a) / (RAMP_END - DECK_HALF_L)
    return DECK_Z * (t * t * (3 - 2 * t))      # smooth vertical curve


def _ring_pts(y0, y1, x, step=4.0):
    n = max(2, int(abs(y1 - y0) / step) + 1)
    return [(x, y0 + (y1 - y0) * i / (n - 1), ring_z(y0 + (y1 - y0) * i / (n - 1)) + 0.02) for i in range(n)]


def build_roads(c):
    road = M["road"]
    # Ring road approaches (deck section is built by build_old_deck)
    for side, sx in (("W", -1), ("E", 1)):
        xc = sx * (MEDIAN + CW / 2)
        for part, (a, b) in (("S", (-EXTENT, -DECK_HALF_L)), ("N", (DECK_HALF_L, EXTENT))):
            # travel direction: east carriageway northbound (+y), west southbound
            pts = _ring_pts(a, b, xc) if sx > 0 else list(reversed(_ring_pts(a, b, xc)))
            geo.strip(f"Ring_{side}_{part}", pts, CW, road, c, v_offset=pts[0][1] * sx)
        # outer parapet / retaining wall along the ramps
        for part, (a, b) in (("S", (-RAMP_END, -DECK_HALF_L)), ("N", (DECK_HALF_L, RAMP_END))):
            _ramp_wall(f"RampWall_{side}_{part}", sx * (MEDIAN + CW + 0.4), a, b, c)
    # median barrier along the whole ring road
    for part, (a, b) in (("S", (-EXTENT, -DECK_HALF_L)), ("N", (DECK_HALF_L, EXTENT))):
        bm = bmesh.new()
        pts = _ring_pts(a, b, 0.0, step=8.0)
        for p, q in zip(pts, pts[1:]):
            mid = ((p[1] + q[1]) / 2)
            geo.add_box(bm, (0, mid, (p[2] + q[2]) / 2 + 0.45), (0.6, abs(q[1] - p[1]) + 0.05, 0.9))
        geo.obj_from_bm(f"Median_{part}", bm, [M["curb"]], c)
    # Cross road (under the bridge)
    for side, sy in (("S", -1), ("N", 1)):
        yc = sy * (MEDIAN + 5.75)
        pts = [(-EXTENT, yc, 0.02), (EXTENT, yc, 0.02)] if sy < 0 else [(EXTENT, yc, 0.02), (-EXTENT, yc, 0.02)]
        geo.strip(f"Cross_{side}", pts, 11.5, M["road3"], c)
    for nm, (a, b) in (("W", (-EXTENT, -40.0)), ("E", (130.0, EXTENT))):
        geo.box_obj(f"Cross_Median_{nm}", ((a + b) / 2, 0, 0.25), (b - a, 1.6, 0.5), M["curb"], c)
    # Frontage roads (ground level, beside the ramps)
    for side, sx in (("W", -1), ("E", 1)):
        xc = sx * 25.75
        for part, (a, b) in (("S", (-EXTENT, -13.0)), ("N", (13.0, EXTENT))):
            pts = [(xc, a, 0.025), (xc, b, 0.025)]
            geo.strip(f"Frontage_{side}_{part}", pts, 11.5, M["road3"], c)
    # intersection pads + zebra crossings
    for sx in (-1, 1):
        geo.box_obj(f"XPad_{sx}", (sx * 25.75, 0, 0.0), (11.5, 26.0, 0.04), M["lot"], c)
        _zebra(f"Zebra_X{sx}", (sx * 25.75, sx * 15.5), along="x", width=11.5, c=c)
        _zebra(f"Zebra_Y{sx}", (sx * 34.0, 0.0), along="y", width=24.0, c=c)
    # city grid streets
    for s in STREETS:
        for sg in (-1, 1):
            geo.strip(f"StreetY_{sg*s:+.0f}", [(sg * s, -EXTENT, 0.02), (sg * s, EXTENT, 0.02)], 14.0, M["road4"], c)
            geo.strip(f"StreetX_{sg*s:+.0f}", [(-EXTENT, sg * s, 0.025), (EXTENT, sg * s, 0.025)], 14.0, M["road4"], c)


def _zebra(name, xy, along, width, c, n=None):
    bm = bmesh.new()
    n = n or int(width / 1.2)
    for i in range(n):
        o = -width / 2 + 0.6 + i * 1.2
        if along == "x":   # stripes across a road that runs along y
            geo.add_box(bm, (xy[0] + o, xy[1], 0.06), (0.6, 4.0, 0.02))
        else:
            geo.add_box(bm, (xy[0], xy[1] + o, 0.06), (4.0, 0.6, 0.02))
    geo.obj_from_bm(name, bm, [M["white"]], c)


def _ramp_wall(name, x, a, b, c):
    """Solid embankment wall following the ramp profile (beige retaining wall)."""
    bm = bmesh.new()
    n = int(abs(b - a) / 2) + 1
    ys = [a + (b - a) * i / (n - 1) for i in range(n)]
    sx = 1 if x > 0 else -1
    th = 0.8
    top_prev = None
    for y in ys:
        z = ring_z(y) + 1.0
        vs = [bm.verts.new((x - sx * 0.0, y, 0)), bm.verts.new((x + sx * th, y, 0)),
              bm.verts.new((x + sx * th, y, z)), bm.verts.new((x - sx * 0.0, y, z))]
        if top_prev:
            for i in range(4):
                j = (i + 1) % 4
                try:
                    bm.faces.new((top_prev[i], top_prev[j], vs[j], vs[i]))
                except ValueError:
                    pass
        top_prev = vs
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    geo.obj_from_bm(name, bm, [M["wall"]], c)
    # fill under the ramp so it reads as an embankment from low angles
    bm = bmesh.new()
    for y0, y1 in zip(ys, ys[1:]):
        z = (ring_z(y0) + ring_z(y1)) / 2
        if z > 0.1:
            geo.add_box(bm, (x / 2, (y0 + y1) / 2, z / 2 - 0.05), (abs(x) - 0.2, abs(y1 - y0) + 0.02, z - 0.1))
    geo.obj_from_bm(name + "_Fill", bm, [M["concrete_dark"]], c)


def build_bridge_substructure(c):
    """Abutments, pier row and cap beam (these stay during the deck swap)."""
    for sy in (-1, 1):
        y = sy * (DECK_HALF_L + 1.0)
        geo.box_obj(f"Abutment_{sy}", (0, y, (DECK_Z - DECK_T) / 2), (2 * DECK_HALF_W + 1.0, 2.0, DECK_Z - DECK_T), M["wall"], c)
        geo.box_obj(f"AbutmentSeat_{sy}", (0, y - sy * 0.6, DECK_Z - DECK_T - 0.25), (2 * DECK_HALF_W + 1.0, 1.4, 0.5), M["concrete_dark"], c)
    geo.box_obj("PierCap", (0, 0, DECK_Z - DECK_T - 0.5), (2 * DECK_HALF_W - 1.0, 1.8, 1.0), M["concrete"], c)
    for x in (-11.0, 0.0, 11.0):
        geo.box_obj(f"Pier_{x:+.0f}", (x, 0, (DECK_Z - DECK_T - 1.0) / 2), (1.6, 1.4, DECK_Z - DECK_T - 1.0), M["concrete"], c)


def deck_piece(name, x0, x1, y0, y1, c, top="road", z=DECK_Z):
    """One deck piece: slab + road surface + parapet where it is an outer edge.

    Origin is at the piece centre on the road surface, so pieces can be lifted,
    tilted (V-crack) and hauled away by animating the object transform.
    """
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, l = x1 - x0, y1 - y0
    bm = bmesh.new()
    geo.add_box(bm, (0, 0, -DECK_T / 2 - 0.01), (w, l, DECK_T), 0)
    # girder fins underneath
    for gx in range(int(w // 4)):
        geo.add_box(bm, (-w / 2 + 2 + gx * 4, 0, -DECK_T - 0.45), (0.8, l, 0.9), 0)
    if x1 >= DECK_HALF_W - 0.01:
        geo.add_box(bm, (w / 2 - 0.25, 0, 0.5), (0.5, l, 1.0), 0)
    if x0 <= -DECK_HALF_W + 0.01:
        geo.add_box(bm, (-w / 2 + 0.25, 0, 0.5), (0.5, l, 1.0), 0)
    ob = geo.obj_from_bm(name, bm, [M["concrete"]], c, loc=(cx, cy, z))
    # road surface as a child so its UVs line up with the approaches
    if top == "road":
        sx = 1 if cx > 0 else -1
        xl = sx * (MEDIAN + CW / 2) - cx
        pts = [(xl, y0 - cy, 0.02), (xl, y1 - cy, 0.02)]
        if sx < 0:
            pts = list(reversed(pts))
        s = geo.strip(name + "_Road", pts, CW, M["road"], c, v_offset=(y0 if sx > 0 else -y1))
        s.parent = ob
    else:
        s = geo.box_obj(name + "_Top", (0, 0, 0.03), (w - 0.6, l, 0.06), M["deck_top"], c)
        s.parent = ob
    return ob


def build_old_deck(c, nx=2, ny=6):
    """Old Sanyuan deck, 56 x 33 m, as nx*ny pieces (cut 'piece by piece' later)."""
    pieces = []
    xs = [-DECK_HALF_W, 0.0, DECK_HALF_W] if nx == 2 else [(-DECK_HALF_W + 2 * DECK_HALF_W * i / nx) for i in range(nx + 1)]
    ys = [-DECK_HALF_L + 2 * DECK_HALF_L * j / ny for j in range(ny + 1)]
    for i in range(nx):
        for j in range(ny):
            pieces.append(deck_piece(f"OldDeck_{i}{j}", xs[i], xs[i + 1], ys[j], ys[j + 1], c))
    return pieces


def build_new_deck(c, at=None):
    """New deck (identical footprint), red waterproofing top; built in the parking lot."""
    at = at or NEW_DECK_SITE
    root = deck_piece("NewDeck", -DECK_HALF_W, DECK_HALF_W, -DECK_HALF_L, DECK_HALF_L, c, top="membrane", z=at.z + 7.0)
    root.location.x, root.location.y = at.x, at.y
    return root


def _tree_meshes(c):
    out = []
    for k, (r, h, s) in enumerate(((2.2, 3.0, (1, 1, 0.9)), (1.6, 2.6, (1, 1, 1.25)), (2.8, 3.4, (1.1, 1.0, 0.8)))):
        bm = bmesh.new()
        geo.add_cyl(bm, (0, 0, h / 2), 0.22, h, 6, 0)
        geo.add_ico(bm, (0, 0, h + r * 0.7), r, 2, 1, s)
        geo.add_ico(bm, (r * 0.5, r * 0.25, h + r * 0.4), r * 0.65, 2, 1)
        geo.add_ico(bm, (-r * 0.45, -r * 0.3, h + r * 0.45), r * 0.6, 2, 1)
        ob = geo.obj_from_bm(f"TreeSrc_{k}", bm, [M["trunk"], M["foliage"]], c, loc=(0, 0, -500), smooth=True)
        out.append(ob)
    return out


def _lamp_mesh(c):
    bm = bmesh.new()
    geo.add_cyl(bm, (0, 0, 4.5), 0.09, 9.0, 8, 0)
    geo.add_box(bm, (0.9, 0, 8.9), (1.8, 0.12, 0.12), 0)
    geo.add_box(bm, (1.7, 0, 8.75), (0.7, 0.35, 0.18), 1)
    return geo.obj_from_bm("LampSrc", bm, [M["steel_dark"], M["lamp"]], c, loc=(0, 0, -500))


LAMP_POSITIONS = []   # (x, y, z_base, rot) for lighting.py to place real lights near camera


def build_streetscape(c, rng):
    trees = _tree_meshes(c)
    lamp = _lamp_mesh(c)
    # sidewalks along frontage roads and cross road
    for sx in (-1, 1):
        for part, (a, b) in (("S", (-EXTENT, -18.0)), ("N", (18.0, EXTENT))):
            geo.box_obj(f"Walk_{sx}{part}", (sx * 33.5, (a + b) / 2, 0.075), (4.0, b - a, 0.15), M["pavement"], c)
    for sy in (-1, 1):
        for part, (a, b) in (("W", (-EXTENT, -31.5)), ("E", (31.5, EXTENT))):
            geo.box_obj(f"WalkX_{sy}{part}", ((a + b) / 2, sy * 16.0, 0.075), (b - a, 4.0, 0.15), M["pavement"], c)
    # lamps + trees along roads near the interchange (denser) and the grid (sparser)
    k = 0
    for sx in (-1, 1):
        for y in range(-700, 701, 30):
            if abs(y) < 34:
                continue
            LAMP_POSITIONS.append((sx * 32.0, y, 0.15, math.pi if sx > 0 else 0.0))
            geo.link_copy(lamp, f"Lamp_{k}", (sx * 32.0, y, 0.15), math.pi if sx > 0 else 0.0, c); k += 1
        for y in range(-700, 701, 8):
            if abs(y) < 34:
                continue
            geo.link_copy(rng.choice(trees), f"Tree_F{sx}_{y}", (sx * 34.6 + rng.uniform(-0.3, 0.3), y, 0.15), rng.uniform(0, 6.28), c,
                          scale=(s := rng.uniform(0.8, 1.2), s, s))
    for sy in (-1, 1):
        for x in range(-700, 701, 30):
            if abs(x) < 38 or 38 <= x < 135:
                continue
            LAMP_POSITIONS.append((x, sy * 15.0, 0.15, -sy * math.pi / 2))
            geo.link_copy(lamp, f"LampX_{k}", (x, sy * 15.0, 0.15), -sy * math.pi / 2 + math.pi, c); k += 1
        for x in range(-700, 701, 9):
            if abs(x) < 38 or 38 <= x < 135:
                continue
            geo.link_copy(rng.choice(trees), f"Tree_X{sy}_{x}", (x, sy * 17.4, 0.15), rng.uniform(0, 6.28), c,
                          scale=(s := rng.uniform(0.8, 1.2), s, s))
    # lamps on the bridge deck / ramps (median)
    for y in range(-700, 701, 36):
        z = ring_z(y)
        LAMP_POSITIONS.append((0.0, y, z, 0.0))
    return trees, lamp


def _tower(name, x, y, w, d, h, rng, c, mat):
    bm = bmesh.new()
    geo.add_box(bm, (0, 0, h / 2), (w, d, h), 0)
    # setbacks / crowns
    if h > 70 and rng.random() < 0.6:
        h2 = rng.uniform(0.15, 0.3) * h
        geo.add_box(bm, (0, 0, h + h2 / 2), (w * 0.72, d * 0.72, h2), 0)
        if rng.random() < 0.5:
            geo.add_box(bm, (0, 0, h + h2 + 4), (w * 0.35, d * 0.35, 8), 1)
    geo.add_box(bm, (0, 0, h + 0.6), (w * 0.9, d * 0.9, 1.2), 1)
    ob = geo.obj_from_bm(name, bm, [mat, M["roof"]], c, loc=(x, y, 0))
    return ob


def _park(name, x0, x1, y0, y1, rng, trees, c):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    geo.box_obj(name + "_Grass", (cx, cy, 0.1), (x1 - x0, y1 - y0, 0.2), M["grass"], c)
    bm = bmesh.new()
    geo.add_box(bm, (cx, cy, 0.21), (x1 - x0, 4.0, 0.04))
    geo.add_box(bm, (cx, cy, 0.21), (4.0, y1 - y0, 0.04))
    geo.add_cyl(bm, (cx, cy, 0.22), 9.0, 0.05, 24)
    geo.obj_from_bm(name + "_Paths", bm, [M["brick"]], c)
    bm = bmesh.new()
    geo.add_cyl(bm, (cx, cy, 0.5), 4.0, 0.7, 24)
    geo.obj_from_bm(name + "_Fountain", bm, [M["curb"]], c)
    for i in range(int((x1 - x0) * (y1 - y0) / 120)):
        px, py = rng.uniform(x0 + 3, x1 - 3), rng.uniform(y0 + 3, y1 - 3)
        if abs(px - cx) < 4 or abs(py - cy) < 4:
            continue
        geo.link_copy(rng.choice(trees), f"{name}_T{i}", (px, py, 0.2), rng.uniform(0, 6.28), c,
                      scale=(s := rng.uniform(0.7, 1.3), s, s))


def parking_lot(name, x0, x1, y0, y1, c, rng, car_srcs=None, fill=0.75, coll_cars=None):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    geo.box_obj(name + "_Asphalt", (cx, cy, 0.04), (x1 - x0, y1 - y0, 0.08), M["lot"], c)
    bm = bmesh.new()
    rows = []
    y = y0 + 4
    while y + 5 < y1:
        rows.append(y + 2.5)
        y += 13.0  # stall row 5 m + aisle 8 m (pairs)
    stalls = []
    for ry in rows:
        x = x0 + 3
        while x + 2.6 < x1 - 3:
            geo.add_box(bm, (x, ry, 0.09), (0.12, 5.0, 0.01))
            stalls.append((x + 1.3, ry))
            x += 2.6
    geo.obj_from_bm(name + "_Lines", bm, [M["white"]], c)
    parked = []
    if car_srcs:
        for i, (sx, sy) in enumerate(stalls):
            if rng.random() < fill:
                src = rng.choice(car_srcs)
                ob = geo.link_copy(src, f"{name}_Car{i}", (sx, sy, 0.08), (math.pi if rng.random() < 0.5 else 0.0),
                                   coll_cars or c, color=car_color(rng))
                parked.append(ob)
    return parked


CAR_COLORS = [(0.9, 0.9, 0.88), (0.85, 0.85, 0.85), (0.55, 0.56, 0.58), (0.05, 0.05, 0.06), (0.6, 0.04, 0.05),
              (0.08, 0.2, 0.5), (0.75, 0.6, 0.35), (0.25, 0.3, 0.25), (0.95, 0.95, 0.95), (0.7, 0.1, 0.25)]


def car_color(rng):
    return rng.choice(CAR_COLORS)


def build_city(c, rng, car_srcs=None, cars_coll=None):
    """Blocks between the streets: towers, parks, parking lots. Returns parked cars."""
    import bpy
    trees = [o for o in bpy.data.objects if o.name.startswith("TreeSrc_")]
    edges = [-EXTENT, -600, -450, -300, -150, 0, 150, 300, 450, 600, EXTENT]
    parked = []
    for xi in range(len(edges) - 1):
        for yi in range(len(edges) - 1):
            bx0, bx1 = edges[xi], edges[xi + 1]
            by0, by1 = edges[yi], edges[yi + 1]
            # inset from streets / ring road corridor
            x0 = bx0 + (38 if bx0 == 0 else 10)
            x1 = bx1 - (38 if bx1 == 0 else 10)
            y0 = by0 + (20 if by0 == 0 else 10)
            y1 = by1 - (20 if by1 == 0 else 10)
            near = max(abs(bx0 + bx1) / 2, abs(by0 + by1) / 2)
            name = f"Blk_{xi}_{yi}"
            if bx0 == 0 and by0 == 0:
                # NE: parking lot -> new deck construction site; plaza strip on the north end
                parked += parking_lot("SiteLot", x0, x1, y0, y1 - 30, c, rng, car_srcs, 0.8, cars_coll)
                _park("SitePlaza", x0, x1, y1 - 28, y1, rng, trees, c)
                continue
            if near < 160 and (bx0 + bx1) < 0:
                _park(name + "_Park", x0, x1, y0, y1, rng, trees, c)
                continue
            if near < 160:
                parked += parking_lot(name + "_Lot", x0, x1, y0, (y0 + y1) / 2 - 4, c, rng, car_srcs, 0.7, cars_coll)
                _towers_in(name, x0, x1, (y0 + y1) / 2 + 4, y1, rng, c, near)
                continue
            if rng.random() < 0.15:
                _park(name + "_Park", x0, x1, y0, y1, rng, trees, c)
            else:
                _towers_in(name, x0, x1, y0, y1, rng, c, near)
    _landmarks(c)
    return parked


def _towers_in(name, x0, x1, y0, y1, rng, c, near):
    geo.box_obj(name + "_Podium", ((x0 + x1) / 2, (y0 + y1) / 2, 0.1), (x1 - x0, y1 - y0, 0.2), M["pavement"], c)
    nx = max(1, int((x1 - x0) // 45))
    ny = max(1, int((y1 - y0) // 45))
    for i in range(nx):
        for j in range(ny):
            if rng.random() < 0.12:
                continue
            cw = (x1 - x0) / nx
            ch = (y1 - y0) / ny
            w = rng.uniform(0.5, 0.85) * cw
            d = rng.uniform(0.5, 0.85) * ch
            cx = x0 + cw * (i + 0.5) + rng.uniform(-0.05, 0.05) * cw
            cy = y0 + ch * (j + 0.5) + rng.uniform(-0.05, 0.05) * ch
            hmin, hmax = (45, 130) if near < 200 else ((50, 170) if near < 450 else (70, 230))
            h = rng.uniform(hmin, hmax)
            mat = M["tower_glass"] if rng.random() < 0.45 else M["tower"]
            _tower(f"{name}_Twr{i}{j}", cx, cy, w, d, h, rng, c, mat)


def _landmarks(c):
    """Skyline landmarks seen in the reference: obelisk, TV tower, a super-tall."""
    bm = bmesh.new()
    geo.add_box(bm, (0, 0, 30), (8, 8, 60))
    r = bmesh.ops.create_cone(bm, segments=4, radius1=5.6, radius2=0.0, depth=10)
    bmesh.ops.translate(bm, verts=r["verts"], vec=(0, 0, 65))
    bmesh.ops.rotate(bm, verts=r["verts"], cent=(0, 0, 65), matrix=__import__("mathutils").Matrix.Rotation(math.pi / 4, 3, "Z"))
    geo.obj_from_bm("Obelisk", bm, [M["concrete"]], c, loc=(-60, 230, 0))
    bm = bmesh.new()
    geo.add_cyl(bm, (0, 0, 70), 4.0, 140, 16)
    geo.add_ico(bm, (0, 0, 110), 11, 2, 1)
    geo.add_ico(bm, (0, 0, 150), 7, 2, 1)
    geo.add_cyl(bm, (0, 0, 185), 1.2, 60, 8)
    geo.obj_from_bm("TVTower", bm, [M["concrete"], M["steel"]], c, loc=(-230, 520, 0))
    bm = bmesh.new()
    z = 0
    for k in range(14):
        s = 48 - k * 2.8
        geo.add_box(bm, (0, 0, z + 14), (s, s, 28))
        z += 28
    r = bmesh.ops.create_cone(bm, segments=8, radius1=8, radius2=0.5, depth=50)
    bmesh.ops.translate(bm, verts=r["verts"], vec=(0, 0, z + 25))
    geo.obj_from_bm("SuperTall", bm, [M["tower_glass"]], c, loc=(40, 700, 0))


def build_master(seed=7, car_srcs=None):
    """Build the full static environment. Returns dict of handles."""
    global M
    import bpy
    M = palette()
    M["road3"] = road_mat("Road3", lanes_total_w=11.5)
    M["road4"] = road_mat("Road4", lanes_total_w=14.0)
    M["road"] = road_mat("Road", lanes_total_w=CW)
    rng = random.Random(seed)
    env = geo.collection("Environment")
    roads = geo.collection("Roads", env)
    bridge = geo.collection("Bridge", env)
    city = geo.collection("City", env)
    street = geo.collection("Streetscape", env)
    parked_c = geo.collection("ParkedCars", env)
    # ground
    geo.box_obj("Ground", (0, 0, -0.06), (2 * EXTENT + 400, 2 * EXTENT + 400, 0.1), M["ground"], env)
    build_roads(roads)
    build_bridge_substructure(bridge)
    old = build_old_deck(bridge)
    build_streetscape(street, rng)
    parked = build_city(city, rng, car_srcs, parked_c)
    return dict(M=M, old_deck=old, parked=parked, rng=rng)
