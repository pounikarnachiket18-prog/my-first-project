"""Shared world definition: terrain, river, timeline. Pure numpy, no bpy.
x = across river (right bank +), y = upstream (+), z = up. Units ~ metres. Dam axis at y=0."""
import numpy as np
FPS = 30
DUR = 65.0
NF = int(FPS * DUR)

def ss(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def lerp(a, b, t): return a + (b - a) * t

_rng = np.random.RandomState(7)
_perm = _rng.permutation(512)
_perm = np.concatenate([_perm, _perm])
_ang = _rng.rand(512) * 2 * np.pi
_gx, _gy = np.cos(_ang), np.sin(_ang)

def perlin(x, y, seed=0):
    x = np.asarray(x, float) + seed * 17.31; y = np.asarray(y, float) + seed * 9.77
    xi = np.floor(x).astype(int); yi = np.floor(y).astype(int)
    xf, yf = x - xi, y - yi
    u = xf**3 * (xf * (xf * 6 - 15) + 10); v = yf**3 * (yf * (yf * 6 - 15) + 10)
    def g(ix, iy, dx, dy):
        h = _perm[_perm[ix & 511] + (iy & 511)]
        return _gx[h] * dx + _gy[h] * dy
    a = lerp(g(xi, yi, xf, yf), g(xi + 1, yi, xf - 1, yf), u)
    b = lerp(g(xi, yi + 1, xf, yf - 1), g(xi + 1, yi + 1, xf - 1, yf - 1), u)
    return lerp(a, b, v) * 1.5

def fbm(x, y, o=4, seed=0, gain=.5):
    s = 0; a = 1; n = 0
    for i in range(o):
        s = s + a * perlin(np.asarray(x) * 2**i, np.asarray(y) * 2**i, seed + i); n += a; a *= gain
    return s / n

# ---------------------------------------------------------------- river
def xc(y):
    y = np.asarray(y, float)
    up = 15 * np.sin((y - 22) / 40.0) * ss(22, 65, y)
    dn = -4.5 * np.sin((-y - 28) / 26.0) * ss(28, 50, -y)
    return up + dn

def hw(y):
    y = np.asarray(y, float)
    return 6.0 + 2.5 * ss(12, 60, y) + 0.6 * ss(15, 40, -y)

def zbed(y):
    return 0.012 * np.clip(y, -400, 130)

# spillway channel path (x, y, invert z)
CH = np.array([(8.9, 4.4, 6.42), (10.7, 1.8, 6.36), (11.4, -1.2, 6.05), (11.5, -4.4, 5.2), (10.8, -7.8, 3.95),
               (9.3, -11.0, 2.55), (7.2, -13.8, 1.35), (5.4, -15.6, .72)])

def catmull(P, n=80):
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n // (len(P) - 3), endpoint=False):
            a, b, c, d = P[i - 1:i + 3]
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    out.append(P[-2])
    return np.array(out)
CHP = catmull(CH, 84)

def terrain(x, y, carve=1.0):
    x = np.asarray(x, float); y = np.asarray(y, float)
    wob = 1.1 * fbm(x / 9, y / 9, 3, 3) * (0.25 + .75 * ss(6, 16, np.abs(y)))
    d = np.abs(x - xc(y)) - hw(y) + wob
    zb = zbed(y)
    bed = zb + 0.16 * fbm(x / 1.6, y / 1.6, 3, 11) + .5 * np.clip(ss(-3, 0, d), 0, 1) - .12
    dp = np.maximum(d, 0)
    # gorge
    g = 1.45 * np.minimum(dp, 9) + .30 * np.clip(dp - 9, 0, 60) + (1.6 * fbm(x / 6, y / 6, 4, 21) + 5 * fbm(x / 26, y / 26, 3, 31)) * ss(1, 9, dp)
    # open terrace with the village
    o = 2.5 * ss(0, 3.4, dp) + .025 * dp + .35 * fbm(x / 14, y / 14, 2, 41) * ss(3, 8, dp) + .75 * np.clip(dp - 40, 0, 60) + 6 * fbm(x / 24, y / 24, 3, 51) * ss(40, 60, dp)
    s = ss(13, 27, -y)
    h = lerp(g, o, s)
    # Sahyadri plateaus: flat-topped, stepped basalt
    n = fbm(x / 120 + 3.1, y / 120, 4, 61) + .35 * ss(150, 330, y) + .22 * ss(60, 170, np.abs(x)) - .1
    pl = ss(-.08, .42, n) * (34 + 18 * fbm(x / 90, y / 90, 2, 71)) + 8 * ss(.45, .6, n)
    # hero mesa straight up the valley with a pinnacle
    r = np.hypot((x + 22) / 1.35, y - 372) + 10 * fbm(x / 22, y / 22, 3, 81)
    pl = np.maximum(pl, 50 * ss(80, 38, r) + 26 * ss(150, 62, r))
    r2 = np.hypot(x - 62, y - 345) + 5 * fbm(x / 12, y / 12, 3, 85)
    pl = np.maximum(pl, 78 * ss(40, 4, r2)**.9)
    far = np.maximum(ss(50, 105, dp), ss(230, 300, y))
    pl = pl * np.where(y < 250, .55 + .45 * ss(35, 95, np.abs(x)), 1)
    h = h + pl * far
    # basalt strata terracing on the high ground
    st = 9.5; w = ss(16, 30, h)
    q = (h + 2 * fbm(x / 40, y / 40, 2, 91)) / st; f = q - np.floor(q)
    h = lerp(h, h + st * (ss(.5, .92, f) - f) * .72, w)
    h += .5 * fbm(x / 3, y / 3, 3, 95) * ss(3, 12, dp) * (1 - s * .85)
    z = np.where(d < 0, bed, bed * 0 + zb + .38 + h)
    if np.any(carve):
        near = (np.abs(x - 9) < 11) & (np.abs(y + 5) < 17)
        if near.any():
            X = np.broadcast_to(x, z.shape)[near]; Y = np.broadcast_to(y, z.shape)[near]
            dd = np.hypot(X[:, None] - CHP[None, :, 0], Y[:, None] - CHP[None, :, 1]); k = dd.argmin(1)
            dm = dd[np.arange(len(k)), k]; zt = CHP[k, 2] - .42
            zz = z[near]; w = ss(4.2, 1.75, dm) * carve
            z = z.copy(); z[near] = lerp(zz, zt, w)
    return z

def rdist(x, y):
    return np.abs(np.asarray(x) - xc(y)) - hw(y)

# ---------------------------------------------------------------- timeline (seconds)
def key(t, ks, ease=True):
    ts = [k[0] for k in ks]; vs = [k[1] for k in ks]
    if t <= ts[0]: return vs[0]
    for i in range(len(ts) - 1):
        if t <= ts[i + 1]:
            u = (t - ts[i]) / (ts[i + 1] - ts[i])
            if ease: u = u * u * (3 - 2 * u)
            return vs[i] + (vs[i + 1] - vs[i]) * u
    return vs[-1]

WL = [(0, 1.1), (6, 1.1), (9.5, 1.55), (18.2, 1.62), (19.2, 2.3), (20.2, 3.7), (20.85, 5.5), (21.75, 5.5), (22.9, 3.0), (23.5, 1.35), (24.2, 1.5),
      (26.2, 4.3), (27.2, 5.5), (28.6, 6.35), (30.1, 6.35), (30.75, .75), (32.9, .75), (34.0, 2.2), (37.0, 6.74), (65, 6.74)]
def level(t): return key(t, WL)

# stones: (name, model index, land time, centre, radii, seed)
B1, B2, B3 = 5.95, 7.15, 8.35
STONES = [
    ('B1', 0, B1, (-4.35, 0.0, 1.10), (2.05, 1.65, 1.60)),
    ('B2', 1, B2, (0.0, -0.1, 1.05), (1.78, 1.55, 1.62)),
    ('B3', 2, B3, (4.3, 0.05, 1.10), (2.0, 1.7, 1.52)),
    ('G1', 3, 17.45, (-2.12, 0.15, .45), (.62, .75, .62)), ('G2', 4, 17.70, (2.1, 0.1, .45), (.62, .75, .62)),
    ('G3', 5, 17.95, (-2.1, 0.05, 1.35), (.66, .7, .55)), ('G4', 3, 18.15, (2.12, 0.05, 1.35), (.66, .7, .55)),
    ('G5', 4, 18.35, (-2.08, 0.0, 2.05), (.6, .62, .45)), ('G6', 5, 18.5, (2.1, 0.0, 2.05), (.62, .62, .45)),
]
for i, x in enumerate((-6.1, -3.65, -1.2, 1.25, 3.7, 6.15)):
    STONES.append((f'M{i}', (i * 2 + 1) % 6, 19.0 + .16 * i, (x, .05 * (-1)**i, 3.12 + .06 * (i % 3)), (1.33, 1.18, .86)))
for i, x in enumerate((-7.2, -4.95, -2.45, 0.0, 2.45, 4.95, 7.2)):
    STONES.append((f'T{i}', (i * 5 + 2) % 6, 20.0 + .13 * i, (x, .08 * (-1)**(i + 1), 4.52 + .05 * (i % 2)), (1.33, 1.1, .82)))
WASH = 21.55          # barrier starts to fail
CLAY = (17.9, 18.9)
MAS_T0, MAS_DT = 23.4, .33   # masonry course start / spacing
MAS_H, MAS_N = 1.0, 7
MAS_Y = (-.6, 1.0)
def masonry_top(t):
    if t > 30.45: return 0
    return max(0, min(MAS_N, (t - MAS_T0) / MAS_DT)) * MAS_H
CON_T0, CON_DT, CON_N = 30.75, .27, 8
def con_toe(i): return 1.0 - 1.7 - .74 * (CON_N - 1 - i)
def con_prog(i, t): return float(np.clip((t - CON_T0 - i * CON_DT) / (CON_DT * 1.15), 0, 1))
CHAN_T = (25.2, 26.7)
SPILL_ON = 36.2
PIPE_X, PIPE_Z, PIPE_R = -2.0, 1.55, .5
VALVE_OPEN = (45.85, 47.1)
JET_ON = 48.78        # the drop's-eye shot (46.7-49.2) carries the water from the valve to the wheel
PRE = 1.2             # seconds of river before t = 0, dissolved into the ending so the film loops
WHEEL = (-2.0, -11.7, 2.38)     # turbine shaft centre
WHEEL_R = 1.15                  # jet pitch radius
NOZ_Y = -8.95
def jet(t): return key(t, [(JET_ON, 0), (JET_ON + .45, 1)])
JET_HIT = 49.0
def wheel_speed(t): return 2.9 * ss(49.0, 51.2, t)       # rad/s
def wheel_angle(t):
    n = np.arange(0, max(t, 0), 1 / 120.); return float(np.sum(2.9 * ss(49.0, 51.2, n)) / 120)
def dusk(t): return float(ss(55.9, 59.7, t))

def stone_state(s, t):
    """returns centre xyz, rot xyz, visible, settled(bool)"""
    name, m, tl, c, r = s
    c = np.array(c, float); big = name[0] == 'B'
    T = 1.15 if big else .55
    H = 13.0 if big else 5.5
    if t < tl - T: return c, np.zeros(3), False, False
    seed = sum(map(ord, name)); rg = np.random.RandomState(seed); spin = rg.uniform(-1, 1, 3)
    if t < tl:
        u = (tl - t) / T
        return c + [0, 0, H * (1 - (1 - u)**2)] , spin * u * 1.1, True, False
    u = t - tl
    settle = -.07 * np.exp(-5 * u) * np.sin(16 * u) * (1.6 if big else .7)
    p = c + [0, 0, settle]; rot = spin * .05 * np.exp(-5 * u) * np.sin(13 * u)
    order = {'T': 0, 'M': .28, 'G': .45, 'B': .55}[name[0]]
    tw = WASH + order + .05 * abs(c[0]) + .12 * rg.rand()
    if t > tw:
        a = t - tw; v = 7.5 + 3 * rg.rand() - (1.2 if big else 0)
        s_ = v * (a - .35 * (1 - np.exp(-a / .35)))
        ny = c[1] - s_
        zt = -.2 + r[2] * .55 + .012 * ny
        zfall = max(zt, c[2] - 4.9 * a * a * .8) + .18 * abs(np.sin(a * 7 + seed))
        p = np.array([c[0] * (1 - .25 * ss(0, 1.5, a)) + .6 * np.sin(a * 3 + seed) * ss(0, 1, a), ny, zfall])
        rot = np.array([s_ / max(r[1], .5) * .9, .3 * np.sin(a * 2 + seed), .4 * a * spin[2]])
        return p, rot, t < 23.6, False
    return p, rot, True, True
