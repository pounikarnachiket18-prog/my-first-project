"""Sound design that follows the shots: vehicles, rain, waterfalls, site work, wind.   sound.py out.wav [--seconds 50]
Everything is laid on a circular timeline, so the end runs into the start without a jump."""
import os, sys, argparse, subprocess, json, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D + '/blender', D + '/../village-dam/blender']; import mlshots as S, retime, title
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--seconds', type=float, default=50.); ap.add_argument('--edl', help='shot times from voicecut.py; leaves the title sounds out'); a = ap.parse_args()
SR = 48000; N = round(a.seconds * SR); rng = np.random.RandomState(5)
def load(n):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{D}/assets/sfx/{n}.flac', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); return x * (.1 / np.sqrt(np.mean(x**2)))
X = {n: load(n) for n in 'bed1 bed2 birds car1 carhwy cons fall1 fall2 horn idle rain1 rain2 semi1 thunder wind whoosh boom'.split()}
def bed(x, xf=1.2):
    """endless circular bed from a short recording: overlapping, equal-power crossfaded grains"""
    o = np.zeros(N, np.float32); f = int(min(xf, len(x) / SR / 4) * SR); L = len(x); n = max(1, int(np.ceil(N / (L - f)))); hop = N / n; L = int(hop) + f; k0 = rng.randint(N)
    w = np.ones(L, np.float32); r = np.sin(np.linspace(0, np.pi / 2, f)); w[:f] = r; w[-f:] = r[::-1]
    for i in range(n): m = min(L, len(x)); np.add.at(o, (k0 + int(i * hop) + np.arange(m)) % N, x[:m] * w[:m])
    return o
st = lambda x: np.stack([bed(x), bed(x)])          # left and right start at different places: wide, natural
#  shot ends on the finished timeline
names = list(S.SH); n = np.array([round(S.SH[k][0] * S.OF) for k in names], float); e = retime.maps(a.seconds)[1](np.r_[0, np.cumsum(n)] / S.OF); T0 = dict(zip(names, e)); LEN = dict(zip(names, np.diff(e)))
if a.edl: E = json.load(open(a.edl)); T0 = {x['shot']: x['t0'] for x in E}; LEN = {x['shot']: x['t1'] - x['t0'] for x in E}
def curve(g, xf=.45):
    """level per shot with soft changes, circular"""
    c = np.zeros(N, np.float32)
    for k, v in g.items(): c[int(T0[k] * SR):int((T0[k] + LEN[k]) * SR)] = v
    f = int(xf * SR); c = np.concatenate([c[-f:], c, c[:f]]); q = np.cumsum(np.r_[0., c.astype(np.float64)]); return ((q[f:] - q[:-f]) / f)[f // 2:f // 2 + N].astype(np.float32)
M = np.zeros((2, N), np.float32); V = np.zeros((2, N), np.float32)          # V: vehicles, also sent to the tunnel echo
rain = dict(G=.75, I=.85, S=.8, R=1.)
V += (st(X['bed1']) * .8 + st(X['bed2']) * .8) * curve(dict(A=1.1, B=.8, C=.22, P=.35, Q=1.1, R=.9, O=.35))
M += st(X['rain1']) * curve(rain) * 1.0 + st(X['rain2']) * curve(rain) * .45
M += st(X['fall1']) * curve(dict(S=.8, I=.25, G=.18, R=.15)) + st(X['fall2']) * curve(dict(S=.5, G=.15, I=.2))
M += 1.9 * st(X['cons']) * curve(dict(D=.75, E=.6, F=.3, H=.65, J=.5, K=.4, L=.45, M=.4, N=.5)) + 1.6 * st(X['idle']) * curve(dict(D=.28, N=.5, O=.55, E=.08))
M += 1.6 * st(X['wind']) * curve(dict(A=.08, B=.3, C=.4, D=.12, E=.28, F=.4, H=.25, J=.3, K=.4, L=.4, M=.35, P=.35, O=.1)) + st(X['birds']) * curve(dict(C=.16, D=.12, E=.12, F=.2, L=.12, M=.12, P=.2))
def hit(bus, x, shot, u, g, p0=0., p1=0., peak=None):
    """one event whose loudest moment lands at u of the shot, moving from pan p0 to p1"""
    x = X[x].copy(); f = int(.12 * SR); x[:f] *= np.linspace(0, 1, f); x[-3 * f:] *= np.linspace(1, 0, 3 * f); s = np.convolve(np.abs(x[::48]), np.ones(150) / 150, 'same'); pk = np.argmax(s) * 48 if peak is None else int(peak * SR)
    i = (int((T0[shot] + u * LEN[shot]) * SR) - pk + np.arange(len(x))) % N; p = (np.linspace(p0, p1, len(x)) + 1) * np.pi / 4; np.add.at(bus[0], i, x * g * np.cos(p) * 1.4); np.add.at(bus[1], i, x * g * np.sin(p) * 1.4)
hit(V, 'carhwy', 'A', .55, 1.1, -.7, .5); hit(V, 'car1', 'A', .9, .7, .7, -.5); hit(V, 'semi1', 'B', .35, .8, .6, -.6)
hit(V, 'semi1', 'O', .5, 1.0, -.5, .5); hit(V, 'car1', 'R', .2, 1.0, -.7, .7); hit(V, 'semi1', 'R', .75, 1.2, -.6, .6)
hit(V, 'horn', 'Q', .30, .55, -.1, .1); hit(V, 'carhwy', 'Q', .45, 1.0, .6, -.5); hit(V, 'semi1', 'Q', .8, 1.0, -.4, .4)
hit(M, 'thunder', 'G', .25, .7, -.3, .2); hit(M, 'thunder', 'S', .15, .5, .4, -.1)
ua = lambda t: (t - T0['A']) / LEN['A']
if a.seconds < retime.FILM - 1 and not a.edl: hit(M, 'whoosh', 'A', ua(title.T_IN + .22), .8, -.5, .5); hit(M, 'boom', 'A', ua(title.T_JOIN + .06), 1.3)
#  tunnel echo on the vehicles while the camera is inside
q = int(1.6 * SR); ir = rng.randn(2, q).astype(np.float32) * np.exp(-np.arange(q) / (.38 * SR)); k = np.ones(24) / 24; ir = np.stack([np.convolve(r, k, 'same') for r in ir]); ir /= np.sqrt((ir**2).sum(1, keepdims=True))
wet = np.fft.irfft(np.fft.rfft(V, axis=1) * np.fft.rfft(ir, N, axis=1), N, axis=1).astype(np.float32); t = np.arange(N) / SR; tun = np.clip((t - T0['Q'] - .70 * LEN['Q']) / (.12 * LEN['Q']), 0, 1) + np.clip(1 - (t - T0['A'] - .22 * LEN['A']) / (.12 * LEN['A']), 0, 1); V = V * (1 - .25 * tun) + wet * .9 * tun
o = M + V; F = np.fft.rfft(o, axis=1); fr = np.fft.rfftfreq(N, 1 / SR); o = np.fft.irfft(F * (fr**4 / (fr**4 + 45.**4)), N, axis=1); g = np.tanh(o / .5) * .5
r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-'], input=g.T.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); I = float(r.rsplit('I:', 1)[1].split()[0]); g = np.clip(g * 10**((-17 - I) / 20), -.89, .89)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le', a.out], input=g.T.astype(np.float32).tobytes(), check=True)
print('was', I, 'LUFS -> -17; peak', round(float(np.abs(g).max()), 3), 'seam step', np.abs(g[:, 0] - g[:, -1]).max().round(4))
for s in names: i = slice(int(T0[s] * SR), int((T0[s] + LEN[s]) * SR)); print(s, round(T0[s], 2), 'dB', round(20 * np.log10(np.sqrt(np.mean(g[:, i]**2)) + 1e-9), 1), end=' | ')
