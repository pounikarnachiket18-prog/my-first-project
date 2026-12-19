#!/bin/sh
# Final assembly of the Speed Breaker reel (run from video/)
set -e
node scripts/sb_manifest.mjs
npx remotion render src/speedbreaker/index.tsx SpeedBreaker out/speed_breaker_just_know_it.mp4 \
  --browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell \
  --concurrency=2 --crf=18 "$@"
