cd /home/user/my-first-project/oceanic-express; S=/tmp/claude-0/s/074940700603/scratchpad; A=$PWD/renders/frames
until grep -q MASKSDONE $S/masks.log; do sleep 3; done
rm -rf $A/src_all $A/branded $A/interp_b; mkdir -p $A/src_all $A/interp_b
for s in s00a s00b s01a s01b s03 s04 s05 s06 s07 s08 s11; do mkdir -p $A/src_all/$s; ln -s $A/final/$s/f_?????.jpg $A/src_all/$s/; [ -d $S/lowq/$s ] && for f in $S/lowq/$s/f_*.jpg; do q=$A/src_all/$s/${f##*/}; [ -e $q ] || ln -s $f $q; done; done
python3 scripts/brand_comp.py $A/src_all $A/signs $A/branded s00a s00b s01a s01b s03 s04 s05 s06 s07 s08 s11 || exit 1
for x in "0 51 s00a" "52 95 s00b" "96 151 s01a" "96 351 s01b" "540 688 s03" "689 880 s04" "881 1036 s05" "1035 1262 s06" "1226 1576 s07" "1577 1869 s08" "2062 2135 s11"; do set -- $x; python3 scripts/interpolate.py $A/branded $A/interp_b $1 $2 $3 || exit 1; done
for s in s02 s10a s10b; do cp -r $A/interp/$s $A/interp_b/$s; done
rm -f remotion/public/plates/p_*.jpg; python3 scripts/assemble.py $A/interp_b remotion/public/plates 1080 1920 || exit 1
cd remotion; npx remotion render src/index.ts Film $S/v3/pic.mp4 --props='{"lang":"hi"}' --muted --crf 20 --browser-executable=/opt/pw-browsers/chromium --concurrency 4 2>&1 | tail -1
cd $S/v3; ffmpeg -v error -y -i pic.mp4 -i /home/user/my-first-project/oceanic-express/reference/hindi_fitted.m4a -map 0:v -map 1:a -c copy -movflags +faststart oceanic_express_hindi_justknowit.mp4 && echo V3DONE
