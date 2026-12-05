#!/usr/bin/env bash
# Scene 01 preview: Blender frames -> Remotion (titles, callout, logo, film finish, sound) -> FFmpeg master.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
REPO="$(cd "$HERE/.." && pwd)"
FR="$HERE/renders/scene01"
PUB="$REPO/video/public/atm/s01"
CHROME="${CHROME:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}"

mkdir -p "$PUB" "$HERE/renders/previews"
rm -f "$PUB"/*.jpg
# plates -> 1920x1080 JPEG (lanczos; preview plates are rendered at 1286x723)
for f in "$FR"/f_*.png; do
  b="$(basename "$f" .png)"
  ffmpeg -v error -y -i "$f" -vf "scale=1920:1080:flags=lanczos,unsharp=5:5:0.35" -q:v 2 "$PUB/$b.jpg"
done
python3 "$HERE/tools/sound_scene01.py"
python3 "$HERE/tools/sound_ident.py"
cp "$HERE/renders/audio/ident.wav" "$REPO/video/public/atm/audio/"
cp "$HERE/renders/audio/scene01_sfx.wav" "$REPO/video/public/atm/audio/"

cd "$REPO/video"
npx remotion render src/atm/index.ts ATM-S01-Preview "$HERE/renders/previews/scene01_remotion.mov" \
  --codec=prores --prores-profile=hq --browser-executable="$CHROME" --concurrency=4

# final encode (FFmpeg): H.264 high, 1080p30, AAC 48k
ffmpeg -v error -y -i "$HERE/renders/previews/scene01_remotion.mov" \
  -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -c:a aac -b:a 256k -ar 48000 "$HERE/renders/previews/JKI_ATM_Scene01_preview.mp4"
echo "-> $HERE/renders/previews/JKI_ATM_Scene01_preview.mp4"
