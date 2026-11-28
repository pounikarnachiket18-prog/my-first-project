"""Mux the overlaid picture with the mix, normalise loudness, export the deliverable.

Usage: python3 tools/assemble.py [--preview SECONDS]
Reads: renders/video_silent.mp4, assets/audio/mix.wav
Writes: final/kya_phone_sunta_hai.mp4 (or final/preview_<s>s.mp4)
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[1:]
prev = float(args[args.index("--preview") + 1]) if "--preview" in args else None
src = os.path.join(ROOT, "renders", "video_silent.mp4")
mix = os.path.join(ROOT, "assets", "audio", "mix.wav")
os.makedirs(os.path.join(ROOT, "final"), exist_ok=True)
out = os.path.join(ROOT, "final", f"preview_{int(prev)}s.mp4" if prev else "kya_phone_sunta_hai.mp4")
cmd = ["ffmpeg", "-y", "-v", "error", "-i", src, "-i", mix]
if prev:
    cmd += ["-t", str(prev)]
cmd += ["-map", "0:v", "-map", "1:a", "-c:v", "copy",
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", "-shortest", out]
subprocess.run(cmd, check=True)
print("->", out)
