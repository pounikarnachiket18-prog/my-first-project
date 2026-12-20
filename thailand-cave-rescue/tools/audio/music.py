"""Original score for the documentary, synthesised from scratch (no samples, no loops).

Key: D minor / F major. Sections follow the story beats of production/shots.json.
"""
import numpy as np
from dsp import SR, RNG, Bus, additive, env_adsr, lp, hp, midi, n, pan, reverb, noise

CH = {
    "Dm": ["D3", "A3", "D4", "F4"], "Dm9": ["D3", "A3", "E4", "F4", "C5"], "Dadd9": ["D3", "A3", "E4", "F4"],
    "F": ["F2", "C3", "A3", "C4", "F4"], "Fmaj7": ["F2", "C3", "A3", "E4"], "C": ["C3", "G3", "C4", "E4"],
    "C/E": ["E2", "C3", "G3", "E4"], "Bb": ["Bb2", "F3", "D4", "F4"], "Bbmaj7": ["Bb2", "F3", "A3", "D4"],
    "Bb#11": ["Bb2", "F3", "A3", "E4"], "Gm": ["G2", "D3", "Bb3", "D4"], "Gm/D": ["D3", "G3", "Bb3", "D4"],
    "A": ["A2", "E3", "C#4", "E4"], "Asus": ["A2", "E3", "D4", "E4"], "A7b9": ["A2", "G3", "C#4", "Bb4"],
    "Dpedal": ["D2", "A2"], "Bbpedal": ["Bb1", "F2"], "Ebcl": ["D3", "Eb3", "A3"],
}
SAW = [(k, 1.0 / k, None) for k in range(1, 11)]


def pad(notes, dur, bright=1800, att=1.6, rel=1.8, gain=1.0):
    out = np.zeros(int(dur * SR), np.float32)
    for nm in notes:
        f = midi(n(nm))
        for dc in (-7, 0, 7):
            out += additive(f, dur, SAW, detune_cents=dc)
    out = lp(out, bright, 2) / (3 * len(notes))
    return (out * env_adsr(len(out), min(att, dur / 2), 0.1, 1.0, min(rel, dur / 2)) * gain).astype(np.float32)


def strings(notes, dur, bright=2600, gain=1.0):
    out = np.zeros(int(dur * SR), np.float32)
    for nm in notes:
        f = midi(n(nm))
        for dc in (-9, -3, 4, 10):
            out += additive(f, dur, SAW[:8], detune_cents=dc, vib=(5.2 + RNG.uniform(-0.3, 0.3), f * 0.004))
    out = hp(lp(out, bright, 2), 90) / (4 * len(notes))
    return (out * env_adsr(len(out), min(2.4, dur / 2), 0.2, 1.0, min(2.0, dur / 2)) * gain).astype(np.float32)


def piano(nm, dur=4.0, vel=1.0):
    f = midi(n(nm)) if isinstance(nm, str) else midi(nm)
    parts = [(k * (1 + 0.0004 * k * k), (0.9 / k ** 1.3), 0.9 + 0.9 * k) for k in range(1, 9)]
    x = additive(f, dur, parts, phase_rand=False)
    x += lp(noise(dur), 2500, 1) * np.exp(-np.arange(len(x)) / (SR * 0.004)) * 0.15
    x *= env_adsr(len(x), 0.004, 0.05, 1.0, 0.4)
    return (x * vel * (0.55 if f > 600 else 0.75)).astype(np.float32)


def pulse(nm, dur, bpm, sub=2, gain=1.0, decay=7.0):
    beat = 60.0 / bpm / sub
    f = midi(n(nm))
    N = int(dur * SR)
    out = np.zeros(N, np.float32)
    one = additive(f, beat * 1.2, [(1, 1, decay), (2, 0.35, decay * 1.6), (3, 0.12, decay * 2)], phase_rand=False)
    one *= env_adsr(len(one), 0.006, 0.0, 1.0, 0.03)
    k = 0
    while k * beat < dur:
        i = int(k * beat * SR); j = min(N, i + len(one))
        acc = 1.0 if k % (sub * 2) == 0 else 0.72
        out[i:j] += one[: j - i] * acc
        k += 1
    return lp(out, 900, 2).astype(np.float32) * gain


def shimmer(notes, dur, gain=1.0):
    out = np.zeros(int(dur * SR), np.float32)
    t = np.arange(len(out)) / SR
    for i, nm in enumerate(notes):
        f = midi(n(nm) + 24)
        out += np.sin(2 * np.pi * f * t + RNG.uniform(0, 6)) * (0.6 + 0.4 * np.sin(2 * np.pi * (0.13 + 0.07 * i) * t))
    out /= len(notes)
    return (out * env_adsr(len(out), min(3, dur / 2), 0, 1, min(3, dur / 2)) * gain).astype(np.float32)


def sub(nm, dur, gain=1.0):
    f = midi(n(nm))
    x = additive(f, dur, [(1, 1, None), (2, 0.25, None)], phase_rand=False)
    return (x * env_adsr(len(x), min(2, dur / 2), 0, 1, min(2, dur / 2)) * gain).astype(np.float32)


# Sections: (t0, t1, bar seconds, chord list cycled one per bar, layers {name: gain}, extras)
SECTIONS = [
    (0.0, 18.4, 18.4, ["Dpedal"], {"sub": 0.35, "pad": 0.25}, {"bright": 500}),
    (12.6, 18.6, 6.0, ["Dadd9"], {"shimmer": 0.10, "strings": 0.22}, {}),
    (18.4, 26.3, 3.9, ["Dm9", "Bbmaj7"], {"pad": 0.22, "arp": 0.30}, {"arp_rate": 4}),
    (26.1, 52.9, 3.35, ["Fmaj7", "C", "Dm", "Bbmaj7"], {"pad": 0.26, "arp": 0.38}, {"arp_rate": 8}),
    (52.8, 59.4, 3.3, ["Bb", "Asus"], {"pad": 0.30, "shimmer": 0.05}, {"bright": 1100}),
    (59.3, 76.7, 2.5, ["Dm", "Bb", "Gm", "A"], {"pad": 0.24, "pulse": 0.38, "strings": 0.18}, {"bpm": 96, "rise": True}),
    (76.6, 87.8, 11.2, ["Dpedal"], {"pad": 0.16, "shimmer": 0.04}, {"bright": 420}),
    (87.7, 113.7, 2.6, ["Dm", "Bb", "F", "C"], {"pad": 0.24, "pulse": 0.30, "strings": 0.16}, {"bpm": 92}),
    (113.6, 129.2, 15.6, ["Ebcl"], {"pad": 0.16, "sparse": 0.30}, {"bright": 700}),
    (129.1, 142.0, 6.4, ["Dm9", "Bbmaj7"], {"pad": 0.22, "shimmer": 0.05}, {"bright": 1200}),
    (141.8, 155.1, 3.3, ["Dm", "Bb", "Gm", "Asus"], {"pad": 0.22, "pulse": 0.30, "strings": 0.20}, {"bpm": 100, "rise": True}),
    (155.0, 167.0, 12.0, ["Asus"], {"strings": 0.20, "shimmer": 0.06}, {}),
    (166.8, 176.4, 2.4, ["F", "C/E", "Dm", "Bb"], {"strings": 0.40, "pad": 0.22, "arp": 0.22}, {"arp_rate": 8}),
    (176.2, 183.5, 7.3, ["Bb#11"], {"pad": 0.22, "shimmer": 0.05}, {}),
    (183.3, 214.4, 3.1, ["Dm", "Gm/D", "A7b9", "Dm"], {"pad": 0.22, "pulse": 0.30, "sub": 0.30}, {"bpm": 80, "bright": 1000}),
    (214.3, 225.5, 11.2, ["Dm"], {"strings": 0.16}, {"bright": 1200}),
    (229.8, 237.1, 7.3, ["Bbpedal"], {"sub": 0.22, "pad": 0.14}, {"bright": 400}),
    (236.9, 245.4, 2.1, ["Dm", "Bb", "F", "C"], {"arp": 0.36, "pad": 0.14}, {"arp_rate": 4}),
    (245.3, 270.6, 2.65, ["Dm", "Bb", "F", "C"], {"pad": 0.22, "pulse": 0.30, "strings": 0.16, "arp": 0.16}, {"bpm": 90, "rise": True, "arp_rate": 8}),
    (270.5, 278.8, 8.2, ["Dm9"], {"strings": 0.28, "sub": 0.28}, {}),
    (278.6, 297.9, 2.65, ["Dm", "Bb", "F", "C"], {"pad": 0.24, "pulse": 0.34, "strings": 0.24, "arp": 0.16}, {"bpm": 90, "arp_rate": 8}),
    (297.8, 308.4, 2.65, ["F", "C", "Dm", "Bb"], {"pad": 0.24, "pulse": 0.30, "strings": 0.36, "arp": 0.24}, {"bpm": 90, "arp_rate": 8}),
    (308.3, 317.0, 2.15, ["Dm", "Ebcl", "Dm", "A7b9"], {"pad": 0.22, "pulse": 0.40, "sub": 0.36}, {"bpm": 112}),
    (316.9, 322.7, 5.8, ["Fmaj7"], {"strings": 0.32, "pad": 0.18}, {}),
    (322.6, 328.9, 1.6, ["Bb", "F", "C", "F"], {"strings": 0.40, "pad": 0.24, "arp": 0.26}, {"arp_rate": 8}),
    (328.8, 338.0, 9.2, ["Dadd9"], {"pad": 0.16, "shimmer": 0.05}, {"one_note": "D5"}),
]


def render(total):
    dry = Bus(total)
    for t0, t1, bar, chords, layers, ex in SECTIONS:
        dur = t1 - t0
        nb = max(1, int(np.ceil(dur / bar - 1e-6)))
        for b in range(nb):
            ct0 = t0 + b * bar
            cd = min(bar, t1 - ct0) + 0.6  # small overlap for legato
            ch = CH[chords[b % len(chords)]]
            prog = b / max(1, nb - 1)
            g_rise = (0.65 + 0.6 * prog) if ex.get("rise") else 1.0
            br = ex.get("bright", 1800) * (0.8 + 0.6 * prog if ex.get("rise") else 1)
            if "pad" in layers: dry.add(ct0, pan(pad(ch, cd, bright=br), 0), layers["pad"] * g_rise)
            if "strings" in layers: dry.add(ct0, pan(strings(ch, cd), 0.15), layers["strings"] * g_rise)
            if "shimmer" in layers: dry.add(ct0, pan(shimmer(ch[-2:], cd), -0.2), layers["shimmer"])
            if "sub" in layers: dry.add(ct0, sub(ch[0][:-1] + "2", cd), layers["sub"] * 0.6)
            if "pulse" in layers:
                root = ch[0][:-1] + "2"
                dry.add(ct0, pan(pulse(root, min(bar, t1 - ct0), ex.get("bpm", 90)), 0), layers["pulse"] * g_rise)
            if "arp" in layers:
                rate = ex.get("arp_rate", 8)
                upper = [n(x) + 12 for x in ch[1:]] + [n(ch[1]) + 24]
                pat = [0, 1, 2, 1, 3, 2, 1, 2] if len(upper) >= 4 else [0, 1, 2, 1]
                step = bar / rate
                for k in range(rate):
                    if ct0 + k * step >= t1: break
                    note = upper[pat[k % len(pat)] % len(upper)]
                    v = (0.9 if k == 0 else 0.6) * RNG.uniform(0.85, 1.0)
                    dry.add(ct0 + k * step, pan(piano(note, 3.0, v), RNG.uniform(-0.35, 0.35)), layers["arp"])
            if "sparse" in layers:
                for k in range(int(dur / 2.3)):
                    tt = ct0 + 0.8 + k * 2.3 + RNG.uniform(-0.4, 0.4)
                    note = n(RNG.choice(["D5", "A4", "F5", "E5", "Eb5"]))
                    dry.add(tt, pan(piano(note, 4.0, RNG.uniform(0.5, 0.8)), RNG.uniform(-0.5, 0.5)), layers["sparse"])
        if ex.get("one_note"):
            dry.add(t0 + 0.15, pan(piano(ex["one_note"], 7.0, 1.0), 0), 0.5)
    # gentle overall shaping: fade-in, fade-out tail
    x = dry.out(total)
    x[:, : SR] *= np.linspace(0, 1, SR)
    x[:, -int(SR * 2.5):] *= np.linspace(1, 0, int(SR * 2.5))
    wet = reverb(x, seconds=3.2, wet=0.42, damp=5000)[:, : x.shape[1]]
    return wet
