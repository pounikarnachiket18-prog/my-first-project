#!/bin/bash
# Render shots sequentially with 2 parallel workers (2 llvmpipe threads each):
#   render_queue.sh s01_droplet s02_descent ...
cd "$(dirname "$0")/../blender"
for s in "$@"; do
  echo "=== $s $(date +%T)"
  for w in 0 1; do
    LP_NUM_THREADS=2 RENDER_WORKER=$w/2 python3 shots/$s.py -- full > /tmp/claude-0/s/113632019516/scratchpad/render_${s}_$w.log 2>&1 &
  done
  wait
  grep -hE "Traceback|Error:" /tmp/claude-0/s/113632019516/scratchpad/render_${s}_*.log | grep -v EGL | head -5
  echo "=== done $s $(date +%T) frames: $(ls ../renders/$(echo ${s:0:3} | tr a-z A-Z) 2>/dev/null | wc -l)"
done
