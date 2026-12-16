"""Synthesise a subtle SFX bed that sits UNDER the original mix (which stays unchanged).

Every cue is tied to an event already in the reference (camera whips W1-W6, the REWIND,
card pop-ins, carriers moving, the hydraulic lift, the crack, crane lifts, set-down, the city at
night). Peaks are kept around -20 dBFS so the narration always leads.

  python tools/make_sfx.py      -> public/audio/sfx_bed.wav (48 kHz stereo, 63.934 s)
"""
import os, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
DUR = 63.934
N = int(SR * DUR)
rng = np.random.default_rng(7)
L = np.zeros(N)
R = np.zeros(N)


def one_pole_lp(x, fc):
    """Time-varying one-pole low-pass; fc may be an array (Hz)."""
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y


def bandpass(x, lo, hi):
    return one_pole_lp(x, hi) - one_pole_lp(x, lo)


def env_adsr(n, a, r, curve=2.0):
    t = np.linspace(0, 1, n)
    e = np.minimum(1, t / max(a, 1e-4)) * np.minimum(1, (1 - t) / max(r, 1e-4))
    return np.clip(e, 0, 1) ** curve


def add(sig, t0, gain_db, pan=0.0):
    i0 = int(t0 * SR)
    sig = sig[: max(0, N - i0)]
    g = 10 ** (gain_db / 20)
    L[i0:i0 + len(sig)] += sig * g * np.sqrt(0.5 * (1 - pan))
    R[i0:i0 + len(sig)] += sig * g * np.sqrt(0.5 * (1 + pan))


def whoosh(dur, up=True):
    n = int(dur * SR)
    noise = rng.standard_normal(n)
    t = np.linspace(0, 1, n)
    sweep = 300 + 3200 * (t if up else 1 - t) ** 1.5
    s = one_pole_lp(noise, sweep) - one_pole_lp(noise, sweep * 0.25)
    e = np.sin(np.pi * t) ** 1.6
    return s * e / (np.abs(s * e).max() + 1e-9)


def tape_rewind(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 900 + 2600 * (t / dur) ** 0.7
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = 0.5 * np.sign(np.sin(ph)) * 0.3 + 0.6 * bandpass(rng.standard_normal(n), 1500, 6000)
    s *= env_adsr(n, 0.05, 0.15, 1.0) * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * t))
    return s / (np.abs(s).max() + 1e-9)


def tick(freq=2400.0, dur=0.05):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t) * np.exp(-t * 90)
    return s / np.abs(s).max()


def rumble(dur, base=38.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * base * t + 0.6 * np.sin(2 * np.pi * 0.7 * t))
    s += 0.5 * np.sin(2 * np.pi * base * 2.02 * t) + 0.35 * one_pole_lp(rng.standard_normal(n), 160) * 6
    s *= 0.85 + 0.15 * np.sin(2 * np.pi * 9.5 * t)          # engine chug
    s *= env_adsr(n, 0.12, 0.18, 1.0)
    return s / (np.abs(s).max() + 1e-9)


def hiss(dur):
    n = int(dur * SR)
    s = bandpass(rng.standard_normal(n), 2500, 9000) * env_adsr(n, 0.15, 0.4, 1.2)
    return s / (np.abs(s).max() + 1e-9)


def crack():
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    snap = rng.standard_normal(n) * np.exp(-t * 28)
    body = np.sin(2 * np.pi * 52 * t) * np.exp(-t * 3.2)
    groan = one_pole_lp(rng.standard_normal(n), 220) * 8 * np.exp(-t * 1.6)
    s = 0.8 * snap + 0.9 * body + 0.5 * groan
    return s / np.abs(s).max()


def creak(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 95 + 25 * np.sin(2 * np.pi * 0.4 * t)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 6 * t) ** 2)
    s = s * env_adsr(n, 0.2, 0.3, 1.0)
    return s / (np.abs(s).max() + 1e-9)


def clank():
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((420, 9), (1130, 14), (2210, 22)))
    s += 0.4 * rng.standard_normal(n) * np.exp(-t * 60)
    return s / np.abs(s).max()


def thud():
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * (60 - 20 * t) * t) * np.exp(-t * 6) + 0.3 * one_pole_lp(rng.standard_normal(n), 300) * np.exp(-t * 10) * 5
    return s / np.abs(s).max()


def traffic_bed(dur):
    n = int(dur * SR)
    s = one_pole_lp(rng.standard_normal(n), 700) - one_pole_lp(rng.standard_normal(n), 80) * 0.3
    t = np.arange(n) / SR
    swish = bandpass(rng.standard_normal(n), 250, 2500)
    for k in range(int(dur * 1.6)):                         # passing cars
        c = rng.uniform(0, dur)
        s += 1.5 * np.exp(-((t - c) / 0.45) ** 2) * swish
    s *= env_adsr(n, 0.15, 0.2, 1.0)
    return s / (np.abs(s).max() + 1e-9)


# camera whips (REFERENCE_ANALYSIS section 2)
for t0, t1 in ((0.8, 1.8), (14.5, 16.3), (22.9, 25.1), (46.2, 48.2), (52.3, 54.0)):
    add(whoosh(min(1.2, t1 - t0) + 0.2), t0 - 0.1, -22, pan=0.2)
add(tape_rewind(0.75), 8.78, -24)                               # REWIND reverse montage
for t0 in (0.5, 6.0, 8.6, 9.9, 15.0, 18.9, 23.9, 27.0, 35.6, 42.8, 49.9, 51.9, 55.8, 58.8):   # card pop-ins
    add(tick(2600), t0, -30, pan=-0.3)
    add(tick(1800), t0 + 0.06, -34, pan=-0.3)
add(rumble(7.9), 25.1, -24, pan=0.15)                           # carriers crawl in under the bridge
add(hiss(1.6), 33.0, -28)                                       # hydraulic lift
add(crack(), 35.6, -19)                                         # the old deck cracks
add(creak(3.4), 36.3, -27)                                      # ... and bends into a V
for t0 in (42.9, 43.7, 44.9, 45.8):                             # cranes take the cut pieces
    add(clank(), t0, -28, pan=0.4 if t0 in (43.7, 45.8) else -0.4)
add(rumble(4.6, base=34.0), 47.4, -25, pan=-0.15)               # carriers return with the new deck
add(hiss(1.3), 51.9, -27)                                       # set down
add(thud(), 53.15, -24)
add(traffic_bed(8.0), 55.9, -30)                                # road open again: city at evening/night

mix = np.stack([L, R], axis=1)
peak = np.abs(mix).max()
lim = 10 ** (-18 / 20)
if peak > lim:
    mix *= lim / peak
fade = int(0.3 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
out = os.path.join(ROOT, "public", "audio", "sfx_bed.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print(out, f"peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS")
