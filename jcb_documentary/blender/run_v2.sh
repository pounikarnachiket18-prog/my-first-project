#!/bin/bash
# renders the v2 film in 600-frame chunks (resumable: --skip-existing)
cd "$(dirname "$0")/.."
for a in $(seq 0 600 5414); do
  b=$((a + 599)); [ $b -gt 5414 ] && b=5414
  python3 blender/render2.py --out renders/frames_v2 --frames $a-$b --samples 8 --res 720 --skip-existing
done
echo ALLDONE
