"""Shot list: times in seconds, camera keys (u, position, target, fov) and the bridge state for each shot."""
import numpy as np, math
from scipy.interpolate import PchipInterpolator as Pch
from common import ss, lerp
OF = 24
D, X = 125., 152.5
# name: (length, camera keys)
SH = {
 'A': (4.6, [(0, (-372, 18, D + 4.6), (-300, 18, D + 5.2), 62), (.42, (-300, 18, D + 6.5), (-215, 17, D + 16), 62), (1, (-214, 17, D + 9), (-140, 17, D + 30), 66)]),
 'B': (4.6, [(0, (-34, 8, D + 78), (-27, -5, D), 56), (.55, (-22, -30, D + 58), (-13, -46, 20), 60), (1, (-10, -58, D + 34), (1, -78, 0), 64)]),
 'C': (4.6, [(0, (-338, -206, 252), (-18, 0, 104), 68), (1, (-306, -240, 226), (-24, 2, 92), 68)]),
 'D': (5.4, [(0, (-X + 48, -76, 92), (-X - 1, -5, 13), 50), (1, (-X + 60, -30, 66), (-X - 3, 0, 14), 50)]),
 'E': (5.4, [(0, (-X + 44, -68, 80), (-X, -19, 65), 48), (1, (-X + 60, -36, 94), (-X, -17, 74), 48)]),
 'F': (5.0, [(0, (-326, -222, 176), (-26, 0, 88), 68), (1, (-334, -210, 262), (-24, 2, 104), 68)]),
 'G': (3.6, [(0, (-300, -4, 232), (0, 2, 128), 58), (1, (-186, -2, 214), (60, 2, 118), 58)]),
 'H': (7.6, [(0, (-X + 82, -64, D + 21), (-X + 38, -18, D), 56), (.5, (-X + 94, -60, D + 12), (-X + 48, -18, D - 1), 54), (1, (-X + 104, -70, D + 24), (-X + 56, -16, D + 1), 56)]),
 'I': (5.4, [(0, (338, -206, 262), (28, 2, 108), 67), (1, (304, -236, 226), (24, 4, 114), 65)]),
 'J': (6.4, [(0, (-X + 98, -84, D + 34), (-X + 34, -18, D + 22), 60), (1, (-X + 122, -66, D + 52), (-X + 42, -17, D + 20), 61)]),
 'K': (7.0, [(0, (-X + 116, -128, D + 46), (-X - 2, -17, D + 26), 60), (.45, (-X + 118, -124, D + 34), (-X, -17, D + 18), 60), (1, (-X + 122, -112, 78), (-X, -14, 70), 62)]),
 'L': (3.8, [(0, (-338, -200, 250), (-26, 2, 112), 67), (1, (-288, -242, 214), (-24, 4, 116), 66)]),
 'M': (4.8, [(0, (-46, -72, D + 34), (0, -8, D), 56), (1, (-22, -86, D + 22), (3, -4, D + 2), 56)]),
 'N': (3.8, [(0, (-62, -64, D + 34), (-34, -17, D), 54), (1, (-32, -62, D + 27), (-14, -17, D), 54)]),
 'O': (3.4, [(0, (66, -76, D + 62), (6, -16, D - 2), 58), (1, (78, -56, D + 50), (20, -16, D - 2), 58)]),
 'S': (3.6, [(0, (-40, 262, 158), (-300, 104, 142), 60), (1, (-78, 212, 134), (-300, 84, 146), 60)]),
 'R': (3.6, [(0, (66, -56, D + 17), (-30, -13, D + 3), 56), (1, (24, -52, D + 11), (-78, -13, D + 5), 56)]),
 'P': (5.4, [(0, (344, -216, 276), (26, 4, 108), 67), (1, (286, -276, 204), (18, 6, 114), 66)]),
 'Q': (6.8, [(0, (172, 18.4, D + 17), (240, 17.4, D + 6), 60), (.42, (252, 18, D + 10), (320, 17.6, D + 10), 58), (.72, (311, 18, D + 5.2), (380, 18, D + 6), 58), (1, (372, 18, D + 4.6), (444, 18, D + 5.2), 62)]),
}
T0 = {}; _t = 0.
for k, v in SH.items():
    T0[k] = _t; _t += v[0] * (k not in 'SR')      # the monsoon shots were added late and must not shift the others' clocks
DUR = _t
RAIN = 'GISR'            # monsoon shots; the falling rain itself is drawn in rain.py
def cam(s, u):
    K = SH[s][1]; x = [k[0] for k in K]; f = lambda i: Pch(x, np.array([np.atleast_1d(k[i]) for k in K], float), extrapolate=True)(u); P, T, F = f(1), f(2), f(3)[0]
    if s in 'BCFGILOPRS': P = P + np.array([.6 * math.sin(3.1 * u + 1), .5 * math.sin(2.3 * u), .5 * math.sin(2.7 * u + 2)])      # barely noticeable drone drift
    return P, T, F
def steps(v):
    """climbing form: hold while the lift hardens, then jump one lift"""
    n = math.floor(v); return n + float(ss(.45, .95, v - n))
def state(s, u, t):
    e = lambda a, b: float(ss(a, b, u)); l = lambda a, b: min(max((u - a) / (b - a), 0), 1)
    if s == 'C':
        q = e(.26, .74); st = 15 * (1 - q); p = e(.70, .99); return dict(stage=max(st, 0) if st > .02 else 0., pz=lerp(199., 17., p), traffic=float(u < .17), fin=float(u < .24), pave=lerp(400., -400., e(.06, .24)) if u < .24 else -400., cranes=0, trav=0, close=float(u < .26))
    if s == 'D': return dict(stage=0., pz=17., foot=e(.50, .97) * .999, rebar=lerp(.55, 1., e(0, .42)), cz=62., jib=.35 * u)
    if s == 'E': return dict(stage=0., pz=62 + 4.5 * steps(3.1 * u + .1), cz=112., jib=.5 * u - .2, hook=lerp(44, 26, u))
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
    if s == 'Q': return dict(lead=float(Pch([0, .42, .72, 1], [214, 282, 339, 402])(min(max(u, 0), 1)) if 0 <= u <= 1 else (214 + 160 * u if u < 0 else 402 + 220 * (u - 1))))
    return {}
