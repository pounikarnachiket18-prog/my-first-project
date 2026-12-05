"""Channel ident sound (3.2 s): reverse swell -> deep hit on the logo reveal -> airy tail.
Original synthesis (no samples, not modelled on any other brand's sonic logo)."""
import os
import wave
import numpy as np

SR, DUR = 48000, 3.2
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(3)
HIT = 0.70  # seconds (frame 21 of the ident)


def band(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * ((f > lo) & (f < hi)), len(x))


swell = band(rng.standard_normal(N), 300, 7000) * np.clip(t / HIT, 0, 1) ** 3 * (t < HIT)
th = np.clip(t - HIT, 0, None)
hit = (np.sin(2 * np.pi * (55 * np.exp(-th * 4) + 32) * th) * np.exp(-th * 1.6)
       + 0.5 * band(rng.standard_normal(N), 30, 220) * np.exp(-th * 6)) * (t >= HIT)
tail = np.zeros(N)
for f0, a in [(146.8, 1), (220.0, .7), (293.7, .5), (440.0, .3), (587.3, .2)]:  # D5 open voicing
    tail += a * np.sin(2 * np.pi * f0 * t + rng.uniform(0, 6)) * (0.7 + 0.3 * np.sin(2 * np.pi * 3.1 * t))
tail *= (t >= HIT) * np.exp(-th * 0.9) * np.clip(th / 0.15, 0, 1)
air = band(rng.standard_normal(N), 4000, 14000) * (t >= HIT) * np.exp(-th * 2.2)


def n(x, db):
    return x / (np.max(np.abs(x)) + 1e-9) * 10 ** (db / 20)


mix = n(swell, -14) + n(hit, -4) + n(tail, -16) + n(air, -26)
mix[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))
mix = n(mix, -1.5)
st = np.stack([mix, np.concatenate([np.zeros(240), mix[:-240]])], 1)
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "renders", "audio", "ident.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(st, -1, 1) * 32767).astype("<i2").tobytes())
print("wrote", out)
