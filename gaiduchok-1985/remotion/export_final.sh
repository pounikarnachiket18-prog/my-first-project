#!/bin/sh
# Assemble renders/frames + audio/mix.wav into the final 1080x1920 upload file. Run from anywhere.
set -e
cd "$(dirname "$0")/.."; R=renders/preview/final_raw.mp4; O=renders/preview/Gaiduchok_JUST_KNOW_IT_1080x1920.mp4
rm -rf remotion/public/shots; mkdir -p remotion/public/audio; cp -r renders/frames remotion/public/shots; cp audio/mix.wav remotion/public/audio/mix.wav
(cd remotion && npx remotion render src/index.ts Gaiduchok ../$R --browser-executable=/opt/pw-browsers/chromium --concurrency=4 --crf=16 --props='{"step":1,"audio":"audio/mix.wav","draft":false}' --log=error)
# Remotion writes full-range BT.601; phones and upload sites expect limited-range BT.709. The flags keep dark tones exact.
ffmpeg -v error -y -i $R -i audio/mix.wav -map 0:v -map 1:a -vf "scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp+bicubic,format=yuv420p" \
  -c:v libx264 -preset medium -crf 18 -maxrate 16M -bufsize 32M -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -t 80 -movflags +faststart $O
