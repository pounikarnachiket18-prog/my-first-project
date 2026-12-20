#!/bin/bash
# Re-run every shot in renders/done.txt so any frames lost to a killed worker get rendered (existing frames are skipped).
cd "$(dirname "$0")/.."
LOG=/tmp/claude-0/s/113632019516/scratchpad
for s in $(cat renders/done.txt); do
  [ -f blender/shots/$s.py ] || continue
  echo "--- fill $s $(date +%T)"
  for w in 0 1; do
    (cd blender && LP_NUM_THREADS=2 RENDER_WORKER=$w/2 python3 shots/$s.py -- full > $LOG/fill_${s}_$w.log 2>&1) &
  done
  wait
done
echo "fill done $(date +%T)"
