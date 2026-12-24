#!/bin/bash
# stills.sh "ids or sets" "at" [res] [spp]  - look frames, two Blenders at a time, one per space-separated group
. ${SP:-/tmp/claude-0/s/538154460200/scratchpad}/env.sh; cd "$(dirname "$0")/../blender"; mkdir -p ../tmp/logs
echo $1 | tr ' ' '\n' | xargs -P 2 -I{} sh -c "$BL scenes/film.py {} --at $2 --res ${3:-270} --spp ${4:-10} $5 > ../tmp/logs/{}.log 2>&1; grep -h -E 'Error|DONE|shots.py' ../tmp/logs/{}.log | tail -4"
