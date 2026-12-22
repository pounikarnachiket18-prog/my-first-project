"""Procedural geography for the fictional Konkan coast: height, land/water, land-use and scatter points -> assets/gen/geo.npz + maps."""
import numpy as np, os
from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt, map_coordinates
from PIL import Image
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/assets/gen/"
X0, X1, Y0, Y1 = -1500, 9500, -6500, 3500; R = 2.5            # inner map extent and metres per pixel
nx, ny = int((X1 - X0) / R), int((Y1 - Y0) / R); SEA = -40.
rng = np.random.default_rng(21)
import cv2
def noise(cell, seed, shape=(ny, nx), px=R):
    """Value noise: smooth resize of a random lattice (fast)."""
    r = np.random.default_rng(seed); h, w = shape; gh, gw = int(h * px / cell) + 4, int(w * px / cell) + 4
    a = r.standard_normal((gh, gw)).astype(np.float32); s = cell / px
    M_ = np.array([[1 / s, 0, 1], [0, 1 / s, 1]], np.float64)
    if s > 12:       # evaluate coarse with cubic, then linear up
        k = int(min(16, s // 4)); hc, wc = h // k + 3, w // k + 3
        c_ = cv2.warpAffine(a, np.array([[k / s, 0, 1], [0, k / s, 1]], np.float64), (wc, hc), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
        return cv2.warpAffine(c_, np.array([[1 / k, 0, 0], [0, 1 / k, 0]], np.float64), (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    return cv2.warpAffine(a, M_, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
def fbm(cell, seed, o=5, g=.5): return sum(g ** i * noise(cell / 2 ** i, seed + i) for i in range(o))
xs = X0 + (np.arange(nx) + .5) * R; ys = Y0 + (np.arange(ny) + .5) * R; X, Y = np.meshgrid(xs, ys); X = X.astype(np.float32); Y = Y.astype(np.float32)
def polydist(pts):
    d = np.full(X.shape, 1e9, np.float32); w = np.zeros(X.shape, np.float32)
    for (ax, ay, aw), (bx, by, bw) in zip(pts, pts[1:]):
        t = np.clip(((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
        q = np.hypot(X - ax - t * (bx - ax), Y - ay - t * (by - ay)); m = q < d; d[m] = q[m]; w[m] = (aw + t * (bw - aw))[m]
    return d, w
n1 = fbm(1500, 1, 6); n2 = fbm(420, 20, 5)
# signed land field (metres, + = land)
south = Y - (-1950 + 260 * np.sin(X / 760.) + 330 * np.sin(X / 2100. + 1.) + 230 * n1)                 # mainland north of the bay
south = np.where(X > 5200, np.maximum(south, (X - 7600 - 700 * np.sin(Y / 1300.) - 320 * n1)), south)     # far shore closes the bay to the east
west = X - (-900 + 160 * n1)
land = np.minimum(south, west)
for pts in ([(3250, -2600, 330), (3150, -1700, 210), (3380, -1050, 170), (3900, -500, 190), (4700, -350, 170), (5600, -700, 200), (6600, -350, 150), (7800, 200, 120), (9500, 500, 90)],
            [(4700, -350, 120), (4600, 500, 90), (5200, 1400, 70), (6200, 2000, 50)], [(5600, -700, 170), (5500, -1500, 230), (5900, -2300, 330)],
            [(1750, -2100, 150), (1650, -1550, 95), (1900, -1150, 40)], [(3900, -500, 90), (3300, 200, 70), (2500, 700, 45), (1900, 1500, 25)], [(6600, -350, 110), (6900, -1300, 130), (6700, -2100, 190)]):
    d, w = polydist(pts); land = np.minimum(land, d - w * (1 + .32 * n2) - 30 * n1)
for (cx, cy, r) in ((4300, -2350, 210), (2350, -2750, 150), (5150, -1350, 140), (6300, -1050, 170)):          # islands
    land = np.maximum(land, r * (1 + .35 * n2) - np.hypot((X - cx) * .8, Y - cy))
mask = land > 0
dl = cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, 5) * R; dw = cv2.distanceTransform((~mask).astype(np.uint8), cv2.DIST_L2, 5) * R
h = SEA + 1.2 + 26 * (1 - np.exp(-dl / 120)) + 10 * (1 - np.exp(-dl / 900)) * (1.0 + .9 * n1 + .35 * n2) + 60 * np.clip((X - 5500) / 5000, 0, 1) * np.clip(1 + n1, 0, 3) * (1 - np.exp(-dl / 900)) + 1.0 * fbm(60, 50, 3)
h = np.where(mask, np.maximum(h, SEA + .5), SEA - np.minimum(dw * .10, 30) - .3)
# airfield plateau
af = np.clip(1.25 - np.maximum(np.abs(X - 90) / 420, np.abs(Y - 30) / 330), 0, .25) / .25; af = af * af * (3 - 2 * af); h = h * (1 - af) + 0 * af
gyx = np.hypot(*np.gradient(cv2.GaussianBlur(h.astype(np.float32), (0, 0), 2), R))
# roads: gridlike in the town, winding outside
town = np.exp(-(((X - 2420) / 560) ** 2 + ((Y + 930) / 430) ** 2)) * mask
sub = np.clip(.75 * np.exp(-(((X - 1500) / 520) ** 2 + ((Y + 520) / 480) ** 2)) + .6 * np.exp(-(((X - 4100) / 700) ** 2 + ((Y + 1250) / 420) ** 2)) + .55 * np.exp(-(((X - 6200) / 900) ** 2 + ((Y - 700) / 700) ** 2)) + .5 * np.exp(-(((X - 2300) / 500) ** 2 + ((Y - 300) / 350) ** 2)) + .35 * np.clip(noise(700, 90) - .2, 0, 1) + .35 * np.exp(-dl / 160) * (noise(500, 95) > .1), 0, 1) * mask * (af < .02)
th = .23; U = (X - 2420) * np.cos(th) + (Y + 930) * np.sin(th); V = -(X - 2420) * np.sin(th) + (Y + 930) * np.cos(th)
wu = U + 26 * n2 + 30 * n1; wv = V + 24 * noise(520, 44) + 14 * noise(200, 45); lot_r = np.random.default_rng(77)
road = np.zeros(X.shape, np.float32)
tz = town > .30
road = np.maximum(road, tz * ((np.abs((wu + 38) % 76 - 38) < 3.6) | (np.abs((wv + 25) % 50 - 25) < 3.0)))
a = 60 * n1 + 25 * n2
sz = (sub > .28) & ~tz
road = np.maximum(road, .8 * sz * ((np.abs((X + 1.2 * a + 80) % 160 - 80) < 3.0) | (np.abs((Y + a + 55) % 110 - 55) < 2.8)))
def winding(pts, w):
    im = np.full((ny, nx), 255, np.uint8); p = (np.array([((x - X0) / R, (y - Y0) / R) for x, y in pts]) * 16).astype(np.int32)
    cv2.polylines(im, [p.reshape(-1, 1, 2)], False, 0, 1, cv2.LINE_8, 4); d = cv2.distanceTransform(im, cv2.DIST_L2, 5) * R
    return np.clip((w - d) / 2 + .5, 0, 1)
MAIN = [(330, 90), (620, 60), (900, -210), (1250, -330), (1700, -560), (2050, -800), (2420, -930), (2950, -1060), (3330, -1140), (3800, -1200), (4300, -1050), (5000, -900)]
from scipy.interpolate import splprep, splev
def spl(p, n=160): tck, _ = splprep(np.array(p, float).T, s=0, k=3); return list(zip(*splev(np.linspace(0, 1, n), tck)))
MAINS = spl(MAIN); road = np.maximum(road, winding(MAINS, 5.5) * (mask))
road = np.maximum(road, .9 * winding(spl([(900, -210), (1000, -700), (1150, -1100), (1400, -1500), (1350, -1800)]), 3.5) * mask); road = np.maximum(road, .9 * winding(spl([(2050, -800), (2100, -1300), (2350, -1650), (2800, -1700)]), 3.5) * mask)
road = np.maximum(road, .9 * winding(spl([(1250, -330), (1500, 200), (2300, 500), (3400, 900), (5000, 1100), (7000, 900)]), 4) * mask)
# land use: forest / grass / fields / laterite
forest = np.clip(.5 + .55 * noise(330, 60) + .4 * noise(90, 61) + 2.0 * gyx - .5 * town - .25 * sub, 0, 1) * mask * (af < .5)
lat = np.clip(noise(260, 70) * .55 + noise(60, 71) * .45 - .75, 0, 1) * 1.6 * (forest < .75); lat = np.clip(np.maximum(lat, (gyx > .55) * .8), 0, 1) * mask
c = lambda r, g, b: np.array([r, g, b], np.float32)
def srgb(a): return np.where(a <= .0031308, a * 12.92, 1.055 * np.power(np.clip(a, 0, None), 1 / 2.4) - .055)
gr = np.clip(.5 + .35 * noise(140, 80) + .3 * noise(22, 81), 0, 1)[..., None]
A = c(.085, .115, .030) * (1 - gr) + c(.165, .165, .055) * gr
fx = ((np.floor((X + 40 * n2) / 70) * 13 + np.floor((Y + 40 * n1) / 45) * 7) % 5) / 5; fld = ((noise(600, 85) > .35) & (forest < .5) & (sub < .5))[..., None]
A = np.where(fld, c(.12, .17, .035) * (.7 + .6 * fx[..., None]) + c(.05, .02, .0) * (fx[..., None] > .7), A)
f = np.clip(forest * 1.5 - .35, 0, 1)[..., None]; A = A * (1 - f) + (c(.028, .050, .014) * (.7 + .5 * gr)) * f
A = A * (1 - lat[..., None] * .85) + c(.27, .105, .045) * lat[..., None] * .85
u = np.clip(town * 1.5 - .3, 0, 1)[..., None]; A = A * (1 - u * .75) + c(.21, .165, .125) * u * .75
s2 = np.clip(sub * 1.3 - .25, 0, 1)[..., None]; A = A * (1 - .30 * s2) + c(.20, .14, .085) * .30 * s2
bw = np.exp(-dl / 9) * (noise(420, 88) > -.5) * mask; A = A * (1 - bw[..., None] * .8) + c(.42, .33, .21) * bw[..., None] * .8
rk = np.exp(-dl / 7) * (noise(420, 88) <= -.1) * mask; A = A * (1 - rk[..., None]) + c(.10, .075, .055) * rk[..., None]
r3 = np.clip(road, 0, 1)[..., None]; A = A * (1 - r3) + (c(.13, .125, .12) * (tz[..., None] | (winding(MAINS, 5.5)[..., None] > .3)) + c(.26, .125, .065) * (~tz[..., None] & (winding(MAINS, 5.5)[..., None] <= .3))) * r3
Image.fromarray((np.clip(srgb(A), 0, 1) * 255).astype('uint8')[::-1]).save(G + "land_albedo.png")
depth = np.clip(dw / 420, 0, 1) ** .6; depth = np.where(mask, 0, np.clip(depth + .10 * noise(200, 97) * (depth < .95), 0, 1)); foam = np.exp(-dw / 5.) * (noise(70, 98) > -.3) * (X < 9e9) * ~mask
Image.fromarray(np.dstack([(depth * 255), (foam * 255), depth * 0]).astype('uint8')[::-1]).save(G + "water_map.png")
# scatter
def sample(dens, n, seed):
    r = np.random.default_rng(seed); p = dens.ravel().astype(np.float64); p /= p.sum(); i = r.choice(p.size, n, p=p, replace=False)
    x = xs[i % nx] + r.uniform(-1.2, 1.2, n); y = ys[i // nx] + r.uniform(-1.2, 1.2, n); return x, y, h.ravel()[i], i
rb = cv2.GaussianBlur(road.astype(np.float32), (0, 0), 1.5) > .05
ok = mask & ~rb & (af < .02) & (dl > 14) & (gyx < .6)
view = np.clip(1.4 - np.abs(np.arctan2(Y + 1100, np.maximum(X - 300, 1))) / .75, .03, 1) * np.exp(-np.clip(X - 1500, 0, None) / 4200)   # spend instances where the camera looks
def grid_lots():
    """Irregular plots: jittered points kept clear of roads and of each other, turned to the local street."""
    out = []; r = np.random.default_rng(5); g0 = {}
    for _ in range(30000):
        x = r.normal(2420, 520); y = r.normal(-930, 400); ix, iy = int((x - X0) / R), int((y - Y0) / R)
        if not (0 <= ix < nx and 0 <= iy < ny) or town[iy, ix] < .34 + .25 * r.random() ** 3 or not ok[iy, ix]: continue
        c_ = (int(x // 18), int(y // 18))
        if any((x - q[0]) ** 2 + (y - q[1]) ** 2 < 16.5 ** 2 for i in (-1, 0, 1) for j in (-1, 0, 1) for q in g0.get((c_[0] + i, c_[1] + j), ())): continue
        g0.setdefault(c_, []).append((x, y)); gx = wu[iy, min(ix + 2, nx - 1)] - wu[iy, ix - 2]; gy = wu[min(iy + 2, ny - 1), ix] - wu[iy - 2, ix]
        out.append((x, y, h[iy, ix], np.arctan2(gy, gx) + (np.pi / 2) * r.integers(0, 2) + r.normal() * .05, town[iy, ix]))
    return np.array(out)
blocks = grid_lots()
hx, hy, hz, hi = sample(ok * sub * (town < .34) * (.15 + view) * ((sub > .2) | (forest < .4)), 9000, 31)
ang = np.where(rng.random(9000) < .5, 0, np.pi / 2) + .5 * n1.ravel()[hi]
bf = np.zeros(X.shape, bool)
for x, y in list(zip(hx, hy)) + [(b[0], b[1]) for b in blocks]:
    ix, iy = int((x - X0) / R), int((y - Y0) / R); bf[max(0, iy - 2):iy + 3, max(0, ix - 2):ix + 3] = True
tr = ok & ~bf
tx, ty, tz_, _ = sample(tr * (np.clip(forest * 1.6 - .3, 0, 1) + .10 + .25 * (sub > .2)) * (1 - .35 * (town > .34)) * view, 95000, 32)
px_, py_, pz_, _ = sample(tr * (np.exp(-dl / 220) + .5 * sub + .05) * (1 - .85 * (town > .34)) * view, 26000, 33)
wat = (~mask) & (dw > 25) & (dw < 700); bx, by, _, _ = sample(wat * view * (Y > -3600), 60, 34)
np.savez_compressed(G + "geo.npz", h=h[1::4, 1::4].astype(np.float32), hx=xs[1::4], hy=ys[1::4], house=np.c_[hx, hy, hz, ang], block=blocks, tree=np.c_[tx, ty, tz_], palm=np.c_[px_, py_, pz_], boat=np.c_[bx, by], main=np.array(MAINS))
# airfield paint map: R laterite/dirt, G tyre tracks/worn, 700 m square centred (110, 40) at .25 m/px
n = 2800; r = .25; ax = 110 - 350 + np.arange(n) * r; ay = 40 - 350 + np.arange(n) * r; AX, AY = np.meshgrid(ax, ay)
def nz(cell, seed): return noise(cell, seed, (n, n), r)
d = np.zeros((n, n))
from choreo import _T, _P
tt = np.linspace(-.5, 9, 60); py0 = np.array([np.interp(t, _T, _P[:, 0]) for t in tt]); py1 = np.array([np.interp(t, _T, _P[:, 1]) for t in tt])
py0 = np.concatenate([[-90, -60, -30], py0]); py1 = np.concatenate([[-150, -100, -50], py1])
D = np.full((n, n), 1e9)
for i in range(len(py0) - 1):
    a0, b0, a1, b1 = py0[i], py1[i], py0[i + 1], py1[i + 1]; L = (a1 - a0) ** 2 + (b1 - b0) ** 2
    if L < 1e-6: continue
    t = np.clip(((AX - a0) * (a1 - a0) + (AY - b0) * (b1 - b0)) / L, 0, 1); D = np.minimum(D, np.hypot(AX - a0 - t * (a1 - a0), AY - b0 - t * (b1 - b0)))
trk = np.exp(-((D - 1.05) / .28) ** 2) + .5 * np.exp(-((D - 3.4) / .35) ** 2) + .35 * np.exp(-((D - 6.2) / .5) ** 2)
wear = np.clip(trk * (.55 + .5 * nz(5, 3) + .35 * nz(1.2, 4)), 0, 1) + np.clip(.55 * nz(26, 5) + .35 * nz(6, 6) + .2 * nz(1.2, 7) - .62, 0, 1) * 1.1
tone = np.clip(.5 + .28 * nz(38, 8) + .2 * nz(9, 9) + .15 * nz(2, 10), 0, 1)
Image.fromarray((np.dstack([np.clip(wear, 0, 1), tone, np.clip(.5 + .3 * nz(3, 12), 0, 1)]) * 255).astype('uint8')[::-1]).save(G + "airfield_map.png")
if __name__ == "__main__":
    im = Image.open(G + "land_albedo.png"); w = np.asarray(im).copy(); w[(~mask)[::-1]] = (30, 90, 130); w[bf[::-1]] = (190, 90, 60); Image.fromarray(w).resize((1100, 1000), Image.LANCZOS).save(__import__('sys').argv[-1]); print(len(blocks), h[mask].max())
