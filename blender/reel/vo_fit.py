"""
Fit a recorded or generated voiceover take (one continuous file) to the reel by re-timing the picture.

The take is cut into its lines (LINE_BOUNDS, seconds in the take), long pauses inside a line are shortened, and each
line is sped up a little only where needed (at most MAX_TEMPO). Each line belongs to one stretch of the reel (SLOTS,
seconds in the original 3D timeline). Where a line needs more time than its stretch has, that stretch of the picture is
slowed down to fit; nothing is ever sped up. The result is

  * build/narration_take.wav : the voice, laid out on the new timeline (48 kHz stereo), and
  * build/warp.json           : the time map, {"anchors": [[original_s, new_s], ...], "out_frames": n},

which post.py (--warp) and sound.py (--warp) use to re-time the picture, graphics and sound effects together.

    python vo_fit.py --take assets/voice/elevenlabs_anant.mp3 --out build/narration_take.wav --warp build/warp.json
"""
import argparse, json, os, subprocess, sys, tempfile, wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cuts import FPS, OUT_END

SR = 48000
MAX_TEMPO = 1.12          # never speed a line up more than this
MAX_PAUSE = 0.2           # pauses inside a line are shortened to this (s)
GAP = 0.18                # silence after each line before the next one starts (s)
TAIL = 0.6                # time after the last line before the reel ends (s)
LIMIT = 54.8              # the finished reel must stay under 55 s

# Where each line of the metro script plays in the original timeline (s): the hook, then one line per shot group.
SLOTS = [0.0, 1.9, 3.0, 8.0, 10.5, 13.3, 17.0, 20.4, 23.4, 29.0, 33.2, 37.6, 42.0, 44.7, 46.4]
SLOT_END = OUT_END / FPS
LEAD = 0.1                # the hook line starts this far into the reel

# The 15 lines in the ElevenLabs take ("Anant", 2026-11-30), from its pauses (start, end in seconds).
LINE_BOUNDS = [(0.00, 3.49), (4.08, 5.56), (6.06, 10.13), (10.61, 13.26), (13.62, 16.98), (17.39, 20.07),
               (20.57, 23.76), (24.24, 26.73), (27.20, 31.99), (32.41, 35.46), (35.88, 40.67), (41.09, 45.91),
               (46.32, 50.37), (50.66, 52.74), (53.11, 55.95)]


def load(path):
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, "a.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", str(SR), wav], check=True)
        with wave.open(wav) as w:
            return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def tighten(a, thr_db=-38.0):
    """Shorten pauses inside a line to MAX_PAUSE, with short fades at each cut."""
    hop = SR // 100
    n = len(a) // hop
    rms = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1))
    quiet = 20 * np.log10(rms + 1e-9) < thr_db
    keep = np.ones(len(a), bool)
    i = 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if 0 < i and j < n and (j - i) / 100 > MAX_PAUSE:      # inner pause (not leading/trailing)
                cut0 = (i + int(MAX_PAUSE * 50)) * hop; cut1 = (j - int(MAX_PAUSE * 50)) * hop
                keep[cut0:cut1] = False
            i = j
        else:
            i += 1
    b = a[keep]
    # trim leading/trailing silence
    idx = np.where(np.abs(b) > 10 ** (thr_db / 20))[0]
    pad = int(0.03 * SR)
    return b[max(0, idx[0] - pad): idx[-1] + pad] if len(idx) else b


def tempo(a, t):
    if abs(t - 1) < 1e-3:
        return a
    with tempfile.TemporaryDirectory() as d:
        src, dst = os.path.join(d, "a.wav"), os.path.join(d, "b.wav")
        with wave.open(src, "w") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", f"atempo={t:.4f}", dst], check=True)
        with wave.open(dst) as w:
            return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def plan(lines, max_tempo):
    """Per slot: tempo for its line and the new slot length."""
    src = SLOTS + [SLOT_END]
    out = []
    for i, a in enumerate(lines):
        slen = src[i + 1] - src[i]
        lead = LEAD if i == 0 else 0.0
        room = slen - lead - (TAIL if i == len(lines) - 1 else GAP)
        d = len(a) / SR
        t = min(max_tempo, max(1.0, d / room))
        need = lead + d / t + (TAIL if i == len(lines) - 1 else GAP)
        out.append((t, max(slen, need)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--take", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--warp", required=True)
    args = ap.parse_args()
    take = load(args.take)
    lines = [tighten(take[int(a * SR):int(b * SR)]) for a, b in LINE_BOUNDS]
    mt = MAX_TEMPO
    while True:
        p = plan(lines, mt)
        total = sum(L for _, L in p)
        if total <= LIMIT or mt >= 1.3:
            break
        mt += 0.02
    src = SLOTS + [SLOT_END]
    anchors, t_out = [[0.0, 0.0]], 0.0
    voice = np.zeros((int((total + 0.5) * SR), 2), np.float32)
    for i, (a, (tp, L)) in enumerate(zip(lines, p)):
        b = tempo(a, tp)
        st = t_out + (LEAD if i == 0 else 0.0)
        i0 = int(st * SR)
        voice[i0:i0 + len(b)] += b[:, None]
        print(f"line {i + 1:2d}: {st:6.2f}-{st + len(b) / SR:6.2f}s  x{tp:.2f}   picture {src[i]:6.2f}-{src[i + 1]:6.2f}s "
              f"-> {t_out:6.2f}-{t_out + L:6.2f}s (x{L / (src[i + 1] - src[i]):.2f} slower)")
        t_out += L
        anchors.append([src[i + 1], t_out])
    voice = voice[:int(t_out * SR)]
    # match the level the mix expects (-16 dBFS RMS over speech)
    sp = voice[np.abs(voice).max(1) > 0.01]
    voice = np.clip(voice * 10 ** (-16 / 20) / max(1e-6, float(np.sqrt((sp ** 2).mean()))), -0.98, 0.98)
    with wave.open(args.out, "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((voice * 32767).astype(np.int16).tobytes())
    json.dump({"fps": FPS, "anchors": anchors, "out_frames": int(round(t_out * FPS))}, open(args.warp, "w"), indent=1)
    print(f"reel: {t_out:.2f}s ({int(round(t_out * FPS))} frames), max voice tempo x{mt:.2f} -> {args.out}, {args.warp}")


if __name__ == "__main__":
    main()
