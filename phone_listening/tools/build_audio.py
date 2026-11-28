"""Original procedural score + synthesised SFX, timed from the timeline, mixed under the narration.

Usage: avenv/bin/python tools/build_audio.py
Needs: assets/audio/narration.wav, assets/timeline.json
Writes: assets/audio/{music,sfx,mix}.wav
Nothing here is sampled from anywhere: every sound is generated from sine/noise/plucked-string maths.
"""
import json
import os

import numpy as np
import soundfile as sf
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
AUD = os.path.join(ROOT, "assets", "audio")
SR = 48000
TL = json.load(open(os.path.join(ROOT, "assets", "timeline.json")))
FPS = TL["fps"]
DUR = TL["duration"]
N = int(SR * (DUR + 0.5))
rng = np.random.default_rng(7)


def shot(name):
    s = next(x for x in TL["shots"] if x["name"] == name)
    ln = next(x for x in TL["lines"] if x["shot"] == name)
    ph = [int(round((p["start"] - s["start"]) * FPS)) + 1 for p in ln["phrases"]]
    return s, ph


def T(name, frame):
    """shot-local frame -> global seconds"""
    s, _ = shot(name)
    return s["start"] + (frame - 1) / FPS


def PH(name, i, extra=0):
    s, ph = shot(name)
    return T(name, ph[i] + extra)


# ================================================================ synth primitives
def env_exp(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))


def adsr(n, a=0.01, r=0.1):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def sine(f, dur, phase=0):
    t = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * f * t + phase)


def pluck(f, dur, decay=0.996, bright=0.6):
    """Karplus-Strong via lfilter."""
    n = int(dur * SR)
    p = max(2, int(SR / f))
    x = np.zeros(n)
    burst = rng.uniform(-1, 1, p)
    burst = signal.lfilter([bright], [1, -(1 - bright)], burst)
    x[:p] = burst
    a = np.zeros(p + 2)
    a[0] = 1
    a[p] = -decay * 0.5
    a[p + 1] = -decay * 0.5
    y = signal.lfilter([1], a, x)
    y = lp(y, 4200)
    fa = int(0.006 * SR)
    y[:fa] *= np.linspace(0, 1, fa)
    return y / (np.abs(y).max() + 1e-9)


def noise(dur):
    return rng.uniform(-1, 1, int(dur * SR))


def bp(x, lo, hi, order=2):
    b, a = signal.butter(order, [lo / (SR / 2), min(0.99, hi / (SR / 2))], "band")
    return signal.lfilter(b, a, x)


def lp(x, fc, order=2):
    b, a = signal.butter(order, fc / (SR / 2), "low")
    return signal.lfilter(b, a, x)


def hp(x, fc, order=2):
    b, a = signal.butter(order, fc / (SR / 2), "high")
    return signal.lfilter(b, a, x)


def add(buf, x, t, gain=1.0):
    i = int(t * SR)
    if i >= len(buf) or i + len(x) <= 0:
        return
    j = min(len(buf), i + len(x))
    s = max(0, i)
    buf[s:j] += gain * x[s - i:j - i]


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


# ================================================================ SFX
def sfx_ping(pitch=1.0):
    d = 0.5
    x = (sine(1320 * pitch, d) * 0.6 + sine(1980 * pitch, d) * 0.3 + sine(2640 * pitch, d) * 0.12) * env_exp(int(d * SR), 0.09)
    x[:int(0.003 * SR)] *= np.linspace(0, 1, int(0.003 * SR))
    return x


def sfx_pop(pitch=1.0):
    d = 0.14
    n = int(d * SR)
    f = np.linspace(900, 260, n) * pitch
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env_exp(n, 0.035) * adsr(n, 0.002, 0.02)


def sfx_tick():
    d = 0.03
    x = hp(noise(d), 3000) * env_exp(int(d * SR), 0.006)
    return x


def sfx_whoosh(d=0.6, lo=300, hi=3000, up=True):
    n = int(d * SR)
    x = noise(d)
    out = np.zeros(n)
    segs = 12
    for k in range(segs):
        a, b = k * n // segs, (k + 1) * n // segs
        fr = (k / segs) if up else (1 - k / segs)
        fc = lo + (hi - lo) * fr
        out[a:b] = bp(x, fc * 0.7, fc * 1.4)[a:b]
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return out * e


def sfx_riser(d):
    n = int(d * SR)
    t = np.arange(n) / SR
    f = 120 * (2 ** (3.2 * t / d))
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4
    nz = sfx_whoosh(d, 400, 6000, True) * 0.8
    e = (t / d) ** 2
    return (tone + nz) * e


def sfx_impact():
    d = 1.6
    n = int(d * SR)
    t = np.arange(n) / SR
    f = 90 * np.exp(-t * 3) + 38
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(n, 0.35)
    crack = hp(noise(d), 1500) * env_exp(n, 0.05) * 0.9
    glass = sum(sine(fr, d) * env_exp(n, 0.25 + 0.1 * k) for k, fr in enumerate((2310, 3170, 4420, 5630))) * 0.12
    return boom * 1.0 + crack + glass


def sfx_clack(pitch=1.0):
    d = 0.08
    n = int(d * SR)
    x = bp(noise(d), 1800 * pitch, 5200 * pitch) * env_exp(n, 0.012)
    x += sine(700 * pitch, d) * env_exp(n, 0.01) * 0.4
    return x


def sfx_blip(f0=880):
    d = 0.25
    return (sine(f0, d) + 0.5 * sine(f0 * 1.5, d)) * env_exp(int(d * SR), 0.05)


def sfx_snap():
    d = 0.35
    n = int(d * SR)
    x = hp(noise(d), 2500) * env_exp(n, 0.02)
    f = np.linspace(1600, 200, n)
    x += np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(n, 0.06) * 0.6
    return x


def sfx_stamp():
    d = 0.5
    n = int(d * SR)
    return (sine(70, d) * env_exp(n, 0.12) + lp(noise(d), 900) * env_exp(n, 0.03) * 0.8)


def build_sfx():
    buf = np.zeros(N)
    # S02: notification pings, bulge riser, burst, cards landing
    times = [14 + int(i * 11 - (i * i) * 0.35) for i in range(9)]
    for i, fr in enumerate(times):
        add(buf, sfx_ping(1.0 + 0.04 * (i % 3)), T("S02_notif_burst", fr), 0.32)
    add(buf, sfx_riser(36 / FPS), T("S02_notif_burst", 120), 0.45)
    add(buf, sfx_impact(), T("S02_notif_burst", 156), 0.85)
    for k in range(34):
        t = T("S02_notif_burst", 156) + 0.25 + rng.uniform(0, 1.3) ** 1.6
        add(buf, sfx_clack(rng.uniform(0.7, 1.4)), t, rng.uniform(0.1, 0.25))
    add(buf, sfx_whoosh(0.8, 200, 2500, False), T("S02_notif_burst", 158), 0.3)
    # bubbles / pops
    pops = [PH("S01_tapri_goa", 1, -4), PH("S04_tapri_scooty", 0, 10), PH("S04_tapri_scooty", 3, -2),
            PH("S05_night_ad", 1), PH("S08_tech_towers", 0, 8), PH("S08_tech_towers", 0, 14),
            PH("S16_watching", 3), PH("S17_question", 0, 2), PH("S18_share", 2, 12), PH("S03_listening", 0, 4)]
    for s in ("S11_tapri_circle",):
        for i in range(3):
            pops.append(PH(s, 1, 6 + i * 14))
    for k, (o) in enumerate((20, 0, 22, 0)):
        pass
    pops += [PH("S13_data_web", 0, 20), PH("S13_data_web", 1, 4), PH("S13_data_web", 1, 22), PH("S13_data_web", 2, 6)]
    for i, t in enumerate(pops):
        add(buf, sfx_pop(1.0 + 0.08 * (i % 4)), t, 0.35)
    # S05 notification for the ad
    add(buf, sfx_ping(0.9), PH("S05_night_ad", 1, -6), 0.35)
    # S06/S03 pulse blips
    for k in range(4):
        add(buf, sfx_blip(660), T("S03_listening", 1) + k * 40 / FPS, 0.08)
    # S07 scan sweep + stamp + counter ticks
    add(buf, sfx_whoosh(2.5, 400, 4000, True), T("S07_app_grid", 1), 0.18)
    for k in range(18):
        add(buf, sfx_tick(), PH("S07_app_grid", 1) + k * 0.055, 0.25)
    add(buf, sfx_stamp(), PH("S07_app_grid", 4), 0.7)
    # S08 mic-off clicks
    add(buf, sfx_clack(0.8), PH("S08_tech_towers", 1), 0.4)
    # S09 lines + S10 pins drop
    add(buf, sfx_whoosh(1.2, 300, 3500, True), PH("S09_how", 0), 0.2)
    add(buf, sfx_pop(0.7), PH("S10_city_pins", 1, 5), 0.4)
    add(buf, sfx_pop(0.8), PH("S10_city_pins", 2, 7), 0.4)
    # S12 typing + data hop
    s12 = shot("S12_friend_search")[1]
    for k in range(10):
        add(buf, sfx_tick(), T("S12_friend_search", s12[0] + 4 + int(k * 2.2)), 0.4)
    add(buf, sfx_whoosh(0.7, 800, 5000, True), PH("S12_friend_search", 2), 0.25)
    add(buf, sfx_ping(1.1), PH("S12_friend_search", 3, 10), 0.3)
    # S13 ad lands
    add(buf, sfx_ping(1.0), PH("S13_data_web", 4), 0.3)
    # S14 cable snap + slider
    add(buf, sfx_snap(), PH("S14_twist", 2), 0.5)
    add(buf, sfx_whoosh(0.9, 500, 3000, False), PH("S14_twist", 4), 0.22)
    # S15 indicator blips
    add(buf, sfx_blip(1175), PH("S15_mic_dot", 3), 0.3)
    add(buf, sfx_blip(1568), PH("S15_mic_dot", 3, 8), 0.3)
    # S18 send whoosh + received ping
    add(buf, sfx_whoosh(0.8, 600, 4500, True), PH("S18_share", 1), 0.3)
    add(buf, sfx_ping(1.2), PH("S18_share", 2, 12), 0.35)
    # soft whoosh on every cut
    for s in TL["shots"][1:]:
        if s["name"] not in ("S03_listening",):
            add(buf, sfx_whoosh(0.35, 500, 2500, True), s["start"] - 0.2, 0.06)
    return buf


# ================================================================ music
def build_music():
    buf = np.zeros(N)
    bpm = 96
    beat = 60 / bpm
    tonic = 50   # D3
    scale = [0, 3, 5, 7, 10, 12, 15, 17]   # D minor pentatonic-ish (kafi colour)
    burst = T("S02_notif_burst", 156)
    bulge = T("S02_notif_burst", 120)
    reveal = PH("S07_app_grid", 4)
    twist = PH("S14_twist", 0)
    end = DUR

    # tanpura-like drone: Pa Sa Sa Sa cycle, buzzy harmonics, through the whole piece
    cyc = 2.4
    t = 0.0
    k = 0
    while t < end:
        note = [tonic - 5, tonic, tonic, tonic - 12][k % 4]
        f = midi(note)
        d = 3.2
        n = int(d * SR)
        x = sum((1 / (h ** 0.9)) * sine(f * h * (1 + 0.0008 * h), d, rng.uniform(0, 6)) for h in range(1, 14))
        x *= env_exp(n, 1.1) * adsr(n, 0.03, 0.4)
        add(buf, lp(x, 2400), t, 0.05)
        t += cyc / 4
        k += 1

    # pluck arpeggio (8ths) — sections change density/register
    t = 0.2
    i = 0
    patt = [0, 2, 4, 2, 5, 4, 2, 1]
    while t < end - 1.0:
        sec_gain = 0.0
        if t < bulge:
            sec_gain = 0.10
        elif t < burst:
            sec_gain = 0.0
        elif t < burst + 1.2:
            sec_gain = 0.0
        elif t < reveal:
            sec_gain = 0.08
        elif t < twist:
            sec_gain = 0.11
        else:
            sec_gain = 0.12
        if sec_gain:
            deg = patt[i % 8] + (2 if (i // 16) % 4 == 2 else 0)
            m = tonic + 12 + scale[min(deg, 7)]
            add(buf, pluck(midi(m), 0.9, 0.994, 0.5) * adsr(int(0.9 * SR), 0.001, 0.2), t, sec_gain)
        t += beat / 2
        i += 1

    # soft pulse (kick + shaker) after the burst
    t = burst + 1.2
    j = 0
    while t < end - 1.5:
        if not (twist - 0.2 < t < twist + 2.0):
            kd = 0.3
            n = int(kd * SR)
            fk = 50 + 70 * env_exp(n, 0.03)
            kick = np.sin(2 * np.pi * np.cumsum(fk) / SR) * env_exp(n, 0.09) * adsr(n, 0.002, 0.08)
            add(buf, kick, t, 0.22 if j % 2 == 0 else 0.0)
            sh = hp(noise(0.06), 6000) * env_exp(int(0.06 * SR), 0.015) * adsr(int(0.06 * SR), 0.004, 0.02)
            add(buf, sh, t + beat / 2, 0.035)
        t += beat
        j += 1

    # pads under each section (chord tones of the drone)
    chords = [[0, 7, 15], [3, 10, 15], [5, 12, 17], [0, 7, 12]]
    t = burst + 1.0
    c = 0
    while t < end:
        d = beat * 8
        n = int(d * SR)
        x = np.zeros(n)
        for st in chords[c % 4]:
            f = midi(tonic + st)
            x += signal.sawtooth(2 * np.pi * f * np.arange(n) / SR) * 0.3
            x += signal.sawtooth(2 * np.pi * f * 1.004 * np.arange(n) / SR) * 0.3
        x = lp(x, 900) * adsr(n, 1.2, 1.5)
        add(buf, x, t, 0.035)
        t += d
        c += 1

    # riser into the burst handled in SFX; low swell at the reveal and at the end
    for tt in (reveal, end - 3.0):
        d = 3.0
        x = sum(sine(midi(tonic - 12 + s), d) for s in (0, 7, 12)) * np.sin(np.linspace(0, np.pi, int(d * SR))) ** 2
        add(buf, x, tt, 0.06)
    # fade out
    fo = int(2.0 * SR)
    e = int(end * SR)
    buf[e - fo:e] *= np.linspace(1, 0, fo)
    buf[e:] = 0
    return buf


# ================================================================ mix
def duck_env(vo, depth=0.45, att=0.05, rel=0.35):
    hop = int(0.01 * SR)
    n = len(vo) // hop
    r = np.sqrt(np.mean(vo[:n * hop].reshape(n, hop) ** 2, 1))
    on = (r > 0.01).astype(float)
    sm = np.zeros(n)
    a_c, r_c = np.exp(-0.01 / att), np.exp(-0.01 / rel)
    for i in range(n):
        c = a_c if on[i] > sm[i - 1] else r_c
        sm[i] = c * sm[i - 1] + (1 - c) * on[i] if i else on[i]
    g = 1 - depth * sm
    return np.repeat(g, hop)


def main():
    vo, sr = sf.read(os.path.join(AUD, "narration.wav"))
    assert sr == SR
    vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
    mus = build_music()
    sfx = build_sfx()
    g = duck_env(vo)
    g = np.pad(g, (0, N - len(g)), constant_values=1)[:N]
    mus *= g
    sf.write(os.path.join(AUD, "music.wav"), mus.astype(np.float32), SR)
    sf.write(os.path.join(AUD, "sfx.wav"), sfx.astype(np.float32), SR)
    # stereo: slight widening for music/sfx, VO centre
    musL = mus
    musR = np.roll(mus, int(0.012 * SR))
    mix = np.stack([vo * 1.0 + musL * 0.9 + sfx * 0.8, vo * 1.0 + musR * 0.9 + sfx * 0.8], 1)
    mix /= max(1e-6, np.abs(mix).max() / 0.95)
    mix = mix[:int(DUR * SR)]
    sf.write(os.path.join(AUD, "mix.wav"), mix.astype(np.float32), SR)
    print("mix ->", os.path.join(AUD, "mix.wav"), f"{len(mix) / SR:.2f}s")


if __name__ == "__main__":
    main()
