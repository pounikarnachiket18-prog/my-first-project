"""Cracker sounds from the same cue sheet as the picture -> remotion/public/crackers.wav (120 s, stereo). All synthesised, so there is nothing to license."""
import os, sys, wave, numpy as np
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, os.path.join(H, "blender", "lib")); import shells as S
SR = 48000; L = 120*SR; out = np.zeros((L, 2)); wet = np.zeros((L, 2)); g = np.random.default_rng(7)
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); X *= 1/(1+(np.maximum(f, 1e-3)/hi)**4)*(1/(1+(lo/np.maximum(f, 1e-3))**4)); return np.fft.irfft(X, len(x))
def put(x, t, pan, k, send=.35):
    i = int(t*SR); 
    if i < 0 or i >= L: return
    x = x[:L-i]; a = (pan+1)*np.pi/4; q = np.stack([x*np.cos(a), x*np.sin(a)], 1)*k; out[i:i+len(x)] += q; wet[i:i+len(x)] += q*send
def boom(big=1.):
    n = int(1.5*SR); t = np.arange(n)/SR; f = 38+95*np.exp(-t/.045); thump = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/(.17*big)); body = band(g.normal(size=n), 60, 900)*np.exp(-t/.13)*2.2; crack = band(g.normal(size=n), 900, 9000)*np.exp(-t/.016)*1.5; air = band(g.normal(size=n), 150, 1800)*np.exp(-t/.5)*.35
    x = np.tanh((thump*1.1+body+crack+air)*1.5); return x*np.minimum(1, t/.0006)
def pop(big=1.):
    n = int(.07*SR); t = np.arange(n)/SR; return np.tanh(band(g.normal(size=n), 700 if big < 1.5 else 250, 11000)*np.exp(-t/(.0045*big))*2.4)
def rise(d):
    n = int(d*SR); t = np.arange(n)/n; f = 1500+1500*t**.7+60*np.sin(2*np.pi*17*t*d); w = np.sin(2*np.pi*np.cumsum(f)/SR)*.35; return (w+band(g.normal(size=n), 1800, 7000)*.6)*np.sin(np.pi*np.minimum(1, t*1.02))**1.2*(.3+.7*t)*np.minimum(1, (1-t)/.05)
for tb, sid, x, y, r, kind, c, k in S.CUE:
    if not k: continue
    p = x*.7; near = k > .5; put(rise(S.RISE), tb-S.RISE, p, .085*k); put(boom(1+r), tb+.02, p, .62*k*(.8+.7*r))
    if kind in ("crackle", "willow"):      # the stars themselves crackle
        n = int((95 if kind == "crackle" else 45)*(1 if near else .5)); t0 = .62 if kind == "crackle" else .95
        for q in np.sort(t0+g.gamma(2.2, .20, n)): put(pop(g.uniform(.6, 1.3)), tb+q, np.clip(p+g.normal()*.35, -1, 1), .17*k*g.uniform(.35, 1), .5)
for a, b, k, p in ((.05, 1.35, .18, -.5), (91.45, 94.35, .20, -.55), (91.9, 94.6, .17, .6), (112.0, 113.6, .13, .5)):      # strings of ground crackers down in the lanes while she turns
    t = a
    while t < b: put(pop(g.uniform(1.4, 2.6)), t, p+g.normal()*.08, k*g.uniform(.5, 1.)*min(1, (t-a)/.3+.3), .6); t += g.exponential(.045)+.012
n = int(2.2*SR); t = np.arange(n)/SR; m = L+n; Y = np.zeros((L, 2))
for ch in (0, 1): ir = band(g.normal(size=n), 120, 3800)*np.exp(-t/.55)*np.minimum(1, t/.02); ir /= np.sqrt((ir**2).sum()); Y[:, ch] = np.fft.irfft(np.fft.rfft(wet[:, ch], m)*np.fft.rfft(ir, m), m)[:L]      # echo off the old city
x = out+Y*1.1; x = np.tanh(x*.95); x *= .80/abs(x).max(); i = int(119.2*SR); x[i:] *= np.linspace(1, 0, L-i)[:, None]
w = wave.open(os.path.join(H, "remotion", "public", "crackers.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype("<i2").tobytes()); w.close(); print("crackers.wav", abs(x).max())
