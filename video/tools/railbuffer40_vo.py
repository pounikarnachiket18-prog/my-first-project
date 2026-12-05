"""Fit the ElevenLabs Hinglish voiceover onto the 40 s side-buffer cut.

The take (public/railbuffer/vo/vo40_raw.mp3, 47.3 s) is sped up slightly
(pitch kept), cut at its pauses and each phrase placed on its scene, so the
40 s picture stays as it is. The film's own mix is ducked under the voice.

    python3 tools/railbuffer40_vo.py [speed]
writes public/railbuffer/vo/vo40.wav and out/railbuffer_40s_vo.mp4
"""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "public/railbuffer/vo/vo40_raw.mp3"
VO = ROOT / "public/railbuffer/vo/vo40.wav"
VIDEO = ROOT / "out/railbuffer_40s.mp4"
OUT = ROOT / "out/railbuffer_40s_vo.mp4"
SR = 48000
DUR = 40.0
SPEED = float(sys.argv[1]) if len(sys.argv) > 1 else 1.14

# (source start, source end, earliest start in the video, min gap after the previous phrase)
# source times are in the original take; video beats from cut40.ts (frame / 30)
PHRASES = [
    (0.00, 3.50, 0.25, 0.0),    # ये मैग्नेट जैसी चीज़ आपने कभी देखी होगी…   (train at speed)
    (4.15, 6.45, 3.70, 0.25),   # लेकिन असल में वो मैग्नेट नहीं।            (into the gap → buffers)
    (6.95, 8.42, 6.45, 0.30),   # ये है Side Buffer.                          (X-ray)
    (8.66, 11.08, 7.95, 0.18),  # हर डिब्बे के दोनों सिरों पर, दो-दो।         (label)
    (11.38, 11.85, 10.30, 0.0), # पर                                          (what-if card)
    (12.40, 13.75, 0.0, 0.16),  # अगर ये न हों…
    (14.15, 14.42, 0.0, 0.18),  # तो?
    (15.50, 16.62, 12.70, 0.12),# Brake लगते ही —                            (crash)
    (16.82, 19.62, 14.95, 0.0), # डिब्बे सीधे लोहे से लोहा टकराते हैं…       (slow motion)
    (20.08, 20.44, 17.60, 0.15),# और
    (20.88, 23.25, 0.0, 0.15),  # एक डिब्बा, दूसरे पर चढ़ सकता है।           (override → freeze)
    (23.83, 24.32, 20.55, 0.10),# तो चलिए…                                   (rewind)
    (24.68, 25.62, 0.0, 0.18),  # अंदर झाँकते हैं।                            (into the gap)
    (26.15, 28.94, 22.70, 0.10),# Buffer के अंदर है एक मज़बूत piston rod…     (exploded view)
    (29.30, 31.12, 0.0, 0.15),  # और एक भारी compression spring.
    (31.66, 34.44, 0.0, 0.15),  # जब डिब्बे पास आते हैं, spring दबती है…      (spring demo)
    (34.72, 37.30, 0.0, 0.12),  # और पूरा झटका सोख लेती है।     (second press)
    (37.80, 38.55, 32.60, 0.15), # बिना buffer —                               (split screen)
    (38.92, 39.50, 33.38, 0.10), # टक्कर।                                     (impacts 33.5 s)
    (39.83, 40.85, 0.0, 0.10),  # Buffer के साथ —
    (41.09, 42.67, 0.0, 0.06),  # बस एक हल्का-सा धक्का।
    (43.17, 44.59, 36.40, 0.10), # अगली बार ट्रेन में बैठें,                   (end card 36.3 s)
    (44.88, 45.79, 0.0, 0.08),  # तो याद रखिएगा…
    (46.25, 47.31, 0.0, 0.16),  # Just Know It.
]


def decode(path, speed):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-af", f"atempo={speed}", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, dtype=np.float32)


src = decode(RAW, SPEED)
track = np.zeros(int(DUR * SR))
t = 0.0
plan = []
for a, b, earliest, gap in PHRASES:
    seg = src[int(a / SPEED * SR) : int(b / SPEED * SR)].astype(np.float64)
    fade = int(0.012 * SR)
    seg[:fade] *= np.linspace(0, 1, fade)
    seg[-fade:] *= np.linspace(1, 0, fade)
    start = max(earliest, t + gap)
    i = int(start * SR)
    if i + len(seg) > len(track):
        sys.exit(f"phrase at {a:.2f}s would end at {start + len(seg) / SR:.2f}s — past {DUR}s; raise the speed")
    track[i : i + len(seg)] += seg
    t = start + len(seg) / SR
    plan.append((a, start, t))
for a, s, e in plan:
    print(f"src {a:6.2f}s → video {s:6.2f}–{e:6.2f}s")
print(f"voice ends at {t:.2f}s (speed {SPEED})")

VO.parent.mkdir(parents=True, exist_ok=True)
with wave.open(str(VO), "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(track, -1, 1) * 32767).astype("<i2").tobytes())

# ---------- mix: duck the film under the voice, voice on top ----------
DUCK_DB = 11.0  # film drops this much while the voice speaks
VO_OVER_DB = 7.0  # voice sits this far above the ducked film (RMS while speaking)


def decode_film():
    cmd = ["ffmpeg", "-v", "error", "-i", str(VIDEO), "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    out = np.zeros((len(track), 2))
    out[: min(len(x), len(out))] = x[: len(out)]
    return out


def follower(x, att=0.012, rel=0.35):
    """peak envelope with attack/release (one-pole), on a 10 ms hop"""
    hop = SR // 100
    frames = np.abs(x[: len(x) // hop * hop]).reshape(-1, hop).max(1)
    a, r = np.exp(-0.01 / att), np.exp(-0.01 / rel)
    env = np.zeros_like(frames)
    e = 0.0
    for k, v in enumerate(frames):
        e = a * e + (1 - a) * v if v > e else r * e + (1 - r) * v
        env[k] = e
    env = np.repeat(env, hop)
    return np.pad(env, (0, len(x) - len(env)), mode="edge")


film = decode_film()
env = follower(track)
talk = np.clip(env / 0.03, 0, 1)  # 0 = silent, 1 = speaking
duck = 10 ** (-DUCK_DB * talk / 20)
film_d = film * duck[:, None]
speaking = env > 0.03
rms = lambda y: np.sqrt(np.mean(y**2) + 1e-12)
gv = rms(film_d[speaking]) / rms(track[speaking]) * 10 ** (VO_OVER_DB / 20)
mix = film_d + (track * gv)[:, None]
print(f"voice gain {20 * np.log10(gv):+.1f} dB; voice over ducked film {20 * np.log10(rms(track[speaking]) * gv / rms(film_d[speaking])):.1f} dB")
TMP = ROOT / "out/_vo_mix.wav"
with wave.open(str(TMP), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    peak = np.abs(mix).max()
    w.writeframes((np.clip(mix / max(1.0, peak), -1, 1) * 32767).astype("<i2").tobytes())

# static gain to −14 LUFS, then a true-peak-safe limiter
meas = subprocess.run(["ffmpeg", "-i", str(TMP), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
lufs = float([l for l in meas.splitlines() if l.strip().startswith("I:")][-1].split()[1])
gain = -14.3 - lufs
subprocess.run(
    ["ffmpeg", "-y", "-v", "error", "-i", str(VIDEO), "-i", str(TMP), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
     "-af", f"volume={gain:.2f}dB,alimiter=limit=0.84:attack=2:release=60:level=false,aresample=48000", "-c:a", "aac", "-b:a", "256k", "-t", str(DUR), str(OUT)],
    check=True,
)
TMP.unlink()
print("wrote", OUT)
