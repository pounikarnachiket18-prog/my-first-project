#!/bin/bash
# v4: reference-angle timeline (anim.py, 3234 frames) with the v3 scene (colours, dashboard props, logo). Resumable.
cd "$(dirname "$0")/.."
OUT=renders/frames_v4
for a in $(seq 0 300 3233); do
  b=$((a+299)); [ $b -gt 3233 ] && b=3233
  python3 blender/render.py --out $OUT --frames $a-$b --samples 8 --res 720 --skip-existing 2>&1 | grep -E "RENDER|DUP|Error|Traceback"
done
echo V4DONE
