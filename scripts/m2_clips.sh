#!/usr/bin/env bash
# M2: short review clips from the Edit composition, with the edit's sound -> renders/m2/<name>.mp4 (git-ignored).
# The frame ranges are the shots' own (timing/map.json). CPU, concurrency 2 (remotion.config.ts).
# Usage: scripts/m2_clips.sh
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
mkdir -p renders/m2
range() { python3 -I -c "
import json,sys
s={x['id']:x for x in json.load(open('timing/map.json'))['shots']}
print(f\"{s[sys.argv[1]]['start_frame']}-{s[sys.argv[2]]['end_frame']-1}\")" "$1" "$2"; }
for c in "stamps_10-17 10 17" "lettering_43-46 43 46" "margins_55-64 55 64" "outro_78c-84 78c 84"; do
  set -- $c
  [ -f "renders/m2/$1.mp4" ] && { echo "$1: exists"; continue; }
  npx remotion render Edit "renders/m2/$1.mp4" --frames="$(range "$2" "$3")" --scale=0.5 --crf=20 --log=error
  echo "$1.mp4 frames $(range "$2" "$3")"
done
