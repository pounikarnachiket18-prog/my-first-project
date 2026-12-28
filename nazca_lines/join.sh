#!/bin/bash
# join.sh <clipdir> <mix.wav> <out.mp4> : clips in cutting order + sound
cd "$(dirname "$0")"; l=$(mktemp); for n in $(python3 -c "from cut import ORDER; print(*ORDER)"); do echo "file '$(realpath "$1")/$n.mp4'" >> $l; done
ffmpeg -v error -y -f concat -safe 0 -i $l -i "$2" -c:v libx264 -preset medium -crf 18 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 224k -af loudnorm=I=-15:TP=-1.5:LRA=9 -ar 48000 -shortest -movflags +faststart "$3"; rm $l
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,nb_frames -of csv=p=0 "$3"
