#!/bin/bash
# Two workers per shot (even / odd frames); finished frames are skipped, so it can be restarted.
# Each finished shot is saved to renders/test_shots and pushed, so nothing is lost with the machine.
cd "$(dirname "$0")"; O=${OUT:?set OUT}; R=../renders/test_shots; mkdir -p "$O" $R
declare -A NEED=([drone]=180 [reveal]=118 [gold]=102)
for s in ${SHOTS:-drone reveal gold}; do
  for k in 0 1; do python3 film.py $s "$O/$s" $k -1 2 648 1152 10 2 > "$O/$s.$k.log" 2>&1 & done; wait
  n=$(ls "$O/$s" | grep -cE '^[0-9]{4}\.png$'); echo "$s $n/${NEED[$s]} $(date +%H:%M)"
  [ "$n" -ge "${NEED[$s]}" ] || { echo "$s incomplete"; exit 1; }
  cat "$O/$s"/[0-9][0-9][0-9][0-9].png | ffmpeg -v error -y -f image2pipe -c:v png -framerate 30 -i - -c:v libx264 -crf 10 -preset medium -pix_fmt yuv444p $R/$s.mp4
  git add $R/$s.mp4 && git commit -qm "Golden Anchor: rendered $s shot for the moving test

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_011xbbekPyHHyDpHJvCrgaen" -- $R/$s.mp4 && git push -q origin claude/jolly-rubin-cpfjjw
done
