#!/bin/bash
# renders only the v2-timeline frames used by the v3 cut (JcbDocumentaryV3 EDL), in film order. Resumable.
cd "$(dirname "$0")/.."
SEGS="0.4-3.0 4.5-8.9 24.2-26.4 20.6-23.6 27.0-49.5 49.8-57.4 57.5-68.8 70.0-79.0 79.0-85.5 85.5-89.6 90.5-96.5 101.0-117.0 121.0-124.0 125.5-132.0 137.0-142.0 145.5-150.0 153.5-159.5 168.5-176.5"
for s in $SEGS; do
  a=$(python3 -c "import math;print(math.floor(${s%-*}*30))"); b=$(python3 -c "import math;print(min(5414, math.ceil(${s#*-}*30)))")
  python3 blender/render2.py --out renders/frames_v3 --frames $a-$b --samples 8 --res 720 --skip-existing
done
echo V3DONE
