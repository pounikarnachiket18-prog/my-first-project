"""
Procedural sound design for the "Phone chori ho gaya?" reel: a low pulse bed
plus whooshes, pops, taps, typing ticks, alarm, glitch, pings and a chime,
all cued from src/stolen/timeline.json. Writes public/stolen/sfx.wav.
"""
import json
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
TL = json.loads((ROOT / "src/stolen/timeline.json").read_text())
SR = 48000
DUR = TL["duration"] + 0.5
N = int(SR * DUR)
out = np.zeros((N, 2), dtype=np.float64)
rng = np.random.default_rng(7)


def beat(i):
    return next(b for b in TL["beats"] if b["id"] == i)


def cue(i, needle, nth=0):
    hits = [w for w in beat(i)["words"] if needle.lower() in w["w"].lower()]
    return (hits[nth] if nth < len(hits) else hits[0])["t"]


def add(sig, at, gain=1.0, pan=0.0):
    s = int(at * SR)
    if s < 0:
        sig, s = sig[-s:], 0
    e = min(N, s + len(sig))
    if e <= s:
        return
    seg = sig[: e - s] * gain
    out[s:e, 0] += seg * (1 - max(0, pan))
    out[s:e, 1] += seg * (1 + min(0, pan))


def env(n, a=0.005, r=None):
    t = np.arange(n) / SR
    att = np.clip(t / max(a, 1e-4), 0, 1)
    rel = np.exp(-t / r) if r else 1
    return att * rel


def lowpass(x, cut):
    """One-pole lowpass with per-sample cutoff (Hz) array or scalar."""
    cut = np.broadcast_to(np.asarray(cut, dtype=float), x.shape)
    a = np.exp(-2 * np.pi * cut / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y


def whoosh(d=0.5, up=True):
    n = int(d * SR)
    t = np.linspace(0, 1, n)
    shape = np.sin(np.pi * t) ** 2
    cut = 300 + 5000 * (t if up else 1 - t) ** 1.5
    return lowpass(rng.standard_normal(n), cut) * shape * 0.9


def pop(f0=520, f1=880, d=0.12):
    n = int(d * SR)
    t = np.arange(n) / SR
    f = np.linspace(f0, f1, n)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env(n, 0.002, 0.035) * 0.6


def tap():
    n = int(0.03 * SR)
    x = rng.standard_normal(n)
    x = x - lowpass(x, 2500)
    return x * env(n, 0.0005, 0.006) * 0.7


def tone(f, d, r=0.25, a=0.004):
    n = int(d * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * env(n, a, r)


def thump(d=0.5):
    n = int(d * SR)
    t = np.arange(n) / SR
    f = 110 * np.exp(-t * 9) + 42
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.18)


def glitch(d=0.3):
    n = int(d * SR)
    x = rng.standard_normal(n)
    x = np.round(x * 3) / 3  # bitcrush
    hold = np.repeat(x[::40], 40)[:n]
    return hold * env(n, 0.002, 0.08) * 0.35


def riser(d=1.2):
    n = int(d * SR)
    t = np.linspace(0, 1, n)
    return lowpass(rng.standard_normal(n), 200 + 7000 * t**2) * t**2 * 0.7


# ------------------------------------------------------------------ bed
t = np.arange(N) / SR
bed = 0.06 * np.sin(2 * np.pi * 55 * t) + 0.035 * np.sin(2 * np.pi * 82.4 * t + 0.6 * np.sin(2 * np.pi * 0.1 * t))
bed *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.25 * t)
pad = lowpass(rng.standard_normal(N) * 0.05, 400)
bedmix = bed + pad
end_t = cue("outro", "JUST") - 0.3
fade = np.clip((end_t + 0.5 - t) / 0.6, 0, 1) * np.clip(t / 0.8, 0, 1)
out[:, 0] += bedmix * fade
out[:, 1] += bedmix * fade
# soft pulse (heartbeat) during the hook + brick
for k in np.arange(0.4, beat("brick")["end"], 0.6):
    add(thump(0.35), k, 0.18)

# ------------------------------------------------------------------ cues
for b in TL["beats"][1:]:
    add(whoosh(0.45), b["start"] - 0.3, 0.35, pan=0.2)

g = cue("hook", "chori") + 0.05
add(whoosh(0.35), g - 0.05, 0.8, pan=-0.4)
for k in range(3):
    add(tone(880, 0.16, 0.06), g + 0.35 + k * 0.36, 0.22)
    add(tone(660, 0.16, 0.06), g + 0.53 + k * 0.36, 0.22)

s = cue("brick", "3 steps") - 0.05
for k in range(3):
    add(pop(480 + 120 * k, 800 + 160 * k), s + k * 0.12, 0.7)
d = cue("brick", "dabba") - 0.05
add(thump(0.6), d, 0.9)
add(glitch(0.3), d, 1.0)

add(thump(0.4), cue("s1", "SIM block"), 0.6)
add(tone(220, 0.25, 0.08), cue("s1", "SIM block"), 0.25)
add(whoosh(0.4), cue("s1", "nayi SIM") - 0.25, 0.6, pan=0.5)
for w in ("OTP", "UPI", "bank"):
    add(pop(700, 1100), cue("s1", w), 0.6)

add(pop(400, 700, 0.15), cue("s2", "Police") - 0.1, 0.7)
add(pop(800, 1200), cue("s2", "online"), 0.5)
n0 = cue("s2", "Complaint number") + 0.1
for k in range(11):
    add(tap(), n0 + k * 0.064, 0.5)

add(pop(300, 600, 0.18), cue("s3", "three") - 0.1, 0.8)
add(thump(0.5), cue("s3", "important"), 0.7)
u0 = cue("s3", "Sanchar") - 0.05
for k in range(20):
    add(tap(), u0 + 0.3 + k * 0.04, 0.35)
add(tap(), cue("s3", "Block Lost") + 0.25, 1.0)
add(whoosh(0.3, up=False), cue("s3", "Block Lost") + 0.5, 0.35)
for k in range(15):
    add(tap(), cue("s3", "IMEI") + k * 0.053, 0.35)
for k in range(11):
    add(tap(), cue("s3", "complaint") + k * 0.064, 0.35)
sb = cue("s3", "submit") - 0.05
add(tap(), sb, 1.0)
add(tone(1046.5, 0.6, 0.25), sb + 0.35, 0.25)
add(tone(1568, 0.7, 0.3), sb + 0.45, 0.2)

ib = beat("inside")["start"]
add(riser(0.5), ib - 0.35, 0.5)
add(thump(0.4), ib, 0.5)
cl = cue("inside", "central list") - 0.45
add(whoosh(0.7), cl, 0.4)
add(pop(500, 900), cl + 0.7, 0.5)
hn = cue("inside", "har network") - 0.2
for k in range(4):
    add(pop(600 + 80 * k, 1000 + 80 * k, 0.1), hn + 0.5 + k * 0.12, 0.45, pan=-0.6 + 0.4 * k)
add(whoosh(0.4), cue("inside", "SIM") - 0.2, 0.4)
add(tap(), cue("inside", "SIM") + 0.3, 0.9)
nn = cue("inside", "network nahi") - 0.1
add(tone(196, 0.35, 0.1), nn, 0.3)
add(tone(185, 0.35, 0.1), nn + 0.12, 0.3)

tu = cue("trace", "chalaaye") - 0.15
for k in range(3):
    add(tone(1320, 0.5, 0.12), tu + k * 0.5, 0.18)
add(pop(400, 800, 0.16), cue("trace", "police") - 0.0, 0.7)
add(thump(0.4), cue("trace", "police"), 0.5)

ub = cue("unblock", "unblock") - 0.05
add(tap(), ub, 0.9)
add(tone(1046.5, 0.5, 0.2), ub + 0.1, 0.22)
add(tone(1318.5, 0.6, 0.25), ub + 0.2, 0.2)

k0 = cue("tip", "*#06#") - 0.25
for k, f in enumerate([941, 941, 941, 770, 941]):
    add(tone(f, 0.12, 0.04) + tone(1209 + 127 * (k % 2), 0.12, 0.04), k0 + k * 0.2, 0.12)
add(pop(500, 900), k0 + 1.25, 0.5)
nt = cue("tip", "IMEI note") + 0.1
sh = rng.standard_normal(int(0.08 * SR)) * env(int(0.08 * SR), 0.001, 0.02)
add(sh, nt, 0.5)
add(sh, nt + 0.09, 0.4)

add(pop(600, 1000), cue("outro", "Save") - 0.05, 0.6)
add(pop(700, 1150), cue("outro", "family") - 0.05, 0.6)
add(riser(1.0), end_t - 0.9, 0.6)
add(thump(0.9), end_t + 0.1, 1.0)
add(tone(523.25, 2.0, 0.9, a=0.02), end_t + 0.15, 0.12)
add(tone(784, 2.0, 0.9, a=0.02), end_t + 0.2, 0.08)

# ------------------------------------------------------------------ write
peak = np.max(np.abs(out))
out *= 0.89 / peak
pcm = (out * 32767).astype("<i2")
dst = ROOT / "public/stolen/sfx.wav"
with wave.open(str(dst), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print(f"wrote {dst.relative_to(ROOT)} ({DUR:.1f}s, peak was {peak:.2f})")
