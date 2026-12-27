# f4.sh SHOT start end step pct spp outdir
S=/tmp/claude-0/s/242091218956/scratchpad;export SIM=$S/sim SHOT=$1;cd "$(dirname "$0")";$S/bl/bin/python blender/anim4.py $S/$7 $2 $3 $4 $5 $6 2>&1|grep -E "FRAME|Error|line [0-9]"|grep -v CUEW
