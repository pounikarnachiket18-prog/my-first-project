"""Align voiceover paragraphs to pauses (no ASR available): DP over pause positions
using syllable-weighted expected durations. Writes tools/vo_align.json."""
import json, re, subprocess, sys
import numpy as np

SRC = sys.argv[1]
PARAS = [l.strip() for l in open("tools/vo_script.txt").read().split("\n\n") if l.strip()]
out = subprocess.run(["ffmpeg", "-hide_banner", "-i", SRC, "-af", "silencedetect=noise=-36dB:d=0.16", "-f", "null", "-"], capture_output=True, text=True).stderr
ts = [float(x) for x in re.findall(r"silence_(?:start|end): ([0-9.]+)", out)]
dur = float(re.search(r"Duration: (\d+):(\d+):([0-9.]+)", out).groups()[2]) + 60 * int(re.search(r"Duration: (\d+):(\d+)", out).group(2))
# speech chunks
if ts and ts[0] == 0.0:
    ts = ts[1:]
starts, ends = [], []
if ts and ts[0] < 10 and len(ts) % 2 == 1:  # leading silence: first value is silence_end
    starts.append(ts[0]); ts = ts[1:]
else:
    starts.append(0.0)
for a, b in zip(ts[0::2], ts[1::2]):
    ends.append(a); starts.append(b)
ends.append(dur)
chunks = list(zip(starts, ends))
syl = [len(re.findall(r"[aeiouy]+", p.lower())) + 2 * len(re.findall(r"\b[GPST]\b", p)) for p in PARAS]
n, m = len(chunks), len(PARAS)

def solve(rate):
    INF = 1e9
    best = np.full((m + 1, n + 1), INF); arg = np.zeros((m + 1, n + 1), int)
    best[0][0] = 0
    for i in range(1, m + 1):
        for j in range(i, n + 1):
            for k in range(i - 1, j):
                if best[i - 1][k] >= INF: continue
                d = chunks[j - 1][1] - chunks[k][0]
                gap = chunks[k][0] - chunks[k - 1][1] if k > 0 else 0.6
                cost = np.log(d / (rate * syl[i - 1])) ** 2 - 0.8 * min(gap, 0.6)
                if best[i - 1][k] + cost < best[i][j]:
                    best[i][j] = best[i - 1][k] + cost; arg[i][j] = k
    j = n; cuts = []
    for i in range(m, 0, -1):
        k = arg[i][j]; cuts.append((k, j)); j = k
    return cuts[::-1]

rate = (chunks[-1][1] - chunks[0][0]) / sum(syl)
for _ in range(3):
    cuts = solve(rate)
    rate = sum(chunks[b - 1][1] - chunks[a][0] for a, b in cuts) / sum(syl)
res = []
for (a, b), p in zip(cuts, PARAS):
    res.append({"start": chunks[a][0], "end": chunks[b - 1][1], "chunks": [list(c) for c in chunks[a:b]], "text": p})
    print(f"{chunks[a][0]:6.2f}-{chunks[b-1][1]:6.2f} ({chunks[b-1][1]-chunks[a][0]:4.1f}s, {b-a} ch)  {p[:60]}")
json.dump(res, open("tools/vo_align.json", "w"), indent=1)
