"""Sound design only, no music (user request). Fully synthesised, no samples. Follows docs/shots.json and the camera cuts in blender/lib/moves.py.
python3 audio/build_audio.py [narration.wav]  -> audio/stems/*.wav, audio/mix.wav"""
import json, os, sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; H = os.path.dirname(os.path.abspath(__file__)); R = {s['id']: s for s in json.load(open(H + '/../docs/shots.json'))}; S = {k: (s['t0'], s['t1']) for k, s in R.items()}; T = max(b for _, b in S.values()); N = int(T * SR); rng = np.random.default_rng(1985)
stems = {k: np.zeros((N, 2)) for k in ('03_environment', '04_foley', '05_vehicles', '06_transitions')}
bp = lambda x, a, b, o=2: sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
lp = lambda x, a, o=2: sosfilt(butter(o, a, 'low', fs=SR, output='sos'), x)
hp = lambda x, a, o=2: sosfilt(butter(o, a, 'high', fs=SR, output='sos'), x)
noise = lambda d: rng.normal(0, 1, int(d * SR + 1e-4)); tm = lambda d: np.arange(int(d * SR + 1e-4)) / SR
sys.path.insert(0, H + '/../blender/lib'); import moves as MV


CUR = [None]                                                                        # the shot a foley or vehicle sound belongs to


def add(st, t, x, g=1., pan=0.):
    if CUR[0] and st in ('04_foley', '05_vehicles'):                                # nothing rings on far past its own shot
        q = t + np.arange(len(x)) / SR; x = x * np.clip((S[CUR[0]][1] + .3 - q) / .3, 0, 1) * np.clip((q - S[CUR[0]][0] + .35) / .3, 0, 1)
    i = int(t * SR); x = x[max(0, -i):]; i = max(0, i); n = min(len(x), N - i)
    if n > 0: a = (pan + 1) * np.pi / 4; stems[st][i:i + n] += x[:n, None] * g * np.array([np.cos(a), np.sin(a)]) * 1.414


def env(n, a, r): t = np.arange(n) / SR; d = n / SR; return np.clip(t / max(a, 1e-3), 0, 1) ** 1.5 * np.clip((d - t) / max(r, 1e-3), 0, 1) ** 1.5


def slow(n, k, lo=0., hi=1.): return np.interp(np.arange(n), np.linspace(0, n, max(3, int(n / SR * k) + 2)), rng.uniform(lo, hi, max(3, int(n / SR * k) + 2)))


def A(k): CUR[0] = k; return S[k][0]
Z = lambda k: S[k][1]
def P(k, t): A(k); a, b = R[k]['win']; return S[k][0] + (t - a) * (S[k][1] - S[k][0]) / (b - a)      # moment t of the authored shot -> film time
tx = P('3C', .7)              # tx: the hands part, everything stops dead

# ---- environment
V = '03_environment'
def wind(t0, t1, g, lo=150, hi=700, f=.5): n = int((t1 - t0 + 2 * f) * SR); x = bp(noise(n / SR), lo, hi)[:n] * (.35 + .65 * slow(n, .5)) ; [add(V, t0 - f, (x + .4 * bp(noise(n / SR), lo, hi)[:n]) * env(n, f * 1.5, f * 1.5), g, p) for p in (-.6, .6)]
def crow(t, g, p): [add(V, t + i * .42, bp(np.sign(np.sin(2 * np.pi * np.cumsum(520 - 160 * np.linspace(0, 1, int(.26 * SR)) + 40 * rng.normal(0, 1, int(.26 * SR))) / SR)) + noise(.26), 700, 2600) * env(int(.26 * SR), .04, .16), g, p) for i in range(3)]
def birds(t0, t1, g, n):
    for _ in range(n): d = rng.uniform(.06, .14); t = rng.uniform(t0, t1 - .6); f = rng.uniform(2700, 4300); p = rng.uniform(-.8, .8); [add(V, t + i * .13, np.sin(2 * np.pi * np.cumsum(f + 700 * np.sin(np.linspace(0, 3.1, int(d * SR)))) / SR) * env(int(d * SR), .02, .05), g, p) for i in range(rng.integers(2, 5))]
def murmur(t0, t1, g, f=.4):                                    # wordless crowd: formant-shaped noise with syllable rhythm
    n = int((t1 - t0) * SR)
    for v in range(6): fo = rng.uniform(380, 700); x = bp(np.sign(np.sin(2 * np.pi * np.cumsum(rng.uniform(100, 210) * (1 + .08 * slow(n, 3, -1, 1))) / SR)), fo, fo * 2.1) * np.clip(slow(n, 5, -.8, 1), 0, 1) * np.clip(slow(n, .6, -.4, 1), 0, 1); add(V, t0, x * env(n, f, f), g, rng.uniform(-.8, .8))
for k in ('1B', '5C', '1A', '1C', '2A', '5B', '5A', '2D', '5D'): wind(A(k), Z(k), .16 if k != '5A' else .07, 150, 700, .2); birds(A(k), Z(k), .010, 3)
crow(A('1A') + .3, .05, -.4); crow(A('2A') + .3, .03, .6); wind(A('5E'), Z('5E'), .12, 90, 380); [murmur(A(k), Z(k), g) for k, g in (('5D', .05), ('5A', .03), ('4D', .028), ('5E', .02), ('2D', .04))]
wind(P('3C', 2.6), Z('3D') + .3, .27, 170, 900, .6); wind(A('4B'), Z('4B'), .10, 90, 300, .2); wind(A('4C'), Z('4C'), .10, 150, 700, .2); birds(A('4C'), Z('4C'), .008, 4); wind(A('7B'), Z('7C') + 1.2, .24, 130, 520, .8); wind(0, Z('H0'), .22, 60, 320, .3)
for a, z in ((A('2C'), Z('2C')), (A('2B'), Z('2B')), (A('4A'), Z('4A')), (A('4D'), Z('4D')), (A('4E'), Z('4E')), (A('6A'), Z('6C')), (A('7A'), Z('7A'))): n = int((z - a) * SR); add(V, a, lp(noise(z - a), 180)[:n] * env(n, .4, .4), .10)
x = sum(np.sin(2 * np.pi * f * tm(Z('3B') - A('3A'))) for f in (55, 82.6, 110.3)); add(V, A('3A'), x * env(len(x), 1, .5), .025)

# ---- foley
F = '04_foley'
def step(g=1., hard=1.): n = int(.16 * SR); t = np.arange(n) / SR; return (lp(noise(.16), 260) * np.exp(-t * 38) * 1.6 + bp(noise(.16), 1100, 4200) * np.exp(-t * 60) * .5 * hard + np.roll(bp(noise(.16), 1800, 6000) * np.exp(-t * 34), int(.05 * SR)) * .22) * g
def walk(t0, t1, per, g, p0, p1, hard=1.):
    t = t0
    while t < t1: q = (t - t0) / max(.1, t1 - t0); add(F, t, step(rng.uniform(.8, 1.1), hard), g, p0 + (p1 - p0) * q); t += per * rng.uniform(.98, 1.02)
def tick(t0, t1, g, per=.5): [add(F, t0 + i * per, bp(noise(.02), 2200 + 500 * (i % 2), 5200) * np.exp(-tm(.02) * 260), g, .3) for i in range(int((t1 - t0) / per))]
def paper(t, d, g, p=0.): n = int(d * SR); x = bp(noise(d), 1500, 9000)[:n] * np.clip(slow(n, 28, -.7, 1), 0, 1) ** 1.6; add(F, t, x * env(n, d * .2, d * .5), g, p)
walk(P('2A', .1), Z('2A'), .56, .30, -.05, .0); walk(P('2A', .3), Z('2A'), .46, .07, .4, .4); [add(F, P('2A', .5) + i * 1.12, bp(noise(.12), 700, 1500) * env(int(.12 * SR), .04, .07), .035) for i in range(3)]
for i in range(2): t = P('2B', .25) + i * .42; add(F, t, bp(noise(.22), 2600, 9000) * env(int(.22 * SR), .12, .05) + .5 * np.pad(np.sin(2 * np.pi * 3900 * tm(.05)) * np.exp(-tm(.05) * 90), (int(.17 * SR), 0))[:int(.22 * SR)], .10, -.2)
paper(P('2B', 1.3), .7, .16, .1); paper(P('2B', 2.9), .8, .12, .1); tick(A('2C'), Z('2C'), .13); tick(A('2B'), Z('2B'), .13); tick(A('7A'), Z('7A'), .16); tick(A('4D'), Z('4D'), .04)
walk(A('3A'), Z('3A'), .475, .10, 0, 0, .4); walk(P('3D', .2), P('3D', 1.0), .5, .10, 0, 0, .3); [add(F, P('3D', 1.2) + i * 1.5, bp(noise(.7), 500, 1700) * env(int(.7 * SR), .3, .35), .06) for i in range(2)]
paper(P('4A', .2), .5, .10); add(F, P('4A', 2.0), lp(noise(.12), 500) * np.exp(-tm(.12) * 45), .40, -.4); add(F, P('4B', .1), bp(noise(3.6), 1800, 7000) * env(int(3.6 * SR), .5, 2.6), .03, .5); add(F, P('4B', 1.6), np.sin(2 * np.pi * 311 * tm(2)) * np.exp(-tm(2) * 1.8) + np.sin(2 * np.pi * 392 * tm(2)) * np.exp(-tm(2) * 1.8), .012, .7)
for i in range(6): add(F, P('4C', .3) + i * .62, (np.sin(2 * np.pi * 1450 * tm(.12)) * np.exp(-tm(.12) * 55) + lp(noise(.12), 900) * np.exp(-tm(.12) * 60)), .06, .55)
walk(P('4D', .3), P('4D', 1.7), .7, .10, -.4, -.3, .5)
for i in range(5): paper(P('4E', .2) + i * .87, .4, .09, .1); add(F, P('4E', .62) + i * .87, lp(noise(.1), 380) * np.exp(-tm(.1) * 50), .30, .3 * (-1) ** i)
add(F, P('5B', .55), sum(np.sin(2 * np.pi * f * tm(.35)) * np.exp(-tm(.35) * 22) for f in (4100, 5230, 6900)), .02, .1); add(F, P('5B', .68), sum(np.sin(2 * np.pi * f * tm(.35)) * np.exp(-tm(.35) * 26) for f in (4500, 5900)), .018, .15); paper(P('5B', 1.7), .5, .10, .1); walk(P('5B', .3), Z('5B'), .46, .10, -.6, .6); walk(A('5C'), Z('5C'), .56, .10, .1, .1); walk(A('5E'), Z('5E'), .56, .09, -.7, .2)
for t in (0, .14): add(F, P('5D', .15) + t, sum(np.sin(2 * np.pi * f * tm(1)) * np.exp(-tm(1) * 6) for f in (2100, 3170, 4420)), .015, .5)
paper(P('6A', .3), 3., .06); paper(A('6B'), 1.9, .08, .2); paper(A('6C'), 1.0, .08, .2); walk(P('7C', .1), P('7C', 2.2), .59, .17, .4, .25); add(F, P('7C', 2.1), bp(noise(.03), 900, 5000) * np.exp(-tm(.03) * 160), .5, .3); add(F, P('1C', .55), bp(noise(.03), 1500, 5000) * np.exp(-tm(.03) * 200), .20, .1); add(F, P('1C', 1.3), bp(noise(.05), 900, 3600) * np.exp(-tm(.05) * 90), .28, .2); add(F, P('1C', 1.62), lp(noise(.12), 700) * np.exp(-tm(.12) * 45), .30, .2)

# ---- vehicles
C = '05_vehicles'
def engine(d, f0, f1, rough=.5): n = int(d * SR); f = np.linspace(f0, f1, n) * (1 + .015 * slow(n, 6, -1, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(k * ph + k * k) / k ** .8 for k in (1, 2, 3, 4, 6, 8)) + rough * lp(noise(d), 500)[:n] * (1 + np.sin(ph)); return lp(x, 900) * .3
def passby(t, d, g, p0, p1, f=62): n = int(d * SR); q = np.linspace(-1, 1, n); x = (engine(d, f * 1.06, f * .94) + .8 * bp(noise(d), 300, 1600)[:n]) * np.exp(-(q * 2.1) ** 2); [add(C, t, x * w, g, p) for p, w in ((p0, np.linspace(1, 0, n)), (p1, np.linspace(0, 1, n)))]
A('1A'); add(C, S['1A'][0], engine(4.2, 34, 40) * env(int(4.2 * SR), 2.5, .8), .09, -.2); n = int(3.2 * SR); add(C, A('1B') - .1, engine(3.2, 52, 30) * env(n, .3, .4), .30, .05); add(C, P('1B', .42), bp(noise(.7), 700, 7000) * env(int(.7 * SR), .05, .6), .30, -.2); add(C, P('1B', 2.2), bp(noise(.9), 2200, 5200) * env(int(.9 * SR), .5, .1) * .4, .05)
add(C, A('2A'), engine(4.2, 29, 29) * env(int(4.2 * SR), .3, .6), .09, -.6); passby(P('2A', .2), 3.6, .10, .1, .3); add(C, A('5A') - .2, engine(Z('5A') - P('5A', .5), 44, 50, .9) * env(int((Z('5A') - P('5A', .5)) * SR), .3, .4), .28); [add(C, A('5A') + t, lp(noise(.2), 150) * np.exp(-tm(.2) * 22), .8, p) for t, p in ((.8, -.3), (.95, .3), (2.4, .2))]
passby(A('5B') - .5, 4, .06, -.5, .6); passby(P('5C', .3), 4.2, .14, -.7, -.2, 70); passby(A('5E') - .4, 4.5, .12, .8, -.8, 58); passby(P('5E', .8), 4, .07, -.8, .8, 80)

# ---- transitions
X = '06_transitions'
def whoosh(t, d, g): n = int(d * SR); q = np.linspace(0, 1, n); add(X, t - d * .7, bp(noise(d), 250, 3800)[:n] * np.sin(np.pi * q ** 1.4) ** 3, g)
t = tm(1.8); hit = np.sin(2 * np.pi * np.cumsum(62 * np.exp(-t * 2.2) + 34) / SR) * np.exp(-t * 2.6)                                  # deep falling thud
def suck(t, d, g): n = int(d * SR); q = np.linspace(0, 1, n); add(X, t - d, hp(bp(noise(d), 300, 6000)[:n], 200) * q ** 4, g)          # air pulled in before a blow
def slam(t, g): n = int(.5 * SR); add(X, t, lp(noise(.5), 300)[:n] * np.exp(-tm(.5) * 14) * 1.2 + bp(noise(.5), 1200, 5000)[:n] * np.exp(-tm(.5) * 45) * .35, g)
def heart(t0, t1, r0, r1, g):
    t = t0
    while t < t1: q = (t - t0) / (t1 - t0); [add(X, t + o, np.sin(2 * np.pi * np.cumsum(58 * np.exp(-tm(.22) * 9) + 38) / SR) * np.exp(-tm(.22) * 17) * np.clip(tm(.22) / .006, 0, 1), g * a * (.6 + .4 * q)) for o, a in ((0, 1), (.21, .65))]; t += r0 + (r1 - r0) * q
rk = np.random.default_rng(3); CUR[0] = None; quiet = ('6D', '7A')                 # the emptied wall and the empty room keep their silence
for k, L_ in MV.MOVES.items():
    for i, c in enumerate(L_):
        ct = P(k, c['u0'] * R[k]['D']); CUR[0] = None
        if not S[k][0] - .01 <= ct < Z(k) - .1: continue
        soft = .45 if k in quiet else 1; fast = max(abs(c['wi']), abs(L_[i - 1]['wo'] if i else 0)) > 0
        whoosh(ct + .10, .55 if fast else .42, (.16 if fast else .09) * soft * rk.uniform(.85, 1.15))
        if c['e'] == 'slam': end = L_[i + 1]['u0'] if i + 1 < len(L_) else 1; whoosh(min(Z(k), P(k, end * R[k]['D'])) - .05, .9, .12)
for k, g in (('H0', .30), ('5C', .24), ('Y1', .18), ('1A', .34), ('2A', .30), ('2C', .30), ('3A', .34), ('4A', .28), ('4B', .32), ('5A', .28), ('5E', .34), ('6A', .30), ('7A', .20), ('7B', .24)): add(X, A(k) + .03, hit, g); slam(A(k) + .02, .22 * g / .3)
for k, i in (('2A', 1), ('2B', 2), ('2C', 2), ('4E', 2), ('5C', 1), ('5E', 1)): add(X, P(k, MV.cuts(k)[i] * R[k]['D']) + .02, hit, .20)
suck(tx, 1.6, .22); add(X, tx, hit, .62); slam(tx, .5); suck(P('6D', .02), .9, .10); add(X, P('6D', .04), hit, .24); suck(P('7C', 2.12), 1.1, .12); add(X, P('7C', 2.12), hit, .38); slam(P('7C', 2.12), .3)
heart(P('3A', 2.2), tx - .15, .92, .52, .62); heart(P('5E', .4), Z('5E'), .9, .8, .34); heart(P('6C', .5), P('6D', .7), .95, .85, .40); heart(P('7B', 2.4), P('7C', 2.0), .95, .62, .42)

def flick(t, g, p):                                                                   # one calendar page: a papery snap and its flap
    n = int(.20 * SR); q = np.arange(n) / SR; x = bp(noise(.20), 1400, 9000)[:n] * (np.exp(-q * 60) + .55 * np.exp(-((q - .09) / .03) ** 2)) + lp(noise(.20), 500)[:n] * np.exp(-q * 45) * .9; add(F, t, x, g, p)
sys.path.insert(0, H); from calendar_times import FLIPS
for k, L_ in FLIPS.items(): A(k); [flick(S[k][0] + t + .10, .20, .35 * (-1) ** i) for i, t in enumerate(L_)]; e = S[k][0] + L_[-1] + .34; add(X, e, hit, .22); slam(e, .20)
CUR[0] = None; add(X, P('H0', 2.10), hit, .22); suck(P('H0', 3.30), .8, .2); add(X, P('H0', 3.30), hit, .36); slam(P('H0', 3.30), .28); heart(.2, P('H0', 3.2), .8, .5, .5)

# ---- the machine: transformer hum, spinning rings, a rising whine, arcs when it fails
def machine(t0, t1, p0, p1, g):
    n = int((t1 - t0) * SR); q = np.linspace(0, 1, n); p = p0 + (p1 - p0) * q ** 1.6; w = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR); hum = w(50 + 0 * q) + .7 * w(100 + 0 * q) + .4 * w(150 + 0 * q) + .22 * w(300 + 0 * q); spin = .5 + .5 * w(2.2 + 5 * p); air = bp(noise(n / SR + .001), 180, 1400)[:n] * (.35 + .65 * spin) * p; wh = (w(240 + 520 * p) + .5 * w(363 + 780 * p)) * .10 * p; e_ = env(n, .12, .10)
    add(X, t0, (hum * .16 * (.5 + p) + air * .55 + wh) * e_, g)
def arc(t, g, p): n = int(.16 * SR); q = np.arange(n) / SR; x = hp(noise(.16), 1800)[:n] * (rng.random(n) < .25) * np.exp(-q * 26) * (np.sin(2 * np.pi * 100 * q) > -.2); add(X, t, x, g, p)
machine(0, S['H0'][1] + .1, .55, 1., .19); machine(S['3B'][0] - .05, S['3B'][1], .15, .8, .40); machine(S['3B'][1], tx, .8, 1.0, .30); machine(tx + .55, S['3C'][1], .5, 1.3, .22); [arc(tx + .6 + i * .21, .34, (-1) ** i * .6) for i in range(9)]

# ---- room, silences, mix
ir = np.stack([noise(2.6) * np.exp(-tm(2.6) * 2.7) for _ in 'lr'], 1); ir = np.stack([lp(hp(ir[:, i], 180), 4200) for i in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
wet = lambda x, k: x + k * np.stack([fftconvolve(x[:, i], ir[:, i])[:N] for i in (0, 1)], 1)
stems[F] = wet(stems[F], .05); stems[X] = wet(stems[X], .15); tl = np.arange(N) / SR
duck = lambda a, b, lo, f=.12: 1 - (1 - lo) * np.clip((tl - a) / f, 0, 1) * np.clip((b - tl) / .5, 0, 1)
stems[V] *= duck(tx + .1, tx + 1.9, .0, .03)[:, None]
for k in (V,): stems[k] *= duck(P('6D', .8), Z('6D') - .1, .05, .8)[:, None]
fade = np.clip((T - .15 - tl) / 2.2, 0, 1)[:, None]; os.makedirs(H + '/stems', exist_ok=True); vo = None
if len(sys.argv) > 1:
    r, v = wavfile.read(sys.argv[1]); v = v.astype('f8') / (32768 if v.dtype == np.int16 else 1); v = v if v.ndim == 1 else v.mean(1); assert r == SR, 'narration must be 48 kHz'; v = np.pad(v, (0, max(0, N - len(v))))[:N]; v = hp(v, 75); act = np.abs(v) > .02; v *= 10 ** (-19 / 20) / np.sqrt((v[act] ** 2).mean()); vo = np.repeat(v[:, None], 2, 1); e = lp(np.abs(v), 3); e = np.clip(e / (e.max() * .22), 0, 1)
gain = {V: 1.25, F: 2.3, C: 1.1, X: 1.0}; mix = np.zeros((N, 2))
for k, x in stems.items(): x = x * gain[k] * fade; x = x * (1 - .5 * e[:, None]) if vo is not None else x; mix += x; wavfile.write(f'{H}/stems/{k}.wav', SR, (np.clip(x, -1, 1) * 32767).astype('i2'))
if vo is not None: mix = mix * .36 + vo      # effects sit well under the voice
mix = np.tanh(mix * 1.1) / 1.1; wavfile.write(H + '/mix_raw.wav', SR, (np.clip(mix, -1, 1) * 32767).astype('i2'))
print({k: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1) for k, x in stems.items()}, 'peak', round(np.abs(mix).max(), 2), 'len', T)
