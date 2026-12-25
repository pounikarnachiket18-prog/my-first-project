#!/bin/bash
# final.sh: every final frame (720x1280, 15 fps, 4 spare frames past each cut), two Blenders at a time. Safe to stop and start again: finished frames are kept
. ${SP:-/tmp/claude-0/s/538154460200/scratchpad}/env.sh; cd "$(dirname "$0")/../blender"; L=../tmp/logs/final; mkdir -p $L
Q="S00,S25,S39,S41 S01,S02,S03,S04,S05,S06 S07,S08,S09,S10,S11 S50,S51,S63,S71 S12,S13,S14,S15,S16 S64,S65,S66,S69 S17,S18,S19,S20 S53,S55,S67,S70 S42,S43,S44,S45 S49,S62 S23,S24,S47,S48,S54 S52,S59,S60 S26,S27,S28,S29,S46 S68,S72 S21,S22 S30,S33 S58"
for pass in 1 2 3; do echo "PASS $pass $(date +%F_%T)"
echo $Q | tr ' ' '\n' | xargs -P 2 -I{} sh -c "$BL scenes/film.py {} --fps 15 --res 720 --spp 16 --fast --pad 4 >> $L/{}.log 2>&1; echo \"END {} \$? \$(date +%T)\""; done; echo ALLDONE
