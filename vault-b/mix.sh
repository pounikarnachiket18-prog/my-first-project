#!/bin/bash
# mix.sh film.mp4 sfx.wav out.mp4 : lays the voice-over on the film; the natural sounds dip under the voice and come up in its pauses
D="$(cd "$(dirname "$0")" && pwd)"
ffmpeg -y -loglevel error -i "$1" -i "$D/audio/voiceover.mp3" -i "$2" -filter_complex "[1:a]aresample=48000,highpass=f=70,acompressor=threshold=-20dB:ratio=2.2:attack=8:release=120,loudnorm=I=-15:TP=-2:LRA=8,aresample=48000,aformat=channel_layouts=stereo,adelay=150|150,apad,atrim=0:80,asplit[v][k];[2:a]volume=-5dB[s];[s][k]sidechaincompress=threshold=0.03:ratio=3.2:attack=25:release=300[d];[v][d]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 224k -t 80 -movflags +faststart "$3"
