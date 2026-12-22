"""Camera plan. Each shot: name, start, end (global seconds), cut plane, lens (vertical fov deg), keyed positions/targets."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
SHOTS = {
 # continuous: valley reveal -> boulders -> overhead
 'A': dict(t=(0, 12.0), fov=52, keys=[(-1.2, (-7.4, -64.5, 56), (2.4, 84, 6.6)), (0, (-6, -58, 47), (2, 70, 6)), (2.4, (-3, -44, 27), (1, 40, 5)), (4.9, (0, -26.5, 11.5), (0, 20, 5.0)), (8.7, (0, -23.5, 10.4), (0, 14, 3.0)), (10.6, (0, -10.5, 23), (0, -1.0, .6)), (12, (.0, -7.6, 24.5), (0, -1.6, .6))]),
 'B': dict(t=(12.0, 14.4), fov=42, keys=[(12, (-3.9, -6.6, 2.35), (-1.9, -.6, 1.1)), (14.4, (-2.7, -5.2, 1.95), (-2.0, .2, 1.1))]),
 'C': dict(t=(14.4, 15.8), fov=60, uw=True, keys=[(14.4, (-3.2, 6.2, .62), (-1.9, .2, .85)), (15.8, (-2.6, 4.4, .66), (-2.0, .0, .9))]),
 'D': dict(t=(15.8, 26.95), fov=50, keys=[(15.8, (6, -13, 17), (0, .6, .8)), (17.6, (1, -22.5, 11.5), (0, 5, 1.5)), (20.6, (-.8, -24, 12), (0, 5, 2.8)), (23.0, (-1.8, -25, 14.5), (.3, 4, 2)), (25.2, (-4.2, -26, 19), (1.6, 0, 2.6)), (26.95, (-6.2, -27, 22), (2.6, -1, 2.8))]),
 'E': dict(t=(26.95, 34.0), fov=46, cut=0.0, keys=[(26.95, (31, .2, 5.0), (0, .8, 3.6)), (30, (28.5, .4, 4.8), (0, .9, 3.5)), (34, (30, -.6, 5.4), (0, -.6, 4.0))]),
 'F': dict(t=(34.0, 40.2), fov=52, keys=[(34, (-11, -29, 10), (0, 2, 5)), (37, (-6, -36, 21), (.8, 6, 5.0)), (40.2, (4, -38, 33), (1.8, 5, 3.0))]),
 'G': dict(t=(40.2, 42.75), fov=48, keys=[(40.2, (-5.2, -18.6, 5.0), (-1.8, -6.6, 2.7)), (42.75, (-5.6, -16.6, 4.3), (-1.9, -7.2, 2.5))]),
 'H': dict(t=(42.75, 45.2), fov=46, cut=-2.0, keys=[(42.75, (27, -3.2, 4.6), (-2, -3.0, 3.8)), (45.2, (24, -3.8, 4.0), (-2, -3.4, 3.0))]),
 # valve is opened with the turbine already waiting
 'J': dict(t=(45.2, 46.7), fov=48, keys=[(45.2, (-6.4, -16.6, 5.2), (-1.7, -9.6, 2.3)), (46.7, (-6.9, -17.4, 5.0), (-1.6, -9.9, 2.35))]),
 # drop's-eye ride (ride.py)
 'W': dict(t=(46.7, 49.2), fov=66, ride=True, keys=[]),
 'I': dict(t=(49.2, 65.0), fov=48, fov2=(55.5, 62.0, 57), keys=[(48.6, (-7.0, -17.4, 4.6), (-1.6, -10.8, 2.1)), (50.6, (-5.4, -18.0, 4.3), (-1.2, -11.4, 2.1)), (53.2, (1.0, -19.8, 4.6), (.9, -11.6, 2.35)), (54.9, (2.6, -21.5, 5.6), (1.0, -11.2, 2.8)), (57.4, (1.6, -44, 16), (0, -8, 5)), (60.4, (-1, -100, 36), (0, -24, 8)), (63.2, (-1.5, -138, 50), (0, -36, 10)), (65.0, (-1.5, -146, 53), (0, -38, 10))]),
}
def cam(name, t):
    s = SHOTS[name]
    if s.get('ride'): from ride import ride_cam; return ride_cam(t)
    K = s['keys']; ts = np.array([k[0] for k in K], float); P = np.array([k[1] for k in K], float); T = np.array([k[2] for k in K], float)
    if '_c' not in s:
        g = np.arange(ts[0] - 1, ts[-1] + 1, 1 / 60.); f = []
        for A in (P, T):
            c = PchipInterpolator(ts, A)(np.clip(g, ts[0], ts[-1])); 
            if len(ts) == 2: u = np.clip((g - ts[0]) / (ts[1] - ts[0]), 0, 1)[:, None]; c = A[0] + (A[1] - A[0]) * u; f.append(c); continue
            f.append(gaussian_filter1d(c, 22, axis=0, mode='nearest'))
        s['_c'] = (g, f)
    g, f = s['_c']; return [np.array([np.interp(t, g, a[:, i]) for i in range(3)]) for a in f]
