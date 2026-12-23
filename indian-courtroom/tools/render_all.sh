#!/bin/bash
# Renders everything still missing, in order. Safe to stop and start again: finished frames are kept.
cd "$(dirname "$0")/../blender"; mkdir -p ../tmp/logs
exec 9>../tmp/render.lock; flock -n 9 || { echo "already running"; exit 0; }
r() { python3 -u scenes/film.py "$@" >> ../tmp/logs/$1.log 2>&1 || echo "FAILED $1" >> ../tmp/logs/failed.txt; }
for f in fw02 fw08 fh08 fw10 fj11 fw21 fh21; do r $f 1 999 100 8; python3 ../tools/feed_ui.py $f; done
for s in ${SHOTS:-S02 S08 S10 S11 S21 S20 S22 S23 S24 S25 S09 S14 S12 S19 S18 S03 S04 S05 S01 S06 S07 fam S13 S15 S16 S17 S26 S27}; do r $s 1 999 $([ $s = fam ] && echo 100 || echo 66.667) 8; echo "$(date +%T) $s done" >> ../tmp/logs/progress.txt; done
