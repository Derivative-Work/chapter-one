#!/usr/bin/env bash
# A rendered shot's review move and sheet: its frames set to the master at the shot's place in the song.
# Usage: scripts/review_move.sh <set> <shot id> <frame tag> [review name]
#   frames: renders/m4/<set>/<tag>_0001.png …; the shot's length and song time come from timing/map.json
#   → review/m4/<review name, default <set>_s<shot>>_move.mp4 and .jpg (six frames across the shot)
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
SET=$1; SHOT=$2; TAG=$3; NAME=${4:-${SET}_s${SHOT}}
read -r N SS < <(.venv/bin/python -I -c "
import json, sys
s = next(x for x in json.load(open('timing/map.json'))['shots'] if str(x['id']) == sys.argv[1])
print(s['frames'], s['song_start'])" "$SHOT")
D=renders/m4/$SET
HAVE=$(ls $D/${TAG}_[0-9][0-9][0-9][0-9].png | wc -l)
[ "$HAVE" -ge "$N" ] || { echo "$NAME: $HAVE frames of $N"; exit 1; }
if [ "$SS" = None ]; then  # a shot after the take's end (78a, 79): its frames alone, without sound
  ffmpeg -loglevel error -y -framerate 24 -start_number 1 -i $D/${TAG}_%04d.png -frames:v "$N" -c:v libx264 -crf 17 -pix_fmt yuv420p review/m4/${NAME}_move.mp4
else
ffmpeg -loglevel error -y -framerate 24 -start_number 1 -i $D/${TAG}_%04d.png -ss "$SS" -t "$(.venv/bin/python -I -c "print($N / 24 + 0.02)")" \
  -i audio/mix/chapter-one-premix-m6f10k-nofallback.wav -frames:v "$N" -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k review/m4/${NAME}_move.mp4
fi
FR=$(.venv/bin/python -I -c "
n = $N
print(' '.join('$D/${TAG}_%04d.png' % f for f in sorted({1, max(1, n // 5), 2 * n // 5, 3 * n // 5, 4 * n // 5, n})))")
.venv/bin/python -I scripts/frames_sheet.py review/m4/${NAME}_move.jpg 3 640 $FR
echo "$NAME: $N frames at song $SS s"
