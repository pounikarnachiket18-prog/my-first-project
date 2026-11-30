#!/bin/bash
S=$1; cd $S
MI="minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=fdiff"
run(){ ffmpeg -v error -y -i src/input.mp4 -an -vf "trim=start_frame=$1:end_frame=$2,setpts=PTS-STARTPTS,$MI" -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p src/i60_$3.mp4; }
run 0 397 0 & run 397 761 1 & run 761 1212 2 & run 1212 1497 3 & wait
printf "file 'i60_0.mp4'\nfile 'i60_1.mp4'\nfile 'i60_2.mp4'\nfile 'i60_3.mp4'\n" > src/i60.txt
ffmpeg -v error -y -f concat -safe 0 -i src/i60.txt -c copy src/src60.mp4 && echo DONE
