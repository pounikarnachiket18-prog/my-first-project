"""Original action sound bed for the film, synthesised from scratch. usage: sfx.py <out.wav>"""
import subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; DUR = 1243 / 30; N = int(DUR * SR); T = np.arange(N) / SR; G = np.random.default_rng(417)
def env(*k): return np.interp(T, *zip(*k))
def flt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'hp', fs=SR, output='sos'), x)
    if hi: x = sosfilt(butter(o, hi, 'lp', fs=SR, output='sos'), x)
    return x
def norm(x): return x / (np.sqrt((x ** 2).mean()) + 1e-9)
def noise(n=N): return G.standard_normal(n)
def wobble(hz, amt): return 1 + amt * norm(flt(noise(), None, hz, 1))
def engine(rate, cyl, seed, bright=1.0):
    """piston engine: uneven firing pulses (rate = firings/s) exciting exhaust resonances, plus prop chop"""
    g = np.random.default_rng(seed); ph = np.cumsum(rate * wobble(4, .006)) / SR; k = np.floor(ph).astype(int); fr = ph - k
    cy = g.uniform(.6, 1.25, cyl)[k % cyl] * g.uniform(.85, 1.15, k.max() + 2)[k]
    pulse = cy * np.exp(-fr * 7) * np.minimum(fr * 30, 1); hiss = pulse * noise()
    tone = pulse - pulse.mean(); out = 0
    for f, q, a in ((95, .5, 1.0), (210, .4, .9), (430, .4, .6 * bright), (900, .5, .35 * bright)):
        out = out + a * norm(flt(tone, f * (1 - q), f * (1 + q)))
    return norm(out + .55 * bright * norm(flt(hiss, 300, 2600)))
def wind(lo, hi, gust=.25): return norm(flt(noise(), lo, hi) * np.clip(wobble(1.2, gust), .3, 2))
def pan(x, p): p = np.clip(p, -1, 1); a = (p + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)]) * 1.2
mix = np.zeros((2, N)); shots = np.zeros((2, N))
def place(bus, x, t, g=1, p=0.):
    i = int(t * SR); x = x[:N - i]; a = (p + 1) * np.pi / 4; bus[0, i:i + len(x)] += g * x * np.cos(a) * 1.2; bus[1, i:i + len(x)] += g * x * np.sin(a) * 1.2
db = lambda d: 10 ** (d / 20)
# yellow plane: full throttle past the owner, near the tower, distant from the chase cockpit, dive, stops at the splash
ry = env((0, 66), (1.5, 78), (7.5, 80), (8.7, 83), (9.6, 74), (14, 73), (27.2, 73), (28.6, 74), (28.9, 70), (35.8, 70), (37.2, 82), (39.2, 104), (39.32, 40), (DUR, 40))
gy = env((0, .5), (.8, 1.), (2.6, 1.1), (4.5, .8), (7.4, .85), (8.7, 1.25), (9.6, .8), (12, .55), (14.4, .32), (15, .16), (27, .16), (27.8, .55), (35.8, .55), (37.6, 1.0), (39.2, 1.25), (39.34, 0), (DUR, 0))
mix += pan(engine(ry, 4, 1) * gy * wobble(3, .06), env((0, -.1), (3, .2), (8.7, .25), (12, 0), (DUR, 0)))
# chase plane: closes in, then we sit in its open cockpit
rc = env((0, 120), (12, 120), (14.2, 132), (14.9, 122), (26.8, 122), (28, 112), (DUR, 112))
gc = env((0, 0), (11.8, 0), (13.2, .3), (14.3, 1.05), (15, .75), (26.6, .75), (27.8, .12), (29, 0), (DUR, 0))
mix += pan(engine(rc, 9, 2, .8) * gc, env((0, -.4), (13, -.3), (15, .25), (DUR, .25)))
mix += pan(wind(350, 3200) * env((0, 0), (14, 0), (15, .42), (26.6, .42), (27.8, .1), (DUR, 0)) , -.15 + 0 * T)
# air, sea and the tower whoosh
mix += pan(wind(160, 1300) * env((0, .14), (6, .2), (9, .32), (27, .2), (36, .22), (39.2, .6), (39.4, .15), (DUR, .12)), 0 * T)
mix += pan(wind(250, 2200, .05) * env((0, 0), (8.0, 0), (8.72, .9), (9.3, .15), (9.8, 0), (DUR, 0)), env((0, -.6), (8.2, -.2), (9.2, -.9), (DUR, 0)))
# jet: whine + roar growing until it sweeps past at ~32 s
gj = env((0, 0), (27.9, 0), (28.6, .35), (30.6, .38), (31.5, .8), (31.95, 1.7), (32.3, 1.0), (33.1, .15), (34, 0), (DUR, 0)); dj = env((0, 1.1), (31.7, 1.12), (32.2, .8), (DUR, .78))
jet = norm(flt(noise(), 90, 1500)) + .16 * sum(np.sin(2 * np.pi * np.cumsum(f * dj * wobble(6, .002)) / SR) for f in (1480, 2210, 2960))
mix += pan(jet * gj, env((0, -.4), (31, -.3), (32.3, -.6), (DUR, -.6)))
# two piston fighters, each with a pass
def fighter(seed, a, t0, b, p0, p1):
    d = env((0, 1.08), (t0 - .35, 1.08), (t0 + .35, .86), (DUR, .86)); g = env((0, 0), (a, 0), (t0 - .5, .5), (t0, 1.35), (t0 + .5, .4), (b, 0), (DUR, 0))
    return pan(engine(168 * d, 14, seed, 1.2) * g, env((0, p0), (t0 - .5, p0), (t0 + .5, p1), (DUR, p1)))
mix += fighter(3, 32.3, 34.1, 36.0, .5, -.5) + fighter(4, 32.8, 35.7, 37.0, .7, -.7)
# rising wind howl in the spiral
mix += pan(norm(np.sin(2 * np.pi * np.cumsum(env((0, 300), (36, 330), (39.3, 720), (DUR, 720)) * wobble(7, .02)) / SR) + .5 * flt(noise(), 400, 1400)) * env((0, 0), (36.2, 0), (38, .16), (39.2, .34), (39.32, 0), (DUR, 0)), .3 * np.sin(2 * np.pi * .7 * T))
# guns
def shot(size, dist):
    n = int(.45 * SR); t = np.arange(n) / SR
    x = 1.1 * noise(n) * np.exp(-t * 190) + flt(noise(n), 120, 1800) * 1.7 * np.exp(-t * 34 / size) + 1.2 * np.sin(2 * np.pi * (62 + 90 * np.exp(-t * 40)) * t) * np.exp(-t * 20 / size)
    return np.tanh(1.6 * flt(x, 50, 9000 * (1 - dist))) * .9
def burst(a, b, rate, size, dist, g, p):
    t = a
    while t < b: place(shots, shot(size, dist), t + G.uniform(-.004, .004), g * G.uniform(.88, 1.1), p); t += 1 / rate
burst(21.30, 22.05, 9.5, 1., .1, 1.15, .1); burst(28.50, 29.20, 13, 1.2, .55, .62, -.4); burst(34.30, 34.78, 13, 1.1, .4, .8, -.2); burst(35.15, 35.50, 13, 1.1, .4, .8, .4)
def clank(f, d, g=1):
    n = int(.25 * SR); t = np.arange(n) / SR; return g * (sum(np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * d * r ** .5) * a for r, a in ((1, .5), (2.32, .4), (3.87, .3), (5.1, .15))) + flt(noise(n), 900, 7000) * .5 * np.exp(-t * 130))
for t, f, g in ((24.55, 640, .30), (24.78, 900, .22), (25.75, 700, .25), (26.35, 980, .22)): place(shots, clank(f, 55), t, g, .15)      # frozen reload
for t, f, g in ((30.72, 760, .26), (30.88, 820, .24), (31.04, 760, .22)): place(shots, clank(f, 90), t, g, -.3)                       # jammed guns
place(shots, clank(210, 26, 1.4) + np.pad(flt(noise(int(.2 * SR)), 300, 5000) * np.exp(-np.arange(int(.2 * SR)) / SR * 28), (0, int(.25 * SR) - int(.2 * SR))) * .9, 28.66, .7, -.3)  # wing hit
# splash: slap, body, spray falling back
n = int((DUR - 39.3) * SR); t = np.arange(n) / SR
sp = 1.9 * np.sin(2 * np.pi * (38 + 60 * np.exp(-t * 12)) * t) * np.exp(-t * 7) + 1.6 * flt(noise(n), 90, 5500) * np.exp(-t * 5.5) * np.minimum(t * 120, 1) + 1.5 * flt(noise(n), 700, 6500) * (np.exp(-((t - .75) / .55) ** 2) * .34 + .05)
place(shots, np.tanh(sp), 39.30, 1.0); 
# short open-air tail on guns and splash
rt = np.arange(int(.9 * SR)) / SR; ir = flt(noise(len(rt)), 150, 2500) * np.exp(-rt * 6); ir /= np.sqrt((ir ** 2).sum())
wet = np.stack([fftconvolve(c, ir)[:N] for c in shots])
out = mix * db(-24.5) + (shots + .28 * wet) * db(-13.5); out *= np.clip(np.minimum(T / .03, (DUR - T) / .25), 0, 1)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', sys.argv[1]], input=np.clip(out, -.98, .98).T.astype('<f4').tobytes(), check=True)
