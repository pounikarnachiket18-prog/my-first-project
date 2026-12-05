"""Procedural sound design for Scene 01 (8 s), synced to the Blender frame events.

Layers (all synthesised, no third-party samples):
  score      low cinematic pad (D minor 9, slow swell) + sub pulse + riser into the reveal
  impact     deep sub hit on the cold open
  ac_hum     AC fan/compressor ambience (hum + band-limited fan noise), lifts when air is on
  louver     servo whine + start/stop clicks while the louver swings (f18–48)
  air        airflow whoosh as the air switches on (f46) then steady cold hiss
  crane      soft camera whoosh during the crane move (f90–160)
  keypad     ATM key beeps on the press frames (f110, f165, f215)
  room       low room tone
Output: renders/audio/scene01_sfx.wav (48 kHz stereo) + stems.
"""
import os
import wave
import numpy as np

SR = 48000
FPS = 30
DUR = 8.0
N = int(SR * DUR)
rng = np.random.default_rng(11)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "renders", "audio")
os.makedirs(OUT, exist_ok=True)
t = np.arange(N) / SR


def f2s(f):
    return int((f - 1) / FPS * SR)


def band(x, lo, hi):
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.clip((fr - lo) / (lo * 0.3 + 1), 0, 1) * np.clip((hi - fr) / (hi * 0.3 + 1), 0, 1)
    return np.fft.irfft(X * m, len(x))


def env(a, b, attack, release, total=N):
    e = np.zeros(total)
    a, b = int(a), int(b)
    at, rl = int(attack), int(release)
    e[a:b] = 1.0
    if at:
        e[a:a + at] = np.linspace(0, 1, at) ** 2
    if rl:
        e[max(b - rl, a):b] = np.linspace(1, 0, b - max(b - rl, a)) ** 2
    return e


def norm(x, db):
    p = np.max(np.abs(x)) + 1e-9
    return x / p * 10 ** (db / 20)


def stereo(x, pan=0.0, width=0.0):
    l = x * np.sqrt(0.5 * (1 - pan))
    r = x * np.sqrt(0.5 * (1 + pan))
    if width:
        d = int(width * SR / 1000)
        r = np.concatenate([np.zeros(d), r[:-d]]) if d else r
    return np.stack([l, r], 1)


layers = {}

# score: Dm9 pad (D2 A2 F3 C4 E4) with detuned partials, slow swell
pad = np.zeros(N)
for f0, a in [(73.42, 1.0), (110.0, 0.7), (174.61, 0.55), (261.63, 0.35), (329.63, 0.25)]:
    for det in (-0.25, 0.0, 0.3):
        f = f0 * 2 ** (det / 12 / 4)
        pad += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t + f0))
pad = band(pad, 50, 2200) * (0.25 + 0.75 * np.clip(t / 3.5, 0, 1))
pulse = np.sin(2 * np.pi * 36.7 * t) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 0.5 * t))) * np.exp(-((t % 2.0)) * 2.5)
riser = band(rng.standard_normal(N), 1500, 9000) * env(f2s(120), f2s(200), f2s(150) - f2s(120), 0.25 * SR) * np.clip((t - 4) / 2.6, 0, 1) ** 2
score = norm(pad, -17) + norm(pulse, -24) + norm(riser, -30)
layers["score"] = stereo(score, 0, 12)

# impact on frame 1
imp = np.sin(2 * np.pi * (48 * np.exp(-t * 3) + 28) * t) * np.exp(-t * 2.2)
imp += band(rng.standard_normal(N), 30, 400) * np.exp(-t * 8) * 0.6
layers["impact"] = stereo(norm(imp, -9))

# AC hum
hum = 0.6 * np.sin(2 * np.pi * 100 * t) + 0.3 * np.sin(2 * np.pi * 200 * t) + 0.15 * np.sin(2 * np.pi * 50 * t)
fan = band(rng.standard_normal(N), 120, 900)
lift = 0.55 + 0.45 * np.clip((t - (46 / FPS)) / 1.2, 0, 1)
layers["ac_hum"] = stereo(norm(hum, -40) + norm(fan, -36) * lift, -0.15)

# louver servo (f18 -> f48)
a, b = f2s(18), f2s(48)
seg = np.zeros(N)
tt = np.arange(b - a) / SR
fm = 210 + 90 * tt / tt[-1]
ph = 2 * np.pi * np.cumsum(fm) / SR
whine = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3.1 * ph)) * (0.7 + 0.3 * np.sin(2 * np.pi * 37 * tt))
seg[a:b] = whine * np.hanning(b - a) ** 0.3
for c in (a, b):
    k = np.zeros(N)
    k[c:c + 900] = rng.standard_normal(900) * np.exp(-np.arange(900) / 120)
    seg += band(k, 1500, 9000) * 3
layers["louver"] = stereo(norm(seg, -27), -0.2)

# air on (f46): whoosh swell then steady hiss
air = band(rng.standard_normal(N), 500, 6000)
sw = env(f2s(46), N, 0.7 * SR, 0) * (1 + 1.3 * np.exp(-np.clip(t - 46 / FPS - 0.5, 0, None) * 1.6))
mod = 0.8 + 0.2 * np.sin(2 * np.pi * 0.37 * t) * np.sin(2 * np.pi * 0.13 * t + 1)
layers["air"] = stereo(norm(air * sw * mod, -25), 0, 18)

# crane whoosh (f90 -> f165)
cw = band(rng.standard_normal(N), 250, 2500) * env(f2s(90), f2s(170), f2s(130) - f2s(90), f2s(170) - f2s(130))
layers["crane"] = stereo(norm(cw, -31), 0.25, 8)

# keypad beeps
kp = np.zeros(N)
for fr in (110, 165, 215):
    s0 = f2s(fr)
    L = int(0.075 * SR)
    tb = np.arange(L) / SR
    kp[s0:s0 + L] += np.sin(2 * np.pi * 1320 * tb) * np.hanning(L) ** 0.2 * np.exp(-tb * 10)
    clk = rng.standard_normal(400) * np.exp(-np.arange(400) / 50)
    kp[s0:s0 + 400] += band(np.pad(clk, (0, N - 400)), 2000, 8000)[:400] * 2
layers["keypad"] = stereo(norm(kp, -24), 0.3)

# room tone
room = band(rng.standard_normal(N), 40, 300)
layers["room"] = stereo(norm(room, -44), 0, 25)


def write(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


mix = sum(layers.values())
fade = np.ones(N)
fade[-int(0.25 * SR):] = np.linspace(1, 0.6, int(0.25 * SR))
mix *= fade[:, None]
mix = norm(mix, -1.5)
os.makedirs(os.path.join(OUT, "stems_scene01"), exist_ok=True)
for k, v in layers.items():
    write(os.path.join(OUT, "stems_scene01", f"{k}.wav"), v)
write(os.path.join(OUT, "scene01_sfx.wav"), mix)
print("wrote", os.path.join(OUT, "scene01_sfx.wav"))
