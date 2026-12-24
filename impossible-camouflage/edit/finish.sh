#!/bin/bash
# picture + caption layer + mix -> delivery master. usage: finish.sh picture.mp4 captions.mov master.wav out.mp4 [crf]
ffmpeg -v error -y -i "$1" -i "$2" -i "$3" -filter_complex "[0:v][1:v]overlay=format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -profile:v high -preset ${PRE:-medium} -crf ${5:-18} -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -r 30 -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$4"
