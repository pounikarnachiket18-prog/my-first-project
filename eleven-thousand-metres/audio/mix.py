"""Final mix. mix.py VO_DIR STEM_DIR OUT.wav : narration on top, music and effects ducked under it, -14 LUFS, true peak under -1 dB."""
import sys, subprocess, re, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; N = 90*SR
AT = dict(n1=1.7, n2=9.9, n3=18.9, n4=29.05, n5=43.3, n6=56.5, n7=66.0, n8a=75.35, n8b=82.0)
def env(x, a=.02, r=.35):
    e = np.abs(x).max(1) if x.ndim == 2 else np.abs(x); h = 240; e = e[:len(e)//h*h].reshape(-1, h).max(1); o = np.zeros_like(e); y = 0; ka, kr = np.exp(-h/SR/a), np.exp(-h/SR/r)
    for i, v in enumerate(e): k = ka if v > y else kr; y = k*y+(1-k)*v; o[i] = y
    return np.interp(np.arange(N), np.arange(len(o))*h, o)
def lufs(p): t = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", t)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", t)[-1])
if __name__ == "__main__":
    V, S, O = sys.argv[1:4]; vo = np.zeros((N, 2)); r = np.random.default_rng(1); q = np.arange(int(.9*SR))/SR; h = r.normal(size=(len(q), 2))*np.exp(-q*8)[:, None]; h = sosfilt(butter(2, [250, 4200], 'bp', fs=SR, output='sos'), h, axis=0); h /= np.sqrt((h**2).sum(0))
    for k, t in AT.items():
        x, sr = sf.read(f"{V}/{k}.wav"); assert sr == SR; c = sosfilt(butter(1, [2200, 5200], 'bp', fs=SR, output='sos'), x)*.35; x = x+c; e = np.sqrt(np.convolve(x**2, np.ones(1200)/1200, 'same'))+1e-4; g = np.minimum(1, (.11/e))**.45; x = x*g; x *= .115/np.sqrt((x[np.abs(x) > .02]**2).mean()); i = int(t*SR); w = np.stack([x, x], 1); wet = np.stack([fftconvolve(x, h[:, j]) for j in (0, 1)], 1); vo[i:i+len(x)] += w; m = min(len(wet), N-i); vo[i:i+m] += .055*wet[:m]; print(k, t, '->', round(t+len(x)/SR, 2))
    mu, _ = sf.read(S+"/music.wav"); fx, _ = sf.read(S+"/sfx.wav"); ve = np.clip(env(vo, .03, .45)/.16, 0, 1)[:, None]; up = lambda x, c, p: x*(c/np.maximum(env(x, .3, 1.6), .02))[:, None].clip(.4, 5)**p; mu = np.tanh(up(mu, .42, .55)*.62)/.62; fx = np.tanh(up(fx, .30, .40)*.8)/.8      # lift the quiet passages
    B = mu*.52*(1-.42*ve)+fx*.62*(1-.40*ve); M = B+vo*1.55; T = np.arange(N)/SR; M *= np.clip(T/.4, 0, 1)[:, None]*np.clip((90-T)/.5, 0, 1)[:, None]
    def lim(x, c): e = np.maximum.reduceat(np.abs(x).max(1), np.arange(0, N, 48)); g = np.minimum(1, c/np.maximum(e, 1e-6)); from scipy.ndimage import minimum_filter1d, gaussian_filter1d; g = gaussian_filter1d(minimum_filter1d(g, 13), 3); return x*np.interp(np.arange(N), np.arange(len(g))*48+24, g)[:, None]
    for _ in range(3): sf.write(O, lim(M, .84).astype(np.float32), SR, subtype='PCM_24'); L, P = lufs(O); M *= 10**((-14-L)/20)
    M = lim(M, .84); sf.write(O, M.astype(np.float32), SR, subtype='PCM_24'); print('LUFS, peak', lufs(O)); rms = lambda x, a, b: round(20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9), 1)
    for k, t in AT.items(): x, _ = sf.read(f"{V}/{k}.wav"); b = t+len(x)/SR; print(k, 'voice', rms(vo*1.55, t, b), 'bed', rms(B, t, b))
    print('silence 86.95-87.8:', rms(M, 86.95, 87.8), ' last boom:', rms(M, 87.85, 88.6), ' fight:', rms(M, 35.2, 42), ' reveal:', rms(M, 84, 86.5))
