#!/usr/bin/env bash
# Render every shot with N parallel Blender workers (resumable: existing frames are skipped).
#   tools/render_all.sh <scale> <samples> <step> <out_root> [workers] [threads_per_worker]
set -u
cd "$(dirname "$0")/.."
PY=${BPY:-/tmp/claude-0/s/979455339763/scratchpad/bpyenv/bin/python}
SCALE=$1 SAMPLES=$2 STEP=$3 OUT=$4 W=${5:-2} TH=${6:-2}
GROUPS=("s10 s01 s05 s07 s09" "s02 s03 s11 s13" "s04 s06 s08 s12")
mkdir -p "$OUT"
run_group() {
  for s in $1; do
    $PY blender/shots.py render "$s" --scale "$SCALE" --samples "$SAMPLES" --step "$STEP" \
      --threads "$TH" --out "$OUT/$s" 2>&1 | grep --line-buffered -E "frame |Error|Traceback"
  done
}
if [ "$W" -ge 3 ]; then
  for g in "${GROUPS[@]}"; do run_group "$g" > "$OUT/log_${g%% *}.txt" & done
else
  run_group "s10 s01 s03 s05 s07 s09 s11" > "$OUT/log_a.txt" &
  run_group "s02 s04 s06 s08 s12 s13" > "$OUT/log_b.txt" &
fi
wait
echo DONE
