#!/usr/bin/env bash
# MinerU 2.7.6 pipeline backend with the Russian (east_slavic) OCR model, CPU, local only.
set -u
ROOT=/home/ec2-user/docparser
: > "$ROOT/logs/mineru2_times.txt"
for f in sp31_scan_imageonly sp31_scan_ocrlayer kubsau_word_math nngasu_gs_formulas zabgu_eqeditor_formulas kfu_formulas_graph; do
  t0=$(date +%s)
  "$ROOT/envs/mineru2/bin/mineru" -p "$ROOT/samples/$f.pdf" -o "$ROOT/out/mineru2_eslav" -b pipeline -l east_slavic -d cpu \
     > "$ROOT/logs/mineru2_$f.log" 2>&1
  echo "$f exit=$? seconds=$(( $(date +%s) - t0 ))" | tee -a "$ROOT/logs/mineru2_times.txt"
done
echo ALL_DONE >> "$ROOT/logs/mineru2_times.txt"
