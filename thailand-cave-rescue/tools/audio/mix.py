"""Render score + sound design, lay in the VO, duck, and master.

Usage: python tools/audio/mix.py [vo_timeline.json] [vo_dir]
Writes audio/stems/{music,sfx,vo}.wav and audio/mix.wav (+ copy to edit/public/audio/mix.wav).
Stems are cached: delete a stem to re-render it.
"""
import json, os, subprocess, sys, wave
import numpy as np
from scipy.signal import resample_poly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import SR, lp
import music, sfx

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "production", "vo_timeline.json")
VOD = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "audio", "vo_temp")
STEMS = os.path.join(ROOT, "audio", "stems"); os.makedirs(STEMS, exist_ok=True)


def wread(p):
    with wave.open(p) as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype={2: np.int16, 4: np.int32}[sw]).astype(np.float32)
        x /= 32768.0 if sw == 2 else 2147483648.0
    x = x.reshape(-1, ch).T
    if sr != SR:
        g = np.gcd(sr, SR); x = resample_poly(x, SR // g, sr // g, axis=1)
    return x.astype(np.float32)


def wwrite(p, x):
    y = (np.clip(x, -1, 1) * 32767).astype(np.int16).T.copy()
    with wave.open(p, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())


tl = json.load(open(TL)); total = tl["total"]
shots = json.load(open(os.path.join(ROOT, "production", "shots.json")))
N = int(total * SR)


def stem(name, fn):
    p = os.path.join(STEMS, name + ".wav")
    if os.path.exists(p):
        x = wread(p)
    else:
        print("rendering", name, flush=True); x = fn(); wwrite(p, x / max(1e-9, np.max(np.abs(x))) * 0.9)
        x = wread(p)
    out = np.zeros((2, N), np.float32); m = min(N, x.shape[1]); out[:, :m] = x[:, :m]
    return out


def _music():
    import shutil
    if shutil.which("fluidsynth") and os.path.exists("/usr/share/sounds/sf2/FluidR3_GM.sf2") and os.environ.get("MUSIC", "sf") == "sf":
        import music_sf
        x = music_sf.render(total)
        x = x * (0.105 / (float(np.sqrt(np.mean(x ** 2))) + 1e-9))      # same loudness the synth score was mixed at
        return np.tanh(x * 1.1) / 1.1                                     # soft limit stray peaks
    return music.render(total)
mus = stem("music", _music)
fx = stem("sfx", lambda: sfx.render(total, shots))

vo = np.zeros((2, N), np.float32)
for ln in tl["lines"]:
    p = os.path.join(VOD, ln["id"] + ".wav")
    if not os.path.exists(p): print("missing VO", p); continue
    x = wread(p)
    x = x[0] if x.shape[0] == 1 else x.mean(0)
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.8
    i = int(ln["start"] * SR); j = min(N, i + len(x)); vo[:, i:j] += x[: j - i]
wwrite(os.path.join(STEMS, "vo.wav"), vo)

# ducking envelope from VO activity (fast attack, slow release)
act = (lp(np.abs(vo[0]), 6, 1) > 0.02).astype(np.float32)
k = int(0.25 * SR)
cs = np.concatenate([[0], np.cumsum(act)]); act = (cs[np.minimum(np.arange(N) + k // 2, N)] - cs[np.maximum(np.arange(N) - k // 2, 0)]) / k
env = np.clip(act * 1.5, 0, 1)
fx = np.tanh(fx * 2.5) / np.tanh(2.5)
mix = vo * 1.0 + mus * 0.5 * (1 - 0.5 * env) + fx * 0.55 * (1 - 0.3 * env)
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
raw = os.path.join(STEMS, "_premaster.wav"); wwrite(raw, mix * 0.8)
out = os.path.join(ROOT, "audio", "mix.wav")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5:LRA=14", "-ar", str(SR), out], check=True)
pub = os.path.join(ROOT, "edit", "public", "audio"); os.makedirs(pub, exist_ok=True)
subprocess.run(["cp", out, os.path.join(pub, "mix.wav")], check=True)
print("wrote", out)
