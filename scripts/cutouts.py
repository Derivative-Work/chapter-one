"""Cut a generated card illustration out of its plain pale background -> assets/gen/cutouts/<name>.png (RGBA).

The 'paper' style in config/stills.json prompts the object alone on a flat pale grey ground. The ground is flood-filled
from the corners and edges (tolerance on the distance from each start's colour), only the largest connected piece is
kept, the mask is eroded a pixel and feathered,
and the result is cropped to the object with a margin. No model: the edge is the painting's own.
Usage: .venv/bin/python -I scripts/cutouts.py <in.png> <name> [tolerance=28]
"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFilter

src, name = Path(sys.argv[1]), sys.argv[2]
tol = int(sys.argv[3]) if len(sys.argv) > 3 else 28
im = Image.open(src).convert("RGB")
w, h = im.size
work = im.copy()
KEY = (255, 0, 255)
for xy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (0, h // 2), (w - 1, h // 2), (w // 2, h - 1)):
    ImageDraw.floodfill(work, xy, KEY, thresh=tol)
a = np.array(work)
mask = ~((a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255))
lab, n = ndimage.label(mask)  # keep the object: the largest connected piece, with its holes filled
mask = ndimage.binary_fill_holes(lab == (1 + int(np.argmax(ndimage.sum(mask, lab, range(1, n + 1))))))
m = Image.fromarray((mask * 255).astype("uint8")).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
out = im.convert("RGBA")
out.putalpha(m)
ys, xs = np.where(np.array(m) > 8)
pad = 24
box = (max(0, xs.min() - pad), max(0, ys.min() - pad), min(w, xs.max() + pad), min(h, ys.max() + pad))
out = out.crop(box)
dest = Path("assets/gen/cutouts") / f"{name}.png"
dest.parent.mkdir(parents=True, exist_ok=True)
out.save(dest)
print(dest, out.size, f"{100 * (np.array(m) > 127).mean():.1f}% kept")
