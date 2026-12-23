#!/bin/sh
# Render every shot, four at a time, one thread each. Safe to stop and restart: finished frames are skipped.
# render_all.sh draft | final
cd "$(dirname "$0")/.."; m=${1:-draft}; [ $m = draft ] && a="100 5 --draft" || a="100 32"
export OMP_NUM_THREADS=1; mkdir -p renders/tmp/log
printf '%s\n' ${2:-3D 3A 3B 3C 6A 6B 6C 6D 2B 2C 7A 4A 4B 4C 4D 4E 5A 5E 7B 7C 2A 1A 1B 1C 5B 5C 5D} | xargs -P4 -I{} sh -c "python3 blender/shot.py {} $a > renders/tmp/log/$m-{}.log 2>&1"
echo RENDER_DONE
