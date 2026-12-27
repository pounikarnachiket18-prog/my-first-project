"""Real lip timing. Every spoken phrase is turned into its sounds (Devanagari -> phonemes), the sounds are laid along the recording by dynamic programming (a vowel wants energy, a stop wants silence, an s wants hiss),
and each sound becomes a mouth: how far open, how wide, how round. usage: lips.py <folder with <voice>.ph.json from vo_cut.py> -> ../blender/isl/lips.json  {shot: [[speaker, first frame, [[open, wide, round], ... 30 a second]]]}"""
import sys, os, json, subprocess, numpy as np
from scipy.signal import butter, sosfilt
import vo_mix
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 16000; HOP = 160
#              open wide round  energy hiss  length
V = {'a': (.52, .10, .0, .85, .1, 7), 'A': (1.0, .15, .0, 1., .05, 12), 'i': (.26, .75, .0, .75, .2, 6), 'I': (.28, .95, .0, .75, .2, 11), 'u': (.24, .0, .85, .7, .05, 6), 'U': (.26, .0, 1., .7, .05, 11), 'e': (.52, .70, .0, .9, .1, 11), 'E': (.74, .55, .0, 1., .1, 11), 'o': (.52, .0, .85, .9, .05, 11), 'O': (.78, .0, .55, 1., .05, 11)}
C = {'p': (.0, .1, .0, .08, .05, 7), 'b': (.0, .1, .0, .3, .0, 6), 'm': (.0, .1, .0, .5, .0, 7), 'v': (.12, .1, .35, .5, .05, 5), 'f': (.10, .35, .0, .15, .6, 7), 't': (.18, .35, .0, .12, .3, 6), 'd': (.20, .3, .0, .4, .1, 5), 'n': (.18, .3, .0, .5, .0, 6), 's': (.12, .65, .0, .25, 1., 8), 'S': (.18, .0, .55, .3, .9, 8), 'c': (.18, .1, .4, .2, .7, 7), 'k': (.26, .15, .0, .12, .1, 6), 'g': (.26, .15, .0, .4, .0, 5), 'h': (.40, .1, .0, .35, .3, 5), 'r': (.26, .2, .1, .6, .1, 4), 'l': (.30, .25, .0, .65, .0, 5), 'y': (.24, .7, .0, .65, .05, 5)}
CONS = dict(zip('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह', 'kkggnccccnttddnttddnpfbbmyrlvSSsh')); IND = dict(zip('अआइईउऊएऐओऔ', 'aAiIuUeEoO')); MAT = dict(zip('ािीुूेैोौ', 'AiIuUeEoO'))
def sounds(w):
    o = []; w = w.replace('क़', 'क').replace('ख़', 'ख').replace('ग़', 'ग').replace('ज़', 'ज').replace('ड़', 'ड').replace('ढ़', 'ढ').replace('फ़', 'फ').replace('\u093c', '')
    L = [ch for ch in w if ch in CONS or ch in IND or ch in MAT or ch in 'ंँ्']; n = len(L)
    for i, ch in enumerate(L):
        nx = L[i+1] if i+1 < n else ''
        if ch in CONS:
            o.append(CONS[ch]); last = i == n-1
            if nx not in MAT and nx != '्' and not (last and n > 1):
                # the inherent a; dropped before a full syllable in the middle of a word (लड़का, पकड़े)
                k = L[i+2] if i+2 < n else ''; drop = i > 1 and nx in CONS and k in MAT and L[i-1] != '्' and (L[i-1] in MAT or L[i-1] in CONS) and i+3 >= n; o += [] if drop else ['a']
        elif ch in IND: o.append(IND[ch])
        elif ch in MAT: o.append(MAT[ch])
        elif ch == 'ं' and nx and nx in CONS: o.append('m' if CONS[nx] in 'pb' else 'n')
    return o
def features(v):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{HERE}/voices/{v}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); n = len(a)//HOP-2; w = np.hanning(HOP*3); F = np.stack([a[i*HOP:i*HOP+HOP*3]*w if i*HOP+HOP*3 <= len(a) else np.zeros(HOP*3) for i in range(n)]); P = abs(np.fft.rfft(F, 512))**2; f = np.fft.rfftfreq(512, 1/SR); lo = P[:, (f > 120) & (f < 2800)].sum(1)+1e-9; hi = P[:, f > 3500].sum(1)+1e-9; return 10*np.log10(lo), hi/(hi+lo)
def lay(ph, E, H):      # frames of 10 ms given to the sounds, in order
    n, m = len(E), len(ph); T = [V.get(p) or C[p] for p in ph]; s = n/sum(t[5] for t in T); D = np.full((m+1, n+1), 1e9); B = np.zeros((m+1, n+1), int); D[0, 0] = 0
    for k, t in enumerate(T):
        c = np.concatenate([[0], np.cumsum(np.abs(E-t[3])**1.5+.7*np.abs(H-t[4]))]); want = max(2., t[5]*s); lim = int(want*3.2)+3
        for j in range(2, n+1):
            i = np.arange(max(0, j-lim), j-1); q = D[k, i]+c[j]-c[i]+.9*np.log((j-i)/want)**2; b = int(np.argmin(q)); D[k+1, j] = q[b]; B[k+1, j] = i[b]
    j = n; o = []
    for k in range(m, 0, -1): i = B[k, j]; o.append((i, j)); j = i
    return o[::-1]
if __name__ == '__main__':
    src = sys.argv[1]; out = {}; who = dict(captain='captain', officer='senior', sailor='sailor')
    for v in who:
        E, H = features(v); L = vo_mix.LINES[v]; cut = json.load(open(f'{HERE}/voices/{v}.cut.json')); PH = json.load(open(f'{src}/{v}.ph.json'))
        for i, ((s, d, tone, w), (b, e)) in enumerate(zip(L, cut)):
            t0 = d-(b-.05); n = int((e-b+.5)*100); X = np.zeros((n, 3)); O = b-.15      # curves at 100 a second, from .15 s before the voice
            for _, a, z, words in [p for p in PH if p[0] == i]:
                f0, f1 = int(a*100), int(z*100)+1; x = E[f0:f1]; hi = np.percentile(x, 94); en = np.clip((x-hi+26)/26, 0, 1); ph = [q for k in words.split() for q in sounds(k)]
                if not ph: continue
                S = lay(ph, en, np.clip(H[f0:f1]*2.2, 0, 1))
                for p, (g, h) in zip(ph, S):
                    o_, wd, rd = (V.get(p) or C[p])[:3]; m = float(en[g:h].max()) if p in V else 1; r0 = int((a-O)*100); X[r0+g:r0+h] = (o_*(.45+.55*m), wd, rd)
                if '-v' in sys.argv: print(v, s, words, ' '.join(f'{p}{h-g}' for p, (g, h) in zip(ph, S)))
            loud = {'shout': 1.25, 'loud': 1.12, 'whisper': .72, 'low': .85, 'weak': .8}.get(tone, 1.); k = np.hanning(9); k /= k.sum(); Y = np.stack([np.convolve(X[:, c], k, 'same') for c in range(3)], 1); lab = X[:, 0] == 0; sp = Y[:, 0] > 0; Y[:, 0] *= loud
            # lips that must meet do meet, for at least one drawn frame
            r = []; f0 = int((t0+O)*30); f1 = int((t0+O+n/100)*30)+1
            for f in range(f0, f1): c = (f/30-t0-O+.02)*100; q = int(round(c)); r.append([round(float(y), 3) for y in Y[min(max(q, 0), n-1)]] if 0 <= q < n else [0., 0., 0.])
            out.setdefault(s, []).append([who[v], f0, r])
    json.dump(out, open(f'{HERE}/../blender/isl/lips.json', 'w')); print(len(out), 'shots', sum(len(x) for x in out.values()), 'lines')
