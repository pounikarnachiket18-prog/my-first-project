"""Original score, performed by sampled instruments: the cue sheet in music.SECTIONS (same timing and harmony)
is written out as a MIDI score and rendered through fluidsynth with the FluidR3 General MIDI soundfont
(MIT licence, Frank Wen; Debian package fluid-soundfont-gm). No loops or pre-made music.

Layers: pad = slow strings + warm pad, strings = string section + cellos, shimmer = celesta, sub = contrabasses,
pulse = cello ostinato (+ timpani on the rises), arp/sparse = piano.
"""
import os, subprocess, tempfile, random
import numpy as np
import pretty_midi as pm
from dsp import SR, n, reverb
import music

SF2 = os.environ.get("SF2", "/usr/share/sounds/sf2/FluidR3_GM.sf2")
RND = random.Random(7)


def vel(g, base=38, k=170, lo=18, hi=112):
    return int(max(lo, min(hi, base + g * k)))


def score(total):
    mid = pm.PrettyMIDI(initial_tempo=90)
    I = {}
    def inst(key, prog):
        if key not in I:
            I[key] = pm.Instrument(program=prog, name=key); mid.instruments.append(I[key])
        return I[key]
    def note(key, prog, pitch, t0, t1, v):
        if t0 >= total or t1 <= t0: return
        inst(key, prog).notes.append(pm.Note(velocity=int(v), pitch=int(pitch), start=float(t0), end=float(min(t1, total))))

    for t0, t1, bar, chords, layers, ex in music.SECTIONS:
        dur = t1 - t0
        nb = max(1, int(np.ceil(dur / bar - 1e-6)))
        for b in range(nb):
            ct0 = t0 + b * bar
            cend = min(ct0 + bar, t1) + 0.35                  # legato overlap into the next chord
            ch = [n(x) for x in music.CH[chords[b % len(chords)]]]
            prog = b / max(1, nb - 1)
            rise = (0.7 + 0.6 * prog) if ex.get("rise") else 1.0
            dark = ex.get("bright", 1800) < 800                 # the old 'bright' filter -> fewer, lower voices
            if "pad" in layers:
                g = layers["pad"] * rise
                for p in (ch if not dark else ch[:2]):
                    note("pad_str", 49, p, ct0, cend, vel(g, 30, 150))
                for p in ch[1:3]:
                    note("pad_syn", 89, p, ct0, cend, vel(g, 20, 110))
            if "strings" in layers:
                g = layers["strings"] * rise
                for p in ch[1:]:
                    note("str", 48, p + 12 if p < n("A3") else p, ct0, cend, vel(g, 34, 160))
                note("cello", 42, ch[0] if ch[0] >= n("C2") else ch[0] + 12, ct0, cend, vel(g, 30, 150))
            if "shimmer" in layers:
                g = layers["shimmer"]
                tops = [p + 12 for p in ch[-2:]] + [ch[-1] + 24]
                for k, p in enumerate(tops):
                    note("celesta", 8, p, ct0 + 0.4 + k * min(1.2, bar / 4), cend + 1.5, vel(g, 40, 300, hi=80))
            if "sub" in layers:
                r = ch[0]
                while r > n("E2"): r -= 12
                while r < n("E1"): r += 12
                note("bass", 43, r, ct0, cend, vel(layers["sub"], 36, 140))
            if "pulse" in layers:
                g = layers["pulse"] * rise
                r = ch[0]
                while r > n("D3"): r -= 12
                while r < n("C2"): r += 12
                step = 60.0 / ex.get("bpm", 90) / 2              # eighth notes
                k = 0; tt = ct0
                while tt < min(ct0 + bar, t1) - 0.02:
                    acc = 1.0 if k % 4 == 0 else (0.8 if k % 2 == 0 else 0.62)
                    note("ostinato", 42, r + (12 if k % 8 == 6 else 0), tt, tt + step * 0.7, vel(g * acc, 36, 150))
                    k += 1; tt += step
                if ex.get("rise") or ex.get("bpm", 90) >= 100:
                    note("timp", 47, r if r >= n("D2") else r + 12, ct0, ct0 + 1.5, vel(g * (0.6 + 0.6 * prog), 30, 140, hi=100))
            if "arp" in layers:
                rate = ex.get("arp_rate", 8)
                upper = [p + 12 for p in ch[1:]] + [ch[1] + 24]
                pat = [0, 1, 2, 1, 3, 2, 1, 2] if len(upper) >= 4 else [0, 1, 2, 1]
                step = bar / rate
                for k in range(rate):
                    tt = ct0 + k * step
                    if tt >= t1: break
                    v = (0.9 if k == 0 else 0.62) * RND.uniform(0.85, 1.0)
                    note("piano", 0, upper[pat[k % len(pat)] % len(upper)], tt, tt + step * 2.2, vel(layers["arp"] * v, 26, 150, hi=96))
            if "sparse" in layers:
                for k in range(int(dur / 2.3)):
                    tt = ct0 + 0.8 + k * 2.3 + RND.uniform(-0.4, 0.4)
                    if tt >= min(t1, ct0 + bar): break
                    p = n(RND.choice(["D5", "A4", "F5", "E5", "Eb5"]))
                    note("piano", 0, p, tt, tt + 3.5, vel(layers["sparse"] * RND.uniform(0.6, 0.9), 22, 140, hi=80))
        if ex.get("one_note"):
            note("piano", 0, n(ex["one_note"]), t0 + 0.15, t0 + 7.0, 72)
    # sustain-pedal feel for the piano: let every note ring to the next one
    if "piano" in I:
        ns = sorted(I["piano"].notes, key=lambda x: x.start)
        for a, b in zip(ns, ns[1:]):
            a.end = max(a.end, min(b.start + 1.2, a.start + 4.0))
    return mid


def render(total, out_wav=None):
    mid = score(total)
    with tempfile.TemporaryDirectory() as td:
        mp = os.path.join(td, "score.mid"); wp = os.path.join(td, "score.wav")
        mid.write(mp)
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.45", "-r", str(SR), "-o", "synth.reverb.active=1",
                        "-o", "synth.reverb.room-size=0.75", "-o", "synth.reverb.level=0.55", "-o", "synth.chorus.active=0",
                        "-F", wp, SF2, mp], check=True)
        import soundfile as sf
        x, sr = sf.read(wp, dtype="float32", always_2d=True)
    assert sr == SR, sr
    x = x.T[:, : int(total * SR)]
    if x.shape[1] < int(total * SR): x = np.pad(x, ((0, 0), (0, int(total * SR) - x.shape[1])))
    x = reverb(x, seconds=2.8, wet=0.22, damp=6000)[:, : x.shape[1]]     # a little extra hall
    x[:, :SR] *= np.linspace(0, 1, SR)
    x[:, -int(SR * 2.5):] *= np.linspace(1, 0, int(SR * 2.5))
    return x
