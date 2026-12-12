#!/usr/bin/env bash
# M5: the animatic. Stages the shots' pictures, renders the edit at 960x540 with the edit's sound, with each shot
# named under the picture (EditIds: shot ID, frame within the shot, edit time; human interventions 34), cuts the
# plain animatic from it (the strip cropped off: one render, not two), makes a smaller copy that can be sent
# (under 30 MiB) and a sheet of frames. CPU only; never beside a Blender or ComfyUI job of this project.
# Usage: scripts/m5_animatic.sh [concurrency, default 6]   ->  review/m5/animatic_ids.mp4, animatic.mp4,
#        animatic_ids_small.mp4, animatic.jpg; log in log/render_logs/m5_animatic.log
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
C=${1:-6}
if pgrep -f 'ComfyUI/[m]ain.py' > /dev/null || pgrep -f 'python blender/[s]et_' > /dev/null; then echo "a ComfyUI job or a Blender job of this project is running: not started"; exit 1; fi
mkdir -p review/m5
.venv/bin/python -I scripts/m5_stage.py
T0=$(date +%s)
# Remotion's bundle (a copy of remotion/public) and its frames go to the disk, not to /tmp, which is memory here, and are
# cleared afterwards (production log 99: 14 GB of old bundles had filled /tmp)
mkdir -p scratch/tmp
TMPDIR="$PWD/scratch/tmp" npx remotion render EditIds review/m5/animatic_ids.mp4 --scale=0.5 --crf=17 --concurrency="$C" --log=error
rm -rf scratch/tmp/remotion-* scratch/tmp/react-motion-* 2>/dev/null || true
echo "rendered in $(( $(date +%s) - T0 )) s at concurrency $C"
N=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 review/m5/animatic_ids.mp4 | tr -d ,)
WANT=$(.venv/bin/python -I -c "import json; print(json.load(open('timing/map.json'))['frames'])")
[ "$N" = "$WANT" ] || { echo "animatic_ids.mp4 has $N frames, the edit has $WANT"; exit 1; }
ffmpeg -loglevel error -y -i review/m5/animatic_ids.mp4 -vf crop=960:540:0:0 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy review/m5/animatic.mp4
ffmpeg -loglevel error -y -i review/m5/animatic_ids.mp4 -c:v libx264 -crf 31 -preset slow -pix_fmt yuv420p -c:a aac -b:a 96k review/m5/animatic_ids_small.mp4
ffmpeg -loglevel error -y -i review/m5/animatic_ids.mp4 -vf "select='not(mod(n,$(( WANT / 48 + 1 ))))',scale=320:-1,tile=8x6" -frames:v 1 -q:v 3 review/m5/animatic.jpg
ls -la review/m5/animatic*.mp4 review/m5/animatic.jpg
