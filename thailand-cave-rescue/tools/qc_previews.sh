#!/bin/bash
# One mid-shot still per 3D shot at low res/samples, to catch broken shots and bad framing before a full render.
# Usage: tools/qc_previews.sh [s09_coach ...]   (default: every shot script)
cd "$(dirname "$0")/../blender"
OUT=../renders/_qc; mkdir -p $OUT
LOG=${QC_LOG:-/tmp/qc}; mkdir -p $LOG
shots=${@:-$(ls shots | grep -E '^s[0-9]{2}_' | sed 's/\.py$//')}
for s in $shots; do
  dur=$(grep -m1 -E '^DUR\s*=' shots/$s.py | sed -E 's/.*=\s*([0-9.]+).*/\1/')
  t=$(python3 -c "print(round($dur*0.55, 2))")
  sid=$(echo $s | cut -d_ -f1 | tr a-z A-Z)
  start=$(date +%s)
  R_RES=640x360 R_TAA=2 python3 shots/$s.py -- preview $t > $LOG/$s.log 2>&1; rc=$?
  f=$(ls -t ../renders/_preview/${sid}_*.jpg 2>/dev/null | head -1)
  if [ $rc -eq 0 ] && [ -n "$f" ] && [ $(stat -c %Y "$f") -ge $start ]; then cp "$f" $OUT/$sid.jpg; echo "$s ok $(( $(date +%s)-start ))s"
  else echo "$s FAIL rc=$rc"; grep -hE "Error|Traceback" -A2 $LOG/$s.log | grep -v EGL | head -4; fi
done
echo QCDONE
