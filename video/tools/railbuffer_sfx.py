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
DUR = 2400 / FPS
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

# ================= STORY EXTENSION (frames from src/railbuffer/story.tsx) =================
def crash(dur=2.2, slow=1.0):
    """steel headstocks slamming: low boom + clustered clanks + broadband burst"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = boom(dur) * 0.9
    for k, d in enumerate([0, 0.012, 0.03, 0.055]):
        c = metal_clank(dur, base=(0.8 + 0.17 * k) / slow, body=0.8)
        i = int(d * slow * SR)
        y[i:] += c[: n - i] * (0.7 - 0.12 * k)
    y += bandnoise(dur, 300, 7000) * np.exp(-t / (0.09 * slow)) * 0.9
    return y / (np.abs(y).max() + 1e-9)


def sparks_crackle(dur=0.9):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for _ in range(140):
        i = int(rng.random() ** 1.6 * (n - 400))
        y[i : i + 200] += bandnoise(200 / SR, 3000, 12000)[:200] * np.exp(-np.arange(200) / 30) * rng.random()
    return y * np.exp(-t / 0.5)


def groan(dur=3.0, f0=48):
    """metal under stress: slow, detuned, rough low tone"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 * (1 + 0.15 * np.sin(2 * np.pi * 0.7 * t) + 0.05 * rng.standard_normal(n).cumsum() / np.sqrt(n))
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = 2 * ((ph / (2 * np.pi)) % 1) - 1
    y = onepole_lp(saw, 600) * 0.7 + bandnoise(dur, 150, 1200) * 0.25
    y *= (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * t) ** 2) * np.sin(np.pi * t / dur) ** 0.6
    return y / (np.abs(y).max() + 1e-9)


def glitch(dur=0.8):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.sign(np.sin(2 * np.pi * (900 - 700 * t / dur) * t)) * 0.3
    y *= (np.floor(t * 40) % 2)
    y += bandnoise(dur, 2000, 9000) * 0.2 * (np.floor(t * 25) % 3 == 0)
    return y * np.exp(-t / 0.5)


def rewind(dur=2.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 300 + 2200 * (t / dur) ** 1.5
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = (np.sin(ph) * 0.3 + np.sin(ph * 1.5) * 0.15) * (0.5 + 0.5 * np.sin(2 * np.pi * 22 * t))
    y += bandnoise(dur, 1500, 8000) * 0.12
    return y * np.sin(np.pi * t / dur) ** 0.5


def tape_stop(dur=0.7):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 220 * (1 - t / dur) ** 2 + 20
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / 0.4) * 0.8


# X1: question riser, buffers glitched out of existence
add(whoosh(1.0, rising=True, lo=400, hi=8000), 1160, 0.22)
add(scan_tone(2.0), 1175, 0.07)
add(glitch(0.8), 1208, 0.18)
add(glitch(0.5), 1222, 0.12, 0.3)
# X2: real-time crash ripple + overriding groan
add(squeal, 1318, 0.09)
for j, pan in enumerate([0.5, 0.0, -0.5]):
    add(crash(2.2), 1335 + 5 * j, 0.75 - 0.12 * j, pan)
    add(sparks_crackle(0.9), 1335 + 5 * j, 0.18, pan)
add(groan(2.0, 52), 1356, 0.22)
# X3: slow-motion replay of the hero impact (pitched down, stretched)
add(whoosh(1.2, rising=True, lo=80, hi=1800), 1395, 0.25)
add(crash(3.2, slow=2.2), 1446, 0.8)
add(sparks_crackle(2.2), 1446, 0.12)
add(groan(3.5, 38), 1470, 0.2)
# X4: coach climbs, metal groans; freeze
add(groan(3.4, 44), 1565, 0.3)
add(metal_clank(1.6, base=0.7, body=1.0), 1600, 0.25, 0.3)
add(metal_clank(1.6, base=0.75, body=1.0), 1630, 0.2, -0.3)
add(tape_stop(0.7), 1664, 0.35)
add(boom(1.8), 1665, 0.35)
# X5: rewind, buffers snap back
add(rewind(2.0), 1685, 0.3)
add(metal_clank(0.9, base=1.6, body=0.2), 1735, 0.2)
# X6: split — crash (top) vs soft buffered thunk (bottom), same brake
add(whoosh(0.6, rising=True, lo=500, hi=9000), 1740, 0.2)
add(squeal, 1808, 0.07)
for j in range(3):
    add(metal_clank(1.3, base=0.95, body=0.9), 1822 + 5 * j, 0.3 - 0.06 * j, 0.4)
    add(crash(2.2), 1830 + 5 * j, 0.55 - 0.1 * j, -0.4)
    add(sparks_crackle(0.8), 1830 + 5 * j, 0.12, -0.4)
add(spring_compress(0.6), 1824, 0.12, 0.4)
add(groan(3.0, 50), 1852, 0.18, -0.4)
# X7: couplings stretch, departure, end card
add(metal_clank(1.2, base=1.1, body=0.6), 2070, 0.22)
add(metal_clank(1.2, base=1.15, body=0.5), 2078, 0.15)
add(whoosh(2.4, rising=False, lo=120, hi=5000), 2150, 0.25)
add(boom(3.0), 2286, 0.3)
add(drone(4.0), 2280, 0.1)

mix = np.stack([L, R], 1)
# level is set by the original 38.5 s so that section sounds unchanged;
# the louder story crashes are soft-limited instead of turning everything down
peak = np.abs(mix[: int(t_of(1155) * SR)]).max()
mix = mix / peak * 0.89
mix = np.where(np.abs(mix) > 0.8, np.sign(mix) * (0.8 + 0.19 * np.tanh((np.abs(mix) - 0.8) / 0.19)), mix)
out = Path(__file__).resolve().parents[1] / "public" / "railbuffer" / "sfx.wav"
with wave.open(str(out), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print("wrote", out, f"{DUR:.2f}s")
