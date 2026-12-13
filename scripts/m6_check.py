"""M6: each shot's check frame (CHECK=1 scripts/m6_renders.sh: one stroked frame at the animatic's size and samples,
renders/m6check/<set>/k<shot>_fNNNN.png) held against the animatic's own frame of the same number
(renders/m4/<set>/s<shot>_NNNN.png). The two should be the same picture: a difference says the command gathered into
scripts/m6_renders.sh is not the one the approved frame was made with, or that the set's code has moved since.
Usage: .venv/bin/python -I scripts/m6_check.py [sheet=review/m6/check] [per=8]
  -> a line for each frame (mean difference of the 8-bit values; the share of pixels more than 24 apart), worst first,
     and sheets review/m6/check_NN.jpg: the animatic's frame, the check frame, the difference four times over
"""
import glob
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

KV = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
SHEET, PER = KV.get("sheet", "review/m6/check"), int(KV.get("per", 8))
OLD = {"k7": "stair/rpmove", "k34a": "exterior/frames/s34a", "k34b": "exterior/frames/s34b", "k34c": "exterior/frames/s34c"}
rows = []
for f in sorted(glob.glob("renders/m6check/*/k*_f[0-9][0-9][0-9][0-9].png")):
    p = Path(f)
    tag, fr = re.fullmatch(r"(k\w+)_f(\d{4})", p.stem).groups()
    old = Path("renders/m4") / (OLD.get(tag, f"{p.parent.name}/s{tag[1:]}") + f"_{fr}.png")
    if not old.exists():
        print(f"{p}: no frame {old}")
        continue
    a, b = (np.asarray(Image.open(x).convert("RGB")).astype(np.int16) for x in (old, p))
    if a.shape != b.shape:
        print(f"{p}: {b.shape} against {a.shape}")
        continue
    d = np.abs(a - b)
    rows.append((float(d.mean()), float((d.max(axis=2) > 24).mean()), str(old), str(p), a, b, d))
rows.sort(key=lambda r: -r[0])
for m, s, old, new, *_ in rows:
    print(f"{m:6.2f}  {100 * s:5.1f} %  {new}  against  {old}")
for k in range(0, len(rows), PER):
    part = rows[k:k + PER]
    h, w = part[0][4].shape[:2]
    sheet = Image.new("RGB", (3 * w, len(part) * h))
    dr = ImageDraw.Draw(sheet)
    for i, (m, s, old, new, a, b, d) in enumerate(part):
        for j, im in enumerate((a, b, np.clip(d * 4, 0, 255))):
            sheet.paste(Image.fromarray(im.astype(np.uint8)), (j * w, i * h))
        dr.text((6, i * h + 4), f"{Path(new).stem}: mean {m:.2f}, {100 * s:.1f} % over 24", fill=(255, 255, 0))
    out = f"{SHEET}_{k // PER + 1:02d}.jpg"
    sheet.save(out, quality=85)
    print(out)
