#!/usr/bin/env bash
# Fetch the CC0 MakeHuman base mesh, default rig, weights and age/gender/weight targets.
# All of these assets were released by the MakeHuman project as CC0 (September 2020).
set -euo pipefail
cd "$(dirname "$0")/.."
D=assets/mh; mkdir -p "$D"
R=https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data
get(){ [ -s "$D/$2" ] || curl -sSfL -o "$D/$2" "$R/$1"; }
get 3dobjs/base.obj base.obj
get rigs/default.mhskel default.mhskel
get rigs/default_weights.mhw default_weights.mhw
for race in african asian caucasian; do for g in female male; do for a in young old; do
  get targets/macrodetails/$race-$g-$a.target $race-$g-$a.target; done; done; done
for t in universal-female-old-averagemuscle-maxweight universal-male-old-averagemuscle-minweight \
         universal-male-young-averagemuscle-minweight universal-male-young-maxmuscle-averageweight \
         universal-female-young-averagemuscle-maxweight universal-male-old-averagemuscle-maxweight; do
  get targets/macrodetails/$t.target $t.target; done
echo "MakeHuman assets in $D:"; ls "$D" | wc -l
