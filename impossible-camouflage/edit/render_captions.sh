#!/bin/bash
# Transparent caption layer in three parallel single-tab parts (several tabs in one browser can hang). usage: render_captions.sh tmpdir out.mov
cd "$(dirname "$0")"; T=$1; python3 captions_json.py; npx remotion bundle src/index.tsx --out-dir $T/bundle2 --public-dir public >/dev/null 2>&1
N=$(python3 -c "from timeline import *; print(round(END*FPS))"); K=$((N/3)); R=(0-$((K-1)) $K-$((2*K-1)) $((2*K))-$((N-1))); : > $T/cap.txt
for i in 0 1 2; do echo "file '$T/cap$i.mov'" >> $T/cap.txt; npx remotion render $T/bundle2 Captions $T/cap$i.mov --frames=${R[$i]} ${CHROME:+--browser-executable=$CHROME --chrome-mode=chrome-for-testing} --codec=prores --prores-profile=4444 --image-format=png --pixel-format=yuva444p10le --concurrency=1 --timeout=120000 --muted --log=info > $T/cap$i.log 2>&1 & done; wait
ffmpeg -v error -y -f concat -safe 0 -i $T/cap.txt -c copy "$2"; ffprobe -v error -show_entries stream=nb_frames,pix_fmt -of csv "$2"
