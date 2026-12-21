"""Word-level transcript of the locked narration (timing reference only; audio is never altered)."""
import json, sys, wave
import numpy as np
from faster_whisper import WhisperModel
# input: 16 kHz mono wav (read directly; PyAV's decode path is broken in this install)
pcm = np.frombuffer(wave.open(sys.argv[1]).readframes(-1), np.int16).astype(np.float32) / 32768
m = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=3)
seg, _ = m.transcribe(pcm, word_timestamps=True)
out = []
for s in seg:
    print(f"{s.start:6.2f}-{s.end:6.2f} {s.text}")
    out += [dict(w=w.word.strip(), s=round(w.start, 2), e=round(w.end, 2)) for w in s.words]
json.dump(out, open(sys.argv[2], "w"), indent=0)
