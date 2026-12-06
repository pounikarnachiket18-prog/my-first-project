"""Mix the narration (audio/vo_v2.wav, already placed on the film timeline from 0 s) over the v2
stems: music ducks ~9 dB under the voice, SFX ~4 dB. Output: audio/out/v2_mix_vo.wav"""
import os, wave, math
import numpy as np
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000


def read(p):
    os.system(f'ffmpeg -y -loglevel error -i "{p}" -ar {SR} -ac 2 /tmp/_vo_tmp.wav')
    w = wave.open('/tmp/_vo_tmp.wav')
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2) / 32768.0


S = read(os.path.join(HERE, 'out', 'v2_sfx.wav'))
M = read(os.path.join(HERE, 'out', 'v2_music.wav'))
V = read(os.path.join(HERE, 'vo_v2.wav'))
N = len(S)
V = np.pad(V, ((0, max(0, N - len(V))), (0, 0)))[:N]
env = np.abs(V).mean(1)
env = sosfilt(butter(1, 4, 'lowpass', fs=SR, output='sos'), env)
on = np.clip(env / (np.percentile(env[env > 1e-4], 60) + 1e-9), 0, 1) if (env > 1e-4).any() else env
on = sosfilt(butter(1, 2, 'lowpass', fs=SR, output='sos'), on)[:, None]
mix = S * 0.85 * (1 - 0.37 * on) + M * 0.42 * (1 - 0.65 * on) + V * 1.0
p = np.max(np.abs(mix)) + 1e-9
mix = np.tanh(mix / p * 1.3) / math.tanh(1.3) * 0.89
with wave.open(os.path.join(HERE, 'out', 'v2_mix_vo.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('wrote v2_mix_vo.wav')
