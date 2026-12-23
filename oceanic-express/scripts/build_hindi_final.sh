cd /home/user/my-first-project/oceanic-express; S=/tmp/claude-0/s/074940700603/scratchpad; A=renders/frames
until grep -q INTDONE $S/reint.log; do sleep 3; done
python3 scripts/interpolate.py $A/final $A/interp 881 945 s05
mkdir -p $A/interp/s01a; for s in s01a s05; do for f in $A/final/$s/f_*.jpg; do ln -sfn "$PWD/$f" $A/interp/$s/; done; done
rm -f remotion/public/plates/p_*.jpg; python3 scripts/assemble.py $A/interp remotion/public/plates 1080 1920 || exit 1
R(){ (cd remotion; npx remotion render src/index.ts Film $S/v2/$1.mp4 --props='{"lang":"hi"}' --muted --frames=$2 --crf 20 --browser-executable=/opt/pw-browsers/chromium --concurrency $3 2>&1 | tail -1); }
R p2 148-945 3; R p4 1035-2135 3
until [ $(ls $S/lowq/s01a/f_*.jpg | wc -l) -ge 28 ] && [ $(ls $S/lowq/s05/f_*.jpg | wc -l) -ge 46 ]; do sleep 3; done; sleep 2
for s in s01a s05; do for f in $S/lowq/$s/f_*.jpg; do ln -sfn $f $A/interp/$s/; done; done
python3 -c "
import sys; sys.argv=['a','$A/interp','remotion/public/plates','1080','1920']; sys.path.insert(0,'scripts'); import assemble as A
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as e: list(e.map(A.one,[*range(96,148),*range(940,1035)]))"
R p1 0-147 4; R p3 946-1034 4
cd $S/v2; printf 'file p1.mp4\nfile p2.mp4\nfile p3.mp4\nfile p4.mp4\n' > l; ffmpeg -v error -y -f concat -i l -i /home/user/my-first-project/oceanic-express/reference/hindi_fitted.m4a -map 0:v -map 1:a -c copy -movflags +faststart oceanic_express_hindi_final.mp4; echo V2DONE
