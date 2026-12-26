"""Volcano terrain: lava-and-ash cone cut by rain. Droplet erosion, then lava that runs down the steepest way. Writes height + lava maps."""
import sys, numpy as np, time
from numba import njit, prange
from scipy.ndimage import gaussian_filter as G
out = sys.argv[1]; n = 1400; L = 13000.; cell = L / n; g = np.random.default_rng(3); H, RC = 2700., 270.
def noise(sc, oc, seed, ridged=False):
    s = np.zeros((n, n)); a = 1.; t = 0
    for o in range(oc):
        r = np.random.default_rng(seed + o); m = max(int(L / sc * 2 ** o) + 4, 4)
        from scipy.ndimage import zoom, map_coordinates
        q = r.random((m, m)); c = np.linspace(1, 1 + L / sc * 2 ** o, n); c = np.minimum(c, m - 2); v = map_coordinates(q, np.meshgrid(c, c, indexing='ij'), order=3, mode='reflect'); v = np.clip(v, 0, 1); v = 1 - abs(2 * v - 1) if ridged else v; s += a * v; t += a; a *= .5
    return s / t
@njit(fastmath=True)
def erode(h, drops, seed, cell, r0):
    """Particle erosion; h in cells so slopes are true."""
    np.random.seed(seed); n = h.shape[0]
    for q in range(drops):
        x = np.random.random() * (n - 3) + 1; y = np.random.random() * (n - 3) + 1; dx = dy = 0.; v = 1.; wat = 1.; s = 0.
        for k in range(90):
            i = int(x); j = int(y); u = x - i; w = y - j; a = h[i, j]; b = h[i + 1, j]; c = h[i, j + 1]; d = h[i + 1, j + 1]; gx = (b - a) * (1 - w) + (d - c) * w; gy = (c - a) * (1 - u) + (d - b) * u; z = a * (1 - u) * (1 - w) + b * u * (1 - w) + c * (1 - u) * w + d * u * w
            dx = dx * .12 - gx * .88; dy = dy * .12 - gy * .88; l = np.sqrt(dx * dx + dy * dy)
            if l < 1e-6: break
            dx /= l; dy /= l; X = x + dx; Y = y + dy
            if X < 1 or Y < 1 or X > n - 3 or Y > n - 3: break
            I = int(X); J = int(Y); U = X - I; W = Y - J; Z = h[I, J] * (1 - U) * (1 - W) + h[I + 1, J] * U * (1 - W) + h[I, J + 1] * (1 - U) * W + h[I + 1, J + 1] * U * W; dz = Z - z; cap = max(-dz, .01) * v * wat * 5.
            if s > cap or dz > 0:
                m = min(dz, s) if dz > 0 else (s - cap) * .25; s -= m; h[i, j] += m * (1 - u) * (1 - w); h[i + 1, j] += m * u * (1 - w); h[i, j + 1] += m * (1 - u) * w; h[i + 1, j + 1] += m * u * w
            else:
                m = min((cap - s) * .28, -dz); s += m
                for p in range(-1, 3):
                    for e in range(-1, 3):
                        ii = i + p; jj = j + e; f = max(0., 1.9 - np.sqrt((ii - x) ** 2 + (jj - y) ** 2)) / 5.6
                        if 0 <= ii < n and 0 <= jj < n: h[ii, jj] -= m * f
            v = min(np.sqrt(max(v * v - dz * 2., .05)), 5.); wat *= .982; x = X; y = Y
@njit(fastmath=True)
def lava(h, heat, R, cx, cell, seed, vents, walkers):
    """Each vent spills many parcels which cool, spread and pile up, so streams braid and stall by themselves."""
    np.random.seed(seed); n = h.shape[0]; z = h.copy()
    for q in range(len(vents)):
        A, wd, life = vents[q]
        for m in range(walkers):
            a = A + np.random.normal() * wd; x = cx + np.cos(a) * R / cell; y = cx + np.sin(a) * R / cell; vx = np.cos(a); vy = np.sin(a); T = 1.; lf = life * (.15 + .85 * np.random.random())
            for k in range(1400):
                i = int(x); j = int(y)
                if i < 3 or j < 3 or i > n - 4 or j > n - 4: break
                gx = (z[i + 2, j] - z[i - 2, j]) * .25; gy = (z[i, j + 2] - z[i, j - 2]) * .25; vx = .72 * vx - gx * 1.2 + np.random.normal() * .10; vy = .72 * vy - gy * 1.2 + np.random.normal() * .10; l = np.sqrt(vx * vx + vy * vy) + 1e-6; x += vx / l * .7; y += vy / l * .7; T = 1 - k * .7 * cell / lf
                if T <= 0: break
                heat[i, j] += T; z[i, j] += .0012
t0 = time.time(); c = np.linspace(-L / 2, L / 2, n); X, Y = np.meshgrid(c, c, indexing='ij'); r = np.hypot(X, Y) + 1e-6; a = np.arctan2(Y, X); wob = noise(2600, 4, 11) - .5; q = r * (1 + .42 * wob * np.clip((r - 300) / 2500, 0, 1)); h = H * np.exp(-np.maximum(q - RC, 0) / 2350)
S_ = np.clip((r - RC) / 900, 0, 1); h += 420 * (noise(1500, 7, 21, True) - .55) * S_ * np.clip(h / 1500, .25, 1) + 60 * (noise(260, 5, 41, True) - .5) * np.clip((r - RC * .8) / 300, 0, 1)
h /= cell; [erode(h, 330000, k, cell, 0) or None for k in range(3)]; h *= cell; h = np.maximum(h, G(h, 5) - 45); h = np.minimum(h, G(h, 3) + 40); print('eroded', round(time.time() - t0, 1))
rim = noise(330, 4, 61) - .5; Rr = RC * (1 + .30 * rim); cr = np.clip((Rr * 1.02 - r) / (Rr * .5), 0, 1); cr = cr * cr * (3 - 2 * cr); h += 150 * rim * np.exp(-((r - RC) / 190) ** 2) - 260 * cr; h -= 95 * np.exp(-((a - (-.62)) / .22) ** 2) * np.exp(-((r - RC) / 200) ** 2)
heat = np.zeros((n, n)); V = np.array([(-.62, .10, 5200.), (-.25, .05, 3000.), (-1.15, .06, 3600.), (.35, .04, 1700.), (-1.75, .05, 2300.), (1.3, .06, 2600.), (2.5, .07, 3000.), (-2.6, .05, 1900.)]); lava(h / cell, heat, RC * 1.0, n / 2, cell, 4, V, 2600); hs = G(heat, .8); lv = 1 - np.exp(-hs / 26.); cool = G(heat, 5.)
lv *= .55 + .75 * noise(70, 4, 81); spat = np.exp(-np.maximum(r - RC, 0) / 330) * (noise(38, 3, 91) > .60) * .75 * (r > RC * .8); lv = np.maximum(np.maximum(lv, spat), np.clip(cr * 1.25, 0, 1) * (.55 + .6 * noise(90, 4, 71)))
np.savez(out, h=h.astype(np.float32), lava=lv.astype(np.float32), warm=(1 - np.exp(-cool / 7)).astype(np.float32), L=L); print('done', round(time.time() - t0, 1), h.min(), h.max(), (lv > .3).mean())
from PIL import Image; gx, gy = np.gradient(h, cell); s = np.clip(.5 - .45 * gx + .3 * gy, 0, 1); im = np.stack([np.clip(s * .7 + lv, 0, 1), np.clip(s * .7 + .5 * lv ** 2, 0, 1), s * .7], -1); k = n // 2 - 420; Image.fromarray((im[k:k + 840, k:k + 840] * 255).astype(np.uint8)).save(out.replace('.npz', '.png'))
