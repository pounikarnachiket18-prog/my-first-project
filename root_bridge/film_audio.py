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
# --- water: the flood's roar, or the clear river; rain; forest
flood = "a_smash c_rain d_swept l_under"; calm = "b_zinda e_tree f_teach g_over h_grow i_knit j_walk k_fifty m_age n_pull"
def roar(): x = noise(); return norm(flt(x, 35, 260) * wob(1.6, .35)) * 1.0 + .55 * norm(flt(noise(), 300, 2400) * wob(3.2, .4)) + .16 * norm(flt(noise(), 2500, 8000) * wob(5., .5))
sfx += .23 * np.stack([norm(roar()) for _ in 'ab']) * cuts(a_smash=((0, 1.25),), c_rain=((0, .55), (3.2, .8)), d_swept=((0, 1.15),), l_under=((0, 1.1),))
sfx += .060 * np.stack([norm(flt(noise(), 1800, 9500) * wob(.8, .15)) for _ in 'ab']) * cuts(a_smash=((0, .8),), c_rain=((0, 1.4),), d_swept=((0, .9),), l_under=((0, .9),))
sfx += .052 * np.stack([norm(flt(noise(), 350, 3200) * wob(2.4, .45)) for _ in 'ab']) * cuts(**every("b_zinda g_over k_fifty n_pull", (0, 1.)), **every("e_tree f_teach j_walk m_age", (0, .5)), **every("h_grow i_knit", (0, .7)))
cic = np.stack([norm(flt(noise(), 4300 + 500 * q, 5600 + 500 * q)) * (.6 + .4 * np.sin(2 * np.pi * (31 + 3 * q) * T)) for q in (0, 1)]); sfx += .010 * cic * cuts(**every(calm, (0, 1.)))
for a0, b0 in [(S[n], S[n] + L_[n]) for n in calm.split()]:                       # birds
    for q in np.arange(a0 + G.uniform(.1, .5), b0 - .4, .75):
        if G.random() < .6: f = G.uniform(2100, 4300); k = G.integers(1, 4); [place(sfx, np.sin(2 * np.pi * (f * tt(.10) + G.uniform(-2500, 3000) * tt(.10) ** 2)) * np.sin(np.pi * tt(.10) / .10) ** 2, q + .13 * i, .020 * G.uniform(.4, 1), G.uniform(-.8, .8)) for i in range(k)]
def crack(t0, g=1., p=0.):
    """bamboo giving way: a sharp split, splinters after it."""
    t = tt(.35); f = G.uniform(380, 900); place(sfx, (norm(flt(noise(len(t)), 700, 9000)) * np.exp(-t * 55) + .8 * np.sin(2 * np.pi * f * t) * np.exp(-t * 34) + .5 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 60)), t0, .30 * g, p); [place(sfx, norm(flt(noise(400), 1200, 9000)) * np.exp(-np.arange(400) / 90), t0 + G.uniform(.03, .3), .10 * g * G.uniform(.3, 1), p + G.uniform(-.3, .3)) for _ in range(7)]
def thud(t0, g=1.): t = tt(.7); place(hits, np.sin(2 * np.pi * (52 * t + 1.4 * (1 - np.exp(-t * 20)))) * np.exp(-t * 6) + .5 * flt(noise(len(t)), 60, 900) * np.exp(-t * 12), t0, g)
a = S['a_smash']; thud(a + .40, 1.15); [crack(a + q, g, p) for q, g, p in ((.12, .7, .2), (.40, 1.2, 0), (.47, 1., -.3), (.66, .8, .4), (.92, .9, -.2), (1.25, .7, .3), (1.6, .6, -.4), (2.1, .5, .1))]
a = S['d_swept']; [crack(a + q, g, p) for q, g, p in ((.3, .45, -.4), (1.1, .4, .3), (1.9, .4, 0))]; thud(a + .3, .5)
def creak(t0, d, f0, g, p=0.):
    """living wood under strain."""
    t = tt(d); f = f0 * (1 + .35 * t / d + .05 * np.sin(2 * np.pi * 7 * t)); tr = (np.sin(2 * np.pi * np.cumsum(f) / SR) > .93).astype(float); x = flt(tr * (1 + .5 * noise(len(t))), 180, 2600); place(sfx, norm(x) * np.sin(np.pi * t / d) ** .7, t0, g, p)
for q in np.arange(S['h_grow'] + .2, S['i_knit'] + 2.0, .42): creak(q, G.uniform(.4, .95), G.uniform(38, 95), .026 * (1 + .8 * (q > S['h_grow'] + 2)), G.uniform(-.7, .7))
[creak(S['l_under'] + q, .8, 46, .030, p) for q, p in ((.3, -.4), (1.5, .3), (2.3, 0))]
for q in np.arange(S['f_teach'] + .1, S['h_grow'] - .15, .36): t = tt(.28); place(sfx, norm(flt(noise(len(t)), 500, 3600)) * np.sin(np.pi * t / .28) ** 2 * (1 + .6 * np.sin(2 * np.pi * 43 * t)), q + G.uniform(0, .1), .020, G.uniform(-.4, .4))
for n, dn, g in (("b_zinda", .30, .5), ("j_walk", .19, 1.), ("k_fifty", .10, .9), ("m_age", .32, .8), ("n_pull", .3, .3)):
    for q in np.arange(S[n] + .05, S[n] + L_[n] - .15, dn): t = tt(.12); place(sfx, norm(flt(noise(len(t)), 90, 900)) * np.exp(-t * 42) + .4 * np.sin(2 * np.pi * G.uniform(130, 210) * t) * np.exp(-t * 40), q + G.uniform(0, .08), .060 * g * G.uniform(.5, 1), G.uniform(-.5, .5))
# ================= score
def flute(L, a, u, g):
    """a breathy pan pipe."""
    for m, d in L:
        t = tt(d * u * 1.25); v = np.minimum(t * 16, 1) * np.clip((t[-1] - t) * 5, 0, 1); p = 2 * np.pi * hz(m) * t + .10 * np.sin(2 * np.pi * 5.1 * t) * np.clip(t * 2 - .4, 0, 1); m and place(mus, v * (np.sin(p) + .22 * np.sin(2 * p) + .30 * np.sin(3 * p) * np.exp(-t * 5)) + .20 * v * norm(flt(noise(len(t)), hz(m) * .9, hz(m) * 3.2)) * (.5 + 1.6 * np.exp(-t * 18)), a, g, -.15); a += d * u
A = S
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
a = A['a_smash']; b = A['b_zinda']; c = A['c_rain']; e = A['e_tree']; h = A['h_grow']; j = A['j_walk']; l = A['l_under']; m_ = A['m_age']; n = A['n_pull']
# the flood: low, tense, drums straight away
strings((38, 45), 0, b, .050, 700, .1, .2); [tom(q, .55 if i % 4 == 0 else .3, (62, 88)[i % 4 == 3], (-.3, .3)[i % 2]) for i, q in enumerate(np.arange(0, b - .3, .29))]; riser(1.2, b, .30)
# it is alive
boom(b, 1.25); strings((38, 50, 57, 62, 66, 69, 74), b, c, .056, 4400, .2, .6); horn((38, 45, 50, 57), b, 2.5, .10, 1500); flute([(74, 1), (78, 1), (81, 2)], b + .35, .5, .09)
# every monsoon
strings((35, 42, 50), c, e, .044, 900, .4, .4); pul(c, e - .2, 35, .10, .22, .25); [tom(q, .34, 60) for q in np.arange(c, e - .1, 1.)]; strings((74, 78), c + .5, e, .008, 5000, 1., .3, trem=.6); riser(A['d_swept'] + 1.2, e, .28)
# they grow one instead: flute and plucked strings
def pluck(m, t0, g, p=0.): t = tt(1.1); f = hz(m); place(mus, sum(np.sin(2 * np.pi * f * k * t * (1 + .0004 * k * k)) * np.exp(-t * (3 + 1.6 * k)) / k for k in range(1, 9)) * np.minimum(t * 600, 1), t0, g, p)
boom(e, .7); [strings(m, x, y, .036, 2600, .5, .6) for m, x, y in (((43, 50, 55, 59, 62), e, A['f_teach']), ((38, 50, 57, 62, 66), A['f_teach'], A['g_over']), ((40, 52, 55, 59, 64), A['g_over'], h))]; flute([(74, 1), (76, .5), (78, 1.5), (76, .5), (74, .5), (71, 2), (69, 1), (71, 1), (74, 1), (71, 1), (69, 2), (67, 1), (69, 2)], e + .2, .56, .080)
for i, q in enumerate(np.arange(e + .1, h - .1, .28)): pluck((62, 66, 69, 74, 69, 66)[i % 6] + (0 if q < A['g_over'] else 2), q, .050, (-.4, .4)[i % 2])
# twenty years: it climbs all the way to the finished bridge
seq = (((38, 50, 57, 62), 0), ((43, 50, 55, 59, 62), 1.5), ((40, 52, 59, 64, 67), 3.), ((45, 52, 57, 61, 64, 69), 4.5)); [strings(m, h + x, h + x + 1.5, .034 + .007 * i, 1800 + 900 * i, .3, .5) for i, (m, x) in enumerate(seq)]; pul(h, j - .1, 38, .08, .30, .25)
for i, q in enumerate(np.arange(h, j - .1, .1875)): pluck((62, 66, 69, 74, 78, 74, 69, 66)[i % 8] + (0, 5, 2, 7)[min(int((q - h) / 1.5), 3)] * (i % 2), q, .034 + .030 * (q - h) / (j - h), (-.5, .5)[i % 2])
[tom(q, .10 + .26 * (q - h) / (j - h), (70, 92)[i % 2], (-.4, .4)[i % 2]) for i, q in enumerate(np.arange(h + 1.5, j, .375))]; strings((45, 57, 61, 64, 69, 73), A['i_knit'], j, .046, 4200, .3, .2); riser(h + 3.5, j, .32)
# people cross
boom(j, 1.25); [strings(m, x, y, .056, 4600, .2, .5) for m, x, y in (((38, 50, 57, 62, 66, 69, 74), j, j + 1.6), ((43, 50, 55, 59, 62, 67, 71), j + 1.6, A['k_fifty']), ((45, 52, 57, 61, 64, 69, 73), A['k_fifty'], A['k_fifty'] + 1.5), ((47, 54, 59, 62, 66, 71), A['k_fifty'] + 1.5, l))]; horn((38, 45, 50, 57), j, 2.8, .10, 1500); flute([(78, 1), (81, 1), (83, 1), (81, 1), (78, 1), (76, 1), (74, 2), (76, 1), (78, 1), (76, 2)], j + .2, .5, .085); shaker(j, l, .1875, .018); [tom(q, (.42, .2, .3, .2)[i % 4], (66, 92, 78, 110)[i % 4], (-.4, .4)[i % 2]) for i, q in enumerate(np.arange(j, l - .05, .375))]
# the flood comes back and the bridge does not move
strings((35, 42, 47, 54), l, m_, .050, 1000, .2, .4); [tom(q, .5 if i % 4 == 0 else .26, 58) for i, q in enumerate(np.arange(l, m_ - .1, .29))]; horn((35, 42, 47), l + 1.2, 2., .10, 1200); riser(l + 1.6, m_, .22)
strings((43, 50, 55, 59, 62, 67), m_, n, .044, 3000, .4, .6); flute([(71, 1), (74, 1), (78, 2)], m_ + .3, .55, .08); [pluck((62, 67, 71, 74)[i % 4], q, .05, (-.4, .4)[i % 2]) for i, q in enumerate(np.arange(m_, n, .28))]
# the whole valley
boom(n, 1.2); [strings(m, x, y, .060, 4800, .25, .9) for m, x, y in (((38, 50, 57, 62, 66, 69, 74), n, n + 1.6), ((43, 50, 55, 59, 62, 67, 71, 79), n + 1.6, n + 3.), ((38, 50, 57, 62, 66, 69, 74, 78), n + 3., END))]; horn((38, 45, 50, 57), n, 2.6, .11, 1500); horn((50, 57, 62, 66), n + 3., 2.1, .10, 1700); shaker(n, n + 3., .1875, .017); [tom(q, (.42, .2, .3, .2)[i % 4], (66, 92, 78, 110)[i % 4], (-.4, .4)[i % 2]) for i, q in enumerate(np.arange(n, n + 3.1, .375))]; flute([(78, 1), (81, 1), (83, 1), (86, 1.5), (83, .5), (81, 4)], n + .2, .56, .09)
def rev(x, d, g): n = int(d * SR); t = np.arange(n) / SR; return np.stack([fftconvolve(c, flt(noise(n), 150, 6000) * np.exp(-t * 6.9 / d))[:N] for c in x]) * g / np.sqrt(SR * d) * 2.2
mus = mus * 1.25 + rev(mus, 2.4, .5); hits += rev(hits, 1.8, .22); sfx += rev(sfx, 1.1, .10); fade = env((0, 1), (END - .7, 1), (END, 0)) * np.minimum(T / .15, 1); hits *= fade; mus *= fade; sfx *= fade; mix = .95 * sfx + .95 * mus + .60 * hits
if len(sys.argv) > 2: [np.save(f"{sys.argv[2]}_{n}.npy", x.astype(np.float32)) for n, x in (('sfx', .95 * sfx), ('mus', .95 * mus + .60 * hits))]
mix = np.tanh(mix / np.percentile(np.abs(mix), 99.8) * 1.15) * .89; wavfile.write(sys.argv[1], SR, (mix.T * 32767).astype(np.int16)); m = mix.mean(0); lv = lambda x: [round(20 * np.log10(np.sqrt((x[int(a * SR):int((a + 2) * SR)] ** 2).mean()) + 1e-9)) for a in range(0, int(END), 2)]; print("seconds", N / SR, "peak", np.abs(mix).max()); print("mix", *lv(m)); print("sfx", *lv(sfx.mean(0))); print("mus", *lv(mus.mean(0)))
