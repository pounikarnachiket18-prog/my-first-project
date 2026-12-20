#!/bin/bash
# Fetch the CC0 asset data the Blender scenes use (not committed: large binary files).
#  - MakeHuman system assets (skins, hair, eyes, clothes; CC0) and the MPFB data folder (base mesh, targets, rig weights; CC0 data).
#    Only data files are read by blender/lib/mhcore.py; no add-on code is executed.
#  - Poly Haven textures/HDRIs/models (CC0) are fetched by tools/fetch_polyhaven.py.
set -e
cd "$(dirname "$0")/.."
D=assets_ext/mh; mkdir -p $D && cd $D
[ -d sysassets ] || { curl -sSfLO https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip; unzip -q makehuman_system_assets_cc0.zip -d sysassets; rm makehuman_system_assets_cc0.zip; }
[ -d mpfb ] || { curl -sSfLO https://files.makehumancommunity.org/releases/mpfb-2.0.6-rc2.zip; unzip -q mpfb-2.0.6-rc2.zip -d mpfb; rm mpfb-2.0.6-rc2.zip; }
echo ok
