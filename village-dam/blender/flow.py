"""Shallow-water simulation (height-field Saint-Venant on a staggered grid) of the dam reach.
Writes per-frame water surface, foam and advected texture coordinates."""
import sys, numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
from common import *
OUT = sys.argv[1]
DX = .2; X0, X1, Y0, Y1 = -15., 15., -36., 26.
xs = np.arange(X0, X1 + 1e-6, DX); ys = np.arange(Y0, Y1 + 1e-6, DX); NX, NY = len(xs), len(ys)
X, Y = np.meshgrid(xs, ys)                       # [iy, ix]
B0 = terrain(X, Y, 0.0); B1_ = terrain(X, Y, 1.0)
ZB = zbed(Y)
G = 9.81; SUB = 8; dt = 1 / FPS / SUB
JJ, II = np.meshgrid(np.arange(NY), np.arange(NX), indexing='ij')

def bottom(t):
    b = lerp(B0, B1_, float(ss(CHAN_T[0] - .3, CHAN_T[0] + .9, t))).copy()
    for s in STONES:
        c, rot, vis, settled = stone_state(s, t)
        if not vis: continue
        r = s[4]
        if c[2] > s[3][2] + .5 or c[2] + r[2] < -.3: continue
        q = 1 - ((X - c[0]) / r[0])**2 - ((Y - c[1]) / r[1])**2
        b = np.where(q > 0, np.maximum(b, c[2] - (.38 if s[0][0] == 'T' else 0) + r[2] * np.sqrt(np.maximum(q, 0)) * .96), b)
    if CLAY[0] < t < WASH + .1:
        k = ss(*CLAY, t); f = (np.abs(np.abs(X) - 2.1) < .75) & (np.abs(Y) < .8)
        b = np.where(f, np.maximum(b, 2.55 * k), b)
        if t > 19.9: b = np.where((np.abs(Y) < .55), np.maximum(b, 3.75), b)      # stones pack tight
        if t > 20.5: b = np.where((np.abs(Y) < .5), np.maximum(b, 4.95), b)
    m = masonry_top(t)
    if m > 0: b = np.where((Y > MAS_Y[0]) & (Y < MAS_Y[1]) & (X < 10), np.maximum(b, m), b)
    if t > CON_T0:
        for i in range(CON_N):
            p = con_prog(i, t)
            if p > 0: b = np.where((Y > con_toe(i)) & (Y < 1) & (X < 10), np.maximum(b, i + p), b)
    if t > 45.6:
        for (px, py, wx, wy) in ((-3.45, WHEEL[1], .5, .8), (-.55, WHEEL[1], .5, .8), (1.75, WHEEL[1], 1.6, 1.1)):
            b = np.where((np.abs(X - px) < wx) & (np.abs(Y - py) < wy), np.maximum(b, 1.5), b)
    st = np.zeros_like(b, bool)
    if m > 0: st |= (Y > MAS_Y[0]) & (Y < MAS_Y[1]) & (X < 10)
    if t > CON_T0:
        for i in range(CON_N):
            if con_prog(i, t) > 0: st |= (Y > con_toe(i)) & (Y < 1) & (X < 10)
    global STRUCT; STRUCT = st
    return b

STRUCT = None
def samp(a, j, i): return map_coordinates(a, [j, i], order=1, mode='nearest')

b = bottom(0); h = np.maximum(ZB + 1.05 - b, 0)
u = np.zeros((NY, NX + 1)); v = np.zeros((NY + 1, NX)); v[:] = -2.2
foam = np.zeros((NY, NX)); ua = np.zeros((2, NY, NX, 2))
PER = 0.8
NW = 90                                          # warm-up frames
PF = round(PRE * FPS)
eta_o = np.lib.format.open_memmap(OUT + '/eta.npy', 'w+', np.float32, (NF + PF, NY, NX))
foam_o = np.lib.format.open_memmap(OUT + '/foam.npy', 'w+', np.uint8, (NF + PF, NY, NX))
uv_o = np.lib.format.open_memmap(OUT + '/uv.npy', 'w+', np.float16, (NF + PF, NY, NX, 4))
for fr in range(-NW, NF):
    t = max(fr, 0) / FPS; bn = bottom(t)
    # displaced water when solids move: keep volume where wet
    # a solid pushing up through the water lifts the surface only by a limited swell
    h = np.where(bn > b + .01, np.minimum(h, np.maximum((b + h) + .22 - bn, 0)), h)
    h = np.where(bn < b - .01, np.where(h > .02, h + (b - bn) * .5, h), h)
    b = bn; L = level(t); h = np.where(STRUCT, 0, h)
    blocked = 18.5 < t < 21.3 or t > 23.6
    ynud = 1.5 if 20.2 < t < 23.6 else 3.0 if (blocked or 21.3 <= t <= 23.6) else 19.0
    for k in range(SUB):
        eta = b + h; wet = h > .004
        # accelerate
        eR, eL = eta[:, 1:], eta[:, :-1]; bR, bL = b[:, 1:], b[:, :-1]
        ok = ((h[:, 1:] > .004) | (h[:, :-1] > .004)) & (np.maximum(eR, eL) > np.maximum(bR, bL) + .004)
        u[:, 1:-1] = np.where(ok, u[:, 1:-1] - G * dt / DX * (np.maximum(eR, bL) - np.maximum(eL, bR)), 0)
        eR, eL = eta[1:], eta[:-1]; bR, bL = b[1:], b[:-1]
        ok = ((h[1:] > .004) | (h[:-1] > .004)) & (np.maximum(eR, eL) > np.maximum(bR, bL) + .004)
        v[1:-1] = np.where(ok, v[1:-1] - G * dt / DX * (np.maximum(eR, bL) - np.maximum(eL, bR)), 0)
        u[:, 0] = u[:, -1] = 0; v[0] = v[1]; v[-1] = v[-2]
        lim = 9.; np.clip(u, -lim, lim, u); np.clip(v, -lim, lim, v)
        # flux (upwind) with positivity limiter
        fu = np.zeros_like(u); fv = np.zeros_like(v)
        fu[:, 1:-1] = np.where(u[:, 1:-1] > 0, h[:, :-1], h[:, 1:]) * u[:, 1:-1]
        fv[1:-1] = np.where(v[1:-1] > 0, h[:-1], h[1:]) * v[1:-1]
        fv[0] = v[0] * h[0]; fv[-1] = v[-1] * h[-1]
        out = (np.maximum(fu[:, 1:], 0) + np.maximum(-fu[:, :-1], 0) + np.maximum(fv[1:], 0) + np.maximum(-fv[:-1], 0)) * dt / DX
        sc = np.minimum(1, h / np.maximum(out, 1e-9))
        fu[:, 1:-1] *= np.where(fu[:, 1:-1] > 0, sc[:, :-1], sc[:, 1:])
        fv[1:-1] *= np.where(fv[1:-1] > 0, sc[:-1], sc[1:])
        h = np.maximum(h - dt / DX * (fu[:, 1:] - fu[:, :-1] + fv[1:] - fv[:-1]), 0)
        if k % 4 == 0:      # advect velocity + friction
            D = 4 * dt / DX
            uc = .5 * (u[:, 1:] + u[:, :-1]); vc = .5 * (v[1:] + v[:-1])
            u2 = samp(uc, JJ - vc * D, II - uc * D); v2 = samp(vc, JJ - vc * D, II - uc * D)
            du, dv = u2 - uc, v2 - vc
            u[:, 1:-1] += .5 * (du[:, 1:] + du[:, :-1]); v[1:-1] += .5 * (dv[1:] + dv[:-1])
            sp = np.hypot(uc, vc); fr_ = 1 / (1 + 4 * dt * (.02 * sp / np.maximum(h, .08) + .02))
            u[:, 1:-1] *= .5 * (fr_[:, 1:] + fr_[:, :-1]); v[1:-1] *= .5 * (fr_[1:] + fr_[:-1])
        # forcing
        ram = ss(ynud, ynud + 2, Y); target = np.maximum(L, ZB + (1.1 if t < 18 else 0)) if t < 23.4 else L
        h = np.where(h + b > b, h + np.maximum(-h, (np.maximum(target - b, 0) - h) * ram * np.minimum(1, 10 * dt)), h)
        if 20.2 < t < 23.6: pass
        elif ynud > 10: v[-20:] = np.where(True, v[-20:] + (-2.2 - v[-20:]) * .05, 0)
        else:
            q = 1 - .9 * dt * 4; v[int((3 - Y0) / DX):] *= q; u[int((3 - Y0) / DX):] *= q
        if t < 18 or 20.8 < t < 23.4: h[:3] = np.maximum(ZB[:3] + .98 - b[:3], 0)
        for a, z_ in ((18.55, 20.8), (23.15, SPILL_ON)):
            if a < t < z_:
                front = -1.3 - 26 * (t - a)
                kk = 3.2 * ss(front - 5, front, Y) * (Y < -.9); h *= 1 - kk * dt
                if t > a + 2.2: h = np.where((Y < -.9) & (h < .12), h * (1 - 4 * dt), h)
        if t > SPILL_ON:    # spillway + turbine discharge refill the lower river
            ta = t - SPILL_ON; front = -13 - 14 * ta
            tgt = np.maximum(ZB + .95 * ss(0, 2.2, ta) - b, 0)
            g_ = np.exp(-((X - 4.6)**2 + (Y + 16.3)**2) / 1.6)
            h += g_ * dt * 1.3; r_ = ss(front - 3, front + 3, Y) * (Y < -6.0) * ss(0, 1, ta)
            h += (tgt - h) * r_ * dt * 1.1 * (1 - np.minimum(1, g_ * 2))
            h[:3] = np.minimum(h[:3], np.maximum(ZB[:3] + .95 - b[:3], 0))
            gy = np.exp(-((X - 4.6)**2 + (Y + 16.3)**2) / 3)
            v[1:-1] += (-3.2 - v[1:-1]) * (gy[1:] * dt * 3); u[:, 1:-1] += (-1.8 - u[:, 1:-1]) * (gy[:, 1:] * dt * 3)
            v[1:-1] += (-1.6 - v[1:-1]) * dt * .5 * (Y[1:] < -14)
            if t > JET_HIT:
                g2 = np.exp(-((X + 2)**2 + (Y + 12.6)**2) / .8); h += g2 * dt * .5
                v[1:-1] += (-3 - v[1:-1]) * (g2[1:] * dt * 4)
    uc = .5 * (u[:, 1:] + u[:, :-1]); vc = .5 * (v[1:] + v[:-1]); wet = h > .02
    uc = np.where(wet, uc, 0); vc = np.where(wet, vc, 0); sp = np.hypot(uc, vc)
    D = 1 / FPS / DX; j2, i2 = JJ - vc * D, II - uc * D
    eta = b + h
    gy_, gx_ = np.gradient(np.where(wet, eta, gaussian_filter(b, 1)), DX); steep = np.hypot(gx_, gy_)
    div = np.gradient(uc, DX, axis=1) + np.gradient(vc, DX, axis=0)
    vort = np.abs(np.gradient(vc, DX, axis=1) - np.gradient(uc, DX, axis=0))
    fro = sp / np.sqrt(G * np.maximum(h, .05))
    src = np.clip((sp - 1.8) * .5, 0, 2) * (np.clip(steep - .22, 0, 1) * 5 + np.clip(-div - 1.2, 0, 4) * .5 + np.clip(vort - 2.2, 0, 4) * .35 + np.clip(fro - 1.1, 0, 1) * 1.0)
    if t > SPILL_ON + 1: src = src + .55 * np.exp(-((X - 5.0)**2 + (Y + 16.0)**2) / 1.1)
    foam = samp(foam, j2, i2); foam = np.clip(foam + src * wet / FPS * 2.4 - foam * 1.1 / FPS, 0, 1.1) * (h > .006)
    foam = .9 * foam + .1 * gaussian_filter(foam, .7)
    for p in range(2):
        for c in range(2): ua[p, :, :, c] = samp(ua[p, :, :, c], j2, i2)
        ua[p, :, :, 0] -= uc / FPS; ua[p, :, :, 1] -= vc / FPS
        if (fr + NW + p * int(PER * FPS / 2)) % int(PER * FPS) == 0: ua[p] = 0
    if fr >= -PF:
        # wet/dry: dry cells sink below the ground; extend wet level by a cell so shoreline intersects cleanly
        BT = np.minimum(lerp(B0, B1_, float(ss(CHAN_T[0] - .3, CHAN_T[0] + .9, t))), b)
        w = (h > .03).astype(float); wg = gaussian_filter(w, .8); e = gaussian_filter(np.where(h > .03, eta, 0), .8) / np.maximum(wg, 1e-3)
        z = np.where(w > 0, eta, np.where((wg > .12) & (b < BT + .25), np.minimum(e, b + .02), BT - .7))
        eta_o[fr + PF] = z; foam_o[fr + PF] = np.clip(foam, 0, 1) * 255; uv_o[fr + PF] = np.concatenate([ua[0], ua[1]], -1)
        if fr >= 0 and fr % 300 == 0: print(fr, 'L', round(L, 2), 'maxsp', round(sp.max(), 2), 'dn depth', round(float(h[int(24 / DX), int(15 / DX)]), 2), 'up', round(float(eta[int(44 / DX), int(15 / DX)]), 2), flush=True)
