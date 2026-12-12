#!/usr/bin/env bash
# Runs ON docparser-gpu: several MinerU jobs in a row, each under a 12 GB RAM cap. Writes "batch exit=0" when all are done.
# Each job: <name> <pdf> [extra mineru-kit args...] — listed in ~/dp/jobs.txt, one per line.
# Every job has a time limit (JOB_TIMEOUT s, default 1800): one stuck page must not eat the whole session.
# RAM cap MEM_MAX (default 12G); after each job leftover vLLM workers are killed so the GPU is free for the next one.
set -u
D=~/dp
while read -r name pdf extra; do
  [ -z "$name" ] && continue
  t0=$(date +%s)
  timeout --kill-after=30 ${JOB_TIMEOUT:-1800} sudo systemd-run --quiet --scope -p MemoryMax=${MEM_MAX:-12G} -p MemorySwapMax=0 --uid=ubuntu \
    --setenv=PATH=$D/envs/mfull/bin:/usr/bin:/bin --setenv=MINERU_TELEMETRY_DISABLED=1 \
    --setenv=VLLM_USE_FLASHINFER_SAMPLER=0 --setenv=HOME=$HOME \
    $D/envs/mfull/bin/mineru-kit parse "$pdf" -o $D/out/full/$name --tier advanced $extra > $D/logs/full_$name.log 2>&1
  rc=$?
  sudo pkill -9 -f "[e]nvs/mfull/bin/python" 2>/dev/null; sleep 3
  echo "$name exit=$rc seconds=$(( $(date +%s) - t0 ))" >> $D/logs/full_times.txt
done < $D/jobs.txt
echo "batch exit=0" >> $D/logs/full_times.txt
