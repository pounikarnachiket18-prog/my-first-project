#!/bin/bash
# Resumable: finished frames are skipped. usage: render_all.sh PCT SPP STEP OUT
cd "$(dirname "$0")"; run() { for s in "$@"; do python3 shots.py $s --pct $PCT --spp $SPP --step $STEP --threads 2 --out "$OUT" 2>&1 | grep --line-buffered -E "BUILD|FRAME|DONE|Error|line [0-9]" | grep --line-buffered -v WARN >> "$OUT/$s.log"; done; }
export PCT=$1 SPP=$2 STEP=$3 OUT=$4; mkdir -p "$OUT"
run s01b s03 s08 s11 s01a & run s07 s10a s10b s04 s05 s06 s02 & wait; echo ALL DONE
