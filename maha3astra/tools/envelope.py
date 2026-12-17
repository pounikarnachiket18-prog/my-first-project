"""Per-frame (30 fps) speech envelope of the ORIGINAL audio, used only to drive mouth shapes."""
import json, subprocess, sys
import numpy as np
src = "reference/reference.mp4"
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", "16000", "-af", "highpass=f=180,lowpass=f=3400",
                      "-f", "s16le", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
hop = 16000 // 30
n = len(x) // hop
rms = np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop] ** 2)) for i in range(n)])
db = 20 * np.log10(rms + 1e-6)
lo, hi = np.percentile(db, 25), np.percentile(db, 97)
env = np.clip((db - lo) / (hi - lo), 0, 1)
env = np.convolve(env, [0.25, 0.5, 0.25], mode="same")
json.dump([round(float(v), 3) for v in env], open("production/env.json", "w"))
print(n, "frames", lo, hi)
