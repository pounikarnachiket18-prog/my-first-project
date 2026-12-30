"""The recorded voiceover brought to length: pauses are shortened, then the speech is sped up at its own pitch.
usage: voice.py <recording 48k mono wav> <out.wav> <seconds of speech wanted>   -> out.wav, out.json (pieces: old from, old to, new from; tempo)"""
import sys, json, re, subprocess, tempfile, numpy as np
from scipy.io import wavfile
PAUSE = .09          # what is left of a pause
def pieces(path):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=n=-36dB:d=0.17", "-f", "null", "-"], capture_output=True, text=True).stderr; a = [float(x) for x in re.findall(r"silence_start: ([-\d.]+)", e)]; b = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", e)]; end = len(wavfile.read(path)[1]) / 48000; q = []; t = 0.
    for x, y in zip(a, b): q.append((max(t - .03, 0), min(x + .05, end))) if x > t + .05 else None; t = y
    q.append((t - .03, end)) if end - t > .08 else None; return q
def new(t, J):
    for a, b, s in reversed(J["seg"]):
        if t >= a - .001: return s + (min(t, b) - a) / J["tempo"]
    return 0.
if __name__ == "__main__":
    src, out, want = sys.argv[1], sys.argv[2], float(sys.argv[3]); SR, v = wavfile.read(src); v = v.astype(np.float32) / 32768; P = pieces(src); talk = sum(b - a for a, b in P); R = talk / (want - PAUSE * (len(P) - 1)); o = np.zeros(int((want + .5) * SR), np.float32); t = .05; J = dict(tempo=R, seg=[]); f = tempfile.mktemp(".wav")
    for a, b in P:
        wavfile.write(f, SR, v[int(a * SR):int(b * SR)]); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af", f"rubberband=tempo={R}:pitchq=quality:formant=preserved", "-c:a", "pcm_f32le", f + "o.wav"], check=True); y = wavfile.read(f + "o.wav")[1]; y = y[:int((b - a) / R * SR) + 600]; k = int(.010 * SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); i = int(t * SR); m = min(len(y), len(o) - i); o[i:i + m] += y[:m]; J["seg"].append((round(a, 3), round(b, 3), round(t, 3))); t += (b - a) / R + PAUSE
    wavfile.write(out, SR, (np.clip(o, -1, 1) * 32767).astype(np.int16)); json.dump(J, open(out[:-4] + ".json", "w")); print("pieces", len(P), "speech", round(talk, 2), "tempo", round(R, 3), "ends", round(t - PAUSE, 2))
