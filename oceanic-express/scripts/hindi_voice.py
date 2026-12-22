"""Hindi narration from docs/HINDI_VOICEOVER_SCRIPT.md with Kokoro-82M (Apache-2.0), each line placed in its slot of the 71.2 s film.
usage: hindi_voice.py MODEL_DIR VOICE OUT.wav"""
import re, sys, json, os, numpy as np, onnxruntime as ort, soundfile as sf, espeakng_loader
from phonemizer.backend.espeak.wrapper import EspeakWrapper
from phonemizer import phonemize
EspeakWrapper.set_library(espeakng_loader.get_library_path()); EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
D, V, OUT = sys.argv[1:4]; SR = 24000; doc = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../docs/HINDI_VOICEOVER_SCRIPT.md")
rows = [(c[2], c[3].strip()) for c in (l.split("|") for l in open(doc) if re.match(r"\| \d", l))]
vocab = json.load(open(f"{D}/tokenizer.json"))["model"]["vocab"]; style = np.fromfile(f"{D}/{V}.bin", np.float32).reshape(-1, 1, 256)
o = ort.SessionOptions(); o.intra_op_num_threads = 2; S = ort.InferenceSession(f"{D}/model.onnx", o); names = [i.name for i in S.get_inputs()]
SAY = {"सी बास": "सी बैस"}
def ph(t):
    for a, b in SAY.items(): t = t.replace(a, b)
    p = phonemize(t.replace("।", "."), language="hi", backend="espeak", with_stress=True, preserve_punctuation=True, strip=True)
    p = re.sub(r"\((\w+)\)", "", p)
    for a, b in (("t͡ʃ", "ʧ"), ("d͡ʒ", "ʤ"), ("tʃ", "ʧ"), ("dʒ", "ʤ"), ("eɪ", "A"), ("aɪ", "I"), ("aʊ", "W"), ("oʊ", "O"), ("\u0361", ""), ("-", "")): p = p.replace(a, b)
    lost = {c for c in p if c not in vocab}; 
    if lost: print("  dropped symbols:", lost)
    return [vocab[c] for c in p if c in vocab]
def say(ids, sp):
    a = S.run(None, dict(zip(names, (np.array([[0, *ids, 0]], np.int64), style[min(len(ids), len(style)-1)], np.array([sp], np.float32)))))[0].reshape(-1)
    k = np.where(np.abs(a) > .008)[0]; return a[max(k[0]-480, 0):k[-1]+1200]
track = np.zeros(int(71.2*SR), np.float32); starts = [float(re.split("–", r)[0]) for r, _ in rows]+[71.1]
for n, (r, t) in enumerate(rows):
    room = starts[n+1]-starts[n]-.12; ids = ph(t); sp = 1.0; a = say(ids, sp)
    for _ in range(4):
        if len(a)/SR <= room: break
        sp *= len(a)/SR/room*1.015; a = say(ids, sp)
    i = int(starts[n]*SR)+int(.05*SR); a = a[:len(track)-i]; track[i:i+len(a)] += a; print(n+1, f"room {room:.2f}s spoken {len(a)/SR:.2f}s speed {sp:.2f}", "OVER" if len(a)/SR > room+.02 else "")
track *= .89/np.abs(track).max(); sf.write(OUT, track, SR); print("wrote", OUT, len(track)/SR)
