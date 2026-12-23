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


def tone(x):
    """Filmic curve (Hable-type shoulder, soft toe), per channel with partial luminance preservation."""
    f = lambda v: (v * (2.51 * v + .03)) / (v * (2.43 * v + .59) + .14)
    L = (x * (.2126, .7152, .0722)).sum(2, keepdims=True); a = f(np.maximum(x, 0)); b = x / np.maximum(L, 1e-5) * f(L); return np.clip(.75 * a + .25 * np.clip(b, 0, 1.4), 0, 1)


def grade(c, z, preset='street', seed=0):
    P = PRE[preset]; h = c.shape[0]; c = np.nan_to_num(c); c = np.minimum(c, 30)
    t = np.clip((np.minimum(z, P['d1']) - P['d0']) / (P['d1'] - P['d0']), 0, 1) ** .62 * P['hmax']; t = np.where(z > 700, .18 * (P['hmax'] > 0), t)[..., None]; c = c * (1 - t) + np.array(P['haze'], 'f4') * t
    if P['hmax'] and P.get('sky', 1):                                       # sky: pale gold at the horizon to soft blue overhead
        v = np.linspace(0, 1, h)[:, None, None] / .5; v = np.clip(v, 0, 1) ** .8; k = np.array((.74, .98, 1.30), 'f4') * (1 - v) + np.array((1.42, 1.20, .92), 'f4') * v; c = np.where((z > 700)[..., None], c * k * 1.12, c)
    hi = np.maximum(c - 1.1, 0); s = h / 1920; b = sum(G(hi, (r * s, r * s, 0)) for r in (6, 22, 70)) / 3; c = c + b * np.array((.42, .30, .20), 'f4'); c = tone(c * P['exp'] * .62) ** (1 / 2.2)
    L = (c * (.3, .59, .11)).sum(2, keepdims=True); c = L + (c - L) * P['sat']; w = P['warm']; m = L ** 1.2; c = c + m * np.array((w, w * .35, -w * .7)) + (1 - m) * .5 * np.array((-w * .5, 0, w * .55)); c = c * .965 + .018
    y, x = np.mgrid[-1:1:c.shape[0] * 1j, -1:1:c.shape[1] * 1j]; c *= (1 - .20 * np.clip((x * x * .55 + y * y * .8), 0, 1.4) ** 1.6)[..., None]
    n = G(np.random.default_rng(seed).normal(0, 1, c.shape[:2]), .6 * max(s, .6)); c += (n * .016 * (1 - .6 * L[..., 0]))[..., None]; return (np.clip(c, 0, 1) * 255 + .5).astype('u1')


if __name__ == '__main__': c, z = load(sys.argv[1]); Image.fromarray(grade(c, z, *(sys.argv[3:4]))).save(sys.argv[2])
