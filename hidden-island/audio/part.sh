# part.sh <n> shot:look ...    finished shots -> graded 1080p clips -> one silent part. a shot that is not complete stops it
S=/tmp/claude-0/s/022058910237/scratchpad; cd /home/user/my-first-project/hidden-island; P=part$1; shift; mkdir -p $S/clip $S/grade; PY=$S/bl/bin/python
one(){ s=${1%:*}; k=${1#*:}; n=$(cat $S/open.txt $S/storm.txt $S/rest.txt | tr ' ' '\n' | grep ":$s:" | cut -d: -f3); [ -s $S/clip/$s.mp4 ] && return
 g=$S/grade/$s; mkdir -p $g
 if [ $k = plain ]; then [ $(ls $S/wide/$s | grep -c "^[0-9]*.png$") = $n ] || { echo "$s not complete"; return; }; ffmpeg -y -v error -i $S/wide/$s/%04d.png -start_number 0 -vf "scale=1920:1080:flags=lanczos,unsharp=5:5:.45:3:3:0" $g/%04d.png
 else [ $(ls $S/wide/$s | grep -c "^[0-9]*.exr$") = $n ] || { echo "$s not complete"; return; }; $PY blender/isl/finish.py $S/wide/$s $g $k 1920x1080 >/dev/null; fi
 grep "^$s|" $S/log.txt | while IFS='|' read _ a b t; do $PY blender/isl/logline.py $g $S/fonts/ha.ttf $a $b "$t"; done
 nice ffmpeg -y -v error -framerate 30 -start_number 0 -i $g/%04d.png -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p $S/clip/$s.tmp.mp4 && mv $S/clip/$s.tmp.mp4 $S/clip/$s.mp4 && echo "$s ok" && rm -rf $g; }
export -f one; export S PY; printf '%s\n' "$@" | xargs -P4 -I{} bash -c 'one {}'
for a in "$@"; do echo "file $S/clip/${a%:*}.mp4"; done > $S/$P.txt; for a in "$@"; do [ -s $S/clip/${a%:*}.mp4 ] || exit 1; done
ffmpeg -y -v error -f concat -safe 0 -i $S/$P.txt -c copy $S/$P.mp4 && ffprobe -v error -show_entries stream=width,height,nb_frames,duration -of csv=p=0 $S/$P.mp4
