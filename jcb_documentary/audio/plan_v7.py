"""v7 = 1:20 cut: drop some lines + their shots, speed the take up slightly, trim each shot to its line."""
import json, sys
SP = 1.10; PAD = 0.15; LEAD = 0.08
DROP = {1, 5, 8, 9, 18, 21, 26, 27, 32}
EXACT = {3: 3.45, 5: 5.3, 8: 8.4, 13: 13.35, 18: 18.35, 22: 22.5, 30: 30.55, 33: 33.45, 35: 35.4}
def plan():
    L = json.load(open('vo_src/vo_lines.json'))
    beats = [EXACT.get(l['beat'], l['beat']) for l in L]
    edl, lines, c, out = [], [], -1, 0.0
    for i, l in enumerate(L):
        if i in DROP: continue
        d = (l['vo_b'] - l['vo_a']) / SP
        need = LEAD + d + PAD
        s = beats[i] if beats[i] >= c + 0.4 else c  # tiny jumps -> just keep playing
        if i == len(L) - 1: need = max(need, 105.93 - s) if 105.93 - s < need + 0.6 else need
        e = min(s + need, 105.93)
        if edl and abs(edl[-1]['src_b'] - s) < 1e-6: edl[-1]['src_b'] = e; edl[-1]['out_b'] = out + (e - s)
        else: edl.append({'src_a': s, 'src_b': e, 'out_a': out, 'out_b': out + (e - s)})
        lines.append({'i': i, 'text': l['text'], 'out_a': round(out + LEAD, 3), 'out_b': round(out + LEAD + d, 3), 'vo_a': l['vo_a'], 'vo_b': l['vo_b']})
        out += e - s; c = e
    return edl, lines, out
if __name__ == '__main__':
    edl, lines, out = plan()
    print('film', round(out, 2), 'total with 5 s outro', round(out + 5, 2), 'cuts', len(edl))
    json.dump({'speed': SP, 'film': out, 'edl': edl, 'lines': lines}, open('../../video/public/jcb7/edl.json', 'w'), indent=1, ensure_ascii=False)
