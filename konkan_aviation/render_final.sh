#!/bin/bash
# render_final.sh <python-with-bpy> <range> [<range> ...]   resumes: finished frames are skipped, crashes are retried
cd "$(dirname "$0")"; PY=$1; shift; mkdir -p render/final
for r in "$@"; do for try in 1 2 3 4 5; do THREADS=${THREADS:-2} "$PY" blender/scene.py frames "$PWD/render/final" 720 1280 12 "$r" && break; sleep 5; done; done
