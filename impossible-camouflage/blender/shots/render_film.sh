#!/bin/bash
# Resumable film render: two shots at a time; each finished shot is encoded, committed and pushed. Env FR = frames folder.
cd "$(dirname "$0")/.."; export FR=${FR:-/tmp/ic_film}; OUT=../renders/shots; mkdir -p $FR $OUT
one(){ s=$1; n=$2; [ -f ../renders/shots/$s.mp4 ] && return; python3 shots/film.py $s $FR/$s 0 -1 1 648 1152 5 2 >> $FR/$s.log 2>&1
 c=$(ls $FR/$s | grep -cE '^[0-9]{4}\.png$'); [ "$c" = "$n" ] || { echo "$s incomplete $c/$n"; return; }
 ffmpeg -v error -y -framerate 30 -i $FR/$s/%04d.png -c:v libx264 -crf 12 -preset medium -pix_fmt yuv420p $FR/$s.tmp.mp4 && mv $FR/$s.tmp.mp4 ../renders/shots/$s.mp4 && echo "$s done $(date +%H:%M)"
 flock $FR/git.lock bash -c "git add ../renders/shots/$s.mp4 && git commit -qm 'Render shot $s

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_011xbbekPyHHyDpHJvCrgaen' -- ../renders/shots/$s.mp4 && git push -q origin claude/jolly-rubin-cpfjjw" >> $FR/git.log 2>&1; }
export -f one; python3 shots/film.py list | xargs -P2 -L1 bash -c 'one $0 $1'
