#!/usr/bin/env bash
# Runs on the MAIN server. Every 5 min: check docparser-gpu (AWS state, SSH, load, RAM, GPU, job, progress) -> logs/gpu_watch.txt.
# If SSH fails twice in a row, force-stop the instance and exit. When the job is done, fetch results, stop the instance, exit.
# Hard limit: 2 hours from start, then fetch logs and stop the instance regardless.
# Usage: gpu_watch.sh <name>
f=$1; ID=i-0f913ed3486dcd829; L=/home/ec2-user/docparser/logs/gpu_watch.txt; fails=0; T0=$(date +%s)
while true; do
  st=$(aws ec2 describe-instances --instance-ids $ID --query 'Reservations[0].Instances[0].State.Name' --output text 2>&1)
  info=$(timeout 60 ssh -o ConnectTimeout=40 docparser-gpu "uptime | sed 's/.*load/load/'; free -m | awk '/Mem:/{print \"ram_free_mb=\"\$7}'; nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader; pgrep -c -f 'mineru-kit parse' | sed 's/^/mineru_procs=/'; tail -c 3000 ~/dp/logs/full_$f.log | tr '\r' '\n' | grep -E 'it/s|s/it' | tail -1 | cut -c1-90; grep '^$f ' ~/dp/logs/full_times.txt; cat ~/dp/logs/full_times.txt | tail -n 4 | sed 's/^/done: /'; true" 2>&1)
  rc=$?
  echo "=== $(date -u +%H:%M) state=$st ssh_rc=$rc" >> $L; echo "$info" >> $L
  # Only a lost connection (ssh 255) or a hang (timeout 124) counts as a failed check; other codes come from the remote commands.
  if [ $rc -eq 255 ] || [ $rc -eq 124 ]; then fails=$((fails+1)); else fails=0; fi
  if [ $fails -ge 2 ]; then
    aws ec2 stop-instances --force --instance-ids $ID >/dev/null; echo "DEAD: force-stopped" >> $L; exit 1; fi
  if echo "$info" | grep -q "^$f exit="; then
    rsync -a docparser-gpu:dp/out/full/ /home/ec2-user/docparser/out/full/ && rsync -a docparser-gpu:dp/logs/ /home/ec2-user/docparser/logs/gpu/
    aws ec2 stop-instances --instance-ids $ID >/dev/null; echo "DONE: results fetched, instance stopped" >> $L; exit 0; fi
  if [ $(( $(date +%s) - T0 )) -ge 7200 ]; then
    rsync -a docparser-gpu:dp/logs/ /home/ec2-user/docparser/logs/gpu/ 2>/dev/null
    aws ec2 stop-instances --instance-ids $ID >/dev/null; echo "TIMEOUT 2h: instance stopped" >> $L; exit 2; fi
  sleep 300
done
