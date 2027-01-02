#!/bin/bash
# resumable full render: finished frames are kept, rerun to continue. Two lanes, since scene sync is single-threaded.
D=$(cd "$(dirname "$0")" && pwd); export D; mkdir -p "$D/../render"
one(){ python3 "$D/render.py" $1 --pct ${PCT:-67} --spp ${SPP:-5} --threads 3 >> "$D/../render/$1.log" 2>&1 && echo "done $1 $(date +%H:%M)" || echo "FAILED $1 $(date +%H:%M)"; }
export -f one
printf "%s\n" ${@:-mk sp sb sq gt s13 sqd s13b gn si1 sn2 sn1 s12 sc s06 sl sd sm s13c s12a s02 s06b s04 s10 s01 s11 s08 s05 s03 s07 s10b s09} | xargs -P 2 -I{} bash -c 'one {}'
