"""sound.py out.wav : natural sound laid on the shot times, circular so that the end runs into the start; no voice, no music"""
import sys, os, subprocess, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); import assemble as A
SR = 48000; st, tot = A.starts(); N = round(tot / A.FPS * SR); r = np.random.RandomState(2); T = {k: v / A.FPS for k, v in st.items()}; M = np.zeros((2, N)); E = np.zeros((2, N))
def ld(n): x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{D}/assets/sfx/{n}.flac', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); return x / (np.abs(x).max() + 1e-9)
S = {f[:-5]: ld(f[:-5]) for f in os.listdir(D + '/assets/sfx') if f.endswith('.flac')}
def bed(x, xf=.8):
    o = np.zeros(N); f = int(min(xf, len(x) / SR / 4) * SR); n = max(1, int(np.ceil(N / (len(x) - f)))); hop = N / n; L = int(hop) + f; w = np.ones(L); q = np.sin(np.linspace(0, np.pi / 2, f)); w[:f] = q; w[-f:] = q[::-1]; k = r.randint(N)
    for i in range(n): m = min(L, len(x)); np.add.at(o, (k + int(i * hop) + np.arange(m)) % N, x[:m] * w[:m])
    return o
def curve(g, xf=.5):
    c = np.zeros(N)
    for k, v in g.items(): c[int(T[k] * SR):int((T[k] + A.SH[k]) * SR)] = v
    f = int(xf * SR); c = np.concatenate([c[-f:], c, c[:f]]); q = np.cumsum(np.r_[0, c]); return ((q[f:] - q[:-f]) / f)[f // 2:f // 2 + N]
def hit(n, k, t, g, pan=0., echo=.5, a=0., b=None, rate=1., fade=.05):
    x = S[n][int(a * SR):int(b * SR) if b else None]; x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x); f = min(int(fade * SR), len(x) // 3); x[:f // 4 + 1] *= np.linspace(0, 1, f // 4 + 1); x[-f:] *= np.linspace(1, 0, f); i = (int((T[k] + t) * SR) + np.arange(len(x))) % N; p = (pan + 1) * np.pi / 4; Y = np.stack([x * np.cos(p), x * np.sin(p)]) * g * 1.3; [np.add.at(B[c], i, Y[c] * e) for B, e in ((M, 1), (E, echo)) for c in (0, 1)]
ins = dict(A=1, C=.7, D=.6, I=.8, E=1, T=.9, P=.25, N=1, R=.3, Z=1.)
for c in (0, 1): M[c] += bed(S['cave']) * curve(ins) * .30 + bed(S['fire']) * curve(dict(A=.10, C=.05, I=.10, E=.07, T=.08, N=.12, R=.06, Z=.10)) + bed(S['birds']) * curve(dict(B=.40)) + bed(S['sea']) * curve(dict(W=.75, N=.08))
hit('boom', 'A', .1, .55); hit('bell', 'B', .6, .40, -.2, .8); hit('bell', 'B', 4.2, .28, .3, .8, rate=1.12)
hit('wood', 'C', .5, .8, 0, .7, 0, 3.6, .85, .5); hit('coin', 'C', 3.3, .16, .2); hit('coin', 'D', .6, .20, -.3); hit('coin', 'D', 2.2, .14, .4, rate=.9); hit('bell', 'I', .4, .42, 0, 1.)
[hit('step', 'E', t, .30, .1 * (-1)**i, .8) for i, t in enumerate((.4, 2.4, 6.6, 11.0))]; hit('gate', 'E', 4.8, .65, 0, .9, rate=.8, fade=.4); hit('wood2', 'E', 8.4, .75, 0, .8, 0, 3.6, .85, .5); hit('boom', 'E', 13.2, .75, 0, 1.)
hit('paper', 'P', .5, .55, 0, .1); [hit('page', 'R', 3.85 + .52 * i, .5 + .05 * (i % 3), .25 - .08 * i, .15, rate=1.15 + .05 * (i % 2)) for i in range(7)]
hit('boom', 'Z', 8.65, .6, 0, 1.); hit('match', 'Z', 9.95, .32, -.2, .6)
# stone-room echo: decaying noise tail, circular convolution
L = int(2.4 * SR); h = r.normal(size=(2, L)) * np.exp(-np.arange(L) / SR / .55); h = np.stack([np.convolve(q, np.ones(14) / 14, 'same') for q in h]); h /= np.sqrt((h**2).sum(1, keepdims=True)); H = np.zeros((2, N)); H[:, :L] = h; M += .42 * np.fft.irfft(np.fft.rfft(E) * np.fft.rfft(H), N)
M = np.tanh(M * 1.1) * .82; M *= min(1, .84 / np.abs(M).max()); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', sys.argv[1]], input=M.T.astype(np.float32).tobytes(), check=True); print('seconds', N / SR, {k: round(v, 2) for k, v in T.items()}, 'peak', round(np.abs(M).max(), 2))
