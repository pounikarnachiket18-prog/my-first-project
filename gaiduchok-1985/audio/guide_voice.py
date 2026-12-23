"""TEMPORARY timing guide only (offline Piper voice), never for release. python3 audio/guide_voice.py voice.onnx
Places each paragraph of narration A at its planned time and prints measured lengths."""
import re, sys, wave, io, numpy as np
from piper import PiperVoice, SynthesisConfig
from scipy.signal import resample_poly
from scipy.io import wavfile
SR = 48000; t = open('docs/05_narration_script.md').read(); body = re.search(r'```\n(.*?)```', t, re.S).group(1).strip().split('\n\n'); at = [.8, 10.5, 23.5, 40.5, 62.5, 80.5, 94.5, 107.8]; end = [10.3, 23.3, 40.3, 62.3, 80.3, 94.3, 107.3, 110]; v = PiperVoice.load(sys.argv[1]); out = np.zeros(110 * SR)
def say(s, k): b = io.BytesIO(); w = wave.open(b, 'wb'); v.synthesize_wav(s, w, syn_config=SynthesisConfig(length_scale=k)); w.close(); b.seek(0); w = wave.open(b); x = np.frombuffer(w.readframes(w.getnframes()), 'i2') / 32768; return resample_poly(x, 320, 147) if w.getframerate() == 22050 else x
for p, a, e in zip(body, at, end):
    for k in (1.0, .94, .88, .82):          # natural speed first, then only as fast as the slot needs
        seg = []
        for q in re.split(r'(<break time="[\d.]+s" />)', p):
            m = re.match(r'<break time="([\d.]+)s', q)
            if m: seg.append(np.zeros(int(float(m.group(1)) * SR)))
            elif q.strip(): seg.append(say(q.strip().replace('…', ', '), k))
        if not seg[-1].any(): seg.pop()
        x = np.concatenate(seg)
        if len(x) / SR < e - a: break
    i = int(a * SR); n = min(len(x), len(out) - i); out[i:i + n] += x[:n]; print(f'{a:6.1f}  {len(x)/SR:5.1f} s  slot {e-a:4.1f} speed {1/k:.2f}')
wavfile.write('audio/guide.wav', SR, (np.clip(out, -1, 1) * 32767).astype('i2'))
