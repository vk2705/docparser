#!/usr/bin/env bash
# Runs ON docparser-gpu: several MinerU jobs in a row, each under a 12 GB RAM cap. Writes "batch exit=0" when all are done.
# Each job: <name> <pdf> [extra mineru-kit args...] — listed in ~/dp/jobs.txt, one per line.
set -u
D=~/dp
while read -r name pdf extra; do
  [ -z "$name" ] && continue
  t0=$(date +%s)
  sudo systemd-run --quiet --scope -p MemoryMax=12G -p MemorySwapMax=0 --uid=ubuntu \
    --setenv=PATH=$D/envs/mfull/bin:/usr/bin:/bin --setenv=MINERU_TELEMETRY_DISABLED=1 \
    --setenv=VLLM_USE_FLASHINFER_SAMPLER=0 --setenv=HOME=$HOME \
    $D/envs/mfull/bin/mineru-kit parse "$pdf" -o $D/out/full/$name --tier advanced $extra > $D/logs/full_$name.log 2>&1
  echo "$name exit=$? seconds=$(( $(date +%s) - t0 ))" >> $D/logs/full_times.txt
done < $D/jobs.txt
echo "batch exit=0" >> $D/logs/full_times.txt
