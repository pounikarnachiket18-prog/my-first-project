#!/bin/bash
# Full-resolution final render of every shot, resumable (finished frames are skipped).
# Shots changed after the preview go last so they can still be adjusted while the rest renders.
#   setsid nohup bash tools/render_final.sh > renders/final.log 2>&1 &
cd "$(dirname "$0")/.."
PY=${BPY:-/tmp/claude-0/s/897538088339/scratchpad/bpyenv/bin/python}
ORDER=${ORDER:-"S01 S02 S03 S04 S05 S06 S07 S10 S11 S12 S14 S08 S09 S13 S15"}
for s in $ORDER; do
  echo "=== $s $(date -u +%H:%M:%S)"
  "$PY" blender/scenes/render_shot.py "$s" --scale 1.0 --samples ${SAMPLES:-12} --tag final --step 1 2>&1 | grep -E "BUILT|FRAME|DONE|Error|Traceback" --line-buffered
done
echo "=== ALL DONE $(date -u +%H:%M:%S)"
