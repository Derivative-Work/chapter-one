#!/usr/bin/env bash
# Run a command and kill it if its process tree's resident memory passes a limit, or if the machine's available RAM
# falls under 3 GB. systemd-run's MemoryMax was not enforced in this session (a Blender run reached 37 GB under a
# 22 GB cap: production log 26), so the cap is a watchdog instead. Usage: scripts/capped.sh <limit_gb> <command...>
limit_kb=$(( $1 * 1024 * 1024 )); shift
setsid "$@" &
pid=$!
peak=0
while kill -0 "$pid" 2>/dev/null; do
  rss=$(ps -o rss= -g "$(ps -o sid= -p "$pid" | tr -d ' ')" 2>/dev/null | awk '{s+=$1} END {print s+0}')
  avail=$(awk '/MemAvailable/ {print $2}' /proc/meminfo)
  [ "$rss" -gt "$peak" ] && peak=$rss
  if [ "$rss" -gt "$limit_kb" ] || [ "$avail" -lt 3145728 ]; then
    echo "capped.sh: RSS $((rss / 1024)) MB, available $((avail / 1024)) MB: killing" >&2
    pkill -KILL -s "$(ps -o sid= -p "$pid" | tr -d ' ')"; wait "$pid" 2>/dev/null; exit 137
  fi
  sleep 0.5
done
echo "capped.sh: peak RSS $((peak / 1024)) MB" >&2
wait "$pid"
