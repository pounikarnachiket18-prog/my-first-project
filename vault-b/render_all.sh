#!/bin/bash
# render_all.sh frames-dir : the temple alone first (it needs most of the memory), then two workers, then every frame of the fast moments. Finished frames are kept; a shot that dies is started again.
cd "$(dirname "$0")/blender"; O=$1; mkdir -p $O
run() { for t in 1 2 3; do timeout 6500 $PY film.py "$@" >> $O/$1.log 2>&1 && return; echo "RETRY $1" >> $O/$1.log; done; }
go() { for x in "$@"; do IFS=: read k s w <<< "$x"; run $k $O --w 720 --spp 6 --step $s ${w:+--win $w} --threads 2; done; }
run B $O --w 720 --spp 6 --step 2 --threads 4
go A:3 E:2 T:3 N:3 E:1:204-264 R:1:92-198 & go C:2 D:3 I:3 Z:3 P:2 R:2 W:2 C:1:16-88 P:1:0-32 E:1:117-168 & wait; echo FINISHED
