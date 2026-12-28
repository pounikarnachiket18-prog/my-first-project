"""Big-dam world: terrain, river and layout. Pure numpy. x = across (right bank +), y = upstream (+), z = up, metres. Dam axis at y = 0."""
import numpy as np
from common import fbm, ss, lerp
HW = 80.; W = HW - 38      # half width of the river; W = how much wider than the first layout
CR, E, SP = 100., 225., 45.   # dam: crest level, half length, half width of the five-door spillway
def xc(y): y = np.asarray(y, float); return 95 * np.sin((y - 300) / 300.) * ss(300, 620, y) - 20 * np.sin((-y - 230) / 210.) * ss(230, 420, -y)
def hw(y): y = np.asarray(y, float); return HW + 50 * ss(260, 900, y) - 34 * ss(170, 330, -y)
def rd(x, y): return np.abs(np.asarray(x, float) - xc(y)) - hw(y)
# diversion tunnel: portal centre, axis into the hill, normal
P0 = np.array([92. + W, 120.]); U = np.array([.69, -.724]); U /= np.linalg.norm(U); N = np.array([-U[1], U[0]])
TR, TS, TF, BT = 16., 4., -8., 40.      # radius, springing z, floor z, portal block top
UC, DC = 60., -125.                      # cofferdam axes
def portal_ac(x, y): return (x - P0[0]) * U[0] + (y - P0[1]) * U[1], (x - P0[0]) * N[0] + (y - P0[1]) * N[1]

def terrain(x, y, site=0., approach=0., up=0., dn=0., plug=0.):
    """site: haul roads and cleared banks; up / dn: cofferdams (0..1); approach: tunnel approach cut; plug: rock left at its river end"""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); d = rd(x, y) + 260 * ss(1700, 2000, y) + 5 * fbm(x / 34, y / 34, 3, 3); dp = np.maximum(d, 0)
    bed = -8.5 + 1.6 * fbm(x / 15, y / 15, 3, 11) + .5 * fbm(x / 4, y / 4, 2, 12) + 8.5 * ss(-20, 0, d)
    rough = (9 * fbm(x / 34, y / 34, 4, 21) + 20 * fbm(x / 120, y / 120, 3, 31))
    g0 = 1.12 * np.minimum(dp, 75) + .35 * np.clip(dp - 75, 0, 200)
    g1 = np.interp(dp, [0, 14, 27, 105, 400], [0, 16, 16.4, 122, 230])
    k = site * ss(-330, -280, y) * ss(330, 270, y); g = lerp(g0, g1, k) + rough * ss(2, 40, dp) * lerp(1, ss(27, 60, dp), k)
    o = 5 * ss(0, 14, dp) + .035 * dp + 1.2 * fbm(x / 50, y / 50, 2, 41) + .5 * np.clip(dp - 520, 0, 300) + 18 * fbm(x / 90, y / 90, 3, 51) * ss(520, 640, dp)
    h = lerp(g, o, ss(190, 330, -y))
    n = fbm(x / 430 + 3.1, y / 430, 4, 61) + .35 * ss(600, 1300, y) + .25 * ss(220, 600, np.abs(x)) - .08
    pl = ss(-.08, .42, n) * (150 + 70 * fbm(x / 320, y / 320, 2, 71)); r = np.hypot((x + 90) / 1.35, y - 2280) + 40 * fbm(x / 80, y / 80, 3, 81); pl = np.maximum(pl, 230 * ss(330, 150, r) + 110 * ss(620, 250, r))
    r2 = np.hypot(x - 260, y - 2150) + 22 * fbm(x / 45, y / 45, 3, 85); pl = np.maximum(pl, 330 * ss(170, 15, r2)**.9)
    h = h + pl * np.maximum(ss(190, 420, dp) * lerp(1, ss(560, 800, dp), ss(150, 300, -y)), ss(1750, 2050, y))
    q = (h + 8 * fbm(x / 150, y / 150, 2, 91)) / 34.; f = q - np.floor(q); h = lerp(h, h + 34 * (ss(.5, .92, f) - f) * .7, ss(70, 130, h))
    h = h + 1.2 * fbm(x / 9, y / 9, 3, 95) * ss(4, 20, dp) * (1 - .8 * k * ss(30, 26, dp)); z = np.where(d < 0, bed, .1 + h)
    if approach:
        a, c = portal_ac(x, y); wob = 2 * fbm(x / 12, y / 12, 3, 77); fl = TF + .5 + .7 * fbm(x / 6, y / 6, 2, 78); cut = fl + 1.9 * np.maximum(np.abs(c) - 26 + wob * ss(-4, -20, a), 0); m = (a < 7) & (a > -170)
        z = np.where(m, np.minimum(z, cut + 60 * ss(-150, -170, a)), z)
        bench = BT - 2 + 11 * np.floor(np.maximum(a - 7, 0) / 9.) + 11 * ss(.55, .95, (np.maximum(a - 7, 0) / 9.) % 1) + 2.2 * np.maximum(np.abs(c) - 56, 0); z = np.where((a >= 7) & (a < 150), np.minimum(z, np.maximum(bench, BT - 2)), z)
        if plug: z = np.maximum(z, np.where(np.abs(c) < 75, plug * (5.5 - .55 * np.abs(a + 62) + 1.5 * wob), -99))
    for on, y0, cr, sl in ((up, UC, 16., 1.65), (dn, DC, 9., 1.9)):
        if on: e = cr * on - np.maximum(np.abs(y - y0) - 7, 0) / sl + .9 * fbm(x / 5, y / 5, 3, 97) * ss(5, 10, np.abs(y - y0)); z = np.where(d < 18, np.maximum(z, e), z)
    return z

def spaced(a, b, d0, lo, hi, g=1.035, dmax=16.):
    mid = list(np.arange(lo, hi + 1e-6, d0)); u = []; x = hi; d = d0
    while x < b: d = min(d * g, dmax); x += d; u.append(x)
    l = []; x = lo; d = d0
    while x > a: d = min(d * g, dmax); x -= d; l.append(x)
    return np.array(l[::-1] + mid + u)
