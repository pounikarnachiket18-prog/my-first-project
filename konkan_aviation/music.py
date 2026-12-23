"""Original action score, synthesised from scratch and cut to the picture (bar 20 = the splash). usage: music.py <out.wav>"""
import subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; DUR = 1243 / 30; N = int(DUR * SR); BAR = 39.30 / 20; S16 = BAR / 16; G = np.random.default_rng(77)
db = lambda d: 10 ** (d / 20); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def flt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'hp', fs=SR, output='sos'), x)
    if hi: x = sosfilt(butter(o, hi, 'lp', fs=SR, output='sos'), x)
    return x
drums = np.zeros((2, N)); strs = np.zeros((2, N)); fx = np.zeros((2, N))
def place(bus, x, t, g=1., p=0.):
    i = int(max(t, 0) * SR); x = x[:max(N - i, 0)]; a = (p + 1) * np.pi / 4
    bus[0, i:i + len(x)] += g * np.cos(a) * 1.41 * x; bus[1, i:i + len(x)] += g * np.sin(a) * 1.41 * x
tt = lambda d: np.arange(int(d * SR)) / SR
def taiko(f=58, d=.7):
    t = tt(d); return np.tanh(1.5 * (np.sin(2 * np.pi * (f * t + f * .045 * (1 - np.exp(-t * 28)))) * np.exp(-t * 6.5) + .5 * np.sin(2 * np.pi * f * 1.6 * t) * np.exp(-t * 14) + .5 * flt(G.standard_normal(len(t)), 150, 1800) * np.exp(-t * 45)))
def tom(f): t = tt(.35); return np.tanh(1.3 * (np.sin(2 * np.pi * (f * t + f * .02 * (1 - np.exp(-t * 40)))) * np.exp(-t * 13) + .45 * flt(G.standard_normal(len(t)), 300, 3500) * np.exp(-t * 60)))
def snare(): t = tt(.25); return .8 * flt(G.standard_normal(len(t)), 700, 8000) * np.exp(-t * 24) + .5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)
def tick(): t = tt(.05); return flt(G.standard_normal(len(t)), 5000, 13000) * np.exp(-t * 110)
def crash(d=2.6): t = tt(d); return flt(G.standard_normal(len(t)), 2200, 12000) * np.exp(-t * 2.2) * np.minimum(t * 300, 1)
def saw(f, t, det=(-.09, -.04, 0, .05, .1)): return sum(2 * ((f * 2 ** (c / 12) * t + G.random()) % 1) - 1 for c in det) / len(det)
def spic(m, g=1):                                            # short bowed string stab
    t = tt(.2); x = saw(hz(m), t) * np.minimum(t * 160, 1) * np.exp(-t * 15); return flt(x, 90, 1500 + 2300 * g) + .06 * flt(G.standard_normal(len(t)), 1500, 6000) * np.exp(-t * 60)
def chord(ms, d, cut, att=.05, rel=.25):
    t = tt(d); e = np.minimum(t / att, 1) * np.minimum((d - t) / rel, 1); return flt(sum(saw(hz(m), t) for m in ms) / len(ms) * e, 45, cut, 2)
def braam(d=1.7):
    t = tt(d); x = saw(hz(26), t) + .8 * saw(hz(38), t) + .5 * saw(hz(45), t); return np.tanh(1.8 * flt(x, 35, 850)) * np.minimum(t * 40, 1) * np.exp(-t * 1.7)
def riser(d, lo=300, hi=2600):
    t = tt(d); u = t / d; ph = np.cumsum(lo * (hi / lo) ** u) / SR
    return (flt(G.standard_normal(len(t)), 900, 7000) * .7 + .22 * np.sin(2 * np.pi * ph)) * u ** 2.4 * np.minimum((d - t) / .02, 1)
# one root per bar, D minor
root = [38, 38, 34, 36, 38, 34, 38, 38, 39, 38, 36, 38, 34, 36, 38, 39, 38, 34, 36, 37]
#       takeoff ------  tower --  chase / cockpit wait -- FIRE ------  jet ---  fighters  spiral
lvl = [.55, .65, .75, .85, 1, .8, .45, .45, .5, .6, .75, 1, .9, .9, 1.05, 1.1, 1.15, 1.2, 1.0, 1.15]
pat = [0, 0, 12, 0, 0, 7, 0, 12, 0, 0, 13, 0, 12, 0, 7, 3]
for b in range(20):
    t0 = b * BAR; L = lvl[b]; r = root[b]; tense = 6 <= b < 11; spiral = b >= 18
    for s in range(16):
        t = t0 + s * S16 + G.uniform(-.004, .004); ac = 1.25 if s % 4 == 0 else (1.05 if s in (6, 10) else .72)
        up = (s // 4 + 4 * (b - 18)) if spiral else 0                      # climbs by semitones through the dive
        if not tense or s % 2 == 0: place(strs, spic(r + 12 + pat[s] + up, L), t, L * ac * .85, -.35)
        if L >= .9: place(strs, spic(r + 24 + pat[(s + 8) % 16] + up, L), t, L * ac * .4, .4)
        if tense and s % 4 == 0: place(drums, tick(), t, .5, .3)
        if not tense: place(drums, tick(), t, (.32 if s % 2 else .5) * L, .3)
    hits = [(0, 1), (8, .7)] if tense else ([(0, 1), (6, .7), (10, .85)] if L < .9 else [(0, 1.1), (3, .6), (6, .85), (10, .95), (13, .6)])
    for s, g in hits: place(drums, taiko(), t0 + s * S16, g * (.55 + .55 * L))
    if not tense and not spiral:
        for s, f, p in ((4, 105, -.4), (7, 92, .3), (12, 105, -.4), (14, 82, .4), (15, 82, .4)): place(drums, tom(f), t0 + s * S16, .5 * L, p)
        if L >= .9:
            for s in (4, 12): place(drums, snare(), t0 + s * S16, .55, .05)
    place(strs, chord([r, r + 7, r + 12], BAR + .12, 500 + 500 * L, .06), t0, .75 * L)
    if L >= .9: place(strs, chord([r + 24, r + 27, r + 31], BAR + .1, 1700, .12), t0, .32 * L, .2)
for k in range(32):                                                        # snare roll into the splash
    place(drums, snare(), (18 * BAR) + k * BAR / 16, .12 + .5 * (k / 31) ** 1.6, .05)
for t, g in ((0, .7), (6 * BAR, .75), (21.30, .9), (14 * BAR, .7), (16 * BAR, .85), (18 * BAR, .8)): place(fx, braam(), t, g)
for t, g in ((8.72, .45), (21.30, .5), (28.66, .55), (16 * BAR, .5), (18 * BAR, .4)): place(fx, crash(), t, g, .2)
for t1, d, g in ((8.72, 1.6, .5), (21.30, 3.0, .6), (28.6, 1.1, .5), (39.28, 3.2, .85)): place(fx, riser(d), t1 - d, g)
# everything stops dead on the splash; one low hit and a dry button after the punchline
gate = np.interp(np.arange(N) / SR, (0, .02, 39.27, 39.33, DUR), (0, 1, 1, 0, 0)); bus = (drums * .62 + strs * .85 + fx * .55) * gate
place(bus, taiko(44, 1.4), 39.30, .9); place(bus, chord([38, 45, 50, 53], .28, 1500, .01, .12), 41.0, .5); place(bus, taiko(52, .4), 41.0, .55)
t = tt(1.3); ir = np.stack([flt(G.standard_normal(len(t)), 200, 4500) * np.exp(-t * 4.2) for _ in 'lr']); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
out = bus + .22 * np.stack([fftconvolve(bus[c], ir[c])[:N] for c in (0, 1)])
out = np.tanh(1.2 * out / np.percentile(abs(out), 99.5)) * np.clip((DUR - np.arange(N) / SR) / .12, 0, 1); out *= db(-19) / np.sqrt((out ** 2).mean())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', sys.argv[1]], input=np.clip(out, -.98, .98).T.astype('<f4').tobytes(), check=True)
