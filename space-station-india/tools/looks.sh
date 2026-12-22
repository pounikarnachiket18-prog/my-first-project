#!/bin/bash
# usage: looks.sh W SPP name... (serial: each city needs ~5 GB while building)
cd "$(dirname "$0")/../blender"; W=$1; SPP=$2; shift 2; S=${OUT:-/tmp/claude-0/s/759208119143/scratchpad}
for k in "$@"; do rm -f $S/$k.png; timeout 170 /root/bpyenv/bin/python look_city.py $k $S/$k.png $W $SPP > $S/$k.log 2>&1; grep -E 'RENDER|Error|, line [0-9]+|BUILDINGS|PALMS' $S/$k.log | grep -v CUEW| tail -5; done
/root/bpyenv/bin/python - "$S" "$@" <<'P'
import cv2,numpy as np,sys
S=sys.argv[1]; I=[cv2.imread(f"{S}/{n}.png") for n in sys.argv[2:]]; cv2.imwrite(S+"/a.png",np.hstack([cv2.resize(i,(540,960)) for i in I if i is not None]))
P
