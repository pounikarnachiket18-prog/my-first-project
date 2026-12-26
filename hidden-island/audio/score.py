"""Original score, written for the picture and played by FluidR3 GM (MIT licence, apt fluid-soundfont-gm). One tune, the captain's theme: D . F | A . G | Bb A G | A.
usage: score.py film|hut <video with effects> <out video>      (music sits under the recorded effects and steps back when they are loud)"""
import sys, os, subprocess, tempfile, numpy as np, mido
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'; what, vid, out = sys.argv[1:4]
END = float(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=duration', '-of', 'csv=p=0', vid], capture_output=True, text=True).stdout); N = int(END*SR); T = np.arange(N)/SR; rnd = np.random.RandomState(3)
_n = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def P(s): return 12*(int(s[-1])+1)+_n[s[0]]+s.count('#')-s[1:].count('b') if isinstance(s, str) else s
class Part:
    all = []
    def __init__(s, prog, db, pan=0., drum=False, env=None, lo=None, hi=None, wet=.35): s.g = prog; s.db = db; s.pan = pan; s.drum = drum; s.env = env; s.lo = lo; s.hi = hi; s.wet = wet; s.n = []; Part.all.append(s)
    def __call__(s, t, p, d, v=90, hum=.008):
        for q in (p if isinstance(p, (list, tuple)) else [p]): s.n.append((max(0, t+rnd.uniform(-hum, hum)), P(q), d, int(np.clip(v+rnd.randint(-4, 5), 1, 127))))
        return s
    def line(s, t, beat, notes, v=95, leg=1.03, tr=0):
        for b, d, p in notes: s(t+b*beat, P(p)+tr, d*beat*leg, v)
    def audio(s, k):
        m = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); m.tracks.append(tr); ch = 9 if s.drum else 0; tr.append(mido.MetaMessage('set_tempo', tempo=500000)); tr.append(mido.Message('program_change', channel=ch, program=s.g)); E = sorted([(t, 1, p, v) for t, p, d, v in s.n]+[(t+d, 0, p, 0) for t, p, d, v in s.n]); c = 0
        for t, on, p, v in E: x = int(t*960); tr.append(mido.Message('note_on' if on else 'note_off', channel=ch, note=p, velocity=v, time=x-c)); c = x
        f = f'{tmp}/{k}'; m.save(f+'.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', '.5', '-r', str(SR), '-O', 's16', '-F', f+'.wav', SF, f+'.mid'], capture_output=True); a = np.frombuffer(open(f+'.wav', 'rb').read()[44:], '<i2').reshape(-1, 2)/32768.; r = np.zeros((N, 2)); n = min(N, len(a)); r[:n] = a[:n]
        for c_, kind in ((s.lo, 'highpass'), (s.hi, 'lowpass')):
            if c_: r = sosfilt(butter(2, c_, kind, fs=SR, output='sos'), r, 0)
        w = SR//10; l = np.sqrt((r[:N//w*w].reshape(-1, w, 2)**2).mean((1, 2))); r *= 10**(s.db/20)/(np.percentile(l[l > 1e-4], 92)+1e-9)      # db = level of its loud passages
        if s.env: r *= np.interp(T, *zip(*s.env))[:, None]
        return r*np.array([min(1, 1-s.pan), min(1, 1+s.pan)])
def boom(at, db, f0=62, f1=30, d=1.8, hiss=.12):      # a deep hit under the drums
    n = int(d*SR); t = np.arange(n)/SR; a = np.sin(2*np.pi*(f1*t+(f0-f1)*.09*(1-np.exp(-t/.09))))*np.exp(-t/(d*.28))+hiss*sosfilt(butter(2, 900, 'lowpass', fs=SR, output='sos'), rnd.randn(n))*np.exp(-t/.09); i = int(at*SR); j = min(N, i+n)
    if i < N: SYN[i:j] += (a[:j-i]*10**(db/20)*np.minimum(1, t[:j-i]/.002))[:, None]
def riser(a, b, db):      # air pulled in, cut dead at b
    n = int((b-a)*SR); u = np.linspace(0, 1, n); x = rnd.randn(n, 2); x = sosfilt(butter(2, [300, 2600], 'bandpass', fs=SR, output='sos'), x, 0); i = int(a*SR); j = min(N, i+n); SYN[i:j] += (x*(u**3)[:, None]*10**(db/20))[:j-i]
SYN = np.zeros((N, 2)); DRY = []
THEME = [(0, 3, 'D4'), (3, 1, 'F4'), (4, 3, 'A4'), (7, 1, 'G4'), (8, 2, 'Bb4'), (10, 1, 'A4'), (11, 1, 'G4'), (12, 4, 'A4')]
BRIGHT = [(0, 3, 'D4'), (3, 1, 'F#4'), (4, 3, 'A4'), (7, 1, 'G4'), (8, 2, 'B4'), (10, 1, 'A4'), (11, 1, 'F#4'), (12, 4, 'A4')]
def film():
    # ---------------------------------------------------------- the storm, 0 to 18.95 (cut to black): 7/8 bars never let the ear settle
    e = 18.93/104; low = Part(48, -21, -.1, hi=3500); cel = Part(42, -22, -.25); vio = Part(48, -23, .25, lo=200); piz = Part(45, -26, .15); bs = Part(43, -22, .1); hn = Part(60, -18.5, -.2, wet=.5); tb = Part(57, -19.5, .2); br = Part(61, -20, 0); ch = Part(52, -21, 0, wet=.6, env=[(0, 0), (5, .4), (9.5, .8), (18.9, 1.15), (19, .6), (22, .3), (31, .5), (END, 1)]); tk = Part(116, -17, 0); tm = Part(47, -20, -.1); cy = Part(0, -24, 0, drum=True)
    roots = ['D2']*4+['Bb1']*3+['G1']*3+['A1']*3; q = 0
    for bar in range(13):
        r = P(roots[bar]); t0 = bar*8*e; mn = {'D2': 'D3 F3 A3', 'Bb1': 'Bb2 D3 F3', 'G1': 'G2 Bb2 D3', 'A1': 'A2 C#3 E3'}[roots[bar]].split(); pat = [r+12, r+12, P(mn[2]), r+12, P(mn[1])+0, r+12, P(mn[2]), r+24]
        for i, p in enumerate(pat): ac = i in (0, 3, 6); low(t0+i*e, p, e*.7, 112 if ac else 80); cel(t0+i*e, [p, p-12], e*.6, 115 if ac else 82); bar >= 3 and vio(t0+i*e, p+24, e*.6, 105 if ac else 74); piz(t0+i*e, p+12, e*.5, 110 if ac else 75)
        for i in (0, 3, 6): bs(t0+i*e, r, e*2.2, 110); tk(t0+i*e, 45 if i else 38, 1.2, 122 if i == 0 else 100); (bar >= 5) and tm(t0+i*e, r+12, .8, 110)
        if bar >= 8: [tk(t0+i*e, 52, .4, 70+4*i) for i in (1, 2, 4, 5, 7)]
        ch(t0, [P(x)+12 for x in mn], 8*e*1.02, 90)
        if bar in (0, 4, 7, 10): cy(t0, 49, 3, 100); boom(t0, -13)
    hn.line(4*8*e, 2*e, [(b, d, p) for b, d, p in THEME], 112); hn.line(8*8*e, 2*e, THEME, 118); tb.line(8*8*e, 2*e, THEME, 108, tr=-12); br(12*8*e, ['A3', 'C#4', 'E4', 'A4'], 8*e, 118); vio(12*8*e, ['A5', 'E5'], 8*e, 110); riser(16.6, 18.93, -15)
    [tm(17.0+i*.075, 'A2', .1, 60+2*i) for i in range(25)]; boom(18.93, -8, 70, 26, 3.2); tk(18.93, 36, 2, 127); cy(18.93, 52, 4, 90); DRY.append((18.98, 19.6))
    # ---------------------------------------------------------- fog, 20 to 31.6: two notes that do not agree, and the theme asked as a question
    dr = Part(43, -30, 0, env=[(19, 0), (22, 1), (30, 1), (32, 0), (53, 0), (57, .9), (END, 1.3)]); dr(20, ['D2', 'A2'], 12, 70); hi = Part(44, -34, .2, lo=400, env=[(19.5, 0), (23.5, .7), (31.5, 1.2), (31.7, 0), (72, 0), (74.5, .8), (75.3, 1.6), (75.45, .25), (END, 1.5)]); hi(20, ['A5', 'Bb5'], 11.6, 70)
    pn = Part(0, -27, .1, wet=.7); [pn(t, p, 3.5, v) for t, p, v in ((21.0, 'D5', 62), (22.3, 'A4', 55), (23.9, 'Bb4', 64), (24.0, 'D2', 60), (26.2, 'E5', 60), (28.1, 'F5', 66), (28.2, 'Bb1', 62), (29.6, 'E5', 56), (30.6, 'A4', 60))]
    solo = Part(42, -24.5, -.15, wet=.6); solo.line(24.0, .92, [(0, 3, 'D3'), (3, 1, 'F3'), (4, 2.4, 'A3'), (6.4, 1.6, 'G#3')], 88)
    # ---------------------------------------------------------- the island, 31.6 to 53: the sun comes through and the tune turns major
    b = 6.5/8; st = Part(48, -20, 0, wet=.5, env=[(31.5, 0), (31.7, .15), (37, .95), (38.1, 1.1), (43.1, .75), (43.6, .3), (48.3, .45), (48.7, 1.1), (52.5, .9), (54.5, 0)]); vb = Part(49, -22, .2, wet=.5, env=st.env); bl = Part(43, -24, 0, env=st.env); hp = Part(46, -25, .35, wet=.5); fl = Part(73, -25, .25, wet=.5); h2 = Part(60, -19.5, -.25, wet=.5); c2 = Part(52, -23, 0, wet=.6, env=[(36, 0), (38.1, .9), (43, .5), (43.5, 0), (48.5, .3), (48.8, 1.1), (53.5, 0)]); gl = Part(9, -31, .3, wet=.6)
    H = [('D', 31.65, 1.62, 'D3 A3 D4 F#4'), ('G/D', 33.27, 1.63, 'D3 B3 D4 G4'), ('Bm', 34.9, 1.62, 'B2 B3 D4 F#4'), ('A', 36.52, 1.6, 'A2 A3 C#4 E4'), ('D', 38.13, 1.25, 'D3 A3 D4 F#4'), ('A', 39.38, 1.25, 'C#3 A3 E4 A4'), ('G', 40.63, 1.25, 'B2 B3 D4 G4'), ('A', 41.88, 1.25, 'A2 A3 C#4 E4'), ('G', 43.13, 2.75, 'G2 B3 D4 F#4'), ('Em', 45.88, 2.75, 'E3 B3 E4 G4'), ('D', 48.63, 1.05, 'D3 A3 D4 F#4'), ('Bb', 49.68, 1.05, 'Bb2 Bb3 D4 F4'), ('C', 50.73, 1.05, 'C3 G3 C4 E4'), ('D', 51.78, 2.2, 'D3 A3 D4 F#4')]
    for k, t, d, c in H:
        c = [P(x) for x in c.split()]; st(t, c[1:], d*1.05, 96); vb(t, [x+12 for x in c[2:]], d*1.05, 92); bl(t, [c[0], c[0]-12], d*1.05, 95); c2(t, c[1:], d*1.05, 95); m = 10 if d > 2 else 5
        [hp(t+i*d/m, sorted(c+[x+12 for x in c])[i % 8], 1.6, 78) for i in range(m)]
    h2.line(38.13, .3125, BRIGHT, 116); vb.line(38.13, .3125, BRIGHT, 116, tr=12); h2(48.63, 'D4', .9, 118); h2(49.68, 'F4', .9, 118); h2(50.73, 'G4', .9, 118); h2(51.78, 'A4', 2, 120); vb(48.63, 'A5', 1, 112); vb(49.68, 'Bb5', 1, 112); vb(50.73, 'C6', 1, 114); vb(51.78, 'D6', 2, 116); cy(38.13, 49, 4, 84); cy(48.63, 49, 4, 92); [tm(47.9+i*.07, 'A2', .1, 50+5*i) for i in range(10)]; tm(48.63, 'D2', 1.5, 118); tm(38.13, 'D2', 1.5, 108); boom(48.63, -17); [cy(36.6+i*.1, 51, .3, 30+3*i) for i in range(15)]
    [fl(43.5+a, p, d, 84) for a, p, d in ((0, 'D5', .9), (.95, 'F#5', .3), (1.3, 'A5', 1.0), (2.75, 'B5', .6), (3.4, 'A5', .3), (3.75, 'G5', 1.2))]; [gl(43.4+i*.44, p, 1, 70) for i, p in enumerate('B5 D6 F#6 D6 B5 G5 E6 B5 G6 E6 B5'.split())]
    # ---------------------------------------------------------- rowing in, 53 to 66: one low pulse to every pull of the oars; the major third is gone again
    pu = Part(43, -23, 0, env=[(53, 0), (55, 1), (END, 1)]); mid = Part(48, -27, .1, wet=.5, env=[(53, 0), (57, 1), (66, 1), (72, .8), (77, .8), (END, 1.5)])
    for i, r in enumerate(['D2', 'D2', 'Bb1', 'G1', 'A1']): t = 53.1+2.3*i; pu(t, r, 1.6, 95); pu(t+1.15, r, .5, 60); dr(t, P(r)+12, 2.4, 72); mid(t, {'D2': ['D3', 'F3', 'A3'], 'Bb1': ['D3', 'F3', 'Bb3'], 'G1': ['D3', 'G3', 'Bb3'], 'A1': ['C#3', 'E3', 'A3']}[r], 2.4, 78)
    solo.line(53.1, .575, [(b_, d, p) for b_, d, p in THEME]+[(16, 2, 'A3')], 96, tr=-12); hp(57.9, 'D4', 2, 70); hp(60.2, 'Bb3', 2, 70); hp(62.6, 'E4', 2, 70)
    pu(64.72, 'D2', 2.5, 118); tk(64.72, 38, 2, 88); boom(64.74, -19)
    # ---------------------------------------------------------- the beach, 66.3 to 82: steps on tiptoe, held breath, the mark
    for i in range(12): t = 66.55+i*.58; piz(t, ('D3', 'A3', 'F3', 'A3', 'D3', 'Bb3', 'F3', 'Bb3', 'C#3', 'A3', 'E3', 'A3')[i], .4, 78 if i % 4 == 0 else 58)
    mid(68.6, ['D3', 'F3'], 4.4, 74); pn(70.5, 'F5', 3, 56); pn(71.7, 'E5', 3, 56); hi(72.2, ['C#6', 'D6'], 3.2, 88); pn(73.1, 'D2', 4, 74); riser(73.6, 75.28, -25); tk(75.3, 38, 2, 104); boom(75.3, -15); pn(75.32, ['D1', 'Eb1'], 5, 84)
    dr(76.0, ['D2', 'Ab2'], 6, 80); bell = Part(14, -29, 0, wet=.8); bell(77.5, 'D4', 4, 80); bell(80.0, 'Ab3', 3, 78); hi(77.4, ['Eb6', 'D6'], 4.6, 80); ch(77.6, ['D3', 'Ab3', 'D4'], 4.4, 76); mid(77.6, ['D3', 'Eb3', 'Ab3'], 4.4, 80); ch(79.4, ['Eb4', 'A4'], 2.6, 84); riser(79.4, END-.05, -21); [tk(t, 38, 1, v) for t, v in ((78.3, 60), (78.55, 48), (79.7, 70), (79.95, 54), (81.0, 84), (81.25, 64))]
def hut():      # the door 0 | the captain 5.6 | the note 9.3 | the diary 12.1, cover falls 15.45, candle out 17.45 | card 17.8, words 19.73
    dr = Part(43, -26, 0, env=[(0, 0), (2, 1), (17.42, 1.3), (17.47, 0), (END, 0)]); dr(0, ['D2', 'Ab2'], 9, 80); dr(9, ['D2', 'A2'], 8.6, 85); hi = Part(44, -31, .2, lo=400, env=[(0, 0), (4, .7), (5.5, 1.6), (5.62, 0), (8, .3), (14, .6), (17.42, 2.0), (17.47, 0), (END, 0)]); hi(.3, ['Eb6', 'D6', 'A5'], 5.4, 85); hi(7, ['A5', 'Bb5'], 10.5, 80); riser(3.8, 5.58, -19)
    bell = Part(14, -28, 0, wet=.8); bell(.9, 'D3', 5, 80); pn = Part(0, -24, 0, wet=.7); pn(2.5, ['D1', 'Eb1'], 3, 74)
    br = Part(61, -15, 0, wet=.5); br(5.6, ['D3', 'Eb3', 'A3', 'Bb3', 'E4'], 1.5, 124); stg = Part(48, -17, 0, wet=.5); stg(5.6, ['C#5', 'D5', 'Eb5', 'G#5', 'A5'], 1.7, 125); tk = Part(116, -14, 0); tk(5.6, 36, 2.5, 126); boom(5.6, -8, 75, 27, 3); cy = Part(0, -22, 0, drum=True); cy(5.6, 52, 4, 105)
    mb = Part(10, -23, .15, wet=.8, env=[(0, 1), (17.43, 1), (17.46, 0), (END, 0)]); mb.line(8.3, .56, [(b, 1.8, p) for b, d, p in THEME], 88, tr=24); mb.line(8.3, .56, [(0, 2, 'D4'), (4, 2, 'F4'), (8, 2, 'G4'), (12, 2, 'C#4')], 60, tr=12)      # the captain's own tune, from a toy
    ch = Part(52, -20, 0, wet=.6, env=[(0, 0), (9, 0), (13, .5), (17.42, 1.5), (17.47, 0), (END, 0)]); ch(9, ['D3', 'A3', 'D4'], 3.2, 85); ch(12.1, ['Bb2', 'F3', 'D4'], 1.8, 88); ch(13.8, ['G2', 'D4', 'G4', 'Bb4'], 1.7, 95); ch(15.45, ['A2', 'E4', 'A4', 'Bb4'], 2, 110)
    lo = Part(48, -21, -.1, env=ch.env); lo(12.1, ['D3', 'F3', 'Bb3'], 1.8, 85); lo(13.8, ['D3', 'G3', 'Bb3'], 1.7, 95); lo(15.45, ['C#3', 'E3', 'Bb3', 'Eb4'], 2, 115); tm = Part(47, -20, 0, env=[(0, 1), (17.42, 1), (17.46, 0), (17.7, 0), (17.72, 1), (END, 1)]); [tm(15.5+i*.08, 'D2', .1, 38+3*i) for i in range(24)]; tk(15.45, 38, 1.5, 104); riser(15.0, 17.43, -15); DRY.append((17.44, 17.9))
    for t in (.35, .8, 1.0, 1.2, 1.55): tk(17.8+t, 38, .5, 112); boom(17.8+t, -17, 60, 34, .5)
    boom(19.73, -7, 75, 26, 3); tk(19.73, 36, 2, 127); cy(19.73, 49, 3, 110); br(19.73, ['D2', 'A2', 'D3', 'F3', 'A3', 'D4'], 1.2, 124); stg(19.73, ['D4', 'F4', 'A4', 'D5'], 1.2, 118); ch2 = Part(52, -19, 0, wet=.6); ch2(19.73, ['D3', 'A3', 'D4', 'F4'], 1.3, 118)
with tempfile.TemporaryDirectory() as tmp:
    dict(film=film, hut=hut)[what]()
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as X: A = list(X.map(lambda k: Part.all[k].audio(k), range(len(Part.all))))
    n = int(2.6*SR); t = np.arange(n)/SR; ir = np.random.RandomState(1).randn(n, 2)*np.exp(-t/.52)[:, None]*np.minimum(1, t/.018)[:, None]; ir = sosfilt(butter(1, [180, 4800], 'bandpass', fs=SR, output='sos'), ir, 0); ir /= np.sqrt((ir**2).sum(0)); send = sum(a*p.wet for a, p in zip(A, Part.all))+SYN*.15; wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
    g = np.ones(N)      # a written silence takes the tail away too
    for a, b in DRY: g *= np.interp(T, [a, a+.04, b, b+.5], [1, .04, .04, 1])
    m = (sum(A)+SYN+wet*.9)*g[:, None]
    fx = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', vid, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float); fx = np.pad(fx, ((0, max(0, N-len(fx))), (0, 0)))[:N]
    lv = lambda a, w=.15: np.interp(T, np.arange(N//480)/100, np.sqrt(np.convolve((a[:N//480*480]**2).mean(1).reshape(-1, 480).mean(1), np.ones(int(w*100))/int(w*100), 'same')))
    M = float(os.environ.get('MUSIC', '0')); RIDE = dict(film=[(0, -4), (9, -5), (18.7, -4.5), (19, -2), (31, -1), (38, -3), (53, -2.5), (66, 0), (70, 3), (75, 1), (75.3, -3), (77.4, -5), (END, -4)], hut=[(0, -1), (5.5, -2), (8, -1), (15, -3), (END, -2)])[what]; m *= 10**((M+np.interp(T, *zip(*RIDE)))/20)[:, None]; f = lv(fx); du = 1-.42*np.clip((f/(lv(m)+1e-4)-.9)/1.6, 0, 1); du = np.convolve(du[::480], np.ones(24)/24, 'same'); du = np.interp(T, np.arange(len(du))/100, du); du[:2*SR//10] = du[2*SR//10]
    m *= du[:, None]*np.minimum(1, (END-T)/.35)[:, None]; mix = fx*10**(float(os.environ.get('FX', '-3'))/20)+m
    d = lambda a: np.round(20*np.log10(np.sqrt((a[:int(END)*SR]**2).reshape(int(END), -1).mean(1))+1e-5)).astype(int); print('music  ', *d(m)); print('effects', *d(fx)-3)
    w = out+'.f32'; mix.astype('<f4').tofile(w); I = ['ffmpeg', '-y', '-v', 'info', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', w]; L = float([x for x in subprocess.run(I+['-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('\n') if 'I:' in x][-1].split()[1]); g = -15.5-L; print('measured', L, 'gain', round(g, 1))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', vid]+I[4:]+['-filter_complex', f'[1:a]volume={g}dB,aresample=192000,alimiter=limit=.72:attack=3:release=80:level=0,aresample=48000[a]', '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', out], check=True); os.remove(w)
