#!/bin/bash
# Full HD final, resumable (finished frames are skipped). New York first, then the whole film at every 4th, every 2nd and finally every frame.
cd "$(dirname "$0")"; OUT=${1:-$PWD/../../renders/frames/final}; mkdir -p "$OUT"
exec 9>"$OUT/.lock"; flock -n 9 || { echo "already running"; exit 1; }
run() { for s in "$@"; do python3 shots.py $s --pct 150 --spp 6 --step $STEP --threads 2 --out "$OUT" 9>&- 2>&1 | grep --line-buffered -E "BUILD|FRAME|DONE|Error|line [0-9]" | grep --line-buffered -v WARN >> "$OUT/$s.log"; done; }
STEP=2; run s00a & run s00b & wait %1 %2; echo "NEW YORK DONE"
# earliest complete film: the slow seabed shot every 8th frame, the barge shot every 4th
{ STEP=8; run s02; } & { STEP=4; run s05; } & wait; echo "EARLY FILM READY"
for STEP in 4 2 1; do
# s01a and s05 move too fast for flow interpolation, so the first pass renders them twice as densely
 { run s00a s01a s01b s03 s08 s11 s04 s05; [ $STEP = 4 ] && { STEP=2; run s05; }; } & { run s00b s07 s10a s10b s06 s02; [ $STEP = 4 ] && { STEP=2; run s01a; }; } & wait; echo "PASS step $STEP DONE"; done
