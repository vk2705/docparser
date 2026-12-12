#!/usr/bin/env bash
# Runs ON the GPU box (docparser-gpu): MinerU 4 advanced on every sample, one PDF at a time, timing each. Local only.
set -u
D=~/dp; export MINERU_TELEMETRY_DISABLED=1 PATH=~/dp/envs/mfull/bin:$PATH VLLM_USE_FLASHINFER_SAMPLER=0
: > $D/logs/times.txt
for p in $D/samples/sp31_scan_imageonly.pdf $D/samples/drive_excerpts/*.pdf $D/samples/drive_scans/*.pdf; do
  f=$(basename "$p" .pdf); t0=$(date +%s)
  $D/envs/mfull/bin/mineru-kit parse "$p" -o $D/out/advanced/$f --tier advanced > $D/logs/adv_$f.log 2>&1
  echo "advanced $f exit=$? seconds=$(( $(date +%s) - t0 )) pages=$($D/envs/mfull/bin/python -c "import pypdfium2 as p,sys;print(len(p.PdfDocument(sys.argv[1])))" "$p" 2>/dev/null)" >> $D/logs/times.txt
done
echo ALL_DONE >> $D/logs/times.txt
