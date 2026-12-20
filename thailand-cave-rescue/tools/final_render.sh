#!/bin/bash
# Final assembly: plates -> Remotion (1920x1080, 30 fps, captions + mix) -> film grain + delivery encode.
# Usage: tools/final_render.sh [Doc|DocClean] [extra remotion args, e.g. --frames=0-899]
set -e
cd "$(dirname "$0")/.."
COMP=${1:-Doc}; shift || true
python3 tools/prep_plates.py
python3 - <<'PY'
import json
shots = json.load(open("edit/src/data/shots.json")); av = set(json.load(open("edit/src/data/avail.json")))
miss = [s["id"] for s in shots if s["kind"] != "gfx" and s["id"] not in av]
if miss: raise SystemExit("missing plates: " + " ".join(miss))
print("all plates present")
PY
mkdir -p edit/out
cd edit
npx remotion render src/index.ts $COMP out/${COMP}_raw.mp4 --codec=h264 --crf=14 --concurrency=2 --audio-codec=aac --audio-bitrate=320k "$@"
cd ..
OUT=edit/out/thailand_cave_rescue_${COMP}_1080p30.mp4
nice ffmpeg -loglevel error -y -i edit/out/${COMP}_raw.mp4 -vf "noise=c0s=5:c0f=t+u:c1s=2:c2s=2" \
  -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -movflags +faststart -c:a copy "$OUT"
echo "wrote $OUT"
