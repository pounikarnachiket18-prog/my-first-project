"""Synthesise the reel's original music bed and sound effects (no samples, no third-party audio).
Writes audio/music.wav and audio/sfx.wav (48 kHz stereo, 21.44 s). Timings follow the shot list.
Usage: python3 make_audio.py"""
import os
import wave

import numpy as np

SR = 48000
DUR = 21.44
N = int(SR * DUR)
rng = np.random.default_rng(7)
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "audio")

# key moments (seconds)
T_RED = 4.8        # grey breaker / red flag: bass drop
T_PARTY = 7.5      # cut to the party
T_SCRATCH = 9.9    # junior raises the paint bucket -> record scratch
T_BACK = 10.5      # music back after the pause
T_WHOOSH = 13.55   # blueprint top-down
T_RIDE = 15.0      # hero intro
T_TICK0 = 15.3     # indicator first lights (1.5 Hz blink in Blender)
T_HIT = 18.14      # front wheel hits the hidden hump
T_END = 20.4       # end card


def t_axis(n):
    return np.arange(n) / SR


def env(n, a=0.005, d=0.2):
    t = t_axis(n)
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    return e


def place(buf, sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * gain


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def lp_fast(x, cutoff):
    # one-pole low-pass via cumulative trick (block-wise python loop is slow; use FFT)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def hp_fast(x, cutoff):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (cutoff / np.maximum(f, 1e-3)) ** 4)
    return np.fft.irfft(X, len(x))


def bp_fast(x, lo, hi):
    return hp_fast(lp_fast(x, hi), lo)


# ---------------------------------------------------------------- instruments
def kick(gain=1.0):
    n = int(0.45 * SR)
    t = t_axis(n)
    f = 45 + 90 * np.exp(-t / 0.04)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / 0.18) * gain


def snare(gain=1.0):
    n = int(0.3 * SR)
    t = t_axis(n)
    nz = bp_fast(rng.standard_normal(n), 900, 7000) * np.exp(-t / 0.09)
    body = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05)
    return (0.55 * nz / np.max(np.abs(nz)) + 0.45 * body) * gain


def hat(gain=1.0, open_=False):
    n = int((0.25 if open_ else 0.06) * SR)
    t = t_axis(n)
    nz = hp_fast(rng.standard_normal(n), 7000)
    nz /= np.max(np.abs(nz))
    return nz * np.exp(-t / (0.08 if open_ else 0.015)) * gain


def keys(freqs, dur, gain=0.2):
    """soft electric-piano chord: sine + a little 2nd/3rd harmonic, slow attack, tremolo"""
    n = int(dur * SR)
    t = t_axis(n)
    out = np.zeros(n)
    for k, fr in enumerate(freqs):
        det = 1 + 0.002 * (k - 1)
        s = np.sin(2 * np.pi * fr * det * t) + 0.25 * np.sin(4 * np.pi * fr * t) * np.exp(-t / 0.3) + 0.08 * np.sin(6 * np.pi * fr * t)
        out += s
    e = np.minimum(1, t / 0.02) * (0.55 + 0.45 * np.exp(-t / 0.6)) * np.minimum(1, (dur - t) / 0.08)
    trem = 1 + 0.08 * np.sin(2 * np.pi * 4.5 * t)
    return out * e * trem * gain / len(freqs)


def bass(fr, dur, gain=0.35):
    n = int(dur * SR)
    t = t_axis(n)
    s = np.sin(2 * np.pi * fr * t) + 0.3 * np.sin(4 * np.pi * fr * t)
    e = np.minimum(1, t / 0.01) * np.exp(-t / 0.5) * np.minimum(1, (dur - t) / 0.03)
    return s * e * gain


def note(fr):
    return 440.0 * 2 ** ((fr - 69) / 12)


# ---------------------------------------------------------------- music bed
def music():
    L = np.zeros(N)
    bpm = 88.0
    beat = 60 / bpm
    bar = 4 * beat
    # Am9 - Fmaj7 - Cmaj7 - G6 (lo-fi loop); darker Dm - Am - E7 for the "red flag" section
    prog_bright = [[57, 60, 64, 67, 71], [53, 57, 60, 64], [48, 55, 59, 64], [55, 59, 62, 64]]
    prog_dark = [[50, 53, 57, 60], [45, 48, 52, 55], [52, 56, 59, 62], [45, 48, 52, 57]]
    roots_bright = [45, 41, 36, 43]
    roots_dark = [38, 33, 40, 33]

    def section(t0, t1, prog, roots, drums, hats, gain=1.0):
        t = t0
        k = 0
        while t < t1 - 0.05:
            d = min(bar, t1 - t)
            place(L, keys([note(m) for m in prog[k % 4]], d, 0.22 * gain), t)
            place(L, bass(note(roots[k % 4] - 12), d * 0.55, 0.32 * gain * (1 if drums else 0.6)), t)
            if drums:
                for b in range(4):
                    tb = t + b * beat
                    if tb >= t1:
                        break
                    if b in (0, 2):
                        place(L, kick(0.75 * gain), tb)
                    if b == 2 and k % 2 == 1:
                        place(L, kick(0.45 * gain), tb + beat * 0.5)
                    if b in (1, 3):
                        place(L, snare(0.32 * gain), tb + 0.012)
            if hats:
                for e8 in range(8):
                    th = t + e8 * beat / 2 + (0.03 if e8 % 2 else 0)  # swing
                    if th < t1:
                        place(L, hat((0.10 if e8 % 2 else 0.14) * gain), th)
            t += bar
            k += 1

    section(0.0, T_RED, prog_bright, roots_bright, drums=False, hats=True, gain=0.8)
    section(T_RED, T_PARTY, prog_dark, roots_dark, drums=True, hats=False, gain=0.9)
    section(T_PARTY, T_SCRATCH, prog_bright, roots_bright, drums=True, hats=True, gain=1.0)
    section(T_BACK, T_RIDE, prog_bright, roots_bright, drums=True, hats=True, gain=0.95)
    section(T_RIDE, T_HIT, prog_dark, roots_dark, drums=True, hats=True, gain=1.0)
    # riser into the hit
    n = int((T_HIT - 16.2) * SR)
    t = t_axis(n)
    rs = bp_fast(rng.standard_normal(n), 600, 6000) * (t / t[-1]) ** 2
    rs /= np.max(np.abs(rs))
    place(L, rs * 0.18, 16.2)
    # hard cut at the hit, then silence; brand sting at the end card
    L[int(T_HIT * SR):] = 0
    # tape-stop at the scratch
    i0, i1 = int(T_SCRATCH * SR), int(T_BACK * SR)
    L[i0:i1] = 0
    # vinyl crackle over the music parts
    cr = np.zeros(N)
    pops = rng.integers(0, N, 900)
    cr[pops] = rng.uniform(-1, 1, len(pops))
    cr = hp_fast(cr, 2000) * 0.25 + hp_fast(rng.standard_normal(N), 4000) * 0.004
    cr[int(T_HIT * SR):] = 0
    L += cr
    # sting
    st = np.zeros(int(1.1 * SR))
    for m, dt in ((69, 0.0), (73, 0.07), (76, 0.14), (81, 0.21)):
        place(st, keys([note(m), note(m + 12)], 0.9 - dt, 0.5), dt)
    place(st, kick(0.8), 0.0)
    place(L, st, T_END)
    fade_in = np.minimum(1, t_axis(N) / 0.4)
    return L * fade_in


# ---------------------------------------------------------------- sound effects
def ding():
    n = int(1.2 * SR)
    t = t_axis(n)
    s = sum(np.sin(2 * np.pi * f * t) * a * np.exp(-t / dd) for f, a, dd in ((1568, 1, 0.5), (3136, 0.3, 0.2), (2349, 0.4, 0.35)))
    return s * np.minimum(1, t / 0.002) * 0.35


def sub_drop():
    n = int(1.6 * SR)
    t = t_axis(n)
    f = 110 * np.exp(-t / 0.5) + 32
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.7)
    return np.tanh(2.2 * s) * 0.55


def sting_low():
    n = int(1.4 * SR)
    t = t_axis(n)
    s = sum(np.sin(2 * np.pi * f * t + 3 * np.sin(2 * np.pi * 2.0 * f * t) * np.exp(-t / 0.2)) for f in (98, 103.8, 146.8))
    return s / 3 * np.minimum(1, t / 0.01) * np.exp(-t / 0.6) * 0.3


def chatter(dur):
    """party murmur: band-passed noise with syllable-rate modulation, several 'voices'"""
    n = int(dur * SR)
    t = t_axis(n)
    out = np.zeros(n)
    for v in range(7):
        f0 = rng.uniform(300, 900)
        nz = bp_fast(rng.standard_normal(n), f0, f0 * 2.6)
        rate = rng.uniform(3.5, 6.0)
        syl = np.clip(np.sin(2 * np.pi * rate * t + rng.uniform(0, 6)) + 0.3 * np.sin(2 * np.pi * rate * 0.37 * t), 0, None) ** 1.5
        phrase = (np.sin(2 * np.pi * rng.uniform(0.2, 0.45) * t + rng.uniform(0, 6)) > -0.3).astype(float)
        phrase = lp_fast(phrase, 6)
        out += nz / np.std(nz) * syl * phrase
    out = lp_fast(out, 3500)
    return out / np.max(np.abs(out)) * 0.22


def laugh(t0_gain=0.25):
    n = int(1.2 * SR)
    t = t_axis(n)
    out = np.zeros(n)
    for v, f0 in enumerate((180, 240, 310)):
        ha = (np.sin(2 * np.pi * 6.5 * t + v) > 0.2).astype(float)
        ha = lp_fast(ha, 40)
        vib = 2 * np.pi * np.cumsum(f0 * (1 + 0.06 * np.sin(2 * np.pi * 6.5 * t)) * (1 - 0.25 * t)) / SR
        voice = np.sign(np.sin(vib)) * 0.3 + np.sin(vib)
        out += lp_fast(voice, 1800) * ha * np.exp(-t / 0.7)
    return out / np.max(np.abs(out)) * t0_gain


def clink():
    n = int(0.6 * SR)
    t = t_axis(n)
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, d in ((3520, 0.25), (5270, 0.12), (4180, 0.18)))
    return s * 0.12


def scratch():
    n = int(0.45 * SR)
    t = t_axis(n)
    pos = np.sin(2 * np.pi * 2.2 * t) * np.exp(-t / 0.4)
    spd = np.abs(np.gradient(pos)) * SR
    nz = bp_fast(rng.standard_normal(n), 400, 4000)
    tone = np.sin(2 * np.pi * np.cumsum(200 + 900 * spd / spd.max()) / SR)
    return (0.6 * nz / np.max(np.abs(nz)) + 0.5 * tone) * (spd / spd.max()) * 0.4


def whoosh(dur=0.7, gain=0.3):
    n = int(dur * SR)
    t = t_axis(n)
    nz = rng.standard_normal(n)
    e = np.sin(np.pi * t / dur) ** 2
    out = np.zeros(n)
    blk = 2048
    for i in range(0, n, blk):
        c = 400 + 4000 * e[min(n - 1, i + blk // 2)]
        out[i:i + blk] = bp_fast(nz[i:i + blk], c * 0.5, c * 1.5)[: len(out[i:i + blk])]
    return out / np.max(np.abs(out)) * e * gain


def tick(hi=True):
    n = int(0.05 * SR)
    t = t_axis(n)
    f = 2400 if hi else 1700
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.006) + bp_fast(rng.standard_normal(n), 1500, 6000) * np.exp(-t / 0.003) * 0.4
    return s * 0.22


def scooter_hum(dur):
    n = int(dur * SR)
    t = t_axis(n)
    f = 62 + 4 * np.sin(2 * np.pi * 0.7 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(k * ph) / k for k in range(1, 7))
    s = lp_fast(s, 900) + bp_fast(rng.standard_normal(n), 200, 900) * 0.15
    e = np.minimum(1, t / 0.5)
    return s / np.max(np.abs(s)) * e * 0.12


def thud():
    n = int(1.0 * SR)
    t = t_axis(n)
    body = np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-t / 0.03)) / SR) * np.exp(-t / 0.15)
    crunch = bp_fast(rng.standard_normal(n), 300, 5000) * np.exp(-t / 0.05)
    crunch /= np.max(np.abs(crunch))
    scrape = bp_fast(rng.standard_normal(n), 1500, 7000) * np.clip((t - 0.15) / 0.05, 0, 1) * np.exp(-np.clip(t - 0.15, 0, None) / 0.25)
    scrape /= np.max(np.abs(scrape)) + 1e-9
    return np.tanh(1.5 * (0.9 * body + 0.6 * crunch + 0.25 * scrape)) * 0.8


def wind(dur):
    n = int(dur * SR)
    t = t_axis(n)
    nz = lp_fast(rng.standard_normal(n), 500)
    swell = 0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * t)
    return nz / np.std(nz) * swell * 0.035


def ambience(dur):
    """night road: distant traffic rumble + crickets"""
    n = int(dur * SR)
    t = t_axis(n)
    rum = lp_fast(rng.standard_normal(n), 180)
    rum = rum / np.std(rum) * 0.03
    cr = np.zeros(n)
    for c in range(3):
        f = rng.uniform(4200, 5200)
        chirp = (np.sin(2 * np.pi * rng.uniform(14, 18) * t) > 0.6) * (np.sin(2 * np.pi * rng.uniform(0.5, 0.8) * t + c) > 0.3)
        cr += np.sin(2 * np.pi * f * t) * lp_fast(chirp.astype(float), 200)
    return rum + cr * 0.012


def car_pass(dur, t_mid):
    n = int(dur * SR)
    t = t_axis(n)
    nz = bp_fast(rng.standard_normal(n), 120, 2500)
    nz /= np.std(nz)
    g = 1 / (1 + ((t - t_mid) / 0.6) ** 2)
    return nz * g * 0.12


def sfx():
    S = np.zeros(N)
    place(S, ambience(T_PARTY), 0, 1.0)
    place(S, car_pass(3.0, 1.6), 0.0)              # SUV passes in S01
    place(S, car_pass(1.8, 0.9), 3.0, 0.7)         # City at the yellow hump (S02)
    place(S, ding(), 3.4)                           # GREEN FLAG
    place(S, sub_drop(), T_RED)                     # RED FLAG
    place(S, sting_low(), T_RED + 0.05)
    place(S, whoosh(0.6, 0.18), T_PARTY - 0.3)
    place(S, chatter(T_SCRATCH - T_PARTY), T_PARTY)
    place(S, clink(), 8.3)
    place(S, clink(), 8.45)
    place(S, scratch(), T_SCRATCH - 0.1)
    place(S, chatter(T_WHOOSH - T_BACK), T_BACK, 0.8)
    place(S, laugh(0.22), T_BACK + 0.05)
    place(S, whoosh(0.8, 0.3), T_WHOOSH - 0.2)     # blueprint
    # pen scribble for the red ring
    n = int(0.9 * SR)
    sc = bp_fast(rng.standard_normal(n), 2500, 8000) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t_axis(n))) ** 2
    place(S, sc / np.max(np.abs(sc)) * 0.06, 14.0)
    place(S, scooter_hum(T_HIT - T_RIDE + 0.1), T_RIDE)
    # indicator: tick on every on/off edge, keeps going after the fall
    k = 0
    while True:
        ton = T_TICK0 + k / 1.5
        if ton > T_END + 1.0:
            break
        place(S, tick(True), ton, 1.0 if ton < T_HIT else 1.15)
        place(S, tick(False), ton + 1 / 3, 1.0 if ton < T_HIT else 1.15)
        k += 1
    place(S, thud(), T_HIT)
    place(S, wind(DUR - T_HIT), T_HIT + 0.2)
    return S


def write(path, mono, width=0.0):
    x = mono / max(1.0, np.max(np.abs(mono)) / 0.95)
    st = np.stack([x, x], axis=1)
    pcm = (st * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", path, round(float(np.max(np.abs(mono))), 3))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    write(os.path.join(OUT, "music.wav"), music() * 0.8)
    write(os.path.join(OUT, "sfx.wav"), sfx())
