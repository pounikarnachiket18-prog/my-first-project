#!/bin/bash
# supervisor: one worker, re-runs the shared queue until all 44 shots are marked done (survives crashes / OOM)
cd "$(dirname "$0")/.." || exit 1
for pass in $(seq 1 20); do
  left=0
  for n in $(seq 1 44); do [ -f renders/locks/$(printf "S%02d" $n).done ] || left=$((left+1)); done
  [ $left -eq 0 ] && { echo "$(date +%T) ALL SHOTS DONE" >> renders/logs/supervisor.log; exit 0; }
  echo "$(date +%T) pass $pass, $left shots left" >> renders/logs/supervisor.log
  rmdir renders/locks/S?? 2>/dev/null
  tools/render_queue.sh w1
  sleep 5
done
