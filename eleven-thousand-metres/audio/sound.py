"""Original score and sound design, synthesised from nothing (no samples, no licences). sound.py OUT_DIR -> music.wav, sfx.wav (48 kHz stereo, 90 s)."""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
SR = 48000; D = 90.; N = int(SR*D); R = np.random.default_rng(11); TAU = 2*np.pi
mix = lambda: np.zeros((N, 2)); T = lambda d: np.arange(int(d*SR))/SR
def flt(x, f, kind='lp', o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)
def env(n, a, r, p=1.): e = np.ones(n); a, r = min(int(a*SR), n), min(int(r*SR), n); e[:a] *= np.sin(np.linspace(0, np.pi/2, a))**(2*p); e[n-r:] *= np.cos(np.linspace(0, np.pi/2, r))**2; return e
def put(B, x, t, g=1., pan=0.):
    i = int(t*SR); x = np.asarray(x); x = np.stack([x*np.cos((pan+1)*np.pi/4), x*np.sin((pan+1)*np.pi/4)], 1)*1.414 if x.ndim == 1 else x
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N-i); B[i:i+n] += g*x[:n] if n > 0 else 0
def ir(d, dark, seed): r = np.random.default_rng(seed); t = T(d); x = r.normal(size=(len(t), 2))*np.exp(-6.9*t/d)[:, None]; y = flt(x, dark); y[:int(.012*SR)] *= .2; return y/np.sqrt((y**2).sum(0))
def verb(B, d=4.5, dark=3800, seed=1): h = ir(d, dark, seed); return np.stack([fftconvolve(B[:, c], h[:, c])[:N] for c in (0, 1)], 1)
hz = lambda m: 440*2**((m-69)/12)
def noise(d, c=1): return R.normal(size=(int(d*SR), c)) if c > 1 else R.normal(size=int(d*SR))
def slow(d, f, seed=0): r = np.random.default_rng(seed); n = int(d*f)+4; return np.interp(T(d)*f, np.arange(n), r.random(n))
# ---------------------------------------------------------------- instruments
def strings(m, d, a=1.5, r=2., bright=1400, vib=.0025, trem=0., seed=0):
    """Eight detuned bowed voices per note, stereo; each with its own drift, vibrato and bow noise."""
    r_ = np.random.default_rng(int(m*7+seed)); t = T(d); out = np.zeros((len(t), 2)); f = hz(m)
    for k in range(8):
        dt = 2**(r_.normal()*.055/12); ph = r_.random()*TAU; v = 1+vib*np.sin(TAU*(4.6+r_.random())*t+ph)*np.minimum(1, t/1.2)+.0012*(slow(d, 1.5, int(m*31+k+seed))-.5); p = TAU*np.cumsum(f*dt*v)/SR+ph; x = np.zeros(len(t)); H = int(min(26, 9000/f))
        for h in range(1, H+1): x += np.sin(p*h+h*h*.3)/h**1.15*np.exp(-h*f/bright)
        pan = -.9+1.8*k/7; e = 1-.35*slow(d, 2.2, k+seed+int(m)); 
        if trem: e = e*(.35+.65*np.abs(np.sin(np.pi*(trem+r_.normal()*.3)*t+ph)))
        out += np.stack([x*e*np.cos((pan+1)*np.pi/4), x*e*np.sin((pan+1)*np.pi/4)], 1)
    return out*env(len(t), a, r)[:, None]/8
def choir(m, d, a=2.5, r=3., seed=0):
    t = T(d); f = hz(m); r_ = np.random.default_rng(seed+int(m)); out = np.zeros((len(t), 2))
    for k in range(6):
        p = TAU*np.cumsum(f*2**(r_.normal()*.09/12)*(1+.006*np.sin(TAU*(4.8+r_.random()*.8)*t+k)))/SR+k; x = sum(np.sin(p*h)*(np.exp(-((h*f-620)/170)**2)+.55*np.exp(-((h*f-1080)/190)**2)+.12*np.exp(-((h*f-2650)/300)**2)+.25/h**2) for h in range(1, int(4000/f)+1)); pan = -.8+1.6*k/5; out += np.stack([x*(1-pan)/2, x*(1+pan)/2], 1)
    return out*env(len(t), a, r)[:, None]/5
def piano(m, d=6., v=1.):
    t = T(d); f = hz(m); x = np.zeros(len(t))
    for h in range(1, int(min(18, 9000/f))+1): fh = f*h*np.sqrt(1+.0004*h*h); x += (np.sin(TAU*fh*t)+.6*np.sin(TAU*fh*1.0012*t+h))*np.exp(-t*(.55+.32*h+f/900))/h**(1.55-.35*v)
    k = flt(noise(d), 900)*np.exp(-t*70)*.5; return (x+k)*np.minimum(1, t/.004)*v*.4
def braam(m, d=3.6, v=1.):
    """Low brass swell: bright on the attack, dark in the tail, driven."""
    t = T(d); out = np.zeros((len(t), 2)); 
    for j, (mm, g) in enumerate(((m, 1), (m+12, .55), (m+7, .30), (m-12, .7))):
        for k in range(5): f = hz(mm)*2**((k-2)*.05/12); p = TAU*np.cumsum(f*(1-.012*np.exp(-t*9)))/SR+k*1.9+j; b = 2600*np.exp(-t*1.5)*np.minimum(1, t/.10)+190; x = sum(np.sin(p*h)/h*np.exp(-h*f/b) for h in range(1, 28)); out[:, k % 2] += g*x; out[:, (k+1) % 2] += .45*g*x
    out = np.tanh(out*.55)*env(len(t), .05, d*.65)[:, None]; return out*v
def hit(d=3., f0=74, f1=30, v=1., body=.6): t = T(d); p = TAU*np.cumsum(f1+(f0-f1)*np.exp(-t*16))/SR; x = np.tanh(np.sin(p)*1.7)*np.exp(-t*2.1); return (x+body*flt(noise(d), 420)*np.exp(-t*11)+.25*flt(noise(d), [900, 3800], 'bp')*np.exp(-t*34))*v
def taiko(v=1., f=62): t = T(1.2); return (np.sin(TAU*np.cumsum(f*(1+.9*np.exp(-t*38)))/SR)*np.exp(-t*5.5)+.55*flt(noise(1.2), [140, 1500], 'bp')*np.exp(-t*26))*v
def spic(m, v=1.): return strings(m, .30, .006, .20, 2300, 0, seed=int(R.integers(99)))*v*np.exp(-T(.30)*6)[:, None]
def sweep(d, f0, f1, p=2.2, rev=False):
    t = T(d); q = t/d; X = np.zeros((len(t), 2)); K = 14
    for k in range(K): c = f0*(f1/f0)**(k/(K-1)); X += flt(noise(d, 2), [c*.8, c*1.25], 'bp')*np.exp(-((q*(K-1)-k)/1.5)**2)[:, None]
    e = q**p if not rev else (1-q)**p; return X*e[:, None]
# ================================================================== score
def score():
    B, W = mix(), mix()
    def pad(ns, t, d, g=.10, **k): [put(B, strings(m, d, seed=i, **k), t, g/len(ns)**.5) for i, m in enumerate(ns)]
    def cho(ns, t, d, g=.07): [put(W, choir(m, d, seed=i), t, g/len(ns)**.5) for i, m in enumerate(ns)]
    for t, m, v in ((.6, 62, .5), (2.6, 69, .42), (4.6, 65, .5), (6.9, 64, .5), (9.3, 58, .5), (11.4, 65, .42), (13.4, 69, .5), (15.6, 67, .45), (18.1, 65, .6)): put(W, piano(m, 6, v), t, .30, np.sin(t))      # opening motif
    pad((38, 45, 50, 57), 0, 10, .13, bright=700); pad((34, 46, 53, 58), 9, 6., .13, bright=900); pad((36, 48, 52, 55, 60), 13.6, 5.4, .14, bright=1100)
    for t, c in ((18, (41, 53, 57, 60, 65)), (20.8, (36, 55, 60, 64, 67)), (23.6, (38, 53, 57, 62, 69)), (26.4, (34, 53, 58, 62, 65))): pad(c, t, 4., .19, bright=1900, a=1., r=1.6); cho(c[2:], t, 4.2, .06)      # wonder
    ar = ((65, 69, 72, 77), (64, 67, 72, 76), (62, 69, 74, 77), (62, 65, 70, 74))
    for k in range(38): c = ar[min(3, int(k*.29/2.8))]; put(W, piano(c[(0, 1, 2, 3, 2, 1)[k % 6]], 3, .30), 18.2+k*.29, .19, .5*np.sin(k))
    pad((31, 43, 50, 58), 29, 4., .15, bright=700); pad((37, 44, 50, 56), 32, 3.8, .16, bright=800, trem=9.); put(B, sweep(3.2, 160, 3200, 2.6), 32., .30)
    # fight 35.2 - 42.2
    b = .25; o = (38, 38, 41, 38, 44, 38, 41, 37)
    for k in range(27):
        t = 35.2+k*b; g = .85+.15*(k % 4 == 0)
        if t < 41.6: [put(B, spic(o[k % 8]+12*j, g), t, .34 if j else .42) for j in (0, 1)]; put(W, taiko(.9 if k % 4 == 0 else .42 if k % 2 == 0 else .22, 58+6*(k % 3)), t, .42, .3*np.sin(k*2))
    for t, m, v in ((35.2, 26, 1.), (37., 27, 1.), (39.2, 26, .8), (40.4, 25, 1.)): put(B, braam(m, 3., v), t, .17); put(W, hit(2.6, v=v), t, .50)
    pad((50, 56, 62, 63), 37, 3.6, .13, bright=2400, trem=11., a=.4, r=.4); pad((38, 45, 50), 40.4, 3.4, .13, a=.2, r=2.8, bright=700)
    # midnight zone: cold and thin
    pad((26, 38), 42.2, 9.8, .15, bright=420); pad((74, 75, 81), 43, 4.4, .045, bright=3800, vib=.001); pad((73, 80, 86), 46.8, 4.6, .045, bright=3800, vib=.001)
    for t, m in ((43.6, 81), (45.1, 80), (46.9, 86), (48.4, 75), (50., 74)): put(W, piano(m, 6, .3), t, .20, np.sin(t*3))
    # kraken 51.4 - 55.6; the eye opens at 53.2
    pad((26, 33, 38), 51.2, 5.6, .18, bright=520, a=1.2, r=2.); put(B, sweep(1.8, 90, 1800, 2.4), 51.35, .30); put(B, braam(22, 4., 1.), 53.18, .24); put(W, hit(3.4, 66, 24, 1.), 53.18, .7); pad((62, 63, 68), 53.2, 2.6, .10, bright=2600, trem=10., a=.1, r=1.8)
    # abyss
    pad((26, 38, 45), 55.6, 10.6, .13, bright=460); cho((57, 62, 65), 57, 8.5, .055)
    for t, m, v in ((57.8, 62, .42), (60., 69, .36), (62.2, 65, .42), (64.3, 61, .42)): put(W, piano(m, 7, v), t, .27, np.sin(t))
    # hadal zone
    pad((26, 33, 38), 65.8, 5., .17, bright=520); pad((27, 34, 39), 70., 5.2, .18, bright=560); cho((50, 57, 62), 66.4, 4.4, .07); cho((51, 58, 63), 70.6, 4.2, .07); put(W, hit(3.6, 60, 25, .8), 66.1, .5)
    # the unknown
    pad((62, 63), 75., 3.9, .055, bright=3000, trem=8., a=1.6, r=.2); pad((26,), 76.6, 5.6, .18, bright=360); put(B, sweep(1.75, 120, 3400, 2.6), 77.2, .36); put(B, braam(25, 3.2, 1.), 78.95, .24); put(W, hit(3.2, 70, 26, 1.), 78.95, .72)
    pad((25, 37, 44), 80.6, 6.1, .18, bright=620, a=1.6, r=.04); cho((49, 56, 61, 62), 80.8, 5.85, .10); pad((61, 62, 68, 69), 81.4, 5.25, .115, bright=3000, trem=11., a=2.4, r=.03); put(B, sweep(5.4, 70, 3800, 2.8), 81.24, .42)
    for t, m, v in ((82.2, 22, .8), (84.0, 21, .95), (85.4, 21, 1.)): put(B, braam(m, 3.4 if t < 85 else 1.25, v), t, .23); put(W, hit(2.8, 62, 23, v), t, .72 if t < 85 else .6)
    for k in range(9): put(W, taiko(.5, 46), 82.2+k*.5, .5)
    n = int(86.64*SR); M = B+.55*verb(B, 4.2, 3400, 2)+.75*W+.70*verb(W, 5.5, 4200, 3); f = np.ones(N); f[n:] = np.exp(-np.arange(N-n)/SR*16); M *= f[:, None]      # everything stops when the lights die
    E = mix(); put(E, hit(3., 44, 20, 1., .25), 87.85, .95); put(E, braam(14, 2.2, .7), 87.85, .10); return M+E+.5*verb(E, 3., 900, 5)
# ================================================================== sound design
def bubbles(d, rate, seed=0, lo=300, hi=1700):
    r = np.random.default_rng(seed); x = np.zeros((int(d*SR)+SR, 2))
    for _ in range(int(d*rate)): f = lo*(hi/lo)**r.random(); L = .02+.09*r.random(); t = T(L); y = np.sin(TAU*(f*t+f*2.2*t*t))*np.sin(np.pi*t/L)**1.5*r.random()**2; i = int(r.random()*d*SR); p = r.random(); x[i:i+len(y)] += np.stack([y*(1-p), y*p], 1)
    return x
def ping(f=1180, v=1.): t = T(3.2); return (np.sin(TAU*f*t)+.25*np.sin(TAU*f*2.01*t)*np.exp(-t*7))*np.exp(-t*2.6)*np.minimum(1, t/.004)*v
def creak(d, f=95, seed=0): t = T(d); r = 26*(1+1.4*slow(d, 5, seed)); p = np.cumsum(r)/SR; pl = np.exp(-(p % 1)*9); return flt(flt(pl-pl.mean(), [f, f*7], 'bp'), 1500)*env(len(t), .08, .3)*(.4+.6*slow(d, 7, seed+1))
def clank(f=320, d=1.6, v=1., seed=0): r = np.random.default_rng(seed); t = T(d); return (sum(np.sin(TAU*f*q*t+r.random()*6)*np.exp(-t*(5+3*k))/(1+.5*k) for k, q in enumerate((1, 1.51, 2.34, 2.97, 4.13, 5.6, 7.2)))*.5+flt(noise(d), 700)*np.exp(-t*40)*1.6)*v
def roar(d, f=46, v=1., seed=0, gl=.6):
    """Animal roar: rough pulsed source through moving formants."""
    t = T(d); q = t/d; g = f*(1+gl*np.sin(np.pi*q)**1.2)*(1+.10*(slow(d, 11, seed)-.5)); p = TAU*np.cumsum(g)/SR; s = sum(np.sin(p*h+1.7*np.sin(p*.5)*(h > 2))/h**.8 for h in range(1, 26)); s = s*(1-.5*slow(d, 34, seed+2))+.8*flt(noise(d), 1800)*(.4+.6*np.sin(p*.5)**2); x = sum(a*flt(s, [c*.75, c*1.3], 'bp') for c, a in ((130, 1.2), (290, 1.), (620, .55), (1250, .22))); return np.tanh(x*.8)*env(len(t), .10*d, .55*d)*v
def whoosh(d=1.3, f=500, v=1.): t = T(d); return flt(noise(d, 2), [f*.3, f*1.6], 'bp')*(np.sin(np.pi*t/d)**2.2)[:, None]*v
def sfx():
    A, W = mix(), mix(); t = T(D)
    sea = flt(noise(D, 2), [180, 2600], 'bp')*np.stack([.25+.75*slow(D, .32, 5)**2, .25+.75*slow(D, .32, 6)**2], 1); ship = sum(np.sin(TAU*f*t+k)*a for k, (f, a) in enumerate(((31, .5), (62.3, .35), (93.4, .16), (124.7, .10))))*(.8+.2*slow(D, 3, 8)); wind = flt(noise(D, 2), [220, 900], 'bp')*(.3+.7*slow(D, .5, 9)**2)[:, None]
    g = np.interp(t, [0, 1.2, 14.4, 16.4, 16.9, 17.3, 90], [0, 1, 1, 1.1, .5, 0, 0]); A += (sea*.17+wind*.07+ship[:, None]*.05)*g[:, None]
    put(W, creak(1.3, 150, 3), 9.2, .16, -.2); put(W, clank(210, 2., 1., 1), 11.05, .26); put(W, clank(480, 1., .6, 2), 11.25, .16, .2); put(W, clank(150, 1.4, .6, 9), 5.1, .10, -.5)
    d = 4.9; tt = T(d); mot = sum(np.sin(TAU*np.cumsum(f*(1+.06*np.minimum(1, tt/.5)))/SR)/(k+1) for k, f in enumerate((88, 177, 265, 441)))*(.75+.25*np.sin(TAU*13*tt)); put(A, flt(mot, 1600)*env(len(tt), .5, .5), 11.5, .050, .3)      # winch
    for k in range(8): put(W, ping(1900+60*k, .3)[:SR//3]*np.exp(-T(1/3)*22), 12.0+k*.35, .05, .4)      # cabin beeps
    sp = noise(2.6, 2)*np.exp(-T(2.6)*2.1)[:, None]; put(W, flt(sp, 5200)*np.minimum(1, T(2.6)/.05)[:, None], 16.45, .30); put(W, hit(1.8, 90, 38, .8), 16.5, .45); put(A, bubbles(3.2, 170, 1), 16.6, .34)
    u = np.interp(t, [0, 16.6, 17.4, 86.55, 86.75, 90], [0, 0, 1, 1, .0, 0]); deep = np.interp(t, [17, 30, 45, 60, 75, 86], [.5, .7, .85, 1, 1.15, 1.2]); A += (flt(noise(D, 2), 170)*1.5*deep[:, None]+flt(noise(D, 2), [200, 700], 'bp')*.10+(np.sin(TAU*41*t)*.05*deep*(.6+.4*slow(D, .4, 3)))[:, None])*u[:, None]*.20
    for a, n, r in ((21.5, 3, 40), (26, 2.5, 35), (33.5, 1.5, 25), (55.8, 3, 20), (72.6, 2., 30)): put(A, bubbles(n, r, int(a)), a, .13)
    def whale(d, f0, f1, s): q = T(d); p = TAU*np.cumsum(f0+(f1-f0)*np.sin(np.pi*q/d)**1.5+9*np.sin(TAU*3.1*q))/SR; return (np.sin(p)+.4*np.sin(2*p)+.15*np.sin(3*p))*env(len(q), .4, .8)*(.7+.3*slow(d, 6, s))
    put(W, whale(3.2, 190, 330, 1), 22.7, .055, -.5); put(W, whale(2.4, 330, 240, 2), 26.8, .040, .5)
    for a, v in ((30.6, .6), (33.4, .5), (44.6, .45), (48.2, .45), (56.6, .6), (60.9, .5), (67., .6), (71.2, .5)): put(W, ping(1180, v), a, .085, .15)
    for a, f, s in ((31.8, 110, 1), (47.4, 85, 2), (63.5, 80, 3), (68.8, 70, 4), (73.1, 75, 5), (76.2, 66, 6), (83.4, 60, 7)): put(W, creak(1.9, f, s), a, .20, np.sin(s*2))      # hull under pressure
    sh = lambda d_, s: flt(noise(d_, 2), [2400, 7500], 'bp')*(slow(d_, 9, s)**3)[:, None]; put(W, sh(9, 1)*env(9*SR, 2, 2)[:, None], 42.4, .035)      # living light
    # fight
    put(W, whoosh(1.8, 260, 1.), 35.3, .55); put(W, roar(1.5, 52, 1., 1), 36.2, .20); put(W, whoosh(.8, 500), 36.9, .5); put(W, hit(1.4, 100, 34, .9), 37.0, .45); put(A, bubbles(5.2, 150, 7, 180, 1400), 37., .34); put(W, whoosh(1.1, 380), 38., .5); put(W, roar(1.3, 60, 1., 2, .9), 38.0, .22, -.2)
    put(W, hit(1.2, 130, 40, 1., 1.2), 39.66, .75); cr = sum(np.roll(np.r_[clank(700+90*k, .3, .3, k), np.zeros(SR//2)], int(k*.022*SR)) for k in range(5)); put(W, flt(cr, 2200), 39.66, .22); put(W, roar(1.2, 72, 1., 3, 1.), 39.8, .24); put(W, whoosh(1.6, 200), 40.4, .6); put(W, roar(2., 40, .9, 4, .3), 40.7, .20)
    # kraken
    put(W, roar(3.2, 30, .9, 5, .25), 51.7, .26); put(W, whoosh(1.7, 170), 52.6, .40); sq = flt(noise(.5), [300, 1500], 'bp')*env(SR//2, .1, .3)*(slow(.5, 60, 2)**2); put(W, sq, 53.15, .35)
    for k in range(5): put(W, creak(.5, 200, 20+k), 54.1+.31*k, .10, .3)
    # touchdown
    put(W, hit(1.5, 70, 32, .7), 73.65, .5); put(W, flt(noise(2.6, 2), 500)*env(int(2.6*SR), .1, 2.2)[:, None], 73.65, .28)
    # the unknown: sonar contact quickens
    for k, a in enumerate((75.15, 75.85, 76.4, 76.8)): put(W, ping(1180, .8), a, .12, .1); put(W, ping(860, .6), a+.24-.03*k, .10, -.3)
    put(W, whoosh(1.9, 220, 1.), 77.7, .75); put(W, roar(1.5, 50, 1.2, 8, .8), 78.65, .42); put(W, hit(1.6, 80, 30, .8), 79.2, .45); put(W, roar(1.6, 36, .6, 9, .2), 80.3, .20)
    put(W, roar(4.4, 19, 1.3, 10, .25), 81.2, .55); put(W, roar(1.1, 78, 1., 11, 1.), 82.75, .32, .3); put(W, whoosh(1.7, 300, 1.), 82.9, .85); put(A, bubbles(2., 120, 12, 180, 1100), 83., .30); put(W, roar(1.95, 17, 1.4, 13, .35), 84.6, .62)
    for a, d_ in ((86.05, .08), (86.30, .10)): bz = np.sign(np.sin(TAU*100*T(d_)))*env(int(d_*SR), .005, .03); put(W, flt(bz, 2500), a, .10); put(W, clank(1500, .25, .4, 4), a, .06)
    k = np.exp(-np.maximum(np.arange(N)/SR-86.6, 0)*14)[:, None]; A *= k; W *= k      # dead
    pd = T(.55); put(W, np.sin(TAU*np.cumsum(420*np.exp(-pd*5)+30)/SR)*np.exp(-pd*4), 86.62, .22); put(W, clank(95, .8, .7, 6), 86.62, .28)
    return A+W+.35*verb(W, 3.2, 2600, 9)+.10*verb(A, 2., 2200, 10)
if __name__ == "__main__":
    O = sys.argv[1]; w = sys.argv[2] if len(sys.argv) > 2 else 'both'
    for n, f in (('music', score), ('sfx', sfx)):
        if w in (n, 'both'): x = f(); x = flt(x, 24, 'hp'); print(n, 'peak', np.abs(x).max().round(2)); sf.write(f"{O}/{n}.wav", x.astype(np.float32), SR, subtype='FLOAT')
