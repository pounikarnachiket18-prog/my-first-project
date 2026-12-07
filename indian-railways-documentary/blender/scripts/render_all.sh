#!/usr/bin/env bash
# Render Blender shots. Usage: ./render_all.sh <pct> <samples> <outdir-name> [step] ["shot list"] [threads]
#   preview: ./render_all.sh 30 10 renders_preview      final: ./render_all.sh 55 20 renders
set -e
cd "$(dirname "$0")"
PCT=${1:-30}; SAMPLES=${2:-10}; OUT=${3:-renders_preview}; STEP=${4:-1}; SHOTS=${5:-"sh01 sh02 sh03 sh04 sh05 sh06g sh06r sh07 sh08"}; THREADS=${6:-0}
for sh in $SHOTS; do
  python3 render_shot.py "$sh" --pct "$PCT" --samples "$SAMPLES" --save-blend \
    --out "../$OUT/$sh" --step "$STEP" --threads "$THREADS" 2>&1 | grep -E "FRAME|Error|Traceback" | grep -v CUEW || true
done
echo ALL_DONE
