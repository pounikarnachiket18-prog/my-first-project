#!/bin/bash
# assemble_final.sh [part]: the finished film from remotion/public/frames/final (15 fps), with the song only, then the checks
# part 0-5 renders one sixth (run at most three at a time); "join" adds the song and checks; no argument checks the frames only
cd "$(dirname "$0")/../remotion"; mkdir -p ../out/fin; PY=${BL:-python3}
N=$($PY - <<'P'
import json, math, os, sys
from PIL import Image
f = json.load(open("src/film.json")); c = lambda s: math.ceil(s*15-1e-6); m = []; bad = []
for s in f["shots"]:
    for n in range(c(s["src"]), c(s["src"]+s["b"]-s["a"])):
        p = f"public/frames/final/{s['id']}_{n:04d}.jpg"
        if not os.path.exists(p): m.append(p[-12:]); continue
        if len(sys.argv) > 1 or os.environ.get("PART"): continue
        try: im = Image.open(p); im.load(); assert im.size == (720, 1280)
        except Exception: bad.append(p[-12:])
print("missing:", len(m), m[:8], "unreadable:", len(bad), bad[:8], file=sys.stderr); print(int(f["dur"]*f["fps"])); raise SystemExit(bool(m or bad))
P
) || exit 1
[ -z "$1" ] && { echo "frames complete, $N film frames"; exit 0; }
if [ "$1" != join ]; then i=$1; exec npx remotion render src/index.ts Film ../out/fin/p$i.mp4 --muted --frames=$((N*i/6))-$((N*(i+1)/6-1)) --concurrency=1 --crf=15 --image-format=jpeg --jpeg-quality=96 --log=error; fi
cd ../out/fin; for i in 0 1 2 3 4 5; do echo "file 'p$i.mp4'"; done > l.txt; F=../tere_bagair_final_150s.mp4
ffmpeg -v error -y -f concat -i l.txt -i ../../remotion/public/song_cut.wav -map 0:v -map 1:a -t $($PY -c "print($N/30)") -c:v copy -c:a aac -b:a 320k -movflags +faststart $F
ffprobe -v error -show_entries stream=codec_type,nb_frames,width,height,duration -of csv $F; ffmpeg -hide_banner -i $F -vf blackdetect=d=0.1:pix_th=0.05 -an -f null - 2>&1 | grep black_start; exit 0
