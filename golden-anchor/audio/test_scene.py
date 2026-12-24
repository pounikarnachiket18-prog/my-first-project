"""Original score and effects for the drone + discovery test (13.05 s). Usage: test_scene.py tmpdir out.wav"""
import sys, subprocess, numpy as np, mido, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
T, out = sys.argv[1:3]; sr = 48000; END = 13.05; N = int((END+2)*sr); r = np.random.RandomState(4)
# ---------------------------------------------------------------- score (General MIDI, rendered with FluidSynth)
P = dict(str=48, trem=44, low=43, cel=42, harp=46, horn=60, choir=52, glock=9, celesta=8, pizz=45, bass=58, basn=70, timp=47, bell=14, piano=0); ch = {k: (i if i < 9 else i+1) for i, k in enumerate(P)}; ev = []
NT = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}; NT.update(Bb=10, Eb=3, Ab=8, Db=1, Gb=6)
def p(n): return 12*(int(n[-1])+1)+NT[n[:-1]]
def add(i, t, n, v, d): [ev.append((x, k, ch[i], p(n), v)) for x, k in ((t, 1), (t+d, 0))]
def chd(i, t, ns, v, d): [add(i, t, n, v, d) for n in ns.split()]
q = .5                                                                    # 120 bpm
for b, c, lo in ((0, 'D3 A3 F4', 'D2'), (4, 'Bb2 F3 D4', 'Bb1'), (8, 'G2 D3 Bb3', 'G1')): chd('str', b*q, c, 62+b*2, 4*q); add('low', b*q, lo, 78, 4*q); add('cel', b*q, lo[:-1]+'2', 74, 4*q)
for k, n in enumerate('D3 A3 D4 F4 A4 F4 D4 A3 Bb2 F3 Bb3 D4 F4 D4 Bb3 F3 G2 D3 G3 Bb3 D4 Bb3 A3 C#4'.split()): add('harp', k*q/2, n, 66+(k % 4 == 0)*12, .5)
for t, n, d in ((.0, 'A3', .75), (.75, 'D4', .25), (1.0, 'F4', 1.), (2.0, 'E4', .5), (2.5, 'D4', .5), (3.0, 'Bb3', .75), (3.75, 'D4', .25), (4.0, 'G4', 1.), (5.0, 'F4', .5), (5.5, 'E4', .5)): add('horn', t, n, 92, d); add('str', t, n[:-1]+str(int(n[-1])+1), 70, d)
[add('timp', t, 'D2', v, .6) for t, v in ((0, 96), (2, 80), (4, 84), (5.5, 60), (5.625, 68), (5.75, 78), (5.875, 88))]
chd('trem', 6.0, 'D4 F4', 46, 1.7); chd('trem', 7.7, 'Eb4 Gb4', 56, .8); chd('trem', 8.5, 'E4 G4 Bb4', 70, .80); add('low', 6.0, 'D2', 74, 2.4); add('low', 8.4, 'A1', 84, .9)
for k in range(13): add('pizz', 6.0+k*.25, 'D3 F3 E3 Ab3'.split()[k % 4], 62+k*3, .15)
for t, n in ((6.25, 'A5'), (6.5, 'Ab5'), (7.25, 'D6'), (7.5, 'Db6'), (8.1, 'F6'), (8.35, 'E6')): add('celesta', t, n, 58, .5)
for t in (9.32,): chd('choir', t, 'D4 A4 D5 F#5', 84, 2.3); chd('str', t, 'D3 A3 D4 F#4 A4', 88, 2.3); chd('bass', t, 'D2 A2 D3', 80, 2.2); add('timp', t, 'D2', 112, 2); add('low', t, 'D2', 92, 2.3)
for k, n in enumerate('D4 F#4 A4 D5 F#5 A5 D6 F#6 A6 D7'.split()): add('harp', 9.20+k*.055, n, 84, 1.6); add('glock', 9.32+k*.10, n if int(n[-1]) > 4 else n[:-1]+'5', 66, .8)
for t, n, d in ((9.9, 'A4', .4), (10.3, 'D5', .4), (10.7, 'F#5', .95)): add('horn', t, n[:-1]+str(int(n[-1])-1), 98, d)
for t, n in ((11.80, 'Bb2'), (12.05, 'A2'), (12.30, 'Ab2'), (12.60, 'G2')): add('basn', t, n, 98, .18 if t < 12.5 else .6); add('pizz', t, n, 92, .2)
chd('trem', 11.78, 'D5 Ab5', 44, 1.2); chd('piano', 12.62, 'G1 G2 Db3', 88, 2)
m = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); m.tracks.append(tr); pan = dict(harp=84, horn=48, cel=78, celesta=40, glock=92, basn=72, pizz=52, trem=44)
for k, i in ch.items(): tr.append(mido.Message('program_change', channel=i, program=P[k])); tr.append(mido.Message('control_change', channel=i, control=10, value=pan.get(k, 64))); tr.append(mido.Message('control_change', channel=i, control=91, value=70))
last = 0
for t, on, c, n, v in sorted(ev, key=lambda e: (e[0], e[1])): k = int(t*1920); tr.append(mido.Message('note_on' if on else 'note_off', channel=c, note=n, velocity=min(127, v) if on else 0, time=k-last)); last = k
m.save(T+'/ga.mid'); subprocess.run(['fluidsynth', '-ni', '-g', '.6', '-r', str(sr), '-F', T+'/ga_score.wav', '/usr/share/sounds/sf2/FluidR3_GM.sf2', T+'/ga.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
S = sf.read(T+'/ga_score.wav')[0]; S = np.pad(S, ((0, max(0, N-len(S))), (0, 0)))[:N]
# ---------------------------------------------------------------- effects (all synthesised)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=sr, output='sos'), x)
def lpf(x, a): return sosfilt(butter(2, a, 'low', fs=sr, output='sos'), x)
def nz(d): return r.randn(int(d*sr))
def tt(d): return np.arange(int(d*sr))/sr
def ss(t, a, b): u = np.clip((t-a)/(b-a), 0, 1); return u*u*(3-2*u)
X = np.zeros((N, 2)); W = np.zeros((N, 2))
def put(t, x, g=1., pan=0., wet=.2): i = int(t*sr); x = x[:N-i]; s = np.stack([x*np.cos((pan+1)*np.pi/4), x*np.sin((pan+1)*np.pi/4)], 1)*g; X[i:i+len(x)] += s; W[i:i+len(x)] += s*wet
t = np.arange(N)/sr; near = 1-ss(t, 4.4, 6.0)*.72                          # sea: swells, hiss, bow wash; close on the drone, distant on deck
for pn in (-.8, .8): sw = .55+.45*np.sin(2*np.pi*t/3.4+pn)*np.sin(2*np.pi*t/5.3+1); put(0, bp(nz(N/sr), 60, 420)*sw*near, .30, pn, .1); put(0, bp(nz(N/sr), 900, 5200)*(sw**2)*near, .055, -pn, .1)
put(0, bp(nz(N/sr), 250, 700)*(.5+.5*np.sin(2*np.pi*t*.23))*(.35+.65*near), .10, .3, .2)      # wind
for a, d, f0, pn, g in ((1.3, 1.1, 82, -.5, .10), (4.1, .9, 96, .4, .13), (6.5, 1.2, 74, -.6, .16), (8.9, .5, 110, .5, .10), (11.0, 1.0, 88, -.3, .10), (12.2, .8, 101, .6, .12)):
    u = tt(d); f = f0*(1+.25*np.sin(2*np.pi*.9*u)+.05*r.randn()); ph = np.cumsum(f)/sr; stick = (np.diff(np.floor(ph), prepend=0) > 0)*1.; y = sum(bp(stick*r.uniform(.6, 1, len(u)), c*.93, c*1.07) for c in (310, 640, 1150, 1900)); put(a, y/np.abs(y).max()*np.sin(np.pi*u/d)**.6, g, pn, .5)
for a in (2.6, 4.9): u = tt(.55); put(a, bp(nz(.55), 80, 900)*np.exp(-u*9)*np.sin(np.pi*np.minimum(1, u/.04)*.5), .35, -.2, .3)      # canvas thump
u = tt(1.0); put(5.35, bp(nz(1.), 300, 2400)*np.sin(np.pi*u)**2*np.linspace(.3, 1, len(u)), .20, 0, .2)                         # swoop into the deck
for i, (a, b) in enumerate(((6.9, 7.45), (7.7, 8.2), (8.45, 9.0))):       # knife peeling paint off metal, brighter each time
    d = b-a; u = tt(d); env = np.sin(np.pi*u/d)**.5; gr = .5+.5*np.abs(sosfilt(butter(1, 70, 'low', fs=sr, output='sos'), nz(d))*9); y = bp(nz(d), 2200, 7800)*gr*env*.5; ring = sum(np.sin(2*np.pi*fr*(1+.012*u/d)*u+3*np.sin(2*np.pi*31*u))*w for fr, w in ((2350, .3), (3710, .24), (5230, .16)))*env*(.2+.12*i); put(a, y+ring*.35, .20+.05*i, .1, .45)
    [put(a+d*k+.02, bp(nz(.03), 1500, 6000)*np.exp(-tt(.03)*160), .16, .15, .3) for k in (.4, .75, 1.)]
for k in range(5): a = 6.2+k*.66; [put(a+o, np.sin(2*np.pi*(52*tt(.22)+6*np.exp(-tt(.22)*30)))*np.exp(-tt(.22)*17), g*(.6+.12*k), 0, .1) for o, g in ((0, .34), (.17, .24))]      # heartbeat
u = tt(1.1); put(8.25, bp(nz(1.1), 1500, 9000)*(u/1.1)**3, .20, 0, .5)     # inhale before the reveal
u = tt(2.6); put(9.32, sum(np.sin(2*np.pi*f*u+r.rand()*6)*np.exp(-u*(1.2+k*.25))*(1+.5*np.sin(2*np.pi*(5+k)*u))/(k+2) for k, f in enumerate((1174.7, 1480, 1760, 2349.3, 2960, 3520, 4698.6))), .11, 0, .9)
u = tt(1.4); put(9.32, np.sin(2*np.pi*(38*u+3*(1-np.exp(-u*16))))*np.exp(-u*3.), .42, 0, .2)
def gasp(d=.42): u = tt(d); e = np.sin(np.pi*u/d)**.7; x = nz(d); return (bp(x, 480, 800)*1.+bp(x, 1050, 1500)*.7+bp(x, 2400, 3200)*.35)*e
put(9.30, gasp(), .16, -.1, .25)
u = tt(.30); f = np.where(u < .16, 150-120*u, 0); put(12.18, np.sin(2*np.pi*np.cumsum(190+260*np.sin(np.pi*u/.3))/sr)*np.sin(np.pi*u/.3)**2, .20, .45, .25)      # cook gulps
for k in range(4): put(11.85+k*.11, bp(nz(.012), 1800, 4200)*np.exp(-tt(.012)*300), .30, .5, .2)      # teeth chatter
ir = np.stack([nz(1.6), nz(1.6)], 1)*np.exp(-tt(1.6)*3.6)[:, None]; ir = np.stack([bp(ir[:, i], 180, 6500) for i in (0, 1)], 1); ir /= np.sqrt((ir**2).sum(0)); X += np.stack([fftconvolve(W[:, i], ir[:, i])[:N] for i in (0, 1)], 1)
duck = 1-.22*(ss(t, 6.8, 6.95)-ss(t, 9.0, 9.25)); y = X*.95+S*1.5*duck[:, None]; y = y[:int(END*sr)]; f = int(.5*sr); y[-f:] *= np.linspace(1, 0, f)[:, None]**.7; print('fx', np.abs(X).max(), 'score', np.abs(S).max(), 'mix', np.abs(y).max()); sf.write(out, y/max(1, np.abs(y).max()), sr, subtype='PCM_24')
