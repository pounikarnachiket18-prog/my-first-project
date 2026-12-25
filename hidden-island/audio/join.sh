#!/bin/bash
# join.sh <film.mp4> <next scene.mp4> <out.mp4>: .8 s dissolve of picture and sound, same island, no black
D=$(ffprobe -v error -select_streams v -show_entries stream=duration -of csv=p=0 "$1"); O=$(python3 -c "print($D-.8)")
ffmpeg -y -v error -i "$1" -i "$2" -filter_complex "[0:v]setsar=1,settb=1/30,fps=30[a];[1:v]setsar=1,settb=1/30,fps=30[b];[a][b]xfade=transition=fade:duration=0.8:offset=$O[v];[0:a][1:a]acrossfade=d=0.8,volume=-0.7dB[m]" -map "[v]" -map "[m]" -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 320k -movflags +faststart "$3"
