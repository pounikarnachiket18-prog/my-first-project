"""v7 (1:20 cut) audio: the user's ElevenLabs take, cut into its lines (vo_src/vo_lines.json), sped up
(edl.json speed, pitch kept) and placed at each line's slot; the source-timed SFX stem re-cut with the same
edit list (20 ms crossfades); the licence-free v2 music bed with its finale under the disclaimer + end card.
Output: audio/out/v7_mix.wav"""
import os, json, math, wave
import numpy as np
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out'); SR = 48000
E7 = json.load(open(os.path.join(HERE, '../../video/public/jcb7/edl.json')))
FRAMES = int(os.environ['JCB_FRAMES']); DUR = FRAMES / 30; N = int(round(DUR * SR))
FILM = round(E7['film'] * 30) / 30
def read(p, filt=''):
    tmp = os.path.join(OUT, '_tmp7.wav')
    os.system(f'ffmpeg -y -loglevel error -i "{p}" {filt} -ar {SR} -ac 2 "{tmp}"')
    w = wave.open(tmp); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2) / 32768.0
    os.remove(tmp); return a
def write(p, a):
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
fit = lambda a, n: np.pad(a, ((0, max(0, n - len(a))), (0, 0)))[:n]
# --- voice
sp = E7['speed']
vo = read(os.path.join(HERE, 'vo_src/vo_v6_elevenlabs.mp3'), f'-af atempo={sp}')
V = np.zeros((N, 2))
for l in E7['lines']:
    a = int(max(0, l['vo_a'] / sp - 0.03) * SR); b = int((l['vo_b'] / sp + 0.06) * SR)
    seg = vo[a:b].copy(); f = int(0.012 * SR)
    seg[:f] *= np.linspace(0, 1, f)[:, None]; seg[-f:] *= np.linspace(1, 0, f)[:, None]
    o = int((l['out_a'] - 0.03) * SR); seg = seg[:max(0, N - o)]; V[o:o + len(seg)] += seg
# --- sfx re-cut
src = read(os.path.join(OUT, 'sfx_mix.wav')); sfx = np.zeros((N, 2)); xf = int(0.02 * SR)
for e in E7['edl']:
    a = int(e['src_a'] * SR); b = int(e['src_b'] * SR) + xf; seg = src[a:b].copy()
    seg[:xf] *= np.linspace(0, 1, xf)[:, None]; seg[-xf:] *= np.linspace(1, 0, xf)[:, None]
    o = int(e['out_a'] * SR); seg = seg[:max(0, N - o)]; sfx[o:o + len(seg)] += seg
k = int(FILM * SR)
sfx[k:k + int(1.0 * SR)] *= np.linspace(1, 0, min(int(1.0 * SR), N - k))[:, None]; sfx[k + int(1.0 * SR):] = 0
# --- music
M2 = read(os.path.join(OUT, 'v2_music.wav'))
fin0 = 168.5 - 2.0; L = 4 * SR
music = fit(M2, N); music[k - 2 * SR:k + 2 * SR] *= np.linspace(1, 0, L)[:, None]; music[k + 2 * SR:] = 0
fin = fit(M2[int(fin0 * SR):], N - (k - 2 * SR)); fin[:L] *= np.linspace(0, 1, L)[:, None]; music[k - 2 * SR:] += fin
fo = int(1.5 * SR); music[-fo:] *= np.linspace(1, 0, fo)[:, None]
# --- duck + mix
env = sosfilt(butter(1, 4, 'lowpass', fs=SR, output='sos'), np.abs(V).mean(1))
on = np.clip(env / (np.percentile(env[env > 1e-4], 60) + 1e-9), 0, 1)
on = sosfilt(butter(1, 2, 'lowpass', fs=SR, output='sos'), on)[:, None]
mix = sfx * 0.8 * (1 - 0.45 * on) + music * 0.40 * (1 - 0.7 * on) + V * 1.0
pk = np.max(np.abs(mix)) + 1e-9
mix = np.tanh(mix / pk * 1.3) / math.tanh(1.3) * 0.89
write(os.path.join(OUT, 'v7_mix.wav'), mix); print(f'wrote v7_mix.wav {N / SR:.2f}s, film {FILM:.2f}s, {len(E7["lines"])} VO lines')
