#!/bin/bash
# Full-quality approval stills (1080x1920). usage: render_approval.sh workdir
cd "$(dirname "$0")"; W=$1; O=../../renders/tests; mkdir -p $O
python3 shot_A.py $W/shot_A 100 72 --save && python3 comp_yard.py $W/shot_A $O/shot_A_hero_tram.png 1.1
[ -n "$SKIP_B" ] || python3 shot_B_C.py B $W/shot_B 100 56 --save && python3 comp_water.py $W/shot_B $O/shot_B_riverbed.png 1.15
python3 shot_B_C.py C $W/shot_C 100 56 --save && python3 comp_water.py $W/shot_C $O/shot_C_submerged_tram.png 1.2
