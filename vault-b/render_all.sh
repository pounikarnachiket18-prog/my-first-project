#!/bin/bash
# render_all.sh frames-dir : two workers, each takes the next shot of its list; finished frames are kept, so it can be restarted
cd "$(dirname "$0")/blender"; O=$1; go() { for x in "$@"; do timeout 6500 $PY film.py ${x%:*} $O --w 720 --spp 6 --step ${x#*:} --threads 2 >> $O/${x%:*}.log 2>&1; done; }
mkdir -p $O; go A:3 E:2 T:3 N:3 W:2 & go C:2 D:3 B:2 I:3 Z:3 P:2 R:2 & wait; echo FINISHED
