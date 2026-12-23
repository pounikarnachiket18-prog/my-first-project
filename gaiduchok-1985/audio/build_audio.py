"""Original score and sound design, fully synthesised (no samples). Reads docs/shots.json so everything follows the cut.
python3 audio/build_audio.py [narration.wav]  -> audio/stems/*.wav, audio/mix.wav"""
import json, os, sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; H = os.path.dirname(os.path.abspath(__file__)); S = {s['id']: (s['t0'], s['t1']) for s in json.load(open(H + '/../docs/shots.json'))}; T = max(b for _, b in S.values()); N = int(T * SR); rng = np.random.default_rng(1985)
stems = {k: np.zeros((N, 2)) for k in ('02_music', '03_environment', '04_foley', '05_vehicles', '06_transitions')}
bp = lambda x, a, b, o=2: sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
lp = lambda x, a, o=2: sosfilt(butter(o, a, 'low', fs=SR, output='sos'), x)
hp = lambda x, a, o=2: sosfilt(butter(o, a, 'high', fs=SR, output='sos'), x)
noise = lambda d: rng.normal(0, 1, int(d * SR)); tm = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def add(st, t, x, g=1., pan=0.):
    i = int(t * SR); x = x[max(0, -i):]; i = max(0, i); n = min(len(x), N - i)
    if n > 0: a = (pan + 1) * np.pi / 4; stems[st][i:i + n] += x[:n, None] * g * np.array([np.cos(a), np.sin(a)]) * 1.414


def env(n, a, r): t = np.arange(n) / SR; d = n / SR; return np.clip(t / max(a, 1e-3), 0, 1) ** 1.5 * np.clip((d - t) / max(r, 1e-3), 0, 1) ** 1.5


def slow(n, k, lo=0., hi=1.): return np.interp(np.arange(n), np.linspace(0, n, max(3, int(n / SR * k) + 2)), rng.uniform(lo, hi, max(3, int(n / SR * k) + 2)))


# ---- instruments
def felt(m, d=5., v=1.):
    """Felt piano: inharmonic partials, soft hammer, a little key noise."""
    t = tm(d); f = hz(m); x = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + .0004 * k * k) * t + k) * np.exp(-t * (.55 + .38 * k) * (f / 220) ** .35) / k ** (2.1 - .4 * v) for k in range(1, 9)); x += .35 * np.sin(2 * np.pi * f * 1.0012 * t) * np.exp(-t * 1.1)
    th = lp(noise(.05), 420) * np.exp(-tm(.05) * 70); x[:len(th)] += th * .55; x[:240] *= np.linspace(0, 1, 240); x[-4800:] *= np.linspace(1, 0, 4800); return x * v * .3


def bow(m, d, v=1., br=1800, vib=5.1):
    """Bowed string: detuned saws with slow vibrato, body filter, bow air."""
    t = tm(d); o = 0; g = np.clip(t / 1.2 - .3, 0, 1)
    for dt in (-.06, 0, .05): ph = 2 * np.pi * np.cumsum(hz(m + dt + .13 * g * np.sin(2 * np.pi * vib * t + dt * 30))) / SR; o = o + sum(np.sin(k * ph) / k for k in range(1, 14))
    return (lp(o, br) + bp(noise(d), 900, 3200)[:len(t)] * .05) * env(len(t), min(.7, d / 3), min(1.1, d / 2)) * v * .1


def pad(ms, d, v=1., cut=900): t = tm(d); x = sum(np.sin(2 * np.pi * hz(m + q) * t + rng.uniform(0, 6)) + .3 * np.sin(4 * np.pi * hz(m + q) * t) for m in ms for q in (-.05, .06)); return lp(x, cut) * env(len(t), min(2.2, d / 3), min(2.5, d / 3)) * (.75 + .25 * slow(len(t), .8)) * v * .045


def glass(m, d=4., v=1.): t = tm(d); f = hz(m); return sum(np.sin(2 * np.pi * f * r * t) * np.exp(-t * q) * a for r, q, a in ((1, .8, 1), (2.76, 1.6, .35), (5.4, 3, .16))) * np.clip(t / .03, 0, 1) * np.clip((d - t) / .5, 0, 1) * v * .14


# ---- score. Theme: D - A - F (three notes), "completed" by E only for him; the last one is withheld in 6 and 7
M = '02_music'; A = lambda k: S[k][0]; Z = lambda k: S[k][1]
add(M, 0, pad((38, 45, 50), Z('1C'), 1.1, 500))
for t, n in ((1.6, 74), (4.6, 69), (7.6, 65)): add(M, t, felt(n, 5, .8), 1, .15)
add(M, A('2A'), pad((38, 45, 53, 57), Z('2C') - A('2A') + 1, 1., 700)); b = 1.5
for i, (n, l) in enumerate(((74, 50), (69, None), (65, 46), (64, None), (62, 43), (65, None), (69, 45), (None, None))):
    t = A('2A') + .3 + i * b
    if t < Z('2C') - .5: n and add(M, t, felt(n, 5, .75), 1, .15); l and add(M, t, felt(l, 6, .5), 1, -.2)
t0, tx = A('3A'), A('3C') + .7                                    # tx: hands part, music stops dead
add(M, t0, pad((62, 69, 74, 76), tx - t0 + .02, .9, 2400))
for i, n in enumerate((77, 81, 86, 81, 77, 88, 86, 81, 89, 93)):
    if t0 + .3 + i * .8 < tx - .2: add(M, t0 + .3 + i * .8, glass(n, 3.4, .55), 1, .5 * (-1) ** i)
r = tm(tx - A('3B')); q = len(r); rise = np.sin(2 * np.pi * np.cumsum(110 * 2 ** (2 * (np.arange(q) / q) ** 1.6)) / SR) * (np.arange(q) / q) ** 2.5; add(M, A('3B'), rise * .12 + bp(noise(q / SR), 500, 5000)[:q] * (np.arange(q) / q) ** 3 * .06)
add(M, A('3D') + .8, bow(50, 4.6, .55, 700)); add(M, A('3D') + 2.2, felt(62, 5, .4), 1, .1)
for k, (ns, d) in {'4A': ((50, 57, 62), 4.2), '4B': ((46, 53, 58), 3.9), '4C': ((41, 53, 57, 60), 4.9), '4D': ((48, 55, 60, 64), 4.8), '4E': ((38, 50, 57, 62, 65), 6.2)}.items(): [add(M, A(k), bow(n, d, .62 if n < 50 else .42, 1200 if k != '4B' else 650), 1, (n - 53) / 18) for n in ns]
for t, n in ((A('4A') + .6, 74), (A('4A') + 2.1, 69), (A('4B') + .8, 65), (A('4C') + .6, 69), (A('4C') + 2.3, 72), (A('4D') + .6, 67), (A('4D') + 2.2, 72), (A('4E') + .7, 74), (A('4E') + 2.2, 69), (A('4E') + 3.7, 65), (A('4E') + 4.7, 64)): add(M, t, felt(n, 5, .55), 1, .2)
add(M, A('5E') - .6, pad((38, 45, 51), Z('5E') - A('5E') + 1.4, 1.1, 420)); add(M, A('5E') + .7, felt(50, 5, .5))
add(M, A('6A'), pad((38, 50), Z('6C') - A('6A') + .3, .8, 420)); t = A('6A') + .5
for n, d in ((74, 2.4), (69, 2.4), (65, 3.4), (69, 2.0)): d = min(d, Z('6C') - t - .1); d > .6 and add(M, t, bow(n, d, .6, 3200), 1, .15); t += d * .93
for t, n in ((A('7A') + 2.6, 74), (A('7B') + 1.0, 69), (A('7C') + .5, 65)): add(M, t, felt(n, 6, .6), 1, .1)
add(M, A('7B'), pad((38, 45, 50), Z('7C') - A('7B') + 1.4, .75, 380))

# ---- environment
V = '03_environment'
def wind(t0, t1, g, lo=150, hi=700, f=.5): n = int((t1 - t0 + 2 * f) * SR); x = bp(noise(n / SR), lo, hi)[:n] * (.35 + .65 * slow(n, .5)) ; [add(V, t0 - f, (x + .4 * bp(noise(n / SR), lo, hi)[:n]) * env(n, f * 1.5, f * 1.5), g, p) for p in (-.6, .6)]
def crow(t, g, p): [add(V, t + i * .42, bp(np.sign(np.sin(2 * np.pi * np.cumsum(520 - 160 * np.linspace(0, 1, int(.26 * SR)) + 40 * rng.normal(0, 1, int(.26 * SR))) / SR)) + noise(.26), 700, 2600) * env(int(.26 * SR), .04, .16), g, p) for i in range(3)]
def birds(t0, t1, g, n):
    for _ in range(n): d = rng.uniform(.06, .14); t = rng.uniform(t0, t1 - .6); f = rng.uniform(2700, 4300); p = rng.uniform(-.8, .8); [add(V, t + i * .13, np.sin(2 * np.pi * np.cumsum(f + 700 * np.sin(np.linspace(0, 3.1, int(d * SR)))) / SR) * env(int(d * SR), .02, .05), g, p) for i in range(rng.integers(2, 5))]
def murmur(t0, t1, g, f=.4):                                    # wordless crowd: formant-shaped noise with syllable rhythm
    n = int((t1 - t0) * SR)
    for v in range(6): fo = rng.uniform(380, 700); x = bp(np.sign(np.sin(2 * np.pi * np.cumsum(rng.uniform(100, 210) * (1 + .08 * slow(n, 3, -1, 1))) / SR)), fo, fo * 2.1) * np.clip(slow(n, 5, -.8, 1), 0, 1) * np.clip(slow(n, .6, -.4, 1), 0, 1); add(V, t0, x * env(n, f, f), g, rng.uniform(-.8, .8))
wind(0, Z('2A'), .20, 140, 600); wind(A('5B'), Z('5D'), .13, 160, 800); wind(A('5E'), Z('5E'), .12, 90, 380); birds(0, Z('2A'), .010, 12); birds(A('5B'), Z('5D'), .010, 10); crow(1.0, .05, -.4); crow(11.2, .03, .6); murmur(A('5D') - .3, Z('5D') + .3, .05); murmur(A('5A'), Z('5A'), .03); murmur(A('4D'), Z('4D'), .028); murmur(A('5E'), Z('5E'), .02)
wind(A('3C') + 2.6, Z('3D') + .4, .42, 170, 900, 1.); wind(A('4B'), Z('4B'), .10, 90, 300); wind(A('4C'), Z('4C'), .10, 150, 700); birds(A('4C'), Z('4C'), .008, 7); wind(A('7B'), Z('7C') + 1.6, .24, 130, 520, .8)
for a, z in ((A('2B'), Z('2C')), (A('4A'), Z('4A')), (A('4D'), Z('4E')), (A('6A'), Z('6C')), (A('7A'), Z('7A'))): n = int((z - a) * SR); add(V, a, lp(noise(z - a), 180)[:n] * env(n, .4, .4), .10)
x = sum(np.sin(2 * np.pi * f * tm(Z('3B') - A('3A'))) for f in (55, 82.6, 110.3)); add(V, A('3A'), x * env(len(x), 1, .5), .025)

# ---- foley
F = '04_foley'
def step(g=1., hard=1.): n = int(.16 * SR); t = np.arange(n) / SR; return (lp(noise(.16), 260) * np.exp(-t * 38) * 1.6 + bp(noise(.16), 1100, 4200) * np.exp(-t * 60) * .5 * hard + np.roll(bp(noise(.16), 1800, 6000) * np.exp(-t * 34), int(.05 * SR)) * .22) * g
def walk(t0, t1, per, g, p0, p1, hard=1.):
    t = t0
    while t < t1: q = (t - t0) / max(.1, t1 - t0); add(F, t, step(rng.uniform(.8, 1.1), hard), g, p0 + (p1 - p0) * q); t += per * rng.uniform(.98, 1.02)
def tick(t0, t1, g, per=.5): [add(F, t0 + i * per, bp(noise(.02), 2200 + 500 * (i % 2), 5200) * np.exp(-tm(.02) * 260), g, .3) for i in range(int((t1 - t0) / per))]
def paper(t, d, g, p=0.): n = int(d * SR); x = bp(noise(d), 1500, 9000)[:n] * np.clip(slow(n, 28, -.7, 1), 0, 1) ** 1.6; add(F, t, x * env(n, d * .2, d * .5), g, p)
walk(A('2A') + .1, Z('2A'), .56, .30, -.05, .0); walk(A('2A') + .3, Z('2A'), .46, .07, .4, .4); [add(F, A('2A') + .5 + i * 1.12, bp(noise(.12), 700, 1500) * env(int(.12 * SR), .04, .07), .035) for i in range(3)]
for i in range(2): t = A('2B') + .25 + i * .42; add(F, t, bp(noise(.22), 2600, 9000) * env(int(.22 * SR), .12, .05) + .5 * np.pad(np.sin(2 * np.pi * 3900 * tm(.05)) * np.exp(-tm(.05) * 90), (int(.17 * SR), 0))[:int(.22 * SR)], .10, -.2)
paper(A('2B') + 1.3, .7, .16, .1); paper(A('2B') + 2.9, .8, .12, .1); tick(A('2B'), Z('2C'), .06); tick(A('7A'), Z('7A'), .07); tick(A('4D'), Z('4D'), .04)
walk(A('3A'), Z('3A'), .475, .10, 0, 0, .4); walk(A('3D') + .2, A('3D') + 1.0, .5, .10, 0, 0, .3); [add(F, A('3D') + 1.2 + i * 1.5, bp(noise(.7), 500, 1700) * env(int(.7 * SR), .3, .35), .06) for i in range(2)]
paper(A('4A') + .2, .5, .10); add(F, A('4A') + 2.0, lp(noise(.12), 500) * np.exp(-tm(.12) * 45), .40, -.4); add(F, A('4B') + .1, bp(noise(3.6), 1800, 7000) * env(int(3.6 * SR), .5, 2.6), .03, .5); add(F, A('4B') + 1.6, np.sin(2 * np.pi * 311 * tm(2)) * np.exp(-tm(2) * 1.8) + np.sin(2 * np.pi * 392 * tm(2)) * np.exp(-tm(2) * 1.8), .012, .7)
for i in range(6): add(F, A('4C') + .3 + i * .62, (np.sin(2 * np.pi * 1450 * tm(.12)) * np.exp(-tm(.12) * 55) + lp(noise(.12), 900) * np.exp(-tm(.12) * 60)), .06, .55)
walk(A('4D') + .3, A('4D') + 1.7, .7, .10, -.4, -.3, .5)
for i in range(5): paper(A('4E') + .2 + i * .87, .4, .09, .1); add(F, A('4E') + .62 + i * .87, lp(noise(.1), 380) * np.exp(-tm(.1) * 50), .30, .3 * (-1) ** i)
add(F, A('5B') + .55, sum(np.sin(2 * np.pi * f * tm(.35)) * np.exp(-tm(.35) * 22) for f in (4100, 5230, 6900)), .02, .1); add(F, A('5B') + .68, sum(np.sin(2 * np.pi * f * tm(.35)) * np.exp(-tm(.35) * 26) for f in (4500, 5900)), .018, .15); paper(A('5B') + 1.7, .5, .10, .1); walk(A('5B') + .3, Z('5B'), .46, .10, -.6, .6); walk(A('5C'), Z('5C'), .56, .10, .1, .1); walk(A('5E'), Z('5E'), .56, .09, -.7, .2)
for t in (0, .14): add(F, A('5D') + .15 + t, sum(np.sin(2 * np.pi * f * tm(1)) * np.exp(-tm(1) * 6) for f in (2100, 3170, 4420)), .015, .5)
paper(A('6A') + .3, 3., .06); paper(A('6B'), Z('6C') - A('6B') - .6, .08, .2); walk(A('7C') + .1, A('7C') + 2.2, .59, .17, .4, .25); add(F, A('7C') + 2.1, bp(noise(.03), 900, 5000) * np.exp(-tm(.03) * 160), .5, .3); add(F, A('1C') + .55, bp(noise(.03), 1500, 5000) * np.exp(-tm(.03) * 200), .20, .1); add(F, A('1C') + 1.3, bp(noise(.05), 900, 3600) * np.exp(-tm(.05) * 90), .28, .2); add(F, A('1C') + 1.62, lp(noise(.12), 700) * np.exp(-tm(.12) * 45), .30, .2)

# ---- vehicles
C = '05_vehicles'
def engine(d, f0, f1, rough=.5): n = int(d * SR); f = np.linspace(f0, f1, n) * (1 + .015 * slow(n, 6, -1, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(k * ph + k * k) / k ** .8 for k in (1, 2, 3, 4, 6, 8)) + rough * lp(noise(d), 500)[:n] * (1 + np.sin(ph)); return lp(x, 900) * .3
def passby(t, d, g, p0, p1, f=62): n = int(d * SR); q = np.linspace(-1, 1, n); x = (engine(d, f * 1.06, f * .94) + .8 * bp(noise(d), 300, 1600)[:n]) * np.exp(-(q * 2.1) ** 2); [add(C, t, x * w, g, p) for p, w in ((p0, np.linspace(1, 0, n)), (p1, np.linspace(0, 1, n)))]
add(C, .5, engine(4.2, 34, 40) * env(int(4.2 * SR), 2.5, .8), .09, -.2); n = int(3.2 * SR); add(C, A('1B') - .1, engine(3.2, 52, 30) * env(n, .3, .4), .30, .05); add(C, A('1B') + .42, bp(noise(.7), 700, 7000) * env(int(.7 * SR), .05, .6), .30, -.2); add(C, A('1B') + 2.2, bp(noise(.9), 2200, 5200) * env(int(.9 * SR), .5, .1) * .4, .05)
add(C, A('2A'), engine(4.2, 29, 29) * env(int(4.2 * SR), .3, .6), .09, -.6); passby(A('2A') + .2, 3.6, .10, .1, .3); add(C, A('5A') - .2, engine(Z('5A') - A('5A') + .5, 44, 50, .9) * env(int((Z('5A') - A('5A') + .5) * SR), .3, .4), .28); [add(C, A('5A') + t, lp(noise(.2), 150) * np.exp(-tm(.2) * 22), .8, p) for t, p in ((.8, -.3), (.95, .3), (2.4, .2))]
passby(A('5B') - .5, 4, .06, -.5, .6); passby(A('5C') + .3, 4.2, .14, -.7, -.2, 70); passby(A('5E') - .4, 4.5, .12, .8, -.8, 58); passby(A('5E') + .8, 4, .07, -.8, .8, 80)

# ---- transitions
X = '06_transitions'
def whoosh(t, d, g): n = int(d * SR); q = np.linspace(0, 1, n); add(X, t - d * .7, bp(noise(d), 250, 3800)[:n] * np.sin(np.pi * q ** 1.4) ** 3, g)
whoosh(A('3A'), 1.6, .10); whoosh(A('3C') + 3.6, 2.0, .20); whoosh(A('5A'), .9, .05); whoosh(A('6A'), 1.0, .06); t = tm(1.8); hit = np.sin(2 * np.pi * np.cumsum(62 * np.exp(-t * 2.2) + 34) / SR) * np.exp(-t * 2.6); add(X, tx, hit, .55); add(X, A('6D') + .02, hit, .22); add(X, A('7C') + 2.12, hit, .30)

# ---- room, silences, mix
ir = np.stack([noise(2.6) * np.exp(-tm(2.6) * 2.7) for _ in 'lr'], 1); ir = np.stack([lp(hp(ir[:, i], 180), 4200) for i in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
wet = lambda x, k: x + k * np.stack([fftconvolve(x[:, i], ir[:, i])[:N] for i in (0, 1)], 1)
stems[M] = wet(stems[M], .30); stems[F] = wet(stems[F], .05); stems[X] = wet(stems[X], .15); tl = np.arange(N) / SR
duck = lambda a, b, lo, f=.12: 1 - (1 - lo) * np.clip((tl - a) / f, 0, 1) * np.clip((b - tl) / .5, 0, 1)
stems[M] *= duck(tx, A('3D') + .6, .0, .03)[:, None]; stems[V] *= duck(tx, tx + 1.9, .0, .03)[:, None]
for k in (M, V): stems[k] *= duck(A('6D') + .8, A('7A') + 1.2, .05, .8)[:, None]
fade = np.clip((T - .15 - tl) / 2.2, 0, 1)[:, None]; os.makedirs(H + '/stems', exist_ok=True); vo = None
if len(sys.argv) > 1:
    r, v = wavfile.read(sys.argv[1]); v = v.astype('f8') / (32768 if v.dtype == np.int16 else 1); v = v if v.ndim == 1 else v.mean(1); assert r == SR, 'narration must be 48 kHz'; v = np.pad(v, (0, max(0, N - len(v))))[:N]; v = hp(v, 75); act = np.abs(v) > .02; v *= 10 ** (-19 / 20) / np.sqrt((v[act] ** 2).mean()); vo = np.repeat(v[:, None], 2, 1); e = lp(np.abs(v), 3); e = np.clip(e / (e.max() * .22), 0, 1)
gain = {M: .42, V: .9, F: 1.7, C: .9, X: .75}; mix = np.zeros((N, 2))
for k, x in stems.items(): x = x * gain[k] * fade; x = x * (1 - .5 * e[:, None]) if vo is not None and k in (M, C, V) else x; mix += x; wavfile.write(f'{H}/stems/{k}.wav', SR, (np.clip(x, -1, 1) * 32767).astype('i2'))
if vo is not None: mix = mix * .8 + vo
mix = np.tanh(mix * 1.1) / 1.1; wavfile.write(H + '/mix_raw.wav', SR, (np.clip(mix, -1, 1) * 32767).astype('i2'))
print({k: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1) for k, x in stems.items()}, 'peak', round(np.abs(mix).max(), 2), 'len', T)
