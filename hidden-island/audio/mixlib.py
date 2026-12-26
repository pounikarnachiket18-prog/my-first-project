"""Mixing desk shared by every scene. A cue sheet does: from mixlib import *; cue(...); finish(loud=(...)). usage: <sheet>.py <folder with recordings> <silent video> <out video>
Recordings are licensed (Epidemic Sound) and are not stored in the repository; ids are in audio/SOUNDS.md. Every cue is placed on picture time in seconds."""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt
SR = 48000; src, vid, out = sys.argv[1:4]; END = float(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=duration', '-of', 'csv=p=0', vid], capture_output=True, text=True).stdout); N = int(END*SR); T = np.arange(N)/SR
_c = {}
FROM = None      # set by film.py: (first second, end, offset) of the part of a sheet that is wanted; None: the sheet is the whole film
def load(k):
    k = f'{src}/{k}'
    if k not in _c: _c[k] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{k}.mp3', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
    return _c[k]
def filt(a, lo=None, hi=None):
    if lo: a = sosfilt(butter(2, lo, 'highpass', fs=SR, output='sos'), a, 0)
    if hi: a = sosfilt(butter(2, hi, 'lowpass', fs=SR, output='sos'), a, 0)
    return a
ST = {}
def cue(k, at, rec, dur, db, fi=.1, fo=.2, pan=0, lo=None, hi=None, env=None, peak=False):
    """Place dur seconds of recording k from rec at picture time at; db is the level of the clip itself (rms, or loudest tenth when peak)."""
    off = 0
    if FROM:
        w_ = [o for a_, b_, o in FROM if a_-.15 <= at < b_]
        if not w_: return
        off = w_[-1]; at = max(0, at+off)
    a = load(k)[int(rec*SR):int((rec+dur)*SR)].astype(float).copy(); a = filt(a, lo, hi); n = len(a); r = np.sqrt((a**2).mean(1)); w = SR//10; b = np.sqrt((r[:n//w*w].reshape(-1, w)**2).mean(1)); a *= 10**(db/20)/((b.max() if peak else np.sqrt((r**2).mean()))+1e-9)
    e = np.minimum(1, np.minimum(np.arange(n)/(fi*SR+1), np.arange(n)[::-1]/(fo*SR+1))); a *= np.sin(e*np.pi/2)[:, None]; a *= np.array([min(1, 1-pan), min(1, 1+pan)]); i = int(at*SR); j = min(N, i+n); s = ST.setdefault(k, np.zeros((N, 2))); s[i:j] += a[:j-i]*(1 if env is None else np.interp(T[i:j]-off, *env)[:, None])
def finish(loud, beds, target=-15):
    # beds step back only while the thunder and the breaking wave are actually loud: follow the level of those two
    hit = np.sqrt(np.convolve((sum(ST[k] for k in loud)**2).mean(1)[::48], np.ones(120)/120, 'same')); hit = np.interp(T, np.arange(len(hit))/1000, hit/(hit.max()+1e-9)); duck = (.80*(1-.5*np.clip(hit*1.6, 0, 1)))[:, None]
    mix = sum(v*(duck if k in beds else 1) for k, v in ST.items()); mix = filt(mix, 28); fade = np.minimum(1, np.minimum(T/.15, (END-T)/.5))[:, None]; mix *= fade
    for k, v in ST.items(): r = lambda a, b: 20*np.log10(np.sqrt((v[int(a*SR):int(b*SR)]**2).mean())+1e-6); print(f'{k:8s}', *[f'{r(a, a+1):4.0f}' for a in range(int(END))])
    for _ in range(3):      # one fixed gain to -15 LUFS-ish (K-weighting approximated by a 100 Hz high-pass), then only the tips are rounded, so loud moments stay loud
        k = filt(mix, 100); mix *= 10**((target-(20*np.log10(np.sqrt((k**2).mean()*2))-.7+2))/20); a = abs(mix); mix = np.where(a > .6, np.sign(mix)*(.6+.24*np.tanh((a-.6)/.24)), mix)
    w = out+'.wav'; import wave
    with wave.open(w, 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mix, -1, 1)*32000).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', vid, '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], check=True); subprocess.run(['rm', w])
