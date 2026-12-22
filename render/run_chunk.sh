#!/bin/bash
# render every Nth line of queue.txt (chunk $1 of $2), then pack into /home/claude/app2
set -e
cd /home/claude/r3d
i=0
while read fig name; do
  [ -z "$name" ] && continue
  case "$fig" in \#*) continue;; esac
  if [ $(( i % $2 )) -eq $1 ]; then
    s=$(date +%s); FIG=$fig python3 render_ex.py $name final > /tmp/r_${fig}_${name}.log 2>&1 || { tail -30 /tmp/r_${fig}_${name}.log; echo "FAILED $fig $name"; i=$((i+1)); continue; }
    FIG=$fig python3 pack.py $name; echo "$fig $name $(( $(date +%s)-s ))s"
  fi
  i=$((i+1))
done < queue.txt
