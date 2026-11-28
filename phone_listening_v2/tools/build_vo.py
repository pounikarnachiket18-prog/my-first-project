"""Hinglish narration (Kokoro-82M offline TTS) + the master timeline (v2).

Usage: avenv/bin/python tools/build_vo.py <kokoro_model_dir> [--speed=1.08]
Writes: assets/audio/narration.wav   (48 kHz mono)
        assets/timeline.json         (shots, lines, phrases and per-word highlight times)
Every phrase is synthesised separately, so subtitle chunk timing is exact.
"""
import json
import os
import sys

import numpy as np
import soundfile as sf
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import script as S  # noqa: E402

SR = 48000
VOICE = "hm_omega"


def trim(x, sr, thr=-42.0):
    hop = int(0.005 * sr)
    n = len(x) // hop
    rms = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, 1) + 1e-12)
    on = np.where(20 * np.log10(rms) > thr)[0]
    if not len(on):
        return x
    a = max(0, on[0] * hop - int(0.015 * sr))
    b = min(len(x), (on[-1] + 1) * hop + int(0.04 * sr))
    y = x[a:b].copy()
    f = int(0.006 * sr)
    y[:f] *= np.linspace(0, 1, f)
    y[-f:] *= np.linspace(1, 0, f)
    return y


def main():
    from kokoro_onnx import Kokoro
    mdir = sys.argv[1]
    speed = float(next((a.split("=")[1] for a in sys.argv if a.startswith("--speed=")), 1.08))
    k = Kokoro(os.path.join(mdir, "kokoro-v1.0.onnx"), os.path.join(mdir, "voices-v1.0.bin"))

    t = S.LEAD_IN
    chunks, lines = [], []
    for li, row in enumerate(S.LINES):
        shot, show, say, hold = row[:4]
        lang = row[4] if len(row) > 4 else "hi"
        phrases = [p.strip() for p in show.split("|")]
        says = [p.strip() for p in say.split("|")]
        assert len(phrases) == len(says), shot
        lstart = t
        pl = []
        for pi, ph in enumerate(phrases):
            spoken = says[pi].replace("…", ",")
            audio, sr = k.create(spoken, voice=VOICE, speed=speed * (0.95 if lang != "hi" else 1.0), lang=lang)
            audio = np.asarray(audio, np.float64)
            if sr != SR:
                audio = signal.resample_poly(audio, SR, sr)
            audio = trim(audio, SR)
            d = len(audio) / SR
            words = ph.split()
            w = np.array([max(1, len(x.strip("।,?!…:—."))) for x in words], float)
            edges = t + d * np.concatenate([[0], np.cumsum(w) / w.sum()])
            pl.append({"text": ph, "start": round(t, 3), "end": round(t + d, 3),
                       "words": [{"w": x, "start": round(edges[i], 3), "end": round(edges[i + 1], 3)}
                                 for i, x in enumerate(words)]})
            chunks.append((t, audio))
            t += d + S.PHRASE_GAP
            if ph[-1] in ",।?!…:" and pi < len(phrases) - 1:
                t += S.COMMA_GAP
            print(f"L{li:02d}.{pi} {d:5.2f}s  {ph}")
        lend = pl[-1]["end"]
        lines.append({"shot": shot, "text": show.replace(" | ", " "),
                      "start": round(lstart, 3), "end": round(lend, 3), "phrases": pl})
        t = lend + S.LINE_GAP + hold

    total = t + 0.2
    out = np.zeros(int(total * SR) + SR)
    for st, a in chunks:
        i = int(st * SR)
        out[i:i + len(a)] += a
    out = out[:int(total * SR)]
    out *= 0.89 / max(1e-6, np.abs(out).max())
    sf.write(os.path.join(ROOT, "assets", "audio", "narration.wav"), out.astype(np.float32), SR)

    # shots: each cuts in a beat before its line starts
    fps = S.FPS
    shots = []
    for i, ln in enumerate(lines):
        s = 0.0 if i == 0 else ln["start"] - 0.30
        e = (lines[i + 1]["start"] - 0.30) if i + 1 < len(lines) else total
        shots.append({"name": ln["shot"], "start": round(s, 3), "end": round(e, 3),
                      "f0": int(round(s * fps)), "f1": int(round(e * fps)),
                      "frames": int(round(e * fps)) - int(round(s * fps)),
                      "line_start": round(ln["start"] - s, 3), "line_end": round(ln["end"] - s, 3)})
    tl = {"fps": fps, "duration": round(total, 3), "frames": int(round(total * fps)),
          "shots": shots, "lines": lines}
    json.dump(tl, open(os.path.join(ROOT, "assets", "timeline.json"), "w"), ensure_ascii=False, indent=1)
    print(f"TOTAL {total:.2f}s  {tl['frames']} frames")
    for s in shots:
        print(f"  {s['name']:20s} {s['start']:6.2f}-{s['end']:6.2f}  {s['frames']:4d}f")


if __name__ == "__main__":
    main()
