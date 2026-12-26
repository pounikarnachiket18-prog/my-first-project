"""Temporary guide voice (Kokoro-82M, Apache-2.0) and word timings, until the user's own recording arrives.
usage: temp_voice.py MODEL_DIR VOICE OUT.wav  -> OUT.wav, docs/timing.json, remotion/src/captions.json"""
import re, sys, json, os, numpy as np, onnxruntime as ort, soundfile as sf, espeakng_loader
from phonemizer.backend.espeak.wrapper import EspeakWrapper
from phonemizer import phonemize
EspeakWrapper.set_library(espeakng_loader.get_library_path()); EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
D, V, OUT = sys.argv[1:4]; SR = 24000; H = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); L = json.load(open(H+"/docs/voice_lines.json"))
vocab = json.load(open(f"{D}/tokenizer.json"))["model"]["vocab"]; style = np.fromfile(f"{D}/{V}.bin", np.float32).reshape(-1, 1, 256); S = ort.InferenceSession(f"{D}/model.onnx"); names = [i.name for i in S.get_inputs()]
def ids(t):
    p = re.sub(r"\((\w+)\)", "", phonemize(t.replace("।", "."), language="hi", backend="espeak", with_stress=True, preserve_punctuation=True, strip=True))
    for a, b in (("t͡ʃ", "ʧ"), ("d͡ʒ", "ʤ"), ("tʃ", "ʧ"), ("dʒ", "ʤ"), ("eɪ", "A"), ("aɪ", "I"), ("aʊ", "W"), ("oʊ", "O"), ("\u0361", ""), ("-", "")): p = p.replace(a, b)
    return [vocab[c] for c in p if c in vocab]
def say(t):
    i = ids(t); a = S.run(None, dict(zip(names, (np.array([[0, *i, 0]], np.int64), style[min(len(i), len(style)-1)], np.array([1.0], np.float32)))))[0].reshape(-1); k = np.where(np.abs(a) > .008)[0]; return a[max(k[0]-300, 0):k[-1]+900]
out = [np.zeros(int(.1*SR), np.float32)]; T = .1; caps = []; tim = []
for n, l in enumerate(L):
    s0 = T; sent = re.findall(r"[^।!]+[।!]\|?", l)
    for q in sent:
        a = say(q.replace("|", " ")); d = len(a)/SR; cards = [c.split() for c in q.strip("|").split("|")]; w8 = lambda w: len(w)+(2.5 if w[-1] in ",।!" else 1); tot = sum(w8(w) for c in cards for w in c); t = T
        for c in cards:
            W = []
            for w in c: e = t+d*w8(w)/tot; W.append(dict(w=w, s=round(t, 3), e=round(e, 3))); t = e
            caps.append(dict(start=W[0]['s'], end=W[-1]['e'], words=W))
        out += [a, np.zeros(int(.30*SR), np.float32)]; T += d+.30
    out.append(np.zeros(int(.15*SR), np.float32)); T += .15; tim.append(dict(line=n+1, start=round(s0, 2), end=round(T, 2))); print(tim[-1])
a = np.concatenate(out+[np.zeros(int(1.6*SR), np.float32)]); sf.write(OUT, a*.89/np.abs(a).max(), SR)
os.makedirs(H+"/remotion/src", exist_ok=True); json.dump(tim, open(H+"/docs/timing.json", "w"), indent=0); json.dump(caps, open(H+"/remotion/src/captions.json", "w"), ensure_ascii=False, indent=0)
