#!/usr/bin/env bash
# Real files from Drive: MinerU 2.7.6 (Russian OCR) first, then MinerU 4 advanced. Local only.
set -u
ROOT=/home/ec2-user/docparser; IN=$ROOT/samples/drive_scans
export MINERU_TELEMETRY_DISABLED=1
: > "$ROOT/logs/drive_scans_times.txt"
for p in "$IN"/*.pdf; do f=$(basename "$p" .pdf); t0=$(date +%s)
  "$ROOT/envs/mineru2/bin/mineru" -p "$p" -o "$ROOT/out/drive_scans_mineru2" -b pipeline -l east_slavic -d cpu > "$ROOT/logs/drive_scans_mineru2_$f.log" 2>&1
  echo "mineru2 $f exit=$? seconds=$(( $(date +%s) - t0 ))" >> "$ROOT/logs/drive_scans_times.txt"; done
echo MINERU2_DONE >> "$ROOT/logs/drive_scans_times.txt"
for p in "$IN"/*.pdf; do f=$(basename "$p" .pdf); t0=$(date +%s)
  "$ROOT/envs/mineru/bin/mineru-kit" parse "$p" -o "$ROOT/out/drive_scans_advanced/$f" --tier advanced > "$ROOT/logs/drive_scans_advanced_$f.log" 2>&1
  echo "advanced $f exit=$? seconds=$(( $(date +%s) - t0 ))" >> "$ROOT/logs/drive_scans_times.txt"; done
echo ALL_DONE >> "$ROOT/logs/drive_scans_times.txt"
