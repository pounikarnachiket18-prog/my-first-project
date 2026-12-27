#!/bin/bash
# burn the widescreen captions into the graded two-minute film.  usage: burn_wide.sh IN.mp4 OUT.mp4 FONTS_DIR
set -e; H=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); python3 "$H/make_ass.py" "$W/w.ass" wide
P=(); for i in 0 1 2 3; do ffmpeg -v error -y -ss $((i*30)) -copyts -i "$1" -an -vf "ass=$W/w.ass:fontsdir=$3,setpts=PTS-$((i*30))/TB,format=yuv420p" -fps_mode cfr -r 30 -frames:v 900 -threads 1 -c:v libx264 -preset veryfast -crf 19 -maxrate 10M -bufsize 20M "$W/$i.mp4" & P+=($!); echo "file $W/$i.mp4" >> "$W/l"; done
for p in "${P[@]}"; do wait "$p"; done
ffmpeg -v error -y -f concat -safe 0 -i "$W/l" -i "$1" -map 0:v -map 1:a -c copy -movflags +faststart "$2"; rm -r "$W"
