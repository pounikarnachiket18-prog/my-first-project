#!/bin/sh
# CC0 data of the MakeHuman community: body, targets, rig, skins, hair -> $MHD
set -e; B=https://files.makehumancommunity.org; mkdir -p "$MHD"; cd "$MHD"
curl -fsSL -o mpfb.zip $B/plugins/mpfb2-latest.zip; mkdir -p mpfb; (cd mpfb; unzip -qo ../mpfb.zip)
curl -fsSL -o sys.zip $B/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip; mkdir -p sys; (cd sys; unzip -qo ../sys.zip)
for p in skins01 hair01; do curl -fsSL -o $p.zip $B/asset_packs/$p/${p}_cc0.zip; mkdir -p $p; (cd $p; unzip -qo ../$p.zip); done
