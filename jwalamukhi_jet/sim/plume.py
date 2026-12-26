"""Ash column as a real fluid: hot gas and ash forced out of the crater, buoyant, sheared by wind.
usage: plume.py outdir nx nz cell steps dt save_from save_every     (metres, seconds)
Staggered grid, MacCormack ash and heat, cosine/sine transform pressure solve with open sides and top."""
import sys, os, numpy as np, time
from numba import njit, prange
from scipy.fft import dstn, idstn, dct, idct
@njit(fastmath=True, inline='always')
def tri(f, x, y, z):
    a, b, c = f.shape; x = min(max(x, 0.), a - 1.001); y = min(max(y, 0.), b - 1.001); z = min(max(z, 0.), c - 1.001); i = int(x); j = int(y); k = int(z); u = x - i; v = y - j; w = z - k
    return ((f[i, j, k] * (1 - w) + f[i, j, k + 1] * w) * (1 - v) + (f[i, j + 1, k] * (1 - w) + f[i, j + 1, k + 1] * w) * v) * (1 - u) + ((f[i + 1, j, k] * (1 - w) + f[i + 1, j, k + 1] * w) * (1 - v) + (f[i + 1, j + 1, k] * (1 - w) + f[i + 1, j + 1, k + 1] * w) * v) * u
@njit(fastmath=True, parallel=True)
def advect(f, u, v, w, ox, oy, oz, h):
    """f sampled at (i+ox, j+oy, k+oz); velocity faces at integer planes. h = dt / cell"""
    r = np.empty_like(f)
    for i in prange(f.shape[0]):
        for j in range(f.shape[1]):
            for k in range(f.shape[2]):
                x = i + ox; y = j + oy; z = k + oz
                a = tri(u, x, y - .5, z - .5); b = tri(v, x - .5, y, z - .5); c = tri(w, x - .5, y - .5, z); X = x - .5 * h * a; Y = y - .5 * h * b; Z = z - .5 * h * c
                a = tri(u, X, Y - .5, Z - .5); b = tri(v, X - .5, Y, Z - .5); c = tri(w, X - .5, Y - .5, Z); r[i, j, k] = tri(f, x - h * a - ox, y - h * b - oy, z - h * c - oz)
    return r
@njit(fastmath=True, parallel=True)
def sharpen(f, f1, f2, u, v, w, h):
    r = np.empty_like(f); A, B, C = f.shape
    for i in prange(A):
        for j in range(B):
            for k in range(C):
                x = i + .5 - h * .5 * (u[i, j, k] + u[i + 1, j, k]); y = j + .5 - h * .5 * (v[i, j, k] + v[i, j + 1, k]); z = k + .5 - h * .5 * (w[i, j, k] + w[i, j, k + 1]); a = min(max(int(x - .5), 0), A - 2); b = min(max(int(y - .5), 0), B - 2); c = min(max(int(z - .5), 0), C - 2); lo = 1e9; hi = -1e9
                for p in range(2):
                    for q in range(2):
                        for s in range(2): e = f[a + p, b + q, c + s]; lo = min(lo, e); hi = max(hi, e)
                r[i, j, k] = min(max(f1[i, j, k] + .5 * (f[i, j, k] - f2[i, j, k]), lo), hi)
    return r
def mac(f, u, v, w, h): f1 = advect(f, u, v, w, .5, .5, .5, h); return sharpen(f, f1, advect(f1, u, v, w, .5, .5, .5, -h), u, v, w, h)
@njit(fastmath=True, parallel=True)
def forces(u, v, w, d, T, dt, eps, buoy, wx, wy):
    """Buoyancy, wind drag and vorticity confinement (keeps the billows rolling)."""
    A, B, C = d.shape; ox = np.zeros_like(d); oy = np.zeros_like(d); oz = np.zeros_like(d); m = np.zeros_like(d); fx = np.zeros_like(d); fy = np.zeros_like(d); fz = np.zeros_like(d)
    for i in prange(1, A - 1):
        for j in range(1, B - 1):
            for k in range(1, C - 1):
                cu = lambda a, b, c: .5 * (u[a, b, c] + u[a + 1, b, c]); cv = lambda a, b, c: .5 * (v[a, b, c] + v[a, b + 1, c]); cw = lambda a, b, c: .5 * (w[a, b, c] + w[a, b, c + 1])
                a = .5 * (cw(i, j + 1, k) - cw(i, j - 1, k) - cv(i, j, k + 1) + cv(i, j, k - 1)); b = .5 * (cu(i, j, k + 1) - cu(i, j, k - 1) - cw(i + 1, j, k) + cw(i - 1, j, k)); c = .5 * (cv(i + 1, j, k) - cv(i - 1, j, k) - cu(i, j + 1, k) + cu(i, j - 1, k)); ox[i, j, k] = a; oy[i, j, k] = b; oz[i, j, k] = c; m[i, j, k] = np.sqrt(a * a + b * b + c * c)
    for i in prange(1, A - 1):
        for j in range(1, B - 1):
            for k in range(1, C - 1):
                gx = m[i + 1, j, k] - m[i - 1, j, k]; gy = m[i, j + 1, k] - m[i, j - 1, k]; gz = m[i, j, k + 1] - m[i, j, k - 1]; l = np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-3; gx /= l; gy /= l; gz /= l; e = eps * min(d[i, j, k] * 4, 1.)
                fx[i, j, k] = e * (gy * oz[i, j, k] - gz * oy[i, j, k]); fy[i, j, k] = e * (gz * ox[i, j, k] - gx * oz[i, j, k]); fz[i, j, k] = e * (gx * oy[i, j, k] - gy * ox[i, j, k]) + buoy * T[i, j, k]
    for i in prange(1, A):
        for j in range(1, B):
            for k in range(1, C):
                u[i, j, k] += dt * (.5 * (fx[i, j, k] + fx[i - 1, j, k]) + .02 * (wx[k] - u[i, j, k])); v[i, j, k] += dt * (.5 * (fy[i, j, k] + fy[i, j - 1, k]) + .02 * (wy[k] - v[i, j, k])); w[i, j, k] += dt * .5 * (fz[i, j, k] + fz[i, j, k - 1])
def project(u, v, w, lam):
    D = np.diff(u, axis=0) + np.diff(v, axis=1) + np.diff(w, axis=2); p = dct(dstn(D, 2, axes=(0, 1), workers=4), 4, axis=2, workers=4) / lam; p = idstn(idct(p, 4, axis=2, workers=4), 2, axes=(0, 1), workers=4)
    u[1:-1] -= np.diff(p, axis=0); v[:, 1:-1] -= np.diff(p, axis=1); w[:, :, 1:-1] -= np.diff(p, axis=2); u[0] -= 2 * p[0]; u[-1] += 2 * p[-1]; v[:, 0] -= 2 * p[:, 0]; v[:, -1] += 2 * p[:, -1]; w[:, :, -1] += 2 * p[:, :, -1]; w[:, :, 0] = 0
if __name__ == "__main__":
    out, nx, nz, cell, steps, dt, s0, se = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8]); ny = nx; os.makedirs(out, exist_ok=True); f4 = np.float32; g = np.random.default_rng(5)
    u = np.zeros((nx + 1, ny, nz), f4); v = np.zeros((nx, ny + 1, nz), f4); w = np.zeros((nx, ny, nz + 1), f4); d = np.zeros((nx, ny, nz), f4); T = d.copy(); q = lambda n: 2 * np.cos(np.pi * (np.arange(n) + 1) / n) - 2; qz = 2 * np.cos(np.pi * (2 * np.arange(nz) + 1) / (2 * nz)) - 2; lam = (q(nx)[:, None, None] + q(ny)[None, :, None] + qz[None, None, :]).astype(f4)
    sx, sy = .36 * nx, .44 * ny; X, Y = np.meshgrid(np.arange(nx) + .5 - sx, np.arange(ny) + .5 - sy, indexing='ij'); z = (np.arange(nz) + .5) * cell; wx = (4 + 34 * (z / (nz * cell)) ** 1.4).astype(f4); wy = wx * .25; u += wx; v += wy; R = 290. / cell; ph = g.random((14, 3)) * 6.283; kx = g.normal(0, 1.1, (14, 2)); om = g.uniform(.5, 1.7, 14); t0 = time.time()
    for n in range(steps):
        t = n * dt; r = np.hypot(X, Y); a = np.arctan2(Y, X); N = sum(np.sin(X * k[0] * 2.6 / R + Y * k[1] * 2.6 / R + p[0] + o * t) for k, p, o in zip(kx, ph, om)) / 3.2; pulse = 1 + .35 * np.sin(t * .55 + .8 * np.sin(t * .21)) + .25 * N; e = np.clip((R * (1 + .14 * N) - r) * .9 + .5, 0, 1).astype(f4)
        for k in range(4): d[:, :, k] = np.maximum(d[:, :, k], e * (.85 + .3 * N)); T[:, :, k] = np.maximum(T[:, :, k], e * (.8 + .35 * N)); w[:, :, k] += (e * (115 * pulse) - w[:, :, k] * e); u[:-1, :, k] += e * 22 * np.sin(N * 5 + a) * .5; v[:, :-1, k] += e * 22 * np.cos(N * 5 + 2 * a) * .5
        np.clip(d, 0, 1.4, out=d); forces(u, v, w, d, T, dt,   .6, 21., wx, wy); project(u, v, w, lam); h = dt / cell; d = mac(d, u, v, w, h); T = mac(T, u, v, w, h) * f4(1 - .030 * dt); d *= f4(1 - .0015 * dt); u, v, w = advect(u, u, v, w, 0, .5, .5, h), advect(v, u, v, w, .5, 0, .5, h), advect(w, u, v, w, .5, .5, 0, h)
        if n >= s0 and (n - s0) % se == 0: np.savez(f"{out}/p{(n - s0) // se:04d}.npz", d=d.astype(np.float16), T=T.astype(np.float16), w=(.5 * (w[:, :, 1:] + w[:, :, :-1]))[::2, ::2, ::2].astype(np.float16), cell=cell, org=np.array([-sx * cell, -sy * cell]), t=t)
        if n % 20 == 0: print(n, round(time.time() - t0, 1), 'wmax', round(float(w.max())), 'top', int((d.max((0, 1)) > .1).sum() * cell), flush=True)
