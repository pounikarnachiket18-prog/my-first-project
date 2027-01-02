"""Original suspense bed and effects for the 70.2 s film, synthesised here. Writes assets/build/music.wav (48 kHz stereo)."""
import numpy as np, wave, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "blender")); from edl import TOTAL, SEG, out as OUT
from numpy.fft import rfft, irfft, rfftfreq
SR, D = 48000, TOTAL/24; N = int(SR*D); t = np.arange(N)/SR; rng = np.random.default_rng(7); out = np.zeros((N, 2))
O = lambda x: next(q for q in (OUT(x+k*.05) for k in range(80)) if q is not None) if x < 70.2 else D      # story time -> film time
S0 = OUT(100.)-62.      # the split-screen and panic sounds are written as if they began at 62 s
def band(x, lo, hi): X = rfft(x); f = rfftfreq(len(x), 1/SR); return irfft(X/(1+(f/hi)**6)*(1-1/(1+(f/max(lo, 1))**6)), len(x))
def put(x, at, g=1., pan=0.):
    at = O(at); i = int(at*SR); x = x[:max(0, N-i)]; out[i:i+len(x), 0] += x*g*(1-max(0, pan)); out[i:i+len(x), 1] += x*g*(1+min(0, pan))
def env(P): return np.interp(t, [O(p[0]) for p in P], [p[1] for p in P])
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
for a, b in ((56.45, 57.25), (60.85, 61.45)): i, j = int((O(a)-.02)*SR), int(O(b)*SR); out[i:j] *= .22; put(buzz(.25), a-.25, .10); put(clank(900), a, .35); put(down(), a, .28); put(clank(1200), b, .30); put(buzz(.22), b, .10); put(thud(48), a+.28, .5); put(thud(44), a+.45, .4)
put(clank(2600), 52.72, .16); u = np.arange(int(SR*1.65))/SR; put(.5*np.sin(2*np.pi*50*u)+.3*np.sin(2*np.pi*150*u)+.25*rng.normal(size=len(u)), 53.05, .035); put(np.sin(2*np.pi*1180*u[:4000]), 53.08, .07)
fan = band(rng.normal(size=N), 90, 420); out += (fan/np.abs(fan).max()*.035*(.6+.4*np.sin(2*np.pi*2.3*t))*((t < O(22.6)) | ((t > O(25.3)) & (t < O(40)))))[:, None]
def raw(x, at, g): i = int((at+S0)*SR); x = x[:N-i]; out[i:i+len(x)] += (x*g)[:, None]
i, j = int((62.0+S0)*SR), int((64.5+S0)*SR); out[i:j] *= np.linspace(.55, .30, j-i)[:, None]; u = np.arange(int(SR*2.1))/SR; raw(hit(34, 2.4), 62.30, 1.0); raw(slide(.22), 61.95, .22)
raw(sum(np.sin(2*np.pi*f*(1+.012*u)*u+1.8*np.sin(2*np.pi*6.5*u+q))*w for q, (f, w) in enumerate(((622, 1), (659, 1), (932, .8), (988, .8), (1397, .5))))*np.minimum(1, u/.02)*np.exp(-u*1.5), 62.30, .075); raw(rise(.28), 62.02, .22); raw(slide(.45), 62.92, .10)
raw(hit(44, 1.2), 64.5, .55); raw(rise(2.3), 64.6, .17)
for k in range(9): raw(clank(4300+300*(k % 3))[:5000], 64.62+k*.27, .05)
for x in (63.35, 63.52, 64.05, 64.22, *[64.62+k*.40+q for k in range(6) for q in (0, .15)]): raw(thud(48), x, .5)
# the call to the police: key tones, ringing, pick-up, night, wireless, siren
def at_(x, src, g): i = int(OUT(src)*SR); x = x[:N-i]; out[i:i+len(x)] += (x*g)[:, None]
def tone(d, *f): u = np.arange(int(SR*d))/SR; return sum(np.sin(2*np.pi*q*u) for q in f)/len(f)*np.minimum(1, u/.004)*np.minimum(1, (d-u)/.008)
i, j = int(OUT(400.)*SR), int(OUT(461.74)*SR); out[i:j] *= .6
for x, f in ((410.55, (697, 1209)), (411.20, (941, 1336)), (411.85, (941, 1336))): at_(tone(.17, *f), x, .30); at_(clank(1900)[:3000], x, .18)
at_(tone(.55, 400, 425), 412.15, .10); at_(hit(46, 1.2), 400.05, .25); at_(hit(40, 1.6), 420.0, .45)
def bell(d): u = np.arange(int(SR*d))/SR; return sum(np.sin(2*np.pi*f*u)*g for f, g in ((1480, 1), (1870, .8), (2960, .4), (3740, .3)))*(.55+.45*np.sign(np.sin(2*np.pi*22*u)))*np.minimum(1, u/.01)*np.minimum(1, (d-u)/.05)*.4
at_(bell(.45), 420.35, .07); at_(bell(.45), 420.95, .07); at_(bell(.45), 421.5, .09); at_(bell(.42), 430.0, .30); at_(clank(1300), 430.47, .40); at_(slide(.3), 430.5, .08)
u = np.arange(int(SR*1.95))/SR; at_(np.sin(2*np.pi*4300*u)*(np.sin(2*np.pi*28*u) > 0)*(np.sin(2*np.pi*1.7*u) > -.2), 420.0, .018); m_ = np.arange(int(SR*.35))/SR; at_(band(rng.normal(size=len(m_)), 900, 3200)*np.exp(-m_*7), 430.62, .22)
for k in range(8): at_(thud(50), 440.1+k*.43, .5); at_(thud(46), 440.1+k*.43+.15, .4)
at_(hit(), 460.26, .34); at_(clank(1500), 460.32, .16); at_(slam(), 452.62, .22); u = np.arange(int(SR*1.05))/SR; at_(np.sin(2*np.pi*np.cumsum(620+420*np.sin(np.pi*u/1.05)**2)/SR)*np.minimum(1, u/.3)*np.minimum(1, (1.05-u)/.1), 452.66, .10)
i = int(OUT(620.18)*SR); out[:i] *= .30; at_(hit(), 620.2, .30); at_(bang(), 620.2, .55); at_(clank(2600), 620.2, .42); at_(clank(3100), 620.6, .30); at_(slide(.4), 620.6, .16)      # an ordinary evening, until the phone falls
fade = np.minimum(1, t/.05)*np.minimum(1, (D-t)/.25); out *= fade[:, None]; out = np.tanh(out*1.15); out *= .80/np.abs(out).max()
w = wave.open(os.path.join(os.path.dirname(__file__), "..", "assets", "build", "music.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
