S=/tmp/claude-0/s/242091218956/scratchpad;P=$S/bl/bin/python;export SIM=$S/sim;cd "$(dirname "$0")"
for w in "$@";do $P blender/look.py $w $S/$w.png 2>&1|grep -E 'Error|error|line|Saved';done
