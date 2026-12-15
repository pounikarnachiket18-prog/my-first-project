#!/bin/bash
# Encode the 180 rendered frames into the Phase 4 MP4 (exactly 6.000 s, 1080x1920, 30 fps)
# and export the final frame as the Phase 5 continuity reference.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
N=$(ls "$ROOT"/frames/f*.png | wc -l)
[ "$N" -eq 180 ] || { echo "expected 180 frames, found $N"; exit 1; }
mkdir -p "$ROOT/out"
ffmpeg -v error -y -framerate 30 -start_number 1 -i "$ROOT/frames/f%04d.png" \
  -frames:v 180 -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -profile:v high \
  -r 30 -movflags +faststart "$ROOT/out/phase4_stained_money_bank_rejection.mp4"
cp "$ROOT/frames/f0180.png" "$ROOT/out/phase4_final_frame.png"
cp "$ROOT/frames/f0001.png" "$ROOT/out/phase4_first_frame.png"
ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=width,height,r_frame_rate,nb_read_frames,duration -of default=nw=1 \
  "$ROOT/out/phase4_stained_money_bank_rejection.mp4"
