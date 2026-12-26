#!/bin/bash
# final_go.sh: start the final render if it is not running, then show where it stands. Safe to call at any time
cd "$(dirname "$0")/.."; . ${SP:-/tmp/claude-0/s/538154460200/scratchpad}/env.sh; python3 tools/final_status.py | head -1
if [ ! -f tmp/final_done ] && ! pgrep -f "tools/final[.]sh" > /dev/null; then echo "RESTART $(date +%F_%T)" | tee -a tmp/restarts.log; grep -q ALLDONE tmp/final.log 2>/dev/null && { echo "queue had finished"; exit; }; setsid nohup bash tools/final.sh > tmp/final.log 2>&1 < /dev/null & sleep 2; else echo "running"; fi; uptime -p; tail -3 tmp/final.log
