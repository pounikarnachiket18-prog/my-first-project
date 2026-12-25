#!/bin/bash
# assemble_preview.sh: 120 s preview from remotion/public/frames/preview (8 fps), with the song and the crackers, then basic checks
cd "$(dirname "$0")/../remotion"; mkdir -p ../out
python3 - <<'P' || exit 1
import json, math, os
f = json.load(open("src/film.json")); c = lambda s: math.ceil(s*8-1e-6)
m = [f"{s['id']}_{n:04d}" for s in f["shots"] for n in range(c(s["a"]), c(s["b"])) if not os.path.exists(f"public/frames/preview/{s['id']}_{n:04d}.jpg")]
print("missing frames:", len(m), m[:12]); raise SystemExit(bool(m))
P
for r in 0-1199 1200-2399 2400-3599; do npx remotion render src/index.ts Preview ../out/pv_$r.mp4 --muted --frames=$r --concurrency=1 --crf=16 --log=error 2>&1 | tail -3 & done; wait; cd ../out
printf "file 'pv_0-1199.mp4'\nfile 'pv_1200-2399.mp4'\nfile 'pv_2400-3599.mp4'\n" > l.txt
ffmpeg -v error -y -f concat -i l.txt -i ../remotion/public/song.mp3 -i ../remotion/public/crackers.wav -filter_complex "[2:a]volume=0.7[c];[1:a][c]amix=2:normalize=0,alimiter=limit=0.95:level=0,afade=t=out:st=119.2:d=0.8[a]" -map 0:v -map "[a]" -t 120 -c:v copy -c:a aac -b:a 256k -movflags +faststart preview.mp4
ffprobe -v error -show_entries stream=codec_type,nb_frames,width,height,duration -of csv preview.mp4; ffmpeg -hide_banner -i preview.mp4 -vf blackdetect=d=0.1:pix_th=0.05 -an -f null - 2>&1 | grep black_start; exit 0
