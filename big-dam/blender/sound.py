"""Synthesised sound effects for the cut (numpy only, nothing sampled): sound.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, sosfilt
from timeline import SEQ, LEAD
SR = 48000; q = np.random.RandomState(7); T = sum(d for _, d in SEQ); N = int(T * SR); mix = np.zeros((N, 2)); t0 = {}; c = 0.
for k, d in SEQ: t0[k] = c; c += d
D = dict(SEQ)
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
bed('1_stones', 300, 3200, .10); [splash(t0['1_stones'] + h + (LEAD - 8) / 24, .50, p) for h, p in ((.75, .25), (1.75, -.3), (2.75, 0))]
a = t0['1_stones'] + LEAD / 24; d = 4.; x = np.interp(tt(d), [0, 1.4, 2.6, d], [0, .5, 1, .1]); put(env(norm(bp(nz(d), 200, 4200)) * x, .2, .5), a + 2.4, .30); put(env(norm(lp(nz(d), 130, 3)) * x, .2, .5), a + 2.4, .26); [thud(a + h, .14, 62, p) for h, p in ((3.2, -.3), (3.8, .2), (4.4, 0))]      # the current picks the stones up
bed('2_washaway', 350, 3800, .13); d = D['2_washaway']; put(env(norm(lp(bp(nz(d), 90, 900) * (1 + .5 * np.sin(2 * np.pi * 9 * tt(d))), 800)), .15, .3), t0['2_washaway'], .20)
engine('3a_portal', .10); bed('3a_portal', 400, 2400, .03); rocks(t0['3a_portal'], t0['3a_portal'] + 2.6, 16, .10)
engine('3_tunnel', .13, 41); a = t0['3_tunnel']; rocks(a + .3, a + 4, 30, .16); [thud(a + x, .16, 70) for x in (.8, 2.1, 3.4)]
bed('4a_closing', 300, 4200, .16); engine('4a_closing', .09); a = t0['4a_closing']; rocks(a, a + 2.9, 90, .22); [thud(a + x, .30) for x in (.5, 1.2, 1.9, 2.6)]
a = t0['4_river_turns']; d = D['4_river_turns']; x = norm(bp(nz(d), 70, 3000)); put(env(x * np.interp(tt(d), [0, .5, 2.2, d], [.12, .2, 1, 1]), .05, .15), a, .34); y = norm(lp(nz(d), 110, 3)); put(env(y * np.interp(tt(d), [0, 2, d], [0, 1, 1]), .05, .2), a, .30)
engine('5_dry_bed', .15); bed('5_dry_bed', 600, 3000, .03); a = t0['5_dry_bed']; [put(np.sign(np.sin(2 * np.pi * 1150 * tt(.16))) * .5 * np.minimum(1, tt(.16) * 200), a + 1.3 + .42 * i, .022, .5) for i in range(5)]; rocks(a, a + 5, 24, .10)
engine('6_rising', .07, 52); a = t0['6_rising']; [(thud(a + x, .34, 52, p), metal(a + x + .03, .045, f, p)) for x, f, p in ((.4, 300, -.4), (1.2, 360, .3), (2., 280, 0), (2.8, 340, .5), (3.6, 310, -.2), (4.3, 380, .1))]
a = t0['7_pressure']; bed('7_pressure', 80, 500, .10); [put(np.sin(2 * np.pi * (150 - 18 * i) * tt(.5)) * np.exp(-tt(.5) * 6) * np.minimum(tt(.5) * 60, 1), a + .3 + .32 * i, .14 + .03 * i) for i in range(6)]
a = t0['8a_gate']; bed('8a_gate', 300, 3600, .10); put(env(norm(bp(nz(1.3), 180, 900) * (1 + np.sin(2 * np.pi * 23 * tt(1.3)))), .1, .05), a + .1, .13); thud(a + 1.35, .75, 42); metal(a + 1.36, .16, 170)
bed('8_lake', 250, 1500, .07); a = t0['8_lake']; d = D['8_lake']; [put(env(np.sin(2 * np.pi * f * tt(d)) + .3 * np.sin(4 * np.pi * f * tt(d)), 1.2, .8), a, .035, p) for f, p in ((146.8, -.4), (220, .4), (293.7, 0))]
a = t0['9a_turbine']; d = D['9a_turbine']; t = tt(d); put(env(norm(sum(np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d], [60, 104])) / SR * n) / n for n in (1, 2, 3, 5))) + .5 * norm(bp(nz(d), 500, 4000)), .1, .1), a, .17)
a = t0['9_city']; d = D['9_city']; t = tt(d); metal(a + .25, .10, 210); put(env(norm(bp(nz(1.3), 150, 700) * (1 + np.sin(2 * np.pi * 19 * tt(1.3)))), .1, .2), a + .25, .12)
for p in (-.7, .7): put(env(norm(bp(nz(d), 60, 2600)) * np.interp(t, [0, .6, 2., 3., d], [0, .05, 1, .9, .55]), .02, .4), a, .33, p)
thud(a + 2.0, .55, 40); [(put(np.sin(2 * np.pi * f * tt(1.8)) * np.exp(-tt(1.8) * 2.4) * np.minimum(tt(1.8) * 40, 1), a + 2.1 + .13 * i, .050, (-1)**i * .5)) for i, f in enumerate((293.7, 370, 440, 587.3, 740, 880, 1174.7))]
[whoosh(t0[k], .07) for k in ('2_washaway', '3a_portal', '4a_closing', '5_dry_bed', '7_pressure', '8_lake', '9_city')]
n = int(.3 * SR); mix[-n:] = mix[-n:] * np.linspace(1, .5, n)[:, None]; mix[:n] *= np.linspace(.5, 1, n)[:, None]
mix = np.tanh(mix * 1.25); mix *= .80 / np.abs(mix).max(); w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes()); w.close(); print('sound', round(T, 2), 's')
