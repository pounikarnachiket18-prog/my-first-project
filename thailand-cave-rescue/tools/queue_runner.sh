#!/bin/bash
# Render shots listed (one script name per line) in renders/queue.txt, re-reading the list after each shot,
# so new shots can be appended while it runs. Finished shots are logged to renders/done.txt.
cd "$(dirname "$0")/.."
Q=renders/queue.txt; D=renders/done.txt; touch $Q $D
LOG=/tmp/claude-0/s/113632019516/scratchpad
while true; do
  s=$(grep -vxFf $D $Q | grep -v '^\s*$' | head -1)
  [ -z "$s" ] && { echo "queue empty $(date +%T)"; break; }
  echo "=== $s $(date +%T)"
  for w in 0 1; do
    (cd blender && LP_NUM_THREADS=2 RENDER_WORKER=$w/2 python3 shots/$s.py -- full > $LOG/render_${s}_$w.log 2>&1) &
  done
  wait
  if grep -qhE "Traceback|Killed|MemoryError" $LOG/render_${s}_*.log; then
    echo "!!! $s failed"; grep -hE "Traceback|Error" $LOG/render_${s}_*.log | grep -v EGL | head -3
    echo "$s" >> renders/failed.txt; echo "$s" >> $D
  else
    echo "$s" >> $D
  fi
  echo "=== done $s $(date +%T)"
done
