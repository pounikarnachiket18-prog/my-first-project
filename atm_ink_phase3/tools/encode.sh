#!/usr/bin/env bash
# Encode Phase 3 frames -> 6.000 s, 1080x1920, 30 fps H.264 MP4 and export the last frame for Phase 4.
set -euo pipefail
cd "$(dirname "$0")/.."
n=$(ls renders/frames/p3_*.png | wc -l)
[ "$n" -eq 180 ] || { echo "expected 180 frames, found $n"; exit 1; }
ffmpeg -y -v error -framerate 30 -i renders/frames/p3_%04d.png -frames:v 180 \
  -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -vf "scale=1080:1920:flags=lanczos,setsar=1" -r 30 renders/phase3_security_ink_1080x1920.mp4
cp renders/frames/p3_0001.png renders/phase3_first_frame.png
cp renders/frames/p3_0180.png renders/phase3_final_frame_for_phase4.png
ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames,duration -of compact renders/phase3_security_ink_1080x1920.mp4
