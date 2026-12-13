"""Shot 74, put together from frames that are already rendered: the camera pulls back out of the world, the world
flattens into the printed gatefold, and the camera lands on the due-date card.

  world part   the Overture's move (shots 3-4, renders/m4/exterior/frames/s34_0001...0588) run backwards, from the
               belfry where shot 73 hangs to its first frame, which is the cover: eased at both ends, neighbouring
               frames mixed where the eased place falls between two
  join         a dissolve onto the printed panel seen square on (blender/set_objects.py shot=74, whose first frames
               hold the same picture as print), then that render's move over the open sleeve to the card
Usage: .venv/bin/python -I scripts/pullback.py [world=330] [mix=16] [objects=renders/m4/objects/s74_%04d.png] [from=<shot 73's last frame>|none] [lead=10] [src=<the Overture's frames>] [out=<folder>]
  -> renders/m4/gatefold/s74_0001...0492.png (492 frames: timing/map.json shot 74)
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

KV = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
SHOT = next(s for s in json.load(open("timing/map.json"))["shots"] if str(s["id"]) == "74")
N = int(SHOT["frames"])
WORLD, MIX = int(KV.get("world", 330)), int(KV.get("mix", 16))
OBJ = KV.get("objects", "renders/m4/objects/s74_%04d.png")
# from=<picture> lead=<frames>: the shot opens on that picture (shot 73's last frame, which ends on this move's last
# camera) and dissolves into the pull-back over its first frames (human interventions 37: "73-74: smooth this transition")
FROM, LEAD = KV.get("from", "renders/m4/exterior/s73_0115.png"), int(KV.get("lead", 10))
FROM = FROM if FROM != "none" and Path(FROM).exists() else None
SRC, LAST = KV.get("src", "renders/m4/exterior/frames/s34_%04d.png"), 588
OUT = Path(KV.get("out", "renders/m4/gatefold"))
OUT.mkdir(parents=True, exist_ok=True)
load = lambda p: np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
n_obj = N - WORLD + MIX  # the objects render: MIX frames held square over the print, then its move
missing = [i for i in range(1, n_obj + 1) if not Path(OBJ % i).exists()]
if missing and "world_only" not in sys.argv:
    sys.exit(f"{len(missing)} of {n_obj} frames of {OBJ} are missing: render shot=74 n={n_obj} still={MIX} first")
for f in range(1, N + 1):
    if f <= WORLD:
        u = (f - 1) / (WORLD - 1)
        at = LAST - (LAST - 1) * u * u * (3 - 2 * u)
        i, w = int(np.floor(at)), at - np.floor(at)
        im = load(SRC % i) if w < 1e-3 else load(SRC % i) * (1 - w) + load(SRC % min(i + 1, LAST)) * w
        if FROM and f <= LEAD:  # out of shot 73's last frame: the same camera and picture, its own strokes
            m0 = f / (LEAD + 1)
            im = load(FROM) * (1 - m0) + im * m0
        k = f - (WORLD - MIX)  # 1..MIX over the join
        if k >= 1 and not missing:
            m = k / (MIX + 1)
            im = im * (1 - m) + load(OBJ % k) * m
    elif missing:
        break
    else:
        im = load(OBJ % (f - WORLD + MIX))
    Image.fromarray(np.clip(im + 0.5, 0, 255).astype(np.uint8)).save(OUT / f"s74_{f:04d}.png")
print(f"shot 74: {f} frames -> {OUT}/s74_0001...; world part {WORLD} frames, join {MIX}, objects render {n_obj} frames")
