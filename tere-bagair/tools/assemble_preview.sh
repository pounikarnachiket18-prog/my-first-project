#!/bin/bash
# assemble_preview.sh: the whole film from remotion/public/frames/preview (8 fps), with the song only, then basic checks
cd "$(dirname "$0")/../remotion"; mkdir -p ../out
N=$(python3 - <<'P'
import json, math, os, sys
f = json.load(open("src/film.json")); c = lambda s: math.ceil(s*8-1e-6)
m = [f"{s['id']}_{n:04d}" for s in f["shots"] for n in range(c(s["src"]), c(s["src"]+s["b"]-s["a"])) if not os.path.exists(f"public/frames/preview/{s['id']}_{n:04d}.jpg")]
print("missing frames:", len(m), m[:12], file=sys.stderr); print(int(f["dur"]*f["fps"])); raise SystemExit(bool(m))
P
) || exit 1
rm -f ../out/pv_*.mp4; : > ../out/l.txt
for i in 0 1 2; do a=$((N*i/3)); b=$((N*(i+1)/3-1)); echo "file 'pv_$i.mp4'" >> ../out/l.txt; npx remotion render src/index.ts Preview ../out/pv_$i.mp4 --muted --frames=$a-$b --concurrency=1 --crf=16 --log=error 2>&1 | tail -3 & done; wait; cd ../out
ffmpeg -v error -y -f concat -i l.txt -i ../remotion/public/song_cut.wav -map 0:v -map 1:a -t $(python3 -c "print($N/30)") -c:v copy -c:a aac -b:a 256k -movflags +faststart preview.mp4
ffprobe -v error -show_entries stream=codec_type,nb_frames,width,height,duration -of csv preview.mp4; ffmpeg -hide_banner -i preview.mp4 -vf blackdetect=d=0.1:pix_th=0.05 -an -f null - 2>&1 | grep black_start; exit 0
