"""Sound and score for the whole film, synthesised from scratch and cut to the shots. usage: film_audio.py <out.wav>"""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from cut import starts, LONG
E_, _T = starts(); FIRST = {}
B = {}; LEN = {}
for n_, a_, b_, t0_ in E_: FIRST[n_] = t0_ - a_; B[n_] = t0_; LEN[n_] = b_ - a_          # FIRST: where the shot's own second 0 falls; B: where it is cut in
for n_, _a, _b in LONG[::-1]:                            # a shot that is not in this cut: its place is the next one's start
    if n_ not in B: FIRST[n_] = B[n_] = nx; LEN[n_] = 0
    nx = B[n_]
S0 = FIRST; t_ = _T
SR = 48000; DUR = t_; N = int(DUR * SR); T = np.arange(N) / SR; G = np.random.default_rng(5); db = lambda d: 10 ** (d / 20); hz = lambda m: 440 * 2 ** ((m - 69) / 12); tt = lambda d: np.arange(int(d * SR)) / SR
def flt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'hp', fs=SR, output='sos'), x)
    if hi: x = sosfilt(butter(o, hi, 'lp', fs=SR, output='sos'), x)
    return x
norm = lambda x: x / (np.sqrt((x ** 2).mean()) + 1e-9); noise = lambda n=N: G.standard_normal(n)
def env(*k): k = sorted(k); return np.interp(T, *zip(*k))
wob = lambda h, a: 1 + a * norm(flt(noise(), None, h, 1))
def place(bus, x, t, g=1., p=0.):
    i = int(max(t, 0) * SR); x = x[:max(N - i, 0)]; a = (p + 1) * np.pi / 4; bus[0, i:i + len(x)] += g * np.cos(a) * 1.41 * x; bus[1, i:i + len(x)] += g * np.sin(a) * 1.41 * x
def engine(rate, cyl, seed, bright=1.):
    g = np.random.default_rng(seed); ph = np.cumsum(rate * wob(4, .006)) / SR; k = np.floor(ph).astype(int); fr = ph - k; cy = g.uniform(.6, 1.25, cyl)[k % cyl] * g.uniform(.85, 1.15, k.max() + 2)[k]; pulse = cy * np.exp(-fr * 7) * np.minimum(fr * 30, 1); tone = pulse - pulse.mean(); out = 0
    for f, q, a in ((95, .5, 1.), (210, .4, .9), (430, .4, .6 * bright), (900, .5, .35 * bright)): out = out + a * norm(flt(tone, f * (1 - q), f * (1 + q)))
    return norm(out + .55 * bright * norm(flt(pulse * noise(), 300, 2600)))
TAB = {}
def A(s, *k): return [(s, k)]
def auto(*k):
    """Joins per-shot curves into one automation line along the edit; a hard cut is a 6 ms ramp."""
    D = {n: v for n, v in k}; P = []
    for n, a, b, t0 in E_:
        x, y = zip(*D.get(n, ((0, 0.), (1, 0.)))); P += [(t0 + .003, np.interp(a, x, y))] + [(t0 + u - a, v) for u, v in zip(x, y) if a < u < b - .01] + [(t0 + b - a - .003, np.interp(b, x, y))]
    return np.interp(T, *zip(*sorted(P)))
e_ = 1e-3; END = DUR
sfx = np.zeros((2, N)); drums = np.zeros((2, N)); strs = np.zeros((2, N)); fx = np.zeros((2, N))
# plane: gain follows its distance in every shot, pitch drops as it passes (doppler)
gn = auto(*A("happy", (0, 0.35), (2.6, 0.45)), *A("fight", (0, 0.85), (2.6, 1.0)), *A("pov", (0, 0.9), (1.6, 1.4)), *A("jump", (0, 0.9), (0.42, 0.9), (1.2, 0.5), (2.4, 0.15)), *A("hush", (0, 0.02), (2.6, 0.05)), *A("level", (0, 0.35), (1.2, 0.7), (1.9, 1.4), (2.3, 1.5), (2.8, 0.8)), *A("radio", (0, 0.55), (3.4, 0.55)), *A("wash", (0, 0.3), (0.95, 1.5), (1.4, 1.0), (2.8, 0.35)), *A("hide", (0, 0.25), (1.45, 1.5), (1.9, 0.9), (2.6, 0.4)), *A("spire", (0, 1.0), (1.8, 1.2)), *A("vows", (0, 1.2), (0.5, 0.8), (2.0, 0.25)), *A("teach", (0, 0.06), (2.2, 0.4)), *A("safe", (0, 0.7), (2.6, 0.18)), *A("field", (0, 0.9), (3.0, 0.8)), *A("near", (0, 0.42), (3.2, 0.45)), *A("nobody", (0, 0.45), (3.4, 0.55)), *A("rise", (0, 0.4), (2.5, 0.12), (5, 0.02), (7, 0)), *A("cwing", (0, 1.1), (1.49, 1.15)), *A("cprop", (0, 1.2), (.4, 1.3), (.55, .5), (.7, 1.2), (.82, .3), (1., 1.1), (1.12, .35), (1.49, .9)), *A("cwhirl", (0, 1.1), (1.39, 1.35)), *A("cempty", (0, .6), (1.59, .75)), *A("cwheel", (0, 1.25), (1.29, 1.3)), *A("clens", (0, .35), (.8, .9), (1.15, 1.9), (1.39, 1.1)), *A("ctouch", (0, 1.), (1.19, .7)), *A("form", (0, .75), (3.79, .9)), *A("show", (0, .45), (1.2, .7), (2.4, .95), (2.99, .8)), *A("cross", (0, .5), (1.2, 1.3), (1.9, 1.0), (3.39, .5)), *A("spin", (0, .55), (2.39, 1.)), *A("chute", (0, .10), (2.59, .05)), *A("roof", (0, .95), (2.59, .9)), *A("bazaar", (0, .5), (1.5, .8), (2.79, 1.35)), *A("temple", (0, .5), (1.2, 1.1), (1.6, 1.2), (2.49, .5)), *A("wedA", (0, .04), (1.59, .18)), *A("wedB", (0, .4), (.72, 1.6), (1.1, 1.1), (2.19, .45)), *A("wedC", (0, .9), (.55, 1.3), (1.69, .35)), *A("school", (0, .6), (.65, 1.5), (1.1, 1.), (2.29, .4)), *A("land", (0, .8), (.45, .75), (1.4, .5), (3.4, .33), (4.19, .3)))
rt = auto(*A("happy", (0, 92), (2.6, 80)), *A("fight", (0, 60), (0.5, 50), (0.9, 72), (1.4, 46), (2.6, 60)), *A("pov", (0, 84), (1.6, 118)), *A("jump", (0, 96), (0.5, 96), (1.2, 78), (2.4, 70)), *A("hush", (0, 70), (2.6, 70)), *A("level", (0, 104), (1.4, 100), (2.1, 90), (2.5, 74), (2.8, 73)), *A("radio", (0, 80), (3.4, 80)), *A("wash", (0, 90), (0.85, 90), (1.15, 75), (2.8, 73)), *A("hide", (0, 90), (1.35, 90), (1.65, 75), (2.6, 73)), *A("spire", (0, 86), (1.8, 92)), *A("vows", (0, 76), (2.0, 72)), *A("teach", (0, 86), (2.2, 90)), *A("safe", (0, 74), (2.6, 72)), *A("field", (0, 74), (3.0, 58)), *A("near", (0, 17), (3.2, 17)), *A("nobody", (0, 17), (3.4, 16.5)), *A("rise", (0, 16.5), (7, 16)), *A("cwing", (0, 82), (1.49, 84)), *A("cprop", (0, 82), (.4, 80), (.6, 48), (.75, 70), (.9, 42), (1.1, 60), (1.49, 50)), *A("cwhirl", (0, 88), (1.39, 104)), *A("cempty", (0, 66), (1.59, 70)), *A("cwheel", (0, 84), (1.29, 86)), *A("clens", (0, 90), (1.05, 92), (1.25, 74), (1.39, 73)), *A("ctouch", (0, 62), (1.19, 50)), *A("form", (0, 80), (3.79, 84)), *A("show", (0, 78), (2.99, 86)), *A("cross", (0, 88), (1.2, 90), (1.7, 78), (3.39, 74)), *A("spin", (0, 82), (.8, 74), (1.6, 92), (2.39, 100)), *A("chute", (0, 66), (2.59, 64)), *A("roof", (0, 82), (2.59, 84)), *A("bazaar", (0, 88), (2.79, 90)), *A("temple", (0, 90), (1.2, 92), (1.9, 76), (2.49, 74)), *A("wedA", (0, 86), (1.59, 88)), *A("wedB", (0, 90), (.6, 90), (.95, 74), (2.19, 73)), *A("wedC", (0, 90), (.4, 90), (.75, 74), (1.69, 73)), *A("school", (0, 90), (.5, 90), (.85, 74), (2.29, 73)), *A("land", (0, 70), (.5, 56), (3.2, 30), (4.19, 24)))
x = engine(rt, 4, 1) * gn * wob(3, .06); sfx += np.stack([x, np.roll(x, 380) * .95]) * .8
x = engine(rt * 1.02, 4, 2, .8) * env((0, 0), (B['form'] + .001, .6), (B['show'], .45), (S0['cross'] + 1.2, .8), (S0['cprop'], .12), (S0['cprop'] + 1.2, 0), *(((B['radio'] - .02, 0), (B['radio'], .5), (B['roof'] - .02, .5), (B['roof'], 0)) if LEN['radio'] else ()), (END, 0)); sfx += np.stack([x * .6, x])
# air: wind, silence under the canopy, pass-by whooshes
w = norm(flt(noise(), 180, 1500) * np.clip(wob(1.2, .3), .3, 2)); w2 = norm(flt(noise(), 180, 1500) * np.clip(wob(1.2, .3), .3, 2)); ge = auto(*A("happy", (0, 0.1), (2.6, 0.15)), *A("fight", (0, 0.8), (2.6, 1.0)), *A("pov", (0, 0.9), (1.6, 1.5)), *A("jump", (0, 0.9), (0.42, 1.3), (2.4, 0.9)), *A("hush", (0, 0.1), (2.6, 0.12)), *A("level", (0, 0.2), (1.9, 1.0), (2.8, 0.3)), *A("radio", (0, 0.35), (3.4, 0.35)), *A("wash", (0, 0.15), (1.0, 1.4), (1.5, 0.7), (2.8, 0.2)), *A("hide", (0, 0.1), (1.5, 1.0), (2.6, 0.2)), *A("spire", (0, 0.5), (1.8, 0.8)), *A("vows", (0, 0.8), (0.8, 0.2), (2.0, 0.1)), *A("teach", (0, 0.06), (2.2, 0.12)), *A("safe", (0, 0.3), (2.6, 0.1)), *A("field", (0, 0.5), (3.0, 0.4)), *A("near", (0, 0.08), (3.2, 0.08)), *A("nobody", (0, 0.06), (3.4, 0.05)), *A("rise", (0, 0.1), (7, 0.22)), *A("cwing", (0, .5), (1.49, .5)), *A("cprop", (0, .4), (1.49, .6)), *A("cwhirl", (0, .8), (1.39, 1.)), *A("cempty", (0, .45), (1.59, .4)), *A("cwheel", (0, .7), (1.29, .7)), *A("clens", (0, .15), (1.15, 1.2), (1.39, .4)), *A("ctouch", (0, .4), (1.19, .3)), *A("form", (0, .55), (3.79, .6)), *A("show", (0, .08), (2.99, .1)), *A("cross", (0, .1), (1.2, .7), (2, .2), (3.39, .1)), *A("spin", (0, .15), (2.39, .5)), *A("chute", (0, .30), (.4, .22), (2.59, .2)), *A("roof", (0, .4), (2.59, .45)), *A("bazaar", (0, .15), (2.79, .3)), *A("temple", (0, .25), (1.1, .9), (1.6, .5), (2.49, .2)), *A("wedA", (0, .05), (1.59, .05)), *A("wedB", (0, .1), (.78, .8), (2.19, .15)), *A("wedC", (0, .3), (.6, .8), (1.69, .15)), *A("school", (0, .15), (.72, .85), (2.29, .12)), *A("land", (0, .25), (.45, .3), (4.19, .1))); sfx += np.stack([w, w2]) * ge * .8
# crowds: many small shaped voices; cheering, then screams
def voice(f, d, up, rough):
    t = tt(d); u = t / d; ph = 2 * np.pi * np.cumsum(f * (1 + up * np.sin(np.pi * u ** .7)) * (1 + .02 * np.sin(2 * np.pi * 6 * t + G.uniform(0, 6)))) / SR; s = sum(np.sin(k * ph) / k ** .8 for k in range(1, 9)) + rough * noise(len(t)); o = 0
    for c, q, a in ((G.uniform(700, 950), .25, 1), (G.uniform(1150, 1500), .2, .7), (G.uniform(2500, 3100), .15, .35)): o = o + a * norm(flt(s, c * (1 - q), c * (1 + q)))
    return o * np.minimum(t * 18, 1) * np.minimum((d - t) * 6, 1) * .3
def crowd(a, b, n, g, scream):
    for _ in range(n if b > a else 0): fem = G.random() < .5; place(sfx, voice(G.uniform(330, 560) if fem else G.uniform(170, 300), G.uniform(.4, 1.1) * (1 if scream else .8), G.uniform(.15, .5) if scream else G.uniform(.0, .2), .5), G.uniform(a, b), g * G.uniform(.3, 1), G.uniform(-.9, .9))
crowd(S0['show'], S0['cprop'] - .3, 170, .085, 0); crowd(S0["happy"], S0["cwhirl"] - .5, 75, .085, 0); crowd(S0["hush"], S0["hush"] + .35, 12, .06, 1); crowd(S0["wash"] + .8, S0["wash"] + 1.6, 9, .11, 1); crowd(S0["hide"], S0["hide"] + 2., 40, .12, 1); crowd(S0["vows"] + .1, S0["vows"] + .7, 8, .11, 1); crowd(S0["teach"] + .5, S0["teach"] + 1.3, 5, .16, 1); crowd(S0["safe"] + .5, S0["safe"] + 2., 40, .08, 0); crowd(S0["nobody"] + 1.2, S0["nobody"] + 2.2, 7, .05, 1); crowd(B["rise"] + .3, B["rise"] + .48 * LEN["rise"], 60, .05, 0); crowd(S0["bazaar"], S0["bazaar"] + 2.2, 60, .12, 1); crowd(S0["wedB"] + .55, S0["wedB"] + 1.2, 16, .12, 1); crowd(S0["wedC"] + .25, S0["wedC"] + 1., 14, .13, 1); crowd(S0["school"] + .3, S0["school"] + 1.4, 26, .11, 1)
for _ in range(1300): t = tt(.03); place(sfx, flt(noise(len(t)), 700, 4200) * np.exp(-t * 190), G.choice([G.uniform(B['show'], B['cprop']), G.uniform(B['happy'], B['cwhirl'])], p=[.65, .35] if LEN['happy'] else [1, 0]), .10 * G.random(), G.uniform(-.9, .9))
for _ in range(95): t = tt(.09); place(sfx, flt(noise(len(t)), 250, 2600) * np.exp(-t * 48), B["bazaar"] + G.uniform(0, LEN["bazaar"] - .1), .22 * G.random(), G.uniform(-.6, .6))
# canopy snap; temple and wedding bells; shehnai-like lead with dhol for the wedding
t = tt(.5); place(sfx, (flt(noise(len(t)), 90, 2200) * np.exp(-t * 11) * 1.4 + np.sin(2 * np.pi * 62 * t) * np.exp(-t * 9)), B["chute"] + .02, .8)
def bell(f, d=1.6): t = tt(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, .6, 2.2), (2.01, .4, 3), (2.76, .35, 4), (5.4, .2, 7)))
for q in (1.18, 1.42, 1.62, 1.95): place(sfx, bell(720 + 60 * q), S0["temple"] + q, .20, -.2)
def reed(m, d, m0=None):
    t = tt(d); f = hz(m) * (1 if m0 is None else (hz(m0) / hz(m)) ** np.exp(-t * 22)); ph = 2 * np.pi * np.cumsum(f * (1 + .008 * np.sin(2 * np.pi * 5.8 * t) * np.minimum(t * 5, 1))) / SR; s = sum(np.sin(k * ph) * a for k, a in ((1, .5), (2, .8), (3, .9), (4, .55), (5, .5), (6, .3), (7, .2))); return flt(np.tanh(s), 400, 5200) * np.minimum(t * 40, 1) * np.minimum((d - t) * 14, 1) * .25
def dhol(lo): t = tt(.3); return np.tanh(1.6 * np.sin(2 * np.pi * ((78 if lo else 250) * t + .6 * np.exp(-t * 30))) * np.exp(-t * (12 if lo else 26)) + .3 * flt(noise(len(t)), 500, 5000) * np.exp(-t * 80))
w0 = S0["wedA"]; m0 = None
for q, m, d in ((0, 74, .3), (.27, 76, .28), (.53, 77, .28), (.8, 81, .42), (1.2, 79, .25), (1.45, 77, .27), (1.7, 76, .24), (1.93, 77, .30)): q + w0 < S0['wedB'] + .6 and place(sfx, reed(m, d, m0), w0 + q, .42, .1); m0 = m
for i in range(15): w0 + i * .1335 < S0['wedB'] + .68 and place(sfx, dhol(i % 4 in (0, 3)), w0 + i * .1335 + .01, .42 if i % 4 == 0 else .27, -.2)
t = tt(.35); place(sfx, reed(77, .35) * np.linspace(1, .2, len(tt(.35))), S0['wedB'] + .62, .3, .1)
# landing: touchdown thump, hop, long hiss of snow, last settling tick
L = S0["land"]; t = tt(.6); th = np.tanh(2 * np.sin(2 * np.pi * (44 * t + 1.2 * np.exp(-t * 18))) * np.exp(-t * 9) + flt(noise(len(t)), 80, 900) * np.exp(-t * 16)); place(sfx, th, S0["ctouch"] + .3, 1.15); place(sfx, th, S0["ctouch"] + .75, .5); place(sfx, th, L + .45, .55); place(sfx, th, L + 1.05, .35)
for q in (.36, .52, .80, 1.10): t = tt(.25); place(sfx, np.tanh(2.5 * (flt(noise(len(t)), 90, 1800) * np.exp(-t * 26) + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 18))), S0["cprop"] + q, .75, .1)
h = norm(flt(noise(), 500, 7000)) * env((0, 0), (S0["ctouch"] + .29, 0), (S0["ctouch"] + .38, .8), (L + .55, .75), (L + 1.6, .55), (L + 3.3, .05), (L + 3.6, 0), (END, 0)) * wob(14, .25); h2 = norm(flt(noise(), 90, 500)) * env((0, 0), (S0["ctouch"] + .29, 0), (S0["ctouch"] + .4, .6), (L + .6, .6), (L + 3.2, .06), (L + 3.5, 0), (END, 0)); sfx += np.stack([h + h2, np.roll(h, 900) + h2]) * .6
# ------------------------------------------------------------------ score: D minor drive, 132 bpm sixteenths, gated by the story
def taiko(f=58, d=.7): t = tt(d); return np.tanh(1.5 * (np.sin(2 * np.pi * (f * t + f * .045 * (1 - np.exp(-t * 28)))) * np.exp(-t * 6.5) + .5 * flt(noise(len(t)), 150, 1800) * np.exp(-t * 45)))
def tick(): t = tt(.05); return flt(noise(len(t)), 5000, 13000) * np.exp(-t * 110)
def saw(f, t): return sum(2 * ((f * 2 ** (c / 12) * t + G.random()) % 1) - 1 for c in (-.09, -.04, 0, .05, .1)) / 5
def spic(m, g): t = tt(.2); return flt(saw(hz(m), t) * np.minimum(t * 160, 1) * np.exp(-t * 15), 90, 1500 + 2300 * g)
def chord(ms, d, cut, att=.05, rel=.25): t = tt(d); return flt(sum(saw(hz(m), t) for m in ms) / len(ms) * np.minimum(t / att, 1) * np.minimum((d - t) / rel, 1), 45, cut)
def braam(d=1.6): t = tt(d); return np.tanh(1.8 * flt(saw(hz(26), t) + .8 * saw(hz(38), t) + .5 * saw(hz(45), t), 35, 850)) * np.minimum(t * 40, 1) * np.exp(-t * 1.7)
def riser(d): t = tt(d); u = t / d; return (flt(noise(len(t)), 900, 7000) * .7 + .22 * np.sin(2 * np.pi * np.cumsum(300 * 9 ** u) / SR)) * u ** 2.4 * np.minimum((d - t) / .02, 1)
# cloth crack on the washing lines, radio crackle
for q in np.arange(1., 2.1, .09): t = tt(.12); place(sfx, flt(noise(len(t)), 300, 3500) * np.exp(-t * 34), S0['wash'] + q + G.uniform(0, .05), .45 * np.exp(-1.4 * (q - 1)), G.uniform(-.5, .5))
for a, d in ((.15, .10), (2.9, .14)) if LEN['radio'] else (): t = tt(d); a = max(B['radio'] + .03, min(S0['radio'] + a, B['radio'] + LEN['radio'] - d - .05)); place(sfx, flt(noise(len(t)), 900, 3000) * .8, a, .30)
def drive(a, b, roots, L):
    s16 = .1136; i = 0; t = a
    while t < b - .05:
        r = roots[(i // 16) % len(roots)]; ac = 1.25 if i % 4 == 0 else .75; place(strs, spic(r + 12 + (0, 0, 12, 0, 0, 7, 0, 12, 0, 0, 13, 0, 12, 0, 7, 3)[i % 16], L), t, L * ac * .85, -.35); place(drums, tick(), t, .3 * L, .3)
        if i % 16 in (0, 3, 6, 10, 13): place(drums, taiko(), t, L * (1. if i % 16 == 0 else .7))
        if i % 16 == 0: place(strs, chord([r, r + 7, r + 12, r + 15], min(16 * s16, b - t) + .1, 900, .05, .1), t, .7 * L)
        i += 1; t = a + i * s16
E0 = [e[3] for e in E_]; F_ = B["form"]
def pad(ms, a, d, g, cut=800, att=.4, rel=.8): place(strs, chord(ms, d, cut, min(att, d * .4), min(rel, d * .5)), a, g)
place(sfx, np.tanh(flt(noise(int(.5 * SR)), 90, 2200) * np.exp(-tt(.5) * 11) * 1.4), .02, .7)
place(fx, braam(), 0, .9); place(drums, taiko(44, 1.4), .02, 1.1)
drive(F_, B["cprop"], [38, 38, 34, 36, 38, 41, 34, 36], .62); drive(S0["cprop"] + .4, B["happy"], [39, 40], .95); LEN["happy"] and pad([38, 45, 50, 53], S0["happy"], 2.6, .8); drive(B["cwhirl"], S0["jump"] + .4, [39, 40, 41, 42], 1.1)
pad([50, 57], S0["hush"] + .2, 2.6, .45, 600, .8, 1.2); pad([50, 57, 62, 65], B["chute"] + .05, 2.6, .8, 700); drive(B["level"], B["cempty"], [34, 36], .8); pad([38, 45, 53], B["cempty"], 1.7, .8); LEN["radio"] and pad([34, 41, 50, 53], B["radio"], LEN["radio"] + .1, .75)
for q in np.arange(0, LEN["radio"] - .1, .82): place(drums, taiko(50, .6), B["radio"] + q, .5)
drive(B["roof"], B["wedA"], [38, 34, 36, 38, 39, 38, 34, 36], 1.05); drive(S0["wedB"] + .72, B["teach"], [38, 34, 36, 39], 1.1); pad([46, 50, 53, 57], B["teach"], 1.6, .5); drive(S0["teach"] + .9, B["safe"], [38, 39], 1.05); pad([46, 53, 58, 62], B["safe"], LEN["safe"] + .1, .9, 1100); drive(B["field"], S0["ctouch"] + .3, [38, 41], .95)
place(drums, taiko(44, 1.4), S0["ctouch"] + .3, 1.2); pad([38, 45, 53, 57], S0["land"] + .6, 3.6, .9, 800, .4, 1.6); place(drums, taiko(44, 1.4), S0["land"] + 3.4, .8); pad([38, 50, 57], B["near"], LEN["near"] + .2, .55, 600, .8, 1.); pad([34, 46, 53, 57], B["nobody"], LEN["nobody"] + .2, .7, 750, .8, 1.); place(fx, braam(2.2), S0["nobody"] + min(2.2, LEN["nobody"]), .55)
for i, c in enumerate(([38, 50, 57, 62, 65], [34, 46, 53, 58, 65], [41, 53, 57, 60, 69], [36, 48, 55, 64, 67])): pad(c, B["rise"] + i * LEN["rise"] / 4, LEN["rise"] / 4 + .35, 1.05, 1300, .35, .8); place(drums, taiko(46, 1.4), B["rise"] + i * LEN["rise"] / 4, .8)
for i, m in enumerate((69, 72, 74, 77, 76, 74, 72, 76)): t = tt(1.6); place(strs, sum(np.sin(2 * np.pi * hz(m) * k * t) * a for k, a in ((1, 1.), (2, .35), (3.01, .12))) * np.exp(-t * 2.4) * np.minimum(t * 80, 1) * .4, B["rise"] + i * LEN["rise"] / 8, .5, .2)
for s, o in (("cprop", .4), ("cwhirl", 0), ("jump", .42), ("level", 1.9), ("roof", B["roof"] - S0["roof"]), ("wash", 1.), ("clens", 1.1), ("temple", 1.1), ("wedB", .72), ("school", .2)): LEN[s] and place(fx, braam(), S0[s] + o, .8)
for s, o, d in (("cross", 1.15, 1.2), ("cprop", .4, 1.2), ("jump", .42, 1.6), ("level", 1.9, 1.7), ("wash", 1., .9), ("clens", 1.1, 1.), ("chute", B["chute"] - S0["chute"], 1.2), ("temple", 1.1, 1.2), ("wedB", .72, .7), ("ctouch", .3, 1.4)): LEN[s] and place(fx, riser(d), S0[s] + o - d, .5)
mus = drums * .62 + strs * .85 + fx * .55; t = tt(1.3); ir = np.stack([flt(noise(len(t)), 200, 4500) * np.exp(-t * 4.2) for _ in 'lr']); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); mus = mus + .22 * np.stack([fftconvolve(mus[c], ir[c])[:N] for c in (0, 1)]); sfx = sfx + .10 * np.stack([fftconvolve(sfx[c], ir[c])[:N] for c in (0, 1)])
out = .75 * mus / np.percentile(abs(mus), 99.3) + .85 * sfx / np.percentile(abs(sfx), 99.3); out = np.tanh(1.1 * out) * np.clip((DUR - T) / .35, 0, 1); out *= db(-15.5) / np.sqrt((out ** 2).mean()); out = np.tanh(out) if abs(out).max() > 1 else out
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'alimiter=limit=0.89:level=false', '-c:a', 'pcm_s16le', sys.argv[1]], input=out.T.astype('<f4').tobytes(), check=True); print(round(DUR, 2), S0)
