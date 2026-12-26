#!/bin/bash
# usage: assemble.sh GRADED_DIR SOUND.wav OUT.mp4
set -e; L=$(mktemp); for q in E:108 A:120 G:96 F:96 B:84 C:90 D:126; do for i in $(seq 0 $((${q#*:}-1))); do printf "file '%s/%s_%04d.png'\nduration 0.0416667\n" "$1" "${q%:*}" $i; done; done > $L
ffmpeg -v error -y -f concat -safe 0 -i $L -i "$2" -vf "fps=24,fade=in:0:10,fade=out:st=29.1:d=0.9,format=yuv420p" -t 30 -c:v libx264 -crf 18 -preset slow -af loudnorm=I=-15:TP=-1.5 -ar 48000 -c:a aac -b:a 192k -movflags +faststart "$3"; rm $L
