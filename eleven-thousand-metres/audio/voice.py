"""Narration: Kokoro-82M (Apache-2.0), run locally. voice.py TTS_DIR OUT_DIR [voice] -> one 48 kHz wav per line."""
import sys, numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
from kokoro_onnx import Kokoro
LINES = [("n1", "What if we travelled to a place... where sunlight has never reached?", .84),
 ("n2", "Our journey begins at the surface. But this is only the beginning.", .86),
 ("n3", "At first, the ocean is full of life, colour, and sunlight.", .85),
 ("n4", "As we descend, sunlight disappears. And the creatures become stranger.", .85),
 ("n5", "Here, darkness is home. Some creatures even create their own light.", .85),
 ("n6", "Thousands of metres below, an entirely different ecosystem survives.", .85),
 ("n7", "We have reached the Haydle Zone. Almost eleven kilometres beneath the surface. One of the most extreme environments on Earth.", 1.02),
 ("n8a", "We came here to discover the secrets of the deep...", .88), ("n8b", "but perhaps... some secrets were never meant to be found.", .84)]
def trim(a, sr, th=.006):
    e = np.convolve(np.abs(a), np.ones(480)/480, 'same'); i = np.where(e > th)[0]; return a[max(0, i[0]-int(.03*sr)):i[-1]+int(.18*sr)]
if __name__ == "__main__":
    import os
    D, O = sys.argv[1:3]; mix = (sys.argv[3] if len(sys.argv) > 3 else "bm_george:.7,bm_lewis:.3").split(','); os.makedirs(O, exist_ok=True)
    V = {q.split(':')[0]: np.fromfile(f"{D}/{q.split(':')[0]}.bin", np.float32).reshape(-1, 1, 256) for q in mix}; np.savez(O+"/voices.npz", **V); k = Kokoro(D+"/model.onnx", O+"/voices.npz"); v = sum(V[q.split(':')[0]]*float((q+':1').split(':')[1]) for q in mix)
    for n, t, sp in LINES:
        a, sr = k.create(t, voice=v, speed=sp, lang='en-gb', sentence_pause=.42, clause_pause=.16); a = trim(np.asarray(a, float), sr); a = resample_poly(a, 217, 100); sr = 48000;      # 8.5 % lower and slower: a deeper narrator
        a = sosfilt(butter(2, 62, 'hp', fs=sr, output='sos'), a); lo = sosfilt(butter(2, 190, 'lp', fs=sr, output='sos'), a); a = a+.30*lo; a /= np.abs(a).max()/.8; sf.write(f"{O}/{n}.wav", a, sr, subtype='PCM_24'); print(n, round(len(a)/sr, 2), flush=True)
