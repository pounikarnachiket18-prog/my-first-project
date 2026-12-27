"""The voices: every line cut out of its recording (voices/*.mp3 + *.cut.json from vo_cut.py), cleaned, set against what is playing under it, and laid at its scene. Voices that have not been recorded yet are left out.
voices(MU, FX) turns music and effects down under the words, in place, and returns the voice track"""
import os, json, subprocess, io, contextlib, numpy as np
import reel
with contextlib.redirect_stdout(io.StringIO()): import vo_narrator_hi as nar, vo_captain_hi as cap, vo_crew_hi as crew
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000; db = lambda x: 10**(x/20)
TONE = {'shout': 1.5, 'loud': .8, 'strain': .8, 'whisper': -2., 'gentle': -1., 'weak': -1., 'gasp': -.5, 'crying': 0}
LINES = {'narrator': [(s, d, '', w) for s, d, _, w in nar.L], 'captain': [(s, d, t, w) for s, d, _, t, w in cap.L], 'officer': [(s, d, t, w) for s, d, _, t, w in crew.F], 'sailor': [(s, d, t, w) for s, d, _, t, w in crew.Y]}
def level(a): k = SR//20; m = len(a)//k; p = (a[:m*k].reshape(m, -1)**2).mean(1)+1e-12; return 10*np.log10(p[p > np.percentile(p, 90)*.03].mean())      # only where somebody speaks
def voices(MU, FX, say=False):
    N = len(MU); V = np.zeros((N, 2), np.float32); D = np.zeros(N//480+1, np.float32); X = np.zeros(N//480+1, np.float32); last = []
    for v, L in LINES.items():
        if not os.path.exists(f'{HERE}/voices/{v}.cut.json'): print('no recording yet:', v); continue
        cut = json.load(open(f'{HERE}/voices/{v}.cut.json')); assert len(cut) == len(L), v
        a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{HERE}/voices/{v}.mp3', '-af', 'highpass=f=75,volume=-1dB,acompressor=threshold=-24dB:ratio=2.6:attack=6:release=140,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3400:t=q:w=.9:g=2.5', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
        for (s, d, tone, w), (b, e) in zip(L, cut):
            x = a[max(0, int((b-.05)*SR)):int((e+.09)*SR)].astype(float); n = len(x); x[:1200] *= np.linspace(0, 1, 1200); x[-2400:] *= np.linspace(1, 0, 2400); t = reel.at(s, d); i = int(t*SR); assert i+n <= N, w
            duck = (-9, -6) if v == 'narrator' else (-7, -5); bed = level((MU[i:i+n]*db(duck[0])+FX[i:i+n]*db(duck[1])).mean(1)); want = np.clip(bed+9, -20, -13.5)+TONE.get(tone, 0); more = float(np.clip(8+min(0, TONE.get(tone, 0))-(want-bed), 0, 6)); X[max(0, i//480-12):(i+n)//480+15] = np.maximum(X[max(0, i//480-12):(i+n)//480+15], more); bed -= more; x *= db(want-level(x)); m = abs(x); x = np.where(m > .5, np.sign(x)*(.5+.35*np.tanh((m-.5)/.35)), x)
            y = np.zeros(min(n+SR//3, N-i)); y[:n] = x
            if v != 'narrator':      # the crew stand in a place, the narrator does not
                for q, g in ((.019, -17), (.031, -19), (.047, -21), (.083, -24)): k = int(q*SR); z = np.convolve(x, np.ones(9)/9, 'same')*db(g if s not in ('found', 'face') else g+4); r = min(n, len(y)-k); y[k:k+r] += z[:r]
            V[i:i+len(y)] += y[:, None].astype(np.float32); D[max(0, i//480-12):(i+n)//480+15] = np.maximum(D[max(0, i//480-12):(i+n)//480+15], 2 if v == 'narrator' else 1); last.append((t, t+n/SR, v, w, want-bed))
    k = np.hanning(33); k /= k.sum(); u = np.arange(N)/480
    for bus, g in ((MU, (0, -7, -9)), (FX, (0, -5, -6))): bus *= db(np.interp(u, np.arange(len(D)), np.convolve(np.pad(np.interp(D, (0, 1, 2), g)-X, 16, 'edge'), k, 'valid')))[:, None].astype(np.float32)
    last.sort(); [print('OVERLAP', p[3], '/', q[3]) for p, q in zip(last, last[1:]) if p[1] > q[0]]
    if say: [print(f'{int(a//60)}:{a%60:04.1f}-{int(b//60)}:{b%60:04.1f} {v:9s}{m:4.0f} dB over  {w}') for a, b, v, w, m in last]
    return V
