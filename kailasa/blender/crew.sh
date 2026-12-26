#!/bin/sh
# precompute every figure of the film into $KCACHE: crew.sh PART(0-3)
P=${PY:-python3}; k=$1; c() { $P cast.py "$@"; }
case $k in 3) c "queen()" "ravana()";; esac
$P - $k <<'X' > /tmp/crew$k.txt
import sys; k = int(sys.argv[1]); print('\n'.join([f'mason({i},{k},{l})' for l in (False, True) for i in range(10)] + [f'carrier({i},{k},{l})' for l in (True, False) for i in range(12)] + ([f'queen({i})' for i in range(1, 8)] if k == 3 else [])))
X
set --; while read -r l; do set -- "$@" "$l"; done < /tmp/crew$k.txt; c "$@"; rm /tmp/crew$k.txt
