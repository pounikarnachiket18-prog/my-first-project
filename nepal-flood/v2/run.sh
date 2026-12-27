# run.sh SHOT out f0 f1 step pct spp
export SIM=/tmp/claude-0/s/242091218956/scratchpad/sim OPENBLAS_NUM_THREADS=2;cd "$(dirname "$0")";/tmp/claude-0/s/242091218956/scratchpad/bl/bin/python $1.py ../../../../../tmp/claude-0/s/242091218956/scratchpad/$2 $3 $4 $5 $6 $7 2>&1|grep -E "FRAME|Error|line [0-9]|Killed"|grep -v CUEW
