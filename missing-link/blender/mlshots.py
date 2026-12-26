"""Shot list: times in seconds, camera keys (u, position, target, fov) and the bridge state for each shot."""
import numpy as np, math
from scipy.interpolate import PchipInterpolator as Pch
from common import ss, lerp
OF = 24
D, X = 125., 152.5
# name: (length, camera keys)
SH = {
 'A': (3.0, [(0, (-364, 18, D + 4.6), (-292, 18, D + 5.4), 62), (.45, (-306, 18, D + 6.0), (-225, 17, D + 14), 62), (1, (-232, 17, D + 8.5), (-158, 17, D + 29), 66)]),
 'B': (2.75, [(0, (-34, 8, D + 78), (-27, -5, D), 56), (.55, (-22, -30, D + 58), (-13, -46, 20), 60), (1, (-10, -58, D + 34), (1, -78, 0), 64)]),
 'C': (3.0, [(0, (-338, -206, 252), (-18, 0, 104), 68), (1, (-306, -240, 226), (-24, 2, 92), 68)]),
 'D': (3.0, [(0, (-X + 48, -76, 92), (-X - 1, -5, 13), 50), (1, (-X + 60, -30, 66), (-X - 3, 0, 14), 50)]),
 'E': (2.75, [(0, (-X + 44, -68, 80), (-X, -19, 65), 48), (1, (-X + 60, -36, 94), (-X, -17, 74), 48)]),
 'F': (3.0, [(0, (-326, -222, 176), (-26, 0, 88), 68), (1, (-334, -210, 262), (-24, 2, 104), 68)]),
 'G': (1.75, [(0, (-300, -4, 232), (0, 2, 128), 58), (1, (-186, -2, 214), (60, 2, 118), 58)]),
 'H': (4.25, [(0, (-X + 82, -64, D + 21), (-X + 38, -18, D), 56), (.5, (-X + 94, -60, D + 12), (-X + 48, -18, D - 1), 54), (1, (-X + 104, -70, D + 24), (-X + 56, -16, D + 1), 56)]),
 'I': (3.25, [(0, (338, -206, 262), (28, 2, 108), 67), (1, (304, -236, 226), (24, 4, 114), 65)]),
 'J': (3.5, [(0, (-X + 98, -84, D + 34), (-X + 34, -18, D + 22), 60), (1, (-X + 122, -66, D + 52), (-X + 42, -17, D + 20), 61)]),
 'K': (4.0, [(0, (-X + 116, -128, D + 46), (-X - 2, -17, D + 26), 60), (.45, (-X + 118, -124, D + 34), (-X, -17, D + 18), 60), (1, (-X + 122, -112, 78), (-X, -14, 70), 62)]),
 'L': (2.25, [(0, (-338, -200, 250), (-26, 2, 112), 67), (1, (-288, -242, 214), (-24, 4, 116), 66)]),
 'M': (2.75, [(0, (-46, -72, D + 34), (0, -8, D), 56), (1, (-22, -86, D + 22), (3, -4, D + 2), 56)]),
 'N': (2.25, [(0, (-62, -64, D + 34), (-34, -17, D), 54), (1, (-32, -62, D + 27), (-14, -17, D), 54)]),
 'O': (2.0, [(0, (66, -76, D + 62), (6, -16, D - 2), 58), (1, (78, -56, D + 50), (20, -16, D - 2), 58)]),
 'P': (3.0, [(0, (344, -216, 276), (26, 4, 108), 67), (1, (286, -276, 204), (18, 6, 114), 66)]),
 'Q': (3.5, [(0, (212, 18.2, D + 14), (282, 17.5, D + 8), 60), (.45, (272, 18, D + 9.5), (340, 17.6, D + 9.5), 58), (.74, (318, 18, D + 5.3), (387, 18, D + 6), 58), (1, (364, 18, D + 4.6), (436, 18, D + 5.4), 62)]),
}
T0 = {}; _t = 0.
for k, v in SH.items(): T0[k] = _t; _t += v[0]
DUR = _t
def cam(s, u):
    K = SH[s][1]; x = [k[0] for k in K]; f = lambda i: Pch(x, np.array([np.atleast_1d(k[i]) for k in K], float), extrapolate=True)(u); P, T, F = f(1), f(2), f(3)[0]
    if s in 'BCFGILOP': P = P + np.array([.6 * math.sin(3.1 * u + 1), .5 * math.sin(2.3 * u), .5 * math.sin(2.7 * u + 2)])      # barely noticeable drone drift
    return P, T, F
def steps(v):
    """climbing form: hold while the lift hardens, then jump one lift"""
    n = math.floor(v); return n + float(ss(.45, .95, v - n))
def state(s, u, t):
    e = lambda a, b: float(ss(a, b, u)); l = lambda a, b: min(max((u - a) / (b - a), 0), 1)
    if s == 'C':
        q = e(.26, .74); st = 15 * (1 - q); p = e(.70, .99); return dict(stage=max(st, 0) if st > .02 else 0., pz=lerp(199., 17., p), traffic=float(u < .17), fin=float(u < .24), pave=lerp(400., -400., e(.06, .24)) if u < .24 else -400., cranes=0, trav=0, close=float(u < .26))
    if s == 'D': return dict(stage=0., pz=17., foot=e(.50, .97) * .999, rebar=lerp(.55, 1., e(0, .42)), cz=62., jib=.35 * u)
    if s == 'E': return dict(stage=0., pz=62 + 4.5 * steps(2. * u + .1), cz=112., jib=.5 * u - .2, hook=lerp(44, 26, u))
    if s == 'F': return dict(stage=0., pz=lerp(48., 199., e(.02, .90)), jib=.7 * u)
    if s == 'G': return dict(stage=0., jib=.2 * u)
    if s == 'H': return dict(stage=lerp(4.02, 5.90, l(.0, 1.)), jib=.2 * u, hook=40.)
    if s == 'I': return dict(stage=lerp(2.02, 7.5, l(0, 1)), jib=.5 * u)
    if s == 'J': return dict(stage=lerp(5.5, 8.98, l(0, 1)), jib=.35 * u, hook=36.)
    if s == 'K': return dict(stage=9., glow=max(0, (u - .08) * 1.9), gon=e(.08, .16), leg=max(0, u - .42) * 2.2, legf=e(.42, .62) * .8, truck=-X - 50 + 84 * u, jib=.15 * u)
    if s == 'L': return dict(stage=lerp(8.5, 14.98, l(0, 1)), cranes=1, close=0., fin=0, jib=.4 * u)
    if s == 'M': return dict(stage=15., close=e(.16, .72), cranes=1, fin=0, trav=0, jib=.2 * u)
    if s == 'N': return dict(pave=lerp(-44., -12., u))
    if s == 'O': return dict(test=lerp(52., 84., u))
    if s == 'Q': return dict(lead=float(Pch([0, .45, .74, 1], [250, 303, 346, 394])(min(max(u, 0), 1)) if 0 <= u <= 1 else (250 + 118 * u if u < 0 else 394 + 185 * (u - 1))))
    return {}
