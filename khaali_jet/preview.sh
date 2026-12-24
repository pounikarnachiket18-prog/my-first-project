#!/bin/bash
# Cuts the rendered preview frames (every 2nd frame, 15 fps) to the soundtrack. usage: preview.sh <frames_dir> <audio.wav> <out.mp4>
set -e; L=$(mktemp); for s in form show cross spin chute roof bazaar temple wedA wedB wedC school land; do n=$(python3 -c "print(dict(form=3.8,show=3.0,cross=3.4,spin=2.4,chute=2.6,roof=2.6,bazaar=2.8,temple=2.5,wedA=1.6,wedB=2.2,wedC=1.7,school=2.3,land=4.2)['$s'])")
for f in $(python3 -c "print(*[f'{i:04d}' for i in range(0,int($n*30+.5),2)])"); do echo "file '$1/${s}_$f.png'" >> $L; echo "duration 0.0666667" >> $L; done; done
ffmpeg -v error -y -f concat -safe 0 -i $L -i "$2" -vf "fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5" -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$3"; rm $L
