#!/bin/bash
# usage: preview.sh "0.0,0.5,1.0" shots...   -> contact sheet (each run writes to its own new folder)
D=$(cd "$(dirname "$0")" && pwd); F=$1; shift
O=/tmp/claude-0/s/842360607559/scratchpad/pv/$(date +%H%M%S); mkdir -p "$O"; export D F O
one(){ timeout 560 python3 "$D/render.py" "$1" --frames "$F" --pct 34 --spp 5 --out "$O/$1" --threads 2 > "$O/$1.log" 2>&1; echo "== $1"; grep -E '^build|Error|^  File|^bus at|^gali at' "$O/$1.log" | tail -5; grep -E '^s[0-9]+b? [0-9]+ ' "$O/$1.log" | tail -3; }
export -f one
printf "%s\n" "$@" | xargs -P 2 -I{} bash -c 'one {}'
python3 "$D/sheet.py" "$O" "$@"
