#!/bin/bash
# Final assembly of the v4 documentary (reference timeline):
#   1. Remotion composite (graphics over the Cycles frames) -> high-quality intermediate
#   2. audio mix -> loudnorm (-16 LUFS integrated, -1.5 dBTP)  [optional VO: audio/vo_v4.wav]
#   3. two-pass H.264 sized to stay below 30 MB -> final/JUST_KNOW_IT_JCB_DOCUMENTARY_FINAL.mp4
set -e
cd "$(dirname "$0")"
ROOT=$(pwd)
OUT=$ROOT/final; mkdir -p "$OUT"
B=$(ls -d /opt/pw-browsers/chromium_headless_shell-*/*/chrome-headless-shell | head -1)
# merge the per-chunk label anchors written by blender/render.py into one per-frame list
python3 - <<'PY'
import json, glob
d = {}
for f in glob.glob('renders/frames_v4/anchors_*.json'):
    d.update({int(k): v['a'] for k, v in json.load(open(f)).items()})
n = max(d) + 1
json.dump([d.get(i, {}) for i in range(n)], open('../video/public/jcb4/anchors.json', 'w'))
print('anchors', len(d), 'of', n)
PY
(cd ../video && npx remotion render src/jcb/index.ts JcbDocumentaryV4 "$OUT/v4_master.mp4" \
   --codec=h264 --crf=12 --concurrency=4 --browser-executable="$B" --muted --log=error)
python3 audio/build_audio4.py
MIX=audio/out/v4_mix.wav
LN=$(ffmpeg -hide_banner -i "$MIX" -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
AF=$(python3 -c "import json,sys;d=json.loads(sys.argv[1]);print(f\"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true\")" "$LN")
ffmpeg -y -loglevel error -i "$MIX" -af "$AF" -ar 48000 -c:a aac -b:a 96k "$OUT/v4_audio.m4a"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT/v4_master.mp4")
# 27.5 MiB (~28.8 MB) target, safely below 30 MB minus 96k audio and ~1.5% container overhead
VB=$(python3 -c "print(int((27.5*8388.608/$DUR - 96) * 0.985))")
echo "video bitrate ${VB}k for ${DUR}s"
X="-c:v libx264 -preset slow -b:v ${VB}k -maxrate $((VB*2))k -bufsize $((VB*3))k -pix_fmt yuv420p -profile:v high -tune film -g 60"
cd "$OUT"
ffmpeg -y -loglevel error -i v4_master.mp4 $X -pass 1 -an -f mp4 /dev/null
ffmpeg -y -loglevel error -i v4_master.mp4 -i v4_audio.m4a -map 0:v -map 1:a $X -pass 2 -c:a copy -movflags +faststart -shortest JUST_KNOW_IT_JCB_DOCUMENTARY_FINAL.mp4
rm -f ffmpeg2pass-0.log*
ls -la JUST_KNOW_IT_JCB_DOCUMENTARY_FINAL.mp4
