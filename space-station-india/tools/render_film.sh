#!/bin/bash
# resumable full-quality render. usage: render_film.sh <lane>   lanes: city | space   (one of each fits in 15 GB)
cd "$(dirname "$0")/../blender"; L=/home/user/data/film; mkdir -p $L
case $1 in
 city) J="stadium:10: marine:10:half sealink:10:half match:10:half pune:10:half delhi:10:half river:10:half zeromile:10:half deeksha:10:half night:14:half";;
 space) J="strike:10: breakup:10: reentry:10: dock:10:half hero:10:half fanout:10:half plumes:10:half deorbit:10:half nemo:10:half";;
esac
for j in $J; do IFS=: read s n f <<< "$j"; for try in 1 2; do /root/bpyenv/bin/python film.py $s 720 $n $f >> $L/$s.log 2>&1 && break; done; done; echo "LANE $1 DONE" >> $L/lanes.log
