"""The trailer's sound: the film's own effects follow every shot, the trailer's music, low blows under the cuts, and the four voices on top. mix.py <scratch with snd*/dl> <effects of the film .npy (audio/mix.py FXOUT=)> <music .f32> <out.wav>"""
import sys, os, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../audio')
import edl, reel
from scipy.signal import butter, sosfilt
S, FXF, MUF, OUT = sys.argv[1:5]; SR = 48000; N = int(edl.END*SR); db = lambda x: 10**(x/20); film = np.load(FXF, mmap_mode='r'); FX = np.zeros((N, 2)); V = np.zeros((N, 2)); A = edl.at
def dec(p, *f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, *f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def fade(a, i, o): e = np.minimum(1, np.minimum(np.arange(len(a))/(i*SR+1), np.arange(len(a))[::-1]/(o*SR+1))); return a*np.sin(e*np.pi/2)[:, None]
def lay(B, a, t): i = int(t*SR); j = min(N, i+len(a)); B[i:j] += a[:j-i]
rms = lambda a: np.sqrt((a**2).mean()+1e-12); LOUD = dict(calm=-24, sunset=-27, evening=-27, golden=-27, eyes=-24, camp=-26, found=-24, passes=-19, drone=-25, mark=-28, island=-24, bigisle=-24, tracks=-25, prints=-25, slow=-23, whole=-22)
for i, k, w, st, _, o in edl.CUT:
    if k != 'clip': continue
    d = edl.LEN[i]; t = reel.AT[w]+st; a = np.array(film[int((t-.04)*SR):int((t+d+.10)*SR)], float); g = np.clip(db(LOUD.get(i, -18))/rms(a), .3, 5); a = a*g; m = abs(a); a = np.where(m > .4, np.sign(a)*(.4+.35*np.tanh((m-.4)/.35)), a); lay(FX, fade(a, .04 if 'fi' not in o else .3, .10 if 'fo' not in o else .35), max(0, A(i)-.04))
C = {}
def c(k, at, rec, d, lev, fi=.02, fo=.3, lo=None, hi=None):
    C.setdefault(k, None); C[k] = dec(f'{S}/snd{k}.mp3') if C[k] is None else C[k]; a = C[k][int(rec*SR):int((rec+d)*SR)]
    for f, y in ((lo, 'highpass'), (hi, 'lowpass')): a = sosfilt(butter(2, f, y, fs=SR, output='sos'), a, 0) if f else a
    r = np.sqrt((a[:len(a)//4800*4800].reshape(-1, 4800, 2)**2).mean((1, 2))).max(); lay(FX, fade(a*db(lev)/r, fi, fo), at)
def whoosh(t, d=.5, lev=-19):      # ends on the cut
    n = int(d*SR); u = np.linspace(0, 1, n); r = np.random.RandomState(int(t*100)); x = r.randn(n, 2); a = sosfilt(butter(2, [250, 1400], 'bandpass', fs=SR, output='sos'), x, 0)*(1-u)[:, None]+sosfilt(butter(2, [900, 6000], 'bandpass', fs=SR, output='sos'), x, 0)*u[:, None]; a *= (u**2.4*np.minimum(1, (1-u)/.06))[:, None]; lay(FX, a*db(lev)/rms(a), max(0, t-d+.03))
def thud(t, lev=-12, f=52):
    n = int(.9*SR); x = np.arange(n)/SR; lay(FX, (np.sin(2*np.pi*(f*x+30*.05*(1-np.exp(-x/.05))))*np.exp(-x/.22)*db(lev)*np.minimum(1, x/.002))[:, None]*np.ones((1, 2)), t)
HARD = 'birth advance ots fight cargo cannon pound drag climbs faces rise lip hit snap strike w_run chase flood valley escape pitfall climbout dash horror gone farhut skull jump rears'.split()
for k in HARD: thud(A(k), -13); whoosh(A(k), .28, -23)
for k in ('c_ship', 'c_storm', 'c_isle', 'c_before', 'c_back', 'title', 'end'): whoosh(A(k), .9, -18)
c('2/dl/thunder', A('birth'), 0, 2.6, -17); c('2/dl/thunder', A('c_storm'), 0, 2.2, -19); c('2/dl/crash', A('hit')+.02, 0, 2.6, -10, fo=.8); c('6/dl/growl', A('rears')+.5, 4.6, 1.6, -13, .1, .4); c('6/dl/growl', A('jump'), 4.6, .55, -7, .005, .08); c('6/dl/scream', A('jump')+.02, 0, .52, -13, .01, .08); c('5/dl/sting', A('skull'), 0, .6, -15, .005, .1); c('5/dl/door', A('dark2')+.05, .3, 1.35, -15, .05, .6); c('6/dl/troll', A('valley')+.05, .05, 1.0, -14, .02, .3, 24, 160); c('6/dl/fire', A('camp'), 5, 2.4, -25, .3, .3)
MU = np.fromfile(MUF, '<f4').reshape(-1, 2)[:N].astype(float); MU = np.pad(MU, ((0, N-len(MU)), (0, 0))); k = SR//4; p = np.sqrt((MU[:N//k*k].reshape(-1, k, 2)**2).mean((1, 2))+1e-12); MU *= db(-10.5)/np.percentile(p, 90); q = np.interp(np.arange(N)/SR, [0, 3.2, 3.4, 14.4, 14.6, edl.END], [0, 0, 4, 4, 0, 0]); MU *= db(q)[:, None]; m = abs(MU); MU = np.where(m > .55, np.sign(MU)*(.55+.3*np.tanh((m-.55)/.3)), MU)
BIG = [(0, 1), (13.5, 1), (14.6, 3), (16.6, 1.5), (22.4, 2.5), (25, 3.5), (40.6, 3.5), (41, 1), (43.6, 1), (43.7, 4), (46.2, 4), (46.4, 0), (53.3, 0), (53.4, 3), (61, 2.5), (61.4, 0), (64.8, 0), (64.9, 3), (67.2, 1), (75.4, 1.5), (77.6, 4), (92, 4), (92.2, 3), (100, 3.5), (100.2, 0), (109.7, 0), (109.8, 4), (114.4, 4), (114.9, 0), (117.7, 0), (117.8, 3), (edl.END, 3)]; MU *= db(np.interp(np.arange(N)/SR, *zip(*BIG)))[:, None];      # the big scenes play big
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
RIDE = [(0, 1), (3.1, 1), (3.4, -3.30), (11, -2.75), (13.6, -1.38), (14.5, 0), (16.6, 0), (17, -2.20), (22, -0.55), (25, 0), (40.5, 0), (41, -3.30), (43.4, -2.75), (43.65, 1.5), (46, 1.5), (46.4, -2.75), (53.2, -2.20), (53.4, 0), (61, 0), (61.5, -2.75), (64.7, -1.65), (64.9, 0), (67.3, 0), (67.6, -3.85), (75, -2.20), (77.5, -0.55), (77.6, 1), (89.6, 0), (89.7, 1), (91.9, 0), (92.1, -1.65), (98, .5), (100.2, -2.20), (106, -2.75), (107.7, -2.20), (109.7, 0), (109.8, 2), (114.4, 1), (114.9, -2.75), (117.7, -2.75), (117.8, 3), (118.4, 0), (118.95, 0), (edl.END, 0)]; r = db(np.interp(np.arange(N)/SR, *zip(*RIDE)))[:, None]; MU *= r; FX *= r; V *= r**.45*1.18      # quiet makes loud
for t, w in ((A('hit'), .16), (A('skull'), .30), (A('jump'), .42)): i, j = int((t-w)*SR), int((t-.012)*SR); k_ = int(.03*SR); z = np.zeros(j-i); z[:k_] = np.linspace(1, 0, k_); MU[i:j] *= z[:, None]; FX[i:j] *= z[:, None]      # nothing at all, then it
print('voices too low:', bad); X = MU+FX+V; X[-int(.6*SR):] *= np.linspace(1, 0, int(.6*SR))[:, None]; X = sosfilt(butter(2, 26, 'highpass', fs=SR, output='sos'), X, 0).astype('<f4'); X.tofile(OUT+'.f32'); I = ['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', OUT+'.f32']; L = float([l for l in subprocess.run(['ffmpeg', *I, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('\n') if 'I:' in l][-1].split()[1]); g = -10.8-L; print('loudness', L, 'gain', round(g, 1))
subprocess.run(['ffmpeg', '-y', '-v', 'error', *I, '-af', f'volume={g}dB,aresample=192000,alimiter=limit=.86:attack=2:release=60:level=0,aresample=48000', '-c:a', 'pcm_s16le', OUT], check=True); os.remove(OUT+'.f32')
