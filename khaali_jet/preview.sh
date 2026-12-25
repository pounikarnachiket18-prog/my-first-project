#!/bin/bash
# Cuts rendered preview frames (every 2nd frame, 15 fps) to the soundtrack; frames in <new_dir> win over <old_dir>.
# usage: preview.sh <new_dir> <old_dir> <audio.wav> <out.mp4>
set -e; W=$(mktemp -d)
python3 - "$1" "$2" "$W" <<'P'
import sys, os, re
new, old, W = sys.argv[1:]; H = os.getcwd(); seq = eval(re.search(r"^SEQ = (.*)$", open("preview_audio.py").read(), re.M).group(1)); n = 0; miss = []
for s, d in seq:
    fr = [f"{s}_{i:04d}.png" for i in range(0, int(d * 30 + .5), 2)]; src = new if all(os.path.exists(f"{new}/{f}") for f in fr) else old
    for f in fr:
        if not os.path.exists(f"{src}/{f}"): miss.append(f); continue
        os.symlink(f"{src}/{f}", f"{W}/{n:05d}.png"); n += 1
print(n, "frames", "MISSING " + " ".join(miss[:8]) if miss else ""); sys.exit(bool(miss))
P
ffmpeg -v error -y -framerate 15 -i "$W/%05d.png" -i "$3" -vf "scale=1080:1920:flags=lanczos,eq=contrast=1.16:saturation=1.14:gamma=.95,unsharp=5:5:.6,fps=30" -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$4"; rm -r "$W"
