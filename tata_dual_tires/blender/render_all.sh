#!/bin/bash
# Full-quality render of every shot (720x1280, upscaled to 1080x1920 in compositing).
cd "$(dirname "$0")"
for s in ${SHOTS:-A B C D E F G}; do
  /home/user/bpyenv/bin/python shots.py --shot $s --res 720x1280 --samples ${SAMPLES:-10} --out ../renders/$s 2>&1 | grep --line-buffered -E "^FRAME|Traceback|Error:" 
done
echo ALL_DONE
