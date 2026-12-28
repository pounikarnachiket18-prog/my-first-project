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
# --- the aircraft: an old round engine, slow and throaty
rev_ = env((0, .86), (S['c_andes'], .95), (S['d_oasis'], .84), (S['e_pilot'], .78), (S['g_monkey'], .84), (S['g_monkey'] + 1.2, 1.06), (S['h_shock'], .92), (S['k_bird'], .9), (S['m_past'], .8), (S['q_mark'], .84), (END, .90)); ph = 2 * np.pi * np.cumsum(62 * rev_ * (1 + .010 * norm(flt(noise(), None, 7, 1)))) / SR
def eng(): return flt(np.tanh(1.7 * sum(np.sin(k * ph / 2 + q) * a for k, a, q in ((1, .30, 0), (2, 1., .4), (3, .30, 1), (4, .75, 1.2), (5, .2, .3), (6, .46, .2), (8, .30, 2), (10, .18, .7), (14, .10, 1.9)))) * (1 + .22 * np.sin(ph / 4)) + .22 * norm(flt(noise(), 200, 2600)) * (1 + .9 * np.sin(ph)), 42, 3600)
out = cuts(a_town=((0, 1.5), (.8, 1.1), (4.2, .32)), b_side=((0, 1.05),), c_andes=((0, .9), (1.5, .7), (3.4, .42)), d_oasis=((0, .8), (3.4, .35)), f_low=((0, 1.),), g_monkey=((0, .75), (1.3, .9), (4.8, .5)), i_spider=((0, .38),), j_dog=((0, .38),), k_bird=((0, .75), (3.6, .34)), l_condor=((0, .34),), q_mark=((0, .42), (2.8, .55), (5.6, .5)))
cab = cuts(**every("e_pilot h_shock o_shoot", (0, 1.))); e = np.stack([eng(), eng()]); sfx += .15 * (e * out + .95 * np.stack([flt(c, None, 520) for c in e]) * cab)
sfx += .085 * np.stack([norm(flt(noise(), 180, 1500) * np.clip(wob(1.1, .3), .3, 2)) for _ in 'ab']) * cuts(**every("a_town b_side f_low g_monkey k_bird", (0, .85)), **every("c_andes", (0, 1.15)), **every("d_oasis i_spider j_dog l_condor q_mark", (0, .55)), **every("e_pilot h_shock o_shoot", (0, .7)), **every("m_past n_past", (0, .45)))
# --- the people: wind on the plain, footsteps, stones put down on stones
for q in np.arange(S['m_past'] + .15, S['o_shoot'] - .9, .13):
    a = G.uniform(.4, 1) * (1 if q < S['n_past'] + .8 else .45); t = tt(.09); hard = G.random() < .35; f = G.uniform(900, 2300); place(sfx, norm(flt(noise(len(t)), 500, 5200)) * np.exp(-t * 60) * .5 + (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 1.73 * t)) * np.exp(-t * 90) * hard, q + G.uniform(0, .1), .055 * a, G.uniform(-.8, .8))
def shutter(t0, g=1.):
    for d, a, lo, hi, k in ((0, 1., 900, 7000, 170), (.018, .6, 2400, 11000, 260), (.075, .8, 700, 5200, 150)): t = tt(.06); place(sfx, norm(flt(noise(len(t)), lo, hi)) * np.exp(-t * k), t0 + d, .30 * g * a, .05)
shutter(S['o_shoot'] + 1.0, .8); shutter(S['photo'], 1.3)
t = tt(.34); place(sfx, norm(flt(noise(len(t)), 500, 3800)) * np.sin(np.pi * np.minimum(t / .34, 1)) ** 2, S['h_shock'] + .12, .10)
def flute(L, a, u, g):
    """a breathy pan pipe."""
    for m, d in L:
        t = tt(d * u * 1.25); v = np.minimum(t * 16, 1) * np.clip((t[-1] - t) * 5, 0, 1); p = 2 * np.pi * hz(m) * t + .10 * np.sin(2 * np.pi * 5.1 * t) * np.clip(t * 2 - .4, 0, 1); m and place(mus, v * (np.sin(p) + .22 * np.sin(2 * p) + .30 * np.sin(3 * p) * np.exp(-t * 5)) + .20 * v * norm(flt(noise(len(t)), hz(m) * .9, hz(m) * 3.2)) * (.5 + 1.6 * np.exp(-t * 18)), a, g, -.15); a += d * u
A = S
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
# the mountains: open and wide, a pan pipe over strings
a = 0; [strings(m, x, y, g, 4200, .4, .6) for m, x, y, g in (((38, 50, 57, 62, 66, 69), .0, 3.4, .046), ((43, 50, 55, 59, 62, 67, 71), 3.4, 6.8, .052), ((45, 52, 57, 61, 64, 69), 6.8, 10.2, .054), ((47, 54, 59, 62, 66), 10.2, A['e_pilot'], .044))]; boom(.05, .7); boom(A['c_andes'], .8); boom(A['d_oasis'], .5); flute([(69, 1), (71, .5), (74, 1.5), (73, .5), (71, .5), (69, 2), (66, 1), (69, 1), (71, 1), (74, 1), (76, 1), (78, 2), (76, 1), (74, 1), (71, 2), (69, 2)], .25, .66, .085); pul(.0, A['e_pilot'], 38, .13, .16, .33); shaker(0, A['e_pilot'], .165, .017); [tom(k * .66, .24, (70, 92, 70, 110)[k % 4], (-.4, .4)[k % 2]) for k in range(int(A['e_pilot'] / .66))]
# something is down there
strings((38, 45), A['e_pilot'], A['g_monkey'] + 1., .040, 800, .5); strings((74, 75), A['e_pilot'] + .4, A['g_monkey'] + .8, .010, 5000, 1.2, .1, trem=.6); boom(A['e_pilot'] + .95, .7); riser(A['f_low'] + .6, A['g_monkey'] + 1.9, .34); pul(A['f_low'], A['g_monkey'] + 1.8, 38, .12, .26, .22)
# the lines turn into pictures
r = A['g_monkey'] + 1.95; boom(r, 1.2); [strings(m, x, y, .058, 4600, .25, .5) for m, x, y in (((38, 50, 57, 62, 66, 69, 74), r, A['h_shock']), ((34, 46, 53, 58, 65), A['h_shock'], A['i_spider']), ((43, 55, 59, 62, 67, 74), A['i_spider'], A['j_dog']), ((45, 52, 57, 61, 64, 69), A['j_dog'], A['k_bird']), ((38, 50, 57, 62, 66, 69, 74), A['k_bird'], A['l_condor']), ((43, 50, 55, 59, 62, 67, 71), A['l_condor'], A['m_past']))]; horn((38, 45, 50, 57), r, 2.8, .11, 1500); boom(A['h_shock'], .8); [boom(A[n], .75) for n in ('i_spider', 'j_dog', 'k_bird', 'l_condor')]; shaker(r, A['m_past'], .165, .019); pul(r, A['m_past'], 38, .16, .22, .165); [tom(r + k * .33, .26, (70, 92, 70, 110)[k % 4], (-.4, .4)[k % 2]) for k in range(int((A['m_past'] - r) / .33))]; flute([(74, 1), (76, 1), (78, 2), (0, 2.8), (81, 1), (78, 1), (76, 1), (74, 1), (78, 1), (81, 1), (83, 2), (81, 1), (78, 1)], r, .72, .08); riser(A['m_past'] - .9, A['m_past'], .2)
# two thousand years ago: drum, pipe, a drone
strings((38, 45, 50), A['m_past'], A['o_shoot'], .036, 1200, .6); [tom(A['m_past'] + k * .66 + o, .34 * g, 62) for k in range(9) for o, g in ((0, 1), (.33, .4), (.495, .5)) if A['m_past'] + k * .66 + o < A['o_shoot'] - .1]; flute([(62, 1), (65, .5), (67, 1.5), (69, 1), (67, .5), (65, .5), (62, 2), (60, .5), (62, 2)], A['m_past'] + .2, .60, .10); riser(A['n_past'] + 1.4, A['o_shoot'], .26)
strings((38, 45, 50, 57), A['o_shoot'], A['photo'], .040, 1500, .3, .1); riser(A['o_shoot'] + .3, A['photo'], .34)
# the photograph, then home
boom(A['photo'], 1.25); strings((38, 50, 57, 62, 69), A['photo'] + .1, A['q_mark'], .044, 2600, .8); strings((81, 86), A['photo'] + .5, A['q_mark'], .010, 7000, 1.); flute([(69, 1), (74, 1), (76, 1), (78, 2.4)], A['photo'] + .5, .6, .07)
q = A['q_mark']; boom(q, .95); [strings(m, x, y, .058, 4600, .3, .9) for m, x, y in (((43, 50, 55, 59, 62, 67, 71), q, q + 1.6), ((45, 52, 57, 61, 64, 69, 73), q + 1.6, q + 3.1), ((38, 50, 57, 62, 66, 69, 74), q + 3.1, END))]; horn((38, 45, 50, 57), q + 3.1, 2.4, .11, 1500); shaker(q, q + 3.2, .165, .019); pul(q, q + 3.2, 38, .16, .24, .165); [tom(q + k * .33, .28, (70, 92, 70, 110)[k % 4], (-.4, .4)[k % 2]) for k in range(10)]; flute([(74, 1), (76, 1), (78, 1), (81, 1.4), (78, .6), (74, 3)], q + .1, .56, .085); boom(q + 3.1, 1.1)
def rev(x, d, g): n = int(d * SR); t = np.arange(n) / SR; return np.stack([fftconvolve(c, flt(noise(n), 150, 6000) * np.exp(-t * 6.9 / d))[:N] for c in x]) * g / np.sqrt(SR * d) * 2.2
mus = mus * 1.25 + rev(mus, 2.4, .5); hits += rev(hits, 1.8, .22); sfx += rev(sfx, 1.1, .10); fade = env((0, 1), (END - .7, 1), (END, 0)) * np.minimum(T / .15, 1); hits *= fade; mus *= fade; sfx *= fade; mix = .95 * sfx + .95 * mus + .60 * hits
if len(sys.argv) > 2: [np.save(f"{sys.argv[2]}_{n}.npy", x.astype(np.float32)) for n, x in (('sfx', .95 * sfx), ('mus', .95 * mus + .60 * hits))]
mix = np.tanh(mix / np.percentile(np.abs(mix), 99.8) * 1.15) * .89; wavfile.write(sys.argv[1], SR, (mix.T * 32767).astype(np.int16)); m = mix.mean(0); lv = lambda x: [round(20 * np.log10(np.sqrt((x[int(a * SR):int((a + 2) * SR)] ** 2).mean()) + 1e-9)) for a in range(0, int(END), 2)]; print("seconds", N / SR, "peak", np.abs(mix).max()); print("mix", *lv(m)); print("sfx", *lv(sfx.mean(0))); print("mus", *lv(mus.mean(0)))
