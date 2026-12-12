#!/usr/bin/env bash
# Run MinerU locally (no --remote) on all samples; record wall time per file.
set -u
ROOT=/home/ec2-user/docparser
export MINERU_TELEMETRY_DISABLED=1
run() {  # file tier
  local f=$1 tier=$2 t0=$(date +%s)
  "$ROOT/envs/mineru/bin/mineru-kit" parse "$ROOT/samples/$f.pdf" -o "$ROOT/out/mineru_$tier/$f" --tier "$tier" \
     > "$ROOT/logs/mineru_${tier}_$f.log" 2>&1
  echo "$tier $f exit=$? seconds=$(( $(date +%s) - t0 ))" | tee -a "$ROOT/logs/mineru_times.txt"
}
: > "$ROOT/logs/mineru_times.txt"
for f in sp31_scan_imageonly sp31_scan_ocrlayer kubsau_word_math nngasu_gs_formulas zabgu_eqeditor_formulas kfu_formulas_graph; do
  run "$f" basic
done
run sp31_scan_imageonly advanced
echo ALL_DONE >> "$ROOT/logs/mineru_times.txt"
