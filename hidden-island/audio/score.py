"""Original score, written for the picture and played by FluidR3 GM (MIT licence, apt fluid-soundfont-gm). One tune, the captain's theme: D . F | A . G | Bb A G | A.
usage: score.py film|journey|hut <video with effects> <out video>      (music sits under the recorded effects and steps back when they are loud)"""
import sys, os, subprocess, tempfile, numpy as np, mido
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'; what, vid, out = sys.argv[1:4]
END = float(vid) if what.startswith('blk:') else float(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=duration', '-of', 'csv=p=0', vid], capture_output=True, text=True).stdout); N = int(END*SR); T = np.arange(N)/SR; rnd = np.random.RandomState(3)
_n = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
MAP = None      # pieces of an older score laid on a new timeline: [(from, to, offset), ...]
def mp(t, strict=True):
    if not MAP: return t
    w = [o for a, b, o in MAP if a-.02 <= t < b]
    if w: return t+w[-1]
    return None if strict else t+(MAP[0][2] if t < MAP[0][0] else MAP[-1][2])
def menv(e): return sorted((mp(t, False), v) for t, v in e) if e and MAP else e
def P(s): return 12*(int(s[-1])+1)+_n[s[0]]+s.count('#')-s[1:].count('b') if isinstance(s, str) else s
class Part:
    all = []
    def __init__(s, prog, db, pan=0., drum=False, env=None, lo=None, hi=None, wet=.35): s.g = prog; s.db = db; s.pan = pan; s.drum = drum; s.map = MAP; s.env = menv(env); s.lo = lo; s.hi = hi; s.wet = wet; s.n = []; Part.all.append(s)
    def __call__(s, t, p, d, v=90, hum=.008):
        t = mp(t)
        if t is None: return s
        for q in (p if isinstance(p, (list, tuple)) else [p]): s.n.append((max(0, t+rnd.uniform(-hum, hum)), P(q), d, int(np.clip(v+rnd.randint(-4, 5), 1, 127))))
        return s
    def line(s, t, beat, notes, v=95, leg=1.03, tr=0):
        for b, d, p in notes: s(t+b*beat, P(p)+tr, d*beat*leg, v)
    def audio(s, k):
        s.n = [n for n in s.n if n[0] < END-.02]
        if not s.n: return np.zeros((N, 2))
        m = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); m.tracks.append(tr); ch = 9 if s.drum else 0; tr.append(mido.MetaMessage('set_tempo', tempo=500000)); tr.append(mido.Message('program_change', channel=ch, program=s.g)); E = sorted([(t, 1, p, v) for t, p, d, v in s.n]+[(t+d, 0, p, 0) for t, p, d, v in s.n]); c = 0
        for t, on, p, v in E: x = int(t*960); tr.append(mido.Message('note_on' if on else 'note_off', channel=ch, note=p, velocity=v, time=x-c)); c = x
        f = f'{tmp}/{k}'; m.save(f+'.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', '.5', '-r', str(SR), '-O', 's16', '-F', f+'.wav', SF, f+'.mid'], capture_output=True); a = np.frombuffer(open(f+'.wav', 'rb').read()[44:], '<i2').reshape(-1, 2)/32768.; r = np.zeros((N, 2)); n = min(N, len(a)); r[:n] = a[:n]
        for c_, kind in ((s.lo, 'highpass'), (s.hi, 'lowpass')):
            if c_: r = sosfilt(butter(2, c_, kind, fs=SR, output='sos'), r, 0)
        w = SR//10; l = np.sqrt((r[:N//w*w].reshape(-1, w, 2)**2).mean((1, 2))); r *= 10**(s.db/20)/((np.percentile(l[l > 1e-4], 92) if (l > 1e-4).any() else 1)+1e-9)      # db = level of its loud passages
        if s.env: r *= np.interp(T, *zip(*s.env))[:, None]
        return r*np.array([min(1, 1-s.pan), min(1, 1+s.pan)])
def boom(at, db, f0=62, f1=30, d=1.8, hiss=.12):      # a deep hit under the drums
    at = mp(at)
    if at is None: return
    n = int(d*SR); t = np.arange(n)/SR; a = np.sin(2*np.pi*(f1*t+(f0-f1)*.09*(1-np.exp(-t/.09))))*np.exp(-t/(d*.28))+hiss*sosfilt(butter(2, 900, 'lowpass', fs=SR, output='sos'), rnd.randn(n))*np.exp(-t/.09); i = int(at*SR); j = min(N, i+n)
    if i < N: SYN[i:j] += (a[:j-i]*10**(db/20)*np.minimum(1, t[:j-i]/.002))[:, None]
def riser(a, b, db):      # air pulled in, cut dead at b
    b_ = mp(b-.03)
    if b_ is None: return
    a, b = max(0, b_+.03-(b-a)), b_+.03
    n = int((b-a)*SR); u = np.linspace(0, 1, n); x = rnd.randn(n, 2); x = sosfilt(butter(2, [300, 2600], 'bandpass', fs=SR, output='sos'), x, 0); i = int(a*SR); j = min(N, i+n); SYN[i:j] += (x*(u**3)[:, None]*10**(db/20))[:j-i]
def braam(at, d, root, db, open_=1.):      # the great low horn: detuned saws driven hard, the filter opening and closing like a jaw
    at = mp(at)
    if at is None: return
    n = int(d*SR); t = np.arange(n)/SR; f = 440*2**((P(root)-69)/12); k = np.zeros((n, 2)); u = np.minimum(1, t/.05)*np.exp(-np.maximum(0, t-d*.3)/(d*.2))*np.minimum(1, (d-t)/.08)
    for m, a in ((1, 1.), (2, .8), (3, .45), (4, .4)):
        for c in range(6): h = f*m*2**((c-2.5)*.055/12)*(1-.012*np.exp(-t/.06)); k[:, c % 2] += a*(2*((np.cumsum(h)/SR+rnd.rand()) % 1)-1)
    dark, lit = (sosfilt(butter(2, c, 'lowpass', fs=SR, output='sos'), k, 0) for c in (320, 1900)); w = (u**1.5*open_)[:, None]; x = np.tanh((dark*(1-w)+lit*w)*.55)*u[:, None]; x = sosfilt(butter(2, 34, 'highpass', fs=SR, output='sos'), x, 0); i = int(at*SR); j = min(N, i+n)
    if i < N: SYN[i:j] += x[:j-i]*10**(db/20)
def swell(a, b, lo, hi, p=2.2): return [(a+(b-a)*u, lo+(hi-lo)*u**p) for u in np.linspace(0, 1, 9)]      # a crescendo for an envelope
SYN = np.zeros((N, 2))
class Dry(list):
    def append(s, x):
        a = mp(x[0]); a is not None and list.append(s, (a, a+x[1]-x[0], *x[2:]))
DRY = Dry()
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
    [tm(17.0+i*.075, 'A2', .1, 60+2*i) for i in range(23)]; boom(18.93, -8, 70, 26, 3.2); tk(18.93, 36, 2, 127); cy(18.93, 52, 4, 90); DRY.append((18.74, 18.9, .012))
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
def film_big():      # the second orchestra: everything that makes it larger than the picture
    e = 18.93/104; tk = Part(116, -13.5, 0, wet=.5); lo = Part(117, -16, -.2, wet=.5); ch = Part(52, -16.5, 0, wet=.7); chl = Part(52, -18, .15, wet=.7); tp = Part(56, -18.5, .2, wet=.5); hn = Part(60, -17, -.25, wet=.5); br = Part(61, -17, 0, wet=.5); cy = Part(0, -21, 0, drum=True, wet=.5); org = Part(19, -21, 0, wet=.6); bell = Part(14, -23, 0, wet=.8); run = Part(48, -20, .3, lo=250); tm = Part(47, -17, 0, wet=.5)
    roots = ['D2']*4+['Bb1']*3+['G1']*3+['A1']*3; C = {'D2': 'D4 F4 A4 D5', 'Bb1': 'D4 F4 Bb4 D5', 'G1': 'D4 G4 Bb4 D5', 'A1': 'C#4 E4 A4 E5'}
    for bar, r in enumerate(roots):
        t0 = bar*8*e; c = [P(x) for x in C[r].split()]
        if bar in (0, 2, 4, 6, 7, 9, 10, 11, 12): braam(t0, 1.5 if bar < 10 else 1.35, r, -13 if bar < 7 else -11.5, .75+.03*bar); boom(t0, -10, 66, 28, 1.5)
        for i in (0, 3, 6):
            tk(t0+i*e, 36, 1.4, 127 if i == 0 else 108); lo(t0+i*e, 41, 1, 120 if i == 0 else 98)
            if bar >= 4: ch(t0+i*e, c, e*1.7, 122 if i == 0 else 104); chl(t0+i*e, [x-12 for x in c[:3]], e*1.7, 112)      # the choir is hammered, not held
            if bar >= 7: br(t0+i*e, [x-12 for x in c[:3]], e*1.5, 118)
        if bar >= 6: org(t0, [P(r), P(r)+12, *c[:3]], 8*e*1.02, 100)
        if bar >= 7:      # sixteenths climbing over it all
            m = sorted([x+k for x in c[:3] for k in (0, 12)]); [run(t0+i*e/2, m[(i if i < 6 else 10-i) % 6 if i < 11 else i % 6], e*.48, 92+(12 if i % 6 == 0 else 0)+bar) for i in range(16)]; [tk(t0+(i+.5)*e, 55, .3, 74+3*i) for i in range(8)]
        if bar in (2, 6, 9, 11, 12): cy(t0, 57, 3, 112)
    tp.line(8*8*e, 2*e, THEME, 122, tr=12); hn.line(8*8*e, 2*e, THEME, 124); ch.line(8*8*e, 2*e, THEME, 118, tr=12)
    braam(18.93, 4.2, 'D1', -7, 1.); boom(18.93, -5, 78, 24, 3.8); tk(18.93, 33, 3, 127); lo(18.93, 36, 3, 127); ch(18.93, ['D3', 'A3', 'D4', 'F4'], 1.3, 124); bell(18.95, 'D3', 5, 110)
    # fog: something very large breathes, twice
    braam(24.0, 3.4, 'D1', -21, .3); braam(28.15, 3.4, 'Bb0', -19, .4); fg = Part(53, -24, 0, wet=.8, env=swell(20.5, 31.4, .1, 1.3)+[(31.6, 0), (END, 0)]); fg(20.5, ['D3', 'A3'], 3.6, 90); fg(24, ['D3', 'A3', 'E4'], 4.1, 95); fg(28.1, ['Bb2', 'F3', 'A3', 'E4'], 3.4, 104); [tk(t, 34, 1.5, v) for t, v in ((24.0, 74), (26.1, 60), (28.15, 88), (29.3, 74), (30.3, 90), (30.85, 98))]
    # the island: held breath, then the whole sky
    sw = Part(48, -17, 0, wet=.5, env=[(31.6, 0)]+swell(33.2, 37.95, .1, 1.5)+[(37.97, 0), (END, 0)]); sw(33.27, ['D4', 'G4', 'B4'], 1.65, 100); sw(34.9, ['D4', 'F#4', 'B4'], 1.65, 105); sw(36.52, ['C#4', 'E4', 'A4', 'C#5', 'E5'], 1.5, 118); [tm(36.4+i*.07, 'A2', .1, min(127, 44+4*i)) for i in range(22)]; riser(35.6, 37.95, -16); DRY.append((37.95, 38.1, .012))
    G = [(38.13, 1.25, 'D2 D3 A3 D4 F#4 A4'), (39.38, 1.25, 'A1 C#3 A3 E4 A4'), (40.63, 1.25, 'G1 B2 B3 D4 G4 B4'), (41.88, 1.25, 'A1 A2 A3 E4 A4 C#5'), (48.63, 1.05, 'D2 D3 A3 D4 F#4 A4'), (49.68, 1.05, 'Bb1 Bb2 Bb3 D4 F4 Bb4'), (50.73, 1.05, 'C2 C3 G3 E4 G4 C5'), (51.78, 2.0, 'D2 D3 A3 F#4 A4 D5')]
    for t, d, c in G:
        c = c.split(); org(t, c, d*1.03, 112); ch(t, c[2:], d*1.04, 122); chl(t, [P(x)-12 for x in c[2:]], d*1.04, 112); br(t, c[1:4], d*1.02, 118); tk(t, 36, 1.6, 122); lo(t, 41, 1.2, 112); tm(t, c[0], 1.1, 120); boom(t, -13, 60, 30, 1.2); [tk(t+d*k, 48, .5, v) for k, v in ((.5, 88), (.75, 98))]
        m = sorted(P(x)+12 for x in c[2:]); w = max(8, round(d/.156)); [run(t+i*d/w, m[i % len(m)]+(12 if i % 8 > 3 else 0), d/w*.95, 98) for i in range(w)]
    for t in (38.13, 48.63, 51.78): braam(t, 2.4, 'D1', -13, .8); cy(t, 57, 4, 118); bell(t, 'D4', 4, 112)
    tp.line(38.13, .3125, BRIGHT, 122, tr=12); hn.line(38.13, .3125, BRIGHT, 124); [(tp(t, P(p)+12, d, 122), hn(t, p, d, 124)) for t, p, d in ((48.63, 'D4', 1), (49.68, 'F4', 1), (50.73, 'G4', 1), (51.78, 'A4', 2))]
    # rowing: it closes in with every pull until the keel strikes
    ev = [(52.8, 0)]+swell(53.1, 64.6, .22, 1.35, 1.6)+[(64.72, 0), (END, 0)]; ost = Part(48, -18, -.15, env=ev, hi=4000); oc = Part(42, -18, .2, env=ev); cr = Part(52, -18, 0, wet=.7, env=ev); dk = Part(116, -15, 0, env=ev, wet=.5); q = 2.3/8
    for i, (r, c) in enumerate(zip(['D3', 'D3', 'Bb2', 'G2', 'A2'], ['D3 F3 A3', 'D3 A3 F4', 'D3 Bb3 F4', 'D4 G3 Bb4', 'E4 C#4 A4'])):
        t = 53.1+2.3*i; cr(t, c.split(), 2.35, 100+4*i); dk(t, 36, 1.5, 118); dk(t+1.15, 38, 1, 98); i > 1 and [dk(t+q*k, 48, .4, 82) for k in (3, 5, 6, 7)]; [(ost(t+q*k, P(r)+(0, 0, 12, 0, 8 if r != 'A2' else 7, 7, 3 if r != 'A2' else 4, 7)[k] if r in ('D3', 'A2') else P(r)+(0, 0, 12, 0, 7, 0, 4 if r == 'Bb2' else 3, 7)[k], q*.7, 112 if k in (0, 3, 6) else 84), oc(t+q*k, P(r)-12, q*.6, 108 if k in (0, 3, 6) else 78)) for k in range(8)]
    riser(62.4, 64.6, -17); braam(64.72, 2.6, 'D1', -13, .6); tk(64.72, 34, 2, 118); boom(64.72, -11, 66, 28, 2)
    # the beach: a heart that quickens, a cluster that climbs, the blow on the mark, and the first drums of what is coming
    t = 67.; g = 1.25; bt = Part(116, -20, 0, hi=500, env=swell(67, 75.1, .35, 1.4)+[(75.2, 0), (END, 0)])
    while t < 75.0: bt(t, 36, .8, 118); bt(t+.2, 38, .6, 92); t += g; g = max(.52, g*.9)
    cl = Part(44, -21, 0, lo=300, wet=.5, env=swell(71, 75.12, .1, 1.6)+[(75.16, 0), (END, 0)]); [cl(71.2+i*.5, [x+i for x in (74, 75, 80)], .52, 105) for i in range(8)]; DRY.append((75.14, 75.27, .012))
    braam(75.3, 3.2, 'D1', -9.5, .9); boom(75.3, -7, 74, 26, 2.6); tk(75.3, 34, 2, 127); br(75.3, ['D3', 'Eb3', 'Ab3', 'A3'], 1.1, 122); bell(75.32, 'D3', 5, 104)
    ev = swell(77.4, END-.1, .3, 1.5, 1.5); o2 = Part(48, -18, 0, env=ev, hi=4200); d2 = Part(116, -15, 0, env=ev, wet=.5); c3 = Part(52, -18, 0, env=ev, wet=.7); i = 0; t = 77.4
    while t < END-.1: o2(t, [P('D3')+(0, 0, 1, 0, 6, 0, 1, 0)[i % 8]], .15, 114 if i % 3 == 0 else 84); i % 3 == 0 and d2(t, 38, .8, 112); t += .19; i += 1
    c3(77.4, ['D3', 'Ab3', 'D4'], 2.1, 104); c3(79.5, ['D3', 'Ab3', 'Eb4', 'A4'], 2.7, 116); braam(77.45, 2., 'D1', -16, .5); braam(79.5, 2.6, 'Eb1', -13, .7)
def journey():      # forest 0 | valley 6 | ridge 13 | camp 18 | the sound 26 | lantern 31 | gale 36, tree 39.5 | flood 42, slip 44, caught 45.2 | escape 48 | the sign 53, seen 56.2 | the hut 59 - 65
    pz = Part(45, -21, .1, wet=.5); wd = Part(71, -25, .25, wet=.6); hp = Part(46, -25, .35, wet=.6); st = Part(48, -18, 0, wet=.5, env=[(0, .35), (5.5, .5), (6, .35), (12.9, 1.35), (13, .9), (17.6, 1.1), (18.4, 0), (END, 0)]); hn = Part(60, -16.5, -.2, wet=.5); tp = Part(56, -19, .2, wet=.5); ch = Part(52, -17.5, 0, wet=.7); bs = Part(43, -20, 0); tk = Part(116, -14, 0, wet=.5); lo = Part(117, -16, 0, wet=.5); tm = Part(47, -18, 0, wet=.5); cy = Part(0, -22, 0, drum=True, wet=.5); br = Part(61, -17, 0, wet=.5); bell = Part(14, -23, 0, wet=.8); org = Part(19, -21, 0, wet=.6)
    # into the forest on tiptoe; an eye opens
    for i in range(18): pz(.05+i*.331, ('D3', 'A3', 'F3', 'A3', 'D3', 'Bb3', 'F3', 'Bb3', 'C#3', 'A3', 'E3', 'A3')[i % 12], .3, 88 if i % 2 == 0 else 62)
    st(0, ['D3', 'A3', 'F4'], 4, 78); st(4, ['C#3', 'A3', 'E4'], 2, 82); wd.line(.05, .662, [(0, 1.5, 'D4'), (1.5, .5, 'F4'), (2, .7, 'A4')], 84); bell(1.75, 'G#4', 3, 92); [hp(1.65+i*.06, q, 1.5, 78) for i, q in enumerate('D4 F4 G#4 B4 D5 F5 G#5'.split())]; wd.line(3.4, .662, [(0, .5, 'G#4'), (.5, .5, 'A4'), (1, 2, 'E4')], 74); braam(1.75, 2, 'D1', -22, .3); riser(4.6, 6, -20)
    # the valley: the tune at the pace of the great feet
    for t, r, c in ((6, 'D2', 'D3 A3 D4 F4'), (7.88, 'Bb1', 'Bb2 F3 D4 F4'), (9.48, 'G1', 'G2 D3 Bb3 G4'), (11.08, 'A1', 'A2 E3 C#4 A4')):
        c = c.split(); d = 1.95; st(t, c, d, 100); ch(t, c[1:], d, 108); bs(t, [r, P(r)+12], d, 108); org(t, [r, P(r)+12, c[1]], d, 88)
    for t in (6.28, 7.88, 9.48, 11.08): tk(t, 33, 2, 122); lo(t, 38, 1.5, 108); boom(t, -9, 58, 25, 1.8); braam(t, 1.9, 'D1', -18, .45)
    hn.line(6.28, .4, THEME, 118); tp.line(9.48, .4, [(0, 2, 'Bb4'), (2, 1, 'A4'), (3, 1, 'G4'), (4, 4, 'A4')], 110); cy(6.28, 49, 4, 84); [cy(12.1+i*.09, 51, .3, 34+5*i) for i in range(10)]; [tm(12.2+i*.07, 'A2', .1, 50+6*i) for i in range(11)]
    # the ridge: days go by, and they still think it is an adventure
    q = .2083; G = (('D3', 'D4 F4 A4'), ('Bb2', 'D4 F4 Bb4'), ('F3', 'C4 F4 A4'), ('C3', 'C4 E4 G4'), ('G2', 'D4 G4 Bb4'), ('A2', 'C#4 E4 A4'))
    for i, (r, c) in enumerate(G):
        t = 13+i*4*q; c = c.split(); st(t, c, 4*q*1.05, 112); ch(t, c, 4*q*1.05, 116); bs(t, P(r)-12, 4*q, 112); tk(t, 38, .8, 118); tk(t+2.5*q, 45, .5, 98); tk(t+3*q, 45, .5, 104); lo(t, 43, .8, 104); [pz(t+k*q/2, P(r)+(12, 19, 24, 19)[k % 4], .1, 96 if k % 4 == 0 else 78) for k in range(8)]
    hn.line(13, q, [(0, 3, 'D4'), (3, 1, 'F4'), (4, 3, 'A4'), (7, 1, 'G4'), (8, 3, 'C5'), (11, 1, 'Bb4'), (12, 3, 'A4'), (15, 1, 'G4'), (16, 2, 'Bb4'), (18, 2, 'G4'), (20, 4, 'A4')], 122); tp.line(13, q, [(8, 3, 'C5'), (11, 1, 'Bb4'), (12, 3, 'A4'), (15, 1, 'G4'), (16, 2, 'Bb4'), (18, 2, 'G4'), (20, 4, 'A4')], 116); cy(13, 57, 4, 108); boom(13, -13)
    # supper: a guitar and a squeeze-box, the same tune with its collar undone. it never gets to finish
    gt = Part(24, -20, -.15, wet=.4, env=[(17.9, 1), (25.97, 1), (26.0, 0), (END, 0)]); sq = Part(21, -26, .25, wet=.5, env=[(18, 0), (19.5, 1), (25.95, 1), (25.99, 0), (END, 0)]); b = .42
    for i, (r, c) in enumerate((('D3', 'A3 D4 F#4'), ('G2', 'B3 D4 G4'), ('D3', 'A3 D4 F#4'), ('A2', 'A3 C#4 E4'), ('D3', 'A3 D4 F#4'), ('G2', 'B3 D4 G4'), ('A2', 'G3 C#4 E4'))): t = 18.25+i*3*b; gt(t, r, 1.1, 92); [gt(t+k*b, c.split(), .5, 64) for k in (1, 2)]; sq(t, c.split()[:2], 3*b, 66)
    gt.line(18.25, b, [(0, 2, 'D5'), (2, 1, 'F#5'), (3, 2, 'A5'), (5, 1, 'G5'), (6, 2, 'F#5'), (8, 1, 'D5'), (9, 2, 'E5'), (11, 1, 'C#5'), (12, 2, 'D5'), (14, 1, 'F#5'), (15, 2, 'B5'), (17, 1, 'A5'), (18, 1, 'G5')], 104)
    DRY.append((25.99, 26.04, .2)); braam(26.0, 4., 'C1', -11, .7); boom(26.0, -8, 60, 24, 3)
    # the lids open: one plucked string each, always higher, until it is a scream
    cl = Part(44, -17, 0, lo=250, wet=.5, env=[(26, 0)]+swell(27.4, 30.86, .1, 1.7)+[(30.93, 0), (END, 0)]); cl(27.4, ['D5', 'Eb5', 'A5'], 1.2, 108); cl(28.6, ['E5', 'F5', 'Bb5', 'B5'], 1.1, 114); cl(29.7, ['F#5', 'G5', 'C6', 'C#6', 'D6'], 1.25, 124); [pz(27.65+.13*i, P('D4')+i+(6 if i % 2 else 0), .2, 88+2*i) for i in range(16)]; dr = Part(43, -24, 0, env=swell(26, 30.9, .3, 1.3)+[(30.95, 0), (31.3, .8), (35.9, 1.2), (36, 0), (END, 0)]); dr(26, ['D2', 'Eb2'], 5, 95); riser(28.6, 30.95, -15); t = 27.4; g = .85
    while t < 30.8: tk(t, 36, .8, 104); tk(t+.17, 38, .5, 84); t += g; g = max(.36, g*.86)
    # one lantern: heart, and a wrong little bell
    DRY.append((30.95, 31.1, .3)); dr(31.1, ['D2', 'Ab2'], 4.8, 90); ce = Part(8, -27, .3, wet=.8); ce.line(31.2, .56, [(0, 1, 'D5'), (1, 1, 'F5'), (2, 1.6, 'A5'), (4, 1, 'G#5'), (5, 1, 'F5'), (6, 2, 'C#5')], 88); [tk(31.15+i*.74, 36, .8, 92+3*i) or tk(31.33+i*.74, 38, .5, 74+3*i) for i in range(6)]; vo = Part(53, -21, 0, wet=.8, env=swell(32, 35.95, .1, 1.5)+[(36, 0), (END, 0)]); vo(32, ['D3', 'F3', 'Ab3'], 2, 96); vo(34, ['D3', 'Ab3', 'B3', 'F4'], 1.95, 108); riser(34.4, 36, -15)
    # the storm has found them: its own seven beats again, and the forest comes down
    ev = [(35.9, 0), (36, .8), (39.3, 1.25), (39.4, 0), (39.5, 0), (39.75, 1.1), (43.9, 1.1), (44, 1.35), (45.1, 1.4), (45.25, .9), (47.9, 1.15), (48, 1.05), (52.94, 1.5), (52.98, 0), (END, 0)]; lw = Part(48, -17.5, -.1, hi=4200, env=ev); cel = Part(42, -18, .2, env=ev); run = Part(48, -20, .3, lo=250, env=ev); dk = Part(116, -13.5, 0, env=ev, wet=.5); dl = Part(117, -16, -.2, env=ev, wet=.5); cs = Part(52, -16.5, 0, env=ev, wet=.7); hb = Part(61, -17.5, 0, env=ev, wet=.5); e = .17; C = {'D2': 'D4 F4 A4 D5', 'Bb1': 'D4 F4 Bb4 D5', 'G1': 'D4 G4 Bb4 D5', 'A1': 'C#4 E4 A4 E5', 'Eb2': 'Eb4 G4 Bb4 Eb5', 'E2': 'E4 G4 B4 E5'}
    def drive(t0, roots, e, full):
        for bar, r in enumerate(roots):
            t1 = t0+bar*8*e; c = [P(x) for x in C[r].split()]; pat = [0, 0, 7, 0, 3 if r not in ('A1', 'Bb1', 'Eb2') else 4, 0, 7, 12]
            for i, k in enumerate(pat): a = i in (0, 3, 6); lw(t1+i*e, P(r)+12+k, e*.7, 116 if a else 84); cel(t1+i*e, [P(r)+k, P(r)+12+k], e*.6, 116 if a else 82); full and run(t1+i*e, c[i % 4]+12, e*.45, 104 if a else 84); full and run(t1+(i+.5)*e, c[(i+2) % 4]+12, e*.45, 88)
            for i in (0, 3, 6): dk(t1+i*e, 36, 1.2, 124 if i == 0 else 106); dl(t1+i*e, 42, .9, 114 if i == 0 else 94); cs(t1+i*e, c, e*1.8, 120 if i == 0 else 104); hb(t1+i*e, [x-12 for x in c[:3]], e*1.5, 114)
            full and [dk(t1+(i+.5)*e, 52, .3, 78+3*i) for i in range(8)]; braam(t1, 8*e, P(r)-12, -14.5, .6)
    drive(36.0, ['D2', 'D2', 'Eb2'][:3], e*.85, False); hn.line(36.0, .34, [(0, 3, 'D4'), (3, 1, 'F4'), (4, 3, 'A4'), (7, 1, 'G4')], 116); DRY.append((39.36, 39.49, .012)); braam(39.5, 2.6, 'D1', -7.5, 1.); boom(39.5, -5, 78, 24, 3); lo(39.5, 34, 2.5, 127); cy(39.5, 57, 4, 116); ch(39.5, ['D3', 'Ab3', 'D4', 'F4'], 1.6, 122); st2 = Part(44, -19, 0, lo=200, wet=.5, env=swell(40.4, 41.95, .2, 1.5)+[(42, 0), (43.95, 0), (44, 1.5), (45.15, 1.8), (45.22, 0), (END, 0)]); st2(40.4, ['D4', 'F4', 'Ab4', 'B4'], 1.55, 112)
    # the river: the strings hang on one note as long as he hangs on the rope
    drive(42.0, ['G1'], .25, False); st2(44, ['C#6', 'D6'], 1.2, 125); braam(44, 1.3, 'Eb1', -9.5, .9); boom(44, -8); [tm(44.05+i*.055, 'A2', .08, 72+2.5*i) for i in range(20)]; DRY.append((45.1, 45.2, .012)); braam(45.22, 2.4, 'D1', -9, .9); boom(45.22, -6, 74, 26, 2.4); cy(45.22, 49, 4, 112); br(45.22, ['D3', 'A3', 'D4', 'F4'], 1.3, 122); hn.line(45.22, .345, [(0, 2.5, 'D4'), (2.5, .8, 'F4'), (3.3, 2.7, 'A4'), (6, 1, 'G4'), (7, 1, 'A4')], 122); drive(45.22, ['D2', 'Bb1'], .17375, False)
    # run. every bar one step higher
    drive(48.0, ['D2', 'Eb2', 'E2', 'Bb1', 'A1'], .1235, True); tp.line(48.0, .247, [(0, 3, 'D4'), (3, 1, 'F4'), (4, 2, 'Eb4'), (6, 2, 'G4'), (8, 2, 'E4'), (10, 2, 'G4'), (12, 2, 'Bb4'), (14, 2, 'A4'), (16, 4, 'C#5')], 124, tr=12); [cy(t, 57, 2, 110) for t in (48, 49.98, 51.95)]; riser(50.8, 52.95, -12); [tm(52+i*.06, 'A2', .08, 70+3*i) for i in range(16)]; DRY.append((52.96, 54.2, 1.))
    # nothing. a sea. then they see what they are standing in front of
    lp = Part(43, -27, 0, env=[(54, 0), (55.6, 1), (END, 1.1)]); lp(54, ['D2', 'A2'], 2.4, 80); vc = Part(42, -24, -.15, wet=.6); vc.line(54.5, .5, [(0, 2, 'D3'), (2, .7, 'F3'), (2.7, .7, 'A3')], 88); cl2 = Part(44, -20, 0, lo=300, wet=.5, env=swell(55.0, 56.35, .1, 1.5)+[(56.42, 0), (END, 0)]); cl2(55, ['A5', 'Bb5', 'E6'], 1.4, 112); DRY.append((56.36, 56.49, .012))
    braam(56.5, 3.2, 'D1', -8, .95); boom(56.5, -6, 76, 25, 3); tk(56.5, 33, 2, 127); lo(56.5, 36, 2, 124); bell(56.52, 'D3', 5, 112); br(56.5, ['D3', 'Eb3', 'Ab3', 'A3'], 1.2, 124); ch(56.5, ['D4', 'Eb4', 'Ab4', 'A4'], 1.8, 116); [bell(57.35+i*.42, 'D4', 2, v) for i, v in enumerate((96, 84, 74, 118))]      # one, two, three. four
    lp(56.5, ['D2', 'Ab2'], 3, 90)
    # the hut: they walk to it as if it had sent for them
    lp(59.2, ['D2', 'A2'], 5.8, 84); vc.line(59.4, .60, [(0, 3, 'D3'), (3, 1, 'F3'), (4, 2.6, 'A3'), (6.6, 2.4, 'G#3')], 96); v2 = Part(53, -21, 0, wet=.8, env=swell(59.3, END, .15, 1.3, 1.4)); v2(59.3, ['D3', 'A3', 'D4'], 3, 92); v2(62.3, ['D3', 'Ab3', 'D4', 'Eb4'], 2.7, 104); [tk(t, 36, .8, v) or tk(t+.2, 38, .5, v-16) for t, v in ((60.2, 74), (61.6, 80), (62.8, 88), (63.8, 96), (64.5, 104))]; braam(62.3, 2.7, 'D1', -18, .4)
def hut_big():
    t = .6; g = 1.; bt = Part(116, -18, 0, hi=600, env=swell(0, 5.4, .4, 1.4)+[(5.5, 0), (END, 0)]); 
    while t < 5.3: bt(t, 36, .8, 118); bt(t+.19, 38, .6, 92); t += g; g = max(.46, g*.88)
    cl = Part(44, -20, 0, lo=300, wet=.5, env=swell(3, 5.4, .1, 1.6)+[(5.44, 0), (END, 0)]); [cl(3+i*.4, [x+i for x in (74, 75, 80)], .42, 108) for i in range(6)]; DRY.append((5.43, 5.57, .012))
    tk = Part(116, -12, 0, wet=.5); lo = Part(117, -14, 0, wet=.5); ch = Part(52, -15, 0, wet=.7); org = Part(19, -19, 0, wet=.6); bell = Part(14, -22, 0, wet=.8); tp = Part(56, -17, .1, wet=.5)
    braam(5.6, 3.6, 'D1', -7.5, 1.); boom(5.6, -5, 78, 25, 3); lo(5.6, 36, 2.5, 127); tk(5.6, 33, 2.5, 127); ch(5.6, ['D4', 'Eb4', 'A4', 'Bb4', 'E5'], 1.6, 127); org(5.6, ['D2', 'Eb2', 'A2', 'Eb3'], 1.6, 118); bell(5.62, 'D3', 5, 110)
    braam(9.3, 2.6, 'D1', -18, .4)
    ev = swell(12.1, 17.4, .3, 1.5, 1.4)+[(17.43, 0), (END, 0)]; o = Part(48, -16, -.1, env=ev, hi=4500); o2 = Part(42, -17, .2, env=ev); c = Part(52, -16, 0, env=ev, wet=.7); d = Part(116, -13, 0, env=ev, wet=.5); u = Part(48, -20, .3, lo=300, env=ev); t = 12.1; q = .24; i = 0      # the diary: the storm's own rhythm comes back, faster on every page
    while t < 17.38: r = P('D3' if t < 13.8 else 'G2' if t < 15.45 else 'A2'); a = i % 8 in (0, 3, 6); p = r+(0, 0, 7, 0, 3, 0, 7, 12)[i % 8]; o(t, p, q*.7, 120 if a else 88); o2(t, r-12, q*.6, 114 if a else 80); u(t, p+24, q*.6, 108 if a else 80); a and d(t, 36, .9, 120); t > 14.6 and d(t+q/2, 50, .3, 88); t += q; q = max(.135, q*.975); i += 1
    c(12.1, ['D3', 'F3', 'Bb3', 'D4'], 1.75, 108); c(13.8, ['D3', 'G3', 'Bb3', 'G4'], 1.68, 116); c(15.45, ['C#4', 'E4', 'Bb4', 'Eb5'], 2, 124); braam(12.1, 1.7, 'Bb0', -15, .5); braam(13.8, 1.7, 'G1', -13, .65); braam(15.45, 2., 'A1', -10, .9); boom(15.45, -9)
    for t in (.35, .8, 1.0, 1.2, 1.55): lo(17.8+t, 38, .5, 118); boom(17.8+t, -12, 66, 32, .6)
    braam(19.73, max(1., END-19.73), 'D1', -6, 1.); boom(19.73, -4, 80, 24, 3); lo(19.73, 33, 2, 127); tk(19.73, 31, 2, 127); ch(19.73, ['D4', 'F4', 'A4', 'D5'], 1.4, 127); org(19.73, ['D2', 'D3', 'A3', 'D4', 'F4'], 1.4, 120); tp(19.73, ['D4', 'A4', 'D5'], 1.3, 124); bell(19.75, 'D3', 4, 112)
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
    RIDES = dict(journey=[(0, -4), (5.8, -4), (6.2, -8), (12.5, -7), (13, -5), (18.2, -6), (25.9, -6), (26, -4), (30.9, -4), (31.2, -7), (35.8, -6), (36, -11), (39.4, -10), (39.6, -4), (42, -10.5), (44, -7.5), (48, -10.5), (52.9, -7), (54, -3), (56.4, -2), (56.6, -4), (59, -2), (END, -2)], film=[(0, -10), (9, -9), (17, -7.5), (18.7, -6), (18.9, -2), (22, -2), (31, 0), (38, -4.5), (53, -5), (57, -4), (64.6, -4.5), (66, 0), (70, 3), (75, 1), (75.3, -2), (77.4, -5), (END, -4)], hut=[(0, -1), (5.5, -2.5), (8, 0), (12, -2), (15, -4), (17.4, -3.5), (END, -2)])
    if what.startswith('blk:'): import blocks; blocks.__dict__.update({k: v for k, v in globals().items() if k[:2] != '__'}); getattr(blocks, what[4:])(); RIDE = [(0, 0), (END, 0)]      # a new piece for the long film; vid = its length in seconds, out = raw float32
    elif what.startswith('part'):
        from links import PARTS; import links; links.__dict__.update({k: v for k, v in globals().items() if k not in ('links', 'PARTS') and k[:2] != '__'}); old, m_, sec, extra, RIDE = PARTS[what]; new_end = END; MAP = m_; END = sec; dict(film=film, journey=journey, hut=hut)[old](); dict(film=film_big, hut=hut_big).get(old, lambda: 0)(); RIDE = menv([(min(t, sec), v) for t, v in RIDES[old] if any(a <= min(t, sec-.01) < b for a, b, o in m_)])+RIDE; RIDE.sort(); MAP = None; END = new_end; links.END = END; extra()
    else: dict(film=film, hut=hut, journey=journey)[what](); dict(film=film_big, hut=hut_big).get(what, lambda: 0)(); RIDE = RIDES[what]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as X: A = list(X.map(lambda k: Part.all[k].audio(k), range(len(Part.all))))
    n = int(2.6*SR); t = np.arange(n)/SR; ir = np.random.RandomState(1).randn(n, 2)*np.exp(-t/.52)[:, None]*np.minimum(1, t/.018)[:, None]; ir = sosfilt(butter(1, [180, 4800], 'bandpass', fs=SR, output='sos'), ir, 0); ir /= np.sqrt((ir**2).sum(0)); send = sum(a*p.wet for a, p in zip(A, Part.all))+SYN*.22; wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
    g = np.ones(N)      # a written silence takes the tail away too
    for a, b, *r in DRY: g *= np.interp(T, [a, a+.04, b, b+(r[0] if r else .5)], [1, .02, .02, 1])
    m = (sum(A)+SYN+wet*.9)*g[:, None]
    if what.startswith('blk:'): m.astype('<f4').tofile(out); print(what, round(END, 1), 's', 'peak', round(np.abs(m).max(), 2)); sys.exit()
    fx = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', vid, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float); fx = np.pad(fx, ((0, max(0, N-len(fx))), (0, 0)))[:N]
    lv = lambda a, w=.15: np.interp(T, np.arange(N//480)/100, np.sqrt(np.convolve((a[:N//480*480]**2).mean(1).reshape(-1, 480).mean(1), np.ones(int(w*100))/int(w*100), 'same')))
    M = float(os.environ.get('MUSIC', '0')); m *= 10**((M+np.interp(T, *zip(*RIDE)))/20)[:, None]; f = lv(fx); du = 1-.3*np.clip((f/(lv(m)+1e-4)-.9)/1.6, 0, 1); du = np.convolve(du[::480], np.ones(24)/24, 'same'); du = np.interp(T, np.arange(len(du))/100, du); du[:2*SR//10] = du[2*SR//10]
    m *= du[:, None]*np.minimum(1, (END-T)/.35)[:, None]; mix = fx*10**(float(os.environ.get('FX', '-4.5'))/20)+m
    d = lambda a: np.round(20*np.log10(np.sqrt((a[:int(END)*SR]**2).reshape(int(END), -1).mean(1))+1e-5)).astype(int); print('music  ', *d(m)); print('effects', *d(fx)-4)
    w = out+'.f32'; mix.astype('<f4').tofile(w); I = ['ffmpeg', '-y', '-v', 'info', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', w]; L = float([x for x in subprocess.run(I+['-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('\n') if 'I:' in x][-1].split()[1]); g = -14.8-L; print('measured', L, 'gain', round(g, 1))
    if os.environ.get('STEM'): np.savez(os.environ['STEM'], m=(m*10**(g/20)).astype(np.float32), fx=(mix-m).astype(np.float32)*10**(g/20)); os.remove(w); sys.exit()      # music and effects apart, for mix.py
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', vid]+I[4:]+['-filter_complex', f'[1:a]volume={g}dB,aresample=192000,alimiter=limit=.72:attack=3:release=80:level=0,aresample=48000[a]', '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', out], check=True); os.remove(w)
