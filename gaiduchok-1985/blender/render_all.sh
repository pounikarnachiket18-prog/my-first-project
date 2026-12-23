#!/bin/sh
# Render every shot. Safe to stop and restart: finished frames are skipped.
# render_all.sh draft | final  ["ID ID ..."]
# Street sets need ~4 GB each, so only two run at a time, beside two of the lighter interiors.
cd "$(dirname "$0")/.."; m=${1:-draft}; [ $m = draft ] && a="100 5 --draft" || a="100 14"
mkdir -p renders/tmp/log; F=renders/tmp/log/$m-failed.txt; : > $F
want=" ${2:-H0 Y1 Y2 Y3 Y4 3D 3A 3B 3C 6A 6B 6C 6D 2B 2C 7A 4A 4B 4C 4D 4E 5A 5E 7B 7C 2A 1A 1B 1C 5B 5C 5D 2D} "
light=; heavy=
for i in $want; do case $i in 1?|2A|2D|5B|5C|5D|7B|7C) heavy="$heavy $i";; *) light="$light $i";; esac; done
go() { n=$1; t=$2; shift 2; [ $# = 0 ] || printf '%s\n' "$@" | OMP_NUM_THREADS=$t xargs -P$n -I{} sh -c "python3 blender/shot.py {} $a > renders/tmp/log/$m-{}.log 2>&1 || echo {} >> $F"; }
go 2 1 $light & go 2 1 $heavy & wait
if [ -s $F ]; then again=$(cat $F); : > $F; go 2 1 $again; fi   # one more try, e.g. after running out of memory
if [ -s $F ]; then echo "RENDER_FAILED $(tr '\n' ' ' < $F)"; exit 1; fi
echo RENDER_DONE
