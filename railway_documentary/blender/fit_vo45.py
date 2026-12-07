"""Tighten the user's take for the 45 s cut.

Lines are cut at the pauses (ffmpeg silencedetect, -35 dB / 0.18 s), the pauses inside a line are
shortened, each line is sped up a little with atempo, and the lines are laid end to end.
Writes OUT.wav and OUT.json (each line's start/end on the new timeline).
Usage: python3 fit_vo45.py IN.mp3 OUT.wav
"""
import json
import re
import subprocess
import sys
import wave
import numpy as np

SR = 48000
TEMPO = 1.03
KEEP = 0.16          # an internal pause is shortened to this (s)
GAP = 0.16           # silence between lines (s)
LEAD = 0.12          # silence before the first line
EXTRA = {11: 0.9}    # extra silence before line index 11 (the kinnar walks in clapping)
# speech range of each script line in the take (s)
LINES = [(0.00, 3.33), (3.76, 6.00), (6.59, 10.33), (10.61, 13.13), (13.48, 16.78), (17.01, 20.58),
         (20.87, 25.47), (25.79, 30.10), (30.49, 35.58), (35.99, 39.64), (40.01, 42.78), (43.12, 44.73),
         (45.12, 47.07)]

MAP = []      # [source time, new time] at the start of each kept piece


def silences(src):
    log = subprocess.run(["ffmpeg", "-nostats", "-i", src, "-af", "silencedetect=n=-35dB:d=0.18", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(v) for v in re.findall(r"silence_start: ([\d.]+)", log)]
    en = [float(v) for v in re.findall(r"silence_end: ([\d.]+)", log)]
    return list(zip(st, en))


def tempo(x):
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", "atempo=%.3f" % TEMPO, "-f", "f32le", "-"], input=x.tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32)


def main(src, dst):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    sil = silences(src)
    MAP.clear()
    out, marks, t = [np.zeros(int(LEAD * SR), np.float32)], [], LEAD
    for k, (a, b) in enumerate(LINES):
        if k:
            g = GAP + EXTRA.get(k, 0)
            out.append(np.zeros(int(g * SR), np.float32))
            t += g
        parts, cur, acc = [], a, 0.0
        for s0, s1 in sil:
            if a < s0 and s1 < b:          # pause inside this line
                parts.append(x[int(cur * SR):int((s0 + KEEP / 2) * SR)])
                MAP.append([round(cur, 3), round(t + acc / TEMPO, 3)])
                acc += len(parts[-1]) / SR
                cur = s1 - KEEP / 2
        parts.append(x[int(cur * SR):int((b + 0.06) * SR)])
        MAP.append([round(cur, 3), round(t + acc / TEMPO, 3)])
        seg = tempo(np.concatenate(parts))
        f = int(0.01 * SR)
        seg = seg.copy()
        seg[:f] *= np.linspace(0, 1, f)
        seg[-f:] *= np.linspace(1, 0, f)
        out.append(seg)
        marks.append([round(t, 3), round(t + len(seg) / SR, 3)])
        t += len(seg) / SR
    y = np.concatenate(out)
    with wave.open(dst, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    json.dump({"lines": marks, "map": MAP, "tempo": TEMPO}, open(dst.rsplit(".", 1)[0] + ".json", "w"))
    print("VO length %.2f s" % t)
    for m in marks:
        print(m)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
