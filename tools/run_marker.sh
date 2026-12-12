#!/usr/bin/env bash
# Run Marker (local models only; no --use_llm, so nothing is sent to an LLM API) on all samples.
set -u
ROOT=/home/ec2-user/docparser
OUT=$ROOT/out/marker; mkdir -p "$OUT"
run() {  # name, extra args...
  local f=$1; shift; local tag=$1; shift
  local t0=$(date +%s)
  "$ROOT/envs/marker/bin/marker_single" "$ROOT/samples/$f.pdf" --output_dir "$OUT/$tag" --output_format markdown "$@" \
     > "$ROOT/logs/marker_$tag.log" 2>&1
  echo "$tag exit=$? seconds=$(( $(date +%s) - t0 ))" | tee -a "$ROOT/logs/marker_times.txt"
}
: > "$ROOT/logs/marker_times.txt"
run sp31_scan_imageonly      sp31_scan_imageonly
run sp31_scan_ocrlayer       sp31_scan_ocrlayer_strip --strip_existing_ocr
run kubsau_word_math         kubsau_word_math
run nngasu_gs_formulas       nngasu_gs_formulas
run zabgu_eqeditor_formulas  zabgu_eqeditor_formulas
run kfu_formulas_graph       kfu_formulas_graph
echo ALL_DONE >> "$ROOT/logs/marker_times.txt"
