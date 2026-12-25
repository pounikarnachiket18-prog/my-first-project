#!/bin/bash
# merge.sh <storm.mp4> <island.mp4> <out.mp4>: the storm goes to black, its roar echoes away under .8 s of darkness, and the fog comes up
A=$1; B=$2; D=$(ffprobe -v error -select_streams v -show_entries stream=duration -of csv=p=0 "$A"); N=$(ffprobe -v error -select_streams v -show_entries stream=duration -of csv=p=0 "$B"); G=0.8
E=$(python3 -c "print($D-.6)"); T=$(python3 -c "print($D-2.2)"); I=$(python3 -c "print(int(($D+$G)*1000))"); L=$(python3 -c "print(int(($D-.75)*1000))"); X=$(python3 -c "print($D+$G+$N)")
ffmpeg -y -v error -i "$A" -i "$B" -filter_complex "
[0:v]fade=t=out:st=$E:d=0.6,tpad=stop_duration=$G:stop_mode=add:color=black,setsar=1,format=yuv420p[a];[1:v]fade=t=in:st=0:d=1.1,setsar=1,format=yuv420p[b];[a][b]concat=n=2:v=1:a=0[v];
[0:a]apad=whole_dur=$X[s];[0:a]atrim=$T:$(python3 -c "print($D-.4)"),asetpts=PTS-STARTPTS,lowpass=f=620,lowpass=f=900,aecho=.8:.75:190|410|730:.5|.38|.26,afade=t=in:d=0.5,afade=t=out:st=0.9:d=1.8,adelay=$L:all=1,volume=.75,apad=whole_dur=$X[e];
[1:a]adelay=$I:all=1[i];[s][e][i]amix=inputs=3:normalize=0,alimiter=limit=.84:level=0[m]" -map "[v]" -map "[m]" -t $X -c:v libx264 -crf 18 -preset fast -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart "$3"
