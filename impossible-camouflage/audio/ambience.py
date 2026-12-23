"""Original synthesised sea ambience for the moving test. usage: ambience.py out.wav seconds cut"""
import sys, wave, numpy as np
out, T, cut = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); sr = 48000; n = int(T*sr); t = np.arange(n)/sr; r = np.random.RandomState(4)
def band(lo, hi, tilt=1.): f = np.fft.rfftfreq(n, 1/sr); F = np.fft.rfft(r.randn(n)); w = np.exp(-(np.log(np.maximum(f, 1)/np.sqrt(lo*hi))/np.log(np.sqrt(hi/lo)))**2)/np.maximum(f, 20)**(tilt/2); x = np.fft.irfft(F*w, n); return x/x.std()
swell = .55+.45*np.sin(2*np.pi*t/3.7+.4)*np.sin(2*np.pi*t/5.3+1); L = []
for ch in range(2): L.append(.10*band(60, 700)*swell+.030*band(1800, 7000)*swell**2+.035*band(250, 900)*(.6+.4*np.sin(2*np.pi*t/6.1+ch)))
for t0 in (.7, 2.6, 3.8):     # hull creaks on the deck shot
    d = .55; k = (t >= t0) & (t < t0+d); u = (t[k]-t0)/d; ph = 2*np.pi*np.cumsum(120+70*u+18*np.sin(u*40))/sr; c = (np.sign(np.sin(ph))*.4+np.sin(ph*2.7)*.3)*np.sin(np.pi*u)**2*(.4+.6*(np.sin(u*170) > 0))
    c = np.convolve(c, np.ones(40)/40, 'same')
    for x in L: x[k] += .05*c
g = np.where(t < cut, .8, 1.)*np.minimum(1, t/.3)*np.minimum(1, (T-t)/.8); x = np.stack(L, 1)*g[:, None]; x = x/np.abs(x).max()*.5
with wave.open(out, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x*32767).astype('<i2').tobytes())
