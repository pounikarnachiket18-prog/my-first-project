#!/usr/bin/env bash
# Encode a phase's PNG frames to 1080x1920 30 fps H.264 MP4 and keep its last frame.
# Usage: encode_phase.sh <frames_dir> <prefix> <out.mp4> <last_frame.png>
set -euo pipefail
dir=$1; prefix=$2; out=$3; last=$4
ffmpeg -y -v error -framerate 30 -i "$dir/${prefix}_%03d.png" \
  -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -r 30 -movflags +faststart "$out"
cp "$(ls "$dir"/${prefix}_*.png | sort | tail -1)" "$last"
ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames,duration -of compact "$out"
