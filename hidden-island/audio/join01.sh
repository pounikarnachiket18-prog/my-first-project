# opening + storm: hard cut on the lightning; the opening's last roar rings on under the first seconds of the tornado
cd /tmp/claude-0/s/022058910237/scratchpad; printf "file $PWD/part0.mp4\nfile $PWD/part1.mp4\n" > l2.txt
ffmpeg -y -v error -f concat -safe 0 -i l2.txt -c copy v01.mp4
ffmpeg -y -v error -i p0out.mp4 -i p1out.mp4 -filter_complex "
[0:a]asplit[a][a2];[a]volume=-2.5dB,afade=t=out:st=53.62:d=0.08,apad=whole_dur=99.4[A];
[a2]atrim=52.2:53.7,asetpts=PTS-STARTPTS,aecho=.8:.75:210|430|760|1200:.55|.42|.3|.2,lowpass=f=1600,afade=t=in:d=1.4,afade=t=out:st=1.6:d=1.9,volume=-3dB,adelay=52200:all=1,apad=whole_dur=99.4[T];
[1:a]atrim=7.7,asetpts=PTS-STARTPTS,afade=t=in:d=0.03,volume='pow(10,(3.5*max(0,1-t/9))/20)':eval=frame,adelay=53700:all=1,apad=whole_dur=99.4[B];
[A][T][B]amix=inputs=3:normalize=0,alimiter=limit=.79:level=0:attack=3[m]" -map "[m]" -t 99.4 a01.wav
ffmpeg -y -v error -i v01.mp4 -i a01.wav -map 0:v -map 1:a -vf "fade=t=in:st=0:d=0.6" -c:v libx264 -preset fast -crf 23 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart Hidden_Island_Opening_and_Storm.mp4
