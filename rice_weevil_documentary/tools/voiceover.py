"""Fit an external (ElevenLabs) voiceover recording to the film.

The recording holds the whole script in order (see VOICEOVER_SCRIPT.md):
  L00 hook, L01-L07 the film's narration, L08 the "फॉलो कर, Just KnowIt" outro line.
It is split at its 8 longest pauses, each line is sped up only as much as needed (pitch kept,
ffmpeg atempo, capped so it stays natural) and placed at its scene's anchor, so the narration
lands on what is on screen. The voice itself is not otherwise changed.

Usage: python tools/voiceover.py assets/audio/voiceover_elevenlabs.mp3
Writes: assets/audio/vo_film.wav     (0-50 s, the film part)
        assets/audio/vo_outro.wav    (the outro part)
        assets/audio/vo_subtitles.json  (subtitle chunks on the film timeline)
        assets/audio/vo_outro.json      (outro phrase timing + button tap)
Then: build_audio.py --vo-wav, intro.py --outro-from-vo, assemble.py.
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
AUDIO = os.path.join(ROOT, "assets", "audio")
SR = 48000
FILM = 50.0
CAP = 1.18          # most a line is sped up (keeps the delivery natural)
GAP = 0.22          # pause between lines after fitting

# line chunks (subtitle splits) in the order they are spoken
LINES = [
    [("भाई, इसमें ग्रॉट नहीं भर सकते,", "Bro, you can't fill this with grain yet —"),
     ("पहले ये सुन ले।", "listen to this first.")],
]
import build_audio as ba  # noqa: E402

LINES += [chunks for (_a, _b, chunks) in ba.LINES]
LINES += [[("फॉलो कर, Just KnowIt", "Follow, Just KnowIt.")]]
# where each line should start on the film timeline (None = follow the previous line)
ANCHOR = [0.12, None, 7.4, 13.2, 21.3, 31.3, 40.1, 46.35]
DEADLINE = 49.85


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f",
                          "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def islands(x, thr_db=-38.0, min_sil=0.18):
    hop = int(0.01 * SR)
    n = len(x) // hop
    rms = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, 1) + 1e-12)
    on = 20 * np.log10(rms) > thr_db
    segs, start, quiet = [], None, 0
    for i, v in enumerate(on):
        if v:
            if start is None:
                start = i
            quiet = 0
        elif start is not None:
            quiet += 1
            if quiet * 0.01 >= min_sil:
                segs.append([start * 0.01, (i - quiet + 1) * 0.01])
                start, quiet = None, 0
    if start is not None:
        segs.append([start * 0.01, n * 0.01])
    return segs


def atempo(x, speed):
    if abs(speed - 1) < 1e-3:
        return x
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", f"atempo={speed:.4f}", "-f", "f64le", "-"],
                       input=x.astype(np.float64).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(p, np.float64)


def chunk_times(inner, t0, dur, chunks, speed):
    """Split one line's span into its subtitle chunks: proportional to text length, snapped to
    the nearest pause inside the line when one is close."""
    total = sum(len(h) for h, _ in chunks)
    cands = [t0 + (a + b) / 2 / speed for a, b in inner]
    bounds, acc = [t0], 0
    for h, _ in chunks[:-1]:
        acc += len(h)
        target = t0 + dur * acc / total
        near = min(cands, key=lambda c: abs(c - target)) if cands else None
        bounds.append(near if near is not None and abs(near - target) < 0.7 else target)
    bounds.append(t0 + dur)
    return [(bounds[i], bounds[i + 1]) for i in range(len(chunks))]


def tighten(audio, inner, keep=0.13, longer=0.20):
    """Shorten pauses inside a line (longer than `longer` s) to `keep` s, with short fades."""
    out, last, new_inner, shift = [], 0, [], 0.0
    f = int(0.01 * SR)
    for a, b in inner:
        if b - a > longer:
            cut_a = int((a + keep / 2) * SR)
            cut_b = int((b - keep / 2) * SR)
            seg = audio[last:cut_a].copy()
            seg[-f:] *= np.linspace(1, 0, f)
            out.append(seg)
            last = cut_b
            new_inner.append((a - shift, a - shift + keep))
            shift += (b - a) - keep
        else:
            new_inner.append((a - shift, b - shift))
    tail = audio[last:].copy()
    if out:
        tail[:f] *= np.linspace(0, 1, f)
    out.append(tail)
    return np.concatenate(out), new_inner


def main_target(path, target):
    """Fit the whole script into `target` seconds (film + outro): tighten pauses, one steady
    speed for all film lines, and a time map that speeds each scene up to meet its line."""
    x = decode(path)
    isl = islands(x)
    gaps = sorted(range(len(isl) - 1), key=lambda i: isl[i + 1][0] - isl[i][1], reverse=True)
    cuts = sorted(gaps[:len(LINES) - 1])
    groups, s0 = [], 0
    for c in cuts + [len(isl) - 1]:
        groups.append(isl[s0:c + 1])
        s0 = c + 1
    segs = []
    for g in groups:
        a, b = max(0.0, g[0][0] - 0.03), g[-1][1] + 0.05
        inner = [(g[i][1] - a, g[i + 1][0] - a) for i in range(len(g) - 1)]
        au, inner = tighten(x[int(a * SR):int(b * SR)], inner)
        segs.append(dict(audio=au, dur=len(au) / SR, inner=inner, src=(a, b)))
    o = segs[-1]
    o_lead, o_tail = 0.22, 0.45
    outro_len = round(o_lead + o["dur"] + o_tail, 3)
    film_out = target - outro_len
    gap, head = 0.12, 0.12
    speech = sum(sg["dur"] for sg in segs[:-1])
    sp = max(1.0, speech / (film_out - head - 0.15 - gap * (len(segs) - 2)))
    vo = np.zeros(int(film_out * SR) + SR)
    subs, starts, t = [], [], head
    for i, sg in enumerate(segs[:-1]):
        y = atempo(sg["audio"], sp)
        a = int(t * SR)
        vo[a:a + len(y)] += y
        dur = len(y) / SR
        starts.append(t)
        for (h, e), (c0, c1) in zip(LINES[i], chunk_times(sg["inner"], t, dur, LINES[i], sp)):
            subs.append(dict(start=round(c0, 3), end=round(c1 + 0.06, 3), hi=h, en=e, line=i))
        print(f"L{i:02d} {sg['src'][0]:6.2f}-{sg['src'][1]:6.2f} -> {t:6.2f}-{t + dur:6.2f}")
        t += dur + gap
    vo = vo[:int(film_out * SR)]
    for p_, q in zip(subs, subs[1:]):
        p_["end"] = round(min(p_["end"], q["start"] - 0.02), 3)
    subs[-1]["end"] = round(min(subs[-1]["end"], film_out - 0.05), 3)
    # scene anchors (film seconds where each line's visuals begin) -> where the line now starts
    film_anchor = [0.0, 8.76, 15.68, 22.52, 31.3, 40.1, 46.35, 50.0]
    out_anchor = [0.0] + [starts[i] - 0.05 for i in (2, 3, 4, 5, 6, 7)] + [film_out]
    vo_o = np.zeros(int(outro_len * SR))
    vo_o[int(o_lead * SR):int(o_lead * SR) + len(o["audio"])] += o["audio"]
    split = o_lead + ((o["inner"][0][0] + o["inner"][0][1]) / 2 if o["inner"] else o["dur"] * 0.4)
    phrases = [dict(start=o_lead, end=round(split, 3), hi="फॉलो कर,", en="Follow,"),
               dict(start=round(split, 3), end=round(o_lead + o["dur"], 3), hi="जस्ट नो इट।",
                    en="Just KnowIt.")]
    sf.write(os.path.join(AUDIO, "vo_film.wav"), vo.astype(np.float32), SR, subtype="PCM_24")
    sf.write(os.path.join(AUDIO, "vo_outro.wav"), vo_o.astype(np.float32), SR, subtype="PCM_24")
    json.dump(subs, open(os.path.join(AUDIO, "vo_subtitles.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(dict(phrases=phrases, tap=round(split - 0.05, 3), seconds=outro_len),
              open(os.path.join(AUDIO, "vo_outro.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(dict(film_out=round(film_out, 4), outro=outro_len, voice_speed=round(sp, 4),
                   points=[[round(a, 4), round(b, 4)] for a, b in zip(film_anchor, out_anchor)]),
              open(os.path.join(AUDIO, "timemap.json"), "w"), indent=1)
    rates = [(film_anchor[i + 1] - film_anchor[i]) / (out_anchor[i + 1] - out_anchor[i])
             for i in range(len(film_anchor) - 1)]
    print(f"voice x{sp:.3f}; film {film_out:.2f} s + outro {outro_len:.2f} s = {target} s; "
          f"scene speeds {[round(r, 2) for r in rates]}")


def main(path):
    x = decode(path)
    isl = islands(x)
    gaps = sorted(range(len(isl) - 1), key=lambda i: isl[i + 1][0] - isl[i][1], reverse=True)
    cuts = sorted(gaps[:len(LINES) - 1])
    groups, s = [], 0
    for c in cuts + [len(isl) - 1]:
        groups.append(isl[s:c + 1])
        s = c + 1
    assert len(groups) == len(LINES), (len(groups), len(LINES))
    segs = []
    for g in groups:
        a, b = max(0.0, g[0][0] - 0.03), g[-1][1] + 0.06
        inner = [(g[i][1] - a, g[i + 1][0] - a) for i in range(len(g) - 1)]
        segs.append(dict(audio=x[int(a * SR):int(b * SR)], dur=b - a, inner=inner, src=(a, b)))
    # ---- placement: hook + question share the cold open/jar; the rest start on their scenes
    plan = []
    d0, d1 = segs[0]["dur"], segs[1]["dur"]
    sp01 = float(np.clip((d0 + d1) / (ANCHOR[2] - ANCHOR[0] - 2 * GAP), 1.0, CAP))
    t = ANCHOR[0]
    for i in range(len(LINES) - 1):
        start = t if ANCHOR[i] is None else max(t, ANCHOR[i])
        if i in (0, 1):
            sp = sp01
        else:
            nxt = ANCHOR[i + 1] if i + 1 < len(ANCHOR) else DEADLINE + GAP
            sp = float(np.clip(segs[i]["dur"] / max(0.5, nxt - GAP - start), 1.0, CAP))
            if i == len(LINES) - 2:  # last film line must end before the title cut
                sp = max(sp, segs[i]["dur"] / max(0.5, DEADLINE - start))
        plan.append((start, sp))
        t = start + segs[i]["dur"] / sp + GAP
    vo = np.zeros(int(FILM * SR))
    subs = []
    for i, (start, sp) in enumerate(plan):
        y = atempo(segs[i]["audio"], sp)
        a = int(start * SR)
        b = min(len(vo), a + len(y))
        vo[a:b] += y[: b - a]
        dur = len(y) / SR
        for (h, e), (c0, c1) in zip(LINES[i], chunk_times(segs[i]["inner"], start, dur, LINES[i], sp)):
            subs.append(dict(start=round(c0, 3), end=round(min(49.95, c1 + 0.08), 3), hi=h, en=e,
                             line=i))
        print(f"L{i:02d} src {segs[i]['src'][0]:6.2f}-{segs[i]['src'][1]:6.2f}  "
              f"-> {start:6.2f}-{start + dur:6.2f}  x{sp:.3f}")
    for p, q in zip(subs, subs[1:]):
        p["end"] = round(min(p["end"], q["start"] - 0.02), 3)
    # ---- outro line: natural speed, a beat after the outro begins
    o = segs[-1]
    o_start = 0.30
    o_len = 3.2
    vo_o = np.zeros(int(o_len * SR))
    y = o["audio"]
    vo_o[int(o_start * SR):int(o_start * SR) + len(y)] += y[: len(vo_o) - int(o_start * SR)]
    split = o_start + (o["inner"][0][0] + o["inner"][0][1]) / 2 if o["inner"] else o_start + o["dur"] * 0.4
    phrases = [dict(start=o_start, end=round(split, 3), hi="फॉलो कर,", en="Follow,"),
               dict(start=round(split, 3), end=round(o_start + o["dur"], 3), hi="जस्ट नो इट।",
                    en="Just KnowIt.")]
    print(f"L08 src {o['src'][0]:6.2f}-{o['src'][1]:6.2f}  -> outro {o_start:.2f}-{o_start + o['dur']:.2f}")
    sf.write(os.path.join(AUDIO, "vo_film.wav"), vo.astype(np.float32), SR, subtype="PCM_24")
    sf.write(os.path.join(AUDIO, "vo_outro.wav"), vo_o.astype(np.float32), SR, subtype="PCM_24")
    json.dump(subs, open(os.path.join(AUDIO, "vo_subtitles.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(dict(phrases=phrases, tap=round(split - 0.05, 3), seconds=o_len),
              open(os.path.join(AUDIO, "vo_outro.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


if __name__ == "__main__":
    tgt = next((float(a.split("=")[1]) for a in sys.argv if a.startswith("--target=")), None)
    main_target(sys.argv[1], tgt) if tgt else main(sys.argv[1])
