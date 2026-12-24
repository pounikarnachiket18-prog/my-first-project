"""Real terrain: SRTM-based AWS terrain tiles (public) around the Kullu-Manali valley, straightened along the river.
World +Y runs up the valley; the valley floor is height 0. Needs numpy, scipy, pillow. Writes assets/dem.npy (12 m grid)."""
import io, math, os, urllib.request as u, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, gaussian_filter1d as g1, map_coordinates as mc
A = os.path.dirname(os.path.abspath(__file__)) + "/assets/"; Z = 12; LAT, LON = 32.17, 77.17; N = 2 ** Z; R = 3
cx = int((LON + 180) / 360 * N); cy = int((1 - math.asinh(math.tan(math.radians(LAT))) / math.pi) / 2 * N)
def tile(a):
    d = u.urlopen(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{cx + a[0]}/{cy + a[1]}.png", timeout=60).read(); p = np.array(Image.open(io.BytesIO(d)).convert("RGB")).astype(float); return a, p[..., 0] * 256 + p[..., 1] + p[..., 2] / 256 - 32768
n = 2 * R + 1; H = np.zeros((n * 256, n * 256))
with ThreadPoolExecutor(8) as t:
    for (i, j), h in t.map(tile, [(i, j) for i in range(-R, R + 1) for j in range(-R, R + 1)]): H[(j + R) * 256:(j + R + 1) * 256, (i + R) * 256:(i + R + 1) * 256] = h
h = gf(H, 1.2); rows = np.arange(1700, 420, -1); c = 660; C = []; B = []
for r in rows[200:]:
    lo = max(0, c - 7); c = lo + int(np.argmin(h[r][lo:c + 8])); C.append(c); B.append(h[r][c])
C = [C[0]] * 200 + C; B = [B[0]] * 200 + B; C = g1(np.array(C, float), 30); B = g1(np.array(B), 12)
M = 32.35 * .75                                   # metres of film world per DEM pixel (valley slightly tightened)
x = np.arange(-8400, 8401, 12.); y = np.arange(-8400, 20401, 12.); r = np.clip(1330 - y / M, rows[-1] + 1, 1699); q = np.interp(-r, -rows, C); b = np.interp(-r, -rows, B)
K = mc(gf(H, .7), [np.repeat(r[:, None], len(x), 1), np.clip(q[:, None] + x[None] / M, 0, H.shape[1] - 1)], order=3) - b[:, None]
np.save(A + "dem.npy", (K * .80).astype(np.float32)); print(K.shape, K.min(), K.max())
