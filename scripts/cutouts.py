"""Cut a generated card illustration out of its plain pale background -> assets/gen/cutouts/<name>.png (RGBA).

The 'paper' style in config/stills.json prompts the object alone on a flat pale grey ground. The ground is flood-filled
from the corners and edges (tolerance on the distance from each start's colour), only the largest connected piece is
kept, the mask is eroded a pixel and feathered,
and the result is cropped to the object with a margin. No model: the edge is the painting's own.
With soft=1 the ground also takes the soft shadow some takes paint round a figure: pale, unsaturated, smooth pixels
joined to the ground already found (the figure's own pale cloth is cut off from it by the figure's edge).
With crop=0 the cut-out keeps the picture's own size and place (the poses of a walk must stay in register).
With holes=1 the ground seen through the object is cut away too (a scaffold's bays, a crane's lattice): pixels of
the ground's colour inside the object, in patches of at least 60 pixels.
Usage: .venv/bin/python -I scripts/cutouts.py <in.png> <name> [tolerance=28] [soft=1] [crop=0] [holes=1 [holes_tol=N]]
"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFilter

src, name = Path(sys.argv[1]), sys.argv[2]
tol = int(sys.argv[3]) if len(sys.argv) > 3 else 28
SOFT = "soft=1" in sys.argv[4:]
im = Image.open(src).convert("RGB")
w, h = im.size
work = im.copy()
KEY = (255, 0, 255)
for xy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (0, h // 2), (w - 1, h // 2), (w // 2, h - 1)):
    ImageDraw.floodfill(work, xy, KEY, thresh=tol)
a = np.array(work)
mask = ~((a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255))
if SOFT:
    f = np.asarray(im).astype(float)
    grey = ndimage.gaussian_filter(f.mean(-1), 1.5)
    slope = np.hypot(ndimage.sobel(grey, 0), ndimage.sobel(grey, 1)) / 8
    pale = (f.min(-1) > 178) & (f.max(-1) - f.min(-1) < 26)
    ground = ndimage.binary_propagation(~mask, mask=~mask | (pale & (slope < 2.2)))
    ground = ndimage.binary_dilation(ground, iterations=5, mask=~mask | pale)  # up to the figure's edge
    mask = ~ground
lab, n = ndimage.label(mask)  # keep the object: the largest connected piece, with its holes filled
mask = ndimage.binary_fill_holes(lab == (1 + int(np.argmax(ndimage.sum(mask, lab, range(1, n + 1))))))
if "holes=1" in sys.argv[4:]:
    f = np.asarray(im).astype(float)
    ground_rgb = np.median(f[~mask], axis=0)
    htol = next((int(v.split("=")[1]) for v in sys.argv[4:] if v.startswith("holes_tol=")), tol)  # tighter than the edge's, where the object has pale parts of its own
    like = (np.abs(f - ground_rgb).max(-1) < htol) & mask
    lab, n = ndimage.label(like)
    big = np.flatnonzero(ndimage.sum(like, lab, range(1, n + 1)) >= 60) + 1
    mask &= ~np.isin(lab, big)
m = Image.fromarray((mask * 255).astype("uint8")).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
out = im.convert("RGBA")
out.putalpha(m)
ys, xs = np.where(np.array(m) > 8)
pad = 24
box = (max(0, xs.min() - pad), max(0, ys.min() - pad), min(w, xs.max() + pad), min(h, ys.max() + pad))
if "crop=0" not in sys.argv[4:]:
    out = out.crop(box)
dest = Path("assets/gen/cutouts") / f"{name}.png"
dest.parent.mkdir(parents=True, exist_ok=True)
out.save(dest)
print(dest, out.size, f"{100 * (np.array(m) > 127).mean():.1f}% kept")
