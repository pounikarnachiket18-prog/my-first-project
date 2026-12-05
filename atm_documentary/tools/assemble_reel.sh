#!/usr/bin/env bash
# Vertical reel (shot-for-shot with the reference): Blender frames -> Remotion (heat wash, smoke, AC label, logo, sound) -> FFmpeg.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
REPO="$(cd "$HERE/.." && pwd)"
FR="$HERE/renders/reel"
PUB="$REPO/video/public/atm/reel"
CHROME="${CHROME:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}"

mkdir -p "$PUB" "$HERE/renders/final"
# plates -> 1920x1080 JPEG (rendered at 540x960; lanczos + light sharpening)
for f in "$FR"/f_*.png; do
  b="$(basename "$f" .png)"
  [ -f "$PUB/$b.jpg" ] && [ "$PUB/$b.jpg" -nt "$f" ] && continue
  ffmpeg -v error -y -i "$f" -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.5" -q:v 2 "$PUB/$b.jpg"
done
python3 "$HERE/tools/sound_reel.py"
cp "$HERE/renders/audio/reel_sfx.wav" "$REPO/video/public/atm/audio/"

cd "$REPO/video"
npx remotion render src/atm/index.ts ATM-Reel "$HERE/renders/final/reel_remotion.mov" \
  --codec=prores --prores-profile=hq --browser-executable="$CHROME" --concurrency=4

ffmpeg -v error -y -i "$HERE/renders/final/reel_remotion.mov" \
  -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -c:a aac -b:a 256k -ar 48000 "$HERE/renders/final/JustKnowIt_ATM_AC_Reel_1080x1920.mp4"
echo "-> $HERE/renders/final/JustKnowIt_ATM_AC_Reel_1080x1920.mp4"
