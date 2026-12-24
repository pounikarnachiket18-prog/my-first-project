"""Original synthesised sound effects, placed from edit/timeline.py. usage: sfx.py out.wav"""
import sys, os, numpy as np, soundfile as sf; from scipy.signal import butter, sosfilt, fftconvolve
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'edit')); from timeline import CUT, END, SALUTE, v
sr = 48000; n = int(END*sr); X = np.zeros((n, 2)); r = np.random.RandomState(9); at = {s: t for t, s, *_ in CUT}; order = [(c[0], c[1]) for c in CUT]+[(END, None)]; dur = {order[i][1]: order[i+1][0]-order[i][0] for i in range(len(CUT))}
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=sr, output='sos'), x)
def noise(d): return r.randn(int(d*sr))
def put(t, x, g=1., pan=0.):
    i = int(t*sr); x = x[:max(0, n-i)]; pan = np.broadcast_to(pan, x.shape) if np.ndim(pan) == 0 else pan[:len(x)]
    X[i:i+len(x), 0] += x*g*np.sqrt((1-pan)/2); X[i:i+len(x), 1] += x*g*np.sqrt((1+pan)/2)
def fade(x, a, b): k = len(x); a = min(int(a*sr), k//2); b = min(int(b*sr), k//2); x = x.copy(); x[:a] *= np.sin(np.linspace(0, np.pi/2, a)); x[k-b:] *= np.cos(np.linspace(0, np.pi/2, b)); return x
def tt(d): return np.arange(int(d*sr))/sr
def sea(d, seed): t = tt(d); sw = .6+.4*np.sin(2*np.pi*t/3.9+seed)*np.sin(2*np.pi*t/5.7+1); return bp(noise(d), 70, 620)*sw*.9+bp(noise(d), 1500, 6500)*sw**2*.10
def wind(d): t = tt(d); return bp(noise(d), 220, 800)*(.5+.5*np.sin(2*np.pi*t/4.3))
def creak(): d = r.uniform(.45, .8); t = tt(d); u = t/d; ph = 2*np.pi*np.cumsum(105+60*u+16*np.sin(u*38))/sr; return bp((np.sign(np.sin(ph))*.4+np.sin(ph*2.7)*.3)*np.sin(np.pi*u)**2*(.4+.6*(np.sin(u*160) > 0)), 150, 1800)
def rustle(d, dens=26):
    t = tt(d); e = np.zeros(len(t))
    for _ in range(int(d*dens)): c = r.uniform(0, d); e += r.uniform(.2, 1)*np.exp(-np.maximum(0, t-c)*r.uniform(18, 60))*(t >= c)
    return bp(noise(d), 1700, 9000)*e
def planes(d, near, rate=1., close=2.2):   # three slightly detuned radial engines; near = moment of closest approach
    t = tt(d); x = (t-near)*rate; g = 1/np.sqrt(1+(x*close)**2); dop = 1-.10*np.tanh(x*2.2); o = 0
    for f in (86, 91.5, 79):
        ph = 2*np.pi*np.cumsum(f*dop*(1+.006*np.sin(2*np.pi*3.1*t+f)))/sr+r.uniform(0, 6); o = o+sum(np.sin(ph*h+h*h)/h**.8 for h in range(1, 11))*(.75+.25*np.sin(ph*.5))
    return (np.tanh(o*.28)+bp(noise(d), 300, 2400)*.5)*g, np.clip(x*.8, -.85, .85)
def whoosh(d=.55): t = tt(d); return bp(noise(d), 350, 3200)*np.sin(np.pi*t/d)**3
def thud(f=62, d=.6): t = tt(d); return np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*18))/6))*np.exp(-t*8)+bp(noise(d), 90, 900)*np.exp(-t*40)*.8
def knock(): t = tt(.12); return (np.sin(2*np.pi*410*t)+.6*np.sin(2*np.pi*930*t))*np.exp(-t*60)+noise(.12)*np.exp(-t*160)*.3
def tick(): t = tt(.05); return np.sin(2*np.pi*1350*t)*np.exp(-t*120)+noise(.05)*np.exp(-t*300)*.4
def gull(): d = r.uniform(.35, .5); t = tt(d); u = t/d; f = 1500+700*np.sin(np.pi*u)**.6-250*u; ph = 2*np.pi*np.cumsum(f)/sr; return (np.sin(ph)+.5*np.sin(2*ph)+.25*np.sin(3*ph))*np.sin(np.pi*u)**.8*(.8+.2*np.sin(2*np.pi*45*t))
def step(): t = tt(.10); return bp(noise(.1), 120, 1400)*np.exp(-t*45)
inside = {'c1', 'c2', 'c3', 'j1'}; deck = {'a1', 'a4', 'b2', 'b3', 'd1', 'e0', 'e1', 'e2', 'e3', 'f3', 'i2', 'i3', 'j4', 'k1', 'h3'}
for s in dur:
    t0, d = at[s], dur[s]
    if s in inside: put(t0-.05, fade(bp(noise(d+.1), 60, 240), .08, .08), .035); continue
    g = .085 if s in deck else .105
    if s in ('g2', 'g1', 'h4', 'c4', 'f1'): g *= .6
    for p in (-.6, .6): put(max(0, t0-.08), fade(sea(d+.16, len(s)+p), .08, .08), g, p)
    if s in deck:
        for _ in range(1+int(d > 2.4)): put(t0+r.uniform(.2, max(.3, d-.8)), creak(), .055, r.uniform(-.6, .6))
    if s in ('c4', 'h4', 'b1'): put(t0, fade(wind(d), .1, .1), .06)
for s, near, g in (('a2', 1.4, .11), ('c4', 1.5, .12), ('g1', 1.0, .05), ('g2', 1.2, .055), ('h2', 1.0, .15)):
    x, p = planes(dur[s]+.25, near, close=1.0 if s in ('g1', 'g2', 'c4') else 1.7); put(at[s], fade(x, .12, .22), g, p)
for s, a, d, g in (('a1', 1.0, 1.7, .22), ('a3', 0, 2.2, .20), ('a4', .1, 1.0, .20), ('f1', 0, 2.55, .20), ('f3', 0, 1.5, .28), ('f2', 0, dur['f2'], .24), ('i1', .3, 2.4, .20), ('i2', 0, 2.2, .20), ('i3', .5, 2.2, .24)): put(at[s]+a, fade(rustle(d, 40 if s in ('f2', 'f3') else 24), .05, .2), g)
for k in range(6): put(at['f1']+.1+k*.42, step(), .16, -.2+.1*(k % 3))
for k in range(9): put(at['f2']+.15+k*.40, whoosh(.32), .05+.006*k, -.7+k*.17)      # leaves springing up along the hull
for t in (47.35, 47.72): put(t, knock(), .16, .3)                                       # axes
put(at['a3']-.02, thud(48, 1.), .34); put(at['c1']-.02, thud(55, .8), .26); put(at['f2']+dur['f2']-.03, thud(50, .9), .24)
for t in (.45, .62, .80): put(at['c2']+t+.9, tick(), .16, .2)
for s, a, b in (('c3', .2, 3.3), ('j1', .1, 3.1)):
    for t in np.arange(a, b, .17): put(at[s]+t, tick(), .045, -.4+.8*(t-a)/(b-a))
put(at['h3']+1.18, tick(), .22, .3); t = tt(.5); put(at['h3']+1.2, bp(noise(.5), 500, 5000)*np.exp(-t*9), .09, .3)      # lantern snuffed
for t, p in ((at['b1']+.6, .5), (at['b1']+1.15, .6), (at['j2']+.5, -.5), (at['j3']+.9, .4), (at['j3']+1.4, .5), (at['k1']+2.0, .5)): put(t, gull(), .035, p)
for s in ('b1', 'c4', 'd2', 'g1', 'h1', 'j1', 'j3'): put(at[s]-.30, whoosh(), .07)
def cheer(d, voices=46):      # a crowd: many glottal voices through open 'ay / oh' vowels, plus whistles and claps
    m = int(d*sr); o = np.zeros(m); t = tt(d)[:m]
    for k in range(voices):
        a = r.uniform(-.2, d*.75); l = r.uniform(.45, 1.3); f0 = r.choice([150, 180, 220, 290, 340])*r.uniform(.9, 1.12); u = np.clip((t-a)/l, 0, 1); f = f0*(1+.38*np.sin(np.pi*u**.7))*(1+.012*np.sin(2*np.pi*5.5*t+k)); ph = (np.cumsum(f)/sr) % 1
        g = (1-2*ph)+.18*r.randn(m); e = np.sin(np.pi*u)**.6*((t > a) & (t < a+l)); F1, F2 = ((620, 1750), (520, 980), (760, 1300))[k % 3]; o += e*(bp(g, F1*.82, F1*1.2)+.6*bp(g, F2*.86, F2*1.15)+.12*bp(g, 2400, 3400))*r.uniform(.4, 1)
    for _ in range(int(d*26)): i = r.randint(0, max(1, m-900)); q = r.randn(900)*np.exp(-np.arange(900)/140); o[i:i+900] += bp(q, 900, 3500)*r.uniform(.3, .9)
    for _ in range(3): a = r.uniform(.1, max(.2, d-.8)); u = np.clip((t-a)/.6, 0, 1); f = 1700+900*np.sin(np.pi*u); o += .22*np.sin(2*np.pi*np.cumsum(f)/sr)*np.sin(np.pi*u)*((t > a) & (t < a+.6))
    return fade(o/np.abs(o).max(), .35, .6)
def gunshot(): d = 1.5; t = tt(d); return np.tanh(1.8*(np.sin(2*np.pi*(46*t+22*(1-np.exp(-t*22))/8))*np.exp(-t*4.6)+bp(noise(d), 60, 700)*np.exp(-t*7)*.9+bp(noise(d), 900, 5200)*np.exp(-t*34)*.55))
t0 = at['j3']+.25; d = at['j4']+1.6-t0
for p in (-.65, .65): put(t0, cheer(d), .13, p)
put(at['j5']-.1, cheer(dur['j5']+.5, 30), .17, .05)
for k in range(21): put(SALUTE+.10+.145*k, gunshot(), .17+(.04 if k % 7 == 0 else 0), (-.55, .55, -.3)[k//7]); put(SALUTE+.42+.145*k, bp(noise(.9), 50, 260)*np.exp(-tt(.9)*4), .03, (.5, -.5, .4)[k//7])
ir = noise(.9)*np.exp(-tt(.9)*7); ir /= np.sqrt((ir**2).sum()); W = np.stack([fftconvolve(X[:, c], ir)[:n] for c in (0, 1)], 1); X = X+.10*W; e = int(.9*sr); X[n-e:] *= np.linspace(1, 0, e)[:, None]
print('peak', np.abs(X).max()); sf.write(sys.argv[1], X/max(1, np.abs(X).max()/.9), sr, subtype='PCM_24')
