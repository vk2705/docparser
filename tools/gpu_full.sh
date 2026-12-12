#!/usr/bin/env bash
# Runs ON docparser-gpu: MinerU 4 advanced on whole files, all in ONE call so the model loads once. Local only.
set -u
D=~/dp; export MINERU_TELEMETRY_DISABLED=1 PATH=~/dp/envs/mfull/bin:$PATH VLLM_USE_FLASHINFER_SAMPLER=0
(while sleep 10; do echo "$(date +%s) $(nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits)"; done) > $D/logs/full_gpumon.txt & M=$!
t0=$(date +%s)
mineru-kit parse $D/full/*.pdf -o $D/out/full --tier advanced > $D/logs/full.log 2>&1
echo "exit=$? seconds=$(( $(date +%s) - t0 ))" > $D/logs/full_times.txt
kill $M; echo ALL_DONE >> $D/logs/full_times.txt
