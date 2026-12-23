"""Temporary synthetic voice track for timing only (Kokoro, Apache-2.0). scratch_vo.py MODEL_DIR OUT_DIR -> Lxx.wav + dur.json"""
import sys, os, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
md, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); k = Kokoro(md+"/kokoro-v1.0.onnx", md+"/voices-v1.0.bin"); R = os.path.dirname(os.path.abspath(__file__)); F = json.load(open(R+"/../film_script.json")); V = dict(N=("hf_beta", 1.26), J=("hm_omega", 1.13), W=("hf_alpha", 1.08), H=("hm_psi", 1.17)); D = {}
for i, w, t in F["lines"]:
    a, sr = k.create(t, voice=V[w][0], speed=V[w][1], lang="hi"); e = np.nonzero(np.abs(a) > .012)[0]; a = a[max(0, e[0]-300):e[-1]+900]; sf.write(f"{out}/{i}.wav", a, sr); D[i] = round(len(a)/sr, 2)
json.dump(D, open(out+"/dur.json", "w")); print(D, sum(D.values()))
