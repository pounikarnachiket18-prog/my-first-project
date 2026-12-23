"""Fit the user's recording to the film length: shorten pauses, keep the dramatic ones, then a small tempo change with the pitch kept.
python3 audio/fit_vo.py  -> audio/vo/vo_fit.wav, audio/vo/map.json ([source s, film s] pairs)"""
import json, re, subprocess, numpy as np
from scipy.io import wavfile
SR = 48000; SRC = 'audio/vo/user_vo.mp3'; START = .12; END = 78.55                      # voice runs START..END, then 1.4 s of black
BEAT = {5.3: .30, 12.6: .30, 18.8: .28, 32.9: .28, 43.0: .30, 47.2: .42, 55.3: .30, 56.1: .30, 65.8: .30, 78.3: .26, 89.4: .32, 92.9: .50, 95.9: .30, 98.5: .34}   # pauses worth keeping (source time: seconds)
log = subprocess.run(['ffmpeg', '-hide_banner', '-i', SRC, '-af', 'silencedetect=n=-38dB:d=0.2', '-f', 'null', '-'], capture_output=True, text=True).stderr
s = [float(x) for x in re.findall(r'silence_start: ([-\d.]+)', log)]; e = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout, 'f4').astype('f8'); T = len(x) / SR
out = []; M = []; pos = 0; cur = 0.; f = int(.012 * SR); w = np.linspace(0, 1, f)
def put(a, b):
    global pos
    y = x[int(a * SR):int(b * SR)].copy(); y[:f] *= w; y[-f:] *= w[::-1]; M.extend([(a, pos / SR), (b, (pos + len(y)) / SR)]); out.append(y); pos += len(y)
for a, b in zip(s, e + [T]):
    if a < .05 or b >= T - .05: continue
    near = [v for k, v in BEAT.items() if abs(k - (a + b) / 2) < .55]; keep = min(b - a, max(near) if near else .15); put(cur, a + keep * .6); cur = b - keep * .4
put(cur, s[-1] + .1 if s[-1] > T - 1 else T)
y = np.concatenate(out); k = len(y) / SR / (END - START); wavfile.write('audio/vo/tmp.wav', SR, y.astype('f4')); print(f'speech with short pauses {len(y)/SR:.1f} s, tempo x{k:.3f}')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'audio/vo/tmp.wav', '-af', f'rubberband=tempo={k}:pitchq=quality:formant=preserved:transients=smooth', '-ar', str(SR), '-ac', '1', 'audio/vo/tmp2.wav'], check=True)
r, z = wavfile.read('audio/vo/tmp2.wav'); z = z.astype('f8') / (32768 if z.dtype == np.int16 else 1); z = np.concatenate([np.zeros(int(START * SR)), z]); wavfile.write('audio/vo/vo_fit.wav', SR, (np.clip(z, -1, 1) * 32767).astype('i2'))
json.dump([(round(a, 3), round(b / k + START, 3)) for a, b in M], open('audio/vo/map.json', 'w')); print('film length of the voice', round(len(z) / SR, 2))
