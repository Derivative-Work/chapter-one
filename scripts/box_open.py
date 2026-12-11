"""Shot 52's open box in two cards (human interventions 35: the box was shut while the crystals dropped into it): the
whole cut-out (assets/gen/cutouts/prop_box_open.png, behind the falling crystals) and its front wall alone, with the
tag (prop_box_open_front.png, before them). The front wall is everything below its own top edge, the rim: found as the
row where the dark inside of the box ends over the middle of the wall. Same canvas, so the two cards hang in register.
Usage: .venv/bin/python -I scripts/box_open.py  ->  assets/gen/cutouts/prop_box_open_front.png, review/m4/box_open.jpg
"""
import numpy as np
from PIL import Image

src = Image.open("assets/gen/cutouts/prop_box_open.png").convert("RGBA")
a = np.asarray(src).astype(np.float32)
h, w = a.shape[:2]
lum = a[..., :3].mean(-1)
cols = slice(int(w * 0.38), int(w * 0.62))
lum = np.where(a[..., 3] > 128, lum, 255)  # what is cut away is not the dark inside
dark = (lum[:, cols] < 90).mean(1) > 0.5  # rows where the middle of the box is its dark inside
rows = np.flatnonzero(dark)
rim = int(rows[np.flatnonzero(np.diff(rows) > 1)[0]] if (np.diff(rows) > 1).any() else rows.max()) + 1  # the foot of the first dark run from the top
# the rim may slope a little: follow it column by column, a few rows either way
edge = np.full(w, rim)
for x in range(w):
    col = lum[max(rim - 14, 0):rim + 14, x]
    dk = np.flatnonzero(col < 90)
    if len(dk):
        edge[x] = max(rim - 14, 0) + int(dk.max()) + 1
front = a.copy()
yy = np.arange(h)[:, None]
front[..., 3] = np.where(yy >= edge[None, :], a[..., 3], 0)
# only the wall: the part joined to the picture's foot (a flap's tip below the rim's row is not the wall)
from scipy import ndimage
lab, n = ndimage.label(front[..., 3] > 128)
if n > 1:
    sizes = ndimage.sum(front[..., 3] > 128, lab, range(1, n + 1))
    front[..., 3] = np.where(lab == 1 + int(np.argmax(sizes)), front[..., 3], 0)
Image.fromarray(front.astype(np.uint8), "RGBA").save("assets/gen/cutouts/prop_box_open_front.png")
sheet = Image.new("RGB", (w * 2 + 30, h + 20), (70, 60, 110))
sheet.paste(src, (10, 10), src)
f = Image.fromarray(front.astype(np.uint8), "RGBA")
sheet.paste(f, (w + 20, 10), f)
sheet.save("review/m4/box_open.jpg", quality=90)
print("rim at row", rim, "of", h, "| the wall is", f"{(h - rim) / h:.2f}", "of the card's height")
