"""Warm close for the stories cut: the suspense resolves to D major, soft strings and a few piano notes. warm(start, end, SR) -> stereo, whole length"""
import numpy as np
from scipy.signal import butter, sosfilt
def warm(a, D, SR=48000):
    rng = np.random.default_rng(5); N = int(D*SR); M = np.zeros((N, 2)); hz = lambda n: 440*2**((n-69)/12); lp = butter(2, 1500, 'lp', fs=SR, output='sos')
    def put(x, t, g, pan=0.): i = int(t*SR); x = x[:max(0, N-i)]; q = (pan+1)*np.pi/4; M[i:i+len(x)] += np.stack([x*np.cos(q), x*np.sin(q)], 1)*g*1.41
    d = D-a; t = np.arange(int(d*SR))/SR; e = np.minimum(1, t/.7)*np.interp(t, [0, d-.6, d-.02], [1, 1, 0])
    for n in (38, 50, 57, 62, 66, 69):
        for k in range(4): f = hz(n+rng.normal()*.05); put(sosfilt(lp, 2*((f*t+rng.uniform()+.0008*np.sin(2*np.pi*5*t)) % 1)-1)*e, a, .011, (k/1.5-1)*.6)
    for x, n in ((.15, 62), (.75, 66), (1.35, 69), (1.95, 74), (2.75, 69), (2.75, 62)):
        q = np.arange(int(2.4*SR))/SR; f = hz(n); put(sum(np.sin(2*np.pi*f*k*q)*np.exp(-q*(1.3+k*.8))/k**1.6 for k in range(1, 7))*np.minimum(1, q/.004)*np.interp(a+x+q, [D-.5, D-.02], [1, 0]), a+x, .10, .2)
    return M
