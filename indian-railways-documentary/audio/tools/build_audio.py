"""Build the music bed and the sound-effects stem for the axle-counter documentary.

Outputs (48 kHz stereo WAV):
  remotion/public/audio/music.wav  – original synthesized documentary score (54 s)
  remotion/public/audio/sfx.wav    – the user's train recordings placed per scene + designed SFX

The edit timing mirrors remotion/src/compositions/AxleCounter.tsx (EDL).
Run: python3 audio/tools/build_audio.py
"""
import json
import os
import subprocess
import wave

import numpy as np

SR = 48000
DUR = 54.0
N = int(SR * DUR)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
USER = os.path.join(ROOT, "audio", "sound-effects", "user")
OUT = os.path.join(ROOT, "remotion", "public", "audio")
FPS = 30
rng = np.random.default_rng(7)

# cut to the ElevenLabs take (see AxleCounter.tsx EDL)
EDL = {"sh01": 0, "sh02": 285, "title": 345, "sh03": 420, "axle": 540, "sh04": 600, "sh05": 750, "hudA": 995,
       "sh06g": 1090, "hudB": 1128, "sh06r": 1260, "sh07": 1316, "sh08": 1425, "end": 1520}
CUTS = [285, 345, 420, 540, 600, 750, 995, 1090, 1128, 1260, 1316, 1425, 1520]


def t_of(frame):
    return frame / FPS


def load(name, start=0.0, dur=None, filters=None):
    """Decode a user recording to a stereo float array via ffmpeg."""
    args = ["ffmpeg", "-v", "error", "-ss", str(start)]
    if dur:
        args += ["-t", str(dur)]
    args += ["-i", os.path.join(USER, name), "-ac", "2", "-ar", str(SR)]
    if filters:
        args += ["-af", filters]
    args += ["-f", "f32le", "-"]
    raw = subprocess.run(args, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)


def place(buf, clip, at, gain=1.0, fade_in=0.05, fade_out=0.3):
    i0 = int(at * SR)
    if i0 >= len(buf):
        return
    clip = clip.copy()
    n = len(clip)
    fi, fo = int(fade_in * SR), int(fade_out * SR)
    if fi:
        clip[:fi] *= np.linspace(0, 1, fi)[:, None]
    if fo:
        clip[-fo:] *= np.linspace(1, 0, fo)[:, None]
    n = min(n, len(buf) - i0)
    buf[i0:i0 + n] += clip[:n] * gain


def env(n, a, d):
    e = np.ones(n)
    ia, idd = int(a * SR), int(d * SR)
    e[:ia] = np.linspace(0, 1, ia)
    e[ia:] = np.exp(-np.arange(n - ia) / max(1, idd))
    return e


def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = np.zeros(x.shape[1:]) if x.ndim > 1 else 0.0
    # vectorised one-pole via lfilter-like recursion in chunks
    from scipy.signal import lfilter  # noqa
    return lfilter([1 - a], [1, -a], x, axis=0)


def highpass(x, fc):
    return x - lowpass(x, fc)


def tone(freq, dur, kind="sine", amp=1.0):
    t = np.arange(int(dur * SR)) / SR
    if kind == "sine":
        return amp * np.sin(2 * np.pi * freq * t)
    # soft saw (band-limited-ish, few partials)
    s = sum(np.sin(2 * np.pi * freq * k * t) / k for k in range(1, 9))
    return amp * s * 0.5


def stereo(x, pan=0.0):
    l = np.cos((pan + 1) * np.pi / 4)
    r = np.sin((pan + 1) * np.pi / 4)
    return np.stack([x * l, x * r], axis=1)


def note(m):
    return 440.0 * 2 ** ((m - 69) / 12)


# ======================================================================= music
def music():
    out = np.zeros((N, 2))
    # chord plan (start s, MIDI notes)
    chords = [(0, [38, 50, 53, 57]), (8, [34, 46, 50, 53]), (14, [41, 48, 53, 57]),
              (21, [38, 50, 53, 57, 62]), (25.5, [34, 46, 50, 53, 58]), (30, [41, 48, 53, 57, 60]),
              (34.5, [36, 48, 52, 55, 60]), (38, [38, 50, 53, 57, 62]), (42, [34, 46, 53, 58, 62]),
              (45, [41, 53, 57, 60, 65]), (48, [36, 48, 55, 60, 64]), (51, [41, 53, 57, 60, 65, 69])]
    for i, (st, notes) in enumerate(chords):
        en = chords[i + 1][0] if i + 1 < len(chords) else DUR
        d = en - st + 1.5
        for k, m in enumerate(notes):
            for det in (-0.06, 0.06):
                x = tone(note(m) * (1 + det / 100), d, "saw", 0.05 if m > 45 else 0.08)
                e = np.minimum(1, np.arange(len(x)) / (1.2 * SR)) * np.minimum(1, (len(x) - np.arange(len(x))) / (1.5 * SR))
                place(out, stereo(x * e, det * 6 + (k - 2) * 0.12), st, 1.0, 0, 0)
    out = lowpass(out, 1400)
    # curiosity motif: soft plucks (first act and finale)
    motif = [74, 77, 81, 79, 77, 74]
    for bar, st in enumerate(np.arange(1.0, 20.0, 4.0)):
        for j, m in enumerate(motif[:4] if bar % 2 else motif[2:]):
            x = tone(note(m), 2.2, "sine", 0.16) * env(int(2.2 * SR), 0.005, 0.5)
            place(out, stereo(x, -0.3 + 0.2 * j), st + j * 0.5, 1.0, 0, 0.2)
    # technical section pulse (21-42 s): muted low heartbeat at 96 bpm
    beat = 60 / 96
    t = 21.0
    while t < 41.5:
        x = tone(55, 0.35, "sine", 0.45) * env(int(0.35 * SR), 0.004, 0.09)
        place(out, stereo(x), t, 1.0, 0, 0.05)
        t += beat
    # ticking arpeggio (sparse, quiet) 21-30 s
    t, k = 21.0, 0
    arp = [86, 89, 93, 89]
    while t < 29.8:
        x = tone(note(arp[k % 4]), 0.25, "sine", 0.05) * env(int(0.25 * SR), 0.002, 0.06)
        place(out, stereo(x, 0.4 if k % 2 else -0.4), t, 1.0, 0, 0.05)
        t += beat / 2
        k += 1
    # finale swell + rising sparkle
    for j, m in enumerate([77, 81, 84, 89, 93]):
        x = tone(note(m), 3.0, "sine", 0.1) * env(int(3.0 * SR), 0.01, 1.0)
        place(out, stereo(x, -0.4 + 0.2 * j), 50.7 + j * 0.25, 1.0, 0, 0.5)
    # master envelope
    m = np.ones(N)
    m[: int(2 * SR)] = np.linspace(0.2, 1, int(2 * SR))
    m[-int(3 * SR):] = np.linspace(1, 0, int(3 * SR))
    out *= m[:, None]
    return out


# ======================================================================= sfx
def wind(n, level=0.05, fc=500):
    w = rng.standard_normal((n, 2))
    w = lowpass(w, fc)
    lfo = 0.7 + 0.3 * np.sin(np.arange(n) / SR * 2 * np.pi * 0.13)
    return w * level * lfo[:, None]


def ping(freq=1320, dur=1.4, amp=0.22):
    x = (tone(freq, dur, "sine", 1) + 0.4 * tone(freq * 2.01, dur, "sine", 1)) * env(int(dur * SR), 0.003, 0.35)
    sub = tone(110, 0.3, "sine", 0.6) * env(int(0.3 * SR), 0.003, 0.08)
    x[: len(sub)] += sub
    return stereo(x * amp)


def tick(freq=2600, amp=0.05, pan=0.0):
    x = tone(freq, 0.05, "sine", 1) * env(int(0.05 * SR), 0.001, 0.012)
    return stereo(x * amp, pan)


def whoosh(dur=0.9, amp=0.18, rise=True):
    n = int(dur * SR)
    x = rng.standard_normal(n)
    fc = np.linspace(300, 4000, n) if rise else np.linspace(4000, 300, n)
    y = np.zeros(n)
    acc = 0.0
    for i in range(0, n, 256):
        a = np.exp(-2 * np.pi * fc[i] / SR)
        seg = x[i:i + 256]
        from scipy.signal import lfilter
        out, _ = lfilter([1 - a], [1, -a], seg, zi=[acc * a])
        y[i:i + 256] = out
        acc = out[-1]
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return stereo(y * e * amp * 3)


def relay_click(amp=0.3):
    n = int(0.06 * SR)
    x = rng.standard_normal(n) * env(n, 0.0005, 0.006)
    x = highpass(x[:, None], 800)[:, 0]
    return stereo(x * amp)


def crickets(n, amp=0.015):
    t = np.arange(n) / SR
    carrier = np.sin(2 * np.pi * 4300 * t)
    gate = (np.sin(2 * np.pi * 28 * t) > 0.6) * (np.sin(2 * np.pi * 0.9 * t) > -0.2)
    return stereo(carrier * gate * amp, 0.3)


def sfx():
    out = np.zeros((N, 2))
    # exterior wind bed (outside shots)
    for a, b in ((0, 11.5), (14, 18), (20, 33.2), (36.3, 37.6), (42, 43.9), (47.5, 51)):
        n = int((b - a) * SR)
        place(out, wind(n, 0.05), a, 1.0, 0.3, 0.3)
    # 01-02: Vande Bharat passing the cabinet  -> user's pass-by recording (telegram clip)
    passby = load("train_telegram.mp3", 0.0, 10.8)
    place(out, passby, 0.9, 0.95, 0.4, 1.0)
    # 03: macro detector, wheels rolling over -> user's SoundJay running clip, close & full
    run = load("train_soundjay.mp3", 1.0, 4.1)
    place(out, run, t_of(EDL["sh03"]) - 0.15, 0.85, 0.15, 0.25)
    # 04: tracking then slow motion: normal speed, then the same recording slowed & darkened
    run2 = load("train_soundjay.mp3", 6.0, 2.2)
    place(out, run2, t_of(EDL["sh04"]), 0.8, 0.05, 0.6)
    slow = load("train_soundjay.mp3", 8.0, 1.6, "asetrate=48000*0.38,aresample=48000,lowpass=f=900")
    place(out, slow, t_of(EDL["sh04"] + 55), 0.9, 0.6, 0.8)
    place(out, ping(), t_of(EDL["sh04"] + 99), 1.0, 0, 0.2)
    # 05: wide section run: distant, airy version of the user's recording + count ticks
    dist = load("train_soundjay.mp3", 0.0, 9.2, "highpass=f=180,lowpass=f=5000")
    place(out, dist, t_of(EDL["sh05"]), 0.55, 0.5, 0.8)
    counts = json.load(open(os.path.join(ROOT, "remotion", "public", "data", "sh05.json")))["counts"]
    for f in range(1, len(counts)):
        if counts[f]["in"] != counts[f - 1]["in"]:
            place(out, tick(2600, 0.05, -0.5), t_of(EDL["sh05"] + f), 1.0, 0, 0.01)
        if counts[f]["out"] != counts[f - 1]["out"]:
            place(out, tick(3100, 0.05, 0.5), t_of(EDL["sh05"] + f), 1.0, 0, 0.01)
    # 06: evaluator count-up ticks + result tones; signal relay clicks + dusk ambience
    place(out, whoosh(0.8, 0.12), t_of(EDL["hudA"]) - 0.4, 1.0, 0, 0.1)
    for base in ("hudA", "hudB"):
        for k in range(0, 44, 3):
            place(out, tick(2200 + k * 12, 0.035), t_of(EDL[base] + 8 + k), 1.0, 0, 0.01)
    for j, m in enumerate((76, 83)):         # CLEAR: two rising notes
        x = tone(note(m), 0.9, "sine", 0.2) * env(int(0.9 * SR), 0.004, 0.25)
        place(out, stereo(x), t_of(EDL["hudA"] + 55) + j * 0.12, 1.0, 0, 0.1)
    x = (tone(196, 1.0, "saw", 0.12) * env(int(1.0 * SR), 0.004, 0.35))  # OCCUPIED: low buzz
    place(out, stereo(lowpass(x[:, None], 1200)[:, 0]), t_of(EDL["hudB"] + 55), 1.0, 0, 0.1)
    for sig in ("sh06g", "sh06r"):
        place(out, relay_click(), t_of(EDL[sig]) + 0.1, 1.0, 0, 0.02)
        place(out, crickets(int(2 * SR)), t_of(EDL[sig]), 1.0, 0.2, 0.3)
    # 07: inside the coach -> user's interior express recording
    inside = load("inside_express_train.mp3", 20.0, 5.6)
    place(out, inside, t_of(EDL["sh07"]) - 0.1, 0.8, 0.25, 0.6)
    # 08: aerial: wind + very distant train, fading out with the picture
    far = load("train_soundjay.mp3", 2.0, 4.0, "lowpass=f=700")
    place(out, far, t_of(EDL["sh08"]), 0.35, 0.8, 1.5)
    # motion-graphics layer: whooshes on every cut, title letter pops, typing ticks, follow click
    for c in CUTS:
        place(out, whoosh(0.5, 0.09), t_of(c) - 0.25, 1.0, 0, 0.05)
    for i in range(7):
        place(out, tick(1500 + i * 140, 0.06, -0.4 + i * 0.12), t_of(EDL["title"] + 14 + i * 2), 1.0, 0, 0.01)
    x = tone(note(52), 0.8, "sine", 0.35) * env(int(0.8 * SR), 0.003, 0.25)   # box slam on "counter"
    place(out, stereo(x), t_of(EDL["title"] + 44), 1.0, 0, 0.1)
    place(out, ping(1760, 0.8, 0.12), t_of(EDL["axle"] + 10), 1.0, 0, 0.1)
    place(out, ping(1980, 0.9, 0.12), t_of(EDL["end"] + 4), 1.0, 0, 0.1)
    place(out, relay_click(0.35), t_of(EDL["end"] + 58), 1.0, 0, 0.02)
    place(out, ping(2640, 0.6, 0.1), t_of(EDL["end"] + 60), 1.0, 0, 0.1)
    out[-int(1.5 * SR):] *= np.linspace(1, 0, int(1.5 * SR))[:, None]
    return out


def write(path, x, peak=0.89):
    m = np.max(np.abs(x))
    if m > peak:
        x = x * (peak / m)
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    mu = music()
    write(os.path.join(OUT, "music.wav"), mu * 0.5, 0.5)
    write(os.path.join(OUT, "sfx.wav"), sfx())
    print("wrote", OUT)
