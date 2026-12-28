"""Sound and score for the film, synthesised from scratch and cut to the shots. usage: film_audio.py <out.wav>"""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
from cut import AT as S, END, EDL
SR = 48000; N = int(END * SR); T = np.arange(N) / SR; G = np.random.default_rng(5); hz = lambda m: 440 * 2 ** ((m - 69) / 12); tt = lambda d: np.arange(int(d * SR)) / SR
def flt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'hp', fs=SR, output='sos'), x)
    if hi: x = sosfilt(butter(o, hi, 'lp', fs=SR, output='sos'), x)
    return x
norm = lambda x: x / (np.sqrt((x ** 2).mean()) + 1e-9); noise = lambda n=N: G.standard_normal(n)
def env(*k): return np.interp(T, *zip(*sorted(k)))
wob = lambda h, a: np.clip(1 + a * norm(flt(noise(), None, h, 1)), .1, 3)
def place(bus, x, t, g=1., p=0.):
    i = int(max(t, 0) * SR); x = x[:max(N - i, 0)]; a = (p + 1) * np.pi / 4; bus[0, i:i + len(x)] += g * np.cos(a) * 1.41 * x; bus[1, i:i + len(x)] += g * np.sin(a) * 1.41 * x
def cuts(**k):
    """gain curve per shot, times in the shot's own seconds; hard cuts are 8 ms"""
    n = list(S); P = []
    for i, s in enumerate(n): a = S[s]; b = S[n[i + 1]] if i + 1 < len(n) else END; x, y = zip(*k.get(s, ((0, 0.),))); P += [(a + .004, np.interp(0, x, y))] + [(a + u, v) for u, v in zip(x, y) if .01 < u < b - a - .01] + [(b - .004, np.interp(b - a, x, y))]
    return np.interp(T, *zip(*P))
def stereo(f): return np.stack([f(), f()])
sfx = np.zeros((2, N)); mus = np.zeros((2, N)); hits = np.zeros((2, N)); L_ = {n: b - a for n, a, b in EDL}
every = lambda names, *k: {n: k for n in names.split()}
# --- the aircraft: a flat-four with a slow lope, prop beat, exhaust; muffled when we sit inside
st = S['A2'] + .35; rev_ = env((0, .30), (st, .30), (st + .3, .42), (st + .7, .62), (S['A4'], .62), (S['A4'] + .5, .80), (S['B5'], .92), (S['B5'] + 1.2, 1.), (S['C9'], .97), (S['C10'], .86), (S['D16'] + .3, .84), (S['D16'] + .9, .70), (S['D16'] + 2.1, 1.04), (S['D12'], .96), (S['D13'], .88), (S['E17'], .82), (S['G30'], .84), (S['G30'] + 1.5, .95), (END, .95)); run = env((0, 0), (st, 0), (st + .06, .8), (END, 1)); ph = 2 * np.pi * np.cumsum(84 * rev_ * (1 + .006 * norm(flt(noise(), None, 7, 1)))) / SR
def eng(): return flt(np.tanh(1.5 * sum(np.sin(k * ph / 2 + q) * a for k, a, q in ((1, .22, 0), (2, 1., .4), (3, .18, 1), (4, .70, 1.2), (6, .42, .2), (8, .30, 2), (10, .18, .7), (14, .10, 1.9)))) * (1 + .16 * np.sin(ph / 4)) + .20 * norm(flt(noise(), 200, 2600)) * (1 + .8 * np.sin(ph)), 45, 3800)
out = cuts(A0=((0, 0),), A1=((0, 0),), A2=((0, 1.15),), A4=((0, .7), (1.4, 1.)), B5=((0, .95),), B6=((0, 1.25),), B7=((0, 1.),), B8=((0, 1.2), (2.1, .55)), C9=((0, .75), (1.2, .5), (3.2, .14), (4.4, .08)), C10=((0, .60),), C11=((0, .55),), C12=((0, .20),), D17=((0, .10),), D12=((0, .85),), D13=((0, .75),), D14=((0, .12), (.9, .35), (1.5, 1.7), (1.9, 1.2)), D16=((0, .55), (.9, .8), (2.2, 1.15)), E17=((0, .50),), E18=((0, .22),), E19=((0, .10),), E20=((0, .12), (1.2, .45), (3.2, .18)), F21=((0, .55),), F25=((0, .22), (1.4, .5), (2.4, .25)), F26=((0, .75),), G27=((0, .05), (1.1, .26), (1.8, .14)), G28=((0, .14), (1.7, .42), (2.2, .6)), G30=((0, .26), (2.1, .06)), G31=((0, .03), (1.0, 0)))
cab = cuts(**every("A3 D15 F22 F23 F24 G29", (0, 1.))); e = np.stack([eng(), eng()]); sfx += .15 * run * (e * out + .95 * np.stack([flt(c, None, 520) for c in e]) * cab)
t = tt(.42); [place(sfx, norm(flt(noise(len(t)), 300, 2400)) * (.5 + .5 * np.sin(2 * np.pi * 17 * t)) * np.minimum(t * 60, 1) * np.minimum((.42 - t) * 20, 1), st - .30, .07), place(sfx, np.sin(2 * np.pi * 420 * t + 3 * np.sin(2 * np.pi * 17 * t)) * np.exp(-t * 2), st - .30, .025)]
for k, q in enumerate((.0, .13, .24, .33)): t = tt(.25); place(sfx, np.tanh(3 * norm(flt(noise(len(t)), 60, 900)) * np.exp(-t * 26)), st + q, .30 * .8 ** k)
# --- air
w = np.stack([norm(flt(noise(), 180, 1500) * np.clip(wob(1.1, .3), .3, 2)) for _ in 'ab']); sfx += .085 * w * cuts(B8=((0, .1), (2.1, .7)), F25=((0, .3),), **every("C9 C10 C11 C12 D12 D13 E17 F21 F26 G30", (0, .85)), D17=((0, .5),), D16=((0, .7), (.9, 1.1), (2.2, 2.0)), **every("D15 F22 F23 F24 G29", (0, .5)), D14=((0, .1), (1.5, 1.5), (2.1, .7)))
# --- ground run
sfx += .085 * norm(flt(noise() * wob(11, .4), 35, 420)) * cuts(A4=((0, .2), (1.4, .8)), B5=((0, 1.5),), B6=((0, .7),), B7=((0, .9),), B8=((0, .8), (.35, .7), (.5, 0)))
# --- the forest: insects, birds, frogs; near when we are on the ground, a faint bed from the air
jg = cuts(A0=((0, .7),), A1=((0, .8),), A2=((0, .35),), A4=((0, .12),), D14=((0, .9), (1.4, .4)), C9=((0, .30),), C12=((0, .30),), D17=((0, .28),), E18=((0, .55),), E19=((0, .9),), E20=((0, .8), (3.2, .4)), F25=((0, .35),), G27=((0, .75),), G28=((0, .9),), G30=((0, .3),), G31=((0, .9), (1.2, .75), (1.95, .15)))
ci = np.stack([norm(flt(noise(), a, b, 3)) * (.6 + .4 * np.sin(2 * np.pi * r * T + 3 * np.sin(.7 * T))) for a, b, r in ((4300, 5600, 13), (4700, 6100, 11.3))]) + .6 * np.stack([norm(flt(noise(), 7200, 8200, 3)) * (np.sin(2 * np.pi * 23 * T + q) > 0) for q in (0, 1.4)]); sfx += .016 * ci * jg + .03 * np.stack([norm(flt(noise() * wob(3, .5), 300, 1400)) for _ in 'ab']) * jg
def call(t0, g, p, f, d, sw, n=1, vib=0.):
    for k in range(n): t = tt(d); u = t / d; place(sfx, np.sin(2 * np.pi * np.cumsum(f * (1 + sw * np.sin(np.pi * u) + vib * np.sin(2 * np.pi * 28 * t))) / SR) * np.sin(np.pi * u) ** .7, t0 + k * d * 1.35, g * G.uniform(.7, 1), p)
kinds = [(2900, .11, .25, 3, 0), (1750, .28, -.22, 1, .02), (3600, .06, .3, 5, 0), (1150, .22, .35, 2, .03), (2300, .16, -.35, 2, .05), (620, .20, .10, 3, 0)]
for q in np.arange(.1, END - 1.2, .21):
    g = np.interp(q, T[::480], jg[::480])
    if G.random() < .62 * g: k = kinds[G.integers(6)]; call(q + G.uniform(0, .2), .040 * g * G.uniform(.25, 1), G.uniform(-.95, .95), k[0] * G.uniform(.9, 1.1), *k[1:3], k[3], k[4])
def flap(t0, d, n, g):
    for _ in range(n):
        a = t0 + G.uniform(0, .25); p = G.uniform(-.8, .8); r = G.uniform(11, 15)
        for k in range(int(d * r)): t = tt(.05); place(sfx, flt(noise(len(t)), 250, 2600) * np.sin(np.pi * t / .05), a + k / r, g * G.uniform(.3, 1) * math.exp(-1.2 * k / r), p)
import math
flap(S['D14'] + .12, 1.7, 14, .075); [call(S['D14'] + q, .06, p, f, .22, -.3, 2, .12) for q, p, f in ((.05, -.5, 1300), (.3, .5, 1550), (.62, .1, 1420), (.95, -.3, 1250))]; flap(S['A1'] + .1, 1.6, 4, .02)
# --- water: river lapping, falls
sfx += .05 * np.stack([norm(flt(noise() * np.clip(wob(2.2, .7), .1, 3), 350, 2300)) for _ in 'ab']) * cuts(E18=((0, .35),), E19=((0, .9),), E20=((0, .7), (3.2, .2)), G27=((0, .5),), G28=((0, .6),), G31=((0, .3), (1.6, .9), (2.0, .3))); sfx += .12 * np.stack([norm(flt(noise() * wob(5, .2), 60, 2600)) for _ in 'ab']) * cuts(C9=((0, .10), (4.4, .30)), C11=((0, .7), (1.2, .95), (2.2, .7)), G30=((0, .2),))
# --- the animal: weight sliding over mud and leaves, a breath, the hiss
sl = np.stack([norm(flt(noise() * np.clip(wob(7, .9), 0, 4), 160, 2400)) for _ in 'ab']); sfx += .075 * sl * cuts(E19=((0, .5), (.6, 1.1), (3, .8)), D17=((0, .2), (.8, .75), (2., .55)), E18=((0, .15), (2.8, .3)), E20=((0, .6), (3.2, 0)), G28=((0, .7), (1.6, 1.0), (2.2, .4)), G31=((0, .25), (1.2, .9), (2, .5)))
def hiss(t0, d, g): t = tt(d); u = t / d; place(sfx, (norm(flt(noise(len(t)), 2200, 8500)) + .5 * norm(flt(noise(len(t)), 300, 900))) * np.sin(np.pi * u ** .6) ** 1.5 * (1 + .2 * np.sin(2 * np.pi * 31 * t)), t0, g)
hiss(S['G28'] + .7, 1.35, .085); hiss(S['G31'] + 1.15, .72, .10)
# --- the camera: mirror up, curtain, mirror down, wind-on; the times match the flashes in the picture
def shutter(t0, g=1.):
    for d, a, lo, hi, k in ((0, 1., 900, 7000, 170), (.018, .6, 2400, 11000, 260), (.075, .8, 700, 5200, 150)): t = tt(.06); place(sfx, norm(flt(noise(len(t)), lo, hi)) * np.exp(-t * k), t0 + d, .30 * g * a, .05)
    t = tt(.26); place(sfx, norm(flt(noise(len(t)), 1800, 6000)) * (np.sin(2 * np.pi * 62 * t) > .3) * np.sin(np.pi * t / .26), t0 + .14, .05 * g)
[shutter(S[n] + q, g) for n, q, g in (('F23', .55, .9), ('F23', 1.35, .9), ('F24', .50, 1.2), ('F24', 1.05, 1.2), ('F25', .9, .45), ('F26', .75, .8), ('F26', 1.45, .9))]
for q in (.62, .80, 1.15): t = tt(.18); place(sfx, norm(flt(noise(len(t)), 300, 1900)) * np.sin(np.pi * t / .18) ** 2, S['F22'] + q, .05)
t = tt(.34); place(sfx, norm(flt(noise(len(t)), 500, 3800)) * np.sin(np.pi * np.minimum(t / .34, 1)) ** 2, S['G29'] + .10, .12)          # his sharp breath
# ================= score
def strings(ms, a, b, g, hi=1800, at=.5, rl_=.6, trem=0.):
    i, n = int(a * SR), int((b - a + rl_) * SR); n = min(n, N - i); t = np.arange(n) / SR; o = np.zeros((2, n))
    for m in ms:
        for c in range(6): f = hz(m) * 2 ** (G.normal(0, 6) / 1200); ph = 2 * np.pi * (f * t + .003 * f / 5.2 * np.sin(2 * np.pi * 5.2 * t + G.uniform(0, 6))) + G.uniform(0, 6); x = sum(np.sin(k * ph) / k for k in range(1, 9) if k * f < 7000); p = G.uniform(.2, .8); o += np.stack([x * p, x * (1 - p)])
    e = np.minimum(t / at, 1) * np.clip((b - a + rl_ - t) / rl_, 0, 1); e = e * (1 - trem * (.5 + .5 * np.sin(2 * np.pi * 11 * t))); mus[:, i:i + n] += g * np.stack([flt(c, 60, hi) for c in o]) / len(ms) ** .5 * e
def boom(t0, g=1.): t = tt(3.); place(hits, np.tanh(1.8 * np.sin(2 * np.pi * (38 * t + 1.6 * (1 - np.exp(-t * 14)))) * np.exp(-t * 2.1)) + .25 * flt(noise(len(t)), 40, 700) * np.exp(-t * 9), t0, g)
def tick(t0, g, m=38): t = tt(.24); place(mus, flt(sum(np.sin(2 * np.pi * hz(m) * k * t) / k for k in range(1, 12)), 50, 900) * np.exp(-t * 15) * np.minimum(t * 400, 1), t0, g, .15 * (-1) ** int(t0 * 8))
def riser(a, b, g): i, n = int(a * SR), int((b - a) * SR); t = np.arange(n) / n; x = noise(n); y = sum(flt(x, 300 * 2 ** k, 600 * 2 ** k) * np.clip(1 - np.abs(t * 4 - k), 0, 1) for k in range(5)); place(mus, y * t ** 2.2, a, g)
def brass(ms, a, d, g): 
    t = tt(d); [place(mus, flt(np.tanh(1.4 * sum(np.sin(2 * np.pi * hz(m) * k * t + .3 * k) / k ** .75 for k in range(1, 14))), 50, 500 + 2200 * .8) * np.minimum(t * 14, 1) * np.exp(-t * 1.1) * np.minimum((d - t) * 6, 1), a, g, p) for m, p in zip(ms, (-.4, .4, 0, .2))]
pul = lambda a, b, m, g0, g1, st=.25: [tick(q, g0 + (g1 - g0) * (q - a) / (b - a), m if int(round((q - a) / st)) % 4 else m + 0) for q in np.arange(a, b - .01, st)]
def horn(ms, a, d, g, br=900):
    t = tt(d); [place(mus, flt(sum(np.sin(2 * np.pi * hz(m) * k * t + .002 * hz(m) * k / 5 * np.sin(2 * np.pi * 5 * t) + .3 * k) / k ** 1.25 for k in range(1, 9)), 60, br) * np.minimum(t * 5, 1) * np.minimum((d - t) * 3, 1), a, g, p) for m, p in zip(ms, (-.3, .3, 0, .2))]
def tune(L, a, u, g, br=1300):
    for m, d in L: m and horn((m,), a, d * u * 1.06, g, br); a += d * u
def shaker(a, b, s, g): [place(mus, (lambda t: flt(noise(len(t)), 5200, 13000) * np.exp(-t * (38 if i % 2 else 70)))(tt(.09)), q, g * (1. if i % 4 == 0 else .5), .4 * (-1) ** i) for i, q in enumerate(np.arange(a, b, s))]
def tom(t0, g, f=78, p=0.): t = tt(.6); place(hits, np.sin(2 * np.pi * (f * t + 1.0 * (1 - np.exp(-t * 22)))) * np.exp(-t * 8) + .15 * flt(noise(len(t)), 200, 1800) * np.exp(-t * 40), t0, g, p)
# morning: open fifths, a small tune
strings((50, 57, 62), .3, 8.4, .030, 1600, 1.6); strings((66, 69), 2.0, 8.4, .014, 2800, 1.4); tune([(62, 1), (66, 1), (69, 2), (67, 1), (66, 1), (64, 2)], .9, .62, .075); shaker(5.7, 15.3, .17, .020); pul(5.7, 8.4, 38, .06, .14, .34)
# take-off
pul(8.4, 15.3, 38, .14, .30, .17); [tom(8.4 + k * .34, .20 + .012 * k, (70, 92, 70, 110)[k % 4], (-.4, .4)[k % 2]) for k in range(20)]; [strings(m, a, b, .040, 2600, .12, .2) for m, a, b in (((50, 57, 62), 8.4, 10.), ((52, 59, 64), 10., 11.3), ((54, 57, 62, 66), 11.3, 13.2), ((55, 59, 62, 67), 13.2, 15.3))]; riser(13.6, 15.3, .30)
# the forest opens: the widest, fullest music of the film
boom(15.3, .9); boom(17.0, .7); [strings(m, a, b, g, 4600, .35, .7) for m, a, b, g in (((38, 50, 57, 62, 66, 69), 15.3, 17.0, .046), ((43, 50, 55, 59, 62, 67, 71, 74), 17.0, 19.7, .064), ((45, 52, 57, 61, 64, 69, 73), 19.7, 22.0, .058), ((38, 50, 57, 62, 66, 69, 74), 22.0, 24.2, .058), ((43, 55, 59, 62), 24.2, 25.9, .040))]; strings((81, 86), 17.0, 22.0, .012, 7000, 1.6)
tune([(69, 1.5), (74, .5), (73, 1), (69, 1), (71, 3), (69, 1), (66, 1), (67, 1), (69, 2), (74, 2), (73, 1), (71, 1)], 15.5, .60, .125, 2000); horn((38, 45, 50, 57), 17.0, 3.2, .10, 1400); shaker(19.7, 25.8, .17, .018); pul(19.7, 25.8, 38, .10, .15, .34); [tom(19.7 + k * .68, .20, (70, 92)[k % 2]) for k in range(9)]
# something moves down there: the music holds its breath
strings((38, 45), 25.8, 29.5, .038, 700, .5); strings((74, 75), 26.2, 29.5, .010, 5000, 1.2, .1, trem=.6); boom(27.5, .55); horn((38, 44), 27.6, 1.8, .07, 600); riser(28.4, 29.6, .26)
# the dive and the run over the treetops
boom(29.6, .8); pul(29.5, 36.5, 38, .20, .32, .17); [tom(29.5 + k * .34, .24 + .006 * k, (70, 92, 70, 110)[k % 4], (-.4, .4)[k % 2]) for k in range(20)]; [strings(m, a, b, .044, 2600, .12, .2) for m, a, b in (((38, 45, 50, 53), 29.5, 31.7), ((41, 48, 53, 57), 31.7, 33.2), ((43, 50, 55, 58), 33.2, 34.6), ((45, 52, 57, 61), 34.6, 36.5))]; riser(30.4, 31.7, .24)
strings((37, 38, 44), 36.5, 41.8, .046, 1200, .8, trem=.4); riser(39.6, 41.8, .28)
dr = np.sin(2 * np.pi * 36.7 * T + .6 * np.sin(2 * np.pi * .31 * T)) + .5 * np.sin(2 * np.pi * 55.2 * T) + .25 * norm(flt(noise(), 28, 90)); sfx += .10 * dr * env((0, 0), (36.5, 0), (39.5, .8), (41.8, 1.3), (48, 1.1), (50, .45), (59, .4), (60.2, 1.2), (64.2, 1.3), (65.6, .5), (67.7, .6), (69.4, 1.7), (69.62, 1.7), (69.63, 0), (END, 0))
boom(41.8, 1.0); horn((26, 38, 44), 41.8, 3.0, .11, 700); strings((38, 44, 50, 53), 41.8, 44.8, .040, 1500, .5, trem=.3)
boom(44.8, 1.0); [strings(m, a, b, .056, g, .3, .5) for m, a, b, g in (((38, 50, 53, 57, 62), 44.8, 46.4, 2400), ((34, 46, 53, 58, 65), 46.4, 48.0, 3600))]; horn((38, 45, 50, 57), 44.8, 3.4, .10, 1500); riser(46.4, 48.0, .22)
# photographs: curious, light on its feet
pul(48.0, 60.2, 38, .16, .24, .17); shaker(48.0, 60.2, .17, .018); [strings(m, 48 + 2.44 * k, 50.44 + 2.44 * k, .034, 2200, .3, .3) for k, m in enumerate(((50, 57, 62, 65), (46, 53, 58, 65), (48, 55, 60, 64), (50, 57, 62, 65), (45, 52, 57, 61)))]; [tom(48 + k * .68, .20, (70, 92, 82)[k % 3], (-.3, .3)[k % 2]) for k in range(18)]
# it looks back
strings((37, 38), 60.2, 62.0, .034, 900, .2, .1); strings((80, 81), 60.4, 62.0, .010, 7000, .8, .1, trem=.7); boom(60.75, .75); boom(62.0, .9); horn((26, 38, 44, 49), 62.0, 2.6, .12, 1200); strings((38, 44, 49, 53), 62.0, 65.6, .046, 2400, .3, .2, trem=.45); riser(62.6, 64.2, .28); boom(64.2, .8); pul(64.2, 67.7, 38, .24, .10, .17)
strings((38, 45, 53), 65.6, 67.8, .035, 1300, .5); strings((37, 38), 67.7, 69.55, .036, 800, .4, .03); riser(68.0, 69.58, .62); boom(69.58, 1.25)
def rev(x, d, g): n = int(d * SR); t = np.arange(n) / SR; return np.stack([fftconvolve(c, flt(noise(n), 150, 6000) * np.exp(-t * 6.9 / d))[:N] for c in x]) * g / np.sqrt(SR * d) * 2.2
mus = mus * 1.25 + rev(mus, 2.4, .5); hits += rev(hits, 1.8, .22); sfx += rev(sfx, 1.1, .10); hits *= env((0, 1), (69.72, 1), (69.80, 0), (END, 0)); mus *= env((0, 1), (69.60, 1), (69.66, 0), (END, 0)); sfx *= env((0, 1), (69.60, 1), (69.66, 0), (END, 0)); mix = .95 * sfx + .95 * mus + .60 * hits
if len(sys.argv) > 2: [np.save(f"{sys.argv[2]}_{n}.npy", (x * np.minimum(T / .3, 1)).astype(np.float32)) for n, x in (('sfx', .95 * sfx), ('mus', .95 * mus + .60 * hits))]          # separate stems for a re-cut
mix *= np.minimum(T / .3, 1); mix = np.tanh(mix / np.percentile(np.abs(mix), 99.8) * 1.15) * .89; wavfile.write(sys.argv[1], SR, (mix.T * 32767).astype(np.int16)); m = mix.mean(0); lv = lambda x: [round(20 * np.log10(np.sqrt((x[int(a * SR):int((a + 2) * SR)] ** 2).mean()) + 1e-9)) for a in range(0, 70, 2)]; print("seconds", N / SR, "peak", np.abs(mix).max()); print("mix", *lv(m)); print("sfx", *lv(sfx.mean(0))); print("mus", *lv(mus.mean(0)))
