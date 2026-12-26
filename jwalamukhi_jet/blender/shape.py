"""Outer shape of the jumbo (metres, +X nose, +Y left wing, +Z up). Pure numpy, shared by the modeller and the livery painter."""
import numpy as np
from scipy.interpolate import PchipInterpolator as PI
# x, half width, bottom, top of the main body
BODY = np.array([(-36.4, .12, 2.15, 2.5), (-35., .42, 1.85, 2.85), (-30., 1.32, .55, 3.1), (-24., 2.30, -1.2, 3.22), (-18., 2.98, -2.55, 3.25), (-12., 3.25, -3.18, 3.25), (-6, 3.25, -3.25, 3.25), (20., 3.25, -3.25, 3.25), (24., 3.20, -3.23, 3.25), (27., 3.0, -3.1, 3.12), (29., 2.58, -2.80, 2.62), (30.5, 1.98, -2.36, 1.80), (31.5, 1.28, -1.80, .82), (32.1, .66, -1.30, .10), (32.35, .07, -.72, -.58)])
HUMP = np.array([(4., 2.9), (7., 3.2), (10., 3.95), (14., 4.72), (18., 4.88), (24., 4.86), (25.6, 4.66), (27., 4.16), (28.3, 3.42), (29.6, 2.45), (30.6, 1.5)])
fb = [PI(BODY[:, 0], BODY[:, j]) for j in (1, 2, 3)]; fh = PI(HUMP[:, 0], HUMP[:, 1])
def _rad(x, a):
    x = np.asarray(x, float); a = np.asarray(a, float); w, zb, zt = [f(x) for f in fb]; zc = (zb + zt) / 2; h = (zt - zb) / 2; s, c = np.sin(a), np.cos(a)
    r = 1 / np.sqrt((s / w) ** 2 + (c / h) ** 2)
    top = np.where((x > 4.) & (x < 30.6), fh(np.clip(x, 4, 30.6)), -9.); cz = np.minimum(2.35, top - .3) - zc; hh = np.maximum(top - 2.35, .02); hw = 2.42 * np.clip((top - 2.2) / 1.4, .05, 1) ** .4
    # ray from the body centre against the upper-deck ellipse
    A = (s / hw) ** 2 + (c / hh) ** 2; B = -2 * c * cz / hh ** 2; C = (cz / hh) ** 2 - 1; D = B * B - 4 * A * C; r2 = np.where((D > 0) & (top > zt - .25), (-B + np.sqrt(np.maximum(D, 0))) / (2 * A), 0.); r2 = np.where(c > 0, np.maximum(r2, 0), 0)
    p = 7.; m = np.maximum(r, r2); return m * ((r / m) ** p + (r2 / m) ** p) ** (1 / p), zc, s, c
def surf(x, a, off=0.):
    """Point on the skin. a: angle from straight up, positive to +Y (left side). The nose is smoothed where the two lobes meet."""
    x = np.asarray(x, float); a = np.asarray(a, float); R, zc, s, c = _rad(x, a); w = np.clip((x - 21.5) / 4, 0, 1); w = w * w * (3 - 2 * w)
    if np.any(w > 0):
        S = 0; N = 0
        for i in (-2, -1, 0, 1, 2):
            for j in (-2, -1, 0, 1, 2): g = np.exp(-(i * i + j * j) / 2.6); S = S + g * _rad(np.minimum(x + i * np.minimum(.42, (32.35 - x) * .28), 32.35), a + j * .17)[0]; N += g
        R = R * (1 - w) + S / N * w
    R = R + off; return np.stack(np.broadcast_arrays(x, R * s, zc + R * c), -1)
def ang(x, z, side=1, lo=.05, hi=3.09):
    """Angle at which the skin at station x has height z."""
    a = np.linspace(lo, hi, 900); q = surf(np.full(900, float(x)), a)[:, 2]; return side * float(np.interp(-z, -q, a))
U0, U1, V0, V1 = -37., 33., -4., 6.                      # side view covered by the livery sheet
# wing: span, leading edge x, chord, z, thickness
SEMI = 29.8
def wle(y): return 10.6 - .845 * (y - 2.6)
def wz(y): return -1.95 + .105 * (y - 2.6) + .0021 * np.maximum(y - 2.6, 0) ** 2
WING = [(1.2, 11.8, 16.6, -2.05, 1.12), (3.3, wle(3.3), 14.9, wz(3.3), 1.12), (7., wle(7.), 11.9, wz(7.), 1.0), (11.8, wle(11.8), 8.9, wz(11.8), .9), (16., wle(16.), 7.5, wz(16.), .86), (21., wle(21.), 5.9, wz(21.), .82), (26., wle(26.), 4.55, wz(26.), .8), (29.2, wle(29.2), 3.75, wz(29.2), .78), (29.8, wle(29.8) - .35, 3.1, wz(29.8), .6)]
ENG = [(11.9, 1), (20.9, 2)]
