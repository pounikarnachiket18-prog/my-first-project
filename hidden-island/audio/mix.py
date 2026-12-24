"""Sound mix for storm shots. usage: mix.py <folder with recordings> <silent video> <out video>
Recordings are licensed (Epidemic Sound) and are not stored in the repository; ids are in audio/SOUNDS.md. Every cue is placed on picture time in seconds."""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt
SR = 48000; src, vid, out = sys.argv[1:4]; END = float(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=duration', '-of', 'csv=p=0', vid], capture_output=True, text=True).stdout); N = int(END*SR); T = np.arange(N)/SR
_c = {}
def load(k):
    if k not in _c: _c[k] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{src}/{k}.mp3', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
    return _c[k]
def filt(a, lo=None, hi=None):
    if lo: a = sosfilt(butter(2, lo, 'highpass', fs=SR, output='sos'), a, 0)
    if hi: a = sosfilt(butter(2, hi, 'lowpass', fs=SR, output='sos'), a, 0)
    return a
ST = {}
def cue(k, at, rec, dur, db, fi=.1, fo=.2, pan=0, lo=None, hi=None, env=None, peak=False):
    """Place dur seconds of recording k from rec at picture time at; db is the level of the clip itself (rms, or loudest tenth when peak)."""
    a = load(k)[int(rec*SR):int((rec+dur)*SR)].astype(float).copy(); a = filt(a, lo, hi); n = len(a); r = np.sqrt((a**2).mean(1)); w = SR//10; b = np.sqrt((r[:n//w*w].reshape(-1, w)**2).mean(1)); a *= 10**(db/20)/((b.max() if peak else np.sqrt((r**2).mean()))+1e-9)
    e = np.minimum(1, np.minimum(np.arange(n)/(fi*SR+1), np.arange(n)[::-1]/(fo*SR+1))); a *= np.sin(e*np.pi/2)[:, None]; a *= np.array([min(1, 1-pan), min(1, 1+pan)]); i = int(at*SR); j = min(N, i+n); s = ST.setdefault(k, np.zeros((N, 2))); s[i:j] += a[:j-i]*(1 if env is None else np.interp(T[i:j], *env)[:, None])
CUT = 5.5      # tornado shot | captain shot
# --- roll of the ship at .75 s steps, from the simulation that moves the picture; water and timber answer to it
R1 = [22, 15, 3, -12, -19, -15, -2, 9]; R2 = [-14, -10, 3, 17, 23, 16, 1, -7]; t_ = np.arange(8)*.75; rt = np.concatenate([np.minimum(t_, CUT-.01), CUT+np.minimum(t_, 5)]); rate = np.concatenate([np.abs(np.gradient(R1)), np.abs(np.gradient(R2))]); wash = (rt, .62+.38*rate/rate.max())
# 1 the ship seen from the water: wide, heavy, the funnel to the left
cue('sea', 0, 38.5, 5.9, -21, .25, .4); cue('hull', 0, 134, 5.9, -20, .2, .4, .25, env=wash); cue('tornado', 0, 112, 5.9, -21, .3, .4, -.35, env=([0, 5.5, 6], [.6, 1.15, 1.])); cue('rain', 0, 145, 5.9, -30, .2, .4, hi=9000); cue('wind', 0, 29, 5.9, -28, .3, .4); cue('panic', .2, 1.0, 5.4, -35, .4, .3, .3, 250, 3200)
cue('thunder', 2.15, 1.05, 8, -5, .02, 2.5, -.1, peak=True); cue('creak', 2.7, 66, 1.9, -22, .1, .5, .25, 90, peak=True)
# 2 on deck with the captain: close, wet, loud with people
cue('hull', CUT-.05, 175.2, 5.1, -23, .1, .5, env=wash); cue('sea', CUT-.05, 5, 5.1, -25, .1, .5); cue('tornado', CUT-.05, 121, 5.1, -23, .1, .5); cue('rain', CUT-.05, 22, 5.1, -25, .05, .5, lo=250); cue('wind', CUT-.05, 36, 5.1, -24, .1, .5)
cue('panic', CUT, 1.2, 5.0, -23, .05, .5, lo=180); cue('crash', CUT+.95, 71.3, 3.6, -5, .25, 1.4, .3, peak=True); cue('slosh', CUT+2.0, 0, 3., -18, .3, .8, .1, peak=True)      # water breaks over the rail, then runs across the planks
cue('wheel', CUT+.5, .3, 1.5, -21, .05, .3, 0, 150, peak=True); cue('wheel', CUT+3.0, 2.3, 1.6, -21, .05, .3, 0, 150, peak=True); cue('creak', CUT+2.6, 81.4, 1.9, -20, .1, .5, -.2, 90, peak=True); cue('creak', CUT+.1, 54.4, 1.6, -23, .1, .4, .2, 90, peak=True)
# beds step back only while the thunder and the breaking wave are actually loud: follow the level of those two
hit = np.sqrt(np.convolve(((ST['thunder']+ST['crash'])**2).mean(1)[::48], np.ones(120)/120, 'same')); hit = np.interp(T, np.arange(len(hit))/1000, hit/hit.max()); duck = (.80*(1-.5*np.clip(hit*1.6, 0, 1)))[:, None]
mix = sum(v*(duck if k in ('sea', 'hull', 'tornado', 'rain', 'wind') else 1) for k, v in ST.items()); mix = filt(mix, 28); fade = np.minimum(1, np.minimum(T/.15, (END-T)/.5))[:, None]; mix *= fade
for k, v in ST.items(): r = lambda a, b: 20*np.log10(np.sqrt((v[int(a*SR):int(b*SR)]**2).mean())+1e-6); print(f'{k:8s}', *[f'{r(a, a+1):6.0f}' for a in range(int(END))])
for _ in range(3):      # one fixed gain to -15 LUFS-ish (K-weighting approximated by a 100 Hz high-pass), then only the tips are rounded, so loud moments stay loud
    k = filt(mix, 100); mix *= 10**((-15-(20*np.log10(np.sqrt((k**2).mean()*2))-.7+2))/20); a = abs(mix); mix = np.where(a > .6, np.sign(mix)*(.6+.24*np.tanh((a-.6)/.24)), mix)
w = out+'.wav'; import wave
with wave.open(w, 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mix, -1, 1)*32000).astype('<i2').tobytes())
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', vid, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], check=True); subprocess.run(['rm', w])
