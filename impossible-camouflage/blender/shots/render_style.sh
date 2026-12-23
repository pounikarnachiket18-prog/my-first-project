#!/bin/bash
# Renders the six approval frames, two at a time (2 threads each), then grades them.
cd "$(dirname "$0")/.."; OUT=../renders/style; RAW=${RAW:-/tmp/ic_raw}; mkdir -p $RAW
one(){ s=$SECONDS; python3 shots/style.py $1 $RAW/$1.png 1080 1920 ${SPP:-32} 2 > $RAW/$1.log 2>&1; ffmpeg -v error -y -i $RAW/$1.png -vf "eq=saturation=1.18:contrast=1.07:gamma=1.0,unsharp=5:5:0.4" $OUT/$1.png; echo "$1 $((SECONDS-s))s"; }
export -f one; export RAW OUT SPP
printf '%s\n' ${@:-captain sailors ship japan island camo} | xargs -P2 -I{} bash -c 'one {}'
