#!/bin/bash
# frames dir -> graded 1080x1920 master -> Remotion (captions, narration) -> output/konkan_aviation.mp4
set -e; cd "$(dirname "$0")"; F=${1:-render/final}; mkdir -p output
GRADE="scale=1080:1920:flags=lanczos,curves=all='0/0 0.10/0.045 0.40/0.40 0.70/0.785 1/1',eq=saturation=1.14,unsharp=5:5:0.45:5:5:0"
ffmpeg -v error -y -framerate 30 -start_number 0 -i "$F/%04d.png" -vf "$GRADE,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 12 -preset medium remotion/public/film.mp4
cd remotion && npx remotion render src/index.ts KonkanAviation ../output/konkan_aviation.mp4 --codec=h264 --crf=16 --color-space=bt709
