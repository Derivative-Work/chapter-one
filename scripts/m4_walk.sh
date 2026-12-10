#!/usr/bin/env bash
# M4, the walking figures' four poses (human interventions 32; decisions 32): from the picked repaints of the collages
# (config/picks.json: <fig>_walk<1..4>) to four cards on one canvas.
# No GPU, no Blender. Usage: scripts/m4_walk.sh [fig ...]   (default: fig_founder fig_engineer)
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
PY=".venv/bin/python -I"
for fig in "${@:-fig_founder fig_engineer}"; do for fig in $fig; do
  cuts=()
  for n in 1 2 3 4; do
    pick=$($PY -c "import json,sys; print(json.load(open('config/picks.json'))['stills']['${fig}_walk$n'])")
    $PY scripts/walk_collage.py compose $fig $n assets/gen/stills/${fig}_walk$n/$pick.png
    $PY scripts/cutouts.py assets/gen/poses/${fig}_walk${n}_whole.png ${fig}_walk${n}_cut 46 soft=1
    cuts+=(assets/gen/cutouts/${fig}_walk${n}_cut.png)
  done
  $PY scripts/walk_cycle.py $fig "${cuts[@]}" natural=1 like=assets/gen/cutouts/$fig.png
done; done
