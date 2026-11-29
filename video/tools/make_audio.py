"""Original documentary-style score + sound design for the SMS suffix reel.

Usage: python3 tools/make_audio.py out/sms_audio.wav
Everything is synthesised here (no third-party music), except the
impact sounds taken from the user's own Flow clips in public/clips/.
"""
import subprocess
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
DUR = 75.0
N = int(SR * DUR)
rng = np.random.default_rng(7)

L = np.zeros(N)
R = np.zeros(N)


def t_(d):
    return np.arange(int(SR * d)) / SR


def lp(x, hz, order=2):
    return sosfilt(butter(order, hz, "low", fs=SR, output="sos"), x)


def hp(x, hz, order=2):
    return sosfilt(butter(order, hz, "high", fs=SR, output="sos"), x)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N:
        return
    sig = sig[: N - i]
    gl = gain * np.sqrt(0.5 * (1 - pan))
    gr = gain * np.sqrt(0.5 * (1 + pan))
    L[i : i + len(sig)] += sig * gl
    R[i : i + len(sig)] += sig * gr


def env(n, a, d_end=None):
    e = np.ones(n)
    na = max(1, int(a * SR))
    e[:na] = np.linspace(0, 1, na)
    if d_end:
        nd = max(1, int(d_end * SR))
        e[-nd:] *= np.linspace(1, 0, nd)
    return e


def note(hz, d, harm=6, detune=0.0025, a=0.8, rel=1.2):
    t = t_(d)
    s = np.zeros_like(t)
    for v in (-1, 1):
        f = hz * (1 + v * detune)
        for k in range(1, harm + 1):
            s += np.sin(2 * np.pi * f * k * t + rng.uniform(0, 6.28)) / k
    return s * env(len(t), a, rel) / (harm * 1.5)


def hz(n):  # midi -> Hz
    return 440 * 2 ** ((n - 69) / 12)


# ---------------- MUSIC ----------------
BEAT = 0.6  # 100 BPM
D2, A2 = hz(38), hz(45)

# drone through the whole film, with level automation
dr_t = t_(DUR)
drone = (np.sin(2 * np.pi * D2 * dr_t) + 0.5 * np.sin(2 * np.pi * A2 * dr_t) + 0.3 * np.sin(2 * np.pi * D2 * 2.003 * dr_t))
auto = np.interp(dr_t, [0, 3, 52, 60, 60.05, 67, 70, 75], [0.0, 0.5, 0.45, 0.55, 0.9, 0.9, 0.35, 0.0])
drone = lp(drone * auto, 400)
add(drone, 0, 0.16)

# pad chords: Dm Bb F C ... (2 bars each = 4.8 s)
CH = {
    "Dm": [50, 53, 57, 62],
    "Bb": [46, 50, 53, 58],
    "F": [41, 48, 53, 57],
    "C": [48, 52, 55, 60],
    "Gm": [43, 50, 55, 58],
    "D": [50, 54, 57, 62],
}
prog = [("Dm", 5.0), ("Bb", 9.8), ("F", 14.6), ("C", 19.4), ("Dm", 24.2), ("Bb", 29.0), ("F", 33.8), ("C", 38.6),
        ("Dm", 43.4), ("Gm", 48.2), ("Bb", 52.0), ("C", 56.0)]
for name, at in prog:
    for i, m in enumerate(CH[name]):
        s = lp(note(hz(m), 5.6, a=1.2, rel=1.6), 1600)
        add(s, at, 0.055, pan=-0.5 + i / 3)
# warm ending
for name, at, d in [("F", 67.0, 4.0), ("C", 70.6, 4.4)]:
    for i, m in enumerate(CH[name]):
        add(lp(note(hz(m), d, a=0.9, rel=2.5), 2200), at, 0.1, pan=-0.5 + i / 3)

# soft kick pulse 5..60 s (heartbeat in warning)
def kick(gain=1.0):
    t = t_(0.35)
    f = 45 + 80 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * gain


k = 5.0
while k < 60.0:
    g = 0.5 if k < 15 else 0.75
    add(kick(g), k, 0.32)
    k += BEAT
for hb in np.arange(60.0, 66.6, 1.1):
    add(kick(1.0), hb, 0.4)
    add(kick(0.6), hb + 0.22, 0.4)

# clock ticks (8ths) 15..60
def tick():
    x = hp(rng.standard_normal(int(0.03 * SR)), 5000) * np.exp(-t_(0.03) * 160)
    return x


k = 15.0
i = 0
while k < 60.0:
    add(tick(), k, 0.05 if i % 2 else 0.08, pan=0.4 if i % 2 else -0.4)
    k += BEAT / 2
    i += 1

# pluck arpeggio during the chapters 27..60 and ending
def pluck(hz_, d=0.5):
    t = t_(d)
    s = (np.sin(2 * np.pi * hz_ * t) + 0.35 * np.sin(4 * np.pi * hz_ * t) + 0.1 * np.sin(6 * np.pi * hz_ * t)) * np.exp(-t * 7)
    return s * env(len(t), 0.004)


for name, at in prog:
    if at < 24:
        continue
    notes = [m + 12 for m in CH[name]]
    for j in range(8):
        tt = at + j * BEAT
        if tt >= 60:
            break
        add(pluck(hz(notes[[0, 2, 1, 3, 2, 1, 3, 2][j]])), tt, 0.05, pan=0.3 * np.sin(j))
for j, m in enumerate([65, 69, 72, 76, 72, 69, 64, 67, 72, 76]):
    add(pluck(hz(m), 0.8), 67.3 + j * 0.6, 0.08, pan=0.3 * np.sin(j))

# warning: dissonant tremolo cluster + alarm pulse
wt = t_(7.0)
clus = (np.sin(2 * np.pi * hz(62) * wt) + np.sin(2 * np.pi * hz(63) * wt) + 0.6 * np.sin(2 * np.pi * hz(57) * wt))
clus *= (0.6 + 0.4 * np.sin(2 * np.pi * 7 * wt)) * env(len(wt), 0.3, 1.0)
add(lp(clus, 1200), 60.0, 0.05)
for a in np.arange(60.4, 66.8, 0.8):
    t = t_(0.35)
    add(np.sin(2 * np.pi * 740 * t) * np.exp(-t * 6) * env(len(t), 0.01), a, 0.025, pan=0.5 if int(a * 10) % 2 else -0.5)

# hook riser 1.5..5.0
rt = t_(3.5)
noise = rng.standard_normal(len(rt))
riser = np.zeros_like(rt)
for seg in range(35):
    a, b = seg * len(rt) // 35, (seg + 1) * len(rt) // 35
    c = 300 + 5000 * (seg / 35) ** 2
    riser[a:b] = bp(noise[a:b], c * 0.7, c * 1.3)
riser *= np.linspace(0, 1, len(rt)) ** 2
add(riser, 1.5, 0.18)

# ---------------- SFX ----------------
def buzz(d=0.45):
    t = t_(d)
    s = np.sign(np.sin(2 * np.pi * 165 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 9 * t)))
    return lp(s, 900) * env(len(t), 0.01, 0.05)


def ding(f1=1318.5, f2=1760.0):
    t = t_(0.9)
    s = np.sin(2 * np.pi * f1 * t) * np.exp(-t * 6)
    s2 = np.sin(2 * np.pi * f2 * t) * np.exp(-t * 5)
    out = np.zeros_like(t)
    out += s
    o = int(0.09 * SR)
    out[o:] += s2[: len(t) - o]
    return out * env(len(t), 0.003)


def whoosh(d=0.7, lo=300, hi=4000, up=True):
    t = t_(d)
    nz = rng.standard_normal(len(t))
    out = np.zeros_like(t)
    steps = 20
    for sgm in range(steps):
        a, b = sgm * len(t) // steps, (sgm + 1) * len(t) // steps
        p = sgm / steps if up else 1 - sgm / steps
        c = lo + (hi - lo) * p
        out[a:b] = bp(nz[a:b], c * 0.6, min(c * 1.6, 20000))
    return out * np.sin(np.pi * np.linspace(0, 1, len(t))) ** 1.5


def boom(gain=1.0, d=1.6):
    t = t_(d)
    f = 38 + 70 * np.exp(-t * 18)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.8)
    s += 0.25 * lp(rng.standard_normal(len(t)), 300) * np.exp(-t * 8)
    return s * gain


def thunk():
    t = t_(0.5)
    f = 60 + 140 * np.exp(-t * 25)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    s += 0.4 * hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 120)
    return s


def click():
    return hp(rng.standard_normal(int(0.02 * SR)), 3000) * np.exp(-t_(0.02) * 250)


def glitch():
    d = rng.uniform(0.08, 0.18)
    t = t_(d)
    s = np.sign(np.sin(2 * np.pi * rng.uniform(200, 1200) * t)) * (rng.random(len(t)) > 0.5)
    return bp(s.astype(float), 400, 6000) * env(len(t), 0.002, 0.01)


def ting(f=2637):
    t = t_(1.2)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 4) * env(len(t), 0.002)


# hook
add(buzz(), 0.23, 0.35)
add(ding(), 0.38, 0.22)
add(ting(), 1.0, 0.10)
add(whoosh(0.8, 400, 6000), 4.3, 0.35)
add(boom(0.8), 4.95, 0.45)
# inbox arrivals + scan
for k, tt in enumerate([5.67, 7.17, 8.67, 10.17]):
    add(buzz(0.25), tt, 0.18)
    add(ding(1318.5 * (1 + 0.06 * k), 1760 * (1 + 0.06 * k)), tt + 0.05, 0.18, pan=0.2 * (k - 1.5))
add(whoosh(2.3, 800, 3000), 11.5, 0.12)
# tiles
for k, tt in enumerate([15.4, 16.0, 16.6, 17.2]):
    add(thunk(), tt, 0.55, pan=-0.45 + 0.3 * k)
    add(ting(1046.5 * 2 ** (k * 3 / 12)), tt + 0.02, 0.05)
# glitch
for tt in [18.1, 18.55, 19.3, 19.8, 20.4]:
    add(glitch(), tt, 0.18, pan=rng.uniform(-0.6, 0.6))
# anatomy typing + highlight + cycle
for k in range(11):
    add(click(), 21.2 + k * 0.105, 0.25)
add(whoosh(0.6, 200, 2000), 22.6, 0.2)
add(boom(0.5, 1.2), 22.87, 0.35)
for tt in [24.73, 25.2, 25.67, 26.13]:
    add(click(), tt, 0.35)
    add(ting(1760), tt, 0.04)
# chapter booms
for tt in [28.53, 36.13, 41.13, 47.6]:
    add(boom(1.0), tt, 0.5)
# G part B
add(whoosh(0.6), 31.0, 0.18)
add(ding(), 31.2, 0.15)
add(ting(2093), 32.33, 0.1)
# card dings
for tt in [37.47, 38.07, 38.67, 42.73, 43.8, 44.87, 49.2, 49.73, 50.27]:
    add(ding(), tt, 0.13, pan=rng.uniform(-0.3, 0.3))
add(whoosh(0.7), 40.8, 0.2)
# recap
for k in range(4):
    add(thunk(), 52.0 + k * 0.233, 0.3, pan=-0.4 + 0.27 * k)
add(ding(), 55.33, 0.18)
add(whoosh(0.6, 500, 5000), 56.2, 0.22)
add(ding(1568, 2093), 57.0, 0.2)
add(whoosh(1.4, 200, 1500), 58.2, 0.12)
# warning
add(boom(1.3, 2.5), 60.0, 0.5)
add(buzz(0.3), 60.53, 0.18)
add(buzz(0.3), 61.87, 0.18)
for tt in [63.07, 64.53]:
    add(boom(0.9, 1.0), tt, 0.55)
    add(thunk(), tt, 0.5)
# ending
add(whoosh(1.2, 200, 2500), 66.6, 0.2)
add(whoosh(0.7, 300, 5000), 69.2, 0.2)
add(ting(1760), 70.2, 0.12)
add(ting(2637), 70.25, 0.06)
add(boom(0.4, 2.0), 73.53, 0.3)
add(ting(1318.5), 73.6, 0.08)


# ---------------- clip audio (user's own Flow clips) ----------------
def clip_audio(name, start, dur, fade_out=0.4):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(dur), "-i", f"public/clips/{name}.mp4", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
    a *= env(len(a), 0.02, fade_out)[:, None]
    return a


for name, src_start, dur, at, g in [("stamp", 0, 4.0, 27.0, 0.55), ("sale", 0, 5.0, 36.0, 0.45), ("vault", 0.5, 5.0, 47.0, 0.35), ("hook", 0, 7.0, 60.0, 0.09)]:
    a = clip_audio(name, src_start, dur)
    i = int(at * SR)
    n = min(len(a), N - i)
    L[i : i + n] += a[:n, 0] * g
    R[i : i + n] += a[:n, 1] * g

# ---------------- master ----------------
mix = np.stack([L, R], 1)
mix *= env(N, 0.02, 1.5)[:, None]
mix = np.tanh(mix * 1.2) / np.tanh(1.2)  # gentle glue
mix /= np.abs(mix).max() / 0.89
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
print("wrote", sys.argv[1], f"{N / SR:.1f}s")
