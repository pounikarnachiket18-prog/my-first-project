"""Shortens the instrumental. song_edit.py full.wav OUT cut_from cut_to : keeps the song up to cut_from, joins it to cut_to on the beat with a short equal-power crossfade"""
import sys, numpy as np, scipy.io.wavfile as w
from scipy.signal import correlate
sr, x = w.read(sys.argv[1]); x = x/32768.; a, b = float(sys.argv[3]), float(sys.argv[4]); F = int(.07*sr); m = x.mean(1)
A = int(a*sr); s = int(.09*sr); q = m[A-F:A+F]; r = [(np.dot(q, m[B-F:B+F])/np.sqrt(np.dot(m[B-F:B+F], m[B-F:B+F])*np.dot(q, q)), B) for B in range(int(b*sr)-int(.012*sr), int(b*sr)+int(.012*sr), 4)]; c, B = max(r)      # line the two waves up inside 12 ms so the join cannot smear
k = np.linspace(0, np.pi/2, F)[:, None]; k1, k2 = (np.cos(k), np.sin(k)) if c < .5 else (np.cos(k)**2, np.sin(k)**2)
y = np.concatenate([x[:A-F//2], x[A-F//2:A-F//2+F]*k1+x[B-F//2:B-F//2+F]*k2, x[B-F//2+F:]]); n = int(.9*sr); y[-n:] *= np.linspace(1, 0, n)[:, None]**.8
w.write(sys.argv[2], sr, (np.clip(y, -1, 1)*32767).astype(np.int16)); print("join at", a, "->", round(B/sr, 4), "removed", round(B/sr-a, 4), "s, length", round(len(y)/sr, 3), "wave match", round(c, 2))
