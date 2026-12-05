"""Procedural sound design for the full film (32 s, 960 f), synced to film_full.py events.

All synthesised (no third-party samples). Layers:
  score    dark pad that tightens into tension once the machine heats (f480+) and resolves at the end
  ac       AC hum/fan while the AC is on; switch-off click + spin-down (13.8 s), click + spin-up (26.9 s)
  air      a whoosh for every 1.5 s burst of air (1.0 s pauses), matching the shader gating
  keypad   key beeps while the customer types (f211-278)
  joy      soft breath swell when he raises his arms (f280)
  cutaway  mechanical slide + clunk when the side panel and safe door open (f421)
  heat     rising electrical drone + fan strain (f480+)
  error    error tones on the screen switch (f612)
  fire     crackle + roar (f640-900) and smoke hiss
  room     room tone
Output: renders/audio/film_sfx.wav (48 kHz stereo).
"""
import os
import wave
import numpy as np

SR, FPS = 48000, 30
FRAMES = 960
DUR = FRAMES / FPS
N = int(SR * DUR)
rng = np.random.default_rng(21)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "renders", "audio")
os.makedirs(OUT, exist_ok=True)
t = np.arange(N) / SR
AIR_POWER = [(-3.0, 13.8), (26.9, 1e4)]
BLOW, PAUSE = 1.5, 1.0


def f2s(f):
    return int((f - 1) / FPS * SR)


def band(x, lo, hi):
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.clip((fr - lo) / (lo * 0.3 + 1), 0, 1) * np.clip((hi - fr) / (hi * 0.3 + 1), 0, 1)
    return np.fft.irfft(X * m, len(x))


def ramp(a, b):
    return np.clip((t - a) / max(b - a, 1e-6), 0, 1)


def norm(x, db):
    return x / (np.max(np.abs(x)) + 1e-9) * 10 ** (db / 20)


def stereo(x, pan=0.0, width_ms=0.0):
    l = x * np.sqrt(0.5 * (1 - pan))
    r = x * np.sqrt(0.5 * (1 + pan))
    d = int(width_ms * SR / 1000)
    if d:
        r = np.concatenate([np.zeros(d), r[:-d]])
    return np.stack([l, r], 1)


def click(at_s, lo=1500, hi=9000, n=900, dec=120):
    k = np.zeros(N)
    s = int(at_s * SR)
    if 0 <= s < N - n:
        k[s:s + n] = rng.standard_normal(n) * np.exp(-np.arange(n) / dec)
    return band(k, lo, hi)


def tone(at_s, f, dur, decay=6.0):
    x = np.zeros(N)
    s = int(at_s * SR)
    L = min(int(dur * SR), N - s)
    if L <= 0:
        return x
    tb = np.arange(L) / SR
    x[s:s + L] = np.sin(2 * np.pi * f * tb) * np.exp(-tb * decay) * np.hanning(L) ** 0.1
    return x


L = {}
power = sum(np.clip((t - a) / 0.1, 0, 1) * np.clip((b - t) / 0.1, 0, 1) for a, b in AIR_POWER)
power = np.clip(power, 0, 1)

# --- score
heat = ramp(16.0, 17.0) * 0.6 + ramp(20.0, 23.0) * 0.4
pad = np.zeros(N)
for f0, a in [(73.42, 1.0), (110.0, 0.7), (174.61, 0.55), (261.63, 0.35), (329.63, 0.25)]:
    for det in (-0.25, 0.0, 0.3):
        pad += a * np.sin(2 * np.pi * f0 * 2 ** (det / 48) * t + rng.uniform(0, 6.28)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t + f0))
tens = np.zeros(N)
for f0 in (77.78, 116.54, 155.56):  # Eb cluster against D = tension
    tens += np.sin(2 * np.pi * f0 * t + rng.uniform(0, 6)) * (0.5 + 0.5 * np.sin(2 * np.pi * 4.5 * t))
pulse = np.sin(2 * np.pi * 36.7 * t) * np.exp(-(t % 0.75) * 5) * heat
score = norm(band(pad, 50, 2200), -18) * (1 - 0.4 * heat)[None].T[:, 0] + norm(band(tens, 50, 1500), -23) * heat + norm(pulse, -20)
score *= np.clip(t / 1.5, 0, 1)
L["score"] = stereo(score, 0, 12)

# opening sub hit
imp = np.sin(2 * np.pi * (48 * np.exp(-t * 3) + 28) * t) * np.exp(-t * 2.2)
L["impact"] = stereo(norm(imp, -11))

# --- AC hum + fan follow power; spin-down/up
hum = 0.6 * np.sin(2 * np.pi * 100 * t) + 0.3 * np.sin(2 * np.pi * 200 * t) + 0.15 * np.sin(2 * np.pi * 50 * t)
fan = band(rng.standard_normal(N), 120, 900)
spin = np.zeros(N)
for a, b in AIR_POWER:
    for at, up in ((a, True), (b, False)):
        if 0 < at < DUR:
            spin += click(at, 800, 6000, 1400, 200) * 3
            seg = (t >= at) & (t < at + 1.2)
            tt = t[seg] - at
            fr = (90 + 160 * tt / 1.2) if up else (250 - 180 * tt / 1.2)
            spin[seg] += np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.hanning(seg.sum()) * 0.5
L["ac"] = stereo((norm(hum, -38) + norm(fan, -34)) * power + norm(spin, -24), -0.15)

# --- air bursts: same gating as the shader (te = t at the outlet, ~0.2 s to reach mid-frame)
te = t - 0.2
c = np.mod(te - AIR_POWER[0][0], BLOW + PAUSE)
gate = np.clip(c / 0.12, 0, 1) * np.clip((BLOW - c) / 0.25, 0, 1)
pw = sum(np.clip((te - a) / 0.12, 0, 1) * np.clip((b - te) / 0.12, 0, 1) for a, b in AIR_POWER)
g = np.convolve(gate * np.clip(pw, 0, 1), np.hanning(2400) / np.hanning(2400).sum(), "same")
air = band(rng.standard_normal(N), 450, 6500)
L["air"] = stereo(norm(air * g * (0.85 + 0.15 * np.sin(2 * np.pi * 0.37 * t)), -22), 0, 18)

# --- keypad beeps while typing
kp = np.zeros(N)
for fr in range(214, 278, 10):
    kp += tone((fr - 1) / FPS, 1320, 0.08, 10) + click((fr - 1) / FPS, 2000, 8000, 400, 50) * 2
L["keypad"] = stereo(norm(kp, -24), 0.3)

# --- joy: breathy swell as arms go up
joy = band(rng.standard_normal(N), 300, 2500) * np.exp(-((t - 9.6) / 0.45) ** 2)
L["joy"] = stereo(norm(joy, -30), 0.05)

# --- cutaway mechanics (panel slide f421-437, door f421-443)
mech = band(rng.standard_normal(N), 200, 3000) * np.exp(-((t - 14.3) / 0.25) ** 2)
mech += click(14.55, 100, 2500, 3000, 500) * 4 + click(14.75, 300, 4000, 2000, 300) * 3
creak = np.zeros(N)
seg = (t >= 14.0) & (t < 14.75)
tt = t[seg] - 14.0
creak[seg] = np.sin(2 * np.pi * np.cumsum(420 - 120 * tt) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * tt)) * np.hanning(seg.sum())
L["cutaway"] = stereo(norm(mech, -18) + norm(creak, -32), -0.1)

# --- heat: electrical drone + strained fan
drone = (np.sin(2 * np.pi * 120 * t) + 0.5 * np.sign(np.sin(2 * np.pi * 60 * t)) * 0.3) * heat
whine = np.sin(2 * np.pi * (2600 + 400 * heat) * t) * heat * ramp(16.5, 22)
cool = 1 - 0.6 * ramp(28.5, 32)
L["heat"] = stereo((norm(band(drone, 60, 2000), -28) + norm(whine, -40)) * cool, 0.1)

# --- error tones at the screen switch (f612)
e0 = (612 - 1) / FPS
err = tone(e0, 880, 0.18, 3) + tone(e0 + 0.22, 660, 0.18, 3) + tone(e0 + 0.44, 440, 0.4, 2)
err += band(rng.standard_normal(N), 1000, 8000) * np.exp(-np.clip(t - e0, 0, None) * 30) * (t >= e0)
L["error"] = stereo(norm(err, -19), 0.0)

# --- fire + smoke
fire_g = ramp(21.3, 22.3) * (1 - 0.7 * ramp(27.7, 30.7))
crack = np.zeros(N)
for _ in range(900):
    s = rng.uniform(21.0, DUR)
    crack += click(s, 1500, 9000, 300, rng.uniform(15, 60)) * rng.uniform(0.2, 1.0)
roar = band(rng.standard_normal(N), 60, 700) * (0.7 + 0.3 * np.sin(2 * np.pi * 1.7 * t) * np.sin(2 * np.pi * 0.6 * t))
smoke_g = ramp(20.0, 23.7) * (1 - 0.45 * ramp(28.3, 32))
hiss = band(rng.standard_normal(N), 3000, 11000)
L["fire"] = stereo((norm(crack, -22) + norm(roar, -24)) * fire_g + norm(hiss, -36) * smoke_g, -0.05, 10)

# --- room tone
L["room"] = stereo(norm(band(rng.standard_normal(N), 40, 300), -44), 0, 25)


def write(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


mix = sum(L.values())
mix[-int(0.6 * SR):] *= np.linspace(1, 0.5, int(0.6 * SR))[:, None]
mix = norm(mix, -1.5)
write(os.path.join(OUT, "film_sfx.wav"), mix)
print("wrote", os.path.join(OUT, "film_sfx.wav"))
