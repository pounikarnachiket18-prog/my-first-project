#!/bin/bash
# usage: run_look.sh w h spp threads shots...   (two at a time is safe on 15 GB)
S=${S:-/tmp/claude-0/s/768536276945/scratchpad}; cd $(dirname $0)/blender; w=$1 h=$2 q=$3 t=$4; shift 4
for f in "$@"; do timeout 1500 $S/bpyenv/bin/python look.py $S/rb $f $w $h $q $t > $S/rb/$f.log 2>&1 & done; wait
for f in "$@"; do echo "== $f"; grep -vE "^(Fra|Saved|OBJ)|render  |CUEW" $S/rb/$f.log | tail -n 6; done
