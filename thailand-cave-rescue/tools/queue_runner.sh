#!/bin/bash
# Render shots listed (one script name per line) in renders/queue.txt, re-reading the list after each shot,
# so new shots can be appended while it runs. A shot is done only when its frame count is complete
# (a worker killed by the OOM killer leaves holes); incomplete shots are retried up to 3 times.
cd "$(dirname "$0")/.."
Q=renders/queue.txt; D=renders/done.txt; touch $Q $D
LOG=/tmp/claude-0/s/113632019516/scratchpad
count() {  # prints "have expected"
  python3 - "$1" <<'PY'
import sys, re, glob, os
s = sys.argv[1]; sid = s.split('_')[0].upper()
dur = float(re.search(r"^DUR\s*=\s*([\d.]+)", open(f"blender/shots/{s}.py").read(), re.M).group(1))
have = len([p for p in glob.glob(f"renders/{sid}/f_*.jpg") if os.path.getsize(p) > 1000])
print(have, round(dur * 12))
PY
}
while true; do
  s=$(grep -vxFf $D $Q | grep -v '^\s*$' | head -1)
  [ -z "$s" ] && { echo "queue empty $(date +%T)"; break; }
  for attempt in 1 2 3; do
    echo "=== $s try $attempt $(date +%T)"
    # first try: two workers; a retry (usually after an OOM kill on a heavy set) runs one worker with all threads
    if [ $attempt -eq 1 ]; then NW=${RUN_NW:-2}; TH=${RUN_TH:-2}; else NW=1; TH=4; fi
    # outdoor sets (Poly Haven jungle, crowds) need ~8 GB per process: never two at once
    if grep -qE "jungle\(|crowd\(|import (camp|field|landscape|entrance|storm)" blender/shots/$s.py; then NW=1; TH=4; XE="R_SHADOWS=3 R_FARROCKS=1"; else XE=""; fi
    for w in $(seq 0 $((NW-1))); do
      (cd blender && env $XE LP_NUM_THREADS=$TH RENDER_WORKER=$w/$NW python3 shots/$s.py -- full > $LOG/render_${s}_$w.log 2>&1) &
    done
    wait
    read have exp < <(count $s)
    echo "    frames $have/$exp"
    [ "$have" -ge "$exp" ] && break
    grep -hE "Traceback|Error" $LOG/render_${s}_*.log | grep -v EGL | head -3
  done
  [ "$have" -ge "$exp" ] || echo "$s" >> renders/failed.txt
  echo "$s" >> $D
  echo "=== done $s $(date +%T)"
done
