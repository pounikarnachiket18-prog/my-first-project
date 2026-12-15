#!/usr/bin/env bash
# Frames -> plate.mp4 (upscaled to 1080x1920) -> Remotion (captions + audio) -> final MP4.
#   tools/assemble.sh <frames_root> <out.mp4> [step]
# step=2 for a preview rendered on every 2nd frame (frames are held to keep timing).
set -euo pipefail
cd "$(dirname "$0")/.."
FR=$1 OUT=$2 STEP=${3:-1}
VID=../video
LENS=(75 75 60 60 45 45 45 45 45 90 45 60 60)
TMP=$(mktemp -d)
i=0
for k in $(seq 1 13); do
  s=$(printf "s%02d" "$k")
  n=${LENS[$((k-1))]}
  for ((f=0; f<n; f++)); do
    src=$(( (f / STEP) * STEP ))
    p="$FR/$s/$(printf %04d $src).png"
    [ -f "$p" ] || { echo "missing $p" >&2; exit 1; }
    ln -s "$(readlink -f "$p")" "$TMP/$(printf %05d $i).png"
    i=$((i+1))
  done
done
echo "frames: $i"
mkdir -p "$VID/public/campstove"
ffmpeg -v error -y -framerate 30 -i "$TMP/%05d.png" \
  -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.35:5:5:0.0,format=yuv420p" \
  -c:v libx264 -preset slow -crf 14 "$VID/public/campstove/plate.mp4"
rm -rf "$TMP"
cp assets/audio/sfx.wav "$VID/public/campstove/sfx.wav"
cp /usr/share/fonts/opentype/inter/Inter-ExtraBold.otf /usr/share/fonts/opentype/inter/Inter-Bold.otf "$VID/public/campstove/"
cd "$VID"
npx remotion render src/campstove-index.ts CampStove "$(readlink -f "$OLDPWD")/$OUT" \
  --browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell \
  --codec=h264 --crf=16 --audio-codec=aac --concurrency=3 --timeout=120000
