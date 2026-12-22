#!/bin/bash
# resumable full-quality render. usage: render_film.sh <lane>   lanes: city | space   (one of each fits in 15 GB)
cd "$(dirname "$0")/../blender"; L=/home/user/data/film; mkdir -p $L
case $1 in
 city) J="stadium:18: marine:18: sealink:18: match:18: pune:18: delhi:18: river:18: zeromile:18: deeksha:18: night:24:half";;
 space) J="strike:20: breakup:20: reentry:20: dock:20:half hero:20:half fanout:20: plumes:20:half deorbit:20:half nemo:20:half";;
esac
for j in $J; do IFS=: read s n f <<< "$j"; for try in 1 2; do /root/bpyenv/bin/python film.py $s 720 $n $f >> $L/$s.log 2>&1 && break; done; done; echo "LANE $1 DONE" >> $L/lanes.log
