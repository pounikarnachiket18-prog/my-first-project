"""Encode a rendered frame folder into a 720x1280 30 fps plate for Remotion.

  python tools/make_plate.py preview      # renders/frames_preview -> public/plates/plate_preview.mp4
Frames are taken in the order of production/edl.json. Missing frames (step renders, unfinished
shots) hold the previous frame; before the first, black.
"""
import json, os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tag = sys.argv[1]
# frames in edit order, from production/edl.json (the re-cut uses shots rendered out of order)
EDL = json.load(open(os.path.join(ROOT, "production", "edl.json")))["segments"]
ORDER = [f for seg in EDL for f in range(seg["from"], seg["to"] + 1)]
N = len(ORDER)
src = os.path.join(ROOT, "renders", f"frames_{tag}")
out = os.path.join(ROOT, "public", "plates", f"plate_{tag}.mp4")
os.makedirs(os.path.dirname(out), exist_ok=True)
tmp = tempfile.mkdtemp(prefix="plate_")
black = os.path.join(tmp, "black.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=720x1280", "-frames:v", "1", black], check=True)
last, have = black, 0
for o, f in enumerate(ORDER):
    p = os.path.join(src, f"f{f:04d}.png")
    if os.path.exists(p):
        last, have = p, have + 1
    os.symlink(last, os.path.join(tmp, f"s{o:04d}.png"))
crf = "12" if tag == "final" else "18"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", os.path.join(tmp, "s%04d.png"),
                "-vf", "scale=720:1280:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-preset", "medium",
                "-crf", crf, "-g", "30", out], check=True)
print(f"{out}: {have}/{N} rendered frames")
