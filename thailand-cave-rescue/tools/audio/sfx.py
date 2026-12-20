"""Sound design: every effect is synthesised (filtered noise, modal resonators, chirps)."""
import json, os
import numpy as np
from dsp import SR, RNG, Bus, additive, env_adsr, lp, hp, bp, noise, pan, reverb, t_

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def fade(x, a=0.05, b=0.05):
    N = x.shape[-1]; a = min(int(a * SR), N // 2); b = min(int(b * SR), N // 2)
    e = np.ones(N, np.float32); e[:a] = np.linspace(0, 1, a); e[N - b:] = np.linspace(1, 0, b)
    return x * e


# ---------------------------------------------------------------- elements
def drip(f=None, vel=1.0):
    f = f or RNG.uniform(900, 2200)
    t = t_(0.18)
    fr = f * (1 + 1.8 * (t / 0.18))                    # rising "plink"
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 38)
    return (x * vel * 0.5).astype(np.float32)


def bubble(f=None, vel=1.0):
    f = f or RNG.uniform(300, 1400)
    d = 0.05 + 300 / f * 0.02
    t = t_(d)
    fr = f * (1 + 2.5 * t / d)
    return (np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 9 / d) * vel * 0.35).astype(np.float32)


def bubbles(dur, rate=25, lo=250, hi=1300):
    out = np.zeros(int(dur * SR), np.float32)
    for _ in range(int(dur * rate)):
        b = bubble(RNG.uniform(lo, hi), RNG.uniform(0.3, 1.0))
        i = RNG.integers(0, max(1, len(out) - len(b))); out[i:i + len(b)] += b
    return out


def rain(dur, heavy=1.0, muffled=False):
    x = noise(dur, "pink") * 0.25
    x = hp(x, 400) if not muffled else lp(x, 900)
    # patter: sparse droplet clicks
    d = np.zeros_like(x); k = int(dur * 300 * heavy)
    idx = RNG.integers(0, len(x), k); d[idx] = RNG.uniform(-1, 1, k)
    x += bp(d, 2000, 9000) * 0.6
    swell = 0.8 + 0.2 * np.sin(2 * np.pi * 0.07 * t_(dur) + RNG.uniform(0, 6))
    return (x * heavy * swell).astype(np.float32)


def thunder(dur=5.0):
    x = noise(dur, "brown")
    t = t_(dur)
    e = np.exp(-t * 0.9) * (1 + 1.5 * np.exp(-((t - 0.15) / 0.08) ** 2))
    crack = hp(noise(dur), 1500) * np.exp(-t * 14) * 0.25
    return (lp(x, 300) * e * 1.6 + crack).astype(np.float32)


def wind(dur, g=1.0):
    x = noise(dur, "pink")
    m = 0.6 + 0.4 * np.sin(2 * np.pi * 0.09 * t_(dur)) * np.sin(2 * np.pi * 0.031 * t_(dur) + 1)
    return (bp(x, 150, 900) * m * 0.5 * g).astype(np.float32)


def birds(dur, density=1.2):
    out = np.zeros(int(dur * SR), np.float32)
    for _ in range(int(dur * density)):
        f0 = RNG.uniform(2800, 5200); nn = RNG.integers(2, 6); tt = 0
        for _ in range(nn):
            d = RNG.uniform(0.04, 0.11); t = t_(d)
            fr = f0 * (1 + RNG.uniform(-0.25, 0.35) * t / d)
            s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / d) ** 2 * 0.12
            i = RNG.integers(0, max(1, len(out) - SR)) if tt == 0 else i
            j = i + int(tt * SR)
            if j + len(s) < len(out): out[j:j + len(s)] += s
            tt += d + RNG.uniform(0.03, 0.09)
    return out


def babble(dur, voices=12, g=1.0):
    """Crowd murmur: noise through moving vowel formants, syllabic amplitude."""
    out = np.zeros(int(dur * SR), np.float32)
    t = t_(dur)
    for v in range(voices):
        x = noise(dur, "pink")
        f1 = RNG.uniform(400, 800); f2 = RNG.uniform(1100, 2200)
        y = bp(x, f1 * 0.8, f1 * 1.2) + 0.6 * bp(x, f2 * 0.85, f2 * 1.15)
        syl = np.clip(np.sin(2 * np.pi * RNG.uniform(3, 5) * t + RNG.uniform(0, 6)), 0, 1) ** 2
        phr = np.clip(np.sin(2 * np.pi * RNG.uniform(0.15, 0.4) * t + RNG.uniform(0, 6)) + 0.3, 0, 1)
        out += y * syl * phr
    return (lp(out, 2500) / np.sqrt(voices) * g).astype(np.float32)


def breath_reg(dur, period=3.6):
    """Diver regulator: inhale hiss, exhale bubble burst."""
    out = np.zeros(int(dur * SR), np.float32); k = 0
    while k * period < dur:
        i = int(k * period * SR)
        inh = bp(noise(1.1), 1500, 6000) * np.sin(np.pi * t_(1.1) / 1.1) ** 1.5 * 0.18
        exh = bubbles(1.4, rate=60, lo=200, hi=900) * np.linspace(1, 0.2, int(1.4 * SR))
        for clip, off in ((inh, 0.0), (exh, 1.35)):
            j = i + int(off * SR)
            if j < len(out): m = min(len(clip), len(out) - j); out[j:j + m] += clip[:m]
        k += 1
    return out


def breath(dur, period=3.2, g=1.0):
    out = np.zeros(int(dur * SR), np.float32); k = 0
    while k * period < dur:
        d = period * 0.8; c = bp(noise(d), 300, 2500) * np.sin(np.pi * t_(d) / d) ** 2 * 0.15
        i = int(k * period * SR); m = min(len(c), len(out) - i)
        if m > 0: out[i:i + m] += c[:m]
        k += 1
    return out * g


def hum(dur, f=50, g=1.0):
    x = additive(f, dur, [(1, 1, None), (2, 0.6, None), (3, 0.3, None), (4, 0.2, None)], phase_rand=False)
    x += lp(noise(dur), 400) * 0.3
    return (x * 0.2 * g).astype(np.float32)


def impact(dur=3.0, g=1.0):
    t = t_(dur)
    f = 48 * np.exp(-t * 0.6) + 28
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    x += lp(noise(dur), 900) * np.exp(-t * 9) * 0.5
    return (x * g).astype(np.float32)


def whoosh(dur=0.9, g=1.0):
    t = t_(dur); x = noise(dur, "pink")
    fc = 300 + 2500 * np.sin(np.pi * t / dur) ** 2
    y = np.zeros_like(x)
    for s in range(0, len(x), 2400):   # piecewise band-pass sweep
        c = fc[s]; y[s:s + 2400] = bp(x[max(0, s - 4800):s + 2400], c * 0.6, c * 1.4)[-len(x[s:s + 2400]):]
    return (y * np.sin(np.pi * t / dur) ** 2 * 0.5 * g).astype(np.float32)


def tick(g=1.0):
    t = t_(0.03)
    return (bp(noise(0.03), 2500, 7000) * np.exp(-t * 300) * 0.6 * g).astype(np.float32)


def heartbeat(dur, bpm=62, g=1.0):
    out = np.zeros(int(dur * SR), np.float32); per = 60 / bpm; k = 0
    one = lambda: np.sin(2 * np.pi * 52 * t_(0.16)) * np.exp(-t_(0.16) * 28)
    while k * per < dur:
        for off, v in ((0, 1.0), (0.22, 0.7)):
            i = int((k * per + off) * SR); c = one() * v
            if i + len(c) < len(out): out[i:i + len(c)] += c
        k += 1
    return lp(out, 160) * 0.9 * g


def splash(g=1.0):
    d = 1.6; t = t_(d)
    x = bp(noise(d), 300, 5000) * np.exp(-t * 4) * 0.6 + bubbles(d, 80) * np.exp(-t * 2)
    return (x * g).astype(np.float32)


def scrape(dur, g=1.0):
    x = bp(noise(dur), 800, 4000)
    m = np.clip(np.sin(2 * np.pi * 1.4 * t_(dur)), 0, 1) ** 3
    return (x * m * 0.25 * g).astype(np.float32)


def water_roar(dur, g=1.0):
    return (lp(noise(dur, "pink"), 1500) * 0.4 * g + lp(noise(dur, "brown"), 200) * 0.6 * g).astype(np.float32)


def underwater_bed(dur, g=1.0):
    x = lp(noise(dur, "brown"), 250) * 0.8
    x += lp(bubbles(dur, 4, 150, 500), 1200)
    return (x * g).astype(np.float32)


def siren(dur, g=1.0):
    t = t_(dur); f = 700 + 250 * np.sign(np.sin(2 * np.pi * 0.6 * t))
    f = lp(f, 8)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return (lp(x, 1400) * 0.12 * g).astype(np.float32)


def radio(dur, g=1.0):
    x = bp(noise(dur), 400, 3000) * 0.05
    talk = babble(dur, 2) * 3
    gate = (np.sin(2 * np.pi * 0.25 * t_(dur)) > 0.2).astype(np.float32)
    gate = lp(gate, 30)
    return (bp(talk * gate, 500, 2800) * 0.8 + x * gate) * g


def drill(dur, g=1.0):
    t = t_(dur)
    x = additive(38, dur, [(k, 1 / k, None) for k in range(1, 12)], phase_rand=False)
    x *= 0.7 + 0.3 * np.sin(2 * np.pi * 9 * t)
    x += bp(noise(dur), 200, 1200) * 0.5
    return (lp(x, 900) * 0.35 * g).astype(np.float32)


def pencil(dur, g=1.0):
    x = bp(noise(dur), 2500, 9000)
    m = np.clip(np.sin(2 * np.pi * 2.2 * t_(dur)) + 0.4, 0, 1)
    return (x * m * 0.06 * g).astype(np.float32)


def footsteps(dur, rate=1.9, surface="grass", g=1.0):
    out = np.zeros(int(dur * SR), np.float32); k = 0
    while k / rate < dur:
        d = 0.12; c = noise(d) * np.exp(-t_(d) * 40)
        c = bp(c, 200, 1800) if surface == "grass" else bp(c, 600, 5000)
        i = int((k / rate + RNG.uniform(-0.02, 0.02)) * SR)
        if 0 <= i < len(out) - len(c): out[i:i + len(c)] += c * RNG.uniform(0.6, 1)
        k += 1
    return out * 0.5 * g


def tyres(dur, g=1.0):
    x = lp(noise(dur, "brown"), 600) * 0.5 + bp(noise(dur), 1500, 6000) * 0.05
    chain = np.zeros_like(x); k = int(dur * 14); idx = RNG.integers(0, len(x), k); chain[idx] = 1
    chain = bp(chain, 3000, 9000) * 0.8
    return ((x + chain) * g).astype(np.float32)


def drips(dur, rate=0.8, big=False):
    out = np.zeros(int(dur * SR), np.float32)
    for _ in range(max(1, int(dur * rate))):
        d = drip(RNG.uniform(700, 1600) if big else None, RNG.uniform(0.5, 1))
        i = RNG.integers(0, max(1, len(out) - len(d))); out[i:i + len(d)] += d
    return out


# ---------------------------------------------------------------- per-shot cues
def cues(shots):
    """Return list of (t, clip(2,N), gain, reverb_seconds, wet)."""
    S = {s["id"]: s for s in shots}
    L = []

    def at(sid, off=0.0):
        return S[sid]["t0"] + off

    def dur(sid):
        return S[sid]["t1"] - S[sid]["t0"]

    def add(t, x, g=1.0, rv=0.0, wet=0.0, p=0.0):
        L.append((t, x if x.ndim == 2 else pan(x, p), g, rv, wet))

    add(0, fade(hum(4.0, 33, 1.2), 1.5, 0.5), 0.8)
    add(at("S01", 3.55), drip(1300, 1.0), 0.9, 3.0, 0.6)
    add(at("S02", 0.35), impact(1.6, 0.6), 0.6)
    add(at("S02", 0.5), fade(underwater_bed(8.0), 0.3, 1.0), 0.9)
    add(at("S03"), fade(breath_reg(5.0, 3.0), 0.5, 1.0), 0.35, 2.0, 0.4)
    add(at("S04"), fade(drips(5.4, 1.4, True), 0.2, 1.0), 0.9, 4.5, 0.75)
    add(at("S04"), fade(wind(5.4, 0.4), 1.5, 1.5), 0.6)
    add(at("S05", 0.08), impact(3.0, 1.0), 1.0, 2.5, 0.3)
    add(at("S06", 0.1), whoosh(0.9), 0.6, p=-0.3)
    add(at("S06", 3.0), tick(), 0.6)
    add(at("S07"), fade(birds(dur("S07") + dur("S08")) + wind(dur("S07") + dur("S08"), 0.6), 0.6, 0.6), 0.7)
    add(at("S08"), fade(footsteps(dur("S08"), 2.4) + footsteps(dur("S08"), 2.1), 0.2, 0.3), 0.6)
    add(at("S08", 0.5), fade(babble(3.2, 5, 0.6), 0.6, 0.8), 0.5)
    add(at("S09", 1.0), additive(2600, 0.55, [(1, 1, None)], vib=(28, 120)) * env_adsr(int(0.55 * SR), 0.02, 0.05, 0.8, 0.1) * 0.05, 1.0, 2.0, 0.4, 0.4)
    add(at("S09"), fade(birds(dur("S09") + dur("S10"), 0.8), 0.4, 0.4), 0.6)
    add(at("S10", 0.3), fade(babble(3.5, 6, 0.8), 0.4, 0.8), 0.5)
    add(at("S11"), fade(tyres(dur("S11")), 0.4, 0.5), 0.8)
    add(at("S12"), fade(hum(dur("S12"), 41, 0.8), 1.5, 1.0), 0.6)
    add(at("S13"), fade(footsteps(dur("S13"), 2.0, "rock"), 0.3, 1.5), 0.5, 2.5, 0.6)
    add(at("S13"), fade(drips(dur("S13"), 0.8), 0.5, 1.0), 0.6, 3.0, 0.6)
    add(at("S13", dur("S13") - 3.5), fade(rain(4.0, 0.6), 2.5, 0.2), 0.7)  # sound bridge
    add(at("S14"), fade(rain(dur("S14"), 1.2), 0.1, 0.6), 0.9)
    add(at("S14", 1.4), thunder(5.0), 0.9, 2.0, 0.3)
    add(at("S15"), fade(water_roar(dur("S15")) * np.linspace(0.2, 1.0, int(dur("S15") * SR)), 0.3, 0.6), 0.6, 2.5, 0.5)
    add(at("S16"), fade(breath(dur("S16"), 1.6, 1.0) + bp(noise(dur("S16")), 300, 3000) * 0.04, 0.3, 0.6), 0.7, 2.5, 0.5)
    add(at("S17"), fade(drips(dur("S17"), 0.5, True), 0.3, 1.5), 0.7, 4.0, 0.7)
    add(at("S18"), fade(rain(dur("S18"), 1.0), 0.3, 0.3), 0.8)
    add(at("S18"), fade(footsteps(dur("S18"), 2.0, "rock"), 0.3, 0.3), 0.5)
    add(at("S19"), fade(hum(dur("S19"), 50, 1.0) + rain(dur("S19"), 0.5), 0.4, 0.4), 0.7)
    add(at("S19", 2.0), fade(radio(6.0), 0.2, 0.2), 0.5, p=0.4)
    add(at("S20"), fade(babble(dur("S20"), 24, 1.2) + rain(dur("S20"), 0.4), 0.3, 0.3), 0.7)
    add(at("S21"), fade(hum(dur("S21"), 60, 1.2) + water_roar(dur("S21"), 0.9), 0.3, 0.5), 0.6)
    add(at("S22"), fade(underwater_bed(dur("S22"), 1.0) + breath_reg(dur("S22"), 3.1), 0.2, 0.4), 0.8)
    add(at("S23"), fade(drips(dur("S23"), 1.2, True), 0.3, 0.3), 0.8, 3.0, 0.6)
    add(at("S24"), fade(scrape(dur("S24")), 0.2, 0.4), 0.8, 2.0, 0.4)
    add(at("S25"), fade(breath(dur("S25"), 4.0, 0.6) + drips(dur("S25"), 0.3), 0.5, 1.0), 0.6, 3.0, 0.6)
    for k in range(int(dur("S26") * 2)): add(at("S26", k * 0.5), tick(1.0 if k % 2 == 0 else 0.6), 0.8, 1.0, 0.2)
    add(at("S27"), fade(underwater_bed(dur("S27")) + breath_reg(dur("S27"), 3.4) + breath_reg(dur("S27"), 3.9) * 0.6, 0.3, 0.3), 0.8)
    add(at("S28", 0.6), splash(0.7), 0.8, 2.5, 0.5)
    add(at("S28", 1.2), fade(drips(3.0, 2.0), 0.1, 0.5), 0.6, 3.0, 0.6)
    add(at("S29"), fade(scrape(dur("S29"), 0.4) + drips(dur("S29"), 0.6), 0.3, 0.3), 0.7, 3.0, 0.6)
    add(at("S30"), fade(drips(dur("S30"), 0.4), 0.3, 0.3), 0.6, 3.0, 0.6)
    add(at("S32"), fade(bp(noise(dur("S32")), 1500, 7000) * 0.03 * (np.sin(2 * np.pi * 0.7 * t_(dur("S32"))) > 0.6), 0.3, 0.3), 0.8, 2.0, 0.4)
    add(at("S33"), fade(babble(dur("S33"), 20, 1.4) * np.linspace(1, 0.25, int(dur("S33") * SR)) + rain(dur("S33"), 0.3), 0.2, 1.0), 0.6)
    add(at("S34", 0.3), tick(), 0.6); add(at("S34", 0.7), tick(), 0.5); add(at("S34", 1.1), tick(), 0.5)
    for k in range(4): add(at("S35", 0.9 + k * (dur("S35") - 1.6) / 4), fade(bp(noise(0.25), 1500, 6000) * np.exp(-t_(0.25) * 14) * 0.4), 0.6)
    add(at("S36"), fade(drill(dur("S36")) + wind(dur("S36"), 0.6), 0.6, 0.6), 0.7)
    add(at("S37"), fade(underwater_bed(dur("S37")) + scrape(dur("S37"), 0.6) + breath_reg(dur("S37"), 3.0) * 0.7, 0.3, 0.3), 0.8)
    add(at("S38"), fade(heartbeat(dur("S38"), 64), 0.5, 0.6), 0.9)
    add(at("S39"), fade(drips(dur("S39"), 0.6, True), 0.3, 0.3), 0.7, 4.0, 0.7)
    s40 = dur("S40")
    br40 = breath_reg(6.6, 2.2); br40 = np.pad(br40, (0, int(s40 * SR) - len(br40)))
    add(at("S40"), fade(underwater_bed(s40) + br40, 0.3, 3.5), 0.6)  # breathing stops ~6.6 s in
    add(at("S41"), fade(rain(dur("S41"), 1.3), 0.6, 0.4), 0.9)
    add(at("S41", 0.8), thunder(6.0), 1.0, 2.0, 0.3)
    add(at("S42"), fade(pencil(dur("S42")) + drips(dur("S42"), 0.3), 0.3, 0.5), 0.8, 2.0, 0.4)
    add(at("S43"), fade(lp(rain(dur("S43"), 1.0), 1800) * 1.2, 0.4, 0.3), 0.8)
    add(at("S44"), fade(breath(dur("S44"), 3.5, 0.6), 0.4, 0.4), 0.6, 2.0, 0.5)
    for k in (1.6, 4.2): add(at("S44", k), fade(bp(noise(0.35), 1800, 8000) * 0.25, 0.01, 0.1), 0.6, 2.0, 0.4)
    add(at("S45"), fade(underwater_bed(dur("S45")) + bubbles(dur("S45"), 18, 600, 1800), 0.2, 0.3), 0.8)
    add(at("S46"), fade(hum(dur("S46"), 50, 0.6) + drips(dur("S46"), 0.5), 0.4, 0.4), 0.5, 2.5, 0.5)
    add(at("S46", 4.6), splash(1.0), 0.9, 3.0, 0.5)
    add(at("S47"), fade(radio(dur("S47"), 1.0), 0.1, 0.2), 0.6)
    add(at("S48"), fade(underwater_bed(dur("S48")) + breath_reg(dur("S48"), 3.3), 0.2, 0.3), 0.8)
    add(at("S49"), fade(babble(dur("S49"), 8, 0.9) + footsteps(dur("S49"), 3, "rock"), 0.3, 0.3), 0.6, 2.5, 0.5)
    add(at("S50"), fade(rain(dur("S50"), 0.9) + babble(dur("S50"), 10, 0.4), 0.3, 0.3), 0.8)
    add(at("S51"), fade(rain(dur("S51"), 0.6) + footsteps(dur("S51"), 2.2, "rock"), 0.3, 0.3), 0.6)
    add(at("S52"), fade(siren(dur("S52")) + rain(dur("S52"), 0.4), 0.8, 0.6), 0.7, 2.0, 0.4)
    add(at("S53", 0.4), impact(2.0, 0.6), 0.6, 2.5, 0.5)
    add(at("S53"), fade(water_roar(dur("S53"), 1.0) * np.linspace(0.3, 1.0, int(dur("S53") * SR)), 0.1, 0.4), 0.7, 2.5, 0.5)
    add(at("S54"), fade(breath(dur("S54"), 2.6, 0.8) + drips(dur("S54"), 0.4), 0.3, 0.6), 0.6, 2.5, 0.5)
    add(at("S55"), fade(birds(dur("S55") + 1, 2.5) + wind(dur("S55") + 1, 0.5), 1.0, 1.5), 0.7)
    add(at("S56", 3.2), drip(1250, 1.0), 0.7, 3.0, 0.6)
    return L


def render(total, shots):
    bus = Bus(total)
    for t, x, g, rv, wet in cues(shots):
        if rv: x = reverb(x, rv, wet, damp=3500)
        bus.add(t, x, g)
    return bus.out(total)
