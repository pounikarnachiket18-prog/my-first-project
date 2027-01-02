"""Original suspense bed and effects for the 70.2 s film, synthesised here. Writes assets/build/music.wav (48 kHz stereo)."""
import numpy as np, wave, os
from numpy.fft import rfft, irfft, rfftfreq
SR, D = 48000, 75.2; N = int(SR*D); t = np.arange(N)/SR; rng = np.random.default_rng(7); out = np.zeros((N, 2))
INS = 5.      # the split-screen shock and mummy's panic, inserted at 62 s
def band(x, lo, hi): X = rfft(x); f = rfftfreq(len(x), 1/SR); return irfft(X/(1+(f/hi)**6)*(1-1/(1+(f/max(lo, 1))**6)), len(x))
def put(x, at, g=1., pan=0.):
    at += INS if at >= 62 else 0; i = int(at*SR); x = x[:max(0, N-i)]; out[i:i+len(x), 0] += x*g*(1-max(0, pan)); out[i:i+len(x), 1] += x*g*(1+min(0, pan))
def env(P): return np.interp(t, [p[0]+(INS if p[0] >= 62 else 0) for p in P], [p[1] for p in P])
E = env([(0, .5), (5, .3), (9, .6), (15, .5), (22, .7), (34, .85), (39.9, 1.25), (41.3, 1.2), (42.8, .22), (50.2, .16), (51, .4), (54.7, .9), (61, 1.1), (65, 1.25), (69.6, 1.3), (70.2, 0)])
for f, g in ((41.2, .30), (43.65, .22), (61.7, .12), (82.4, .07)): out += (np.sin(2*np.pi*f*t+.6*np.sin(2*np.pi*.11*t))*g*E*.42)[:, None]
air = band(rng.normal(size=N), 180, 700); air /= np.abs(air).max(); out += (air*.10*E*(.7+.3*np.sin(2*np.pi*.17*t)))[:, None]
for f, d in ((880, 0), (932.3, .2), (1244.5, .4)):   # thin high strings
    e = env([(0, 0), (1.2, .5), (3.4, .15), (11, .1), (12.1, .8), (13.5, .1), (34, .25), (39.9, 1.), (41, .2), (42.5, 0), (54.6, 0), (57, .7), (62, .9), (67, 1.), (69.8, 1.), (70.2, 0)]); ph = 2*np.pi*f*t+2.2*np.sin(2*np.pi*5.6*t+d*9); out += np.stack([np.sin(ph), np.sin(ph+.5)], 1)*(.010*e)[:, None]
def thud(f=55, d=.35): u = np.arange(int(SR*d))/SR; return np.sin(2*np.pi*(f*u+18*(1-np.exp(-u*22))/22))*np.exp(-u*11)
def heart(a, b, r0, r1, g):
    x = a
    while x < b: k = (x-a)/(b-a); put(thud(50), x, g*(.7+.5*k)); put(thud(46), x+.17, g*.6*(.7+.5*k)); x += r0+(r1-r0)*k
heart(11.2, 22.6, 1.05, .85, .30); heart(27, 39.9, .9, .48, .36); heart(55.5, 69.6, .95, .42, .38)
def hit(f=38, d=2.2): u = np.arange(int(SR*d))/SR; n = band(rng.normal(size=len(u)), 60, 1800); n /= np.abs(n).max(); return np.sin(2*np.pi*(f*u+1.6*(1-np.exp(-u*14))))*np.exp(-u*2.2)+.5*n*np.exp(-u*9)
for x, g in ((1.1, .55), (8.78, .5), (12.0, .5), (39.3, .8), (52.3, .45), (53.05, .6), (57.25, .9), (61.45, .8), (63.8, .7), (69.9, .5)): put(hit(), x, g)
def rise(d): u = np.arange(int(SR*d))/SR; n = band(rng.normal(size=len(u)), 500, 5000); return n/np.abs(n).max()*(u/d)**3
put(rise(2.4), 36.9, .22); put(rise(1.6), 55.4, .16); put(rise(1.9), 68.0, .20)
def foot(): u = np.arange(int(SR*.16))/SR; n = band(rng.normal(size=len(u)), 120, 2600); return .8*n/np.abs(n).max()*np.exp(-u*38)+.5*np.sin(2*np.pi*82*u)*np.exp(-u*32)
for x in (36.45, 37.45, 38.5, 39.4, 40.0): put(foot(), x, .42)
for x in (41.6, 42.0, 42.35): put(foot(), x, .25)
for x in (53.3, 53.75, 54.2): put(foot(), x, .07, .4)
for x in (56.6, 56.85, 57.1, 60.95, 61.2, 67.8, 68.6, 69.3): put(foot(), x, .20, .25)
def slide(d): u = np.arange(int(SR*d))/SR; n = band(rng.normal(size=len(u)), 900, 5200); return n/np.abs(n).max()*np.sin(np.pi*u/d)**1.5
put(slide(.75), 1.78, .14); put(slide(.8), 12.05, .09); put(slide(.9), 38.4, .11)
def slam(): u = np.arange(int(SR*.9))/SR; n = band(rng.normal(size=len(u)), 60, 2400); return n/np.abs(n).max()*np.exp(-u*13)+.9*np.sin(2*np.pi*64*u)*np.exp(-u*9)
put(slam(), 40.40, .85)
def clank(f=2100): u = np.arange(int(SR*.35))/SR; return sum(np.sin(2*np.pi*f*k*u)*g for k, g in ((1, 1), (1.53, .6), (2.31, .4)))*np.exp(-u*26)*.5
put(clank(), 40.64, .30); put(clank(1700), 40.78, .38)
def bang(): u = np.arange(int(SR*.4))/SR; n = band(rng.normal(size=len(u)), 70, 1300); return n/np.abs(n).max()*np.exp(-u*20)+.8*np.sin(2*np.pi*75*u)*np.exp(-u*16)
for x, g in ((41.75, .30), (42.3, .26), (62.25, .62), (62.55, .55), (63.15, .7), (63.4, .5)): put(bang(), x, g); put(clank(1500), x+.02, g*.22)
for k in range(8): put(clank(5200)[:900]*np.exp(-np.arange(900)/180), 9.55+k*.5*1. if k < 3 else 13.2+(k-3)*.5, .035)     # clock in mummy's room
def buzz(d): u = np.arange(int(SR*d))/SR; return (np.sign(np.sin(2*np.pi*100*u))*.5+rng.normal(size=len(u))*.25)*(np.sin(2*np.pi*11*u) > .1)
def down(d=.7): u = np.arange(int(SR*d))/SR; return np.sin(2*np.pi*(150*u-85*u*u/d))*np.exp(-u*4)
for a, b in ((56.45, 57.25), (60.85, 61.45)): i, j = int((a-.02)*SR), int(b*SR); out[i:j] *= .22; put(buzz(.25), a-.25, .10); put(clank(900), a, .35); put(down(), a, .28); put(clank(1200), b, .30); put(buzz(.22), b, .10); put(thud(48), a+.28, .5); put(thud(44), a+.45, .4)
put(clank(2600), 52.72, .16); u = np.arange(int(SR*1.65))/SR; put(.5*np.sin(2*np.pi*50*u)+.3*np.sin(2*np.pi*150*u)+.25*rng.normal(size=len(u)), 53.05, .035); put(np.sin(2*np.pi*1180*u[:4000]), 53.08, .07)
fan = band(rng.normal(size=N), 90, 420); out += (fan/np.abs(fan).max()*.035*(.6+.4*np.sin(2*np.pi*2.3*t))*(t < 40))[:, None]
def raw(x, at, g): i = int(at*SR); x = x[:N-i]; out[i:i+len(x)] += (x*g)[:, None]
i, j = int(62.0*SR), int(64.5*SR); out[i:j] *= np.linspace(.55, .30, j-i)[:, None]; u = np.arange(int(SR*2.1))/SR; raw(hit(34, 2.4), 62.30, 1.0); raw(slide(.22), 61.95, .22)
raw(sum(np.sin(2*np.pi*f*(1+.012*u)*u+1.8*np.sin(2*np.pi*6.5*u+q))*w for q, (f, w) in enumerate(((622, 1), (659, 1), (932, .8), (988, .8), (1397, .5))))*np.minimum(1, u/.02)*np.exp(-u*1.5), 62.30, .075); raw(rise(.28), 62.02, .22); raw(slide(.45), 62.92, .10)
raw(hit(44, 1.2), 64.5, .55); raw(rise(2.3), 64.6, .17)
for k in range(9): raw(clank(4300+300*(k % 3))[:5000], 64.62+k*.27, .05)
for x in (63.35, 63.52, 64.05, 64.22, *[64.62+k*.40+q for k in range(6) for q in (0, .15)]): raw(thud(48), x, .5)
fade = np.minimum(1, t/.05)*np.minimum(1, (D-t)/.25); out *= fade[:, None]; out = np.tanh(out*1.15); out *= .80/np.abs(out).max()
w = wave.open(os.path.join(os.path.dirname(__file__), "..", "assets", "build", "music.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
