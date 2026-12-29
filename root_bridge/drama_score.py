"""The dramatic score for the voiced cut: drums, horn blasts, driving strings, choir. Runs inside make_voiced_audio.py's namespace and replaces its music."""
mus[:] = 0; hits[:] = 0; GD = np.random.default_rng(12); dm = np.zeros((2, N)); ch = np.zeros((2, N)); st = np.zeros((2, N)); br = np.zeros((2, N))
def saws(f, n, k=5, cents=9., vib=0.):
    t = np.arange(n) / SR; o = np.zeros((2, n))
    for i in range(k):
        g = f * 2 ** (GD.normal(0, cents) / 1200); ph = g * t + GD.random() + (vib * g / 5.4 * np.sin(2 * np.pi * 5.4 * t + GD.uniform(0, 6)) if vib else 0); x = 2 * (ph % 1) - 1; p = GD.uniform(.15, .85); o += np.stack([x * p, x * (1 - p)])
    return o / k ** .5
def put(bus, x, t0, g=1.): i = int((t0 - SHIFT) * SR); n = min(x.shape[1], N - i); n > 0 and bus.__setitem__((slice(None), slice(i, i + n)), bus[:, i:i + n] + g * x[:, :n])
lpf = lambda x, hi, lo=None: np.stack([flt(c, lo, hi) for c in x])
_sp = {}
def spic(m, t0, g, d=.17, hi=3200):
    """a short bowed note"""
    if (m, d, hi) not in _sp: n = int((d + .12) * SR); t = np.arange(n) / SR; _sp[m, d, hi] = lpf(saws(hz(m), n, 6, 8), hi, 90) * np.minimum(t * 160, 1) * np.exp(-t / d * 2.4)
    put(st, _sp[m, d, hi], t0, g)
def ost(a, b, chords, step=.15, g0=.06, g1=.06, pat=(0, 0, 1, 0, 2, 0, 1, 0), bar=None, oct_=0):
    """the driving figure: (root, third, fifth) sets, one per bar"""
    q = np.arange(a, b - .02, step); bar = bar or len(pat)
    for i, x in enumerate(q): c = chords[(i // bar) % len(chords)]; m = c[pat[i % len(pat)] % len(c)] + oct_; acc = 1.35 if i % 4 == 0 else .85; g = (g0 + (g1 - g0) * (x - a) / (b - a)) * acc; spic(m, x, g); spic(m - 12, x, g * .8, hi=1600)
def pad(ms, a, b, g, hi=1500, at=.35, rl=.5, trem=0.):
    n = int((b - a + rl) * SR); t = np.arange(n) / SR; e = np.minimum(t / at, 1) * np.clip((b - a + rl - t) / rl, 0, 1) * (1 - trem * (.5 + .5 * np.sin(2 * np.pi * 12 * t))); put(st, lpf(sum(saws(hz(m), n, 5, 7, .004) for m in ms), hi, 60) / len(ms) ** .5 * e, a, g)
def choir(ms, a, b, g, at=.25, rl=.8):
    n = int((b - a + rl) * SR); t = np.arange(n) / SR; x = sum(saws(hz(m), n, 7, 12, .007) for m in ms) / len(ms) ** .5; y = sum(k * np.stack([sosfilt(butter(2, (f * .86, f * 1.16), 'bp', fs=SR, output='sos'), c) for c in x]) for f, k in ((700, 1.), (1150, .55), (2700, .22), (300, .35))); put(ch, y * np.minimum(t / at, 1) * np.clip((b - a + rl - t) / rl, 0, 1), a, g)
def horns(ms, a, d, g, hi=1400):
    n = int((d + .25) * SR); t = np.arange(n) / SR; x = np.tanh(1.3 * lpf(sum(saws(hz(m), n, 4, 5, .003) for m in ms) / len(ms) ** .5, hi, 55)); put(br, x * np.minimum(t * 14, 1) * np.clip((d + .25 - t) / .25, 0, 1) * (.75 + .25 * np.exp(-t * 3)), a, g)
def theme(L, a, u, g, oct_=0):
    for m, d in L: m and horns((m + oct_, m + oct_ - 12), a, d * u * .97, g); a += d * u
def braam(m, a, g, d=2.2):
    n = int(d * SR); t = np.arange(n) / SR; x = sum(saws(hz(q), n, 6, 14) for q in (m, m + 7, m + 12, m - 12)); lo, hi_ = lpf(x, 260), lpf(x, 1500, 200); e = np.minimum(t * 22, 1) * np.exp(-t * 1.5); put(br, np.tanh(1.6 * (lo + hi_ * np.exp(-t * 2.2) * .9)) * e * np.clip((d - t) * 4, 0, 1), a, g)
_dr = {}
def drum(kind, t0, g, p=0.):
    k = (kind, GD.integers(3))
    if k not in _dr:
        f, dc, nz, L = dict(big=(48, 3.6, .55, 1.5), mid=(74, 6.5, .45, .8), hi=(118, 11, .5, .45), rim=(330, 45, 1.1, .15))[kind]; f *= GD.uniform(.95, 1.05); t = tt(L); _dr[k] = np.tanh(1.5 * np.sin(2 * np.pi * (f * t + f / 26 * (1 - np.exp(-t * 30)))) * np.exp(-t * dc)) + nz * flt(GD.standard_normal(len(t)), 150, 3200) * np.exp(-t * 38) + .25 * flt(GD.standard_normal(len(t)), 60, 500) * np.exp(-t * 9)
    x = _dr[k]; a = (p + 1) * np.pi / 4; put(dm, np.stack([x * np.cos(a), x * np.sin(a)]) * 1.41, t0, g * GD.uniform(.92, 1.06))
def war(a, b, g=1., step=.15, dense=True):
    """the drum line: one bar of sixteen"""
    P = "B..mh.m.B.mhm.hh" if dense else "B.....m.B...m..."
    for i, x in enumerate(np.arange(a, b - .02, step)):
        c = P[i % 16]; c == 'B' and (drum('big', x, .85 * g), drum('mid', x, .4 * g, .3)); c == 'm' and drum('mid', x, .50 * g, (-.4, .4)[i % 2]); c == 'h' and drum('hi', x, .34 * g, (-.6, .6)[i % 2]); dense and drum('rim', x, .05 * g * (1.6 if i % 4 == 2 else 1), .7)
def roll(a, b, g): [drum('mid' if i % 2 else 'hi', x, g * (.15 + .85 * ((x - a) / (b - a)) ** 1.6), (-.4, .4)[i % 2]) for i, x in enumerate(np.arange(a, b - .02, .075))]
def slam(t0, g=1.):
    t = tt(4.); s = np.sin(2 * np.pi * (34 * t + 2.2 * (1 - np.exp(-t * 11)))) * np.exp(-t * 1.5); c = flt(GD.standard_normal(len(t)), 1800, 14000) * np.exp(-t * 2.4) * .10; put(dm, np.stack([np.tanh(1.7 * s) + c, np.tanh(1.7 * s) + np.roll(c, 700)]), t0, .85 * g); drum('big', t0, 1.05 * g); drum('mid', t0 + .012, .7 * g)
def rise(a, b, g):
    n = int((b - a) * SR); u = np.arange(n) / n; x = GD.standard_normal(n); y = sum(flt(x, 250 * 2 ** k, 500 * 2 ** k) * np.clip(1 - np.abs(u * 4.5 - k), 0, 1) for k in range(5)); f = 110 * 2 ** (u * 2); z = np.sin(2 * np.pi * np.cumsum(f) / SR) * .5 + np.sin(2 * np.pi * np.cumsum(f * 1.498) / SR) * .35; put(st, np.stack([y, np.roll(y, 300)]) * u ** 2 + (z * u ** 2.4)[None] * .55, a, g)
Dm, Bb, F_, C_, Gm, A_, D_, G_ = (50, 53, 57, 62), (46, 50, 53, 58), (53, 57, 60, 65), (48, 52, 55, 60), (43, 46, 50, 55), (45, 49, 52, 57), (50, 54, 57, 62), (43, 47, 50, 55); up12 = lambda c: tuple(q + 12 for q in c)
# 0 the dive: straight in, and it only gets faster
from fast_open import D as EARLIER
SHIFT = 0.
slam(0, 1.1); braam(38, 0., .32); pad((38, 45), 0, 3.15, .16, 700, .05, .1); ost(.15, 3.2, (Dm, Dm, Bb, A_), .15, .07, .16, bar=5); [drum('big', x, .45 + .07 * i) for i, x in enumerate(np.arange(.6, 2.6, .45))]; braam(34, 1.6, .24, 1.6); roll(2.3, 3.18, .65); rise(1.5, 3.2, .34)
# "zinda hai!" - then everything stops on "kaise?"
slam(3.2, 1.3); braam(38, 3.2, .34, 1.1); choir((62, 65, 69, 74), 3.2, 3.95, .58, .05, .25); pad(up12(Dm), 3.2, 3.95, .20, 4200, .05, .2); drum('big', 4.12, .6); pad((69, 70), 4.12, 4.74, .045, 5000, .2, .1, .7); rise(4.1, 4.76, .22)
SHIFT = EARLIER                                                                   # from here the times are those of the first recording
# the flood
slam(7.4, 1.); braam(38, 7.4, .26); war(7.4, 15.1, .85); ost(7.4, 15.1, (Dm, Dm, Bb, Gm, Dm, Bb, A_), .15, .085, .14, bar=16); pad((38, 45, 50), 7.4, 11.7, .13, 900); [horns(c, x, 1.0, .16) for x, c in ((8.6, (50, 57)), (9.8, (46, 53)), (11., (45, 52)))]; choir((57, 62, 65), 9.8, 11.7, .32); rise(10.4, 11.7, .24)
slam(12.05, 1.25); braam(34, 12.05, .34); choir((58, 62, 65, 70), 12.05, 13.6, .50, .1); slam(13.6, .9); braam(33, 13.6, .30); choir((57, 61, 64, 69), 13.6, 15.0, .55, .1, .3); roll(14.4, 15.2, .5)
# they grow one: breath, then hope that keeps climbing
drum('big', 15.25, .7); pad((38, 50, 57, 62), 15.25, 17.5, .13, 1500, .4); choir((62, 69), 15.6, 17.4, .20, .7, .3); rise(16.4, 17.53, .22)
slam(17.56, 1.1); choir((62, 66, 69, 74), 17.56, 18.8, .50, .06, .6); ost(17.7, 24.3, (D_, D_, G_, Bb, F_, C_), .15, .055, .12, bar=8); war(18.9, 24.2, .42, dense=False)
[pad(c, a, b, .14, 2000 + 400 * i) for i, (c, a, b) in enumerate((((50, 57, 62, 66), 17.56, 19.6), ((43, 50, 59, 62), 19.6, 21.), ((46, 53, 58, 62), 21., 22.4), ((48, 55, 60, 64), 22.4, 24.3)))]; theme([(62, 2), (64, 1), (66, 1), (69, 3), (67, 1), (66, 1), (64, 1), (62, 2)], 18.9, .45, .13); choir((60, 64, 67, 72), 22.7, 24.3, .40, .4, .15); roll(23.5, 24.35, .5); rise(23.2, 24.38, .24)
# only one thing: wait. a heartbeat
slam(24.4, .7); [drum('big', x, g) for x, g in ((24.98, .34), (25.16, .22), (25.78, .38), (25.96, .25))]; pad((38, 45), 24.4, 28.2, .10, 500, .2)
# the years: each lands harder than the last
ost(26.4, 31.95, (Dm, Dm, Bb, Bb, F_, F_, C_, C_), .15, .045, .19, bar=5); [drum('big' if i % 4 == 0 else 'mid', x, .18 + .055 * i ** .9, (-.3, .3)[i % 2]) for i, x in enumerate(np.arange(26.4, 31.2, .3))]
for t0, g, c, bm in ((28.30, .75, (62, 65, 69), 38), (29.38, .95, (62, 65, 70), 34), (30.50, 1.1, (65, 69, 72), 41), (31.14, 1.3, (64, 67, 72, 76), 36)): slam(t0, g); braam(bm, t0, .20 + .10 * g, 1.2); choir(c, t0, t0 + .7, .30 + .25 * g, .05, .4)
roll(31.2, 31.97, .8); rise(30.4, 31.98, .34)
# the bridge stands: the big theme
slam(32., 1.3); war(32., 38.3, 1.); ost(32., 38.3, (Bb, C_, Dm, F_), .15, .12, .15, bar=8, oct_=12)
for i, (c, b_) in enumerate((((58, 62, 65, 70), 34), ((60, 64, 67, 72), 36), ((62, 65, 69, 74), 38), ((65, 69, 72, 77), 41), ((58, 65, 70, 74), 34))): a0 = 32 + 1.2 * i; a1 = min(a0 + 1.2, 38.35); choir(c, a0, a1, .58, .06, .3); pad(tuple(q - 12 for q in c) + (b_,), a0, a1, .22, 3600, .05, .3); horns((b_, b_ + 12), a0, a1 - a0, .14, 900)
theme([(70, 2), (72, 1), (74, 3), (72, 1), (74, 1), (77, 3), (76, 1), (74, 2), (72, 1), (74, 2)], 32., .37, .19, -12); slam(35.5, .9); slam(36.8, .8)
# ours grow weak
slam(38.4, .8); braam(33, 38.4, .36, 2.6); pad((57, 58, 63), 38.4, 40.9, .085, 2600, .2, .2, .6); pad((33, 39), 38.4, 40.9, .16, 600); [drum('big', x, g) for x, g in ((39.0, .5), (39.6, .6), (40.05, .8), (40.35, .55))]; slam(40.02, .8); rise(39.6, 40.98, .30)
# the flood comes back, and it holds
slam(41., 1.2); braam(38, 41., .28); war(41., 45.5, .95); ost(41., 45.6, (Dm, Bb, F_, C_), .15, .11, .15, bar=8); [(choir(c, 41 + 1.17 * i, 42.17 + 1.17 * i, .42 + .05 * i, .08, .3), pad(tuple(q - 12 for q in c), 41 + 1.17 * i, 42.17 + 1.17 * i, .17, 2600, .05, .3)) for i, c in enumerate(((62, 65, 69), (62, 65, 70), (65, 69, 72), (64, 67, 72, 76)))]; theme([(62, 1.5), (65, 1), (69, 2), (70, 2), (69, 1), (72, 3)], 41.2, .40, .17); roll(44.7, 45.65, .8); rise(44.2, 45.68, .34)
# the whole valley: last statement, then let it ring
slam(45.7, 1.35); braam(38, 45.7, .26); war(45.7, 49.8, .90); ost(45.7, 49.9, (D_, Bb, C_, D_), .15, .12, .16, bar=7, oct_=12)
for c, b_, a0, a1 in (((62, 66, 69, 74), 38, 45.7, 46.75), ((58, 62, 65, 70), 34, 46.75, 47.8), ((60, 64, 67, 72), 36, 47.8, 48.85), ((62, 66, 69, 74), 38, 48.85, 49.9)): choir(c, a0, a1, .58, .06, .3); pad(tuple(q - 12 for q in c) + (b_,), a0, a1, .22, 3600, .05, .3); horns((b_, b_ + 12), a0, a1 - a0, .13, 900)
theme([(69, 1), (74, 2), (73, 1), (70, 1), (72, 1), (74, 1), (76, 2), (74, 2)], 45.7, .38, .18, -12); roll(49.4, 50.1, .7); slam(50.18, 1.4); braam(38, 50.18, .34, 1.1); choir((62, 66, 69, 74, 78), 50.18, 50.7, .7, .03, .5); pad((38, 50, 57, 62, 66), 50.18, 50.7, .26, 4000, .03, .5)
nrm = lambda x: x / (np.sqrt((x ** 2).mean()) + 1e-9)
mus += 1.65 * st + 1.35 * ch + 1.45 * br; hits += .30 * dm; print("strings choir horns drums", [round(float(np.sqrt((x ** 2).mean())), 3) for x in (1.65 * st, 1.35 * ch, 1.45 * br, .30 * dm)])
