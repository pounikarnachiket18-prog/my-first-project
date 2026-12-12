"""v5 audio (shot-for-shot reference remake, same control timeline): the v1 procedural SFX stem (audio/out/sfx_mix.wav, made from the same
anim.py timeline: engine, hydraulics, slew, tracks, clicks, beeps, mud), plus the self-generated licence-free
music bed from v2 (audio/out/v2_music.wav), with its finale under the disclaimer + end card.
Optional narration: audio/vo_v5.wav (from 0 s) ducks music and SFX.  Output: audio/out/v5_mix.wav."""
import os, wave, math
import numpy as np
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
SR = 48000
OUTRO = 3178 / 30  # end of the reference-length picture
DUR = int(os.environ.get("JCB_FRAMES", 3178 + 105)) / 30  # must match the composition length (V5_FRAMES / V6_FRAMES)
N = int(round(DUR * SR))


def read(p):
    tmp = os.path.join(OUT, '_tmp_read.wav')
    os.system(f'ffmpeg -y -loglevel error -i "{p}" -ar {SR} -ac 2 "{tmp}"')
    w = wave.open(tmp)
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2) / 32768.0
    os.remove(tmp)
    return a


def write(p, a):
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def fit(a, n):
    return np.pad(a, ((0, max(0, n - len(a))), (0, 0)))[:n]


sfx = fit(read(os.path.join(OUT, 'sfx_mix.wav')), N)
k = int(OUTRO * SR)
sfx[k:k + int(1.2 * SR)] *= np.linspace(1, 0, int(1.2 * SR))[:, None]
sfx[k + int(1.2 * SR):] = 0

M2 = read(os.path.join(OUT, 'v2_music.wav'))
fin0 = 168.5 - 2.0  # v2 finale (outro) section, 2 s early so its downbeat lands on the disclaimer
bed = fit(M2, N)
fin = fit(M2[int(fin0 * SR):], N - (k - 2 * SR))
L = 4 * SR
music = bed.copy()
music[k - 2 * SR:k + 2 * SR] *= np.linspace(1, 0, L)[:, None]
music[k + 2 * SR:] = 0
fin[:L] *= np.linspace(0, 1, L)[:, None]
music[k - 2 * SR:] += fin
fo = int(2.0 * SR)
music[-fo:] *= np.linspace(1, 0, fo)[:, None]

vo_p = os.path.join(HERE, 'vo_v5.wav')
if os.path.exists(vo_p):
    V = fit(read(vo_p), N)
    env = sosfilt(butter(1, 4, 'lowpass', fs=SR, output='sos'), np.abs(V).mean(1))
    on = np.clip(env / (np.percentile(env[env > 1e-4], 60) + 1e-9), 0, 1) if (env > 1e-4).any() else env
    on = sosfilt(butter(1, 2, 'lowpass', fs=SR, output='sos'), on)[:, None]
    mix = sfx * 0.85 * (1 - 0.37 * on) + music * 0.42 * (1 - 0.65 * on) + V
    print('narration mixed from vo_v5.wav')
else:
    mix = sfx * 0.85 + music * 0.5
pk = np.max(np.abs(mix)) + 1e-9
mix = np.tanh(mix / pk * 1.3) / math.tanh(1.3) * 0.89
write(os.path.join(OUT, 'v5_mix.wav'), mix)
print(f'wrote v5_mix.wav  {N / SR:.2f}s')
