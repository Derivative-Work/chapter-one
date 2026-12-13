#!/usr/bin/env bash
# M6: the thumbnail: the edit's frame named in config/thumbnail.json, at 1920x1080, with the look and without the
# sung line's pad (needs the shot staged at full size: scripts/m6_stage.py <shot>).
# Usage: scripts/thumbnail.sh  -> renders/final/chapter-one_thumbnail.png, chapter-one_thumbnail.jpg (1280x720)
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
read -r SHOT F W H < <(.venv/bin/python -I - <<'PY'
import json
t, m = json.load(open("config/thumbnail.json")), json.load(open("timing/map.json"))
assert t["shot"] not in ("78a", "78b", "78c"), "the etching and the capture are never the thumbnail"
s = next(x for x in m["shots"] if str(x["id"]) == t["shot"])
assert 1 <= t["frame_in_shot"] <= s["frames"]
print(t["shot"], s["start_frame"] + t["frame_in_shot"] - 1, *t["jpg_size"])
PY
)
ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 remotion/public/gen/shots/s$SHOT.mp4 | grep -qx 1080 || { echo "shot $SHOT is not staged at full size: scripts/m6_stage.py $SHOT"; exit 1; }
mkdir -p renders/final
PROPS='{"captions":false,"audio":false}' SCALE=1 node scripts/m5_stills.mjs frames Edit "$F" thumb | tail -1
cp "scratch/m5/thumb_$(printf %05d "$F").png" renders/final/chapter-one_thumbnail.png
ffmpeg -loglevel error -y -i renders/final/chapter-one_thumbnail.png -vf "scale=$W:$H:flags=lanczos" -q:v 2 renders/final/chapter-one_thumbnail.jpg
ls -la renders/final/chapter-one_thumbnail.*; echo "shot $SHOT, frame $F of the edit"
