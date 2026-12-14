#!/usr/bin/env bash
# M6: the upload's thumbnail. config/thumbnail.json 'pick' names the one in use: an option of config/thumbnails.json
# (made by scripts/thumbnail_bait.py; G3 since human interventions 71) or A, the bare frame: the edit's frame named
# in config/thumbnail.json, at 1920x1080, with the look and without the sung line's pad.
# Usage: scripts/thumbnail.sh        the pick -> renders/final/chapter-one_thumbnail.png, .jpg (1280x720)
#        scripts/thumbnail.sh bare   first renders A again -> renders/thumbnails/chapter-one_thumbnail_A_slam.png, .jpg
#                                    (needs the shot staged at full size: scripts/m6_stage.py <shot>)
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
read -r SHOT F W H STEM < <(.venv/bin/python -I - <<'PY'
import json
t, m = json.load(open("config/thumbnail.json")), json.load(open("timing/map.json"))
o = json.load(open("config/thumbnails.json"))["thumbs"]
assert t["shot"] not in ("78a", "78b", "78c"), "the etching and the capture are never the thumbnail"
s = next(x for x in m["shots"] if str(x["id"]) == t["shot"])
assert 1 <= t["frame_in_shot"] <= s["frames"]
p = t.get("pick", "A")
assert p == "A" or p in o, f"no thumbnail option called {p}"
assert p == "A" or o[p].get("shot") not in ("78a", "78b", "78c")
print(t["shot"], s["start_frame"] + t["frame_in_shot"] - 1, *t["jpg_size"], "A_slam" if p == "A" else f"{p}_{o[p]['name']}")
PY
)
T=renders/thumbnails/chapter-one_thumbnail
mkdir -p renders/final renders/thumbnails
if [[ ${1:-} == bare ]]; then
  ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 remotion/public/gen/shots/s$SHOT.mp4 | grep -qx 1080 || { echo "shot $SHOT is not staged at full size: scripts/m6_stage.py $SHOT"; exit 1; }
  PROPS='{"captions":false,"audio":false}' SCALE=1 node scripts/m5_stills.mjs frames Edit "$F" thumb | tail -1
  cp "scratch/m5/thumb_$(printf %05d "$F").png" ${T}_A_slam.png
  ffmpeg -loglevel error -y -i ${T}_A_slam.png -vf "scale=$W:$H:flags=lanczos" -q:v 2 ${T}_A_slam.jpg
  echo "A: shot $SHOT, frame $F of the edit"
fi
for e in png jpg; do
  [[ -f ${T}_$STEM.$e ]] || { echo "${T}_$STEM.$e is missing: scripts/thumbnail_bait.py (an option) or scripts/thumbnail.sh bare (A)"; exit 1; }
done
[[ $(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 ${T}_$STEM.png) == 1920,1080 ]]
[[ $(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 ${T}_$STEM.jpg) == $W,$H ]]
cp ${T}_$STEM.png renders/final/chapter-one_thumbnail.png
cp ${T}_$STEM.jpg renders/final/chapter-one_thumbnail.jpg
ls -la renders/final/chapter-one_thumbnail.*; echo "the thumbnail is ${STEM}"
