#!/bin/bash
# usage: [COMP=BladeLifterHindi MIX=mix_hindi.wav] render_chunks.sh OUT LAST_FRAME  -> renders 0..LAST in 400-frame muted chunks, concats, muxes mix.wav
set -e
cd /home/user/my-first-project/wind-blade-india/remotion
OUT=$1; LAST=$2; D=${CHUNK_DIR:-/tmp/blade_chunks}; mkdir -p $D; : > $D/list.txt
for ((a=0; a<=LAST; a+=400)); do
  b=$((a+399)); [ $b -gt $LAST ] && b=$LAST
  f=$D/c_$a.mp4
  for try in 1 2 3; do
    [ -s $f ] && break
    npx remotion render ${COMP:-BladeLifterIndia} $f --frames=$a-$b --muted --concurrency=1 --timeout=120000 > $D/log_$a.txt 2>&1 || { echo "chunk $a try $try failed"; rm -f $f; }
  done
  [ -s $f ] || { echo "CHUNK $a FAILED"; exit 1; }
  echo "file '$f'" >> $D/list.txt; echo "chunk $a-$b ok"
done
DUR=$(python3 -c "print(($LAST+1)/30)")
ffmpeg -v error -y -f concat -safe 0 -i $D/list.txt -i public/${MIX:-mix.wav} -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -t $DUR $OUT
echo "MUXED $OUT"
