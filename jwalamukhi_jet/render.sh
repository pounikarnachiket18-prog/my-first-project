#!/bin/bash
# Renders every shot, resumable. usage: render.sh <scratchpad>   raw frames -> raw/, finished frames -> done/
S=$1; cd "$(dirname "$0")"; export MTN=$S/sim/mtn.npz; rm -f $S/raw/END
(until NUMBA_NUM_THREADS=2 $S/wenv/bin/python sim/seq.py $S/raw $S/done $S/sim/p2 all .55 wait; do sleep 2; done) >> $S/seq.log 2>&1 &
Q=$!
$S/bpyenv/bin/python -u blender/film.py $S/raw all 720 1280 7 2 4 2>&1 | grep -E "Error|line [0-9]+, in|set up|^[a-z]+ [0-9]+ " | grep -v CUEW >> $S/film.log && touch $S/raw/END
wait $Q; echo "raw $(ls $S/raw/*.json | wc -l) done $(ls $S/done/*.png | wc -l)"
