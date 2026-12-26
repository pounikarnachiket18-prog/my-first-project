#!/bin/bash
# resumable: finished frames are kept. usage: render_all.sh PYTHON PH FRAMES
cd "$(dirname "$0")"; mkdir -p "$3"; find "$3" -name '*.exr' -size 0 -delete; rm -f "$3"/tmp_*
for q in F:0-95 E:0-107 A:0-119 G:0-95 D:0-125 C:0-89 B:0-83; do
  k=${q%%:*}; n=$((${q##*-}+1)); [ $(ls "$3" | grep -c "^${k}_") -ge $n ] && continue
  "$1" blender/shot.py "$2" "$3" $q 540 960 14 2>&1 | grep --line-buffered -E 'FRAME|Error|line |built'
done
