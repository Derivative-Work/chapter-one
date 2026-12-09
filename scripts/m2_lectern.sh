#!/usr/bin/env bash
# M2 look test, the Blender half: the lectern set's final-quality stills and a half-size move, with RAM and VRAM
# sampled every 2 s (memory plan). Usage: scripts/m2_lectern.sh
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
LOG=log/render_logs/m2_lectern.log; MEM=log/render_logs/m2_lectern_mem.log
( echo "time avail_mb vram_mb" > "$MEM"; while :; do echo "$(date +%T) $(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo) $(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits)" >> "$MEM"; sleep 2; done ) &
S=$!; trap 'kill $S 2>/dev/null' EXIT
{
  date -Is
  /usr/bin/time -f "stills: elapsed %e s, peak RSS %M kB" blender -b --python blender/m2_lectern.py -- still res=1920x1080 spp=96 tag=final frames=1,30,44,58,96,127 2>&1 | grep -E "Traceback|Error:|rendered|built|elapsed"
  /usr/bin/time -f "move: elapsed %e s, peak RSS %M kB" blender -b --python blender/m2_lectern.py -- anim res=960x540 spp=32 tag=move step=1 2>&1 | grep -E "Traceback|Error:|built|elapsed"
  mkdir -p review/sets
  ffmpeg -hide_banner -loglevel error -y -framerate 24 -i renders/m2/lectern/move%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p renders/m2/lectern_move.mp4 && echo "renders/m2/lectern_move.mp4"
  awk 'NR>1 { if (min=="" || $2<min) min=$2; if ($3>v) v=$3 } END { printf "Memory: lowest available %.1f GB, peak VRAM %.1f GB\n", min/1024, v/1024 }' "$MEM"
} 2>&1 | tee "$LOG"
