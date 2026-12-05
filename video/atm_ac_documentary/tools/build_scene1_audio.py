"""Scene 1 sound design (5 s, 48 kHz stereo), synthesised from scratch:
AC hum + airflow hiss, glass-door whoosh and latch, sneaker footsteps,
a sparkly 'brrr' chill when Jugnu walks into the cold stream, a curious
two-note pluck when he looks up at the AC, under a warm documentary pad.

  python build_scene1_audio.py out.wav
"""
import sys, wave
import numpy as np

SR = 48000; DUR = 5.0; N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)


def env(start, attack, hold, release):
    e = np.zeros(N)
    a0, a1 = int(start * SR), int((start + attack) * SR)
    h1 = int((start + attack + hold) * SR); r1 = int((start + attack + hold + release) * SR)
    e[a0:a1] = np.linspace(0, 1, max(a1 - a0, 1))[: max(0, min(a1, N) - a0)]
    e[a1:h1] = 1
    seg = e[h1:r1]; e[h1:r1] = np.linspace(1, 0, len(seg)) if len(seg) else seg
    return e


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR); y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y


def bandnoise(lo, hi, n=N):
    X = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)


fade_in = np.clip(t / 0.6, 0, 1); fade_out = np.clip((DUR - t) / 0.25, 0, 1)
L = np.zeros(N); R = np.zeros(N)

# AC: mains hum + compressor harmonics + airy hiss with slow swirl
hum = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((100, .5), (200, .25), (300, .12), (50, .3)))
hiss = bandnoise(900, 7000) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.35 * t))
ac = (0.035 * hum + 0.06 * hiss) * fade_in
L += ac * 0.9; R += ac * 1.1

# warm pad: A minor 9 voicing, slow swell, slight detune for width
pad = np.zeros(N)
for f in (110.0, 164.81, 220.0, 261.63, 329.63, 493.88):
    for d in (-0.6, 0.6):
        pad += np.sin(2 * np.pi * (f + d) * t + rng.random() * 6)
pad = lowpass(pad / 12, 1600) * np.clip(t / 1.5, 0, 1) * 0.11
L += pad; R += np.roll(pad, 240)
# soft heartbeat-like pulse under the question
pulse = np.sin(2 * np.pi * 55 * t) * np.exp(-((t % 0.9) / 0.09)) * 0.12 * np.clip((t - 0.9) / 1.0, 0, 1)
L += pulse; R += pulse

# glass door: whoosh as it swings open (0.2-0.6 s), latch click at 2.4 s
wh = bandnoise(300, 3000) * env(0.18, 0.18, 0.05, 0.35) * 0.22
L += wh * 1.2; R += wh * 0.6
for tc, g in ((2.38, 0.35), (2.41, 0.2)):
    i = int(tc * SR); n = int(0.025 * SR)
    clk = rng.standard_normal(n) * np.exp(-np.linspace(0, 9, n)) * g
    L[i:i + n] += clk * 1.1; R[i:i + n] += clk * 0.7

# sneaker footsteps every 0.5 s while walking (frames 8-76)
for k, ts in enumerate(np.arange(0.30, 2.55, 0.5)):
    i = int(ts * SR); n = int(0.12 * SR); tt = np.arange(n) / SR
    thump = (np.sin(2 * np.pi * 85 * tt) * 0.6 + rng.standard_normal(n) * 0.25) * np.exp(-tt * 38)
    squeak = np.sin(2 * np.pi * (1800 + 400 * tt * 8) * tt) * np.exp(-tt * 60) * (0.05 if k % 3 == 1 else 0)
    g = 0.25 + 0.1 * min(ts / 2.5, 1)
    pan = -0.4 + 0.5 * ts / 2.5
    L[i:i + n] += (thump + squeak) * g * (1 - pan); R[i:i + n] += (thump + squeak) * g * (1 + pan)

# the chill: icy shimmer + 'brrr' flutter (2.7-3.3 s)
sh = np.zeros(N)
for f in (2093, 2637, 3136, 3951, 4699):
    sh += np.sin(2 * np.pi * f * t + rng.random() * 6) * (0.5 + 0.5 * np.sin(2 * np.pi * 13 * t + f))
sh *= env(2.65, 0.08, 0.3, 0.6) * 0.035
L += sh; R += np.roll(sh, 400)
br = bandnoise(120, 900) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 24 * t))) * env(2.8, 0.03, 0.35, 0.1) * 0.12
L += br; R += br

# curious two-note pluck as he looks up / points (3.45 s, 4.05 s)
for ts, f in ((3.45, 659.25), (4.05, 987.77)):
    i = int(ts * SR); n = int(0.9 * SR); tt = np.arange(n) / SR
    pl = (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * 5) * 0.12
    L[i:i + n] += pl[: N - i]; R[i:i + n] += pl[: N - i]

mix = np.stack([L, R], 1) * fade_out[:, None]
mix /= max(1.0, np.abs(mix).max() / 0.9)
out = sys.argv[1] if len(sys.argv) > 1 else 'scene1_audio.wav'
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('WROTE', out)
