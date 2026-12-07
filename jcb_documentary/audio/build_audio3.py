"""v3 audio: the v2 SFX stem re-cut to the v3 EDL (short crossfades at every cut), plus a continuous music
bed taken from the v2 (licence-free, self-generated) music stem, with its finale section placed under the
v3 outro.  Optional narration: audio/vo_v3.wav (placed from 0 s on the v3 timeline) ducks music and SFX.
Outputs audio/out/v3_mix.wav (and v3_sfx.wav / v3_music.wav stems)."""
import os, wave, math
import numpy as np
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
SR = 48000
EDL = [(0.4, 3.0), (4.5, 8.9), (24.2, 26.4), (20.6, 23.6), (27.0, 49.5), (49.8, 57.4), (57.5, 68.8),
       (70.0, 79.0), (79.0, 85.5), (85.5, 89.6), (90.5, 96.5), (101.0, 117.0), (121.0, 124.0),
       (125.5, 132.0), (137.0, 142.0), (145.5, 150.0), (153.5, 159.5), (168.5, 176.5)]
XF = int(0.04 * SR)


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


def seg(a, t0, t1):
    s0, s1 = int(t0 * SR), int(t1 * SR)
    x = a[s0:s1]
    return np.pad(x, ((0, max(0, s1 - s0 - len(x))), (0, 0)))


def splice(parts):
    """Butt-joins parts (total length preserved) with a short equal-power crossfade at each join."""
    out = np.concatenate(parts)
    pos = 0
    ramp = np.sin(np.linspace(0, math.pi / 2, XF))[:, None]
    for p in parts[:-1]:
        pos += len(p)
        a, b = max(0, pos - XF // 2), min(len(out), pos + XF // 2)
        n = b - a
        out[a:b] *= np.concatenate([ramp[::-1][:n // 2], ramp[:n - n // 2]])
    return out


S2 = read(os.path.join(OUT, 'v2_sfx.wav'))
M2 = read(os.path.join(OUT, 'v2_music.wav'))
sfx = splice([seg(S2, a, b) for a, b in EDL])
N = len(sfx)
dur = N / SR

# music: continuous v2 bed from 0, crossfading (2 s) into the v2 finale at the v3 outro
outro = sum(b - a for a, b in EDL[:-1])
fin0 = EDL[-1][0] - 2.0
bed = seg(M2, 0, outro + 2.0)
fin = seg(M2, fin0, fin0 + (dur - outro) + 2.0)
k0 = int((outro - 2.0) * SR)
xf = np.linspace(0, 1, int(4.0 * SR))[:, None]
L = len(xf)
music = np.zeros((N, 2))
music[:k0 + L] = bed[:k0 + L]
music[k0:k0 + L] *= 1 - xf
fin = fin[:N - k0]
fin[:L] *= xf[:len(fin)]
music[k0:k0 + len(fin)] += fin
fo = int(2.5 * SR)
music[-fo:] *= np.linspace(1, 0, fo)[:, None]
sfx[-fo:] *= np.linspace(1, 0, fo)[:, None]

write(os.path.join(OUT, 'v3_sfx.wav'), sfx)
write(os.path.join(OUT, 'v3_music.wav'), music)

vo_p = os.path.join(HERE, 'vo_v3.wav')
if os.path.exists(vo_p):
    V = read(vo_p)
    V = np.pad(V, ((0, max(0, N - len(V))), (0, 0)))[:N]
    env = sosfilt(butter(1, 4, 'lowpass', fs=SR, output='sos'), np.abs(V).mean(1))
    on = np.clip(env / (np.percentile(env[env > 1e-4], 60) + 1e-9), 0, 1) if (env > 1e-4).any() else env
    on = sosfilt(butter(1, 2, 'lowpass', fs=SR, output='sos'), on)[:, None]
    mix = sfx * 0.85 * (1 - 0.37 * on) + music * 0.42 * (1 - 0.65 * on) + V
    print('narration mixed from vo_v3.wav')
else:
    mix = sfx * 0.85 + music * 0.5
pk = np.max(np.abs(mix)) + 1e-9
mix = np.tanh(mix / pk * 1.3) / math.tanh(1.3) * 0.89
write(os.path.join(OUT, 'v3_mix.wav'), mix)
print(f'wrote v3_mix.wav  {dur:.2f}s')
