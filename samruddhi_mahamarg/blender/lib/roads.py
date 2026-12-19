"""Procedural expressway kit: centreline paths, road decks, markings, barriers, embankments, piers.

Coordinates: metres, Z up. India drives on the LEFT.
A Path is a dense list of samples (position, tangent, distance). Paths are built from
line/arc segments in plan view with a separate height profile.
"""
import bpy, bmesh, math
from mathutils import Vector

# --------------------------------------------------------------------------- paths


class Path:
    def __init__(self, pts):
        self.p = [Vector(v) for v in pts]
        self._derive()

    def _derive(self):
        p = self.p
        n = len(p)
        self.t, self.d = [], [0.0]
        for i in range(n):
            a = p[max(i - 1, 0)]
            b = p[min(i + 1, n - 1)]
            t = (b - a)
            t.z = 0
            self.t.append(t.normalized() if t.length > 1e-9 else Vector((0, 1, 0)))
        for i in range(1, n):
            q = p[i] - p[i - 1]
            q.z = 0
            self.d.append(self.d[-1] + q.length)

    @property
    def length(self):
        return self.d[-1]

    def left(self, i):
        t = self.t[i]
        return Vector((-t.y, t.x, 0))

    def at(self, s):
        """position, tangent at distance s"""
        s = max(0.0, min(self.length, s))
        lo, hi = 0, len(self.d) - 1
        while hi - lo > 1:
            m = (lo + hi) // 2
            if self.d[m] <= s:
                lo = m
            else:
                hi = m
        seg = self.d[hi] - self.d[lo]
        f = 0 if seg < 1e-9 else (s - self.d[lo]) / seg
        pos = self.p[lo].lerp(self.p[hi], f)
        tan = self.t[lo].lerp(self.t[hi], f).normalized()
        return pos, tan

    def set_profile(self, fn):
        """fn(distance, length) -> z"""
        L = self.length
        for i, d in enumerate(self.d):
            self.p[i].z = fn(d, L)
        return self


class PlanBuilder:
    """Turtle-style plan-view builder: line() and arc() append dense samples."""

    def __init__(self, start, heading_deg, step=1.0):
        self.pos = Vector((start[0], start[1], 0))
        self.h = math.radians(heading_deg)        # 0 = +X, 90 = +Y
        self.step = step
        self.pts = [self.pos.copy()]

    def line(self, length):
        n = max(1, int(length / self.step))
        dv = Vector((math.cos(self.h), math.sin(self.h), 0)) * (length / n)
        for _ in range(n):
            self.pos = self.pos + dv
            self.pts.append(self.pos.copy())
        return self

    def arc(self, radius, angle_deg):
        """positive angle = turn left (counter-clockwise)"""
        a = math.radians(angle_deg)
        n = max(2, int(abs(a) * radius / self.step))
        sgn = 1 if a > 0 else -1
        c = self.pos + Vector((math.cos(self.h + sgn * math.pi / 2), math.sin(self.h + sgn * math.pi / 2), 0)) * radius
        start_ang = math.atan2(self.pos.y - c.y, self.pos.x - c.x)
        for k in range(1, n + 1):
            ang = start_ang + a * k / n
            self.pts.append(Vector((c.x + radius * math.cos(ang), c.y + radius * math.sin(ang), 0)))
        self.pos = self.pts[-1].copy()
        self.h += a
        return self

    def to(self):
        return Path(self.pts)


def smooth_profile(z0, z1, s0, s1):
    """z0 until s0, smooth climb to z1 at s1 (distances from start)"""
    def fn(d, L):
        if d <= s0:
            return z0
        if d >= s1:
            return z1
        f = (d - s0) / (s1 - s0)
        f = f * f * (3 - 2 * f)
        return z0 + (z1 - z0) * f
    return fn


# --------------------------------------------------------------------------- mesh helpers


def _obj(name, verts, faces, mat, col, uvs=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if uvs is not None:
        uvl = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for li in poly.loop_indices:
                uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def strip(path, off_a, off_b, z_a, z_b, mat, col, name, i0=0, i1=None, uv_scale=None):
    """quad strip between two lateral offsets (left positive). z_* added to centreline z."""
    i1 = len(path.p) if i1 is None else i1
    V, F, UV = [], [], []
    for k, i in enumerate(range(i0, i1)):
        L = path.left(i)
        p = path.p[i]
        V.append(p + L * off_a + Vector((0, 0, z_a)))
        V.append(p + L * off_b + Vector((0, 0, z_b)))
        if uv_scale:
            UV += [(0, path.d[i] / uv_scale), (1, path.d[i] / uv_scale)]
        if k:
            a = 2 * (k - 1)
            F.append((a, a + 2, a + 3, a + 1) if off_b > off_a else (a, a + 1, a + 3, a + 2))
    return _obj(name, V, F, mat, col, UV if uv_scale else None)


def profile_sweep(path, shape, mat, col, name, i0=0, i1=None, smooth=False):
    """sweep closed 2-D profile [(lateral, z)] along path"""
    i1 = len(path.p) if i1 is None else i1
    m = len(shape)
    V, F = [], []
    for k, i in enumerate(range(i0, i1)):
        L = path.left(i)
        p = path.p[i]
        for (lo, z) in shape:
            V.append(p + L * lo + Vector((0, 0, z)))
        if k:
            a, b = (k - 1) * m, k * m
            for j in range(m):
                F.append((a + j, a + (j + 1) % m, b + (j + 1) % m, b + j))
    return _obj(name, V, F, mat, col, smooth=smooth)


# --------------------------------------------------------------------------- road builder

LANE = 3.5


class RoadSpec:
    """Cross-section of one carriageway, measured from its centreline.
    lanes counted left to right in the direction of travel (India: drive on left,
    so the left edge is the outer/kerb side and the right edge borders the median)."""

    def __init__(self, lanes=3, lane_w=LANE, shoulder_left=2.5, shoulder_right=0.75,
                 edge_left="yellow", edge_right="white", barrier_left=False, barrier_right=True,
                 thickness=0.6):
        self.lanes, self.lane_w = lanes, lane_w
        self.sl, self.sr = shoulder_left, shoulder_right
        self.edge_left, self.edge_right = edge_left, edge_right
        self.barrier_left, self.barrier_right = barrier_left, barrier_right
        self.thickness = thickness

    @property
    def carriage(self):
        return self.lanes * self.lane_w

    @property
    def half_left(self):
        return self.carriage / 2 + self.sl

    @property
    def half_right(self):
        return self.carriage / 2 + self.sr


def _pieces(path, gaps):
    """the parts of path outside the (s0, s1) gaps"""
    if not gaps:
        return [path]
    out, s = [], 0.0
    for a, b in sorted(gaps):
        if a - s > 1.0:
            out.append(slice_path(path, s, a))
        s = max(s, b)
    if path.length - s > 1.0:
        out.append(slice_path(path, s, path.length))
    return out


def build_road(path, spec, M, col, name, spans=(), embank=True, piers=True, dash=(3.0, 6.0),
               markings=True, start_taper=0.0, end_taper=0.0, pier_s=None, gaps=()):
    """Asphalt deck + markings + barriers + embankment / bridge piers.
    spans: list of (s0, s1) distance intervals that are open bridge spans (no embankment).
    gaps: (s0, s1) intervals with no barriers or edge lines (an at-grade junction)."""
    objs = []
    wl, wr = spec.half_left, spec.half_right
    # deck surface (left = +offset)
    objs.append(strip(path, wl, -wr, 0.0, 0.0, M["asphalt"], col, name + "_deck", uv_scale=10.0))
    # deck sides (slab edge)
    objs.append(strip(path, wl, wl, 0.0, -spec.thickness, M["concrete_dark"], col, name + "_sideL"))
    objs.append(strip(path, -wr, -wr, -spec.thickness, 0.0, M["concrete_dark"], col, name + "_sideR"))
    objs.append(strip(path, -wr, wl, -spec.thickness, -spec.thickness, M["concrete_dark"], col, name + "_soffit"))

    if markings:
        c2 = spec.carriage / 2
        lw = 0.15
        edge_cols = {"yellow": M["paint_yellow"], "white": M["paint_white"]}
        for j, piece in enumerate(_pieces(path, gaps)):
            if spec.edge_left:
                objs.append(strip(piece, c2 + lw / 2, c2 - lw / 2, 0.02, 0.02, edge_cols[spec.edge_left], col, f"{name}_edgeL{j}"))
            if spec.edge_right:
                objs.append(strip(piece, -c2 + lw / 2, -c2 - lw / 2, 0.02, 0.02, edge_cols[spec.edge_right], col, f"{name}_edgeR{j}"))
        for k in range(1, spec.lanes):
            off = c2 - k * spec.lane_w
            objs.append(dashes(path, off, lw, dash, M["paint_white"], col, f"{name}_dash{k}",
                               s0=start_taper, s1=path.length - end_taper))
        objs.append(cats_eyes(path, c2 - 0.3, M, col, name + "_cats"))

    shape = [(-0.28, 0.0), (0.28, 0.0), (0.14, 0.25), (0.09, 0.9), (-0.09, 0.9), (-0.14, 0.25)]
    for j, piece in enumerate(_pieces(path, gaps)):
        if spec.barrier_left:
            objs.append(profile_sweep(piece, [(wl - 0.3 + a, z) for a, z in shape], M["concrete"], col, f"{name}_barL{j}"))
        if spec.barrier_right:
            objs.append(profile_sweep(piece, [(-wr + 0.3 + a, z) for a, z in shape], M["concrete"], col, f"{name}_barR{j}"))

    # embankment where elevated and not a bridge span
    def in_span(s):
        return any(a <= s <= b for a, b in spans)

    if embank:
        segs, cur = [], None
        for i, s in enumerate(path.d):
            elevated = path.p[i].z > 0.25 and not in_span(s)
            if elevated and cur is None:
                cur = i
            if (not elevated or i == len(path.d) - 1) and cur is not None:
                segs.append((max(cur - 1, 0), min(i + 1, len(path.d))))
                cur = None
        for j, (a, b) in enumerate(segs):
            objs.append(embankment(path, wl, -wr, spec.thickness, M, col, f"{name}_emb{j}", a, b))
    if piers and pier_s:
        for k, s in enumerate(pier_s):
            objs += pier_at(path, s, wl, -wr, spec.thickness, M, col, f"{name}_p{k}")
        for k, (a, b) in enumerate(spans):
            for s in (a, b):
                w = abutment_walls(path, s, wl, -wr, M, col, f"{name}_abut{k}_{int(s)}")
                if w:
                    objs.append(w)
    elif piers and spans:
        for (a, b) in spans:
            objs += pier_row(path, a, b, wl, -wr, spec.thickness, M, col, name)
    return objs


def dashes(path, off, w, pattern, mat, col, name, s0=0.0, s1=None):
    on, gap = pattern
    s1 = path.length if s1 is None else s1
    V, F = [], []
    s = s0
    while s + on <= s1:
        for k, ss in enumerate((s, s + on)):
            p, t = path.at(ss)
            L = Vector((-t.y, t.x, 0))
            V.append(p + L * (off + w / 2) + Vector((0, 0, 0.02)))
            V.append(p + L * (off - w / 2) + Vector((0, 0, 0.02)))
        a = len(V) - 4
        F.append((a, a + 1, a + 3, a + 2))
        s += on + gap
    return _obj(name, V, F, mat, col)


def cats_eyes(path, off, M, col, name, spacing=18.0):
    """small reflective road studs along the edge line"""
    V, F = [], []
    s = 2.0
    while s < path.length:
        p, t = path.at(s)
        L = Vector((-t.y, t.x, 0))
        c = p + L * off + Vector((0, 0, 0.03))
        a = len(V)
        for dx, dy in ((-0.08, -0.08), (0.08, -0.08), (0.08, 0.08), (-0.08, 0.08)):
            V.append(c + L * dx + t * dy)
        F.append((a, a + 1, a + 2, a + 3))
        s += spacing
    return _obj(name, V, F, M["reflector"], col)


def embankment(path, wl, wr, thick, M, col, name, i0, i1, slope=1.8):
    """grass slopes from deck edges down to ground (z=0), both sides, plus end caps implicit"""
    V, F = [], []
    for k, i in enumerate(range(i0, i1)):
        L = path.left(i)
        p = path.p[i]
        h = max(p.z, 0.0)
        g = Vector((p.x, p.y, -0.12))
        V += [g + L * (wl + h * slope), p + L * wl - Vector((0, 0, 0.02)),
              p + L * wr - Vector((0, 0, 0.02)), g + L * (wr - h * slope)]
        if k:
            a, b = 4 * (k - 1), 4 * k
            F.append((a, b, b + 1, a + 1))
            F.append((a + 1, b + 1, b + 2, a + 2))
            F.append((a + 2, b + 2, b + 3, a + 3))
    return _obj(name, V, F, M["grass_bank"], col)


def pier_row(path, s0, s1, wl, wr, thick, M, col, name, spacing=22.0):
    objs = []
    n = max(1, int((s1 - s0) / spacing))
    for k in range(n + 1):
        s = s0 + (s1 - s0) * k / n
        p, t = path.at(s)
        if p.z < 1.5:
            continue
        L = Vector((-t.y, t.x, 0))
        mid = (wl + wr) / 2
        half = (wl - wr) / 2 - 0.8
        c = p + L * mid
        top = p.z - thick
        # crosshead + two columns
        objs.append(box_oriented(f"{name}_cap{k}", Vector((c.x, c.y, top - 0.45)), t, L, 1.4, half * 2 + 1.0, 0.9, M["concrete"], col))
        for side in (-1, 1):
            q = c + L * (side * half * 0.55)
            objs.append(box_oriented(f"{name}_col{k}{side}", Vector((q.x, q.y, (top - 0.9) / 2)), t, L, 1.1, 1.1, top - 0.9, M["concrete"], col))
    return objs


def pier_at(path, s, wl, wr, thick, M, col, name):
    p, t = path.at(s)
    if p.z < 1.5:
        return []
    L = Vector((-t.y, t.x, 0))
    mid = (wl + wr) / 2
    half = (wl - wr) / 2 - 0.8
    c = p + L * mid
    top = p.z - thick
    out = [box_oriented(name + "_cap", Vector((c.x, c.y, top - 0.45)), t, L, 1.4, half * 2 + 1.0, 0.9, M["concrete"], col)]
    for side in (-1, 1):
        q = c + L * (side * half * 0.55)
        out.append(box_oriented(f"{name}_col{side}", Vector((q.x, q.y, (top - 0.9) / 2)), t, L, 1.1, 1.1, top - 0.9, M["concrete"], col))
    return out


def catmull(points, step=1.0):
    """resample a Catmull-Rom spline through 2-D points (z ignored) at ~step metres"""
    P = [Vector((p[0], p[1], 0)) for p in points]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(2, int((p2 - p1).length / step))
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2].copy())
    return Path(out)


def box_oriented(name, centre, fwd, left, len_f, len_l, h, mat, col):
    up = Vector((0, 0, 1))
    V = []
    for dz in (-h / 2, h / 2):
        for df, dl in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            V.append(centre + fwd * (df * len_f / 2) + left * (dl * len_l / 2) + up * dz)
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return _obj(name, V, F, mat, col)


def abutment_walls(path, s, wl, wr, M, col, name, depth=4.0):
    """vertical retaining wall where an embankment meets a bridge span"""
    p, t = path.at(s)
    L = Vector((-t.y, t.x, 0))
    if p.z < 1.0:
        return None
    c = p + L * ((wl + wr) / 2)
    return box_oriented(name, Vector((c.x, c.y, p.z / 2 - 0.3)), t, L, 1.2, (wl - wr) + 2.0, p.z - 0.6, M["concrete"], col)


def slice_path(path, s0, s1):
    """sub-path between distances s0..s1 (keeps heights), with interpolated end points"""
    s0 = max(0.0, s0)
    s1 = min(path.length, s1)
    pts = []
    p0, _ = path.at(s0)
    pts.append(p0)
    for i, d in enumerate(path.d):
        if s0 < d < s1:
            pts.append(path.p[i].copy())
    p1, _ = path.at(s1)
    if (p1 - pts[-1]).length > 1e-4:
        pts.append(p1)
    if len(pts) < 2:
        pts.append(p0 + Vector((0, 0.01, 0)))
    return Path(pts)
