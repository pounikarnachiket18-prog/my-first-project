#!/bin/bash
# final.sh frames_dir : checks that every frame is there, adds captions at 1080x1920 and the mix -> out/bed_ke_neeche_final.mp4
set -e; cd "$(dirname "$0")/.."; mkdir -p out
python3 - "$1" <<'P'
import sys, os; sys.path.insert(0, "blender"); from edl import SEG, SPLIT
need = [k for a, b in SEG for k in range(a, b)]+[k+2400 for k in range(*SPLIT)]; m = [k for k in need if not os.path.exists(f"{sys.argv[1]}/{k:05d}.jpg")]
print("frames needed", len(need), "missing", len(m), m[:8]); sys.exit(bool(m))
P
rm -rf tmp/capf; python3 blender/captions.py "$1" tmp/capf 1 1080
ffmpeg -y -v error -framerate 24 -i tmp/capf/%05d.jpg -i assets/build/mix.wav -vf "unsharp=5:5:0.45:5:5:0,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -profile:v high -crf 17 -preset medium -c:a aac -b:a 256k -shortest -movflags +faststart out/bed_ke_neeche_final.mp4
