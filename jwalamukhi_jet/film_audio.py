"""Sound and score for the film, synthesised from scratch and cut to the shots. usage: film_audio.py <out.wav> [voice.wav|mp3]"""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
from cut import AT as S, END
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
sfx = np.zeros((2, N)); mus = np.zeros((2, N)); hits = np.zeros((2, N))
# --- jet engines: roar, crackle and turbine whine; heard outside or through the walls
OFF = (.55, 1.25, 1.85, 2.45); F0 = S['fail']; spool = np.ones(N)
alive = np.zeros(N)
for k, o in enumerate(OFF): alive += .25 * env((0, 1), (F0 + o, 1), (F0 + o + 1.1, .0), (S['light'] + .5 + (0 if k == 0 else 1.5 + .45 * k), 0), (S['light'] + 1.6 + (0 if k == 0 else 1.4 + .45 * k), 1), (END, 1))
out = cuts(roll=((0, .35), (1.8, .75)), **{"pass": ((0, .9), (.75, 1.9), (1.5, 1.3))}, lift=((0, 1.), (.9, 2.1), (1.7, 1.5)), climb=((0, 1.1), (1.8, .8)), reveal=((0, .8), (2.2, .55)), nose=((0, .5),), glow=((0, .9),), fail=((0, 1.1),), dead=((0, 0),), light=((0, 1.),), power=((0, 1.), (2.8, 1.35)), touch=((0, 1.), (.9, .8), (1.2, 1.7), (2.2, 1.4)), end=((0, .5), (2, .35)))
ins = cuts(deck=((0, .5),), cabin=((0, .5),), glass=((0, .42),), joy=((0, .30),), radar=((0, .0),))
rate = env((0, .62), (2, .85), (5, 1.), (9, .92), (F0, .92), (S['light'] + .5, .2), (S['light'] + 2., .7), (S['power'], .8), (37, 1.05), (37.1, .7), (42, .6), (43, .62), (43.4, .95), (44.2, .8), (END, .85)); sp = np.where((T > F0) & (T < S['light'] + .5), np.maximum(alive, .15) * .92, rate)
def jet():
    r = norm(flt(noise(), 40, 420)) * 1. + .55 * norm(flt(noise(), 400, 2600)) + .25 * norm(flt(noise(), 2500, 8000)); cr = norm(flt(noise() * (norm(flt(noise(), 60, 300)) > 1.6), 90, 3000)); ph = 2 * np.pi * np.cumsum(sp * 1850 * (1 + .002 * norm(flt(noise(), None, 5, 1)))) / SR; w = np.sin(ph) + .6 * np.sin(1.507 * ph) + .35 * np.sin(2.01 * ph) + .3 * np.sin(.5 * ph); return r * wob(4, .10) + .35 * cr + .16 * w
j = stereo(jet); mu = np.stack([flt(c, None, 330) * 1.5 for c in j]); sfx += .34 * alive ** .7 * (j * out + mu * ins)
# --- wind: all that is left once the engines are gone
w = np.stack([norm(flt(noise(), 160, 1300) * np.clip(wob(1.1, .35), .3, 2)) for _ in 'ab']); sfx += .30 * w * cuts(fail=((0, .2), (2.4, .25), (3, .7)), dead=((0, .8), (2, .7)), fall=((0, .8), (3, 1.9)), light=((0, .8), (1.4, .2)), climb=((0, .4), (1.8, .5)), nose=((0, .9),), glow=((0, .5),), reveal=((0, .35),), power=((0, .5),), end=((0, .3),)); sfx += .30 * np.stack([flt(c, None, 500) for c in w]) * cuts(deck=((0, 1.),), capt=((0, .55),), pax=((0, .55),), alt=((0, .9), (1.6, 1.4)), ridge=((0, 1.2), (1.4, 1.8)), glass=((0, .6),), joy=((0, .1),))
# --- mountain
ru = stereo(lambda: norm(flt(noise() * wob(6, .5), 22, 110)) + .4 * norm(flt(noise() * np.clip(wob(9, .8), 0, 4), 90, 700))); sfx += .42 * ru * cuts(reveal=((0, .8), (2.2, 1.3)), nose=((0, .35), (1.8, .1)), dead=((0, .6),), end=((0, 1.),), climb=((0, 0), (1.8, .25)))
def thunder(g, t0, p=0.): t = tt(3.2); x = noise(len(t)); e = np.exp(-t * 1.6) * (1 + .8 * norm(flt(noise(len(t)), None, 9, 1))); c = flt(x, 700, 7000) * np.exp(-t * 26); place(sfx, (.9 * norm(flt(x * e, 25, 260)) * np.exp(-t * 1.1) + 1.6 * c) * np.minimum(t * 300, 1), t0, g, p)
for s, u, g, p in (('reveal', .75, .5, -.3), ('reveal', 1.75, .6, .2), ('dead', 1.3, .42, .3), ('end', .55, .55, -.2), ('end', 1.5, .6, .3)): thunder(g, S[s] + u, p)
# --- St Elmo's fire: buzz and snaps
bz = cuts(nose=((0, .7), (1.8, 1.)), deck=((0, .7), (1.8, .8)), glow=((0, .9), (1.6, .7))); fl = np.clip(norm(flt(noise(), None, 14, 1)), 0, 3); saw = ((T * 100) % 1) ** 6; sfx += .055 * bz * np.stack([norm(flt(saw * noise() * fl, 900, 9000)), norm(flt(saw * noise() * np.roll(fl, 900), 900, 9000))])
for _ in range(230):
    t = tt(G.uniform(.012, .06)); q = G.uniform(S['nose'], S['cabin']); place(sfx, flt(noise(len(t)), 1500, 11000) * np.exp(-t * G.uniform(60, 220)), q, .13 * G.random() ** 1.5, G.uniform(-.9, .9))
# --- engines give up, one after another
def bang(g, t0, p, lo=1.): t = tt(1.1); place(sfx, np.tanh(2.2 * (np.sin(2 * np.pi * (52 * lo * t + 1.1 * np.exp(-t * 16))) * np.exp(-t * 6) + .7 * flt(noise(len(t)), 60, 1500) * np.exp(-t * 12))), t0, g, p)
for o, p in zip(OFF, (-.8, .4, -.4, .8)):
    bang(.62, F0 + o - .06, p); t = tt(1.5); f = 1500 * np.exp(-t * 1.5) + 90; place(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.7) * np.minimum(t * 30, 1), F0 + o, .10, p)
for k in range(4): bang(.55 if k else .75, S['light'] + .95 if k == 0 else S['power'] + .1 + .45 * k, (.2, -.6, .6, .8)[k], 1.15)
t = tt(1.8); f = 160 + 1500 * (t / 1.8) ** 2; place(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(t, 1) * np.minimum((1.8 - t) * 8, 1), S['light'] + .35, .10)
# --- people
def voice(f, d, up, rough):
    t = tt(d); u = t / d; ph = 2 * np.pi * np.cumsum(f * (1 + up * np.sin(np.pi * u ** .7)) * (1 + .02 * np.sin(2 * np.pi * 6 * t + G.uniform(0, 6)))) / SR; s = sum(np.sin(k * ph) / k ** .8 for k in range(1, 9)) + rough * noise(len(t)); o = 0
    for c, q, a in ((G.uniform(650, 900), .25, 1), (G.uniform(1100, 1450), .2, .6), (G.uniform(2400, 3000), .15, .3)): o = o + a * norm(flt(s, c * (1 - q), c * (1 + q)))
    return o * np.minimum(t * 16, 1) * np.minimum((d - t) * 6, 1) * .3
def crowd(a, b, n, g, up):
    for _ in range(n): fem = G.random() < .5; place(sfx, voice(G.uniform(300, 480) if fem else G.uniform(130, 240), G.uniform(.35, 1.), G.uniform(*up), .5), G.uniform(a, b), g * G.uniform(.3, 1), G.uniform(-.9, .9))
def cough(t0, p):
    for k in range(int(G.integers(2, 4))): t = tt(.20); q = G.uniform(380, 620); place(sfx, (norm(flt(noise(len(t)), q, q * 3.2)) + .8 * norm(flt(noise(len(t)), 150, 500))) * np.exp(-t * 20) * np.minimum(t * 200, 1), t0 + k * .27, .11, p)
crowd(S['cabin'], S['cabin'] + 1.5, 26, .05, (0, .15)); [cough(S['cabin'] + q, p) for q, p in ((.1, -.4), (.55, .5), (.95, -.1))]; crowd(S['pax'], S['pax'] + 1.3, 8, .025, (-.1, .1)); crowd(S['joy'] - .05, S['joy'] + 1.9, 130, .10, (.1, .45))
for _ in range(620): t = tt(.03); place(sfx, flt(noise(len(t)), 700, 4200) * np.exp(-t * 190), S['joy'] + 2.2 * G.random(), .13 * G.random(), G.uniform(-.9, .9))
t = tt(1.6); [place(sfx, (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3) * np.minimum(t * 200, 1), S['capt'] + d, .11) for f, d in ((784, .0), (622, .34))]
t = tt(.05); [place(sfx, flt(noise(len(t)), 900, 5000) * np.exp(-t * 130), S['capt'] + q, .25) for q in (.62, 3.05)]
# --- warnings on the way down, tick of the altimeter
for k in range(4): t = tt(.34); f = 420 + 900 * (t / .34) ** 1.4; place(sfx, np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.minimum(t * 60, 1) * np.minimum((.34 - t) * 40, 1), S['ridge'] + .02 + k * .36, .055)
for k in range(24): t = tt(.02); place(sfx, flt(noise(len(t)), 2500, 9000) * np.exp(-t * 400), S['alt'] + k * .066, .16)
# --- runway: rolling, tyres, reverse thrust, spray
rl = norm(flt(noise() * wob(11, .35), 30, 240)); sfx += .30 * rl * cuts(roll=((0, .25), (1.8, .8)), **{"pass": ((0, 1.), (1.5, 1.1))}, touch=((.84, 0), (.87, 1.3), (2.2, 1.)))
def chirp(t0, p): t = tt(.35); f = 900 - 500 * t / .35; place(sfx, (np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f * (1 + .1 * norm(flt(noise(len(t)), None, 120)))) / SR)) * .5 + flt(noise(len(t)), 800, 6000)) * np.exp(-t * 11), t0, .22, p)
[chirp(S['touch'] + .85 + d, p) for d, p in ((0, -.3), (.05, .3), (.11, 0))]; bang(.5, S['touch'] + .85, 0, .8)
# --- radar: soft ping of an empty screen
[(lambda t: place(sfx, np.sin(2 * np.pi * 1180 * t) * np.exp(-t * 5) * np.minimum(t * 200, 1), S['radar'] + q, .10))(tt(1.)) for q in (.25, 1.05)]; sfx += .03 * cuts(radar=((0, 1.),)) * np.sin(2 * np.pi * 100 * T)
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
strings((38, 45), 0, 6.8, .05, 900, 1.2); pul(0, 6.8, 38, .10, .22); strings((62, 65, 69), 3.3, 6.6, .025, 2600, 1.4); riser(5.0, 6.8, .30)
boom(6.8, .9); brass((26, 38, 45, 50), 6.8, 2.3, .11); strings((38, 50, 53, 57), 6.8, 9.0, .06, 2200, .05)
boom(9.0, .5); strings((37, 38, 44), 9.0, 16.0, .045, 1500, .6, trem=.6); strings((74, 75), 9.4, 14.2, .012, 5000, 1.5, trem=.7); pul(9.0, 16.0, 37, .16, .26); riser(14.4, 16.0, .28)
[boom(F0 + o, .75) for o in OFF]; strings((36, 43, 51), 16.0, 18.4, .06, 1800, .1, .5, trem=.5)
for q in (19.35, 20.15): t = tt(.5); [place(hits, np.sin(2 * np.pi * (46 * t + .5 * np.exp(-t * 30))) * np.exp(-t * 11), q + d, g) for d, g in ((0, .7), (.23, .5))]
strings((50, 57), 21.2, 26.0, .022, 900, 1.6); strings((62, 65), 23.4, 26.0, .016, 1700, 1.2)
boom(26.0, .9); strings((38, 41, 45), 26.0, 32.0, .055, 2000, .15, .15, trem=.45); pul(26.0, 32.0, 38, .22, .40, .125); [strings((62 + k, 65 + k, 69 + k), 26. + 1.5 * k, 27.5 + 1.5 * k, .022 + .006 * k, 3500, .3, .1) for k in range(4)]; riser(29.0, 32.0, .5)
strings((45, 50), 32.1, 34.2, .035, 1500, 1.4); boom(32.95, .8); riser(33.0, 34.3, .35)
boom(34.3, 1.); brass((26, 38, 45, 54), 34.3, 2.8, .12); strings((38, 50, 54, 57, 62, 66), 34.3, 37.0, .07, 4200, .08); pul(34.3, 37.0, 38, .3, .3, .125)
strings((43, 50, 55, 58), 37.0, 40.0, .040, 2000, .7); strings((45, 52, 55, 61), 40.0, 42.0, .045, 2400, .4); pul(37.0, 42.0, 43, .14, .26); riser(41.0, 42.8, .25)
boom(42.85, .8); strings((38, 50, 57, 62, 66, 69), 42.9, 46.2, .062, 4800, .3, .5); strings((74, 78, 81), 44.2, 46.2, .022, 6000, .5, .5)
strings((37, 38), 46.5, 48.0, .035, 700, .5, .2); riser(47.0, 48.0, .35); boom(48.0, 1.1); brass((26, 38, 44, 50), 48.0, 2.0, .13); strings((38, 44, 50, 53), 48.0, 49.7, .06, 2200, .05, .3)
# room, balance, voice
def rev(x, d, g): n = int(d * SR); t = np.arange(n) / SR; return np.stack([fftconvolve(c, flt(noise(n), 150, 6000) * np.exp(-t * 6.9 / d))[:N] for c in x]) * g / np.sqrt(SR * d) * 2.2
mus = mus * 1.25 + rev(mus, 2.4, .5); hits += rev(hits, 1.8, .22); sfx += rev(sfx, 1.1, .10); mix = .60 * sfx + 1.05 * mus + .62 * hits
if len(sys.argv) > 2:
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[2], "-ac", "1", "-ar", str(SR), "-af", "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=6:release=120,loudnorm=I=-15:TP=-2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout; v = np.zeros(N); q = np.frombuffer(r, np.float32)[:N]; v[:len(q)] = q; e = np.sqrt(fftconvolve(v ** 2, np.ones(4800) / 4800, "same").clip(0)); duck = 1 - .62 * flt(np.clip(e / .05, 0, 1), None, 4, 1).clip(0, 1); mix = mix * duck * .75 + v * 1.15
mix *= np.minimum((END - T) / .25, 1) * np.minimum(T / .02, 1); mix = np.tanh(mix / np.percentile(np.abs(mix), 99.8) * 1.15) * .89; wavfile.write(sys.argv[1], SR, (mix.T * 32767).astype(np.int16)); m = mix.mean(0); print("seconds", N / SR, "level every 2 s (dB):", *(round(20 * np.log10(np.sqrt((m[int(a * SR):int((a + 2) * SR)] ** 2).mean()) + 1e-9)) for a in range(0, 50, 2)))
