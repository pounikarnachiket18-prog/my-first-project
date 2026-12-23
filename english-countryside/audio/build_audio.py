"""Original score + sound design, synthesised from scratch (no samples, no reference audio).
usage: build_audio.py outdir   -> music.wav ambience.wav foley.wav mix_test.wav (48k stereo)"""
import numpy as np, sys, os, json
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; out = sys.argv[1]; os.makedirs(out, exist_ok=True); rng = np.random.default_rng(12)
cfg = json.load(open(os.path.join(os.path.dirname(__file__), "..", "remotion", "src", "film.json"))); shots = cfg["test"]["shots"]; D = sum(s["frames"] for s in shots)/cfg["fps"]-sum(s.get("fade", 0) for s in shots)/cfg["fps"]; N = int((D+.0)*SR); T = np.arange(N)/SR
def filt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'hp', fs=SR, output='sos'), x, axis=0)
    if hi: x = sosfilt(butter(o, hi, 'lp', fs=SR, output='sos'), x, axis=0)
    return x
def hz(n): return 440*2**((n-69)/12)
def put(buf, x, t, pan=0, g=1.):
    i = int(t*SR); 
    if i >= len(buf): return
    x = x[:len(buf)-i]; a = (pan+1)*np.pi/4; buf[i:i+len(x), 0] += x*np.cos(a)*g*1.3; buf[i:i+len(x), 1] += x*np.sin(a)*g*1.3
def piano(n, d=4.5, v=.6):
    t = np.arange(int(d*SR))/SR; f = hz(n); y = 0
    for k in range(1, 13):
        fk = f*k*np.sqrt(1+.00035*k*k); 
        if fk > 9000: break
        y = y+np.sin(2*np.pi*fk*t+rng.random()*6)*np.exp(-t*(.55+.33*k*(1.2-v)+f/900))*k**(-1.55-.7*(1-v))*(1+.25*np.sin(k*1.9))
    ham = filt(rng.normal(size=len(t)), 200, 1400)*np.exp(-t*85)*.05; return (y+ham)*np.minimum(1, t/.004)*v*np.minimum(1, (d-t)/.3)
def strings(n, d, v=.3, att=1.1):
    t = np.arange(int(d*SR))/SR; y = 0
    for det in (-.06, -.02, .03, .07):
        vb = .10*np.sin(2*np.pi*(4.9+det*3)*t+rng.random()*6)*np.minimum(1, t/1.2); ph = 2*np.pi*np.cumsum(hz(n+det+vb*.35))/SR; y = y+sum(np.sin(ph*k+rng.random()*6)/k**1.45 for k in range(1, 11))
    return filt(y, 90, 2300)*np.minimum(1, t/att)*np.minimum(1, (d-t)/1.4)*v*.25
def reverb(x, sec=2.8, wet=.3):
    n = int(sec*SR); t = np.arange(n)/SR; ir = filt(rng.normal(size=(n, 2)), 180, 5200)*np.exp(-t*2.3)[:,None]; ir /= np.sqrt((ir**2).sum(0)); return x+wet*np.stack([fftconvolve(x[:,c], ir[:,c])[:len(x)] for c in (0, 1)], 1)
# ---- music: "Clara's theme", D major, slow 3/4, sparse; ends open on the smile
mus = np.zeros((N, 2)); b = .82
mel = [(0.15, 78, .50), (0.15+b, 76, .40), (.15+2*b, 74, .46), (.15+3*b, 69, .40), (.15+4.5*b, 71, .44), (.15+5.5*b, 74, .50), (.15+6.5*b, 73, .42), (.15+7.5*b, 78, .56), (.15+9*b, 81, .50), (.15+10*b, 78, .40)]
acc = [(0.15, (50, 57, 66)), (.15+3*b, (47, 54, 62)), (.15+6*b, (43, 50, 59, 66)), (.15+9*b, (45, 52, 61))]
for t, n, v in mel: put(mus, piano(n, 4.5, v), t+rng.normal()*.008, .12, .16)
for t, ch in acc:
    for i, n in enumerate(ch): put(mus, piano(n, 5, .36), t+i*b*.48+rng.normal()*.008, -.18, .14)
for t, d, ns in ((1.6, 4.6, (54, 62)), (4.7, 5.2, (50, 59, 66)), (6.9, 4.5, (57, 61, 69))):
    for i, n in enumerate(ns): put(mus, strings(n, d, .30), t, (-.5, .1, .5)[i], .20)
mus = reverb(mus, 3.0, .38)
# ---- ambience: breathing wind, leaf hiss, three invented birds
wind = filt(rng.normal(size=(N, 2)), 110, 620); env = .55+.45*np.sin(2*np.pi*T/6.1-.8)*np.sin(2*np.pi*T/9.7+1); amb = wind*env[:,None]*.045; amb += filt(rng.normal(size=(N, 2)), 2600, 8000)*(env**2)[:,None]*.011
def chirp(f0, f1, d, wob=0): t = np.arange(int(d*SR))/SR; f = f0+(f1-f0)*(t/d)+wob*np.sin(2*np.pi*31*t); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)**1.4
birds = np.zeros((N, 2)); t = .3
while t < D-.4:
    k = rng.integers(3); pan = rng.uniform(-.9, .9); g = rng.uniform(.25, 1)*.030
    if k == 0:      # fluting blackbird phrase
        for i in range(rng.integers(3, 6)): f = rng.uniform(1900, 3100); d = rng.uniform(.09, .20); put(birds, chirp(f, f*rng.uniform(.82, 1.2), d), t, pan, g); t += d+.03
    elif k == 1:    # wren trill
        f = rng.uniform(4600, 5600)
        for i in range(rng.integers(7, 14)): put(birds, chirp(f*1.12, f, .042), t, pan, g*.45); t += .056
    else:           # two-note tit
        for i in range(3): put(birds, chirp(4100, 4080, .10), t, pan, g*.55); put(birds, chirp(3300, 3290, .12), t+.13, pan, g*.55); t += .30
    t += rng.uniform(.5, 1.5)
amb += reverb(birds, 1.8, .5)
# ---- foley: footfalls on turf locked to the walk (same T/phase as anim.Walk), cloth, bench creak
fol = np.zeros((N, 2)); w = cfg["test"]["walk"]; t0 = 0
def step(v): d = .26; t = np.arange(int(d*SR))/SR; thud = np.sin(2*np.pi*(62+38*np.exp(-t*45))*t)*np.exp(-t*26)*.7; gr = filt(rng.normal(size=len(t)), 900, 5200)*(np.exp(-((t-.03)/.022)**2)+.7*np.exp(-((t-.12)/.045)**2))*.20; return (thud+gr)*v
k = 0
while True:
    ts = k*w["T"]-w["t0"]; k += 1
    if ts > shots[0]["frames"]/cfg["fps"]-.05: break
    if ts >= 0: put(fol, step(rng.uniform(.85, 1.1)), ts, .1*(-1)**k, .11); c = np.arange(int(.3*SR))/SR; put(fol, filt(rng.normal(size=len(c)), 1500, 6000)*np.sin(np.pi*c/.3)**2, ts+.15, 0, .008)
s2 = (shots[0]["frames"])/cfg["fps"]+.45; c = np.arange(int(.32*SR))/SR; put(fol, filt(np.sign(np.sin(2*np.pi*(150+40*c)*c))*rng.uniform(.4, 1, len(c)), 250, 1500)*np.sin(np.pi*c/.32)**2, s2, .2, .012)
br = shots[0]["frames"]/cfg["fps"]+shots[1]["frames"]/cfg["fps"]+1.0; c = np.arange(int(1.1*SR))/SR; put(fol, filt(rng.normal(size=len(c)), 500, 2600)*np.sin(np.pi*c/1.1)**3, br, 0, .012)
fol = reverb(fol, .5, .12)
fade = np.minimum(1, T/.35)*np.minimum(1, (D-T)/1.0); 
stems = dict(music=mus*.85*fade[:,None], ambience=amb*fade[:,None], foley=fol); mix = sum(stems.values()); g = .80/np.abs(mix).max(); stems["mix_test"] = mix
for n, x in stems.items(): wavfile.write(f"{out}/{n}.wav", SR, (np.clip(x*g, -1, 1)*32767).astype(np.int16)); print(n, "rms dB", round(20*np.log10(np.sqrt(((x*g)**2).mean())+1e-9), 1))
print("duration", D)
