"""Playback speed of the finished film: the opening shot runs slower so the title can be read, the rest is even; speed changes are eased, also across the loop."""
import os, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D + '/blender', D + '/../village-dam/blender']; import mlshots as S
FILM = sum(round(v[0] * S.OF) for v in S.SH.values()) / S.OF; OPEN = S.SH['A'][0]
def maps(T=50., v0=1.25):
    """returns to_film(t), to_out(film seconds)"""
    if T >= FILM - 1e-6: return (lambda t: np.asarray(t, float) * FILM / T), (lambda f: np.asarray(f, float) * T / FILM)
    n = int(FILM * 200); f = (np.arange(n) + .5) / n * FILM; v = (FILM - OPEN) / (T - OPEN / v0); sl = np.where(f < OPEN, 1 / v0, 1 / v); g = np.exp(-.5 * (np.arange(-240, 241) / 60.) ** 2); sl = np.convolve(np.r_[sl[-240:], sl, sl[:240]], g / g.sum(), 'valid')
    out = np.r_[0, np.cumsum(sl)]; out *= T / out[-1]; fi = np.linspace(0, FILM, n + 1); return (lambda t: np.interp(t, out, fi)), (lambda x: np.interp(x, fi, out))
