"""Procedural sound design + music bed for the debit-card reel.

python3 tools/debit_audio.py            -> public/debit/mix.wav (music + SFX)
If public/debit/vo.wav exists (the user's ElevenLabs take, already converted),
it is laid on top and the music is ducked under the voice.
Event frames match src/debit/shots.tsx (30 fps).
"""
import os, wave
import numpy as np

SR = 48000
FPS = 30
SRC_CUTS = [0, 90, 270, 330, 480, 630, 780, 900, 1170, 1320, 1470, 1620, 1770, 1905, 1980]
OUT_CUTS = [0, 101, 300, 393, 521, 732, 922, 1041, 1373, 1527, 1647, 1750, 1878, 2038, 2100]  # timed to the VO (timeline.ts)


def warp(fr):
    """authored frame -> output frame (piecewise-linear, same as DebitCard's per-shot time-warp)"""
    return float(np.interp(fr, SRC_CUTS, OUT_CUTS))


DUR = OUT_CUTS[-1] / FPS
N = int(SR * DUR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR


def env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    return e


def place(buf, sig, frame, gain=1.0):
    i = int(warp(frame) / FPS * SR)
    j = min(N, i + len(sig))
    if i < N:
        buf[i:j] += sig[: j - i] * gain


def lp(x, k=0.05):
    """cheap one-pole low-pass"""
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += k * (x[i] - acc)
        y[i] = acc
    return y


def noise(n):
    return rng.standard_normal(n)


# ---------------------------------------------------------------- sfx atoms
def impact():
    n = int(SR * 2.5)
    t = np.arange(n) / SR
    f = 55 * np.exp(-t * 1.5) + 30
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.9)
    crack = lp(noise(n), 0.2) * np.exp(-t / 0.08)
    return 0.9 * boom + 0.35 * crack


def whoosh(len_s=0.45, up=True):
    n = int(SR * len_s)
    t = np.linspace(0, 1, n)
    shape = np.sin(np.pi * t) ** 2
    x = noise(n)
    # sweep the low-pass coefficient
    y = np.empty(n)
    acc = 0.0
    for i in range(n):
        k = 0.02 + 0.25 * (t[i] if up else 1 - t[i])
        acc += k * (x[i] - acc)
        y[i] = acc
    return y * shape * 1.4


def swipe():
    n = int(SR * 0.42)
    t = np.arange(n) / SR
    x = lp(noise(n), 0.35) * (np.sin(np.pi * np.linspace(0, 1, n)) ** 0.6)
    scrape = np.sin(2 * np.pi * 2400 * t + 3 * np.sin(2 * np.pi * 37 * t)) * 0.05
    return (x * 0.6 + scrape) * 0.9


def click(freq=3200, d=0.012):
    n = int(SR * 0.05)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * freq * t) * 0.5 + lp(noise(n), 0.5) * 0.6) * np.exp(-t / d)


def insert():
    a = click(1800, 0.02)
    b = click(900, 0.03)
    out = np.zeros(int(SR * 0.25))
    out[: len(a)] += a
    k = int(SR * 0.12)
    out[k : k + len(b)] += b * 1.2
    return out


def beep(freqs=(1975,), dur=0.11, gap=0.05):
    parts = []
    for f in freqs:
        n = int(SR * dur)
        t = np.arange(n) / SR
        s = np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.004) * np.minimum(1, (dur - t) / 0.01)
        parts.append(s * 0.35)
        parts.append(np.zeros(int(SR * gap)))
    return np.concatenate(parts)


def approve():
    return beep((1568, 2093), 0.1, 0.03)


def error():
    n = int(SR * 0.38)
    t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 180 * t)) * 0.18 + np.sin(2 * np.pi * 90 * t) * 0.3
    return lp(s, 0.2) * np.minimum(1, (0.38 - t) / 0.03) * np.minimum(1, t / 0.005)


def pop():
    n = int(SR * 0.18)
    t = np.arange(n) / SR
    f = 900 + 900 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.05) * 0.35


def data(len_s=1.0):
    n = int(SR * len_s)
    t = np.arange(n) / SR
    gate = (np.sin(2 * np.pi * 22 * t) > 0.2).astype(float)
    tones = np.sin(2 * np.pi * (1200 + 600 * np.sign(np.sin(2 * np.pi * 9 * t))) * t)
    e = np.minimum(1, t / 0.05) * np.minimum(1, (len_s - t) / 0.1)
    return tones * gate * e * 0.12 + lp(noise(n), 0.1) * e * 0.05


def shimmer(len_s=1.4):
    n = int(SR * len_s)
    t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t + p) for f, p in [(2637, 0), (3136, 1), (3951, 2), (5274, 0.5)])
    e = np.minimum(1, t / 0.3) * np.exp(-t / 0.7)
    return s * e * 0.05


def tape_clunk():
    n = int(SR * 0.3)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 140 * t) * 0.6 + lp(noise(n), 0.3) * 0.4) * np.exp(-t / 0.05)


def riser(len_s=1.2):
    n = int(SR * len_s)
    t = np.arange(n) / SR
    f = 200 + 900 * (t / len_s) ** 2
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.1 + lp(noise(n), 0.08) * 0.25
    return s * (t / len_s) ** 1.5


# ---------------------------------------------------------------- extra atoms (premium pass)
def whoom(len_s=0.9):
    """deep transition: sub sweep + air, peaks at the cut"""
    n = int(SR * len_s)
    t = np.arange(n) / SR
    u = t / len_s
    f = 38 + 70 * (1 - u)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u) ** 2
    air = lp(noise(n), 0.04 + 0.1 * 0.5) * np.sin(np.pi * u) ** 3
    return sub * 0.9 + air * 0.6


def motor(len_s=0.55):
    """card-reader transport motor whirr"""
    n = int(SR * len_s)
    t = np.arange(n) / SR
    e = np.minimum(1, t / 0.04) * np.minimum(1, (len_s - t) / 0.08)
    s = np.sin(2 * np.pi * 310 * t + 0.6 * np.sin(2 * np.pi * 47 * t)) * 0.25 + np.sin(2 * np.pi * 620 * t) * 0.08
    return (s + lp(noise(n), 0.15) * 0.12) * e


def creak(len_s=0.8):
    n = int(SR * len_s)
    t = np.arange(n) / SR
    f = 420 + 160 * np.sin(2 * np.pi * 1.3 * t)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (np.sin(2 * np.pi * 23 * t) > 0.6)
    return lp(s, 0.18) * np.sin(np.pi * t / len_s) * 0.16


def clunk():
    n = int(SR * 0.35)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 95 * t) * 0.8 + lp(noise(n), 0.4) * 0.5) * np.exp(-t / 0.06)


def blip(f0=2600):
    n = int(SR * 0.09)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * (f0 + 900 * t / 0.09) * t) * np.exp(-t / 0.03) * 0.22


def hum(len_s=2.0, f0=110):
    n = int(SR * len_s)
    t = np.arange(n) / SR
    e = np.minimum(1, t / 0.2) * np.minimum(1, (len_s - t) / 0.3)
    s = sum(np.sin(2 * np.pi * f0 * k * t) / k for k in (1, 2, 3, 5))
    return (s * 0.12 + data(len_s) * 0.6) * e


def buzz():
    n = int(SR * 0.5)
    t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 110 * t)) * 0.2
    return lp(s, 0.25) * np.minimum(1, (0.5 - t) / 0.05) * np.minimum(1, t / 0.005)


# ---------------------------------------------------------------- SFX timeline (abs frames, events from shots.tsx)
sfx = np.zeros(N)
place(sfx, impact(), 0, 0.7)
CUTS = [90, 270, 330, 480, 630, 780, 900, 1170, 1320, 1470, 1620, 1770, 1905]
for c in CUTS:
    place(sfx, whoom(0.9), c - 22, 0.55)
for c in [706, 958, 1522]:  # in-shot scene changes
    place(sfx, whoosh(0.4), c - 8, 0.3)
# swipes (rail): swipe shot, three identical swipes, clone test swipe, unused swipe
for fr in [6, 334, 380, 426, 708, 1528]:
    place(sfx, swipe(), fr, 0.8)
# keypad entry before the first swipe
for i, fr in enumerate([2, 5, 8]):
    place(sfx, click(2600 + i * 200), fr, 0.4)
# label / callout appearances: soft interface blips
for fr in [70, 74, 134, 136, 140, 190, 240, 280, 296, 360, 406, 452, 600, 606, 610, 640, 654, 740, 830, 834, 838, 842, 848, 940, 960, 980, 996, 1014, 1240, 1258, 1300, 1390, 1500, 1510, 1700, 1792, 1876]:
    place(sfx, blip(2200 + (fr % 7) * 150), fr, 0.5)
place(sfx, tape_clunk(), 228, 0.7)
place(sfx, data(1.4), 272, 0.8)  # read head over the domains
place(sfx, shimmer(1.4), 470, 0.6)  # "identical" brackets
# petrol pump: card in, motor, door creak + clunk, skimmer data
place(sfx, insert(), 545, 0.9)
place(sfx, motor(0.6), 552, 0.8)
place(sfx, creak(0.8), 560, 0.9)
place(sfx, clunk(), 584, 0.8)
place(sfx, data(1.0), 586, 0.8)
place(sfx, pop(), 598, 0.6)
# clone: writer data, approval
place(sfx, hum(1.6, 98), 636, 0.6)
place(sfx, motor(0.5), 682, 0.6)
place(sfx, approve(), 742, 1.0)
# chip reveal
place(sfx, shimmer(1.6), 812, 1.0)
place(sfx, riser(0.7), 880, 0.5)
# dip: card in, pins contact, code
place(sfx, insert(), 928, 0.9)
place(sfx, blip(3400), 932, 0.6)
place(sfx, data(0.6), 936, 0.6)
# network: packet out, bank checks, approval back, copy rejected
place(sfx, hum(2.1, 82), 964, 0.8)
for i in range(3):
    place(sfx, blip(2800 + i * 300), 1030 + i * 7, 0.7)
place(sfx, hum(1.4, 123), 1050, 0.6)
place(sfx, approve(), 1088, 1.0)
place(sfx, hum(1.2, 70), 1108, 0.5)
place(sfx, buzz(), 1144, 0.8)
place(sfx, impact(), 1146, 0.35)
# editorial page: marker + pen
place(sfx, whoosh(0.3, up=False), 1194, 0.25)
place(sfx, whoosh(0.5, up=False), 1374, 0.25)
# stripe peels and dissolves
place(sfx, creak(1.4), 1336, 0.5)
place(sfx, shimmer(1.2), 1400, 0.7)
# unused: x-ray, swipe, chip not used
place(sfx, data(0.8), 1530, 0.6)
place(sfx, error(), 1572, 0.7)
# dip scene: hesitation ✗, dip, contact, approval
place(sfx, error(), 1650, 0.55)
place(sfx, insert(), 1712, 0.9)
place(sfx, blip(3400), 1714, 0.6)
place(sfx, approve(), 1726, 1.0)
# pump error, move to the other machine, approval
place(sfx, error(), 1780, 0.75)
place(sfx, whoosh(0.5), 1826, 0.5)
place(sfx, insert(), 1880, 0.9)
place(sfx, motor(0.4), 1884, 0.6)
place(sfx, approve(), 1886, 1.0)
# outro
place(sfx, riser(1.1), 1880, 0.6)
place(sfx, impact(), 1921, 0.6)
place(sfx, shimmer(2.0), 1923, 1.2)

# ---------------------------------------------------------------- music bed (builds through the reel)
BPM = 96
beat = 60 / BPM
music = np.zeros(N)
# pad: Dm9-ish chord with slow swell
for f in [73.42, 110.0, 146.83, 174.61, 220.0, 329.63]:
    music += np.sin(2 * np.pi * f * t_all + rng.random() * 6) * 0.05 * (0.6 + 0.4 * np.sin(2 * np.pi * t_all / 8 + f))
# pulse: plucked 8ths on A, enters at 3 s, grows
pl = np.zeros(N)
n8 = int(SR * beat / 2)
k = 0
pitches = [220.0, 220.0, 261.63, 220.0, 293.66, 220.0, 261.63, 196.0]
for start in range(int(3 * SR), N, n8):
    tt = np.arange(min(n8, N - start)) / SR
    f = pitches[k % len(pitches)]
    pl[start : start + len(tt)] += np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.09) * 0.07
    k += 1
build = np.clip((t_all - 3) / 50, 0, 1)
music += pl * (0.4 + 0.6 * build)
# soft kick from 26 s (chip reveal) to the end
for start in range(int(warp(780) / FPS * SR), int(warp(1905) / FPS * SR), int(SR * beat)):
    tt = np.arange(int(SR * 0.3)) / SR
    kick = np.sin(2 * np.pi * (45 + 80 * np.exp(-tt * 25)) * tt) * np.exp(-tt / 0.12) * 0.22
    j = min(N, start + len(kick))
    music[start:j] += kick[: j - start]
# fade in/out, drop to the logo
music *= np.clip(t_all / 1.5, 0, 1) * np.clip((DUR - t_all) / 1.0, 0, 1)
music[int(warp(1902) / FPS * SR):] *= 0.6

# ---------------------------------------------------------------- optional VO + ducking
vo_path = "public/debit/vo.wav"
vo = np.zeros(N)
if os.path.exists(vo_path):
    with wave.open(vo_path) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1
        v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
    vo[: min(N, len(v))] = v[:N]
    lvl = np.sqrt(np.convolve(vo ** 2, np.ones(4800) / 4800, mode="same"))
    duck = 1 - 0.55 * np.clip(lvl / 0.05, 0, 1)
    duck = np.convolve(duck, np.ones(9600) / 9600, mode="same")
    music *= duck
    sfx *= 0.75 + 0.25 * duck

mix = music * 0.9 + sfx * 0.55 + vo * 1.0
peak = np.max(np.abs(mix))
mix = mix / max(peak, 1e-6) * 0.89
out = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
stereo = np.stack([out, out], axis=1)
with wave.open("public/debit/mix.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(stereo.tobytes())
print("wrote public/debit/mix.wav", DUR, "s", "with VO" if vo.any() else "(no VO yet)")
