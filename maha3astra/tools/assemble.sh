#!/bin/bash
# Final assembly: verify every shot, join the frame sequence, encode H.264, mux the ORIGINAL audio untouched.
# usage: tools/assemble.sh [preview]   (preview: allow missing frames, lower quality, no audio check)
set -e
cd "$(dirname "$0")/.."
MODE=${1:-final}
CUTS=(0 117 186 247 393 504 611 690 770 852 939 1023 1068 1145 1209 1260 1317 1422 1539 1642 1761 1860 1956 2056 2109 2172 2205 2256 2362 2427 2583 2736 2852 2991 3148 3210 3270 3315 3372 3468 3576 3735 3817 3918 4017)
rm -rf renders/all && mkdir -p renders/all output
missing=0
for n in $(seq 1 44); do
  S=$(printf "S%02d" $n); f0=${CUTS[$((n-1))]}; f1=$((${CUTS[$n]}-1))
  for f in $(seq $f0 $f1); do
    src=renders/$S/$(printf "%04d" $f).png
    if [ -s "$src" ]; then ln -s "../$S/$(printf "%04d" $f).png" renders/all/$(printf "%04d" $f).png
    else missing=$((missing+1)); [ "$MODE" = preview ] && [ -n "$last" ] && ln -s "$last" renders/all/$(printf "%04d" $f).png; fi
    [ -s "$src" ] && last="../$S/$(printf "%04d" $f).png"
  done
done
echo "missing frames: $missing"
if [ "$MODE" != preview ] && [ $missing -gt 0 ]; then echo "not all frames rendered"; exit 1; fi
if [ "$MODE" = preview ]; then
  N=$(ls renders/all | wc -l)
  ffmpeg -loglevel error -y -framerate 30 -start_number 0 -i renders/all/%04d.png -i reference/original_audio.m4a \
    -map 0:v -map 1:a -frames:v $N -vf scale=1280:720 -c:v libx264 -crf 23 -preset veryfast -pix_fmt yuv420p \
    -c:a copy -shortest -movflags +faststart output/MAHA3ASTRA_preview.mp4
  echo "preview: $N frames"
else
  ffmpeg -loglevel error -y -framerate 30 -start_number 0 -i renders/all/%04d.png -i reference/original_audio.m4a \
    -map 0:v -map 1:a -c:v libx264 -crf 16 -preset slow -profile:v high -pix_fmt yuv420p -r 30 \
    -c:a copy -movflags +faststart output/MAHA3ASTRA_final.mp4
  ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration \
    -of compact output/MAHA3ASTRA_final.mp4
fi
