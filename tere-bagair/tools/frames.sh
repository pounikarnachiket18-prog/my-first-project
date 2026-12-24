#!/bin/bash
# frames.sh "groups" fps res spp [--mb] - resumable: finished frames are skipped. Groups are shot ids or set names, two run at a time
. ${SP:-/tmp/claude-0/s/538154460200/scratchpad}/env.sh; cd "$(dirname "$0")/../blender"; mkdir -p ../tmp/logs
echo $1 | tr ' ' '\n' | xargs -P 2 -I{} sh -c "$BL scenes/film.py {} --fps $2 --res $3 --spp $4 $5 > ../tmp/logs/f_{}.log 2>&1; echo {}; grep -h -E 'Error|DONE' ../tmp/logs/f_{}.log | tail -2"
