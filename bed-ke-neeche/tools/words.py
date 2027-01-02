"""words.py name : word times of assets/build/vo/<name>.wav -> <name>.json"""
import sys, os, json, subprocess, numpy as np
os.environ["HF_HUB_OFFLINE"] = "1"
from faster_whisper import WhisperModel
b = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "build", "vo", sys.argv[1])
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", b+".wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
m = None
for n in ("large-v3", "large-v3-turbo", "medium", "small"):
    try: m = WhisperModel(n, device="cpu", compute_type="int8", cpu_threads=4); break
    except Exception as e: pass
S, _ = m.transcribe(a, language="hi", word_timestamps=True, beam_size=5, condition_on_previous_text=False); W = [(w.word.strip(), round(w.start, 2), round(w.end, 2)) for s in S for w in s.words]; json.dump(W, open(b+".json", "w"), ensure_ascii=False); print(n); print(" ".join(f"{w}[{s}-{e}]" for w, s, e in W))
