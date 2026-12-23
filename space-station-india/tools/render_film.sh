#!/bin/bash
# resumable full-quality render. usage: render_film.sh <lane>   lanes: city | space | city2   (one city + one space fit in 15 GB; run city2 after space)
cd "$(dirname "$0")/../blender"; L=/home/user/data/film; mkdir -p $L
case $1 in
 city) export BIAS=3; J="pitch:8:half stadium:8:half crash:9:half flee:10:half";;
 city2) export BIAS=3; J="match:10:half pune:10:half delhi:10:half zeromile:10:half night:12:half";;
 space) export NS=1 PB=2; J="strike:10:half breakup:10:half reentry:10:half dock:10:half hero:10:half fanout:10:half plumes:10:half deorbit:10:half nemo:10:half";;
esac
for j in $J; do IFS=: read s n f <<< "$j"; for try in 1 2; do /root/bpyenv/bin/python film.py $s 720 $n $f >> $L/$s.log 2>&1 && break; done; done; echo "LANE $1 DONE" >> $L/lanes.log
