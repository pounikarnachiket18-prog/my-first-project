"""EXR -> display: depth haze, warm/cool split, gentle halation, vignette, fine grain. python3 grade.py in.exr out.png [preset]"""
import sys, numpy as np
from scipy.ndimage import gaussian_filter as G
from PIL import Image
PRE = dict(msk=dict(haze=(.60, .57, .52), d0=24, d1=200, hmax=.3, exp=1.5, sat=.85, warm=.02, sky=0), dusk=dict(haze=(.10, .14, .24), d0=18, d1=200, hmax=.30, exp=2.5, sat=.95, warm=.01, sky=0), flat=dict(haze=(.50, .53, .56), d0=15, d1=220, hmax=.55, exp=1.25, sat=.8, warm=.0, sky=0), glow=dict(haze=(.5, .4, .3), d0=1e4, d1=2e4, hmax=0, exp=1.3, sat=.9, warm=-.02), street=dict(haze=(.74, .66, .54), d0=26, d1=230, hmax=.46, exp=1.12, sat=1.0, warm=.05), room=dict(haze=(.5, .4, .3), d0=1e4, d1=2e4, hmax=0, exp=2.1, sat=.95, warm=.04), day=dict(haze=(.5, .4, .3), d0=1e4, d1=2e4, hmax=0, exp=1.5, sat=.85, warm=.015), lamp=dict(haze=(.5, .4, .3), d0=1e4, d1=2e4, hmax=0, exp=2.0, sat=.95, warm=.04))


def load(p):
    import OpenEXR
    C = {k: v for q in OpenEXR.File(p).parts for k, v in q.channels.items()}; c = next(v.pixels for k, v in C.items() if k.endswith('Combined')); z = next((v.pixels for k, v in C.items() if 'Depth' in k or k.endswith('Z') or k == 'V'), None)
    if z is None: raise SystemExit('no depth in ' + str(list(C)))
    return c[..., :3].astype('f4'), (z[..., 0] if z.ndim == 3 else z).astype('f4')


def smear(c, z, cam, c0, c1, n=13):
    """Camera motion blur from depth: every pixel is averaged along its path between shutter open and close."""
    from scipy.ndimage import map_coordinates as mc
    h, w = z.shape; y, x = np.mgrid[0:h, 0:w].astype('f4'); (M, l), s = cam, 36 / h; Z = np.minimum(z, 900.); d = np.stack([(x - w / 2 + .5) * s / l, -(y - h / 2 + .5) * s / l, -np.ones_like(x)], -1) * Z[..., None]; M = np.array(M, 'f8'); P = d @ M[:3, :3].T + M[:3, 3]; q = []
    for A, f in (c0, c1): A = np.array(A, 'f8'); v = (P - A[:3, 3]) @ A[:3, :3]; k = np.maximum(-v[..., 2], .05); q.append((v[..., 0] / k * f / s, -v[..., 1] / k * f / s))
    vx, vy = q[1][0] - q[0][0], q[1][1] - q[0][1]; m = np.hypot(vx, vy); g = np.minimum(1, .30 * w / np.maximum(m, 1e-3)); vx, vy = G(vx * g, 1.5), G(vy * g, 1.5)
    if m.max() < .7: return c
    return sum(np.stack([mc(c[..., j], (y + vy * r, x + vx * r), order=1, mode='nearest') for j in range(3)], -1) for r in np.linspace(-.5, .5, n)) / n


def noir(P):
    """Mystery look on top of a preset: colder, darker air, less colour, deep edges."""
    P = dict(P); P['haze'] = tuple(.35 * a + .65 * b for a, b in zip(P['haze'], (.20, .27, .33))); P['d0'] *= .5; P['hmax'] = min(.72, P['hmax'] * 1.45); P['exp'] *= .78; P['sat'] *= .80; P['noir'] = 1; return P


def tone(x):
    """Filmic curve (Hable-type shoulder, soft toe), per channel with partial luminance preservation."""
    f = lambda v: (v * (2.51 * v + .03)) / (v * (2.43 * v + .59) + .14)
    L = (x * (.2126, .7152, .0722)).sum(2, keepdims=True); a = f(np.maximum(x, 0)); b = x / np.maximum(L, 1e-5) * f(L); return np.clip(.75 * a + .25 * np.clip(b, 0, 1.4), 0, 1)


def grade(c, z, preset='street', seed=0, mystery=True):
    P = noir(PRE[preset]) if mystery else PRE[preset]; h = c.shape[0]; c = np.nan_to_num(c); c = np.minimum(c, 30)
    t = np.clip((np.minimum(z, P['d1']) - P['d0']) / (P['d1'] - P['d0']), 0, 1) ** .62 * P['hmax']; t = np.where(z > 700, .18 * (P['hmax'] > 0), t)[..., None]; c = c * (1 - t) + np.array(P['haze'], 'f4') * t
    if P['hmax'] and P.get('sky', 1):                                       # sky: pale gold at the horizon to soft blue overhead
        v = np.linspace(0, 1, h)[:, None, None] / .5; v = np.clip(v, 0, 1) ** .8; k = (np.array((.26, .36, .46), 'f4') * (1 - v) + np.array((.92, .86, .74), 'f4') * v) if mystery else np.array((.74, .98, 1.30), 'f4') * (1 - v) + np.array((1.42, 1.20, .92), 'f4') * v; c = np.where((z > 700)[..., None], c * k * 1.12, c)
    hi = np.maximum(c - 1.1, 0); s = h / 1920; b = sum(G(hi, (r * s, r * s, 0)) for r in (6, 22, 70)) / 3; c = c + b * np.array((.42, .30, .20), 'f4'); c = tone(c * P['exp'] * .62) ** (1 / 2.2)
    L = (c * (.3, .59, .11)).sum(2, keepdims=True); c = L + (c - L) * P['sat']; w = P['warm']; m = L ** 1.2; c = c + m * np.array((w, w * .35, -w * .7)) + (1 - m) * .5 * np.array((-w * .5, 0, w * .55)); c = c * .965 + .018
    if mystery:                                                              # S-curve, teal shadows, amber lights
        c = np.clip(c, 0, 1); c = c * .45 + .55 * c * c * (3 - 2 * c); L = (c * (.3, .59, .11)).sum(2, keepdims=True); c = c + (1 - L) ** 3 * np.array((-.012, .010, .020)) + L ** 1.5 * np.array((.035, .010, -.040))
    y, x = np.mgrid[-1:1:c.shape[0] * 1j, -1:1:c.shape[1] * 1j]; c *= (1 - (.46 if mystery else .20) * np.clip((x * x * .55 + y * y * .8), 0, 1.4) ** 1.6)[..., None]
    n = G(np.random.default_rng(seed).normal(0, 1, c.shape[:2]), .6 * max(s, .6)); c += (n * .016 * (1 - .6 * L[..., 0]))[..., None]; return (np.clip(c, 0, 1) * 255 + .5).astype('u1')


if __name__ == '__main__': c, z = load(sys.argv[1]); Image.fromarray(grade(c, z, *(sys.argv[3:4]))).save(sys.argv[2])
