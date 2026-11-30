"""Fit the new (ElevenLabs) voiceover + the 79 s film into 65 s (same method as build60.py).

- VO: pauses between phrases tightened, then time-stretched (pitch kept) by one
  tempo factor so the whole reel lands on exactly 60 s.
- Video: piecewise speed so each scene spans exactly its own VO paragraph
  (plus a few internal anchors, e.g. the warning stamp on "Suspicious links").
- Captions: one caption per spoken phrase, timed from the real pauses.

Writes out/vo65.wav, src/sms65/timeline.json (anchors + captions).
"""
import json
import re
import subprocess

import numpy as np
from scipy.io import wavfile

SR = 48000
SRC = "public/vo/voiceover_v2_raw.mp3"
TARGET = 65.0
OUTRO_B = 79.0667 - 75.6  # buttons + meme, kept at real speed
LEAD = 0.12  # picture changes just before the line starts
PGAP = 0.28  # pause between paragraphs (after stretch)

PARAS = [l.strip() for l in open("tools/vo_script.txt").read().split("\n\n") if l.strip()]
# paragraph start times in the raw VO (checked by hand against the phrase pauses)
P_START = [0.00, 5.68, 14.54, 18.25, 21.30, 28.52, 37.18, 44.66, 54.33, 61.99, 69.20, 77.76, 84.54]
# original film time where each paragraph's scene starts
ORIG = [0, 5, 15, 18, 21, 27, 36, 41, 47, 52, 60, 67, 73.2]

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
vo = np.frombuffer(raw, np.float32).astype(float)
dur = len(vo) / SR
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", SRC, "-af", "silencedetect=noise=-36dB:d=0.16", "-f", "null", "-"], capture_output=True, text=True).stderr
ts = [float(x) for x in re.findall(r"silence_(?:start|end): ([0-9.]+)", log)]
starts, ends = [0.0], []
for a, b in zip(ts[0::2], ts[1::2]):
    ends.append(a)
    starts.append(b)
ends.append(dur)
chunks = [(a, b) for a, b in zip(starts, ends) if b - a > 0.05]

paras = []
for i, s0 in enumerate(P_START):
    s1 = P_START[i + 1] if i + 1 < len(P_START) else dur + 1
    paras.append([c for c in chunks if c[0] >= s0 - 0.02 and c[0] < s1 - 0.02])

# 1) assemble with tight inner gaps (pre-stretch timeline)
def inner_gap(i):
    return 0.2 if i == 2 else 0.11  # keep a beat between "G, P, S ya T"

pre_len = sum(sum(b - a for a, b in p) + inner_gap(i) * (len(p) - 1) for i, p in enumerate(paras))
n_par_gaps = len(paras) - 1
k = pre_len / (TARGET - OUTRO_B - 0.1 - PGAP * n_par_gaps - 0.15)
print(f"speech {pre_len:.1f}s -> tempo x{k:.3f}")

out = []
t = 0.1 * k
para_new, chunk_new = [], []
for i, p in enumerate(paras):
    if i:
        t += PGAP * k
    ps = t
    cs = []
    for j, (a, b) in enumerate(p):
        if j:
            t += inner_gap(i)
        cs.append((t / k, (t + b - a) / k))
        out.append((t, vo[int(a * SR) : int(b * SR)]))
        t += b - a
    para_new.append((ps / k, t / k))
    chunk_new.append(cs)
total_pre = t + 0.15 * k
buf = np.zeros(int(total_pre * SR) + SR)
for at, seg in out:
    i0 = int(at * SR)
    fade = np.ones(len(seg))
    n = min(240, len(seg) // 4)
    fade[:n] = np.linspace(0, 1, n)
    fade[-n:] = np.linspace(1, 0, n)
    buf[i0 : i0 + len(seg)] += seg * fade
wavfile.write("out/vo65_pre.wav", SR, (buf / np.abs(buf).max() * 0.95 * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "out/vo65_pre.wav", "-af", f"rubberband=tempo={k:.5f}:pitch=1:transients=crisp:formant=preserved", "-ar", str(SR), "out/vo65.wav"], check=True)

# 2) anchors: original film time -> new time
anchors = []
for i, (ps, pe) in enumerate(para_new):
    anchors.append((ORIG[i], 0.0 if i == 0 else ps - LEAD))
# stamp impact on "...hai G" (end of the first phrase of P6)
anchors.append((28.53, chunk_new[5][0][1] - 0.2))
# warning reveal on "Suspicious links" (third phrase of P11)
anchors.append((63.07, chunk_new[10][2][0] - 0.05))
# outro: ribbons/logo during the follow line, buttons + meme at real speed
anchors.append((75.6, para_new[12][1] + 0.15))
anchors.append((79.0667, para_new[12][1] + 0.15 + OUTRO_B))
anchors.sort()
print("film length:", round(anchors[-1][1], 3))
for (o0, n0), (o1, n1) in zip(anchors, anchors[1:]):
    print(f"  {o0:6.2f}-{o1:6.2f} -> {n0:6.2f}-{n1:6.2f}  speed x{(o1 - o0) / (n1 - n0):.2f}")

# 3) captions: words spread over phrases by syllables, snapped to punctuation
def syl(w):
    return max(1, len(re.findall(r"[aeiouy]+", w.lower())))

caps = []
for i, (text, cs) in enumerate(zip(PARAS, chunk_new)):
    words = text.split()
    wsyl = np.array([syl(w) for w in words], float)
    cum = np.cumsum(wsyl) / wsyl.sum()
    durs = np.array([b - a for a, b in cs])
    edges = np.cumsum(durs) / durs.sum()
    idx, groups = 0, []
    for j, e in enumerate(edges):
        if j == len(edges) - 1:
            end = len(words)
        else:
            end = int(np.searchsorted(cum, e - 1e-9)) + 1
            # snap to a nearby comma/full stop
            for d in (0, 1, -1, 2, -2):
                c = end + d
                if idx < c < len(words) and re.search(r"[,.?!]$", words[c - 1]):
                    end = c
                    break
            end = max(idx + 1, min(end, len(words) - (len(edges) - 1 - j)))
        groups.append(words[idx:end])
        idx = end
    for (a, b), g in zip(cs, groups):
        if not g:
            continue
        # long phrases split into <=6-word lines
        nl = -(-len(g) // 6)
        per = -(-len(g) // nl)
        lines = [g[x : x + per] for x in range(0, len(g), per)]
        tot = sum(len(" ".join(l)) for l in lines)
        t0 = a
        for l in lines:
            d = (b - a) * len(" ".join(l)) / tot
            caps.append({"s": round(t0, 3), "e": round(t0 + d, 3), "words": l})
            t0 += d
# fold stray one-word captions into a neighbour (single letters G/P/S/T stay on their own)
def lone(c):
    w = c["words"]
    return len(w) == 1 and re.sub(r"[,.?!]", "", w[0]) not in ("G", "P", "S", "T")

changed = True
while changed:
    changed = False
    for i, c in enumerate(caps):
        if not lone(c):
            continue
        ends_sentence = re.search(r"[.?!]$", c["words"][0])
        if (ends_sentence or i + 1 == len(caps)) and i > 0 and len(caps[i - 1]["words"]) < 7:
            caps[i - 1]["words"] += c["words"]; caps[i - 1]["e"] = c["e"]
        elif i + 1 < len(caps) and len(caps[i + 1]["words"]) < 7:
            caps[i + 1]["words"] = c["words"] + caps[i + 1]["words"]; caps[i + 1]["s"] = c["s"]
        else:
            continue
        del caps[i]
        changed = True
        break
# keep each caption up until the next one (no flicker in short pauses)
for c, nxt in zip(caps, caps[1:]):
    if nxt["s"] - c["e"] < 0.45:
        c["e"] = nxt["s"]

json.dump({"tempo": k, "anchors": anchors, "paras": para_new, "captions": caps, "length": anchors[-1][1]}, open("src/sms65/timeline.json", "w"), indent=1)
print("captions:", len(caps))
for c in caps[:8]:
    print(c)
