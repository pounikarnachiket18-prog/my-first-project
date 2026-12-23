"""Temporary sound design + suspense bed for the animatic, synthesised from scratch (no samples, no reference audio).
build_audio.py VO_DIR OUT_DIR -> film.wav (mix)"""
import numpy as np, sys, os, json, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
SR = 48000; vo, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); rng = np.random.default_rng(7); R = os.path.dirname(os.path.abspath(__file__)); F = json.load(open(R+"/../remotion/src/film.json")); fps = F["fps"]; D = F["frames"]/fps; N = int(D*SR); T = np.arange(N)/SR
S = {s["id"]: s["start"]/fps for s in F["shots"]}; E = {s["id"]: (s["start"]+s["frames"])/fps for s in F["shots"]}; HOME = [(S["S06"], E["S07"]), (S["S11"], E["S12"]), (S["S14"], E["S14"]), (S["S18"], E["S20"]), (S["S22"], E["S25"])]
MP = {s["id"]: s["map"] for s in F["shots"]}
def at(k, a): return S[k]+np.interp(a, [q[1] for q in MP[k]], [q[0] for q in MP[k]])       # film time of a moment of the acting
def filt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'hp', fs=SR, output='sos'), x, axis=0)
    if hi: x = sosfilt(butter(o, hi, 'lp', fs=SR, output='sos'), x, axis=0)
    return x
def put(b, x, t, g=1., pan=0):
    i = max(0, int(t*SR)); x = x[:max(0, N-i)]; a = (pan+1)*np.pi/4; b[i:i+len(x), 0] += x*np.cos(a)*g*1.41; b[i:i+len(x), 1] += x*np.sin(a)*g*1.41
def rev(x, sec, wet): t = np.arange(int(sec*SR))/SR; ir = filt(rng.normal(size=(len(t), 2)), 150, 4500)*np.exp(-t*6.9/sec)[:,None]; ir /= np.sqrt((ir**2).sum(0)); return x+wet*np.stack([fftconvolve(x[:,c], ir[:,c])[:N] for c in (0, 1)], 1)
t_ = lambda d: np.arange(int(d*SR))/SR
# music: low D pedal with slow beating, heartbeat pulse that tightens, held breath before the knock, resolve on the last line
mus = np.zeros((N, 2)); lvl = np.interp(T, [0, 2, S["S09"], S["S17"], S["S19"], S["S20"]-.35, S["S20"]-.25, S["S22"], S["S24"], S["S25"], S["S27"], D-.8, D], [0, .8, .55, .75, 1.1, 1.25, 0, 1.0, 1.35, .35, .7, .5, 0])
for f, g, p in ((36.7, .5, 0), (73.4, .33, -.3), (73.9, .33, .3), (110.1, .12, -.6), (146.8, .07, .6), (155.6, .05, 0)): x = np.sin(2*np.pi*f*T+.6*np.sin(2*np.pi*.11*T+f))*(1+.25*np.sin(2*np.pi*.17*T+f)); a = (p+1)*np.pi/4; mus += np.stack([x*np.cos(a), x*np.sin(a)], 1)*g
mus += filt(rng.normal(size=(N, 2)), 180, 520)*(.10+.08*np.sin(2*np.pi*.07*T))[:,None]; mus *= lvl[:,None]*.075
def beat(v): t = t_(.34); return np.sin(2*np.pi*(44*t+7*(1-np.exp(-t*30))))*np.exp(-t*13)*np.minimum(1, t/.004)*v
t = 1.
while t < D-3:
    k = np.interp(t, [0, S["S16"], S["S19"], S["S20"]], [1.7, 1.25, .82, .7])
    if not S["S20"]-.6 < t < S["S22"]-.1 and t < S["S25"]: put(mus, beat(1), t, .16*np.interp(t, [0, S["S16"], S["S20"]], [.5, .8, 1.2])); put(mus, beat(.6), t+.24, .14)
    t += k
def pluck(n, d=3.5): t = t_(d); f = 440*2**((n-69)/12); return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(1.2+k*.9))/k**1.6 for k in range(1, 8))*np.minimum(1, t/.004)
for a, n in ((S["S01"]+.1, 62), (S["S05"]+.05, 65), (S["S08"]+.1, 57), (S["S13"], 62), (S["S16"], 58), (S["S24"], 50), (S["S26"], 57), (S["S27"], 62), (S["S27"]+.9, 65), (E["S27"]-1.55, 50)): put(mus, pluck(n), a, .055, rng.uniform(-.3, .3))
r = t_(2.2); put(mus, filt(rng.normal(size=len(r)), 300, 3000)*(r/2.2)**3, S["S20"]-2.4, .05); mus = rev(mus, 2.6, .35)
# rooms
amb = filt(rng.normal(size=(N, 2)), 60, 320)*.010; fan = filt(rng.normal(size=(N, 2)), 120, 900)*(1+.5*np.sin(2*np.pi*3.1*T))[:,None]*.0035; hm = np.zeros(N)
for a, b in HOME: hm[int(a*SR):int(b*SR)] = 1
hm = np.convolve(hm[::480], np.ones(5)/5, 'same').repeat(480)[:N]; hm = np.pad(hm, (0, N-len(hm))); amb = amb*(1-.5*hm[:,None])+fan*(.6+.8*hm[:,None])
# effects
fx = np.zeros((N, 2))
def click(): t = t_(.05); return (np.sin(2*np.pi*1900*t)*np.exp(-t*190)+filt(rng.normal(size=len(t)), 2000)*np.exp(-t*300)*.5)
def paper(d, v=1): t = t_(d); e = np.interp(t, np.linspace(0, d, 14), np.r_[0, rng.uniform(.1, 1, 12), 0]); return filt(rng.normal(size=len(t)), 1400, 9000)*e*.16*v
def knock(): t = t_(.4); return (np.sin(2*np.pi*(128*t+5*(1-np.exp(-t*60))))*np.exp(-t*24)+.5*np.sin(2*np.pi*310*t)*np.exp(-t*45)+filt(rng.normal(size=len(t)), 300, 2600)*np.exp(-t*120)*.7)*np.minimum(1, t/.0012)
def step(): t = t_(.22); return np.sin(2*np.pi*(80*t+3*(1-np.exp(-t*70))))*np.exp(-t*32)*.8+filt(rng.normal(size=len(t)), 700, 4200)*np.exp(-t*60)*.22
put(fx, click(), at("S02", .75), .30); t = t_(.12); put(fx, np.sin(2*np.pi*520*t)*np.exp(-t*30), at("S02", .78), .06); put(fx, paper(.7), at("S04", 1.1), .55); put(fx, paper(.25), at("S05", .3), .4)
put(fx, paper(.8, 1.3), at("S16", .3), .7); put(fx, step(), at("S16", 1.5), .5)
for a in (.35, 1.45, 2.5): put(fx, paper(.45, 1.1), at("S17", a*.55), .5)
cr = t_(.5); put(fx, filt(np.sign(np.sin(2*np.pi*np.cumsum(62+18*np.sin(cr*9))/SR))*np.exp(-((cr-.25)/.12)**2), 300, 1500), at("S18", .5), .03)
for a in (.10, .32, .54): put(fx, knock(), at("S20", a), .85, .15)
cr = t_(.8); put(fx, filt(rng.normal(size=len(cr)), 90, 1400)*np.exp(-((cr-.15)/.10)**2), S["S22"]-.05, .30); put(fx, knock(), at("S22", .35), .5, .4)
for i in range(9): put(fx, step(), S["S22"]+.25+i*.21+rng.normal()*.012, .34, .2*(-1)**i)
t = t_(.10); put(fx, np.sin(2*np.pi*2600*t)*np.exp(-t*60)+np.sin(2*np.pi*3900*t)*np.exp(-t*80)*.6, at("S24", .25), .05); put(fx, beat(1), S["S24"], .5); fx = rev(fx, .9, .22)
# voices: laptop/monitor colouring for the couple when heard through the call
V = np.zeros((N, 2))
for l in F["lines"]:
    x, sr = sf.read(f"{vo}/{l['id']}.wav"); x = resample_poly(x, SR, sr); x = filt(x, 80); x /= np.sqrt((x[np.abs(x) > .02]**2).mean())
    if l["id"] in ("L06",): x = filt(x, 260, 5200)*1.1
    if l["who"] == "J": x = x+.5*filt(x, None, 180)
    put(V, x, l["start"], .105)
V = rev(V, .5, .05); env = np.sqrt(np.convolve((V[::480]**2).sum(1), np.ones(40)/40, 'same')); duck = 1-.45*np.minimum(1, env/.05); duck = np.interp(np.arange(N), np.arange(len(duck))*480, duck)
m = V+(mus*1.0+fx*.8+amb)*duck[:,None]; m = np.tanh(m*1.5)/1.5; m *= .84/np.abs(m).max(); sf.write(out+"/film.wav", m, SR, subtype="PCM_16"); print("ok", D, np.sqrt((m**2).mean()))
