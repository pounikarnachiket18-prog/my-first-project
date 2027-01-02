"""Full sound mix, locked to the shot times in blender/film.py. Library recordings (assets/sfx) plus sounds and music synthesised here.
python sound.py -> out/mix.wav, out/sfx.wav, out/music.wav"""
import os, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
P = os.path.dirname(os.path.abspath(__file__)); SR = 48000; DUR = 58.; N = int(SR*DUR); rg = np.random.default_rng(7); os.makedirs(P+'/out', exist_ok=True)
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
# ---- ambience by scene
loop('bed1', 0, 14.1, .34, 60, 2600, .02); crick(0, 13.3, .030); loop('bed2', 14.1, 21.8, .34); loop('birds', 13.2, 21.8, .22, 900, fi=.8); loop('wind', 7.6, 10.8, .22, hi=900); loop('wind', 16, 19.3, .20, hi=1100)
loop('rain2', 21.8, 24.7, .58, fi=.02, fo=.9); loop('rain1', 21.8, 25.9, .42, fi=.02, fo=.8); loop('fall1', 22, 25, .18, 300, 3000, fo=.8); put(L['thunder'], 21.75, 1.5); loop('bed2', 25.6, 31.2, .30); loop('birds', 25.6, 31.2, .30, 900, fi=.6); loop('bed2', 31.2, 39.2, .24, hi=3000); loop('birds', 31.2, 39.2, .16, 900)
loop('bed1', 39.2, 43.2, .18, hi=1500); crick(39.2, 43.2, .026); loop('bed2', 43.2, 50, .32); loop('birds', 43.2, 50, .26, 900); loop('bed1', 50, 58, .24, hi=3000, fo=1.2); crick(50.3, 57.4, .028)
# ---- highway passes
for n, t, g, p in (('car1', 11.4, .35, -.4), ('semi1', 13.9, .55, .3), ('horn', 15.0, .5, .3), ('carhwy', 17.4, .3, -.3), ('car1', 29.2, .25, .4), ('semi1', 32.6, .35, .2), ('semi1', 39.9, .4, -.3), ('car1', 44.6, .3, .3), ('carhwy', 52.2, .5, .3), ('semi1', 54.2, .6, -.3), ('horn', 56.1, .30, .4)): put(L[n], t, g, p)
# ---- the motorcycle: a single-cylinder thump that follows its speed
def bike(t0, t1, rpm, g):
    t = T(t1-t0); f = np.interp(t+t0, *zip(*rpm)); ph = np.cumsum(f)/SR; fr = ph % 1; x = np.exp(-fr*9)*np.sin(2*np.pi*fr*3.2)+.5*flt(rg.normal(0, 1, len(t)), 200, 1800)*np.exp(-fr*12); put(flt(x, 45, 2400), t0, 1., 0) if g is None else put(flt(x, 45, 2400)*np.interp(t+t0, *zip(*g)), t0, 1.)
bike(0, 5.6, [(0, 46), (1.6, 24), (1.95, 15), (3.5, 15), (3.7, 30), (4.4, 52), (4.6, 36), (5.6, 58)], [(0, .34), (1.5, .36), (2, .22), (3.5, .22), (3.8, .42), (4.6, .26), (5.6, 0)]); put(squeak(.25, 1900, 1500), 1.65, .05)
def hic(): d = .17; t = T(d); f = 260+900*t/d; x = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.25; return (flt(x, 300, 1300)+flt(ns(d), 600, 1600)*.10)*np.sin(np.pi*t/d)**.5
put(hic(), 2.62, .7, .1); put(hic(), 5.3, 1.1); put(hic(), 8.5, .8); put(hic(), 12.15, .5); put(clink(1500), 1.95, .12)
# ---- feet, metal, hands
for t, w in [(2.35, 0), (2.7, 0), (2.87, 0), (3.27, 0), (3.45, 0), (3.89, 0), (4.08, 0), (4.39, 0), (4.58, 0)]+[(16.45, 1), (16.62, 1)]: put(step(w), t, .42, rg.uniform(-.1, .1))
for i, t in enumerate(np.arange(7.7, 9.0, .30)): put(clank(520+60*(i % 3), .35), t, .16, .1)
put(clank(430, .8), 9.1, .40); put(whoosh(.5), 9.1, .6); put(creak(.6, 150), 9.3, .4)
for i, t in enumerate(np.arange(9.85, 10.7, .24)): put(clank(520+60*(i % 3), .35), t, .16, .1)
for t in (11.3, 12.9): put(snore(), t, .42, 0)
put(clank(300, .7), 15.05, .28); put(whoosh(.35), 15.0, .7); put(L['boom'], 15.05, .8)
for i in range(3): put(squeak(.28, 950+70*i, 1250), 17.7+.55*i, .10, .3); put(creak(.35, 210), 17.95+.55*i, .25, .2)
for i in range(34): put(step(True)*1.2, 19.35+(4.95-.3*i+4.95)/9.9*2.05, .34, rg.uniform(-.3, .3))
for t in np.arange(19.42, 21.4, 1/3.4): put(ham(), t, .34, rg.uniform(-.15, .15))
for t in np.arange(21.85, 24.2, .11): put(res(rg.uniform(900, 2400), .05, 90), t+rg.uniform(0, .08), .05, rg.uniform(-.8, .8))
put(rip(1.7), 23.92, 1.0); put(whoosh(1.5, 1.2), 23.95, .9); put(flt(ns(.3), 60, 500)*np.exp(-T(.3)*16)*.6, 25.52, .9); [put(step(True), t, .4) for t in np.arange(24.05, 25.5, .18)]
put(clink(1900), 26.95, .28, -.2); put(clank(900, .4), 27.03, .18, -.2); [put(clank(1500, .25), t, .06) for t in (27.45, 27.62, 27.8)]
for i in range(3): put(squeak(.26, 1000+60*i, 1300), 28.25+.5*i, .10, .25)
put(clank(880, .5), 29.72, .18, .3); put(clink(2100), 30.1, .22)
def sip(): d = .42; t = T(d); return flt(ns(d), 1800, 6500)*np.sin(np.pi*t/d)**2*(.6+.4*np.sin(t*190))*.28
put(sip(), 30.66, .7)
for i, t in enumerate((31.32, 31.45, 31.85, 32.05, 32.3, 32.55, 32.9, 33.0, 33.05, 33.2, 33.3, 33.45, 33.55, 33.65, 33.8, 33.95, 34.05, 34.15)): put(pop(330+38*(i % 7)), t, .24, rg.uniform(-.4, .4)); put(flt(ns(.12), 90, 1400)*np.exp(-T(.12)*40)*.3, t+.05, .6)
[put(clink(2300+200*i), 31.55+.06*i, .10) for i in range(3)]; [put(step(True), t, .30) for t in np.arange(31.45, 34.2, .31)]; put(creak(.3, 130), 34.55, .4)
t = T(1.6); x = flt(ns(1.6), 700, 5200)*np.abs(np.sin(2*np.pi*4.2*t))**.7*.30; put(x, 35.72, .75, .1); put(creak(.55, 260), 37.55, .55, -.2); put(step(True)*1.3, 37.9, .6, -.3)
# ---- cricket night: crowd swell on the six, a cheer that is only noise and formants
def crowd(d, up): t = T(d); e = np.interp(t, *zip(*up)); return (flt(ns(d), 350, 1300)+.5*flt(ns(d), 1500, 2800))*e*.22
put(crowd(2.1, [(0, .25), (.9, .35), (1.2, 1.), (1.9, .9), (2.1, 0)]), 39.2, .55, -.2); put(ham()*.5, 39.95, .3, -.2); put(creak(.25, 140), 40.15, .3)
# ---- paster, window, discovery
for t in np.arange(44.0, 46.0, 1/1.15): put(flt(ns(.36), 500, 3800)*np.sin(np.pi*T(.36)/.36)*.16, t, .8, -.1); put(flt(ns(.36), 500, 3000)*np.sin(np.pi*T(.36)/.36)*.10, t+.43, .8, -.1)
for t in (43.3, 43.55, 43.8, 44.7, 44.95): put(clank(360, .25), t, .09)
put(creak(.4, 240), 46.05, .55); put(step(True)*1.3, 46.36, .5); put(clank(330, .6), 46.2, .22, .2); put(sip(), 46.42, .6); put(L['boom'], 46.62, .55); put(clink(2500), 48.78, .25, .1); put(sip(), 49.5, .6, .2)
put(creak(.35, 260), 50.62, .5, .3); put(step(True)*1.3, 50.95, .5, .3); put(clink(2700), 51.45, .55); put(clink(3250), 51.47, .3)
# ---- neighbours' lights, one switch each
for i in range(5): t = 55.1+.42*i; put(flt(ns(.03), 1500)*np.exp(-T(.03)*200), t, .5, -.1*i); put(res([523, 587, 659, 784, 880][i], 1.6, 3.2)*.5+res([523, 587, 659, 784, 880][i]*2, 1.6, 5)*.2, t, .16, -.12*i, mu)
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
drone(0, 7.6, .030); groove(.1, 7.4, 84, [0, None, 4, 7, None, 6, 4, None, 2, None, 4, 0, None, None, -1, None], .17, False); drone(10.8, 14.1, .030, (0, 4)); groove(16.9, 21.7, 126, [0, 4, 7, 9, 7, 4, 2, 4, 0, 4, 7, 12, 11, 9, 7, 4]); drone(21.8, 24, .035, (0, 3)); groove(25.55, 31.1, 104, [7, None, 9, 7, 4, None, 2, 4, 7, None, 12, 11, 9, 7, 4, None]); groove(31.2, 38.9, 126, [0, 4, 7, 9, 12, 9, 7, 4, 2, 5, 9, 11, 9, 7, 5, 4]); drone(39.2, 43.2, .030, (0, 4)); groove(41.3, 43.1, 84, [7, None, 4, None, 2, None, 0, None], .08, False); groove(43.2, 46.0, 100, [0, None, 0, 3, None, 2, 0, None], .07); groove(49.1, 52.4, 104, [4, None, 7, 9, 7, None, 12, 11]); drone(52.4, 58, .045, (0, 4, 7)); groove(52.4, 55., 84, [7, None, 9, 12, None, 11, 9, 7], .09, False)
ir = rg.normal(0, 1, int(.9*SR))*np.exp(-T(.9)*7); ir = flt(ir, 200, 5000); ir /= np.sqrt((ir**2).sum()); mu = mu+.16*np.stack([fftconvolve(mu[:, c], ir)[:N] for c in (0, 1)], 1)
def w(n, x): x = np.clip(x, -1, 1); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *(['-af', 'loudnorm=I=-15:TP=-2:LRA=9,aresample=48000,alimiter=limit=.80:level=false'] if n == 'mix' else []), '-ar', str(SR), '-c:a', 'pcm_s16le', f'{P}/out/{n}.wav'], input=x.astype(np.float32).tobytes(), check=True)
fade = np.ones(N); fade[-int(.8*SR):] = np.linspace(1, 0, int(.8*SR)); m = (fx+mu*.9)*fade[:, None]; rms = lambda x: np.sqrt((x**2).mean()); print('fx', rms(fx), 'music', rms(mu), 'peak', abs(m).max()); g = .115/rms(m); lim = lambda x: np.tanh(x*1.05)/1.02; w('mix', lim(m*g)*.93); w('sfx', lim(fx*fade[:, None]*g)*.93); w('music', lim(mu*fade[:, None]*g)*.93)
