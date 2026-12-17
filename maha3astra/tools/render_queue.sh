#!/bin/bash
# usage: render_queue.sh WORKER_NAME — workers share one queue (S01..S44 in timeline order).
# A shot is claimed with an atomic mkdir lock; finished frames are skipped, so re-running resumes.
cd "$(dirname "$0")/../blender" || exit 1
W=$1
LOG=../renders/logs/$W.log
mkdir -p ../renders/locks ../renders/logs
for n in $(seq 1 44); do
  S=$(printf "S%02d" "$n")
  [ -f "../renders/locks/$S.done" ] && continue
  mkdir "../renders/locks/$S" 2>/dev/null || continue
  find "../renders/$S" -name '*.png' -size 0 -delete 2>/dev/null
  echo "$(date +%T) start $S" >> "$LOG"
  OUT=$(/home/user/venv_bpy/bin/python render_shot.py "$S" --samples 3 --pct 100 2>&1 | grep -E "Traceback|Error:|done in" | grep -v EGL)
  echo "$OUT" >> "$LOG"
  if echo "$OUT" | grep -q "done in" && ! echo "$OUT" | grep -q Traceback; then touch "../renders/locks/$S.done"; fi
  rmdir "../renders/locks/$S"
done
echo "$(date +%T) QUEUE DONE" >> "$LOG"
