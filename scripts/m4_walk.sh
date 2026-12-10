#!/usr/bin/env bash
# M4, the walking figures' poses (human interventions 32, 33; decisions 32, 33): from the picked repaints of the
# collages (config/picks.json: <fig>_<gait><0..7>) to eight cards in register for each figure and gait.
# No GPU, no Blender. Usage: scripts/m4_walk.sh [gait ...]   (default: stride climb)
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
PY=".venv/bin/python -I"
gaits=("$@"); [ ${#gaits[@]} -gt 0 ] || gaits=(stride climb)
for gait in "${gaits[@]}"; do for fig in fig_founder fig_engineer; do
  for k in 0 1 2 3 4 5 6 7; do
    pick=$($PY -c "import json; print(json.load(open('config/picks.json'))['stills']['${fig}_$gait$k'])")
    $PY scripts/walk_collage.py compose $fig $gait $k assets/gen/stills/${fig}_$gait$k/$pick.png
    $PY scripts/cutouts.py assets/gen/poses/${fig}_$gait${k}_whole.png ${fig}_$gait${k}_cut 46 soft=1 crop=0
  done
  rim=0; [ $fig = fig_engineer ] && rim=1  # the Engineer's take is painted with a paper rim
  $PY scripts/walk_cycle.py $fig $gait rim=$rim
done; done
