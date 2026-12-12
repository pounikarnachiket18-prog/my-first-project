#!/bin/bash
# Final assembly of the v7 documentary: 1:20 cut with the user's ElevenLabs Hinglish voice-over:
#   1. Remotion composite (graphics over the Cycles frames) -> high-quality intermediate
#   2. audio mix -> loudnorm (-16 LUFS integrated, -1.5 dBTP)  [optional VO: audio/vo_v5.wav]
#   3. two-pass H.264 sized to stay below 30 MB -> final/JUST_KNOW_IT_JCB_DOCUMENTARY_FINAL.mp4
set -e
cd "$(dirname "$0")"
ROOT=$(pwd)
OUT=$ROOT/final; mkdir -p "$OUT"
(cd audio && python3 plan_v7.py && python3 captions_v7.py)
B=$(ls -d /opt/pw-browsers/chromium_headless_shell-*/*/chrome-headless-shell | head -1)
(cd ../video && npx remotion render src/jcb/index.ts JcbDocumentaryV7 "$OUT/v7_master.mp4" \
   --codec=h264 --crf=12 --concurrency=4 --browser-executable="$B" --muted --log=error)
JCB_FRAMES=2400 python3 audio/build_audio7.py
MIX=audio/out/v7_mix.wav
LN=$(ffmpeg -hide_banner -i "$MIX" -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
AF=$(python3 -c "import json,sys;d=json.loads(sys.argv[1]);print(f\"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true\")" "$LN")
ffmpeg -y -loglevel error -i "$MIX" -af "$AF" -ar 48000 -c:a aac -b:a 96k "$OUT/v7_audio.m4a"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT/v7_master.mp4")
# 27.5 MiB (~28.8 MB) target, safely below 30 MB minus 96k audio and ~1.5% container overhead
VB=$(python3 -c "print(int((27.5*8388.608/$DUR - 96) * 0.985))")
echo "video bitrate ${VB}k for ${DUR}s"
X="-c:v libx264 -preset slow -b:v ${VB}k -maxrate $((VB*2))k -bufsize $((VB*3))k -pix_fmt yuv420p -profile:v high -tune film -g 60"
cd "$OUT"
ffmpeg -y -loglevel error -i v7_master.mp4 $X -pass 1 -an -f mp4 /dev/null
ffmpeg -y -loglevel error -i v7_master.mp4 -i v7_audio.m4a -map 0:v -map 1:a $X -pass 2 -c:a copy -movflags +faststart -shortest JUST_KNOW_IT_JCB_DOCUMENTARY_FINAL.mp4
rm -f ffmpeg2pass-0.log*
ls -la JUST_KNOW_IT_JCB_DOCUMENTARY_FINAL.mp4
