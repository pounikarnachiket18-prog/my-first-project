#!/bin/bash
# full.sh <storm> <island> <forest> <hut> <out.mp4>: whole film in one encode. storm -> .8 s of black with its echo -> island ~ forest ~ hut (.8 s dissolves)
# GI GF GH = level of island, forest, hut in dB
A=$1; B=$2; C=$3; D=$4; d(){ ffprobe -v error -select_streams v -show_entries stream=duration -of csv=p=0 "$1"; }
read E T I L X O1 O2 Z DA < <(python3 -c "
a,b,c,h=$(d "$A"),$(d "$B"),$(d "$C"),$(d "$D"); g=x=.8; s=a+g; o1=s+b-x; o2=o1+c-x; e=o2+h
print(a-.6,a-2.2,int(s*1000),int((a-.75)*1000),e,round(o1,4),round(o2,4),s,a-.4)")
ffmpeg -y -v error -i "$A" -i "$B" -i "$C" -i "$D" -filter_complex "
[0:v]fade=t=in:st=0:d=0.6,fade=t=out:st=$E:d=0.6,tpad=stop_duration=0.8:stop_mode=add:color=black,setsar=1,fps=30,format=yuv420p[a];
[1:v]fade=t=in:st=0:d=1.1,setsar=1,fps=30,format=yuv420p[b];[a][b]concat=n=2:v=1:a=0,settb=1/30[ab];
[2:v]setsar=1,fps=30,format=yuv420p,settb=1/30[c];[3:v]setsar=1,fps=30,format=yuv420p,settb=1/30[h];
[ab][c]xfade=transition=fade:duration=0.8:offset=$O1[abc];[abc][h]xfade=transition=fade:duration=0.8:offset=$O2[v];
[0:a]asplit[s0][s1];[s0]apad=whole_dur=$X[s];
[s1]atrim=$T:$DA,asetpts=PTS-STARTPTS,lowpass=f=620,lowpass=f=900,aecho=.8:.75:190|410|730:.5|.38|.26,afade=t=in:d=0.5,afade=t=out:st=0.9:d=1.8,adelay=$L:all=1,volume=.75,apad=whole_dur=$X[e];
[1:a]volume=${GI:-0}dB[i1];[2:a]volume=${GF:-0}dB[i2];[3:a]volume=${GH:-0}dB[i3];[i1][i2]acrossfade=d=0.8[i12];[i12][i3]acrossfade=d=0.8,adelay=$I:all=1,apad=whole_dur=$X[i];
[s][e][i]amix=inputs=3:normalize=0,alimiter=limit=.84:level=0[m]" -map "[v]" -map "[m]" -t $X -c:v libx264 -crf ${CRF:-23} -preset ${PRE:-fast} -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart "$5"
