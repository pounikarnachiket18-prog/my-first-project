"""Shared synthesis voices for the side-buffer videos (48 kHz mono float arrays)."""
import numpy as np

SR = 48000
rng = np.random.default_rng(42)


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


