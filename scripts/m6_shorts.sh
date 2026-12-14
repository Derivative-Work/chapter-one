#!/usr/bin/env bash
# M6: the vertical cuts (config/shorts.json, remotion/src/Shorts.tsx, compositions Short-<id>) from the shots as they
# are staged (full size after scripts/m6_stage.py), with the edit's sound. For each Short: a half-size copy with each
# shot named under the safe zone, for notes (human interventions 34), and the full-size file, written as BT.709.
# CPU only, under scripts/capped.sh (12 GB), never beside a Blender or ComfyUI job of this project; another project's
# job may run beside it (the cap also stops it when the machine has under 3 GB left).
# Usage: scripts/m6_shorts.sh [tag, default rc2] [concurrency, default 4] [ids of the Shorts, default all]
#   -> review/m6/short_<id>_<tag>_ids.mp4, renders/final/chapter-one_short_<id>_<tag>.mp4, review/m6/short_<id>_<tag>.jpg
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
TAG=${1:-rc2}; C=${2:-4}; shift $(( $# > 2 ? 2 : $# ))
IDS=${*:-$(.venv/bin/python -I -c "import json; print(' '.join(s['id'] for s in json.load(open('config/shorts.json'))['shorts']))")}
for p in $(pgrep -f 'blender/set_|scripts/comfy_batch.sh|scripts/clips.py|scripts/stills.py' || true); do
  [ "$(readlink /proc/$p/cwd 2>/dev/null)" = "$PWD" ] && { echo "a Blender or ComfyUI job of this project is running (pid $p): not started"; exit 1; }
done
LOG=log/render_logs/m6_shorts_$TAG.out
mkdir -p renders/final review/m6 scratch/tmp
trap 'rm -rf scratch/tmp/remotion-* scratch/tmp/react-motion-* 2>/dev/null || true' EXIT
echo "== $(date -Is) start: $IDS (concurrency $C; $(free -g | awk '/Mem/ {print $7}') GB available)" | tee -a $LOG
for ID in $IDS; do
  T0=$(date +%s)
  NOTES=review/m6/short_${ID}_${TAG}_ids.mp4; OUT=renders/final/chapter-one_short_${ID}_$TAG.mp4
  TMPDIR="$PWD/scratch/tmp" scripts/capped.sh 12 npx remotion render Short-$ID scratch/tmp/part_ids.mp4 --props="{\"id\":\"$ID\",\"ids\":true}" --scale=0.5 --crf=24 --audio-bitrate=160k --concurrency="$C" --log=error >> $LOG 2>&1
  ffmpeg -loglevel error -y -i scratch/tmp/part_ids.mp4 -c copy -movflags +faststart $NOTES && rm scratch/tmp/part_ids.mp4
  TMPDIR="$PWD/scratch/tmp" scripts/capped.sh 12 npx remotion render Short-$ID scratch/tmp/part_full.mp4 --props="{\"id\":\"$ID\",\"ids\":false}" --crf=16 --color-space=bt709 --audio-bitrate=320k --concurrency="$C" --log=error >> $LOG 2>&1
  ffmpeg -loglevel error -y -i scratch/tmp/part_full.mp4 -c copy -movflags +faststart $OUT && rm scratch/tmp/part_full.mp4
  N=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 $OUT | tr -d ,)
  ffmpeg -loglevel error -y -i $OUT -vf "select='not(mod(n,$(( N / 10 + 1 ))))',scale=270:-1,tile=10x1" -frames:v 1 -q:v 3 review/m6/short_${ID}_$TAG.jpg
  echo "== $(date -Is) $ID in $(( $(date +%s) - T0 )) s: $(ls -la $OUT $NOTES | awk '{print $9, $5}' | tr '\n' ' ')" | tee -a $LOG
  ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,color_space,nb_frames:format=duration -of default=nw=1 $OUT | tr '\n' ' ' | tee -a $LOG; echo | tee -a $LOG
  ffmpeg -nostats -i $OUT -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -A12 "Summary:" | grep -E "I:|LRA:|Peak:" | tr '\n' ' ' | tee -a $LOG; echo | tee -a $LOG
done
echo "== $(date -Is) done" | tee -a $LOG
