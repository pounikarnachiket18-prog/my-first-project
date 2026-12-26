#!/bin/bash
# render_fill.sh frames-dir : every frame of the moments with fast movement (doors, falling paper, turning pages)
cd "$(dirname "$0")/blender"; O=$1; go() { for x in "$@"; do timeout 6500 $PY film.py ${x%:*} $O --w 720 --spp 6 --step 1 --win ${x#*:} --threads 2 >> $O/${x%:*}_fill.log 2>&1; done; }
go E:204-264 R:92-198 & go C:16-88 E:117-168 P:0-32 & wait; echo FINISHED
