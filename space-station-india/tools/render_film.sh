#!/bin/bash
# resumable full-quality render. usage: render_film.sh <lane>   lanes: city | space   (one of each fits in 15 GB)
cd "$(dirname "$0")/../blender"; L=/home/user/data/film; mkdir -p $L
case $1 in
 city) export BIAS=3; J="match:8:half stadium:8:half crash:9:half flee:10:half sealink:10:half marine:10:half pune:10:half delhi:10:half zeromile:10:half hook:12:half fall:9: ride:9: dash:9: turf:9: run:9: scale:10:half night:12:half";;
 space) export NS=1 PB=2; J="strike:10:half asteroid:12:half breakup:10:half hero:10:half dock:10:half reentry:10:half fanout:10:half plumes:12:half rewind:10:half skylab:10:half outback:14:half roof:20:half nemo:10:half deorbit:10:half";;
esac
for j in $J; do IFS=: read s n f <<< "$j"; for try in 1 2; do /root/bpyenv/bin/python film.py $s 720 $n $f >> $L/$s.log 2>&1 && break; done; done; echo "LANE $1 DONE" >> $L/lanes.log
