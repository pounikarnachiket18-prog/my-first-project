"""Samruddhi-style cloverleaf interchange, left-hand traffic.

Mainline "A" (the expressway the hero car drives) runs along Y at ground level.
Cross road "B" runs along X on an embankment / overpass at Z_B.
Both have 3-lane carriageways, so the layout has 4-fold rotational symmetry.

Story stages (each its own collection, toggled per shot):
  A_ground    mainline carriageways
  B_atgrade   cross road at ground level (crossroads, S01-S02)
  B_bridge    cross road on embankment + overpass; the span over the mainline is its own
              sub-collection "B_span" so a crane can lower it (S03)
  outer       four left-turn connector ramps (S07+)
  loops       four 270-degree loops (S10+)
  cd          collector-distributor roads beside the mainline (S14+)
  exitlane    separate exit lane feeding the NW / SE loops (S18+)
"""
import bpy, math
from mathutils import Vector, Matrix
from . import roads as R

Z_B = 7.5
OFF = 8.0                         # carriageway centreline offset from road axis
LOOP_R = 52.0
AUX = 17.0                        # aux / ramp lane centre offset from axis (no CD)
CD_OFF = 21.5                     # CD road centre offset
EXIT_OFF = 31.0                   # separate exit lane centre offset
B_FLAT = 330.0                    # cross road stays at Z_B for |x| < B_FLAT
B_GROUND = 600.0                  # back to ground at |x| >= B_GROUND
EXTENT = 2000.0                   # half length of each road along its (curvy) axis
SPAN = 37.0                       # bridge half span over the mainline (fits CD + exit lane)
PIERS_X = (-27.0, 0.0, 27.0)

MAIN = dict(lanes=3, shoulder_left=2.5, shoulder_right=0.75, edge_left="yellow", edge_right="white",
            barrier_left=False, barrier_right=True)
RAMP = dict(lanes=1, lane_w=4.5, shoulder_left=1.5, shoulder_right=1.0, edge_left="yellow", edge_right="white",
            barrier_left=True, barrier_right=False, thickness=0.5)
CD = dict(lanes=2, shoulder_left=1.5, shoulder_right=0.75, edge_left="yellow", edge_right="white",
          barrier_left=False, barrier_right=True, thickness=0.5)

ALL_STAGES = ("A_ground", "B_atgrade", "B_bridge", "outer", "loops", "cd", "exitlane")


def _col(name, parent):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in parent.children:
        parent.children.link(c)
    return c


def rot(k):
    return Matrix.Rotation(math.radians(90 * k), 4, "Z")


def transformed(path, k):
    m = rot(k)
    return R.Path([m @ p for p in path.p])


def b_height(x, bridge=True):
    if not bridge:
        return 0.0
    ax = abs(x)
    if ax <= B_FLAT:
        return Z_B
    if ax >= B_GROUND:
        return 0.0
    f = (ax - B_FLAT) / (B_GROUND - B_FLAT)
    f = f * f * (3 - 2 * f)
    return Z_B * (1 - f)


# ----------------------------------------------------------------------------- curvy alignment
# Each road axis is straight through the interchange core (so the bridge, loops, CD roads and
# outer ramps keep their layout) and then sweeps away in long S-curves through the hills.
STRAIGHT_A = 680.0
STRAIGHT_B = 700.0
CURVES = {
    "A+": [("A", 700, -40), ("L", 120), ("A", 600, 72), ("L", 100), ("A", 800, -32)],     # north
    "A-": [("A", 650, 42), ("L", 110), ("A", 560, -76), ("L", 90), ("A", 850, 34)],      # south
    "B+": [("A", 620, 38), ("L", 100), ("A", 560, -64), ("L", 80), ("A", 800, 26)],      # east
    "B-": [("A", 680, -34), ("L", 120), ("A", 540, 60), ("L", 90), ("A", 800, -26)],     # west
}
def _half(heading, straight, seq, step, arcs=None):
    pb = R.PlanBuilder((0, 0), heading, step=step).line(straight)
    for item in seq:
        if item[0] == "L":
            pb.line(item[1])
        else:
            _, rad, ang = item
            h0 = pb.h
            p0 = pb.pos.copy()
            sgn = 1 if ang > 0 else -1
            c = p0 + Vector((math.cos(h0 + sgn * math.pi / 2), math.sin(h0 + sgn * math.pi / 2), 0)) * rad
            pb.arc(rad, ang)
            hm = h0 + math.radians(ang) / 2
            mid = c - Vector((math.cos(hm + sgn * math.pi / 2), math.sin(hm + sgn * math.pi / 2), 0)) * rad
            if arcs is not None:
                arcs.append((mid, c, rad))
    return pb.pts


def axis(kind, extent=None, step=2.0):
    """road axis through the origin; kind 'A' heads +Y, 'B' heads +X. Returns Path with .sc = distance of
    the origin along it."""
    heading = 90 if kind == "A" else 0
    straight = STRAIGHT_A if kind == "A" else STRAIGHT_B
    fwd = _half(heading, straight, CURVES[kind + "+"], step)
    back = _half(heading + 180, straight, CURVES[kind + "-"], step)
    p = R.Path(list(reversed(back)) + fwd[1:])
    sc = p.d[len(back) - 1]
    ext = extent or EXTENT
    q = R.slice_path(p, sc - ext, sc + ext)
    q.sc = min(ext, sc)
    return q


def offset_path(path, off, reverse=False):
    """carriageway centreline: lateral offset (left positive, relative to the direction of travel).
    Point i of the result corresponds to point i of `path` (or of its reverse); keeps .sc and .ad
    (distance of each point along the axis, measured from the origin)."""
    n = len(path.p)
    idx = list(range(n))[::-1] if reverse else list(range(n))
    sgn = -1 if reverse else 1
    pts = [path.p[i] + path.left(i) * (off * sgn) for i in idx]
    q = R.Path(pts)
    q.ad = [(path.d[i] - path.sc) * sgn for i in idx]
    q.sc = q.d[min(range(n), key=lambda j: abs(q.ad[j]))]
    return q


def alignment_arcs():
    """[(mid point, centre of curvature, radius)] for every curve of both roads (to set hills inside)"""
    arcs = []
    for kind, h, st in (("A", 90, STRAIGHT_A), ("B", 0, STRAIGHT_B)):
        _half(h, st, CURVES[kind + "+"], 4.0, arcs)
        _half(h + 180, st, CURVES[kind + "-"], 4.0, arcs)
    return arcs


def mainline_paths():
    ax = axis("A")
    return offset_path(ax, OFF), offset_path(ax, OFF, reverse=True)


def cross_paths(bridge=True):
    ax = axis("B")
    eb, wb = offset_path(ax, OFF), offset_path(ax, OFF, reverse=True)
    for p in (eb, wb):
        for v, a in zip(p.p, p.ad):
            v.z = b_height(a, bridge)
    return eb, wb


# ----------------------------------------------------------------------------- loops (teardrops)
# per-quadrant teardrop: (R_entry, entry turn, entry tangent, R_apex, exit tangent, R_exit, exit turn)
# gentle wide entry, tight apex pointing out along the quadrant diagonal, shorter exit curve.
LOOP_SHAPES = {
    0: (120, 25, 25, 52, 20, 80, 30),     # large   (hero's loop, S10-S11, S16)
    1: (120, 15, 0, 40, 0, 50, 30),       # small
    2: (120, 15, 50, 52, 20, 80, 60),     # long teardrop
    3: (120, 15, 0, 46, 0, 50, 60),       # medium
}
SPAN_CLEAR = 39.0                         # loop merge lanes stop short of the bridge abutments


def _teardrop(k, step=1.0):
    R1, a1, L1, R2, L2, R3, a3 = LOOP_SHAPES[k]
    pb = R.PlanBuilder((0, 0), 90, step=step)
    pb.arc(R1, a1)
    if L1:
        pb.line(L1)
    pb.arc(R2, 270 - a1 - a3)
    if L2:
        pb.line(L2)
    pb.arc(R3, a3)
    return pb


def loop_path(k=0, start_off=AUX, end_off=AUX, aux_from=-35.0, merge_len=None):
    """canonical NW loop for quadrant k: leaves the A side at x=-start_off heading north (aux lane from
    y=aux_from), turns 270 deg CCW as a teardrop, ends heading east at y=+end_off and runs a merge lane
    towards the bridge. Returns (path, s_loop_start, s_loop_end)."""
    td = _teardrop(k)
    dx, dy = td.pos.x, td.pos.y
    y_td = end_off - dy
    pb = R.PlanBuilder((-start_off, aux_from), 90, step=1.0)
    pb.line(y_td - aux_from)
    s0 = y_td - aux_from
    origin = pb.pos.copy()
    for pt in td.pts[1:]:
        pb.pts.append(Vector((pt.x, pt.y, 0)) + origin)
    pb.pos = pb.pts[-1].copy()
    pb.h = 0.0
    s1 = s0 + td.to().length
    x_end = -start_off + dx
    pb.line(merge_len if merge_len else max(12.0, -SPAN_CLEAR - x_end))
    return pb.to(), s0, s1


def loop_extent(k):
    """how far the loop body reaches out along its quadrant diagonal (canonical NW frame)"""
    p, _, _ = loop_path(k, EXIT_OFF, CD_OFF)
    return max((-v.x + v.y) / math.sqrt(2) for v in p.p)


def outer_path(bulge=170.0):
    """canonical SW left-turn connector NB -> WB, sweeping outside the SW loop.
    bulge = distance of its apex from the origin along the quadrant diagonal."""
    c = -AUX
    pts = [(c, -380), (c - 6, -300), (c - 25, -225), (c - 62, -160), (c - 105, -118)]
    f = (bulge - AUX * math.sqrt(2)) / (170.0 - AUX * math.sqrt(2))
    pts = [(c + (x - c) * f, c + (y - c) * f) for x, y in pts]
    pts = [(c, -580)] + pts
    ax, ay = pts[-1]
    apex = ((ax + ay) / 2, (ax + ay) / 2)     # one apex point (two 5 m apart made a kink)
    pts = pts[:-1] + [apex] + [(y, x) for (x, y) in reversed(pts[:-1])]
    return R.catmull(pts, step=1.5)


def cd_path():
    """canonical NB-side collector-distributor road (x = -CD_OFF), diverging from / merging back
    into the mainline's outer lane with S-curves"""
    m = -OFF - 3.5                       # mainline outer-lane centre
    pts = [(m, -470), (m, -400), (m - 3.5, -350), (-CD_OFF + 0.5, -300), (-CD_OFF, -260),
           (-CD_OFF, 260), (-CD_OFF + 0.5, 300), (m - 3.5, 350), (m, 400), (m, 470)]
    return R.catmull(pts, step=1.5)


def exit_connector():
    """canonical: separate exit lane leaves the CD road and runs at x=-EXIT_OFF to the NW loop"""
    pts = [(-CD_OFF - 2.0, -250), (-CD_OFF - 3.5, -215), (-EXIT_OFF + 1.0, -175), (-EXIT_OFF, -150)]
    return R.catmull(pts, step=1.0)


def loop_offsets(stages, k):
    a_exit = EXIT_OFF if "exitlane" in stages else (CD_OFF if "cd" in stages else AUX)
    a_merge = CD_OFF if "cd" in stages else AUX
    b = AUX
    if k % 2 == 0:            # starts on A (exit), ends on B (merge)
        return a_exit, b, (-150.0 if "exitlane" in stages else -35.0)
    return b, a_merge, -35.0  # starts on B, ends on A


def _over_span(p):
    """intervals of an elevated ramp that run alongside B across the bridge span (an aux lane on the
    widened deck): no embankment there, piers in line with B's piers"""
    spans, cur = [], None
    for v, d in zip(p.p, p.d):
        on = abs(v.x) < SPAN and abs(v.y) < 30.0 and v.z > 0.25
        if on and cur is None:
            cur = d
        if not on and cur is not None:
            spans.append((cur, d))
            cur = None
    if cur is not None:
        spans.append((cur, p.d[-1]))
    pier_s = []
    for a, b in spans:
        for x in PIERS_X:
            best = min(((abs(v.x - x), d) for v, d in zip(p.p, p.d) if a <= d <= b), default=None)
            if best and best[0] < 1.0:
                pier_s.append(best[1])
    return spans, pier_s


def build(root_col, M, stages=("A_ground", "B_bridge", "outer", "loops"), extent=None, grow=None):
    """grow: {stage_or_object_key: reveal fraction 0..1} -> partially built roads (blueprint shots)"""
    global EXTENT
    if extent:
        EXTENT = extent
    grow = grow or {}
    out = {}
    cols = {s: _col(s, root_col) for s in ALL_STAGES}
    span_col = _col("B_span", cols["B_bridge"])
    mspec, rspec, cspec = R.RoadSpec(**MAIN), R.RoadSpec(**RAMP), R.RoadSpec(**CD)

    def road(path, spec, col, name, frac=None, **kw):
        if frac is not None:
            if frac <= 0.001:
                return []
            path = R.slice_path(path, 0.0, path.length * min(frac, 1.0))
        return R.build_road(path, spec, M, col, name, **kw)

    nb, sb = mainline_paths()
    out["NB"], out["SB"] = nb, sb
    if "A_ground" in stages:
        # at-grade stage: no barriers / edge lines across the junction
        jg = [(nb.sc - 18.0, nb.sc + 18.0)] if "B_atgrade" in stages else []
        road(nb, mspec, cols["A_ground"], "A_NB", embank=False, piers=False, gaps=jg)
        road(sb, mspec, cols["A_ground"], "A_SB", embank=False, piers=False, gaps=jg)

    if "B_atgrade" in stages:
        eb, wb = cross_paths(bridge=False)
        for p in (eb, wb):
            for v in p.p:
                v.z = 0.012
        road(eb, mspec, cols["B_atgrade"], "B0_EB", embank=False, piers=False, gaps=[(eb.sc - 18.0, eb.sc + 18.0)])
        road(wb, mspec, cols["B_atgrade"], "B0_WB", embank=False, piers=False, gaps=[(wb.sc - 18.0, wb.sc + 18.0)])
        out["EB0"], out["WB0"] = eb, wb

    eb, wb = cross_paths(bridge=True)
    out["EB"], out["WB"] = eb, wb
    if "B_bridge" in stages:
        for name, p, xsign in (("B_EB", eb, 1), ("B_WB", wb, -1)):
            s_mid = p.sc
            west = R.slice_path(p, 0, s_mid - SPAN)
            span = R.slice_path(p, s_mid - SPAN, s_mid + SPAN)
            east = R.slice_path(p, s_mid + SPAN, p.length)
            R.build_road(west, mspec, M, cols["B_bridge"], name + "_a", spans=[(west.length - 0.5, west.length)])
            R.build_road(east, mspec, M, cols["B_bridge"], name + "_b", spans=[(0, 0.5)])
            R.build_road(span, mspec, M, span_col, name + "_span", embank=False, piers=False)
            # piers (stay with the permanent structure) + abutments
            for x in PIERS_X:
                for o in R.pier_at(p, s_mid + x * xsign, mspec.half_left, -mspec.half_right, mspec.thickness, M,
                                   cols["B_bridge"], f"{name}_pier{int(x)}"):
                    pass
            for s in (s_mid - SPAN, s_mid + SPAN):
                # wide enough to also close off the loop / ramp lanes that run alongside up to the span
                R.abutment_walls(p, s, mspec.half_left + 9.5, -mspec.half_right, M, cols["B_bridge"],
                                 f"{name}_abut{int(s)}")
                # wing wall running back along the outer edge, over the embankment
                back = -1 if s < s_mid else 1
                q, tq = p.at(s + back * 6.5)
                lq = Vector((-tq.y, tq.x, 0))
                c = q + lq * (mspec.half_left + 9.1)
                if q.z > 1.0:
                    R.box_oriented(f"{name}_wing{int(s)}", Vector((c.x, c.y, q.z / 2 - 0.3)), tq, lq, 13.0, 0.8,
                                   q.z - 0.6, M["concrete"], cols["B_bridge"])
        bax = axis("B")
        for v, d in zip(bax.p, bax.d):
            v.z = max(b_height(d - bax.sc) - 0.25, -0.05)
        n = len(bax.p)
        ia = max(i for i in range(n) if bax.d[i] <= bax.sc - SPAN) + 1
        ib = min(i for i in range(n) if bax.d[i] >= bax.sc + SPAN)
        for j, (a, b) in enumerate([(0, ia), (ib, n)]):
            R.strip(bax, 2.1, -2.1, 0.0, 0.0, M["grass_bank"], cols["B_bridge"], f"B_median{j}", i0=a, i1=b)

    # outer connectors: each sweeps round the loop of the quadrant it sits in (loop (k+1) % 4)
    for k in range(4):
        base = outer_path(max(150.0, loop_extent((k + 1) % 4) + 30.0))
        L = base.length
        a_start = (k % 2 == 0)

        def w(d):
            f = min(1.0, max(0.0, (d - 0.2 * L) / (0.6 * L)))
            return f * f * (3 - 2 * f)
        # height from the canonical point: the leg that runs beside B follows B's embankment
        for v, d in zip(base.p, base.d):
            if a_start:
                v.z = max(0.015, b_height(abs(v.x)) * w(d))
            else:
                v.z = max(0.015, b_height(abs(v.y)) * (1 - w(d)))
        p = transformed(base, k)
        for v, q in zip(p.p, base.p):
            v.z = q.z
        out[f"outer{k}"] = p
        if "outer" in stages:
            road(p, rspec, cols["outer"], f"outer{k}", frac=grow.get(f"outer{k}"), start_taper=10, end_taper=10)

    # loops
    for k in range(4):
        so, eo, aux_from = loop_offsets(stages, k)
        base, s0, s1 = loop_path(k, so, eo, aux_from)
        p = transformed(base, k)
        a_start = (k % 2 == 0)
        za, zb = (0.015, Z_B + 0.02) if a_start else (Z_B + 0.02, 0.015)
        p.set_profile(R.smooth_profile(za, zb, s0 + 15, s1 - 10))
        out[f"loop{k}"] = p
        out[f"loop{k}_s"] = (s0, s1)
        if "loops" in stages:
            spans, pier_s = _over_span(p)
            road(p, rspec, cols["loops"], f"loop{k}", frac=grow.get(f"loop{k}"), start_taper=10, end_taper=10,
                 spans=spans, pier_s=pier_s)

    # collector-distributor roads: NB side (k=0) and SB side (k=2)
    cbase = cd_path()
    for k in (0, 2):
        p = transformed(cbase, k)
        for v in p.p:
            v.z = 0.008
        out[f"cd{k}"] = p
        if "cd" in stages:
            road(p, cspec, cols["cd"], f"cd{k}", frac=grow.get(f"cd{k}"), embank=False, piers=False)
            # grass separator between mainline and CD (|y| < 260)
            sep = transformed(R.PlanBuilder((-(OFF + 7.75 + 0.75), -260), 90, step=2.0).line(520).to(), k)
            for v in sep.p:
                v.z = 0.01
            if grow.get(f"cd{k}", 1.0) >= 0.999:
                R.strip(sep, 0.75, -0.75, 0.0, 0.0, M["grass_bank"], cols["cd"], f"cd{k}_sep")

    ebase = exit_connector()
    for k in (0, 2):
        p = transformed(ebase, k)
        for v in p.p:
            v.z = 0.012
        out[f"exitc{k}"] = p
        if "exitlane" in stages:
            road(p, rspec, cols["exitlane"], f"exitc{k}", frac=grow.get(f"exitc{k}"), embank=False, piers=False)

    for s, c in cols.items():
        on = s in stages
        c.hide_render = not on
        c.hide_viewport = not on
    return out
