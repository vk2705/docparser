#!/usr/bin/env bash
# Runs ON docparser-gpu: MinerU 4 advanced on ONE whole file, logging time, GPU use and free RAM. Local only.
# The whole job is capped at 12 GB RAM (of 16): if it grows past that, the kernel kills the job, not the machine.
# Usage: gpu_one.sh <name>   (expects ~/dp/full/<name>.pdf)
set -u
D=~/dp; f=$1; export MINERU_TELEMETRY_DISABLED=1 PATH=~/dp/envs/mfull/bin:$PATH VLLM_USE_FLASHINFER_SAMPLER=0
(while sleep 10; do echo "$(date +%s) gpu=$(nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits) memfree_mb=$(free -m | awk '/Mem:/{print $7}')"; done) > $D/logs/mon_$f.txt & M=$!
t0=$(date +%s)
sudo systemd-run --quiet --scope -p MemoryMax=12G -p MemorySwapMax=0 --uid=ubuntu --setenv=PATH=$PATH --setenv=MINERU_TELEMETRY_DISABLED=1 --setenv=VLLM_USE_FLASHINFER_SAMPLER=0 --setenv=HOME=$HOME $D/envs/mfull/bin/mineru-kit parse $D/full/$f.pdf -o $D/out/full/$f --tier advanced > $D/logs/full_$f.log 2>&1
echo "$f exit=$? seconds=$(( $(date +%s) - t0 ))" >> $D/logs/full_times.txt
kill $M
