"""Layered sound design + original score + mix for v2 (all synthesised here; café murmur from TTS).

  avenv/bin/python tools/sound.py <kokoro_dir>
Writes assets/audio/{murmur.wav, music.wav, sfx.wav, mix.wav}.
"""
import json
import math
import os
import sys

import numpy as np
import soundfile as sf
from scipy import signal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AU = os.path.join(ROOT, "assets", "audio")
TL = json.load(open(os.path.join(ROOT, "assets", "timeline.json")))
SR = 48000
DUR = TL["duration"] + 0.5
NS = int(DUR * SR)
FPS = TL["fps"]
rng = np.random.default_rng(42)
SH = {s["name"].split("_")[0]: s for s in TL["shots"]}
LN = {l["shot"].split("_")[0]: l for l in TL["lines"]}


def T(key, frame=1):
    return SH[key]["start"] + (frame - 1) / FPS


def ph(key, i):
    p = LN[key]["phrases"]
    return p[min(i, len(p) - 1)]["start"]


def extra(key):
    name = SH[key]["name"]
    p = os.path.join(ROOT, "renders", f"{name}_extra.json")
    return json.load(open(p)) if os.path.exists(p) else {}


# ------------------------------------------------------------------ primitives
def lp(x, f, o=4):
    return signal.sosfilt(signal.butter(o, f, "low", fs=SR, output="sos"), x)


def hp(x, f, o=2):
    return signal.sosfilt(signal.butter(o, f, "high", fs=SR, output="sos"), x)


def bp(x, f1, f2, o=2):
    return signal.sosfilt(signal.butter(o, [f1, f2], "band", fs=SR, output="sos"), x)


def env_ad(n, a, d):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / max(d, 1e-4))
    return e


def fade_io(x, fi=0.02, fo=0.05):
    n = len(x)
    a, b = int(fi * SR), int(fo * SR)
    if a:
        x[:a] *= np.linspace(0, 1, a)
    if b:
        x[-b:] *= np.linspace(1, 0, b)
    return x


def place(buf, t, x, gain=1.0):
    i = int(t * SR)
    if i >= len(buf) or i + len(x) <= 0:
        return
    j = max(0, -i)
    x = x[j:]
    i = max(0, i)
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += x[:n] * gain


def region(buf, t0, t1, x, gain=1.0, fi=0.4, fo=0.6):
    n = int((t1 - t0) * SR)
    if n <= 0:
        return
    y = np.resize(x, n).astype(np.float64).copy()
    place(buf, t0, fade_io(y, fi, fo), gain)


def pink(n):
    w = rng.standard_normal(n)
    b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]
    a = [1, -2.494956002, 2.017265875, -0.522189400]
    return signal.lfilter(b, a, w)


def reverb(x, t60=1.8, mix=0.3, pre=0.02):
    n = int(t60 * SR)
    ir = rng.standard_normal(n) * np.exp(-6.9 * np.arange(n) / n)
    ir = lp(ir, 6000)
    ir[:int(pre * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum())
    wet = signal.fftconvolve(x, ir)[:len(x)]
    return x * (1 - mix) + wet * mix * 2.2


# ------------------------------------------------------------------ sfx
def clink(f0=2400):
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for k, (r, d) in enumerate(((1.0, 0.35), (2.32, 0.2), (3.9, 0.12), (5.4, 0.07))):
        y += np.sin(2 * math.pi * f0 * r * t + rng.random() * 6) * np.exp(-t / d) / (k + 1)
    y += hp(rng.standard_normal(n), 3000) * np.exp(-t / 0.004) * 0.6
    return y * 0.5


def stir(dur=1.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for k in range(int(dur * 4)):
        place(y, k / 4 + rng.random() * 0.05, clink(3200 + rng.random() * 600) * 0.25)
    return y


def fan(n, rpm=55):
    rate = rpm / 60 * 3
    t = np.arange(n) / SR
    m = 0.6 + 0.4 * np.sin(2 * math.pi * rate * t) ** 2
    return lp(pink(n), 700) * m * 0.5 + np.sin(2 * math.pi * 50 * t) * 0.02


def horn(f=430, dur=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = signal.square(2 * math.pi * f * t) + signal.square(2 * math.pi * f * 1.26 * t)
    return lp(y, 1800) * env_ad(n, 0.02, dur) * 0.2


def bird(dur=0.25, f0=3800):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 + 1200 * np.sin(2 * math.pi * 7 * t) * np.exp(-t * 6)
    ph = 2 * math.pi * np.cumsum(f) / SR
    return np.sin(ph) * env_ad(n, 0.01, dur / 3) * 0.3


def chime():
    """Original soft two-note notification chime."""
    out = np.zeros(int(1.6 * SR))
    for k, (f, dt) in enumerate(((1318.5, 0.0), (1975.5, 0.11))):
        n = int(1.4 * SR)
        t = np.arange(n) / SR
        y = (np.sin(2 * math.pi * f * t) + 0.3 * np.sin(2 * math.pi * f * 2.01 * t)) * np.exp(-t / 0.45)
        y *= np.minimum(1, t / 0.004)
        i = int(dt * SR)
        out[i:i + n] += y[:len(out) - i] * 0.35
    return out


def buzz(dur=0.35):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return lp(signal.square(2 * math.pi * 170 * t), 400) * np.sin(math.pi * t / dur) ** 2 * 0.25


def whoosh(dur=0.8, f0=3000, f1=200, gain=0.5):
    n = int(dur * SR)
    x = pink(n)
    out = np.zeros(n)
    seg = 512
    for i in range(0, n, seg):
        u = i / n
        fc = f0 * (f1 / f0) ** u
        out[i:i + seg] = bp(x[max(0, i - 2048):i + seg], max(60, fc * 0.6), min(18000, fc * 1.6))[-len(out[i:i + seg]):]
    return out * np.sin(math.pi * np.linspace(0, 1, n)) ** 1.5 * gain


def tick(f=2600, d=0.012, g=0.3):
    n = int(0.05 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * math.pi * f * t) * np.exp(-t / d) * g


def tap():
    n = int(0.08 * SR)
    t = np.arange(n) / SR
    return (lp(rng.standard_normal(n), 2500) * np.exp(-t / 0.006) * 0.6 + np.sin(2 * math.pi * 180 * t) * np.exp(-t / 0.02) * 0.3)


def soft_hit(f=55, dur=1.6, g=0.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    fr = f * (1 + 0.6 * np.exp(-t / 0.05))
    return np.sin(2 * math.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.5) * g


def murmur(kdir):
    """Café chatter behind the narration: overlapping Hindi lines from several voices, far and muffled."""
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(kdir, "kokoro-v1.0.onnx"), os.path.join(kdir, "voices-v1.0.bin"))
    lines = ["अरे यार, कल ऑफ़िस में बहुत काम था।", "चाय और एक बन मस्का देना भैया।", "मैंने वो मूवी देखी, बढ़िया थी।",
             "हाँ हाँ, रविवार को चलते हैं।", "उसका फ़ोन नहीं लग रहा।", "बारिश शुरू होने वाली है शायद।",
             "भैया, दो कटिंग और।", "अच्छा सुनो, अगले हफ़्ते क्या प्लान है?", "मम्मी का फ़ोन आया था।",
             "ये जगह पहले से बदल गई है।", "बिल मैं दूँगा इस बार।", "ट्रैफ़िक बहुत था आज।"]
    voices = ["hf_alpha", "hf_beta", "hm_omega", "hm_psi"]
    L = int(16 * SR)
    out = np.zeros(L)
    for i, s in enumerate(lines * 2):
        a, sr = k.create(s, voice=voices[i % 4], speed=1.0 + 0.1 * rng.random(), lang="hi")
        a = signal.resample_poly(np.asarray(a, np.float64), SR, sr)
        place(out, rng.random() * 14, a, 0.5 + 0.4 * rng.random())
    out = lp(hp(out, 180), 1600)
    out = reverb(out, 1.4, 0.55)
    return out / (np.abs(out).max() + 1e-9)


# ------------------------------------------------------------------ score
def piano(f, dur=3.0, vel=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    B = 0.0004
    for k in range(1, 9):
        fk = f * k * math.sqrt(1 + B * k * k)
        y += np.sin(2 * math.pi * fk * t + rng.random()) * (vel ** (k * 0.35)) / k ** 1.1 * np.exp(-t * (0.6 + 0.35 * k))
    y *= np.minimum(1, t / 0.003)
    y += lp(rng.standard_normal(n), 3000) * np.exp(-t / 0.01) * 0.02
    return lp(y, 5200) * vel


def pad(freqs, dur, a=1.5, r=2.0, bright=1400, g=0.15):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for f in freqs:
        for det in (-0.12, 0.0, 0.11):
            y += signal.sawtooth(2 * math.pi * f * (1 + det / 100) * t + rng.random() * 6)
    y = lp(y, bright)
    e = np.minimum(1, t / a) * np.minimum(1, (dur - t) / r)
    return y * np.clip(e, 0, 1) * g / len(freqs)


def bell(f, dur=2.0, g=0.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    mod = np.sin(2 * math.pi * f * 3.5 * t) * 2.2 * np.exp(-t / 0.4)
    return np.sin(2 * math.pi * f * t + mod) * np.exp(-t / 0.7) * g * np.minimum(1, t / 0.002)


def nf(note):
    names = {"C": -9, "C#": -8, "D": -7, "D#": -6, "E": -5, "F": -4, "F#": -3, "G": -2, "G#": -1, "A": 0, "A#": 1, "B": 2}
    n, o = note[:-1], int(note[-1])
    return 440 * 2 ** ((names[n] + (o - 4) * 12) / 12)


def score():
    m = np.zeros(NS)
    # Act 1 (café, morning): intimate piano over a warm pad, D minor -> Bb -> F -> C
    prog = [["D3", "A3", "F4"], ["A#2", "F3", "D4"], ["F3", "C4", "A4"], ["C3", "G3", "E4"]]
    beat = 60 / 76
    t = 0.2
    end1 = T("S2a")
    i = 0
    while t < end1:
        ch = prog[(i // 4) % 4]
        if i % 4 == 0:
            place(m, t, pad([nf(x) for x in ch], beat * 4.2, g=0.10), 1.0)
        place(m, t, piano(nf(ch[(i % 3)]) * 2, 2.4, 0.38 + 0.08 * (i % 2)), 0.9)
        if i % 2 == 1:
            place(m, t + beat / 2, piano(nf(ch[2]) * 2, 1.8, 0.28), 0.7)
        t += beat
        i += 1
    # Act 2 (inside the phone, science): suspended pad + soft FM pulse
    t0, t1 = T("S2a"), T("S5a")
    place(m, t0, pad([nf("D2"), nf("A2"), nf("E3"), nf("A3")], t1 - t0 + 1.5, a=3, r=2, bright=900, g=0.14))
    beat = 60 / 96
    t = T("S2b")
    arp = ["D5", "A4", "E5", "A4", "F5", "A4", "E5", "C5"]
    j = 0
    while t < t1:
        place(m, t, bell(nf(arp[j % 8]), 1.4, 0.07))
        t += beat / 2
        j += 1
    # Act 3 (data hall, auction): deeper, a heartbeat pulse
    t0, t1 = T("S5a"), T("S6a")
    place(m, t0, pad([nf("A#1"), nf("F2"), nf("C3"), nf("D3")], t1 - t0 + 1.0, a=1.0, r=1.5, bright=700, g=0.16))
    t = t0
    while t < t1:
        place(m, t, soft_hit(52, 0.9, 0.35))
        place(m, t + 0.32, soft_hit(52, 0.7, 0.18))
        t += 60 / 80
    # Act 4 (evidence): sparse piano, tension in the pad
    t0, t1 = T("S6a"), T("S7a")
    place(m, t0, pad([nf("G2"), nf("D3"), nf("A#3"), nf("C4")], t1 - t0 + 1.0, a=2, r=2, bright=1000, g=0.11))
    for k, nn in enumerate(["G4", "A#4", "D5", "C5", "A#4", "A4"]):
        place(m, t0 + 0.6 + k * 1.3, piano(nf(nn), 2.6, 0.35))
    # Reveal + close: warm resolution to F major, final chord on the end card
    t0 = T("S7a")
    prog = [["F3", "C4", "A4"], ["C3", "G3", "E4"], ["D3", "A3", "F4"], ["A#2", "F3", "D4"]]
    beat = 60 / 72
    t = t0
    i = 0
    while t < T("S7c"):
        ch = prog[(i // 4) % 4]
        if i % 4 == 0:
            place(m, t, pad([nf(x) for x in ch], beat * 4.2, g=0.12), 1.0)
        place(m, t, piano(nf(ch[(i % 3)]) * 2, 2.6, 0.4), 0.95)
        t += beat
        i += 1
    place(m, T("S7c") + 0.2, sum_chord(["F2", "C3", "A3", "F4", "C5"]), 1.0)
    place(m, T("S7c") + 0.2, pad([nf("F2"), nf("C3"), nf("A3")], 4.0, a=0.3, r=2.5, g=0.12))
    m = reverb(m, 2.4, 0.32)
    return m


def sum_chord(notes):
    ys = [piano(nf(n), 4.0, 0.45) for n in notes]
    L = max(len(y) for y in ys)
    out = np.zeros(L)
    for y in ys:
        out[:len(y)] += y
    return out / len(ys) * 2


# ------------------------------------------------------------------ sfx timeline
def sfx(mur):
    s = np.zeros(NS)
    # café ambience (S1a-S1b, S7a-S7b)
    for a, b in (("S1a", "S1c"), ("S7a", "S7c")):
        t0, t1 = T(a), T(b)
        room = lp(pink(int((t1 - t0) * SR)), 2200) * 0.08
        region(s, t0, t1, room, 1.0)
        region(s, t0, t1, fan(int((t1 - t0) * SR)), 0.35)
        region(s, t0, t1, mur, 0.22 if a == "S1a" else 0.18)
        for k in range(4):
            place(s, t0 + 0.6 + k * (t1 - t0) / 4 + rng.random() * 0.6, clink(2200 + rng.random() * 900), 0.25)
        place(s, t0 + 1.4, horn(410, 0.35), 0.10)
        place(s, t0 + (t1 - t0) * 0.6, horn(470, 0.25), 0.07)
    place(s, T("S1b") + 0.3, stir(1.1), 0.2)
    # morning bedroom: birds, quiet room, the chime + buzz when the ad lands
    t0, t1 = T("S1c"), T("S2b")
    region(s, t0, t1, lp(pink(int((t1 - t0) * SR)), 1200) * 0.04, 1.0, fi=0.6)
    for k in range(14):
        place(s, t0 + rng.random() * (t1 - t0), bird(0.12 + rng.random() * 0.2, 3200 + rng.random() * 1800), 0.10)
    t_ad = ph("S1c", 1) - 6 / FPS
    place(s, t_ad, chime(), 0.55)
    place(s, t_ad + 0.05, buzz(), 0.35)
    # into the mic port
    place(s, T("S2a", SH["S2a"]["frames"] - 30), whoosh(1.6, 4000, 150, 0.35), 1.0)
    # micro world: air, low rumble, the membrane's flutter at the wave rate
    t0, t1 = T("S2b"), T("S3b")
    n = int((t1 - t0) * SR)
    tt = np.arange(n) / SR
    air = bp(pink(n), 200, 2000) * (0.6 + 0.4 * np.sin(2 * math.pi * 0.9 * tt)) * 0.18
    rumble = lp(pink(n), 120) * 0.25 + np.sin(2 * math.pi * 41 * tt) * 0.04
    region(s, t0, t1, air + rumble, 1.0, fi=0.3)
    # sampling: a tick per sample as the gate passes, quantise clicks, bit chirps
    ex = extra("S3b")
    N3 = SH["S3b"]["frames"]
    p3 = [int(round((p["start"] - SH["S3b"]["start"]) * FPS)) + 1 for p in LN["S3b"]["phrases"]]
    g0, g1 = p3[2], p3[3] + 30
    for i in range(36):
        f = g0 + (g1 - g0) * (i + 0.5) / 36
        place(s, T("S3b", f), tick(2400 + 40 * (i % 5), 0.01, 0.22))
    fq = p3[3] + 40
    for i in range(12):
        place(s, T("S3b", fq + i * 3), tick(1800, 0.006, 0.15))
    fb = p3[4]
    for i in range(36):
        place(s, T("S3b", fb + int(i * 0.8)), tick(3600 + (i % 2) * 600, 0.004, 0.10))
    region(s, T("S3b"), T("S4a"), np.sin(2 * math.pi * 110 * np.arange(SR) / SR) * 0.01, 1.0)
    # night desk: room tone, tap, mic-on tone
    t0, t1 = T("S4a"), T("S4b")
    region(s, t0, t1, lp(pink(int((t1 - t0) * SR)), 900) * 0.05, 1.0)
    p4 = [int(round((p["start"] - SH["S4a"]["start"]) * FPS)) + 1 for p in LN["S4a"]["phrases"]]
    place(s, T("S4a", p4[3] - 4), tap(), 0.5)
    place(s, T("S4a", p4[3] + 8), bell(1568, 0.6, 0.12), 1.0)
    # wake word: board hum, swish loop of the ring, match chime and wake pulse
    t0, t1 = T("S4b"), T("S5a")
    n = int((t1 - t0) * SR)
    tt = np.arange(n) / SR
    region(s, t0, t1, lp(pink(n), 300) * 0.08 + np.sin(2 * math.pi * 1000 * tt) * 0.002, 1.0)
    p5 = [int(round((p["start"] - SH["S4b"]["start"]) * FPS)) + 1 for p in LN["S4b"]["phrases"]]
    t_r = T("S4b", p5[1] + 18)
    sw = bp(pink(int((t1 - t_r) * SR)), 600, 3000) * (0.5 + 0.5 * np.sin(2 * math.pi * 0.5 * np.arange(int((t1 - t_r) * SR)) / SR)) * 0.08
    region(s, t_r, t1, sw, 1.0)
    t_w = T("S4b", p5[4] + 10)
    place(s, t_w, bell(1760, 1.2, 0.2))
    place(s, t_w + 0.08, bell(2637, 1.0, 0.12))
    place(s, t_w + 0.05, whoosh(0.6, 800, 3500, 0.25))
    # data hall: big room air, conveyor rattle, distant machinery
    t0, t1 = T("S5a"), T("S5c")
    n = int((t1 - t0) * SR)
    tt = np.arange(n) / SR
    rattle = lp(hp(rng.standard_normal(n), 1500), 5000) * (np.sin(2 * math.pi * 9 * tt) > 0.85) * 0.008
    hall = reverb(lp(pink(n), 500) * 0.2 + rattle, 3.0, 0.5)
    region(s, t0, t1, hall, 1.0, fi=0.3)
    place(s, T("S5a"), whoosh(1.2, 300, 2500, 0.3))
    # auction: clock ticks during the 0.1 s ring, bids, winner whoosh
    p6 = [int(round((p["start"] - SH["S5c"]["start"]) * FPS)) + 1 for p in LN["S5c"]["phrases"]]
    t0, t1 = T("S5c"), T("S6a")
    region(s, t0, t1, lp(pink(int((t1 - t0) * SR)), 700) * 0.05, 1.0)
    place(s, T("S5c", p6[0] + 4), soft_hit(80, 0.6, 0.25))
    for i in range(8):
        place(s, T("S5c", p6[1] + i * 3 + 8), bell(880 * 2 ** (i / 12), 0.5, 0.08))
    f = p6[1]
    while f < p6[3]:
        place(s, T("S5c", f), tick(1500, 0.01, 0.2))
        f += 6
    place(s, T("S5c", p6[3]), whoosh(0.9, 400, 5000, 0.35))
    # lab: HVAC hum, muffled speech in chamber A, quiet monitor beeps
    t0, t1 = T("S6a"), T("S6b")
    n = int((t1 - t0) * SR)
    tt = np.arange(n) / SR
    region(s, t0, t1, lp(pink(n), 400) * 0.08 + np.sin(2 * math.pi * 60 * tt) * 0.01, 1.0)
    speech = bp(np.resize(mur, n), 500, 2200) * 0.18
    region(s, ph("S6a", 0), t1, speech[:int((t1 - ph("S6a", 0)) * SR)], 1.0)
    for k in range(3):
        place(s, t0 + 1.0 + k * 2.4, bell(2093, 0.25, 0.05))
    # gallery: dark air; lights go out row by row; one spot hums on
    t0, t1 = T("S6b"), T("S7a")
    region(s, t0, t1, lp(pink(int((t1 - t0) * SR)), 250) * 0.10, 1.0)
    pg = ph("S6b", 2)
    for k in range(5):
        place(s, pg + k * 0.18, soft_hit(70 + k * 5, 0.4, 0.15) + lp(rng.standard_normal(int(0.4 * SR)), 1500) *
              np.exp(-np.arange(int(0.4 * SR)) / SR / 0.02) * 0.2)
    place(s, pg + 0.6, np.sin(2 * math.pi * 120 * np.arange(int(2.0 * SR)) / SR) * env_ad(int(2.0 * SR), 0.3, 1.5) * 0.04)
    # reveal: a warm swell; end: final low hit
    place(s, T("S7a"), whoosh(1.4, 200, 1200, 0.2))
    place(s, T("S7c"), soft_hit(44, 2.5, 0.4))
    return s


def main():
    kdir = sys.argv[1] if len(sys.argv) > 1 else "/home/user/envs/kokoro"
    mp = os.path.join(AU, "murmur.wav")
    if os.path.exists(mp):
        mur, _ = sf.read(mp)
    else:
        mur = murmur(kdir)
        sf.write(mp, mur.astype(np.float32), SR)
    mus = score()[:NS]
    fx = sfx(mur)[:NS]
    sf.write(os.path.join(AU, "music.wav"), (mus / (np.abs(mus).max() + 1e-9) * 0.8).astype(np.float32), SR)
    sf.write(os.path.join(AU, "sfx.wav"), (fx / (np.abs(fx).max() + 1e-9) * 0.8).astype(np.float32), SR)
    vo, sr = sf.read(os.path.join(AU, "narration.wav"))
    if sr != SR:
        vo = signal.resample_poly(vo, SR, sr)
    v = np.zeros(NS)
    v[:min(NS, len(vo))] = vo[:NS]
    # sidechain: music and ambience duck under the voice
    envv = lp(np.abs(v), 6)
    envv = envv / (envv.max() + 1e-9)
    duck = 1 - 0.55 * np.clip(envv * 4, 0, 1)
    mus_n = mus / (np.sqrt(np.mean(mus ** 2)) + 1e-9)
    fx_n = fx / (np.sqrt(np.mean(fx ** 2)) + 1e-9)
    v_n = v / (np.sqrt(np.mean(v[v != 0] ** 2)) + 1e-9)
    mix = v_n * 1.0 + mus_n * 0.16 * duck + fx_n * 0.13 * (0.6 + 0.4 * duck)
    mix = np.tanh(mix / 6.0) * 6.0
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.9
    st = np.stack([mix, mix], 1)
    sf.write(os.path.join(AU, "mix.wav"), st.astype(np.float32), SR)
    print("mix ok", len(mix) / SR)


if __name__ == "__main__":
    main()
