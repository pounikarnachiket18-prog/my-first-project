#!/bin/bash
# Restartable: finished frames in frames/<scene> are skipped.
cd "$(dirname "$0")/.."
for s in ${@:-s1 s2 s3 s10 s5 s7b s7 s8 s6 s4}; do python3 blender/run.py $s --spp 6 2>&1 | grep --line-buffered -E "FRAME|Error|line [0-9]" >> frames/render.log; done; echo ALLDONE >> frames/render.log
