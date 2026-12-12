"""Split the user's continuous ElevenLabs take into the 37 script lines.
No speech recogniser is available, so: candidate breaks = pauses >= 70 ms in the energy envelope;
expected break times = cumulative syllable share of the script; a monotone DP picks the 36 pauses that
best fit (close to expected, longer pauses preferred)."""
import json, re, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
dbs = np.load(os.path.join(HERE, 'vo_src/db.npy'))
n = len(dbs); low = dbs < -40
gaps = []; i = 0
while i < n:
    if low[i]:
        j = i
        while j < n and low[j]: j += 1
        if j - i >= 7: gaps.append((i / 100, j / 100))
        i = j
    else: i += 1
rows = []
for ln in open(os.path.join(ROOT, 'docs/voiceover_script_v5_hinglish.md'), encoding='utf-8'):
    m = re.match(r'\|\s*(\d+):(\d\d)\s*\|[^|]*\|\s*(.+?)\s*\|\s*$', ln)
    if m: rows.append((int(m[1]) * 60 + int(m[2]), m[3]))
def syl(t):
    t = t.lower().replace('3', 'teen').replace('90', 'nabbe')
    return len(re.findall(r'[aeiouy]+', t)) + 0.6 * len(re.findall(r'[.,?]|\.\.\.', t))
S = np.array([syl(t) for _, t in rows])
sp0 = next(k for k in range(n) if not low[k]) / 100
sp1 = (n - next(k for k in range(n) if not low[n - 1 - k])) / 100
exp = sp0 + (sp1 - sp0) * np.cumsum(S)[:-1] / S.sum()
G = len(gaps); L = len(S)
starts = [sp0] + [b for a, b in gaps]; ends = [a for a, b in gaps] + [sp1]   # segment i ends at ends[g]
gd = np.array([b - a for a, b in gaps])
r = (sp1 - sp0) / S.sum()
def seg_cost(li, s0, e):
    d = max(e - s0, 0.05)
    return 8 * S[li] ** 0.5 * np.log(d / (S[li] * r)) ** 2
bonus = lambda g: -2.5 * min(gd[g], 0.26) / 0.26 - (1.5 if gd[g] >= 0.17 else 0)
INF = 1e18
# D[li][g]: line li ends at gap g (g = G means end of speech); start index of line = previous gap's end
D = np.full((L, G + 1), INF); P = np.full((L, G + 1), -1)
for g in range(G):
    D[0, g] = seg_cost(0, sp0, gaps[g][0]) + bonus(g)
for li in range(1, L):
    for g in range(li, G + 1):
        e = gaps[g][0] if g < G else sp1
        if li == L - 1 and g != G: continue
        if li < L - 1 and g == G: continue
        best, bi = INF, -1
        for h in range(max(0, g - 25), g):
            if D[li - 1, h] >= INF: continue
            c = D[li - 1, h] + seg_cost(li, gaps[h][1], e)
            if c < best: best, bi = c, h
        if bi >= 0: D[li, g] = best + (bonus(g) if g < G else 0); P[li, g] = bi
sel = []; g = G
for li in range(L - 1, 0, -1):
    g = P[li, g]; sel.append(g)
sel = sel[::-1]
exp = [0] * L
segs = []; s = sp0
for li, g in enumerate(sel):
    segs.append((s, gaps[g][0])); s = gaps[g][1]
segs.append((s, sp1))
out = [{'beat': b, 'text': t, 'vo_a': round(a, 3), 'vo_b': round(c, 3)} for (b, t), (a, c) in zip(rows, segs)]
json.dump(out, open(os.path.join(HERE, 'vo_src/vo_lines.json'), 'w'), indent=1, ensure_ascii=False)
for o, e in zip(out, exp):
    d = o['vo_b'] - o['vo_a']
    print(f"{o['beat']:6.1f} {o['vo_a']:6.2f}-{o['vo_b']:6.2f} ({d:4.1f}s, {d / syl(o['text']):.3f}s/syl) exp_end {e:6.2f}  {o['text'][:50]}")
