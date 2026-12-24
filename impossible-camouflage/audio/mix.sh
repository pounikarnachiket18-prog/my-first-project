#!/bin/bash
# voice + ducked score + effects -> 48 kHz stereo master at -14 LUFS. usage: mix.sh tmpdir out.wav
cd "$(dirname "$0")"; T=$1; read GA GAP END < <(cd ../edit; python3 -c "from timeline import *; print(GAP_AT,GAP,END)")
[ -f $T/score.wav ] || python3 score.py $T/score.wav; python3 sfx.py $T/sfx.wav
ffmpeg -v error -y -i vo/voiceover_hinglish.mp3 -filter_complex "[0]aresample=48000,asplit[a][b];[a]atrim=0:$GA,afade=t=out:st=$(python3 -c "print($GA-.03)"):d=0.03,apad=pad_dur=$GAP[x];[b]atrim=$GA,asetpts=PTS-STARTPTS,afade=t=in:d=0.03[y];[x][y]concat=n=2:v=0:a=1,highpass=f=70,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3400:t=q:w=1.1:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=140:makeup=1.5,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000,apad=whole_dur=$END,atrim=0:$END" -ac 2 $T/vo.wav
ffmpeg -v error -y -i $T/vo.wav -i $T/score.wav -i $T/sfx.wav -filter_complex "[0]asplit=3[v][k1][k2];[1]aresample=48000,atrim=0:$END,afade=t=out:st=$(python3 -c "print($END-1.0)"):d=1.0,volume=6dB,equalizer=f=2600:t=q:w=.8:g=-2.5[m];[m][k1]sidechaincompress=threshold=0.03:ratio=3.2:attack=60:release=420[md];[2]volume=3dB[s];[s][k2]sidechaincompress=threshold=.04:ratio=2:attack=30:release=250[sd];[v][md][sd]amix=inputs=3:normalize=0,alimiter=limit=.85:level=0" $T/premix.wav
I=$(ffmpeg -hide_banner -i $T/premix.wav -af ebur128 -f null - 2>&1 | grep " I:" | tail -1 | awk '{print $2}')
ffmpeg -v error -y -i $T/premix.wav -af "volume=$(python3 -c "print(-14-($I))")dB,aresample=192000,alimiter=limit=.84:level=0:attack=3:release=60,aresample=48000" -c:a pcm_s24le $2
ffmpeg -hide_banner -i $2 -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|LRA:|Peak"
