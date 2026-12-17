"""Mix the fitted Hindi VO over the synthesised SFX bed -> audio/hindi/mix_hindi.wav."""
import numpy as np, scipy.io.wavfile as W
SR = 48000
_, sfx = W.read("audio/sfx.wav"); sfx = sfx.astype(float) / 32768
_, vo = W.read("audio/hindi/vo_fit.wav"); vo = vo.astype(float) / 32768
_, ref = W.read("reference/ref48.wav"); ref = ref.astype(float) / 32768
N = len(sfx); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
def rms(x):
    x = x if x.ndim == 1 else x.mean(1)
    seg = x[: len(x) // 4800 * 4800].reshape(-1, 4800)
    r = np.sqrt((seg ** 2).mean(1)); return np.sqrt((r[r > np.percentile(r, 40)] ** 2).mean())
g = rms(ref) / rms(vo)          # match the loudness of the original narration track
print("vo gain", round(g, 2))
v = np.stack([vo, vo], 1) * g
# duck the bed slightly under speech
env = np.convolve(np.abs(vo) > 0.01, np.ones(4800) / 4800, "same")
duck = 1 - 0.35 * np.clip(env * 3, 0, 1)
mix = v + np.tanh(sfx * 1.1) * 0.75 * duck[:, None]
mix /= max(1.0, np.abs(mix).max() / 0.97)
W.write("audio/hindi/mix_hindi.wav", SR, (mix * 32767).astype(np.int16))
print("written", len(mix) / SR)
