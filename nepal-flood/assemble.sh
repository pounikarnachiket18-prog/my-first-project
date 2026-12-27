# assemble.sh OUT.mp4 : joins shots 1-12 (frames + sound stems in the scratchpad), grades, muxes
S=/tmp/claude-0/s/242091218956/scratchpad;Q=$S/seqall;rm -rf $Q;mkdir $Q;i=0
add(){ for f in $(seq 0 $2);do ln -s $S/$1/f$(printf %04d $f).png $Q/$(printf %04d $i).png;i=$((i+1));done;}
add k1 105;add k2 119;add k3 109;add k4 134;add k5 179;add k6 95
for d in va vb;do for f in $S/$d/*.png;do ln -s $f $Q/$(printf %04d $i).png;i=$((i+1));done;done
add k8 124;add k9 103;add k13 77;add k10 111;add k11 134;add k12 164;echo frames $i
ffmpeg -v error -y -framerate 30 -i $Q/%04d.png -i $S/a4.wav -i $S/s5.wav -i $S/s6.wav -i $S/av.wav -i $S/s8.wav -i $S/s9.wav -i $S/s13.wav -i $S/s10.wav -i $S/s11.wav -i $S/s12.wav -filter_complex "[0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:.55,curves=r='0/0 .5/.505 1/1':b='0/.01 .5/.495 1/1',eq=saturation=1.24:contrast=1.07:gamma=1.07,vignette=PI/16,noise=alls=3:allf=t,format=yuv420p[v];[1]aresample=48000,atrim=0:15.7[a];[2]atrim=0:6,volume=.9[b];[3]atrim=0:3.2[c];[4]aresample=48000,atrim=0:6.2,volume=.85[d];[5]volume=1.1[e];[7]volume=.9[g];[8]volume=.85[i];[a][b][c][d][e][6][g][i][9][10]concat=n=10:v=0:a=1,alimiter=limit=.8,loudnorm=I=-15:TP=-1.5:LRA=14[o]" -map "[v]" -map "[o]" -ar 48000 -c:v libx264 -crf 24 -preset medium -c:a aac -b:a 192k -shortest -movflags +faststart $1
