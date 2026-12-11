"""Where the picked repaint has the tower-top's capitals (CLAUDE.md: geometry follows the picked picture).

The arcade's openings are fitted by scripts/fit_arcade.py; the capital on each column was a block set just under the
springing of its arches. The painted arches are stilted: they spring some way above their capitals, and by a
different amount on each column. A block in the wrong place stands in front of the painted sky and carries no paint
of its own (seen at the close key's size as a pale smear beside each arch: production log 87).

Each seen column is read off the painting: the stone between two openings is counted row by row; the shaft has one
width, the capital is the first run of wider rows on the way up from it. Its foot, its height and how far it stands
out past the shaft go into config/towertop_fit.json as `cap` on the opening before the column (toward larger angles):
[middle height, height, overhang] in metres (the height is one for all: the top slab). blender/set_towertop.py builds the block from it; a column that is not
seen keeps the middle of the others, below its own springing.

Usage: .venv/bin/python -I scripts/fit_capitals.py [repaint.png] [out.jpg]   (run it after scripts/fit_arcade.py,
which writes the file whole and so drops `cap`)
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "assets/gen/stills/repaint_towertop/repaint_towertop_s1108.png"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "review/m4/towertop_capitals_fit.jpg"
FITP = ROOT / "config/towertop_fit.json"
fit = json.load(open(FITP))

# as in scripts/fit_arcade.py and blender/set_towertop.py
R_IN, R_OUT = 3.6, 3.9
CAM, AIM, LENS = np.array([0.2, -3.2, 1.65]), np.array([0.5, 1.5, 1.7]), 14.0
im = Image.open(SRC).convert("RGB")
W, H = im.size
a = np.asarray(im, np.float32) / 255
K = LENS / 36
f = (AIM - CAM) / np.linalg.norm(AIM - CAM)
r = np.cross(f, [0, 0, 1.0])
r /= np.linalg.norm(r)
u = np.cross(r, f)
ys, xs = np.mgrid[0:H, 0:W]
d = f[None, None] + ((xs + 0.5 - W / 2) / W / K)[..., None] * r - ((ys + 0.5 - H / 2) / W / K)[..., None] * u
A_ = d[..., 0] ** 2 + d[..., 1] ** 2
B_ = 2 * (CAM[0] * d[..., 0] + CAM[1] * d[..., 1])
C_ = CAM[0] ** 2 + CAM[1] ** 2 - R_IN ** 2
t = (-B_ + np.sqrt(B_ * B_ - 4 * A_ * C_)) / (2 * A_)
P = CAM + t[..., None] * d
ANG, Z = np.degrees(np.arctan2(P[..., 1], P[..., 0])) % 360, P[..., 2]  # where each pixel's ray meets the wall's inner face

# the painted night, as scripts/fit_arcade.py reads it, at the picture's full size
blue = (a[..., 2] > 1.7 * a[..., 0]) & (a[..., 2] > 1.15 * a[..., 1]) & (a[..., 2] > 0.15) & (a[..., 0] - a[..., 1] < 0.03)
blue = ndimage.binary_closing(ndimage.binary_opening(blue, iterations=2), iterations=6)
dark = (a.max(-1) < 0.3) & (a[..., 2] >= a[..., 0]) & (a[..., 2] >= a[..., 1])
for _ in range(42):
    blue |= ndimage.binary_dilation(blue) & dark
blue = ndimage.binary_closing(blue, iterations=6)

ops = fit["openings"]
CAP_H = 0.07  # the slab on top is what stands out past the shaft; the mouldings under it are painted on the column
seen = lambda o: not (o.get("hidden") or o.get("unseen"))
draw_im = im.copy()
dr = ImageDraw.Draw(draw_im)
found = []
for i, o in enumerate(ops):
    o.pop("cap", None)
    nxt = ops[(i + 1) % len(ops)]
    if not (seen(o) and seen(nxt)):
        continue
    lo, hi = o["centre"] + o["half"], o["centre"] + (nxt["centre"] - o["centre"]) % 360 - nxt["half"]
    spring = (o["spring"] + nxt["spring"]) / 2
    rel = (ANG - (lo + hi) / 2 + 180) % 360 - 180
    margin = 0.45 * min(o["half"], nxt["half"])  # into each opening, less than half of it
    win = (np.abs(rel) < (hi - lo) / 2 + margin) & (Z > fit["z_sill"] + 0.25) & (Z < spring + 0.15)
    rows = np.where(win.any(1))[0]
    if len(rows) < 30:
        continue
    width = np.array([(win[y] & ~blue[y]).sum() for y in rows], float)
    full = np.array([win[y].sum() for y in rows], float)
    zc = np.array([np.median(Z[y][win[y]]) for y in rows])  # the row's height at the column
    shaft = np.median(width[(zc > fit["z_sill"] + 0.4) & (zc < spring - 0.55)])
    wide = (width > shaft + max(3.0, 0.1 * shaft)) & (zc > spring - 0.6) & (width < full - 1)
    # upward from the shaft (rows run down the picture: from the last row to the first)
    idx = [k for k in range(len(rows) - 1, -1, -1) if zc[k] > spring - 0.6]
    run = []
    for k in idx:
        if wide[k]:
            run.append(k)
        elif run and len(run) >= 3:
            break
        elif run:
            run = []
    if len(run) < 3:
        print(f"   column after opening {i} ({(lo + hi) / 2:.1f} deg): no capital read (shaft {shaft:.0f} px)")
        continue
    z0, z1 = float(zc[run[0]]), float(zc[run[-1]])
    zt = min(z1, z0 + 0.16)  # the capital's top slab is what stands out; where the run goes on into the arch's own stone, no higher than this
    h = CAP_H
    z0 = zt - h  # the block is the slab alone: a taller one stood out where the painting has sky under the slab
    px_m = math.radians(hi - lo) * R_IN / max(shaft * (hi - lo) / (hi - lo + 0.0), 1.0)  # metres a pixel, across the column's face (its reveal counted with it)
    over = float(np.clip((np.median(width[run]) - shaft) * px_m, 0.04, 0.2))
    o["cap"] = [round(z0 + h / 2, 3), round(h, 3), round(over, 3)]
    found.append((i, o["cap"], spring))
    ya, yb = rows[run[-1]], rows[run[0]]
    cx = np.where(win[(ya + yb) // 2])[0]
    dr.rectangle([int(cx[0]), int(ya), int(cx[-1]), int(yb)], outline=(0, 255, 255), width=2)
    print(f"   column after opening {i} ({(lo + hi) / 2:.1f} deg): capital {z0:.3f} to {z0 + h:.3f} m, {spring - z0 - h / 2:.3f} under the springing ({spring:.3f}); {over:.3f} m past the shaft ({shaft:.0f} px)")
# a read far from the others' place under the springing is a misread (an arch's own stone, a shadow): left to the default
under = float(np.median([s_ - c[0] for _, c, s_ in found])) if found else 0.06
for i_, c, s_ in list(found):
    if abs((s_ - c[0]) - under) > 0.1:
        ops[i_].pop("cap")
        found.remove((i_, c, s_))
        print(f"   column after opening {i_}: read {s_ - c[0]:.3f} under its springing, the others {under:.3f}: not used")
fit["cap_default"] = [round(float(np.median([s - c[0] for _, c, s in found])), 3), round(float(np.median([c[1] for _, c, _ in found])), 3), round(float(np.median([c[2] for _, c, _ in found])), 3)] if found else [0.06, 0.12, 0.12]
fit["_doc_cap"] = "cap on an opening: the capital of the column after it (toward larger angles), as the repaint paints it: [middle height, height, overhang past the shaft] in metres (scripts/fit_capitals.py). cap_default, for columns not seen: [middle under the springing, height, overhang]."
json.dump(fit, open(FITP, "w"), indent=1)
OUT.parent.mkdir(parents=True, exist_ok=True)
draw_im.save(OUT, quality=90)
print(f"capitals read on {len(found)} columns; the rest take {fit['cap_default']}; {OUT}")
