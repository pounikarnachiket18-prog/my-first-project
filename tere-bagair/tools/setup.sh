#!/bin/bash
# Rebuild the working environment from nothing: tools/setup.sh /some/work/dir   (needs python3.13, ffmpeg, node)
set -e; W=$(realpath -m "$1"); H=$(cd "$(dirname "$0")/.." && pwd); mkdir -p "$W"; cd "$W"
python3.13 -m venv bl; bl/bin/pip -q install bpy==5.3.1 numpy scipy pillow uharfbuzz fonttools
E="$W/bures/extensions"; mkdir -p "$E/user_default" "$E/.user/user_default/mpfb/data" dl
curl -sSfL -o dl/mpfb.zip https://files.makehumancommunity.org/releases/mpfb-2.0-b2.zip
curl -sSfL -o dl/sys.zip https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip
unzip -qo dl/mpfb.zip -d "$E/user_default"; unzip -qo dl/sys.zip -d "$E/.user/user_default/mpfb/data"
printf 'export BLENDER_USER_RESOURCES=%s/bures\nexport BL=%s/bl/bin/python\nexport SP=%s\n' "$W" "$W" "$W" > env.sh; . ./env.sh
python3 "$H/tools/fetch_assets.py"; $BL "$H/tools/fetch_sculpture.py"; cd "$H/blender"; for c in ISHAAN MEHER; do $BL -m lib.stage $c; done
cd "$H/remotion" && npm install; echo "Copy the song to remotion/public/song.mp3, then: . $W/env.sh"
mkdir -p "$H/assets/sky"; [ -s "$H/assets/sky/moon_1024.jpg" ] || curl -sSL -o "$H/assets/sky/moon_1024.jpg" https://raw.githubusercontent.com/mrdoob/three.js/r160/examples/textures/planets/moon_1024.jpg
(cd "$H/blender"; for n in Arun Dev Bala Tara Leela Gauri; do [ -s "$H/assets/build/crowd_$n.blend" ] || $BL -m lib.crowd $n; done)      # townspeople
$BL "$H/tools/fireworks_audio.py"      # cracker sounds
