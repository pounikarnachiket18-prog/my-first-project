"""Synthesised sound effects for the cut (numpy only, nothing sampled): sound.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, sosfilt
from timeline import SEQ
SR = 48000; q = np.random.RandomState(7); T = sum(d for _, d, _ in SEQ); N = int(T * SR); mix = np.zeros((N, 2)); t0 = {}; c = 0.
for k, d, _ in SEQ: t0[k] = c; c += d
D = {k: d for k, d, _ in SEQ}
def nz(d): return q.randn(int(d * SR))
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def norm(x): return x / (np.abs(x).max() + 1e-9)
def tt(d): return np.arange(int(d * SR)) / SR
def env(x, a, r): n = len(x); e = np.ones(n); a, r = int(a * SR), int(r * SR); e[:a] = np.linspace(0, 1, a); e[n - r:] *= np.linspace(1, 0, r); return x * e
def put(x, at, g, pan=0.):
    i = int(at * SR); j = 0
    if i < 0: j = -i; i = 0
    x = x[j:j + N - i]; mix[i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2) * 1.414; mix[i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2) * 1.414
def water(d, lo, hi):      # two different streams left and right, slowly breathing
    m = np.interp(tt(d), np.linspace(0, d, int(d * 3) + 2), q.uniform(.75, 1.1, int(d * 3) + 2)); return norm(bp(nz(d), lo, hi) + .5 * bp(nz(d), 60, 260)) * m
def bed(k, lo, hi, g, extra=.12):
    d = D[k] + 2 * extra
    for p in (-.8, .8): put(env(water(d, lo, hi), .2, .2), t0[k] - extra, g, p)
def splash(at, g, pan=0.): d = 1.7; t = tt(d); put(norm(bp(nz(d), 300, 5200)) * np.exp(-t * 3.4) * np.minimum(t * 90, 1), at, g, pan); put(np.sin(2 * np.pi * (75 * t - 14 * t * t)) * np.exp(-t * 7), at, g * 1.1, pan)
def thud(at, g, f=58, pan=0.): t = tt(.7); put(np.sin(2 * np.pi * f * t * (1 - .25 * t)) * np.exp(-t * 9) + .3 * norm(lp(nz(.7), 500)) * np.exp(-t * 16), at, g, pan)
def engine(k, g, f=46):
    d = D[k] + .2; t = tt(d); w = 1 + .05 * np.sin(2 * np.pi * .5 * t); ph = 2 * np.pi * np.cumsum(f * w) / SR; x = sum(np.sin(ph * n + n) / n for n in (1, 2, 3, 4, 6, 9)); put(env(norm(x * (1 + .35 * np.sin(ph / 2)) + .4 * norm(bp(nz(d), 120, 700))), .2, .2), t0[k] - .1, g)
def rocks(a, b, n, g):
    for x in q.uniform(a, b, n): d = q.uniform(.08, .22); f = q.uniform(260, 1100); put(norm(bp(nz(d), f, f * 2.4)) * np.exp(-tt(d) * 26), x, g * q.uniform(.3, 1), q.uniform(-.6, .6))
def metal(at, g, f=330, pan=0.): t = tt(1.4); put(sum(np.sin(2 * np.pi * f * m * t) * np.exp(-t * (4 + 2.2 * i)) / (i + 1) for i, m in enumerate((1, 1.52, 2.31, 3.17, 4.4))), at, g, pan)
def whoosh(at, g): d = .5; t = tt(d); put(norm(bp(nz(d), 350, 2600)) * np.sin(np.pi * t / d)**2, at - .28, g)

def fire(k, g, at=0.):
    d = D[k] - at; t = tt(d); x = norm(lp(nz(d), 420)) * (1 + .3 * np.sin(2 * np.pi * 3.1 * t) * np.sin(2 * np.pi * 1.3 * t)); put(env(x, .05, .1), t0[k] + at, g, -.3); put(env(norm(lp(nz(d), 700)), .05, .1), t0[k] + at, g * .8, .4)
    for x in q.uniform(at, D[k] - .1, int(d * 16)): put(norm(bp(nz(.03), 900, 6000)) * np.exp(-tt(.03) * 160), t0[k] + x, g * q.uniform(.15, .6), q.uniform(-.7, .7))
def boom(at, g): t = tt(2.4); put(np.tanh(2.5 * (np.sin(2 * np.pi * (52 * t - 9 * t * t)) * np.exp(-t * 2.6) + .8 * norm(lp(nz(2.4), 900)) * np.exp(-t * 4.2))), at, g); put(norm(bp(nz(.5), 700, 7000)) * np.exp(-tt(.5) * 14), at, g * .6)
def hiss(at, d, g, lo=2600, hi=11000): put(env(norm(bp(nz(d), lo, hi)), .04, .15), at, g)
def scrape(at, d, g): t = tt(d); put(env(norm(bp(nz(d), 140, 900) * (1 + .9 * np.sign(np.sin(2 * np.pi * 38 * t + 4 * np.sin(2 * np.pi * 5 * t))))), .08, .06), at, g)
def ice(at, g, p=0.): put(norm(bp(nz(.16), 1500, 8000)) * np.exp(-tt(.16) * 34), at, g, p); thud(at, g * .7, 120, p); [put(np.sin(2 * np.pi * f * tt(.12)) * np.exp(-tt(.12) * 45), at + x, g * .16, q.uniform(-.6, .6)) for f, x in zip(q.uniform(2400, 5200, 6), q.uniform(.03, .28, 6))]
def click(at, g): put(norm(bp(nz(.02), 1200, 6000)) * np.exp(-tt(.02) * 220), at, g)
def ding(at, g, f=880): t = tt(1.1); put((np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t * 5), at, g)
def hum(k, g, f0=50, f1=50): d = D[k]; t = tt(d); ph = 2 * np.pi * np.cumsum(np.linspace(f0, f1, len(t))) / SR; put(env(norm(np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(4 * ph)), .06, .08), t0[k], g)
A = lambda k, x=0.: t0[k] + x
for k, a_, b_, s_ in (('0_push', .15, 1.1, 1.75), ('0_push@b', .15, 1.3, 2.05)): scrape(A(k, a_), .8, .16); scrape(A(k, b_), s_ - b_, .26); thud(A(k, s_), .9, 48); metal(A(k, s_ + .02), .10, 240); click(A(k, s_ + .09), .14)
[ice(A('3_ice', x), .34, .1) for x in (.32, .95, 1.58, 2.21, 2.84)]; [ice(A('3_ice@b', x), .34) for x in (.45, 1.15)]; ice(A('3_ice@b', 2.55), .55); metal(A('3_ice@b', 2.55), .24, 520); hiss(A('3_ice@b', 2.57), 1.43, .30)
for k, b_ in (('4_blast', .42), ('4_blast@b', .16)): boom(A(k, b_), .95); fire(k, .26, b_); metal(A(k, b_ + .08), .12, 180); [metal(A(k, b_ + x), .06, f, p) for x, f, p in ((.7, 900, .5), (1.0, 640, -.5))]
ding(A('5_story', .55), .10, 1047); ding(A('5_story', .57), .06, 1568)
bed('2_inside', 200, 1800, .05); hum('2_inside', .035, 100, 100); k = '2_cutaway'; fire(k, .13); put(env(norm(lp(nz(D[k]), 160, 3)) * np.linspace(.2, 1, int(D[k] * SR)), .1, .1), A(k), .26); thud(A(k, 2.7), .5, 46)
k = '4_compressor'; d = D[k]; t = tt(d); ph = 2 * np.pi * np.cumsum(np.interp(t, [0, d], [2.6, 4.6])) / SR; put(env(norm(np.maximum(0, np.sin(ph)) ** 3 * norm(lp(nz(d), 700)) + .35 * np.sin(2 * np.pi * 50 * t) + .2 * np.sin(2 * np.pi * 100 * t)), .05, .08), A(k), .30)
hum('7_meter', .05, 60, 92); x = 0.
while x < D['7_meter'] - .05: click(A('7_meter', x), .13 + .05 * x); x += np.interp(x, [0, 2], [.17, .035])
whoosh(A('5_story@b', 2.95), .10); put(np.sin(2 * np.pi * 70 * tt(1.6)) * np.exp(-tt(1.6) * 2), A('5_story@b', 3.0), .22)
[ice(A('10_freezer', x), .22, -.2) for x in (2.35, 2.95, 3.55)]; metal(A('10_freezer', 1.25), .07, 1500)
hiss(A('12_leak'), D['12_leak'], .20); put(env(norm(lp(nz(D['12_leak']), 200, 3)), 1., .1), A('12_leak'), .12); hiss(A('9_spark'), D['9_spark'], .07); click(A('9_spark', .58), .5)
for i in range(16): put(norm(bp(nz(.05), 1800, 9000)) * np.exp(-tt(.05) * 60), A('9_spark', .62 + i * .083 + q.uniform(0, .03)), q.uniform(.12, .34), q.uniform(-.3, .5))
t = tt(1.1); put(env(np.sin(2 * np.pi * np.cumsum(np.linspace(120, 900, len(t))) / SR) * t ** 2, .05, .02), A('9_spark', .85), .10)
ding(A('8_hand', 1.35), .10); bed('8_gap', 200, 1500, .06); whoosh(A('8_gap', .3), .10); [ding(A('3_ice@c', x), .035, f) for x, f in zip(np.arange(1.2, 3.5, .31), q.uniform(1300, 2200, 9))]; hiss(A('3_ice@c'), .3, .02); ding(A('3_ice@c', .3), .08)
scrape(A('15_window', .75), .9, .10); thud(A('15_window', 2.0), .2, 90); ding(A('15_window', .3), .08)
k = '15_window'; d = 2.6; put(env(norm(bp(nz(d), 200, 1300)), .8, .6), A(k, 1.6), .11); [put(np.sin(2 * np.pi * (3200 + 500 * np.sin(2 * np.pi * 14 * tt(.18))) * tt(.18)) * np.sin(np.pi * tt(.18) / .18), A(k, x), .025, .5) for x in (2.6, 2.85, 3.5)]
k = '10_bill'; [(thud(A(k, x), .42, 56), thud(A(k, x + .19), .28, 50)) for x in np.arange(.2, D[k] - 1., .62)]; [put(np.sin(2 * np.pi * 1900 * tt(.09)) * np.minimum(1, tt(.09) * 300), A(k, x), .035, -.5) for x in np.arange(.1, D[k] - 1.2, .435)]; thud(A(k, 5.1), .8, 44); metal(A(k, 5.12), .10, 330)
[whoosh(t0[k], .08) for k in ('3_ice', '5_story', '2_inside', '4_compressor', '5_story@b', '12_leak', '8_hand', '10_bill')]
n = int(.05 * SR); mix[-n:] *= np.linspace(1, 0, n)[:, None]
mix = np.tanh(mix * 1.2); mix *= .82 / np.abs(mix).max(); w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes()); w.close(); print('sound', round(T, 2), 's')
