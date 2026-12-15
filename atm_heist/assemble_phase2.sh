#!/usr/bin/env bash
# Encode Phase 2 frames into exactly 6.000 s, 1080x1920, 30 fps H.264 MP4s
# and save the last frame as the Phase 3 continuity reference.
# usage: assemble_phase2.sh FRAMES_INK_DIR FRAMES_NOINK_DIR
set -euo pipefail
INK=$1; NOINK=$2
OUT=$(cd "$(dirname "$0")" && pwd)/renders/phase2
mkdir -p "$OUT" "$OUT/tmp_noink"
enc() { ffmpeg -v error -y -framerate 30 -start_number 0 -i "$1/f%04d.png" -frames:v 180 \
  -vf "scale=1080:1920:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow -crf 16 \
  -profile:v high -r 30 -movflags +faststart "$2"; }
enc "$INK" "$OUT/phase2_inside_atm.mp4"
cp "$INK/f0179.png" "$OUT/phase2_final_frame.png"
# clean-ending variant: shared frames 0-136 + no-ink frames 137-179
for f in $(seq 0 179); do
  n=$(printf "f%04d.png" "$f")
  if [ -f "$NOINK/$n" ]; then src="$NOINK/$n"; else src="$INK/$n"; fi
  ln -sf "$(realpath "$src")" "$OUT/tmp_noink/$n"
done
enc "$OUT/tmp_noink" "$OUT/phase2_inside_atm_no_ink.mp4"
cp "$NOINK/f0179.png" "$OUT/phase2_final_frame_no_ink.png"
rm -rf "$OUT/tmp_noink"
ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames:format=duration -of compact "$OUT"/*.mp4
