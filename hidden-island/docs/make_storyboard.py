"""board.txt -> STORYBOARD.md, with timing and completeness checks."""
import os; H = os.path.dirname(os.path.abspath(__file__)); K = ['Shot size', 'Camera angle', 'Camera height', 'Lens', 'Camera move', 'Subject and position', 'Action', 'Expression and eyes', 'Secondary reactions', 'Background', 'Light and colour', 'Environment', 'Sound', 'Music', 'Line', 'Transition']
SC = {1: 15, 2: 35, 3: 60, 4: 90, 5: 115, 6: 140, 7: 170, 8: 205, 9: 240}; t = 0; n = 0; out = ['# Shot-by-shot storyboard', '', '9:16, 30 fps, 4:00. Generated from `board.txt`; edit that file, not this one.', '']; tc = lambda s: f'{int(s//60):02d}:{s%60:04.1f}'; cur = None; err = []
def close():
    if cur and abs(t-SC[cur]) > .01: err.append(f'scene {cur} ends {t}, wants {SC[cur]}')
for l in open(f'{H}/board.txt'):
    l = l.rstrip('\n')
    if not l or l[0] == '#': continue
    if l[0] == '@': close(); a, b, c = l[1:].split('|'); cur = int(a); out += [f'## Scene {a}: {b.title()}', '', f'Light: {c}.', '']; continue
    p = l.split('|')
    if len(p) != 18 or any(not x for x in p): err.append(f'{p[0]} has {len(p)} fields'); continue
    d = float(p[1]); n += 1; out += [f'### {p[0]} · {tc(t)} to {tc(t+d)} · {d:g} s', '']+[f'- **{k}:** {v}' for k, v in zip(K, p[2:])]+['']; t += d
close(); open(f'{H}/STORYBOARD.md', 'w').write('\n'.join(out)); print(n, 'shots', t, 's', err or 'OK')
# audio timeline: the same shots, read for sound only
t = 0; a = ['# Audio timeline', '', 'Generated from `board.txt`. Shot times are picture time; dialogue sits inside its shot.', '', '| Time | Shot | Effects and ambience | Music | Voice |', '|---|---|---|---|---|']
for l in open(f'{H}/board.txt'):
    p = l.rstrip('\n').split('|')
    if len(p) == 18 and l[0] != '#': a.append(f'| {tc(t)} | {p[0]} | {p[14]} | {p[15]} | {p[16]} |'); t += float(p[1])
open(f'{H}/AUDIO_TIMELINE.md', 'w').write('\n'.join(a)+'\n')
