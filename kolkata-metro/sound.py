"""Music and sound effects on the film's timing: sound.py sfxdir out.wav [voice.mp3]. Clips come from Epidemic Sound (see README); a soft pad in D is synthesised."""
import sys, subprocess, wave, numpy as np; sys.path.insert(0, 'blender')
from scipy.signal import butter, sosfilt; from timeline import *
SR = 48000; N = int(DUR * SR); mix = np.zeros((N, 2)); C = {}
def ld(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4').reshape(-1, 2).astype(float)
def cl(n):
    if n not in C: x = ld(f'{sys.argv[1]}/{n}.mp3'); C[n] = x / np.abs(x).max()
    return C[n]
def put(n, at, g, d=None, ss=0., fi=.02, fo=.3, bus=None, lp=None):
    x = cl(n)[int(ss * SR):]; x = x[:int(d * SR)] if d else x; x = x.copy(); a, r = int(fi * SR), int(fo * SR); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-r:] *= np.linspace(1, 0, r)[:, None]
    if lp: x = sosfilt(butter(2, lp, 'low', fs=SR, output='sos'), x, axis=0)
    i = int(at * SR)
    if i < 0: x = x[-i:]; i = 0
    x = x[:N - i]; (mix if bus is None else bus)[i:i + len(x)] += x * g
mus = np.zeros((N, 2)); L = 19.2
for i in range(4): put('loop', i * L, .55, L, fi=.004, fo=.01, bus=mus)
T = np.arange(N) / SR
for f, g in ((73.42, .09), (110., .05), (146.83, .045), (174.61, .028), (220., .022)):
    for c, dt in ((0, .997), (1, 1.003)): mus[:, c] += g * np.sin(2 * np.pi * f * dt * T + .6 * np.sin(2 * np.pi * .13 * T + f)) * (.75 + .25 * np.sin(2 * np.pi * .05 * T + f))
mus *= np.interp(T, [0, 1, 5.5, 7, 21, 23, 30, 38, 45.5, 47, 53.5, 55, 62, 67, DUR], [.5, .8, .8, .65, .8, 1, .85, 1.15, 1.1, .5, .5, .8, .8, .9, .15])[:, None]
t = T0; put('tom', 6, .35, 15.5, fo=2, bus=mus); put('tom', 30, .45, 16, fo=1, bus=mus)
put('braam', .15, .62, fo=2); put('fall', 0, .55, 6.8, ss=5, fi=.05, fo=1.2); put('splash', .1, .5, 6, fo=1.5); put('whoosh', .0, .3)
put('whoosh', t['island'] - .9, .30); put('fall', t['island'], .10, 8, ss=30, fi=1, fo=1)
put('whoosh', t['drop'] - .9, .30); put('splash', t['drop'] + 1.0, .55, 7, fo=2); put('under', t['drop'] + 2, .40, 6, ss=10, fi=1.5, fo=1)
b = t['burst']; put('riser', b + 1.15 - 15.45, .45, fo=.05); put('grind', b - .3, .38, 8.6, ss=12, fi=.3, fo=.8); put('break', b + 1.1, .95, 7.5, fo=2); put('braam', b + 1.1, .55, 6, fo=2.5)
b = t['build']; put('whoosh', b - .9, .25); q = np.random.RandomState(3); [put('block', b + .3 + .32 * i, q.uniform(.12, .32), lp=q.uniform(900, 4000)) for i in range(24)]; put('build', t['rush'] - 7.2, .5)
b = t['rush']; put('train', b - .2, .85, 8.8, ss=6, fi=1.2, fo=.5); put('whoosh', b + 6.2, .5)
b = t['glass']; put('under', b - .1, .85, 8.6, ss=30, fi=.5, fo=.8); put('train', b, .10, 8, ss=4, fi=1, fo=1, lp=300)
b = t['lift']; put('braam', b + .2, .5, 7, fo=3); put('fall', b, .50, 8.4, ss=50, fi=1.2, fo=1); put('splash', b, .25, 6, fo=2)
b = t['close']; put('fall', b, .38, 6, ss=70, fi=.8, fo=2); put('train', b, .28, 5, ss=7, fi=.6, fo=2, lp=1500); put('splash', b + 3.6, .8, 4.2, fo=2.2); put('whoosh', b + 2.6, .4)
mix += mus
if len(sys.argv) > 3:      # the channel's own voice: bed ducks under it
    v = ld(sys.argv[3])[:N]; v = np.pad(v / np.abs(v).max(), ((0, N - len(v)), (0, 0))); e = sosfilt(butter(1, 2.5, 'low', fs=SR, output='sos'), np.abs(v).mean(1)); e = np.clip(e / .05, 0, 1); mix = mix * (1 - .72 * e)[:, None] + v * 1.15
mix = np.tanh(mix * .95); mix[-int(.6 * SR):] *= np.linspace(1, 0, int(.6 * SR))[:, None]; mix *= .84 / np.abs(mix).max(); w = wave.open(sys.argv[2], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes()); w.close()
