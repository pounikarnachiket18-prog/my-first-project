#!/bin/bash
# preview.sh frames_dir step out.mp4 : captions + music over the draft frames
cd "$(dirname "$0")/.."; rm -rf tmp/cap; python3 blender/captions.py "$1" tmp/cap "$2" 720
ffmpeg -y -v error -framerate $((24/$2)) -i tmp/cap/%05d.jpg -i assets/build/${4:-music}.wav -vf "fps=24,format=yuv420p" -c:v libx264 -crf 20 -preset medium -c:a aac -b:a 192k -shortest -movflags +faststart "$3"
