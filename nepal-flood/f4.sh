# f4.sh SHOT start end step pct spp outdir   (shots 1-4: anim4.py, shots 5 6 8: anim568.py)
S=/tmp/claude-0/s/242091218956/scratchpad;export SIM=$S/sim SHOT=$1;cd "$(dirname "$0")";case $1 in 5|6|8)P=anim568.py;;9|1[0-3])P=anim912.py;;*)P=anim4.py;;esac
$S/bl/bin/python blender/$P $S/$7 $2 $3 $4 $5 $6 2>&1|grep -E "FRAME|window|Error|line [0-9]"|grep -v CUEW
