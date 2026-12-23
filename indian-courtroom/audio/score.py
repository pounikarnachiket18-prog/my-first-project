"""Original suspense score, synthesised from scratch and cut to the story beats. score(S, E, D, SR) -> stereo array
D minor: uneasy piano and drone -> ticking questions -> climbing strings while the order is read -> silence for the knock -> door burst and pistol -> cold ending"""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
def score(S, E, D, SR=48000):
    rng = np.random.default_rng(21); N = int(D*SR); M = np.zeros((N, 2)); hz = lambda n: 440*2**((n-69)/12); tt = lambda d: np.arange(int(d*SR))/SR
    def filt(x, lo=None, hi=None, o=2):
        if lo: x = sosfilt(butter(o, lo, 'hp', fs=SR, output='sos'), x, axis=0)
        if hi: x = sosfilt(butter(o, hi, 'lp', fs=SR, output='sos'), x, axis=0)
        return x
    def put(x, t, g, pan=0.):
        i = int(t*SR)
        if i < 0: x = x[-i:]; i = 0
        x = x[:max(0, N-i)]; a = (pan+1)*np.pi/4
        if x.ndim == 1: x = np.stack([x*np.cos(a), x*np.sin(a)], 1)*1.41
        M[i:i+len(x)] += x*g
    def env(n, a, r): e = np.ones(n); a, r = min(int(a*SR), n//2), min(int(r*SR), n//2); e[:a] = np.sin(np.linspace(0, np.pi/2, a))**2; e[n-r:] = np.cos(np.linspace(0, np.pi/2, r))**2; return e
    def strings(n, d, a=.6, r=.8, hi=1800, trem=0., bend=0., voices=5):
        """a small bowed section"""
        t = tt(d); o = np.zeros((len(t), 2))
        for k in range(voices):
            f = hz(n+rng.normal()*.07)*2**(bend*(t/d)/12)*(1+.0032*np.sin(2*np.pi*(5+rng.normal()*.5)*t+rng.uniform(0, 6))*np.minimum(1, t/.7)); p = np.cumsum(f)/SR+rng.uniform(); x = 2*(p % 1)-1
            if trem: x = x*(1-trem*(.5+.5*np.sin(2*np.pi*(11+rng.normal())*t+rng.uniform(0, 6))))
            q = (k/(voices-1)*2-1)*.7; o += np.stack([x*np.cos((q+1)*np.pi/4), x*np.sin((q+1)*np.pi/4)], 1)
        return filt(o, max(35, hz(n)*.7), hi, 2)*env(len(t), a, r)[:, None]/voices
    def spic(n, v=1.):
        """short bowed cello note"""
        t = tt(.30); x = sum(2*((hz(n)*c*t+rng.uniform()) % 1)-1 for c in (.997, 1, 1.004))/3; return (filt(x, 60, 900+1300*v)*np.exp(-t*13)+filt(rng.normal(size=len(t)), 900, 3500)*np.exp(-t*60)*.10)*np.minimum(1, t/.006)*v
    def piano(n, d=3.2): t = tt(d); f = hz(n); return sum(np.sin(2*np.pi*f*k*np.sqrt(1+.0004*k*k)*t)*np.exp(-t*(.9+k*.75))/k**1.45 for k in range(1, 9))*np.minimum(1, t/.003)
    def boom(d=2.4, f0=38): t = tt(d); return np.tanh((np.sin(2*np.pi*(f0*t+9*(1-np.exp(-t*16))))*np.exp(-t*2.1)+filt(rng.normal(size=len(t)), 60, 420)*np.exp(-t*9)*1.4)*1.5)*np.minimum(1, t/.003)
    def drum(v=1.): t = tt(.55); return (np.sin(2*np.pi*(62*t+4*(1-np.exp(-t*32))))*np.exp(-t*9)+filt(rng.normal(size=len(t)), 120, 900)*np.exp(-t*30)*.7)*np.minimum(1, t/.002)*v
    def braam(n, d=2.6):
        t = tt(d); o = 0
        for m, g in ((n, 1), (n+.12, .8), (n+12, .5), (n+7, .35), (n-12, .7)): o = o+g*(2*((hz(m)*t+rng.uniform()) % 1)-1)
        c = np.exp(-t*1.6); return np.tanh((filt(o, 30, 320)*1.1+filt(o, 200, 1500)*c*.8)*.8)*np.minimum(1, t/.03)*np.exp(-t*1.15)*env(len(t), .001, .5)
    def riser(d): t = tt(d); u = t/d; w = filt(rng.normal(size=(len(t), 2)), 400, 5000)*(u**3)[:, None]*.35; f = hz(62)*2**(u**1.6*1.0); s = np.sin(2*np.pi*np.cumsum(f)/SR)+.6*np.sin(2*np.pi*np.cumsum(f*1.0595)/SR); return w+np.stack([s, s], 1)*(u**2*.18*(1-.5*(.5+.5*np.sin(2*np.pi*(6+8*u)*t))))[:, None]
    def tick(): t = tt(.03); return filt(rng.normal(size=len(t)), 2500, 8000)*np.exp(-t*230)
    quiet = S["S20"]-.28                                                         # everything stops just before the knock
    # low pedal
    t = np.arange(N)/SR; ped = sum(g*np.sin(2*np.pi*f*t+.5*np.sin(2*np.pi*.13*t+f)) for f, g in ((36.7, .8), (73.4, .5), (73.8, .5), (110.1, .16)))
    lv = np.interp(t, [0, .8, S["S09"], S["S16"], quiet-.06, quiet, S["S22"]-.02, S["S22"], S["S25"], S["S25"]+.3, S["S27"], D-1.4, D-.1], [0, 1, .75, 1., 1.35, 0, 0, 1.3, 1.5, .8, .9, .8, 0]); M += np.stack([ped, ped], 1)*lv[:, None]*.055
    # chords, two bars each; the tail of every one overlaps the next
    def chords(x0, b, seq, g, step, **k):
        i = 0
        a_ = x0
        while a_ < b-.3:
            d = min(step, b-a_); [put(strings(n, d+.7, **k), a_, g) for n in seq[i % len(seq)]]; a_ += d; i += 1
    Dm, Bb, Gm, A = (50, 57, 65), (46, 58, 65), (43, 58, 62), (45, 57, 61)
    chords(S["S01"]+.3, S["S09"], (Dm, Bb, Gm, A), .055, 4.2, hi=1100, a=1.2)
    chords(S["S09"], S["S16"], (Dm, Gm, Bb, A), .050, 4.2, hi=1200, a=1.0, trem=.35)
    a, b = S["S16"], quiet; n = 5; [put(strings(m+i, (b-a)/n+(.35 if i < n-1 else 0), a=.35, r=.35 if i < n-1 else .02, hi=1300+350*i, trem=.55), a+i*(b-a)/n, .046+.009*i) for i in range(n) for m in (50, 57, 65)]       # climbs a semitone at a time
    put(strings(86, S["S22"]-S["S21"]+.05, a=1.2, r=.03, hi=5200, trem=.7, bend=1.), S["S21"], .050)       # one thin high note while they turn round
    chords(S["S22"], S["S25"], ((38, 50, 53, 62), (39, 51, 54, 63)), .075, 1.8, hi=2600, a=.05, trem=.5)
    put(strings(81, S["S25"]-S["S24"], a=.1, r=.05, hi=5200, trem=.8, bend=.6), S["S24"], .05); put(strings(82, S["S25"]-S["S24"], a=.1, r=.05, hi=5200, trem=.8, bend=.6), S["S24"], .05)
    chords(S["S25"]+.35, S["S27"], (Dm, Bb), .040, 3.2, hi=900, a=1.0); chords(S["S27"], D-.25, ((43, 58, 62), (38, 50, 57, 62)), .058, 1.8, hi=1300, a=.5)
    # cello figure: enters with the questions, doubles up while the order is read, full weight with the police
    def ost(a, b, beat, g0, g1, fig):
        i = 0; x = a
        while x < b-.05: u = (x-a)/(b-a); put(spic(fig[i % len(fig)]+(int(u*3) if fig is RD else 0), .55+.45*(i % 4 == 0)), x, g0+(g1-g0)*u, -.25+.1*(i % 2)); i += 1; x += beat
    Q = (38, 45, 50, 45, 38, 45, 51, 45); RD = (38, 50, 45, 50, 41, 50, 45, 51)
    ost(S["S04"], S["S06"], .50, .06, .10, Q); ost(S["S09"], S["S16"], .36, .09, .16, Q); ost(S["S16"], quiet, .24, .15, .30, RD); ost(S["S22"], S["S25"]-.05, .18, .32, .38, RD)
    x = S["S02"]
    while x < quiet: put(tick(), x, .045 if x < S["S16"] else .07, .45*(-1)**int(x*2)); x += .5
    # drums tighten towards the knock
    x = S["S09"]
    while x < quiet-.2: k = np.interp(x, [S["S09"], S["S16"], S["S19"], quiet], [2.0, 1.2, .72, .48]); put(drum(), x, np.interp(x, [S["S09"], S["S16"], quiet], [.12, .20, .34])); x += k
    x = S["S22"]
    while x < S["S25"]-.1: put(drum(), x, .34); put(drum(.6), x+.36, .30, .3); x += .72
    # piano: two uneasy notes for the judge's secret, again at the end
    for a, ns in ((S["S01"]+.05, (62, 65)), (S["S03"], (62, 61)), (S["S05"], (57, 58)), (S["S08"], (62, 65)), (S["S13"], (62, 61)), (S["S18"], (57, 58)), (S["S26"]+.1, (62, 65)), (S["S27"]+.1, (62, 61))): put(piano(ns[0]), a, .085, -.2); put(piano(ns[0]-12), a, .05, -.2); put(piano(ns[1]), a+.62, .075, .2)
    # hits
    for a, g in ((S["S01"], .32), (S["S04"], .20), (S["S08"], .30), (S["S16"], .28), (S["S22"], .50), (S["S24"], .52), (S["S25"], .22)): put(boom(), a, g)
    put(braam(38), S["S08"], .10); put(braam(38), S["S22"], .24); put(braam(37, 2.2), S["S24"], .28); put(riser(2.6), quiet-2.6, .55); put(riser(1.3), S["S08"]-1.3, .20); put(riser(1.0), S["S22"]-1.0, .32)
    last = D-2.0; put(boom(2.0, 34), last, .40); put(piano(38, 2.), last, .13); put(piano(50, 2.), last, .09)
    # hall, then a clean stop before the knock and at the husband's line
    q = tt(2.4); ir = filt(rng.normal(size=(len(q), 2)), 140, 4200)*np.exp(-q*2.9)[:, None]; ir /= np.sqrt((ir**2).sum(0)); W = M+.30*np.stack([fftconvolve(M[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
    gate = np.interp(t, [quiet-.02, quiet+.10, S["S21"], S["S21"]+.01], [1, .10, .10, 1]); W *= gate[:, None]; W *= np.interp(t, [S['S04'], S['S06'], S['S07'], S['S08']-.1, S['S08'], S['S09'], S['S15'], S['S16'], S['S19'], quiet, S['S22'], S['S25'], S['S25']+.3], [1, 1.6, 1.6, 1.4, 1, 1.45, 1.35, .95, .9, 1.05, .55, .55, 1.1])[:, None]; W *= np.interp(t, [0, .02, D-.7, D-.03], [0, 1, 1, 0])[:, None]; return filt(W, 28)
