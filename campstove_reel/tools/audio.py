"""Procedural sound design for the camp-stove reel (numpy only, no samples).

Every cue is placed on the same frame numbers the Blender shots use, so the
sounds land on the actions.  Output: assets/audio/sfx.wav (48 kHz stereo, 25 s).
"""
import os
import wave

import numpy as np
from scipy.signal import lfilter

SR = 48000
FPS = 30
DUR = 27.5          # 25 s story + 2.5 s logo end card
STORY_END = 25.0
N = int(SR * DUR)
rng = np.random.default_rng(7)
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "audio")
os.makedirs(OUT, exist_ok=True)

# shot start frames (must match blender/shots.py order and lengths)
LENS = [75, 75, 60, 60, 45, 45, 45, 45, 45, 90, 45, 60, 60]
START = np.cumsum([0] + LENS[:-1])
S = {f"s{i + 1:02d}": int(v) for i, v in enumerate(START)}

L = np.zeros(N)
R = np.zeros(N)


def t_of(frame):
    return frame / FPS


def put(sig, frame, gain=1.0, pan=0.0):
    i = int(t_of(frame) * SR)
    if i >= N:
        return
    n = min(len(sig), N - i)
    gl = gain * np.sqrt(0.5 * (1 - pan))
    gr = gain * np.sqrt(0.5 * (1 + pan))
    L[i:i + n] += sig[:n] * gl
    R[i:i + n] += sig[:n] * gr


def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def lp_fast(x, fc):
    """Two cascaded one-pole low-passes (12 dB/oct)."""
    a = np.exp(-2 * np.pi * fc / SR)
    y = lfilter([1 - a], [1, -a], x)
    return lfilter([1 - a], [1, -a], y)


def bandpass(x, lo, hi):
    return lp_fast(x, hi) - lp_fast(x, lo)


def env(n, a=0.002, d=0.1, sustain=0.0, curve=4.0):
    t = np.arange(n) / SR
    e = np.minimum(1.0, t / max(a, 1e-4))
    e *= np.exp(-np.maximum(0, t - a) * curve / max(d, 1e-4)) * (1 - sustain) + sustain
    return e


def noise(sec):
    return rng.standard_normal(int(sec * SR))


def pink(sec):
    n = int(sec * SR)
    f = np.fft.rfftfreq(n, 1 / SR)
    spec = (rng.standard_normal(len(f)) + 1j * rng.standard_normal(len(f))) / np.maximum(f, 20) ** 0.5
    x = np.fft.irfft(spec, n)
    return x / np.abs(x).max()


def metal_ring(sec, freqs, decay=0.3, gain=1.0):
    t = np.arange(int(sec * SR)) / SR
    x = np.zeros_like(t)
    for i, f in enumerate(freqs):
        x += np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * (3 + i * 1.5) / decay) / (1 + i * 0.6)
    return x * gain


# ---- sound recipes ---------------------------------------------------------------
def snip():
    """Scissor blades closing through thin aluminium: crunchy transient + small ring."""
    n = noise(0.09)
    x = bandpass(n, 1800, 9000) * env(len(n), 0.001, 0.05, curve=5)
    x += metal_ring(0.18, [3150, 4720, 6900], 0.08, 0.25)[:len(x)] if False else 0
    ring = metal_ring(0.2, [3300, 5100, 7400], 0.07, 0.18)
    out = np.zeros(len(ring))
    out[:len(x)] += x
    return out + ring


def tick():
    n = noise(0.05)
    x = bandpass(n, 2500, 12000) * env(len(n), 0.0005, 0.02, curve=6)
    return x + metal_ring(0.05, [5200, 8100], 0.02, 0.15)


def crinkle(sec=0.4):
    n = noise(sec)
    grains = (rng.random(len(n)) < 0.004).astype(float)
    g = lp_fast(grains, 3000) * 30
    x = bandpass(n, 2000, 10000) * np.clip(g, 0, 1)
    return x * env(len(n), 0.02, sec, sustain=0.0, curve=2)


def clunk(freqs=(620, 1350, 2240, 3700), decay=0.25):
    n = noise(0.03)
    hit = bandpass(n, 400, 6000) * env(len(n), 0.0005, 0.01)
    ring = metal_ring(0.6, list(freqs), decay, 0.35)
    ring[:len(hit)] += hit
    return ring


def whoosh(sec=0.7, lo=200, hi=2500):
    n = noise(sec)
    t = np.linspace(0, 1, len(n))
    x = bandpass(n, lo, hi) * np.sin(np.pi * t) ** 2
    return x


def pour(sec):
    n = noise(sec)
    trickle = bandpass(n, 600, 3500)
    t = np.arange(len(n)) / SR
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 13 * t + np.sin(2 * np.pi * 3.1 * t) * 2)
    bubbles = np.zeros(len(n))
    for _ in range(int(sec * 25)):
        p = rng.integers(0, len(n) - 4000)
        f0 = rng.uniform(500, 1400)
        tt = np.arange(3000) / SR
        bubbles[p:p + 3000] += np.sin(2 * np.pi * (f0 * tt + 900 * tt * tt * 40)) * np.exp(-tt * 60) * 0.3
    e = np.minimum(1, t / 0.08) * np.minimum(1, (sec - t) / 0.15)
    return (trickle * am * 0.6 + bubbles) * e


def squeeze():
    n = noise(0.35)
    t = np.arange(len(n)) / SR
    creak = np.sin(2 * np.pi * (180 + 60 * t) * t) * (rng.random(len(n)) < 0.02)
    x = bandpass(n, 300, 2500) * 0.3 + lp_fast(creak, 2000) * 3
    return x * env(len(n), 0.03, 0.3, curve=3)


def match_strike():
    n = noise(0.25)
    scratch = bandpass(n, 1500, 9000) * env(len(n), 0.005, 0.12, curve=3)
    flare = bandpass(noise(0.6), 150, 1800) * env(int(0.6 * SR), 0.04, 0.5, curve=3) * 0.8
    out = np.zeros(len(flare))
    out[:len(scratch)] += scratch
    return out + flare


def ignite():
    sec = 0.9
    n = noise(sec)
    t = np.arange(len(n)) / SR
    body = lp_fast(n, 700) * 4.0 * env(len(n), 0.03, 0.6, sustain=0.15, curve=3)
    thump = np.sin(2 * np.pi * (70 + 40 * np.exp(-t * 20)) * t) * np.exp(-t * 9) * 0.7
    return body + thump


def flame_bed(sec, level_fn, roar=False):
    """Continuous flame hiss / roar; level_fn(t) gives a 0..1 envelope."""
    n = pink(sec)
    hiss = bandpass(rng.standard_normal(len(n)), 1200, 7000) * 0.25
    low = lp_fast(n, 380 if roar else 600) * (3.0 if roar else 1.6)
    t = np.arange(len(n)) / SR
    flutter = 1 + 0.18 * np.sin(2 * np.pi * 9 * t + np.sin(2 * np.pi * 1.3 * t)) + 0.1 * np.sin(2 * np.pi * 17 * t)
    lv = np.array([level_fn(v) for v in t[::480]])
    lv = np.interp(t, t[::480], lv)
    return (low * flutter + hiss) * lv


def boil(sec, level_fn):
    n = len(np.arange(int(sec * SR)))
    x = np.zeros(n)
    t = np.arange(n) / SR
    for _ in range(int(sec * 70)):
        p = rng.integers(0, n - 3000)
        if rng.random() > level_fn(p / SR):
            continue
        f0 = rng.uniform(300, 1100)
        tt = np.arange(2500) / SR
        x[p:p + 2500] += np.sin(2 * np.pi * (f0 * tt + 2500 * tt * tt * 30)) * np.exp(-tt * 70) * rng.uniform(0.1, 0.35)
    x += bandpass(rng.standard_normal(n), 800, 5000) * 0.05 * np.array([level_fn(v) for v in t])
    return x


def chirp_bird():
    sec = rng.uniform(0.25, 0.5)
    t = np.arange(int(sec * SR)) / SR
    notes = rng.integers(2, 5)
    x = np.zeros_like(t)
    seg = len(t) // notes
    for k in range(notes):
        tt = t[:seg]
        f0 = rng.uniform(2800, 4200)
        sw = rng.uniform(-1500, 1800)
        ph = 2 * np.pi * (f0 * tt + sw * tt * tt / (2 * tt[-1]))
        x[k * seg:(k + 1) * seg] += np.sin(ph + 0.8 * np.sin(2 * np.pi * 40 * tt)) * np.sin(np.pi * tt / tt[-1]) ** 2
    return x


# ---- build the mix ------------------------------------------------------------------
def main():
    # outdoor ambience: wind + distant birds
    w = pink(DUR)
    t = np.arange(N) / SR
    gust = 0.55 + 0.45 * np.sin(2 * np.pi * 0.07 * t + 1) * np.sin(2 * np.pi * 0.023 * t)
    windL = lp_fast(w, 500) * gust
    windR = lp_fast(np.roll(w, 9000), 500) * gust[::-1]
    swell = (1 + 0.8 * np.exp(-((t - t_of(S["s07"] + 15)) / 1.0) ** 2) + 0.6 * np.exp(-((t - 23.5) / 1.5) ** 2)) * np.clip((26.2 - t) / 1.2, 0.0, 1.0)
    L[:] += windL * 0.22 * swell
    R[:] += windR * 0.22 * swell
    for sec in (0.8, 3.6, 6.9, 11.8, 13.2, 19.0, 22.4):
        put(chirp_bird(), sec * FPS, 0.035, pan=rng.uniform(-0.8, 0.8))

    # s01: cans set the scene - light aluminium tap
    put(clunk((1900, 3400, 5200), 0.12), S["s01"] + 6, 0.10, -0.2)
    # s02: scissors snip round the can, then the body lifts off
    s2 = S["s02"]
    put(whoosh(0.4, 600, 4000), s2 - 4, 0.15)
    for k in range(6):
        f = 4.5 + 9 * k
        if 2 <= f <= 54:
            put(snip(), s2 + f, 0.55, 0.15)
    put(crinkle(1.6), s2 + 6, 0.18, 0.1)
    put(clunk((2300, 4100, 6100), 0.15), s2 + 55, 0.25, 0.0)
    put(whoosh(0.5, 900, 5000), s2 + 56, 0.10)
    # s03 / s04: centre hole, then the ring of pinholes
    s3, s4 = S["s03"], S["s04"]
    put(tick(), s3 + 14, 0.7)
    put(crinkle(0.25), s3 + 14, 0.2)
    for i in range(4):
        put(tick(), s3 + 30 + 7 * i + 3.2, 0.45, rng.uniform(-0.3, 0.3))
    for i in range(4, 20):
        f = (i - 4 + 0.45) * 52 / 16
        put(tick(), s4 + f, 0.40, rng.uniform(-0.4, 0.4))
    # s05: snipping notches
    s5 = S["s05"]
    for k in range(1, 17):
        put(snip(), s5 + (k - 0.5) / 16 * 42, 0.32, 0.1)
    # s06: halves pressed together
    s6 = S["s06"]
    put(whoosh(0.6, 300, 2500), s6 + 2, 0.12)
    put(clunk((880, 1720, 2900, 4300), 0.3), s6 + 27, 0.5)
    put(crinkle(0.3), s6 + 28, 0.25)
    # s07: transition outdoors
    put(whoosh(1.1, 150, 1500), S["s07"] - 6, 0.22)
    put(clunk((1100, 2200, 3600), 0.2), S["s07"] + 4, 0.15)
    # s08: bottle squeeze + pour
    s8 = S["s08"]
    put(squeeze(), s8 + 6, 0.5)
    put(pour(0.65), s8 + 15, 0.45)
    # s09: match + ignition
    s9 = S["s09"]
    put(match_strike(), s9 - 3, 0.35)
    put(ignite(), s9 + 16, 0.55)
    # continuous flame: from ignition to the end
    a = t_of(s9 + 16)

    def lvl(tt):
        T = tt + a
        jets = np.clip((T - t_of(S["s10"] + 62)) / 0.9, 0, 1)
        base = 0.45 + 0.25 * np.clip((T - a) / 0.5, 0, 1)
        fade = np.clip((STORY_END - T) / 0.8, 0, 1)
        return (base * (1 - jets) + 1.0 * jets) * fade
    fb = flame_bed(STORY_END - a, lvl, roar=True)
    put(fb, s9 + 16, 0.30, -0.05)
    put(np.roll(fb, 3000), s9 + 16, 0.30, 0.05)
    # s10: boiling fuel inside, vapour hiss
    s10 = S["s10"]
    put(boil(3.0, lambda tt: min(1, max(0, (tt - 0.6) / 1.0))), s10, 0.35)
    vh = bandpass(noise(2.4), 3000, 11000) * np.linspace(0, 1, int(2.4 * SR)) ** 2
    put(vh, s10 + 30, 0.06)
    put(whoosh(0.9, 200, 3000), s10 + 60, 0.3)
    # s11: jets bloom
    put(ignite() * 0.7, S["s11"], 0.4)
    # s12: wire stand + copper pot
    s12 = S["s12"]
    put(clunk((1450, 2900, 4100), 0.18), s12 + 16, 0.35, 0.1)
    put(clunk((420, 980, 1660, 2550, 3500), 0.5), s12 + 46, 0.55, -0.05)
    # s13: water coming to the boil
    put(boil(2.2, lambda tt: min(1, 0.4 + tt / 1.0)) * np.minimum(1, (2.2 - np.arange(int(2.2 * SR)) / SR) / 0.7), S["s13"] - 4, 0.45)

    # end card sting: riser into the red streak, low boom + shimmer as the logo resolves
    rs = int(1.0 * SR)
    tt = np.arange(rs) / SR
    riser = bandpass(rng.standard_normal(rs), 400, 9000) * (tt / tt[-1]) ** 3
    put(riser, 750 - 30, 0.22)
    put(whoosh(0.6, 500, 7000), 750, 0.35)
    bs = int(2.2 * SR)
    tb = np.arange(bs) / SR
    boom = np.sin(2 * np.pi * (48 + 30 * np.exp(-tb * 6)) * tb) * np.exp(-tb * 2.2)
    shimmer = sum(np.sin(2 * np.pi * f * tb + k) for k, f in enumerate((1318.5, 1760.0, 2637.0))) * np.exp(-tb * 1.6) * 0.12
    shimmer *= np.minimum(1, tb / 0.25)
    put(boom, 750 + 9, 0.65)
    put(shimmer, 750 + 9, 0.5, -0.2)
    put(np.roll(shimmer, 900), 750 + 9, 0.5, 0.2)

    mix = np.stack([L, R], 1)
    # gentle limiter + fade in/out
    fade = np.ones(N)
    fade[:int(0.25 * SR)] = np.linspace(0, 1, int(0.25 * SR))
    fade[-int(0.6 * SR):] = np.linspace(1, 0, int(0.6 * SR))
    mix *= fade[:, None]
    peak = np.abs(mix).max()
    mix = np.tanh(mix / peak * 1.4) / np.tanh(1.4) * 0.89
    pcm = (mix * 32767).astype(np.int16)
    fp = os.path.join(OUT, "sfx.wav")
    with wave.open(fp, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print("wrote", os.path.abspath(fp))


if __name__ == "__main__":
    main()
