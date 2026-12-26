"""Where the nine volcanoes stand: x, y, base offset, size, turn (radians), which moment of the ash simulation. The first is the main one."""
import math
F, R = (-.79, .61), (.61, .79)            # away from camera, to the right of it
def _p(f, r, s, a, v, up=450.): return (f * F[0] + r * R[0], f * F[1] + r * R[1], up + (1 - s) * 900, s, a, v)
CHAIN = [(0., 0., 0., 1., 0., 0), _p(3300, -3500, .62, 2.1, 1), _p(3000, 4350, .70, 4.0, 2), _p(8200, -1300, .66, 1.1, 2), _p(8600, 2900, .74, 3.1, 1), _p(9000, -5600, .78, 5.2, 0), _p(15500, 1700, .95, .7, 1), _p(16000, -4100, .88, 2.8, 2), _p(17000, 6700, 1., 4.6, 0)]
