#!/bin/bash
# quick look at chosen sheet tiles: prev.sh WHO "tile tile" [scale] [spp]
cd "$(dirname "$0")/../blender"; W=$1; T=$2; $BL -m lib.stage $W 2>&1 | grep -E "Error|SAVED|line" | grep -v -E "Registering|_class|mpfb|addon_utils"
$BL scenes/sheet.py $W ${4:-12} ${T// /,} ${3:-.5} 2>&1 | grep -E "Error|line " | grep -v -E "Registering|_class|mpfb|addon_utils"
cd ../tmp/sheets; n=0; I=; F=; H=; for t in $T; do I="$I -i ${W}_$t.png"; F="$F[$n]scale=-1:600[v$n];"; H="$H[v$n]"; n=$((n+1)); done; ffmpeg -v error -y $I -filter_complex "$F${H}hstack=$n" ../$W.jpg
