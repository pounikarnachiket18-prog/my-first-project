"""Samruddhi-style cloverleaf interchange, left-hand traffic.

Mainline "A" (the expressway the hero car drives) runs along Y at ground level.
Cross road "B" runs along X on an embankment / overpass at Z_B.
Both have 3-lane carriageways, so the layout has 4-fold rotational symmetry.

Stages (for the story) are built as separate collections:
  A_ground   mainline carriageways
  B_atgrade  cross road at ground level (S01-S04 crossroads)
  B_bridge   cross road on overpass (S05+)
  loops      four 270-degree loop ramps (S13+)
  outer      four left-turn connector ramps (S09+)
"""
import bpy, math
from mathutils import Vector, Matrix
from . import roads as R

Z_B = 7.5
OFF = 8.0                         # carriageway centreline offset from road axis
LOOP_R = 52.0
AUX = 17.0                        # aux / ramp lane centre offset from axis
B_FLAT = 330.0                    # cross road stays at Z_B for |x| < B_FLAT
B_GROUND = 600.0                  # back to ground at |x| >= B_GROUND
EXTENT = 1400.0                   # mainline half length
SPAN = 27.0                       # bridge half span over the mainline

MAIN = dict(lanes=3, shoulder_left=2.5, shoulder_right=0.75, edge_left="yellow", edge_right="white",
            barrier_left=False, barrier_right=True)
RAMP = dict(lanes=1, lane_w=4.5, shoulder_left=1.5, shoulder_right=1.0, edge_left="yellow", edge_right="white",
            barrier_left=True, barrier_right=False, thickness=0.5)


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


def mainline_paths():
    nb = R.PlanBuilder((-OFF, -EXTENT), 90, step=2.0).line(2 * EXTENT).to()
    sb = R.PlanBuilder((OFF, EXTENT), -90, step=2.0).line(2 * EXTENT).to()
    return nb, sb


def cross_paths(bridge=True):
    eb = R.PlanBuilder((-EXTENT, OFF), 0, step=2.0).line(2 * EXTENT).to()
    wb = R.PlanBuilder((EXTENT, -OFF), 180, step=2.0).line(2 * EXTENT).to()
    eb.set_profile(lambda d, L: b_height(-EXTENT + d, bridge))
    wb.set_profile(lambda d, L: b_height(EXTENT - d, bridge))
    return eb, wb


def loop_path():
    """canonical NW loop: NB aux lane (from just after the SW loop merge) -> 270 deg CCW -> EB merge"""
    pb = R.PlanBuilder((-AUX, -35.0), 90, step=1.0)
    pb.line((AUX + LOOP_R) + 35.0)                  # aux lane up to the loop start
    pb.arc(LOOP_R, 270)                             # ends heading east at y = AUX
    pb.line(32.0)                                   # merge run along EB
    p = pb.to()
    s_loop0 = (AUX + LOOP_R) + 35.0
    s_loop1 = s_loop0 + LOOP_R * math.radians(270)
    return p, s_loop0, s_loop1


def outer_path():
    """canonical SW left-turn connector: NB -> WB, sweeping outside the SW loop"""
    c = -AUX
    pts = [(c, -520), (c, -380), (c - 6, -300), (c - 25, -225), (c - 62, -160), (c - 105, -118),
           (-118, c - 105), (-160, c - 62), (-225, c - 25), (-300, c - 6), (-380, c), (-520, c)]
    # second half must run along WB heading west at y = -AUX: mirror of the first half about y = x
    pts = pts[:6] + [(y, x) for (x, y) in reversed(pts[:6])]
    return R.catmull(pts, step=1.5)


def build(root_col, M, stages=("A_ground", "B_bridge", "loops", "outer")):
    out = {}
    cols = {s: _col(s, root_col) for s in ("A_ground", "B_atgrade", "B_bridge", "loops", "outer")}
    mspec = R.RoadSpec(**MAIN)
    rspec = R.RoadSpec(**RAMP)

    if "A_ground" in stages:
        nb, sb = mainline_paths()
        out["NB"], out["SB"] = nb, sb
        R.build_road(nb, mspec, M, cols["A_ground"], "A_NB", embank=False, piers=False)
        R.build_road(sb, mspec, M, cols["A_ground"], "A_SB", embank=False, piers=False)

    if "B_atgrade" in stages:
        eb, wb = cross_paths(bridge=False)
        for p in (eb, wb):
            for v in p.p:
                v.z = 0.012                       # sits just above the mainline at the junction
        R.build_road(eb, mspec, M, cols["B_atgrade"], "B0_EB", embank=False, piers=False)
        R.build_road(wb, mspec, M, cols["B_atgrade"], "B0_WB", embank=False, piers=False)
        out["EB0"], out["WB0"] = eb, wb

    if "B_bridge" in stages:
        eb, wb = cross_paths(bridge=True)
        out["EB"], out["WB"] = eb, wb
        for name, p, sign in (("B_EB", eb, 1), ("B_WB", wb, -1)):
            # distance of x=-SPAN..SPAN along this path
            s_mid = EXTENT
            R.build_road(p, mspec, M, cols["B_bridge"], name, spans=[(s_mid - SPAN, s_mid + SPAN)],
                         pier_s=[s_mid])
        # grass median fill between the two embanked carriageways (open between the twin bridge decks)
        axis = R.PlanBuilder((-EXTENT, 0), 0, step=2.0).line(2 * EXTENT).to()
        axis.set_profile(lambda d, L: max(b_height(-EXTENT + d) - 0.25, -0.05))
        n = len(axis.p)
        segs = [(0, int((EXTENT - SPAN) / 2.0)), (int((EXTENT + SPAN) / 2.0), n)]
        for j, (a, b) in enumerate(segs):
            R.strip(axis, 2.1, -2.1, 0.0, 0.0, M["grass_bank"], cols["B_bridge"], f"B_median{j}", i0=a, i1=b)

    if "loops" in stages:
        base, s0, s1 = loop_path()
        for k in range(4):
            p = transformed(base, k)
            a_start = (k % 2 == 0)              # even k: from mainline (ground) up to cross road
            za, zb = (0.015, Z_B + 0.02) if a_start else (Z_B + 0.02, 0.015)
            p.set_profile(R.smooth_profile(za, zb, s0 + 15, s1 - 10))
            out[f"loop{k}"] = p
            # aux-lane part at ground: no barrier on the mainline side
            R.build_road(p, rspec, M, cols["loops"], f"loop{k}", start_taper=10, end_taper=10)

    if "outer" in stages:
        base = outer_path()
        L = base.length
        for k in range(4):
            p = transformed(base, k)
            a_start = (k % 2 == 0)
            za, zb = (0.015, Z_B) if a_start else (Z_B, 0.015)
            # the cross-road end is at |x| = 520, where B is already coming down its embankment
            z_end = max(b_height(520.0), 0.015)
            za, zb = (0.015, z_end) if a_start else (z_end, 0.015)
            p.set_profile(R.smooth_profile(za, zb, 0.2 * L, 0.8 * L))
            out[f"outer{k}"] = p
            R.build_road(p, rspec, M, cols["outer"], f"outer{k}", start_taper=10, end_taper=10)

    for s, c in cols.items():
        c.hide_render = s not in stages
        c.hide_viewport = s not in stages
    return out
