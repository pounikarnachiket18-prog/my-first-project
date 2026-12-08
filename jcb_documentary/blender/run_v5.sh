#!/bin/bash
# v5 = shot-for-shot reference remake (JCB yellow). Resumable: skips frames already on disk.
cd "$(dirname "$0")/.."
OUT=renders/frames_v5; mkdir -p $OUT
export JCB_V5=1
for a in $(seq 0 300 3177); do
  b=$((a + 299)); [ $b -gt 3177 ] && b=3177
  python3 blender/render.py --out $OUT --frames $a-$b --samples 6 --res 720 --skip-existing
done
echo V5DONE
touch renders/V5DONE
