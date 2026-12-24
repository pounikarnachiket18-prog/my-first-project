#!/bin/bash
# Two workers per shot (even / odd frames); finished frames are skipped, so it can be restarted.
cd "$(dirname "$0")"; O=${OUT:?set OUT}; for s in ${SHOTS:-drone reveal gold}; do for k in 0 1; do python3 film.py $s $O/$s $k -1 2 648 1152 10 2 > $O/$s.$k.log 2>&1 & done; wait; echo "$s $(ls $O/$s | grep -cE '^[0-9]{4}.png$') $(date +%H:%M)"; done
