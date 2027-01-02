#!/bin/bash
# sparse motion check: every 10th frame of each shot, tiny, to a new folder
D=$(cd "$(dirname "$0")" && pwd); O=$1; shift; mkdir -p "$O"; export D O
one(){ N=$(python3 -c "
import re;s=open('$D/shots.py').read();print(dict(eval(re.search(r'SHOTS=(\[.*?\])\n',s).group(1)))['$1'])"); F=$(seq -s, 1 10 $N); python3 "$D/render.py" $1 --frames $F --pct 18 --spp 3 --out "$O/$1" --threads 2 > "$O/$1.log" 2>&1; }
export -f one
printf "%s\n" "$@" | xargs -P 2 -I{} bash -c 'one {}'
