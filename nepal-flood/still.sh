# still.sh "<shots>" pct spp   (2 at a time; 4 CPU cores)
S=/tmp/claude-0/s/242091218956/scratchpad;export SIM=$S/sim P=$S/bl/bin/python O=$S/st PC=$2 SP=$3;mkdir -p $O;cd "$(dirname "$0")"
echo $1|tr ' ' '\n'|xargs -P2 -I{} sh -c '$P blender/shots.py {} $O/{}.png $PC $SP >$O/{}.log 2>&1; grep -E "Error|line [0-9]+, in|Saved" $O/{}.log|tail -4|cut -c1-220'
