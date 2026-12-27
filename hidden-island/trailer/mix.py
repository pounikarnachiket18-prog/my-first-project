"""The trailer's sound: the film's own effects follow every shot, the trailer's music, low blows under the cuts, and the four voices on top. mix.py <scratch with snd*/dl> <effects of the film .npy (audio/mix.py FXOUT=)> <music .f32> <out.wav>"""
import sys, os, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../audio')
import edl, reel
from scipy.signal import butter, sosfilt
S, FXF, MUF, OUT = sys.argv[1:5]; SR = 48000; N = int(edl.END*SR); db = lambda x: 10**(x/20); film = np.load(FXF, mmap_mode='r'); FX = np.zeros((N, 2)); V = np.zeros((N, 2)); A = edl.at
def dec(p, *f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, *f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def fade(a, i, o): e = np.minimum(1, np.minimum(np.arange(len(a))/(i*SR+1), np.arange(len(a))[::-1]/(o*SR+1))); return a*np.sin(e*np.pi/2)[:, None]
def lay(B, a, t): i = int(t*SR); j = min(N, i+len(a)); B[i:j] += a[:j-i]
rms = lambda a: np.sqrt((a**2).mean()+1e-12); LOUD = dict(isle=-24, rain=-22, eye=-23, ridge=-26, valley=-22, gold=-26, island=-24, mist=-25, eyes=-23, slow=-24, lights=-23, hush=-22, last=-25, uneasy=-24)
for i, k, w, st, _, o in edl.CUT:
    if k != 'clip': continue
    d = edl.LEN[i]; t = reel.AT[w.split('@')[0]]+edl.BASE.get(w, 0)/30+st; a = np.array(film[int((t-.04)*SR):int((t+d+.10)*SR)], float); g = np.clip(db(LOUD.get(i, -18))/rms(a), .3, 5); a = a*g; m = abs(a); a = np.where(m > .4, np.sign(a)*(.4+.35*np.tanh((m-.4)/.35)), a); lay(FX, fade(a, .04 if 'fi' not in o else .3, .10 if 'fo' not in o else .35), max(0, A(i)-.04))
C = {}
def c(k, at, rec, d, lev, fi=.02, fo=.3, lo=None, hi=None):
    C.setdefault(k, None); C[k] = dec(f'{S}/snd{k}.mp3') if C[k] is None else C[k]; a = C[k][int(rec*SR):int((rec+d)*SR)]
    for f, y in ((lo, 'highpass'), (hi, 'lowpass')): a = sosfilt(butter(2, f, y, fs=SR, output='sos'), a, 0) if f else a
    r = np.sqrt((a[:len(a)//4800*4800].reshape(-1, 4800, 2)**2).mean((1, 2))).max(); lay(FX, fade(a*db(lev)/r, fi, fo), at)
def whoosh(t, d=.5, lev=-19):      # ends on the cut
    n = int(d*SR); u = np.linspace(0, 1, n); r = np.random.RandomState(int(t*100)); x = r.randn(n, 2); a = sosfilt(butter(2, [250, 1400], 'bandpass', fs=SR, output='sos'), x, 0)*(1-u)[:, None]+sosfilt(butter(2, [900, 6000], 'bandpass', fs=SR, output='sos'), x, 0)*u[:, None]; a *= (u**2.4*np.minimum(1, (1-u)/.06))[:, None]; lay(FX, a*db(lev)/rms(a), max(0, t-d+.03))
def thud(t, lev=-12, f=52):
    n = int(.9*SR); x = np.arange(n)/SR; lay(FX, (np.sin(2*np.pi*(f*x+30*.05*(1-np.exp(-x/.05))))*np.exp(-x/.22)*db(lev)*np.minimum(1, x/.002))[:, None]*np.ones((1, 2)), t)
HARD = 'birth ots cannon strike0 climbs flood fight torn gale rears chase cargo pit escape pound climbout walk drag snap strike tower lip hit s1 s2 s3 s4 s5 s6 s7 s8 jump'.split()
for k in HARD: thud(A(k), -13); whoosh(A(k), .28, -23)
for k in ('logo', 'c1', 'c2', 'c3', 'w1', 'w2', 'w3', 'w_run', 'title', 'end'): whoosh(A(k), .9, -18)
c('2/dl/thunder', A('birth'), 0, 2.2, -14); c('2/dl/thunder', A('c1'), 0, 1.7, -17); c('2/dl/thunder', A('w1'), 0, .95, -14, .005); c('2/dl/thunder', A('w3'), 0, 1.1, -13, .005); c('2/dl/crash', A('torn'), 0, .8, -13, fo=.3); c('2/dl/crash', A('snap'), 0, .8, -12, fo=.3); c('2/dl/crash', A('hit')+.02, 0, 2.4, -7, fo=.8); c('6/dl/growl', A('rears')+.05, 4.6, 1.4, -11, .05, .15); c('6/dl/growl', A('s1'), 4.6, .3, -11, .005, .05); c('6/dl/growl', A('jump'), 4.6, .55, -5, .005, .08); c('6/dl/scream', A('jump')+.02, 0, .52, -11, .01, .08); c('6/dl/scream', A('strike0'), 0, .55, -17, .01, .1); c('6/dl/troll', A('valley')+.05, .05, 2.6, -15, .05, .4, 24, 160); c('6/dl/howl', A('eyes')+.1, 0, 2.2, -21, .3, .4); c('1/dl/panic' if os.path.exists(f'{S}/snd1/dl/panic.mp3') else '2/dl/panic', A('chase'), 1, 5., -21, .2, .5)
MU = np.fromfile(MUF, '<f4').reshape(-1, 2)[:N].astype(float); MU = np.pad(MU, ((0, N-len(MU)), (0, 0))); k = SR//4; p = np.sqrt((MU[:N//k*k].reshape(-1, k, 2)**2).mean((1, 2))+1e-12); MU *= db(-9)/np.percentile(p, 90); m = abs(MU); MU = np.where(m > .55, np.sign(MU)*(.55+.3*np.tanh((m-.55)/.3)), MU)
def curve(P): return np.interp(np.arange(N)/SR, *zip(*sorted((max(0, t), v) for t, v in P)))[:, None]
def steps(L, x=.12): return [(q, v) for a, b, v in L for q in (a, b-x)]      # each stretch keeps its level and slides to the next at its end
Q = [('dark0', 'logo', -1), ('logo', 'isle', 3), ('isle', 'c1', 0), ('c1', 'eye', 4), ('eye', 'birth', 1), ('birth', 'ridge', 4), ('ridge', 'c3', 2.5), ('c3', 'uneasy', 4), ('uneasy', 'ots', 1.5), ('ots', 'gold', 5), ('gold', 'w1', 0), ('w1', 'eyes', 5), ('eyes', 'w2', 1.5), ('w2', 'dark2', 5), ('dark2', 'w_run', 0), ('w_run', 'lip', 6), ('lip', 'hit', 1), ('hit', 'dark3', 6), ('dark3', 'slow', 0), ('slow', 'lights', 1.5), ('lights', 's1', 4), ('s1', 'title', 6), ('title', 'dark4', 6), ('dark4', 'jump', -1), ('jump', 'dark5', 6), ('dark5', 'end', 0)]; MU *= db(curve(steps([(A(a), A(b), v) for a, b, v in Q]+[(A('end'), edl.END, 5)])))      # the big scenes play big
# ------------------------------------------------ voices
rec = {}; D = np.zeros(N//480+1); TAB = []
def spoken(a): k = SR//20; n = len(a)//k; p = (a[:n*k].reshape(n, -1)**2).mean(1)+1e-12; return 10*np.log10(p[p > np.percentile(p, 90)*.03].mean())
for who, a, b, t, g in edl.SAY:
    if who not in rec: rec[who] = dec(f'{HERE}/../audio/voices/{who}.mp3', '-af', 'highpass=f=75,acompressor=threshold=-24dB:ratio=3:attack=5:release=130,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3400:t=q:w=.9:g=3').mean(1)
    x = rec[who][max(0, int((a-.04)*SR)):int((b+.10)*SR)].copy(); n = len(x); x[:900] *= np.linspace(0, 1, 900); x[-3000:] *= np.linspace(1, 0, 3000); i = int(t*SR); x *= db(-13.5+g-spoken(x)); m = abs(x); x = np.where(m > .5, np.sign(x)*(.5+.35*np.tanh((m-.5)/.35)), x); bed = 10*np.log10(((MU[i:i+n]+FX[i:i+n]).mean(1)**2).mean()+1e-12); need = np.clip(5.5+bed-(-13.5+g), 2, 11); D[max(0, i//480-10):(i+n)//480+14] = np.maximum(D[max(0, i//480-10):(i+n)//480+14], need); TAB.append((t, who, bed, need, spoken(x), i, n)); y = np.zeros(n+SR); y[:n] = x
    if who == 'narrator':      # a deep voice in a dark hall
        L = sosfilt(butter(2, 160, 'lowpass', fs=SR, output='sos'), y); y = y+.35*L; R = [(.043, -20), (.097, -22), (.171, -25), (.29, -28), (.41, -31)]
    else: R = [(.019, -17), (.031, -19), (.047, -21), (.083, -24)]
    z = np.stack([y, y], 1); [z.__setitem__((slice(int(q*SR)+(e*170), None), e), z[int(q*SR)+e*170:, e]+np.convolve(y, np.ones(9)/9, 'same')[:len(y)-int(q*SR)-e*170]*db(h)) for q, h in R for e in (0, 1)]; lay(V, z, t)
k = np.hanning(27); k /= k.sum(); du = db(-np.interp(np.arange(N)/480, np.arange(len(D)), np.convolve(np.pad(D, 13, 'edge'), k, 'valid')))[:, None]; MU *= du; FX *= du; bad = 0
for t, who, bed, need, sp, i, n in TAB: r = 10*np.log10(((MU[i:i+n]+FX[i:i+n]).mean(1)**2).mean()+1e-12); bad += sp-r < 4; print(f'{t:6.1f} {who:9s} {sp-r:5.1f} dB over')
RIDE = steps([(A(a), A(b), v) for a, b, v in (('dark0', 'logo', -3), ('logo', 'isle', 1), ('isle', 'c1', -2), ('c1', 'eye', 1), ('eye', 'birth', -1.5), ('birth', 'gold', .5), ('gold', 'w1', -3), ('w1', 'eyes', 1.5), ('eyes', 'w2', -1.5), ('w2', 'dark2', 1.5), ('dark2', 'w_run', -4), ('w_run', 'lip', 2), ('lip', 'hit', -3), ('hit', 'dark3', 3), ('dark3', 'slow', -1), ('slow', 'lights', -2), ('lights', 's1', .5), ('s1', 'dark4', 2), ('dark4', 'jump', -4), ('jump', 'dark5', 4), ('dark5', 'end', -2))]+[(A('end'), edl.END, 1.5)]); r = db(curve(RIDE)); MU *= r; FX *= r; V *= r**.45*1.18      # quiet makes loud
for t, w in ((A('logo'), .25), (A('w_run'), .36), (A('hit'), .22), (A('jump'), .30)): i, j = int((t-w)*SR), int((t-.012)*SR); k_ = int(.03*SR); z = np.zeros(j-i); z[:k_] = np.linspace(1, 0, k_); MU[i:j] *= z[:, None]; FX[i:j] *= z[:, None]      # nothing at all, then it
print('voices too low:', bad); X = MU+FX+V; X[-int(.6*SR):] *= np.linspace(1, 0, int(.6*SR))[:, None]; X = sosfilt(butter(2, 26, 'highpass', fs=SR, output='sos'), X, 0).astype('<f4'); X.tofile(OUT+'.f32'); I = ['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', OUT+'.f32']; L = float([l for l in subprocess.run(['ffmpeg', *I, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('\n') if 'I:' in l][-1].split()[1]); g = -8.2-L; print('loudness', L, 'gain', round(g, 1))
subprocess.run(['ffmpeg', '-y', '-v', 'error', *I, '-af', f'volume={g}dB,aresample=192000,alimiter=limit=.86:attack=2:release=60:level=0,aresample=48000', '-c:a', 'pcm_s16le', OUT], check=True); os.remove(OUT+'.f32')
