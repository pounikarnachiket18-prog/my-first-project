#!/bin/bash
# Full HD final, resumable (finished frames are skipped). Pass 1 renders every 2nd frame of the whole film, pass 2 fills in the rest.
cd "$(dirname "$0")"; OUT=${1:-$PWD/../../renders/frames/final}; mkdir -p "$OUT"
exec 9>"$OUT/.lock"; flock -n 9 || { echo "already running"; exit 1; }
run() { for s in "$@"; do python3 shots.py $s --pct 150 --spp 6 --step $STEP --threads 2 --out "$OUT" 2>&1 | grep --line-buffered -E "BUILD|FRAME|DONE|Error|line [0-9]" | grep --line-buffered -v WARN >> "$OUT/$s.log"; done; }
for STEP in 2 1; do run s00a s00b s01a s01b s03 s08 s11 & run s07 s10a s10b s06 s04 s02 s05 & wait %1 %2; echo "PASS step $STEP DONE"; done
