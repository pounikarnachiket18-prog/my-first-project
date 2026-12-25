#!/bin/bash
# Renders every scene, two workers each (even / odd frames). Finished scenes (renders/scenes/*.mp4) and finished frames are skipped, so it can be restarted at any time.
cd "$(dirname "$0")"; O=${OUT:?set OUT}; R=../renders/scenes; mkdir -p "$O" $R
for a in hook:168 empty:126 galley:147 sit:144 spot:72 reveal:70 gold:102 how1:72 how2:81 how3:69 how4:75 caught:150 finale:162 shout:102 lock:78 goldbox:114 pocket:87 sail:132 water:144 search1:60 search2:60 search3:60 ask:90 says1:69 says2:69 says3:120 soup:117 run:81; do
  s=${a%%:*}; N=${a##*:}; [ -s $R/$s.mp4 ] && continue
  for k in 0 1; do ALL=1 python3 scenes.py $s "$O/$s" $k $N 2 648 1152 10 2 > "$O/$s.$k.log" 2>&1 & done; wait
  n=$(ls "$O/$s" | grep -cE '^[0-9]{4}\.png$'); echo "$s $n/$N $(date +%H:%M)"; [ "$n" -ge "$N" ] || { echo "$s incomplete"; continue; }
  cat "$O/$s"/[0-9][0-9][0-9][0-9].png | ffmpeg -v error -y -f image2pipe -c:v png -framerate 30 -i - -c:v libx264 -crf 10 -preset medium -pix_fmt yuv444p $R/$s.mp4
  git add $R/$s.mp4 && git commit -qm "Golden Anchor: rendered scene $s

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_011xbbekPyHHyDpHJvCrgaen" -- $R/$s.mp4 && git push -q origin claude/jolly-rubin-cpfjjw
done
