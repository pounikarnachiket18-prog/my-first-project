#!/bin/bash
# Renders the new shots of the stories cut (about 2 h on 4 cores). Safe to stop and start again: finished frames are kept.
cd "$(dirname "$0")/../blender"; mkdir -p ../tmp/logs; exec 9>../tmp/render.lock; flock -n 9 || { echo "already running"; exit 0; }
for s in ${SHOTS:-N23 SAFE HOOK ARREST N24 N03}; do python3 -u scenes/story.py $s 1 999 66.667 8 >> ../tmp/logs/$s.log 2>&1 || echo "FAILED $s"; echo "$(date +%T) $s done"; done
