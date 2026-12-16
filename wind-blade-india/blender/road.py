"""Road centre-line (pure numpy) + natural terrain height field.

Layout (metres, Z up, the truck drives in +s):
  straight north through the valley-floor village, a sharp right bend (B),
  then three hairpins climbing the Sahyadri slope (H1, H2, H3) and a last
  right-hander onto the ridge.
"""
import math
import numpy as np

STEP = 0.5
LANE_HALF = 3.9        # asphalt half width
SHOULDER = 1.6         # laterite shoulder width

# (kind, a, b): ("S", length) or ("A", radius, +deg left / -deg right)
CMDS = [
    ("S", 470.0),
    ("A", 30.0, -90.0),   # bend B -> heading east
    ("S", 140.0),
    ("A", 26.0, 180.0),   # hairpin H1 -> heading west
    ("S", 220.0),
    ("A", 24.0, -180.0),  # hairpin H2 -> heading east
    ("S", 230.0),
    ("A", 28.0, 180.0),   # hairpin H3 -> heading west
    ("S", 200.0),
    ("A", 40.0, -90.0),   # last right-hander -> heading north
    ("S", 260.0),
]
START = np.array([0.0, -500.0])
START_HEADING = math.pi / 2


def _build_xy():
    pts = [START.copy()]
    h = START_HEADING
    p = START.copy()
    marks = {}
    s = 0.0
    for i, c in enumerate(CMDS):
        if c[0] == "S":
            n = int(round(c[1] / STEP))
            d = np.array([math.cos(h), math.sin(h)])
            for k in range(1, n + 1):
                pts.append(p + d * STEP * k)
            p = pts[-1].copy()
        else:
            r, deg = c[1], c[2]
            sign = 1 if deg > 0 else -1
            ang = math.radians(abs(deg))
            centre = p + r * np.array([math.cos(h + sign * math.pi / 2),
                                       math.sin(h + sign * math.pi / 2)])
            a0 = math.atan2(p[1] - centre[1], p[0] - centre[0])
            n = int(round(r * ang / STEP))
            marks[i] = (len(pts) - 1, centre, r)
            for k in range(1, n + 1):
                a = a0 + sign * ang * k / n
                pts.append(centre + r * np.array([math.cos(a), math.sin(a)]))
            p = pts[-1].copy()
            h += sign * ang
    return np.array(pts), marks


XY, ARC_MARKS = _build_xy()
N = len(XY)
S = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(XY, axis=0), axis=1))])
LENGTH = S[-1]
_t = np.gradient(XY, axis=0)
TAN = _t / np.linalg.norm(_t, axis=1)[:, None]
NRM = np.stack([-TAN[:, 1], TAN[:, 0]], axis=1)   # left normal


def arc_s(cmd_index):
    """Arc length at the start of command `cmd_index` and its centre."""
    i, centre, r = ARC_MARKS[cmd_index]
    return S[i], centre, r


# ---------------------------------------------------------------- terrain
_rng = np.random.default_rng(7)
_WAVES = [(_rng.uniform(0, 2 * math.pi), _rng.uniform(0.0025, 0.009),
           _rng.uniform(0, math.pi), a) for a in [6, 5, 4, 3, 2.5, 2, 1.5]]
_FINE = [(_rng.uniform(0, 2 * math.pi), _rng.uniform(0.02, 0.06),
          _rng.uniform(0, math.pi), a) for a in [0.9, 0.7, 0.5, 0.4]]


def _waves(x, y, waves):
    out = np.zeros_like(x, dtype=float)
    for ph, f, th, a in waves:
        out += a * np.sin((x * math.cos(th) + y * math.sin(th)) * f + ph)
    return out


def _smooth(e0, e1, v):
    t = np.clip((v - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def natural_height(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    # valley floor (y < 15) then the Sahyadri slope climbing north
    yy = np.clip(y - 15, 0, None)
    # steep Ghat face between y=15..230, gentle ridge-top plateau beyond
    t = _smooth(170, 290, y)
    slope = (0.27 * yy) * (1 - t) + (0.27 * 215 + 0.05 * (y - 230)) * t
    slope = slope * _smooth(-20, 60, y)
    climb = _smooth(-10, 70, y)
    big = _waves(x, y, _WAVES) * (0.08 + 0.92 * climb)
    fine = _waves(x, y, _FINE)
    # side ridges framing the valley
    ridge_w = 60 * _smooth(-260, -700, x) + 70 * _smooth(330, 800, x)
    ridge_s = 35 * _smooth(-650, -1100, y)  # hills behind the valley
    valley_e = -18 * _smooth(320, 520, x) * (1 - _smooth(150, 400, y)) * (1 - _smooth(330, 800, x) * 0.8)
    return slope + big + fine + ridge_w * (0.7 + 0.3 * climb) + ridge_s + valley_e


def _gauss_smooth(v, sigma_m):
    k = int(sigma_m / STEP * 3)
    xs = np.arange(-k, k + 1) * STEP
    w = np.exp(-0.5 * (xs / sigma_m) ** 2)
    w /= w.sum()
    pad = np.concatenate([np.full(k, v[0]), v, np.full(k, v[-1])])
    return np.convolve(pad, w, mode="valid")


Z = _gauss_smooth(natural_height(XY[:, 0], XY[:, 1]), 22.0)
Z = _gauss_smooth(Z, 10.0)
_G = 0.085
for _ in range(2):
    for _i in range(1, N):
        _d = (S[_i] - S[_i - 1]) * _G
        Z[_i] = min(max(Z[_i], Z[_i - 1] - _d), Z[_i - 1] + _d)
    Z = _gauss_smooth(Z, 6.0)


def at(s):
    """Position (x,y,z), heading angle and left-normal at arc length s."""
    s = float(np.clip(s, 0, LENGTH))
    i = int(np.searchsorted(S, s) - 1)
    i = max(0, min(i, N - 2))
    t = (s - S[i]) / max(S[i + 1] - S[i], 1e-9)
    p = XY[i] * (1 - t) + XY[i + 1] * t
    z = Z[i] * (1 - t) + Z[i + 1] * t
    tg = TAN[i] * (1 - t) + TAN[i + 1] * t
    tg = tg / np.linalg.norm(tg)
    return np.array([p[0], p[1], z]), math.atan2(tg[1], tg[0]), np.array([-tg[1], tg[0]])


def point_at_distance_behind(s, dist):
    """Arc length s2 < s whose road point is `dist` (euclidean) from at(s)."""
    p0 = at(s)[0]
    lo, hi = max(0.0, s - dist * 3), s
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        d = np.linalg.norm(at(mid)[0][:2] - p0[:2])
        if d > dist:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def nearest(x, y):
    d = np.hypot(XY[:, 0] - x, XY[:, 1] - y)
    i = int(np.argmin(d))
    return S[i], d[i]
