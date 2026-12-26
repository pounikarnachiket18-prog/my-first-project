"""Timing of the 50 s cut. Every shot boundary stays on the same spoken word as in the 80 s film.
python3 audio/retime50.py  -> docs/shots_50.json (t0/t1 in the new film; src0 = start in the 80 s film; rate = speed-up of that shot; xs = dissolve seconds)"""
import json, numpy as np
a = np.array(json.load(open('audio/vo/map.json'))); b = np.array(json.load(open('audio/cut50/map.json'))); END, T = 49.36, 50.0
src = np.linspace(0, 100.2, 20041); f80 = np.interp(src, a[:, 0], a[:, 1]); f50 = np.interp(src, b[:, 0], b[:, 1])
keep = np.r_[True, np.diff(f80) > 1e-6]; m = lambda t: float(np.interp(t, f80[keep], f50[keep]))
S = json.load(open('docs/shots.json')); cut = [0.] + [m(s['t0']) for s in S[1:-1]] + [END, T]
for i, s in enumerate(S):
    s['src0'], s['src1'] = s['t0'], s['t1']; s['t0'], s['t1'] = round(cut[i], 4), round(cut[i + 1], 4); s['rate'] = round((s['src1'] - s['src0']) / (s['t1'] - s['t0']), 4); s['xs'] = round(s['x'] / 24 / s['rate'], 4)
json.dump(S, open('docs/shots_50.json', 'w'), ensure_ascii=False, indent=1)
for s in S: print(s['id'], s['t0'], s['t1'], 'x%.2f' % s['rate'], end=' | ')
