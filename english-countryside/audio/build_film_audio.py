"""Original score, ambience and foley for the whole film, synthesised from scratch (no samples, no reference audio).
Every cue is placed from the scene lengths in remotion/src/film.json, so it re-times itself when the voice-over changes them.
usage: build_film_audio.py outdir   -> music.wav ambience.wav foley.wav narration.wav mix.wav (48k stereo)"""
import numpy as np, sys, os, json
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; out = sys.argv[1]; os.makedirs(out, exist_ok=True); rng = np.random.default_rng(21)
sc = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "remotion", "src", os.environ.get("FILM_JSON", "film.json"))))["film"]["scenes"]
LEN = {s["n"]: s["seconds"] for s in sc}; AT = {}; D = 0
for s in sc: AT[s["n"]] = D; D += s["seconds"]
N = int(D*SR); T = np.arange(N)/SR
def filt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'hp', fs=SR, output='sos'), x, axis=0)
    if hi: x = sosfilt(butter(o, hi, 'lp', fs=SR, output='sos'), x, axis=0)
    return x
def noise(d, lo, hi): return filt(rng.normal(size=int(d*SR)), lo, hi)
def tt(d): return np.arange(int(d*SR))/SR
def bell(d, p=1.): t = np.linspace(0, 1, int(d*SR)); return np.sin(np.pi*t)**p
def hz(n): return 440*2**((n-69)/12)
def put(buf, x, t, pan=0, g=1.):
    i = int(t*SR)
    if i >= len(buf): return
    if i < 0: x = x[-i:]; i = 0
    x = x[:len(buf)-i]; a = (pan+1)*np.pi/4; buf[i:i+len(x), 0] += x*np.cos(a)*g*1.3; buf[i:i+len(x), 1] += x*np.sin(a)*g*1.3
def piano(n, d=4.5, v=.6):
    t = tt(d); f = hz(n); y = 0
    for k in range(1, 13):
        fk = f*k*np.sqrt(1+.00035*k*k)
        if fk > 9000: break
        y = y+np.sin(2*np.pi*fk*t+rng.random()*6)*np.exp(-t*(.55+.33*k*(1.2-v)+f/900))*k**(-1.55-.7*(1-v))*(1+.25*np.sin(k*1.9))
    ham = filt(rng.normal(size=len(t)), 200, 1400)*np.exp(-t*85)*.05; return (y+ham)*np.minimum(1, t/.004)*v*np.minimum(1, (d-t)/.3)
def strings(n, d, v=.3, att=1.1, hi=2300):
    t = tt(d); y = 0
    for det in (-.06, -.02, .03, .07):
        vb = .10*np.sin(2*np.pi*(4.9+det*3)*t+rng.random()*6)*np.minimum(1, t/1.2); ph = 2*np.pi*np.cumsum(hz(n+det+vb*.35))/SR; y = y+sum(np.sin(ph*k+rng.random()*6)/k**1.45 for k in range(1, 11))
    return filt(y, 70, hi)*np.minimum(1, t/att)*np.minimum(1, (d-t)/1.4)*v*.25
def flute(n, d, v=.3):
    t = tt(d); vb = .16*np.sin(2*np.pi*5.1*t)*np.clip((t-.35)/.6, 0, 1); ph = 2*np.pi*np.cumsum(hz(n+vb))/SR
    return (np.sin(ph)+.28*np.sin(2*ph)+.10*np.sin(3*ph)+filt(rng.normal(size=len(t)), hz(n)*.9, hz(n)*2.4)*.05)*np.minimum(1, t/.11)*np.minimum(1, (d-t)/.22)*v
def harp(n, v=.4): t = tt(2.6); f = hz(n); return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(1.5+k*1.1))/k**1.7 for k in range(1, 8))*np.minimum(1, t/.003)*v*np.minimum(1, (2.6-t)/.3)
def reverb(x, sec=2.8, wet=.3):
    n = int(sec*SR); t = np.arange(n)/SR; ir = filt(rng.normal(size=(n, 2)), 180, 5200)*np.exp(-t*2.3)[:, None]; ir /= np.sqrt((ir**2).sum(0)); return x+wet*np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
def env(pts):
    p = sorted(pts); return np.interp(T, [a for a, _ in p], [b for _, b in p])
def at(n, u): return AT[n]+LEN[n]*u        # u in 0..1 of a scene
PIC = {1: 7, 2: 6, 3: 4, 4: 6, 5: 7, 6: 5, 7: 8, 8: 9, 9: 8, 10: 6, 11: 6, 12: 12, 13: 8, 14: 6}
def pic(n, u): return AT[n]+PIC[n]*u      # moments tied to the animation: these do not move when a scene is held longer

# ------------------------------------------------------------------ music. One theme (Clara's), D major, slow three; it is broken in 1995, planted back note by note, and only whole at the heart
mus = np.zeros((N, 2)); THEME = [(0, 78), (1, 76), (2, 74), (3, 69), (4.5, 71), (5.5, 74), (6.5, 73), (7.5, 78), (9, 81), (10.5, 78)]
def theme(t0, beat, notes=THEME, inst=piano, v=.5, tr=0, g=.16, pan=.1, d=4.2):
    for b, n in notes: put(mus, inst(n+tr, d, v*rng.uniform(.9, 1.08)), t0+b*beat+rng.normal()*.008, pan, g)
def chord(t, ns, v=.36, g=.13, sp=.36, d=5):
    for i, n in enumerate(ns): put(mus, piano(n, d, v), t+i*sp+rng.normal()*.008, -.18, g)
def pad(t, d, ns, v=.3, g=.18, att=1.1, hi=2300):
    for i, n in enumerate(ns): put(mus, strings(n, d, v, att, hi), t, np.linspace(-.55, .55, len(ns))[i] if len(ns) > 1 else 0, g)
G2, A2, B2, D3, E3, Fs3, G3, A3, B3, Cs4, D4, E4, Fs4, G4, A4, B4 = 43, 45, 47, 50, 52, 54, 55, 57, 59, 61, 62, 64, 66, 67, 69, 71
# 1 the wood: a question, two notes that do not resolve
pad(at(1, 0)-.2, LEN[1]+1.2, (D3, A3, E4), .26, .17, 1.8); theme(at(1, .10), .95, [(0, 78), (1, 76), (3, 74), (4.6, 76)], v=.46); chord(at(1, .55), (B2, Fs3, D4), .3)
# 2-3 the two of them: the theme, warm, flute answering
b = (LEN[2]+LEN[3])/12.5; theme(AT[2]+.1, b); chord(AT[2]+.1, (D3, A3, Fs4)); chord(AT[2]+3*b, (B2, Fs3, D4)); chord(AT[2]+6*b, (G2, D3, B3, Fs4)); chord(AT[3]+.05, (A2, E3, Cs4)); pad(AT[2]+1.2, LEN[2]+LEN[3]-1.4, (Fs3, D4), .26, .16); put(mus, flute(81, 1.7, .22), at(3, .35), .35, .11)
# 4 1995: almost nothing. The theme starts and stops
put(mus, piano(78, 5, .34), at(4, .12), .1, .15); put(mus, piano(76, 5, .28), at(4, .32), .1, .15); put(mus, piano(B2, 6, .30), at(4, .52), -.1, .15); pad(at(4, .45), LEN[4]*.62+1, (B2, Fs3), .22, .15, 2.2, 900)
# 5 first oak: a cello line and single notes
pad(at(5, 0)-.2, LEN[5]*.55+1, (G2, D3, B3), .26, .16, 1.4, 1500); pad(at(5, .5), LEN[5]*.55+.8, (A2, E3, Cs4), .27, .16, 1.2, 1700); theme(at(5, .25), .8, [(0, 69), (1, 71), (2, 74), (4, 73)], v=.40)
# 6-7 row on row: a harp pulse that multiplies, then stops dead for his answer
n = int(LEN[6]*3.4)
for i in range(n): put(mus, harp((62, 69, 66, 74, 67, 71, 78, 74)[i % 8], .24+.16*i/n), AT[6]+i*LEN[6]/n, .5*np.sin(i), .13)
pad(AT[6], LEN[6]+1, (D3, A3, Fs4), .28, .16); chord(at(7, .02), (G2, D3, B3), .32); pad(at(7, .05), LEN[7]*.5, (G2, D3), .22, .13, 1.2, 1400); put(mus, piano(74, 5, .34), at(7, .56), .1, .15); put(mus, piano(69, 5, .32), at(7, .68), .1, .15); pad(at(7, .62), LEN[7]*.38+.8, (B2, Fs3, D4), .24, .15, 1.4, 1500)
# 8 the secret garden: theme an octave down, close and private
theme(AT[8]+.2, LEN[8]/12.2, tr=-12, v=.44, g=.17); pad(AT[8]+.2, LEN[8]*.5+.6, (D3, A3), .24, .15); pad(at(8, .5), LEN[8]*.5+.8, (G2, D3, B3), .25, .15)
# 9 growing: four seasons, each one adds an octave of strings
for i, ns in enumerate(((D3, A3), (G2, D3, B3), (B2, Fs3, D4), (A2, E3, Cs4, A4))):
    t = at(9, i/4); pad(t-.1, LEN[9]/4+1.3, ns, .27+.03*i, .16, .7, 1700+300*i); [put(mus, harp(q, .3), t+j*.17, .4, .12) for j, q in enumerate((ns[0]+12, ns[1]+12, ns[1]+17, ns[0]+24))]
# 10 only a wood: light, a little ordinary
theme(at(10, .05), LEN[10]/8, [(0, 74), (1, 78), (2, 76), (3, 74), (4.5, 71), (5.5, 69)], flute, .20, 0, .12, .2, .95); chord(at(10, .03), (D3, A3, Fs4), .28); chord(at(10, .5), (G2, D3, B3), .28)
# 11 the balloon: suspended, rising, no bass
pad(AT[11], LEN[11]+.4, (A3, E4), .25, .15, 1.6); pad(at(11, .45), LEN[11]*.55+.35, (B4, 76), .22, .13, 1.6, 3200); [put(mus, harp(q, .24+.02*i), at(11, .45)+i*LEN[11]*.065, -.4+.1*i, .12) for i, q in enumerate((57, 61, 64, 69, 71, 73, 76, 78))]
# 12 the heart: one breath of silence, then all of it; second half turns towards the hill
h = AT[12]+.45; L = LEN[12]-.45; bt = L/13.2
for i, ns in enumerate(((D3-12, D3, A3, Fs4, A4), (B2, Fs3, D4, Fs4), (G2, D3, B3, G4, B4), (A2, E3, Cs4, A4), (D3-12, A2, D3, Fs4))): pad(h+i*3*bt*.93, 3*bt+1.5, ns, .33, .175, .35 if i == 0 else .9, 3000)
theme(h, bt, v=.62, g=.18); theme(h, bt, inst=strings, v=.34, tr=0, g=.13, pan=-.1, d=bt*1.7); [put(mus, harp(q, .4), h-.32+j*.045, -.5+.12*j, .11) for j, q in enumerate((50, 57, 62, 66, 69, 74, 78))]; chord(h, (38, D3, A3), .55, .17, .02)
# 13 every spring: as in the approved scene, bare again
theme(AT[13]+.3, LEN[13]/11.6, v=.46); chord(at(13, .03), (D3, A3, Fs4), .3); chord(at(13, .36), (B2, Fs3, D4), .3); chord(at(13, .70), (G2, D3, B3), .3); pad(at(13, .2), LEN[13]*.8+.4, (Fs3, D4), .24, .14)
# 14 never empty: the last four notes come home
pad(at(14, 0), LEN[14]*1.0, (D3-12, A2, D3, Fs4, A4), .28, .15, 1.6); theme(at(14, .10), LEN[14]/7.5, [(0, 81), (1, 78), (2, 76), (3.3, 74)], v=.46); put(mus, piano(38, 6, .4), at(14, .57), -.1, .15)
# the five quiet chapters of the two-minute cut
if 3.5 in AT:
    # blossom walk: her theme at its happiest, flute and harp, the last note left hanging
    b = 5.0/9; theme(at(3.5, .02), b, [(0, 81), (1, 78), (2, 76), (3, 78), (4, 74), (5, 76), (6, 78), (7.4, 76)], flute, .26, 0, .13, .2, .75); theme(at(3.5, .02), b, [(0, 66), (2, 62), (4, 59), (6, 57)], v=.42)
    for i, ns in enumerate(((50, 57, 62, 66), (47, 54, 59, 62), (43, 50, 59, 62))): [put(mus, harp(q, .34), at(3.5, .02)+i*3*b+j*b/2, -.4+.25*j, .13) for j, q in enumerate(ns)]
    pad(at(3.5, 0)-.2, 5.6, (50, 57, 66, 69), .27, .16, .9, 2600)
if 4.5 in AT:
    # first winter: two notes of the theme an octave low, and air
    put(mus, piano(66, 5, .32), at(4.5, .10), .1, .15); put(mus, piano(64, 5, .27), at(4.5, .42), .1, .15); put(mus, piano(B2-12, 6, .34), at(4.5, .12), -.1, .15); pad(at(4.5, 0), LEN[4.5]+.4, (B2, Fs3), .20, .14, 1.6, 800)
if 7.5 in AT:
    # fireflies: harp climbing into the stars
    pad(at(7.5, 0)-.1, LEN[7.5]+.7, (B2, Fs3, D4, A4), .27, .15, 1.4, 1900); [put(mus, harp(q, .22+.012*i), at(7.5, .16)+i*.215, .6*np.sin(i*1.7), .13) for i, q in enumerate((62, 66, 69, 73, 74, 78, 81, 85, 86, 90, 93, 97, 98, 102))]; theme(at(7.5, .10), .9, [(0, 66), (1, 69), (2.2, 74)], v=.36)
if 10.5 in AT:
    # something in the sky: the valley again, wide open
    for i, ns in enumerate(((43, 50, 59, 62, 67), (45, 52, 61, 64, 69))): pad(at(10.5, i*.5)-.1, LEN[10.5]*.5+1.0, ns, .27, .13, .7, 2900)
    theme(at(10.5, .04), .62, [(0, 71), (1, 74), (2, 79), (3.5, 78), (4.5, 76), (5.5, 81), (7, 85)], strings, .28, 0, .10, .1, 1.25); theme(at(10.5, .04), .62, [(0, 59), (2, 62), (4, 64), (6, 69)], v=.44)
if 13.5 in AT:
    # two shadows: his piano, and a flute that keeps him company a third above
    b = 5.4/8.6; m_ = [(0, 78), (1, 76), (2, 74), (3, 69), (4.5, 71), (5.5, 74), (6.7, 73)]; theme(at(13.5, .02), b, m_, v=.46); theme(at(13.5, .02)+b*.04, b, [(q, {78: 81, 76: 79, 74: 78, 69: 74, 71: 74, 73: 76}[n_]) for q, n_ in m_], flute, .17, 0, .11, .35, .85); pad(at(13.5, 0)-.1, LEN[13.5]*.55+.8, (D3, A3, Fs4), .26, .15); pad(at(13.5, .5), LEN[13.5]*.5+.9, (G2, D3, B3), .26, .15)
mus = reverb(mus, 3.0, .38)

# ------------------------------------------------------------------ ambience: outdoors level per scene, indoors for 1995, height for the balloon and the heart
OUT = {1: .9, 2: 1, 3: .8, 4: .10, 5: .9, 6: 1, 7: .7, 8: .8, 9: 1, 10: 1, 11: .7, 12: .65, 13: 1, 14: .9}; BIRD = {1: .9, 2: 1, 3: .9, 4: .10, 5: .5, 6: .6, 7: .35, 8: .7, 9: .8, 10: 1, 11: .12, 12: .15, 13: 1, 14: .5}
OUT.update({3.5: 1, 4.5: .35, 7.5: .8, 10.5: .9, 13.5: 1}); BIRD.update({3.5: 1, 4.5: 0., 7.5: 0., 10.5: .9, 13.5: .9})
def per(d, x=.35): return env([p for n in AT for p in ((AT[n]+(x if n > 1 else 0), d[n]), (AT[n]+LEN[n]-(x if n < 14 else 0), d[n]))])
br = .55+.45*np.sin(2*np.pi*T/6.1-.8)*np.sin(2*np.pi*T/9.7+1); lv = per(OUT)
amb = filt(rng.normal(size=(N, 2)), 110, 620)*(br*lv)[:, None]*.042+filt(rng.normal(size=(N, 2)), 2600, 8000)*(br**2*lv)[:, None]*.010
HIGH = {n: 0. for n in AT}; HIGH[11] = 1; HIGH[12] = .8; HIGH[14] = .35; amb += filt(rng.normal(size=(N, 2)), 180, 900)*(per(HIGH)*(.7+.3*np.sin(2*np.pi*T/3.7)))[:, None]*.040
def chirp(f0, f1, d, wob=0): t = tt(d); f = f0+(f1-f0)*(t/d)+wob*np.sin(2*np.pi*31*t); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)**1.4
birds = np.zeros((N, 2)); t = .3
while t < D-.4:
    k = rng.integers(3); pan = rng.uniform(-.9, .9); g = rng.uniform(.25, 1)*.030
    if k == 0:
        for i in range(rng.integers(3, 6)): f = rng.uniform(1900, 3100); d = rng.uniform(.09, .20); put(birds, chirp(f, f*rng.uniform(.82, 1.2), d), t, pan, g); t += d+.03
    elif k == 1:
        f = rng.uniform(4600, 5600)
        for i in range(rng.integers(7, 14)): put(birds, chirp(f*1.12, f, .042), t, pan, g*.45); t += .056
    else:
        for i in range(3): put(birds, chirp(4100, 4080, .10), t, pan, g*.55); put(birds, chirp(3300, 3290, .12), t+.13, pan, g*.55); t += .30
    t += rng.uniform(.5, 1.5)
amb += reverb(birds*per(BIRD)[:, None], 1.8, .5)

# ------------------------------------------------------------------ foley, only where the picture shows a cause
fol = np.zeros((N, 2))
def step(v): t = tt(.26); return (np.sin(2*np.pi*(62+38*np.exp(-t*45))*t)*np.exp(-t*26)*.7+noise(.26, 900, 5200)*(np.exp(-((t-.03)/.022)**2)+.7*np.exp(-((t-.12)/.045)**2))*.20)*v
def walk(t0, t1, T0, off=0, g=.10, g1=None):
    k = 0
    while k*T0-off < t1-t0:
        ts = k*T0-off; k += 1
        if ts >= 0: put(fol, step(rng.uniform(.85, 1.1)), t0+ts, .1*(-1)**k, g+((g if g1 is None else g1)-g)*ts/(t1-t0))
def cloth(t, d=.5, g=.010, pan=0): put(fol, noise(d, 900, 4800)*bell(d, 2), t, pan, g)
def wood(t, g=.06, f=190): x = tt(.22); put(fol, (np.sin(2*np.pi*f*x)*np.exp(-x*38)+.5*np.sin(2*np.pi*f*2.7*x)*np.exp(-x*60))+noise(.22, 400, 3000)*np.exp(-x*90)*.2, t, .1, g)
def cup(t, g=.02): x = tt(.35); put(fol, sum(np.sin(2*np.pi*f*x)*np.exp(-x*q)*a for f, q, a in ((2150, 26, 1), (3480, 34, .6), (5230, 48, .35)))+noise(.35, 300, 1500)*np.exp(-x*60)*.4, t, .15, g)
def soil(t, d=.6, g=.05, pan=0): x = tt(d); put(fol, noise(d, 250, 3800)*bell(d, .8)*(.45+.55*(rng.random(len(x)) > .985).astype(float).cumsum() % 2), t, pan, g)
# scene 1: the valley (falls, a distant engine), then the lane, the car, the rush between the trunks, stillness
def tap(v): x = tt(.16); return (np.sin(2*np.pi*(150+60*np.exp(-x*70))*x)*np.exp(-x*48)*.5+noise(.16, 1400, 6500)*(np.exp(-((x-.012)/.006)**2)+.45*np.exp(-((x-.075)/.014)**2))*.22)*v
def engine(d):
    x = tt(d); r = 27+1.2*np.sin(2*np.pi*.7*x); ph = 2*np.pi*np.cumsum(r)/SR; e = sum(np.sin(ph*k+k*k)*a for k, a in ((1, .5), (2, 1), (3, .45), (4, .7), (6, .35), (8, .2)))
    return filt(e*(.75+.25*np.sin(ph/2)), 45, 900)+noise(d, 200, 1500)*(.5+.5*np.sin(ph*2))*.18
A1, RD = AT[1], AT[1]+84/24; x_ = tt(4.3); put(fol, noise(4.3, 160, 4200)*np.minimum(1, x_/.5)*np.minimum(1, (4.3-x_)/1.0), A1, -.25, .055)
for k in range(9): c_ = tt(.30); put(fol, noise(.30, 250, 2200)*np.exp(-c_*14)*np.minimum(1, c_/.02), A1+.15+k*.37, .5, .022*(1 if k % 4 else 1.5))
c_ = tt(1.1); put(fol, sum(np.sin(2*np.pi*f_*c_*(1-.01*np.exp(-c_*9))) for f_ in (587, 740, 880))*np.minimum(1, c_/.08)*np.minimum(1, (1.1-c_)/.5), A1+.7, .5, .0045)      # whistle, far off
d_ = 5.2; x_ = tt(d_); s_ = 9*(x_-2.35); put(fol, engine(d_)*(1/(1+np.abs(s_)/5)**1.35)*np.minimum(1, x_/.4)*np.minimum(1, (d_-x_)/.8), RD, .15, .070); put(fol, noise(1.6, 300, 2600)*bell(1.6, 2.2), RD+1.75, .3, .040)
x_ = tt(4.6); put(fol, noise(4.6, 140, 1300)*bell(4.6, 1.4)*(1+.55*np.sin(2*np.pi*2.55*x_)), RD+2.7, 0, .060)
# scene 2: the village, shoes on stone, the same old car, a church bell a long way off; then the gate
A2_, GT = AT[2], AT[2]+92/24
for k in range(6): put(fol, tap(rng.uniform(.85, 1.1)), A2_+.3+k*.66, .1*(-1)**k, .055)
d_ = 92/24+.12; x_ = tt(d_); put(fol, engine(d_)*(1/(1+np.maximum(6, 29-6.2*x_)/5)**1.4)*np.minimum(1, x_/.3)*np.minimum(1, (d_-x_)/.35), A2_, .28, .070)
b_ = tt(3.4); put(fol, sum(np.sin(2*np.pi*392*q*b_)*np.exp(-b_*w)*a for q, w, a in ((.5, .9, .5), (1, 1.2, 1), (1.19, 1.7, .5), (1.5, 2, .35), (2, 2.6, .4), (2.67, 4, .2)))*np.minimum(1, b_/.004)*np.minimum(1, (3.4-b_)/.8), A2_+.75, -.15, .012); put(fol, sum(np.sin(2*np.pi*330*q*b_)*np.exp(-b_*w)*a for q, w, a in ((.5, .8, .6), (1, 1.1, 1), (1.19, 1.7, .5), (2, 2.6, .4)))*np.minimum(1, b_/.004)*np.minimum(1, (3.4-b_)/.8), AT[4]+.35, -.2, .016)      # one low bell in the churchyard
cloth(AT[4]+.9, .8, .016); put(fol, noise(5.4, 300, 1600)*bell(5.4, .8), AT[4], 0, .012); KT = AT[4]+132/24-19/24
cloth(GT+1.16, 1.0, .022); cup(pic(3, .30), .022); cup(pic(3, .78), .016); cloth(pic(3, .5), .5, .010)
cup(KT+3.48, .040); x = LEN[4]-132/24; [put(fol, noise(.03, 1800, 6000)*bell(.03), AT[4]+132/24+k*1.0+.2, -.4, .010) for k in range(int(x))]     # kitchen clock
soil(pic(5, .30), .7, .05); soil(pic(5, .55), .8, .045); cloth(pic(5, .8), .6)
for i in range(6): soil(pic(6, .06+.155*i), .4, .034-.002*i, rng.uniform(-.7, .7))
cloth(pic(7, .15), .5); cloth(pic(7, .60), .6)
soil(pic(8, .12), .6, .045); soil(pic(8, .32), .7, .040); put(fol, noise(1.6, 700, 3800)*bell(1.6, 1.2), pic(8, .72), .1, .020)       # palm along the bench
for k in range(4): walk(at(9, k/4), at(9, (k+1)/4)-.05, .64, .2, .06)
walk(AT[10], pic(10, .62), .56, .1, .055, .025)
d = PIC[10]*.7; x = tt(d); u = x/d; car = (np.sin(2*np.pi*np.cumsum(58-7*u)/SR)+.6*np.sin(2*np.pi*np.cumsum(116-14*u)/SR)+.35*np.sin(2*np.pi*np.cumsum(29-3*u)/SR))*(.8+.2*np.sin(2*np.pi*14*x))+noise(d, 200, 1500)*.5
i0 = int(AT[10]*SR); m = min(len(x), N-i0); e = np.exp(-((u-.42)/.24)**2); fol[i0:i0+m, 0] += (car*e*np.cos(np.pi/2*np.clip(u*1.2, 0, 1)))[:m]*.05; fol[i0:i0+m, 1] += (car*e*np.sin(np.pi/2*np.clip(u*1.2, 0, 1)))[:m]*.05
for a, dd in ((.04, 1.7),): put(fol, noise(dd, 90, 1300)*np.minimum(1, tt(dd)/.08)*np.minimum(1, (dd-tt(dd))/.35), AT[11]+.5, .1, .075)                 # burner
[put(fol, filt(np.sign(np.sin(2*np.pi*(140+30*c_)*c_))*rng.uniform(.4, 1, len(c_)), 250, 1500)*bell(.4, 2), AT[11]+88/24+1.6, -.2, .010) for c_ in (tt(.4),)]          # wicker
put(fol, noise(3.0, 150, 900)*bell(3.0, 1.5), pic(12, .52), 0, .035)
walk(AT[13], pic(13, .30), .66, .35, .09); cloth(AT[14]+.90, .7, .014); wood(AT[14]+2.16, .030, 210); put(fol, noise(3.2, 500, 3200)*bell(3.2, 1.6), pic(14, .42), 0, .022)
if 3.5 in AT:      # two people walking; later, one
    walk(at(3.5, 0), at(3.5, .97), .64, .2, .060); walk(at(3.5, 0), at(3.5, .97), .64, .13, .042); cloth(at(3.5, .4), .7, .012)
if 4.5 in AT:      # wind over snow, a gust, the cups touched by the cold
    x = tt(LEN[4.5]+.4); put(fol, filt(rng.normal(size=len(x)), 260, 1100)*(.55+.45*np.sin(2*np.pi*x/3.1-.6))*np.minimum(1, x/.5)*np.minimum(1, (x[-1]-x)/.8), at(4.5, 0), 0, .055); put(fol, noise(2.0, 900, 2200)*bell(2.0, 1.8), at(4.5, .35), -.4, .012); cup(at(4.5, .30), .009)
if 7.5 in AT:      # crickets, his boots in the soil, the lantern's handle
    x = tt(LEN[7.5]); [put(fol, np.sin(2*np.pi*f_*x)*np.clip(np.sin(2*np.pi*r_*x), 0, 1)**2*(np.sin(2*np.pi*x*q_+p_) > -.1)*np.minimum(1, x/.6)*np.minimum(1, (x[-1]-x)/.6), at(7.5, 0), c_, .0042) for f_, r_, q_, p_, c_ in ((4250, 23, .9, 0, -.7), (4620, 27, .7, 2, .6), (3980, 21, 1.1, 4, .1))]
    walk(at(7.5, 0), at(7.5, .98), .66, .3, .055); [put(fol, np.sin(2*np.pi*2700*tt(.12))*np.exp(-tt(.12)*45), at(7.5, 0)+k*1.32+.4, .15, .006) for k in range(4)]
if 10.5 in AT:      # the falls, closer now, and one breath of the burner
    x = tt(LEN[10.5]+.2); put(fol, noise(LEN[10.5]+.2, 160, 4200)*np.minimum(1, x/.4)*np.minimum(1, (x[-1]-x)/.6), at(10.5, 0), -.2, .050); put(fol, noise(1.8, 90, 1300)*np.minimum(1, tt(1.8)/.08)*np.minimum(1, (1.8-tt(1.8))/.35), at(10.5, 0)+1.0, .15, .055)
if 13.5 in AT: walk(at(13.5, 0), at(13.5, .97), .72, .2, .065)
fol = reverb(fol, .5, .12)

edge = np.minimum(1, T/.35)*np.minimum(1, (D-T)/1.6); hush = env([(0, 1), (at(4, 0)-.3, 1), (at(4, .06), .8), (at(4, .95), .8), (at(5, .1), 1), (AT[12]-.25, 1), (AT[12]+.02, .22), (AT[12]+.36, .22), (AT[12]+.50, 1), (D, 1)]+([(at(4.5, .1), .8), (at(4.5, .9), .8)] if 4.5 in AT else []))
st = dict(music=mus*.85*edge[:, None], ambience=2.2*amb*(edge*hush)[:, None], foley=2.4*fol*edge[:, None])
# ------------------------------------------------------------------ the recorded voice: each line starts on its scene; music, air and foley step back under it
import subprocess
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); F = json.load(open(os.path.join(root, "remotion", "src", os.environ.get("FILM_JSON", "film.json"))))["film"]; nar = F.get("narration"); VO = np.zeros(N)
if nar:
    raw = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(root, nar["file"]), "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    for c in nar["cues"]:
        a, b = (int(v*SR) for v in c["src"]); x = raw[a:b].astype(float); lv_ = np.sqrt((x[np.abs(x) > .02]**2).mean()); x *= (.17/lv_)**.65; k = int(.02*SR); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); i = int((AT[c["scene"]]+c["delay"])*SR); assert i+len(x) <= N, c; VO[i:i+len(x)] += x
    VO = filt(VO, 65); act = np.abs(VO) > .02; VO *= 10**(-17/20)/np.sqrt((VO[act]**2).mean())
    over = np.abs(VO) > .55; VO[over] = np.sign(VO[over])*(.55+.33*np.tanh((np.abs(VO[over])-.55)/.33))       # soft ceiling on the loudest syllables
    h_ = SR//100; e = np.sqrt(np.add.reduceat(VO**2, np.arange(0, N, h_))/h_); on = np.convolve((e > .012).astype(float), np.ones(41), 'same') > 0; d_ = np.zeros(len(on)); q = 0.
    for i_, v in enumerate(on): q += ((1. if v else 0.)-q)*(1/18 if v else 1/45); d_[i_] = q       # quick to step back, slow to return
    duck = np.interp(np.arange(N)/h_, np.arange(len(d_)), d_)
    more = per({n: {3: -4.5, 12: -7, 13: -4.5, 2: -1.5, 10: -1, 8: -1}.get(n, 0) for n in AT}, .3)      # the fullest music gives the most room
    st["music"] = st["music"]*10**(more*duck/20)[:, None]
    for k_, dB in (("music", -5.5), ("ambience", -4), ("foley", -4)): st[k_] = st[k_]*10**(dB*duck/20)[:, None]
bed = sum(st.values()); gb = .30/np.sqrt((bed**2).mean())*10**(-14/20) if nar else .80/np.abs(bed).max()
for k_ in st: st[k_] = st[k_]*gb
if nar: st["narration"] = np.stack([VO, VO], 1)
mix = sum(st.values()); g = min(1, .89/np.abs(mix).max()); st["mix"] = mix
for n, x in st.items(): wavfile.write(f"{out}/{n}.wav", SR, (np.clip(x*g, -1, 1)*32767).astype(np.int16)); print(n, "rms dB", round(20*np.log10(np.sqrt(((x*g)**2).mean())+1e-9), 1))
m = st["mix"]*g; print("duration", D); print("per scene rms dB", {n: round(float(20*np.log10(np.sqrt((m[int(AT[n]*SR):int((AT[n]+LEN[n])*SR)]**2).mean())+1e-9)), 1) for n in AT}, "peak at s", round(float(np.abs(m).max(1).argmax()/SR), 2))
