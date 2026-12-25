#!/bin/bash
# assemble_test.sh framesdir audio.wav out.mp4 : drone 0-180, reveal 0-70, close-up 0-102, reveal 111-149
set -e; F=$1; T=$(mktemp -d); L=$T/list.txt; k=0
add() { for ((i=$2; i<$3; i++)); do p=$F/$1/$(printf %04d $i).png; [ -s "$p" ] || { echo "missing $p"; exit 1; }; ln -s "$p" $T/$(printf %05d $k).png; k=$((k+1)); done; }
add drone 0 180; add reveal 0 70; add gold 0 102; add reveal 111 150; echo "$k frames"
ffmpeg -v error -y -framerate 30 -i $T/%05d.png -i "$2" -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.45,curves=all='0/0 0.06/0.105 0.25/0.33 0.6/0.65 1/1',eq=saturation=1.06,noise=alls=3:allf=t,format=yuv420p" -c:v libx264 -crf 17 -preset medium -c:a aac -b:a 256k -shortest -movflags +faststart "$3"
