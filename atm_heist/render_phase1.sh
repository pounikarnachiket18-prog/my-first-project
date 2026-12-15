#!/usr/bin/env bash
# Render Phase 1 frames then encode the MP4 + continuity still.
set -e
cd "$(dirname "$0")"
PY=${BLENDER_PY:-python}
OUT=${OUT:-renders/phase1}
$PY phase1.py --frames ${FRAMES:-1-180} --out "$OUT"
