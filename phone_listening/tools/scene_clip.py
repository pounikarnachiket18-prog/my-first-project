"""Export one or more consecutive shots as a clip with their audio.

Usage: python3 tools/scene_clip.py S01_tapri_goa,S02_notif_burst final/scene_02.mp4
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
shots, out = sys.argv[1].split(","), sys.argv[2]
TL = json.load(open(os.path.join(ROOT, "assets", "timeline.json")))
sel = [s for s in TL["shots"] if s["name"] in shots]
t0, t1 = sel[0]["start"], sel[-1]["end"]
tmp = os.path.join(ROOT, "renders", "clip_silent.mp4")
subprocess.run([sys.executable, os.path.join(ROOT, "tools", "overlay.py"), "--shots", ",".join(shots), "--out", tmp],
               check=True)
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}",
                "-i", os.path.join(ROOT, "assets", "audio", "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", "-shortest", out], check=True)
print("->", out, f"{t1 - t0:.2f}s")
