"""Synthesised sound design for the Indian Railways side-buffer video.

Writes video/public/railbuffer/sfx.wav (48 kHz stereo, 38.5 s). The recorded
train layers (pass-by clatter + running ambience) are mixed in Remotion; this
file adds whooshes, the X-ray scan, buffer impacts, spring compression and a
low drone under the cutaway. Event frames mirror src/railbuffer/timeline.ts
and cutaway.tsx (30 fps).

    python3 tools/railbuffer_sfx.py
"""
import wave
from pathlib import Path

import numpy as np

SR = 48000
FPS = 30
DUR = 1155 / FPS
N = int(SR * DUR)
rng = np.random.default_rng(42)
L = np.zeros(N)
R = np.zeros(N)


def t_of(frames):
    return frames / FPS


def add(sig, at_frame, gain=1.0, pan=0.0):
    i = int(t_of(at_frame) * SR)
    sig = sig[: max(0, N - i)]
    gl, gr = gain * np.sqrt(0.5 * (1 - pan)), gain * np.sqrt(0.5 * (1 + pan))
    L[i : i + len(sig)] += sig * gl
    R[i : i + len(sig)] += sig * gr


def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for k in range(len(x)):
        acc = (1 - a) * x[k] + a * acc
        y[k] = acc
    return y


def bandnoise(dur, lo, hi):
    n = int(dur * SR)
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    spec[(f < lo) | (f > hi)] = 0
    x = np.fft.irfft(spec, n)
    return x / (np.abs(x).max() + 1e-9)


def env(n, attack, release, shape=2.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(attack, 1e-4)) * np.exp(-np.maximum(0, t - attack) / release)
    return e**shape if shape != 1 else e


def whoosh(dur, rising=True, lo=200, hi=6000):
    n = int(dur * SR)
    x = rng.standard_normal(n)
    t = np.linspace(0, 1, n)
    # time-varying lowpass sweep via chunked one-pole
    cut = lo + (hi - lo) * (t if rising else 1 - t) ** 1.5
    y = np.zeros(n)
    acc = 0.0
    for k in range(n):
        a = np.exp(-2 * np.pi * cut[k] / SR)
        acc = (1 - a) * x[k] + a * acc
        y[k] = acc
    amp = np.sin(np.pi * t) ** 1.6 if not rising else t**2.2 * (1 - np.clip((t - 0.9) / 0.1, 0, 1))
    y *= amp
    return y / (np.abs(y).max() + 1e-9)


def metal_clank(dur=1.4, base=1.0, body=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    # low thump of two buffer faces meeting
    thump = np.sin(2 * np.pi * (55 * base) * t * (1 + 0.6 * np.exp(-t * 30))) * np.exp(-t * 9) * body
    # inharmonic ring of heavy cast steel
    ring = sum(a * np.sin(2 * np.pi * f * base * t + p) * np.exp(-t * d)
               for f, a, d, p in [(312, 0.5, 7, 0.1), (743, 0.35, 9, 1.3), (1268, 0.25, 12, 2.1), (1937, 0.18, 16, 0.7), (2851, 0.1, 22, 2.9)])
    click = bandnoise(dur, 800, 9000) * np.exp(-t * 60) * 0.6
    y = thump * 0.9 + ring * 0.6 + click
    return y / (np.abs(y).max() + 1e-9)


def spring_compress(dur=1.0, release=False):
    """creaking coil under load: dense filtered grains + a falling resonance"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    k = t / dur
    f0 = (180 + 140 * k) if release else (320 - 160 * k)
    phase = 2 * np.pi * np.cumsum(f0) / SR
    tone = np.sin(phase) * 0.25 + np.sin(phase * 2.71) * 0.12
    grains = bandnoise(dur, 900, 4000) * (0.5 + 0.5 * np.sin(2 * np.pi * (38 + 20 * k) * t)) * 0.35
    amp = np.sin(np.pi * np.clip(k, 0, 1)) ** 0.8
    y = (tone + grains) * amp
    if release:
        # springy settle at the end
        tail = np.sin(2 * np.pi * 140 * t) * np.exp(-t * 6) * 0.3
        y = y + tail[::-1] * 0 + 0
    return y / (np.abs(y).max() + 1e-9)


def scan_tone(dur=2.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 420 + 380 * np.sin(np.pi * t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = (np.sin(ph) * 0.5 + np.sin(ph * 2) * 0.2) * (0.5 + 0.5 * np.sin(2 * np.pi * 6 * t)) * np.sin(np.pi * t / dur) ** 2
    return y


def boom(dur=2.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * 42 * t * (1 + 0.8 * np.exp(-t * 8))) * np.exp(-t * 2.2)
    y += bandnoise(dur, 30, 400) * np.exp(-t * 5) * 0.4
    return y / (np.abs(y).max() + 1e-9)


def drone(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = (np.sin(2 * np.pi * 55 * t) * 0.5 + np.sin(2 * np.pi * 82.4 * t) * 0.3 + np.sin(2 * np.pi * 110.3 * t) * 0.15)
    y *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t)
    y += bandnoise(dur, 200, 900) * 0.06
    fade = np.minimum(1, t / 1.2) * np.minimum(1, (dur - t) / 1.5)
    return y * fade


# ---------------- placement ----------------
# S2: push-in whoosh towards the coach gap
add(whoosh(1.9, rising=True, lo=150, hi=5000), 92, 0.32, -0.2)
add(metal_clank(1.2, base=1.3, body=0.3), 150, 0.12)
# B: X-ray scan
add(scan_tone(2.8), 242, 0.08)
# C: label reveal
add(whoosh(0.6, rising=True, lo=800, hi=9000), 322, 0.18)
add(metal_clank(0.8, base=2.4, body=0.0), 340, 0.07)
# D: pull out
add(whoosh(2.2, rising=False, lo=120, hi=4000), 452, 0.28, 0.2)
# E: brake squeal + clanks rippling down the train, then rebounds
sq_t = np.arange(int(1.7 * SR)) / SR
squeal = (np.sin(2 * np.pi * 2870 * sq_t + 3 * np.sin(2 * np.pi * 7 * sq_t)) * 0.4 + bandnoise(1.7, 2000, 5000) * 0.3) * np.sin(np.pi * sq_t / 1.7) ** 1.5
add(squeal, 618, 0.06)
for j, pan in enumerate([0.5, 0.0, -0.5]):
    add(metal_clank(1.6, base=1.0 - 0.06 * j, body=1.0), 632 + 4 * j, 0.55 - 0.1 * j, pan)
    add(metal_clank(1.0, base=1.08, body=0.5), 632 + 4 * j + 24, 0.2, pan)
# F: swing whoosh, slow-motion compressions at the hero joint
add(whoosh(1.8, rising=False, lo=150, hi=4500), 680, 0.25, -0.3)
for a in (716, 786):
    add(metal_clank(1.4, base=0.9, body=1.0), a, 0.38)
    add(spring_compress(0.55), a + 2, 0.16)
    add(spring_compress(0.6, release=True), a + 18, 0.12)
# into the cut: riser + boom
add(whoosh(1.3, rising=True, lo=200, hi=9000), 802, 0.4)
add(boom(2.6), 838, 0.5)
# G: drone bed + three compression cycles (cutaway local 58/150/232)
add(drone(DUR - t_of(840)), 840, 0.13)
for lf in (58, 150, 232):
    a = 840 + lf
    add(metal_clank(1.2, base=0.95, body=0.8), a, 0.3)
    add(spring_compress(1.0), a + 2, 0.22)
    add(spring_compress(1.05, release=True), a + 40, 0.18)
add(boom(2.0), 1140, 0.18)

mix = np.stack([L, R], 1)
peak = np.abs(mix).max()
mix = mix / peak * 0.89
out = Path(__file__).resolve().parents[1] / "public" / "railbuffer" / "sfx.wav"
with wave.open(str(out), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print("wrote", out, f"{DUR:.2f}s")
