#!/usr/bin/env bash
# M4, the walking figures' poses (human interventions 32, 33; decisions 32, 33): from the picked repaints of the
# collages (config/picks.json: <fig>_<gait><0..7>) to eight cards in register for each figure and gait.
# No GPU, no Blender. Usage: scripts/m4_walk.sh [gait ...]   (default: stride climb; climbx: the climb in sixteen poses)
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
PY=".venv/bin/python -I"
gaits=("$@"); [ ${#gaits[@]} -gt 0 ] || gaits=(stride climb)
for gait in "${gaits[@]}"; do for fig in fig_founder fig_engineer; do
  # climbx: the climb in sixteen poses (human interventions 37). Its even poses are the eight-pose climb's own picked
  # repaints; the odd ones, the in-betweens, have their own (config/picks.json: <fig>_climbx<1,3,...,15>).
  n=8; [ $gait = climbx ] && n=16
  export WALK_N=$n
  for k in $(seq 0 $((n - 1))); do
    item=${fig}_$gait$k; [ $gait = climbx ] && [ $((k % 2)) = 0 ] && item=${fig}_climb$((k / 2))
    pick=$($PY -c "import json; print(json.load(open('config/picks.json'))['stills']['$item'])")
    $PY scripts/walk_collage.py compose $fig $gait $k assets/gen/stills/$item/$pick.png
    $PY scripts/cutouts.py assets/gen/poses/${fig}_$gait${k}_whole.png ${fig}_$gait${k}_cut 46 soft=1 crop=0
  done
  rim=0; [ $fig = fig_engineer ] && rim=1  # the Engineer's take is painted with a paper rim
  hole=250; [ $gait = climbx ] && hole=60  # the in-betweens shut smaller patches of ground in between the knees
  $PY scripts/walk_cycle.py $fig $gait rim=$rim hole=$hole
done; done
