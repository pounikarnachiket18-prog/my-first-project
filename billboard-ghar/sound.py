"""Full sound mix, locked to the shot times in blender/film.py. Library recordings (assets/sfx) plus sounds and music synthesised here.
python sound.py -> out/mix.wav, out/sfx.wav, out/music.wav"""
import os, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
P = os.path.dirname(os.path.abspath(__file__)); SR = 48000; DUR = 62.2; N = int(SR*DUR); rg = np.random.default_rng(7); os.makedirs(P+'/out', exist_ok=True)
def load(n): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{P}/assets/sfx/{n}.flac', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
L = {n: load(n) for n in 'bed1 bed2 birds boom car1 carhwy fall1 horn idle rain1 rain2 semi1 thunder whoosh wind'.split()}; L = {k: v/(np.sqrt(np.mean(v**2))+1e-9)*.1 for k, v in L.items()}
fx, mu = np.zeros((N, 2)), np.zeros((N, 2)); T = lambda d: np.arange(int(d*SR))/SR; ns = lambda d: rg.normal(0, 1, int(d*SR))
def flt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'hp', fs=SR, output='sos'), x)
    if hi: x = sosfilt(butter(o, hi, 'lp', fs=SR, output='sos'), x)
    return x
def put(x, t, g=1., pan=0., bus=None):
    bus = fx if bus is None else bus; i = int(t*SR); x = x[max(0, -i):]; i = max(0, i); x = x[:N-i]; a = (pan+1)*np.pi/4; bus[i:i+len(x), 0] += x*g*np.cos(a)*1.41; bus[i:i+len(x), 1] += x*g*np.sin(a)*1.41
def loop(n, t0, t1, g, lo=None, hi=None, fi=.15, fo=.15, pan=0.):
    s = L[n]; f = int(.4*SR); d = int((t1-t0)*SR); out = np.zeros(d+len(s)); p = 0; w = np.ones(len(s)); w[:f] = np.sin(np.linspace(0, np.pi/2, f)); w[-f:] = np.cos(np.linspace(0, np.pi/2, f))
    while p < d: out[p:p+len(s)] += s*w; p += len(s)-f
    x = flt(out[:d], lo, hi); a, b = int(fi*SR), int(fo*SR); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); put(x, t0, g, pan)
def res(f, d, q=1.): return np.sin(2*np.pi*f*T(d))*np.exp(-T(d)*q)
def step(wood=False): d = .16; x = flt(ns(d), 80, 900 if wood else 1500)*np.exp(-T(d)*45)*.5; return x+(res(118, d, 30)*.5+res(240, d, 45)*.25 if wood else res(70, d, 45)*.3)
def clank(f=620, d=.5): return sum(res(f*k, d, 7+4*i)*a for i, (k, a) in enumerate(((1, .5), (2.76, .35), (5.4, .2), (8.9, .1))))+flt(ns(d), 2000)*np.exp(-T(d)*90)*.25
def ham(): return res(210, .25, 26)*.7+res(430, .25, 34)*.3+flt(ns(.25), 900, 6000)*np.exp(-T(.25)*85)*.6
def clink(f=2900): return res(f, .5, 13)*.4+res(f*1.53, .5, 18)*.25+res(f*2.4, .5, 26)*.12
def squeak(d, f0, f1): t = T(d); f = np.linspace(f0, f1, len(t))+30*np.sin(t*60); x = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.3; return flt(x, 500, 4200)*np.sin(np.pi*t/d)**.6
def pop(f=420): t = T(.14); return np.sin(2*np.pi*(f*t+900*t*t))*np.exp(-t*28)
def whoosh(d=.45, g=1.): x = ns(d); e = np.sin(np.pi*T(d)/d)**2; return flt(x, 350, 3200)*e*.35*g
def creak(d=.5, f=180): t = T(d); ph = np.cumsum(f*(1+.35*np.sin(t*9))+rg.normal(0, 25, len(t)))/SR; return flt(np.maximum(0, np.sin(2*np.pi*ph))**8, 200, 2600)*np.sin(np.pi*t/d)
def rip(d): t = T(d); return flt(ns(d), 300, 3000)*(.35+.65*np.abs(np.sin(t*55)))*np.sin(np.pi*t/d)**.5*.3
def snore(): d = 1.3; t = T(d); return flt(ns(d)*(.5+.5*np.sign(np.sin(2*np.pi*32*t)))*np.sin(np.pi*t/d)**2, 90, 700)*1.1
def crick(t0, t1, g):
    for k, (f, pan, per) in enumerate(((4300, -.6, .62), (4750, .5, .81), (3900, .1, 1.13))):
        t = t0+.1*k
        while t < t1-.3: x = np.concatenate([np.sin(2*np.pi*f*T(.028))*np.hanning(int(.028*SR)) if i % 2 == 0 else np.zeros(int(.016*SR)) for i in range(8)]); put(x, t, g, pan); t += per*rg.uniform(.9, 1.1)
def sip(): d = .42; t = T(d); return flt(ns(d), 1800, 6500)*np.sin(np.pi*t/d)**2*(.6+.4*np.sin(t*190))*.28
def crowd(d, up): t = T(d); e = np.interp(t, *zip(*up)); return (flt(ns(d), 350, 1300)+.5*flt(ns(d), 1500, 2800))*e*.22
# ---- ambience by scene
loop('bed2', 0, 21.5, .30, fi=.02); loop('birds', 0, 19.8, .20, 900, fi=.05); loop('wind', 0, 8.6, .16, hi=1000); loop('wind', 11.9, 15.7, .85, hi=1600, fi=.5, fo=.5)
loop('rain2', 20.0, 24.5, .55, fi=.25, fo=1.2); loop('rain1', 20.0, 26.9, .38, fi=.25, fo=.9); put(L['thunder'], 19.9, 1.3); loop('bed2', 26.4, 32.4, .30); loop('birds', 26.6, 32.0, .24, 900, fi=.6)
loop('bed1', 32.0, 46.9, .22, hi=2600, fi=.5); crick(32.3, 46.6, .024); loop('bed2', 46.5, 62.2, .32, fi=.4, fo=.8); loop('birds', 46.7, 62.2, .24, 900)
# ---- traffic seen on screen
for n, t, g, p in (('semi1', .6, .75, -.2), ('horn', 2.1, .45, .3), ('car1', 1.2, .45, .2), ('car1', 12.4, .25, .4), ('carhwy', 17.0, .18, -.3), ('carhwy', 28.0, .25, .3), ('semi1', 33.0, .6, .2), ('carhwy', 46.9, .5, .2), ('semi1', 46.6, .6, -.3), ('horn', 48.1, .45, -.2), ('car1', 52.6, .2, .4), ('carhwy', 56.2, .25, .2)): put(L[n], t, g, p)
# ---- camera flights
for t, d, g in ((.55, .9, .7), (2.7, .8, .8), (4.0, .6, .5), (12.0, .5, .5), (14.05, .45, .6), (26.9, .7, .6), (33.1, .8, .7), (35.3, .8, .9), (40.45, .5, .7), (42.6, .5, .5), (44.9, .5, .7), (46.5, .9, .9), (48.9, .7, .6), (50.5, .6, .7), (55.7, .7, .7)): put(whoosh(d), t, g)
# ---- bamboo ladder, steel beam
def bam(): return res(330, .2, 24)*.5+res(720, .2, 34)*.25+flt(ns(.2), 400, 3000)*np.exp(-T(.2)*60)*.3
for t in (.06, .26, .46, .66): put(bam(), t, .45, .1)
for t in (1.02, 1.24, 1.5): put(clank(300, .4), t, .14)
for t in np.arange(3.9, 8.1, .56): put(clank(260, .35), t, .11); put(creak(.3, 190), t+.2, .07)
# ---- planks, braces, tarpaulin, tank
for i in range(34): put(step(True)*1.2, 8.50+.021*i, .36, rg.uniform(-.4, .4))
put(whoosh(.5), 8.3, .8); put(step(True)*1.6, 8.80, .7)
for t in (9.4, 9.8, 10.9, 11.05, 11.25, 12.7, 13.2, 13.75, 14.3, 14.85, 15.7, 15.95): put(step(True), t, .4)
for i, t in enumerate((12.3, 12.85, 13.4, 13.95, 14.5, 15.05)): put(creak(.6, 110+20*(i % 3)), t, .55, .3*(-1)**i)
for i in range(4): put(clank(480-40*i, .7), 16.62+.13*i, .36, .2*(-1)**i); put(ham(), 16.63+.13*i, .4)
for t in (17.9, 18.12, 18.34): put(clank(560, .4), t, .15)
put(rip(.9), 21.45, .9); put(whoosh(.9, 1.2), 21.5, .9); put(flt(ns(.3), 60, 500)*np.exp(-T(.3)*16)*.6, 22.4, .9); [put(pop(600), 22.75+.06*i, .12) for i in range(4)]
for t in np.arange(22.5, 26.6, .09): put(res(rg.uniform(300, 800), .06, 70)*.5, t+rg.uniform(0, .07), .12, rg.uniform(-.8, .8))
put(whoosh(.4), 23.28, .8); put(res(74, .8, 7)+res(150, .8, 12)*.5, 23.70, .8); put(ham(), 23.70, .4); put(pop(380), 24.1, .25)
[put(step(True), t, .34) for t in (23.8, 24.0, 24.2, 24.4, 24.6, 24.8, 25.2, 25.35)]; put(squeak(.22, 1300, 1700), 25.02, .12)
d = 1.55; put(flt(ns(d), 1200, 7500)*np.minimum(1, np.minimum(T(d)/.08, (d-T(d))/.2))*.22, 25.2, .9)
# ---- the climber, the saw, the fall
[put(bam(), t, .22, .2) for t in np.arange(27.0, 29.5, .25)]; [put(step(True), t, .36) for t in np.arange(26.8, 28.2, .2)]
for t in np.arange(28.5, 29.7, 1/6.2): put(flt(ns(.13), 900, 5200)*np.sin(np.pi*T(.13)/.13)*.38, t, .8)
put(ham()*1.3, 29.72, .6); put(creak(.5, 240), 29.72, .9); t_ = T(1.0); put(np.sin(2*np.pi*np.cumsum(1500-900*t_)/SR)*.22*np.sin(np.pi*t_)**.5, 29.85, .45, .2); put(whoosh(.7), 29.95, .9)
put(flt(ns(.5), 120, 1800)*np.exp(-T(.5)*9)*.5, 30.68, .9, .3); put(bam()*1.3, 30.62, .6, .3)
put(whoosh(.35), 30.2, .6); [put(bam(), 30.3+.05*i, .26) for i in range(7)]; [put(creak(.18, 320), t, .35) for t in np.arange(30.95, 31.6, .21)]
# ---- night: floodlights, plug, lamp, furniture
put(clank(200, .9), 34.85, .5); put(res(100, 1.2, 2.5)*.5+res(200, 1.2, 3)*.25, 34.86, .30); put(pop(200), 34.88, .3)
put(clank(900, .2), 35.90, .3); put(flt(ns(.08), 3000)*np.exp(-T(.08)*40), 35.92, .5); [put(step(True), t, .34) for t in np.arange(36.4, 37.15, .2)]
put(pop(420), 36.75, .3); put(step(True)*1.5, 36.80, .6); put(pop(520), 36.9, .25); put(clank(1400, .15), 37.38, .25); put(clink(1800), 37.42, .2)
put(whoosh(.45), 37.72, .6); put(step(True)*1.6, 38.25, .7); put(clank(500, .4), 37.98, .2); put(step(True)*1.5, 38.42, .6); put(flt(ns(.2), 2500)*np.exp(-T(.2)*18), 38.5, .25); [put(pop(f), t, .2) for f, t in ((450, 38.75), (560, 39.0), (640, 39.2))]; put(clank(1100, .5), 38.95, .25); put(step(True)*1.2, 38.85, .5)
d = 1.35; t_ = T(d); put((flt(ns(d), 500, 5200)*(.5+.5*np.sign(np.sin(2*np.pi*46*t_)))*.35+np.sign(np.sin(2*np.pi*92*t_))*.05)*np.minimum(1, np.minimum(t_/.06, (d-t_)/.05)), 39.15, .75, .1)
put(creak(.55, 260), 40.60, .7, -.2); put(step(True)*1.4, 41.0, .5, -.3); put(pop(520), 41.25, .15)
for i in range(6): put(clink(2200+230*i), 44.40+.05*i, .07, .5*(-1)**i)
# ---- the hoarding's eyes: they slide with the traffic, sleep, wake up, wink
def slide(d, a, b): t = T(d); f = np.linspace(a, b, len(t)); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)**.5*.22
for t in (3.08, 35.23, 35.40, 43.83, 48.13): put(pop(700), t, .20, -.1); put(pop(520), t+.09, .14, -.1)
put(slide(.8, 420, 640), 1.95, .22); put(slide(1.2, 420, 660), 47.7, .20); put(slide(.25, 500, 760), 43.0, .2)
put(snore(), 33.3, .5); put(pop(900), 34.90, .45)
# ---- the hoarding grows
d = .5
for i, t in enumerate((58.55, 59.2, 59.85)): put(creak(.45, 120+25*i), t, .9); put(clank(220+40*i, .8), t+.38, .5); put(res(60, .6, 8), t+.36, .7); put(slide(.42, 330*1.26**i, 660*1.26**i), t, .55); put(flt(ns(.4), 1500, 6000)*np.sin(np.pi*T(.4)/.4)*.25, t, .6)
put(flt(ns(1.9), 40, 220)*np.sin(np.pi*T(1.9)/1.9)*1.2, 58.3, .55)
for i, t in enumerate((58.68, 58.95, 59.3, 59.55, 59.95, 60.08)): put(pop(420+70*i), t, .28, .2)
put(crowd(1.5, [(0, 0), (.25, .9), (.9, .8), (1.5, 0)]), 60.65, .35); put(pop(600), 61.22, .3); put(clink(2637), 61.34, .45); put(clink(3951), 61.38, .25)
# ---- cricket, then morning and the two stubborn men
put(crowd(2.3, [(0, .25), (.55, .3), (.8, 1.), (1.7, .8), (2.3, 0)]), 44.75, .55, .2); put(ham()*.5, 45.35, .3, .2)
for k, t in ((0, 50.0), (1, 56.62)): put(whoosh(.5), t-.42, 1.); put(res(52, .9, 6)*1.1+flt(ns(.9), 60, 900)*np.exp(-T(.9)*9)*.6, t, 1.1, .2); put(L['boom'], t, .9)
loop('rain1', 52.15, 53.4, .30, fi=.1, fo=.2); loop('wind', 53.2, 55.2, .5, hi=1500, fi=.2, fo=.5); put(crowd(1.5, [(0, 0), (.25, .9), (.9, .8), (1.5, 0)]), 56.55, .35)
# ---- original music: plucked strings, hand drum and a soft drone in D, composed for this film
def pluck(f, d=1.4, b=.5):
    n = int(SR/f); y = np.zeros(int(d*SR)); y[:n] = flt(rg.uniform(-1, 1, n), None, 5200)
    from scipy.signal import lfilter
    return lfilter([1.], np.r_[1., np.zeros(n-1), -.994*b, -.994*(1-b)], y)*np.exp(-T(d)*1.2)
nt = lambda s: 146.83*2**(s/12)
def dha(): return res(92, .35, 11)*.9+res(190, .35, 24)*.3
def na(): return res(410, .16, 30)*.5+flt(ns(.16), 1500, 7000)*np.exp(-T(.16)*90)*.22
def drone(t0, t1, g, notes=(0, 7)): t = T(t1-t0); e = np.minimum(1, np.minimum(t/.8, (t1-t0-t)/.8)); x = sum(np.sin(2*np.pi*nt(s-12)*k*t+s)*.5/k**1.6 for s in notes for k in range(1, 7)); put(x*e*(.9+.1*np.sin(t*4)), t0, g, 0, mu)
def groove(t0, t1, bpm, mel, g=.10, drums=True):
    b = 60/bpm/2; t = t0; i = 0
    while t < t1-.05:
        s = mel[i % len(mel)]
        if s is not None: put(pluck(nt(s+12)), t, g, .25*(-1)**i, mu)
        if drums: (i % 8 in (0, 3, 6)) and put(dha(), t, .26, -.1, mu); (i % 8 in (2, 4, 5, 7)) and put(na(), t, .15, .15, mu)
        t += b; i += 1
groove(0, 8.3, 112, [0, None, 4, 7, 9, 7, 4, 2, 0, None, 4, 7, 12, 11, 9, 7], .09, True); groove(8.8, 11.9, 126, [0, 4, 7, 9, 7, 4, 2, 4]); drone(11.9, 15.7, .05, (0, 1)); groove(15.7, 19.6, 126, [0, 4, 7, 12, 11, 9, 7, 4]); drone(19.6, 21.8, .045, (0, 3)); groove(22.4, 26.8, 118, [7, None, 9, 7, 4, None, 2, 4, 7, None, 12, 11, 9, 7, 4, None]); groove(26.9, 29.7, 100, [0, None, 0, 3, None, 2, 0, None], .08); groove(30.9, 32.2, 126, [0, 4, 7, 12]); drone(32.2, 37.3, .045, (0, 3)); groove(37.45, 40.5, 126, [0, 4, 7, 9, 12, 9, 7, 4, 2, 5, 9, 11, 9, 7, 5, 4]); groove(41.0, 46.5, 104, [7, None, 9, 12, None, 11, 9, 7, 4, None, 7, 9, None, 7, 4, 2], .11); groove(47.0, 52., 112, [0, None, 4, 7, 9, 7, 4, 2]); drone(52, 56.3, .05, (0, 7)); groove(52.1, 55.9, 90, [0, None, None, 3, None, None, 2, None], .08, False); groove(56.62, 58.3, 132, [0, 4, 7, 12, 11, 12, 7, 12], .13); groove(60.45, 61.9, 132, [0, 4, 7, 12, 16, 12, 19, 24], .14)
ir = rg.normal(0, 1, int(.9*SR))*np.exp(-T(.9)*7); ir = flt(ir, 200, 5000); ir /= np.sqrt((ir**2).sum()); mu = mu+.16*np.stack([fftconvolve(mu[:, c], ir)[:N] for c in (0, 1)], 1)
def w(n, x): x = np.clip(x, -1, 1); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *(['-af', 'loudnorm=I=-15:TP=-2:LRA=9,aresample=48000,alimiter=limit=.80:level=false'] if n == 'mix' else []), '-ar', str(SR), '-c:a', 'pcm_s16le', f'{P}/out/{n}.wav'], input=x.astype(np.float32).tobytes(), check=True)
fade = np.ones(N); fade[-int(.8*SR):] = np.linspace(1, 0, int(.8*SR)); m = (fx+mu*.9)*fade[:, None]; rms = lambda x: np.sqrt((x**2).mean()); print('fx', rms(fx), 'music', rms(mu), 'peak', abs(m).max()); g = .115/rms(m); lim = lambda x: np.tanh(x*1.05)/1.02; w('mix', lim(m*g)*.93); w('sfx', lim(fx*fade[:, None]*g)*.93); w('music', lim(mu*fade[:, None]*g)*.93)
