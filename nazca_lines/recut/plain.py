"""Paint without lettering for the recut: the same red biplane, and a sleeve patch with the hummingbird. Writes recut/textures only; the first film keeps its own paint.
usage: plain.py (python with Pillow, numpy, OpenCV)"""
import os, sys, numpy as np, cv2
H = os.path.dirname(os.path.abspath(__file__)); N_ = os.path.dirname(H); os.makedirs(H + "/textures", exist_ok=True); sys.path.insert(0, N_ + "/blender"); s = open(N_ + "/blender/livery.py").read().split("# round sleeve badge")[0]
def r(a, b): global s; assert s.count(a) == 1, a; s = s.replace(a, b)
r('T = H + "/textures/"', 'T = H + "/recut/textures/"'); r("    l = LOGO.resize(", "    return\n    l = LOGO.resize("); exec(compile(s, "plain", "exec"), dict(__name__="plain", __file__=N_ + "/blender/livery.py"))
import glyphs
n = 1024; k = 2; q = n * k; im = np.zeros((q, q, 4), np.uint8); c = (q // 2, q // 2); C = lambda *rgb: (*rgb[::-1], 255)
for rad, col in ((504, C(240, 226, 194)), (450, C(16, 24, 52)), (420, C(168, 14, 16)), (408, C(16, 24, 52))): cv2.circle(im, c, rad * k, col, -1, cv2.LINE_AA)
p = np.vstack(glyphs.FIG["bird"][0]); p = (p - (p.min(0) + p.max(0)) / 2) / np.ptp(p, axis=0).max() * 690 * k; a = np.radians(35); p = p @ np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]) * [1, -1] + q / 2
cv2.polylines(im, [np.round(p * 16).astype(np.int32)], False, C(240, 226, 194), 9 * k, cv2.LINE_AA, 4); cv2.imwrite(H + "/textures/badge.png", cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA))
