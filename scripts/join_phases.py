"""Join the phases of a re-keyed move (decisions 26): each phase is a run of frames <dir>/<tag>_NNNN.png; where two
overlap they are dissolved, eased, from the earlier to the later.
Usage: .venv/bin/python -I scripts/join_phases.py <dir> <out tag> <tag>:<first>-<last> [<tag>:<first>-<last> ...]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

d, out = Path(sys.argv[1]), sys.argv[2]
phases = [(t, int(a), int(b)) for t, r in (x.split(":") for x in sys.argv[3:]) for a, b in [r.split("-")]]
for f in range(phases[0][1], phases[-1][2] + 1):
    here = [(t, a, b) for t, a, b in phases if a <= f <= b]
    im = np.asarray(Image.open(d / f"{here[0][0]}_{f:04d}.png").convert("RGB")).astype(np.float32)
    if len(here) > 1:
        x = (f - here[1][1]) / max(here[0][2] - here[1][1], 1)
        x = x * x * (3 - 2 * x)
        im = im * (1 - x) + np.asarray(Image.open(d / f"{here[1][0]}_{f:04d}.png").convert("RGB")).astype(np.float32) * x
    Image.fromarray(im.round().astype(np.uint8)).save(d / f"{out}_{f:04d}.png")
print("joined", phases[0][1], "to", phases[-1][2], "as", d / f"{out}_NNNN.png")
