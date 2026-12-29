"""The quicker opening: 'Socho zara' is out, the pauses are shorter, the first lines are 1.15 times faster. Everything from 'Meghalaya' on only moves earlier.
usage: fast_open.py <voice.wav> <out.wav>"""
R = 1.15; CUTIN = 7.4; D = 79 / 30; SEG = [(1.30, 4.17, 0.)]                       # old from, old to, new start
for (a, b), gap in (((4.53, 5.15), .10), ((5.33, 6.18), .07), ((6.55, 7.06), .16)): p = SEG[-1]; SEG.append((a, b, p[2] + (p[1] - p[0]) / R + gap))
def new(t):
    """a moment of the first recording -> the same moment now"""
    if t >= CUTIN: return t - D
    for a, b, s in reversed(SEG):
        if t >= a: return s + (min(t, b) - a) / R
    return 0.
if __name__ == "__main__":
    import sys, subprocess, tempfile, numpy as np
    from scipy.io import wavfile
    SR, v = wavfile.read(sys.argv[1]); v = v.astype(np.float32) / 32768; o = np.zeros(len(v) - int(D * SR), np.float32); f = tempfile.mktemp(".wav")
    for a, b, s in SEG: wavfile.write(f, SR, v[int(a * SR):int(b * SR)]); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af", f"rubberband=tempo={R}:pitchq=quality:formant=preserved", "-c:a", "pcm_f32le", f + "o.wav"], check=True); y = wavfile.read(f + "o.wav")[1]; k = int(.012 * SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); i = int(s * SR); o[i:i + len(y)] += y; print(round(s, 2), round(s + len(y) / SR, 2))
    i = int((CUTIN - .02) * SR); j = i - int(D * SR); o[j:] += v[i:i + len(o) - j]; print("Meghalaya at", round(CUTIN - D, 2)); wavfile.write(sys.argv[2], SR, (o * 32767).astype(np.int16))
