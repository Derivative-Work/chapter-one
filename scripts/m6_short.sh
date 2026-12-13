#!/usr/bin/env bash
# M6: the vertical cut (config/short.json, remotion/src/Short.tsx) at 1080x1920, from the shots as they are staged
# (full size after scripts/m6_stage.py), with the edit's sound. CPU only; never beside a Blender or ComfyUI job of
# this project.
# Usage: scripts/m6_short.sh [tag, default rc1] [concurrency, default 6]
#   -> renders/final/chapter-one_vertical_<tag>.mp4, review/m6/short_<tag>_small.mp4 (to send), review/m6/short_<tag>.jpg
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
TAG=${1:-rc1}; C=${2:-6}
if pgrep -f 'ComfyUI/[m]ain.py' > /dev/null || pgrep -f 'python blender/[s]et_' > /dev/null; then echo "a ComfyUI job or a Blender job of this project is running: not started"; exit 1; fi
OUT=renders/final/chapter-one_vertical_$TAG.mp4; LOG=log/render_logs/m6_short_$TAG.out
mkdir -p renders/final review/m6 scratch/tmp
trap 'rm -rf scratch/tmp/remotion-* scratch/tmp/react-motion-* 2>/dev/null || true' EXIT
echo "== $(date -Is) start" >> $LOG
T0=$(date +%s)
TMPDIR="$PWD/scratch/tmp" npx remotion render Short renders/final/part_v_$TAG.mp4 --crf=16 --color-space=bt709 --audio-bitrate=320k --concurrency="$C" --log=error >> $LOG 2>&1
ffmpeg -loglevel error -y -i renders/final/part_v_$TAG.mp4 -c copy -movflags +faststart $OUT && rm renders/final/part_v_$TAG.mp4
echo "== $(date -Is) $OUT rendered in $(( $(date +%s) - T0 )) s" | tee -a $LOG
ffmpeg -loglevel error -y -i $OUT -vf scale=540:-2 -c:v libx264 -crf 27 -preset slow -pix_fmt yuv420p -c:a aac -b:a 128k review/m6/short_${TAG}_small.mp4
N=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 $OUT | tr -d ,)
ffmpeg -loglevel error -y -i $OUT -vf "select='not(mod(n,$(( N / 12 + 1 ))))',scale=270:-1,tile=12x1" -frames:v 1 -q:v 3 review/m6/short_$TAG.jpg
ls -la $OUT review/m6/short_${TAG}_small.mp4 | tee -a $LOG
ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,nb_frames:format=duration -of default=nw=1 $OUT | tr '\n' ' ' | tee -a $LOG; echo
ffmpeg -nostats -i $OUT -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -A12 "Summary:" | grep -E "I:|LRA:|Peak:" | tr '\n' ' ' | tee -a $LOG; echo
