"""Fit the user's ElevenLabs Hindi VO (60.7 s) to the 53.73 s cut, sentence by sentence.

Each sentence is cut out at its pauses, sped up only as much as its beat needs
(1.00-1.22x, pitch kept), and placed at the start of its visual beat.
Writes audio/hindi/vo_fit.wav and audio/hindi/timing.json (video-time spans)."""
import json, subprocess, os
import numpy as np, scipy.io.wavfile as W
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "vo_hindi.mp3")
SR = 48000; DUR = 53.73; END = 53.55
# speech spans in the source (silencedetect -32 dB, 0.2 s)
SPANS = [(0.00, 6.48), (6.93, 12.22), (12.64, 17.63), (18.12, 19.49), (19.83, 24.32),
         (24.87, 30.22), (30.59, 37.04), (37.38, 41.64), (41.99, 45.07), (45.29, 48.82),
         (49.20, 52.80), (53.31, 57.31), (57.59, 60.40)]
# start of each matching visual beat (from the reference narration timing)
BEATS = [0.0, 5.0, 9.75, 14.75, 16.5, 21.25, 26.5, 31.75, 35.75, 38.75, 42.25, 45.75, 50.0]
PAD = 0.04          # keep a little of the breath around each sentence
GAP = 0.10
EARLY = 0.35        # a sentence may start this much before its beat

def load(a, b, tempo):
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a}", "-to", f"{b}", "-i", SRC,
                          "-af", f"atempo={tempo:.4f}", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(out, np.float32).astype(float)

plan, cur = [], 0.0
for i, (a, b) in enumerate(SPANS):
    a, b = max(0.0, a - PAD), b + PAD
    d = b - a
    start = 0.05 if i == 0 else max(BEATS[i] - EARLY, cur + GAP)
    nxt = BEATS[i + 1] if i + 1 < len(BEATS) else END
    avail = max(nxt - start - GAP, 0.5)
    r = float(np.clip(d / avail, 1.0, 1.22))
    plan.append([a, b, start, r]); cur = start + d / r
# if the tail still overruns, pull it in by speeding the last sentences a touch more
over = cur - END
k = len(plan) - 1
while over > 0.01 and k > 0:
    a, b, s, r = plan[k]
    nr = min(1.25, (b - a) / max((b - a) / r - over, 0.3))
    over -= (b - a) / r - (b - a) / nr; plan[k][3] = nr
    # shift this sentence earlier if the previous one leaves room
    k -= 1
v = np.zeros(int(SR * DUR))
timing = []
for a, b, s, r in plan:
    x = load(a, b, r)
    i = int(s * SR); x = x[:len(v) - i]
    fade = int(0.01 * SR); x[:fade] *= np.linspace(0, 1, fade); x[-fade:] *= np.linspace(1, 0, fade)
    v[i:i + len(x)] += x
    timing.append(dict(src=[round(a, 3), round(b, 3)], start=round(s, 3), end=round(s + len(x) / SR, 3), tempo=round(r, 3)))
    print(f"{a:6.2f}-{b:6.2f} -> {s:6.2f}-{s + len(x) / SR:6.2f}  x{r:.2f}")
W.write(os.path.join(HERE, "vo_fit.wav"), SR, (np.clip(v, -1, 1) * 32767).astype(np.int16))
json.dump(timing, open(os.path.join(HERE, "timing.json"), "w"), indent=1)
